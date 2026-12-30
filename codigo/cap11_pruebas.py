"""Comprueba por una segunda vía los resultados del capítulo 11. Aquí la mortalidad sale de la columna de supervivientes; las
mejores estimaciones, de la suma directa de los flujos esperados y no de la recursión hacia atrás; el margen de servicio
contractual, de su forma cerrada; el resultado de cada año, de lo que se libera del margen y del ajuste y no del balance; la
reserva de prima pura, de la recursión hacia adelante; la agregación, de la fórmula de dos riesgos; el plazo que calza, de la
derivada exacta de los flujos; la desviación estándar del costo de una póliza, de la recursión de sus dos primeros momentos, y
las probabilidades normales, de la integral de la densidad. Los ejemplos, los problemas y los ejercicios se repiten con los
datos impresos. No usa valoracion.py ni primas.py."""
import math

from cap05_numeros import N as N5
from cap06_numeros import N as N6
from cap07_numeros import N as N7
from cap11_numeros import N
from mortalidad import iess2020

H, M = iess2020("h"), iess2020("m")
num = N.__getitem__
dato = num                                             # el número tal como está impreso
C, X, PLAZO, I, TASA, MORT, MARGEN = 80_000, 40, 20, 0.04, 0.05, 0.90, 0.10
COM1, COM, EMISION, ANUAL, LIQ = 0.50, 0.05, 120.0, 30.0, 200.0               # los gastos hipotéticos del capítulo 6
NT, NR, XR, PRIMA_R, ACTIVOS, PLAZO_A = 10_000, 1_000, 65, 60_000, 62e6, 5
AÑOS = range(PLAZO + 1)
vistas = set()


def decimales(clave):
    texto = N.V[clave].replace("{,}", "")
    return len(texto.split(".")[1]) if "." in texto else 0


def igual(clave, valor, tol=None):
    """Compara con el número impreso; sin tolerancia solo se admite su redondeo."""
    tol = tol or 0.5 * 10 ** -decimales(clave) + 1e-9
    assert abs(num(clave) - valor) <= tol, (clave, num(clave), valor)
    vistas.add(clave)
    print(f"{clave:16s} libro {num(clave):>12}   segunda vía {valor:.6f}")


def impresa(clave, valor):
    """Una cuenta hecha con los datos impresos debe dar, redondeada, el resultado impreso."""
    assert abs(num(clave) - valor) <= 0.5 * 10 ** -decimales(clave) + 1e-9, ("con los datos impresos", clave, num(clave), valor)
    vistas.add(clave)


def cuadro(nombre):
    """Celdas de un cuadro generado para el libro."""
    limpia = lambda c: c.replace("$", "").replace("{,}", "").replace(r"\,\%", "").strip()
    return [[limpia(c) for c in r.rstrip(" \\").split(" & ")] for r in open(f"../numeros/{nombre}.tex", encoding="utf-8").read().strip().split("\n")]


def celda(texto, valor, tol=None):
    dec = len(texto.split(".")[1]) if "." in texto else 0
    assert abs(float(texto) - valor) <= (tol or 0.5 * 10 ** -dec + 1e-9), (texto, valor)


# ---------------------------------------------------------------- piezas
def q(t, y, f=1.0):
    """Probabilidad de fallecer en un año, desde la columna de supervivientes y multiplicada por f."""
    return min(f * (1 - t.l(y + 1) / t.l(y)), 1.0)


def vive(t, x, n, f=1.0):
    return math.prod(1 - q(t, x + k, f) for k in range(n))


def gastos(G, k):
    """Gastos del principio del año k + 1: comisión y mantenimiento, y además la emisión el primero."""
    return COM * G + ANUAL + ((COM1 - COM) * G + EMISION if k == 0 else 0.0)


def me(G, f, i, t=0):
    """Mejor estimación del temporal por póliza en vigor a los t años: la suma (11.1), término a término."""
    total, vivo = 0.0, 1.0
    for k in range(t, PLAZO):
        qk = q(H, X + k, f)
        total += vivo * ((gastos(G, k) - G) / (1 + i) ** (k - t) + qk * (C + LIQ) / (1 + i) ** (k + 1 - t))
        vivo *= 1 - qk
    return total


def renta(i, f=1.0, t=0):
    """Renta vitalicia anticipada de $1 para una mujer de 65 + t años: suma directa de los pagos esperados."""
    return sum(vive(M, XR + t, k, f) / (1 + i) ** k for k in range(106 - XR - t))


def junto(a, b, rho):
    """Capital conjunto de dos riesgos."""
    return math.sqrt(a * a + b * b + 2 * rho * a * b)


def vp(serie, i):
    """Valor presente de importes pagados al final de los años 1, 2, ..."""
    return sum(s / (1 + i) ** k for k, s in enumerate(serie, start=1))


def Phi(z, pasos=20_000):
    """Función de distribución normal: regla de Simpson sobre la densidad."""
    a, h = -9.0, (z + 9.0) / pasos
    f = lambda u: math.exp(-u * u / 2) / math.sqrt(2 * math.pi)
    return h / 3 * (f(a) + f(z) + sum((4 if j % 2 else 2) * f(a + j * h) for j in range(1, pasos)))


def raiz(f, a, b):
    """Bisección."""
    fa = f(a)
    for _ in range(200):
        m = (a + b) / 2
        if (f(m) > 0) == (fa > 0):
            a = m
        else:
            b = m
    return (a + b) / 2


def medicion(G, f=MORT, margen=MARGEN, i=TASA):
    """El grupo por póliza emitida, de 0 a n: el margen sale de su forma cerrada y el resultado, de lo que se libera."""
    vig = [vive(H, X, t, f) for t in AÑOS]
    ME = [vig[t] * me(G, f, i, t) for t in AÑOS]
    AR = [vig[t] * (me(G, f * (1 + margen), i, t) - me(G, f, i, t)) for t in AÑOS]
    fc0 = ME[0] + AR[0]
    msc0, perdida = max(-fc0, 0.0), max(fc0, 0.0)
    U = [sum(vig[k:PLAZO]) for k in AÑOS]                                     # unidades de cobertura que faltan
    MSC = [msc0 * (1 + i) ** k * U[k] / U[0] for k in AÑOS]
    lib = [0.0] + [msc0 * (1 + i) ** k * vig[k - 1] / U[0] for k in range(1, PLAZO + 1)]
    res = [-perdida] + [lib[k] + AR[k - 1] * (1 + i) - AR[k] for k in range(1, PLAZO + 1)]
    return dict(vig=vig, ME=ME, AR=AR, MSC=MSC, lib=lib, res=res, U=U, perdida=perdida, pasivo=[a + b + c for a, b, c in zip(ME, AR, MSC)])


# ---------------------------------------------------------------- la prima y las hipótesis
A40 = sum(vive(H, X, k) * q(H, X + k) / (1 + I) ** (k + 1) for k in range(PLAZO))
a40 = sum(vive(H, X, k) / (1 + I) ** k for k in range(PLAZO))
G = ((C + LIQ) * A40 + EMISION + ANUAL * a40) / ((1 - COM) * a40 - (COM1 - COM))      # principio de equivalencia con la base técnica
igual("G", G); assert dato("G") == N6["caso-G2"]
igual("nt", NT); igual("nr", NR); igual("mort", 100 * MORT); igual("tasa", 100 * TASA); igual("margen", 100 * MARGEN)
igual("mort-ar", 100 * MORT * (1 + MARGEN))
D = medicion(G)
vig, ME, AR, MSC, lib, res, pasivo = (D[c] for c in ("vig", "ME", "AR", "MSC", "lib", "res", "pasivo"))
assert abs(pasivo[0]) < 1e-9 and abs(pasivo[PLAZO]) < 1e-9 and D["perdida"] == 0
# la reserva de prima pura con la base técnica, hacia adelante, y el resultado que deja
P = C * A40 / a40
V = [0.0]
for k in range(PLAZO):
    V.append(((V[k] + P) * (1 + I) - q(H, X + k) * C) / (1 - q(H, X + k)))
assert abs(V[PLAZO]) < 1e-6
pura = [vig[k - 1] * ((V[k - 1] + G - gastos(G, k - 1)) * (1 + TASA) - q(H, X + k - 1, MORT) * (C + LIQ)) - vig[k] * V[k] for k in range(1, PLAZO + 1)]

# ---------------------------------------------------------------- el caso
igual("caso-vigor", NT * vig[1]); igual("caso-reserva", V[1]); igual("caso-reserva-m", NT * vig[1] * V[1] / 1e6)
igual("caso-pura", -pura[0]); igual("caso-pura-m", -NT * pura[0] / 1e6)
igual("caso-pasivo", -pasivo[1]); igual("caso-pasivo-m", -NT * pasivo[1] / 1e6); igual("caso-res-m", NT * res[1] / 1e6)
assert dato("caso-reserva") == N7["vt-1"] and dato("caso-pura") == N7["pb-pura-1"]           # las cifras del capítulo 7
sin1 = q(H, X, MORT) * (C + LIQ)
igual("caso-gastos-1", gastos(G, 0)); igual("caso-sin-1", sin1)
flujo1 = (G - gastos(G, 0)) * (1 + TASA) - sin1
igual("caso-flujo-2", -flujo1); igual("caso-res-2", res[1]); igual("caso-pasivo-2", -pasivo[1]); igual("caso-res-local", vig[1] * V[1])
assert abs(flujo1 - vig[1] * V[1] - pura[0]) < 1e-9 and abs(flujo1 - pasivo[1] - res[1]) < 1e-9   # el mismo flujo, dos reservas
# ejercicio 11.1 con los datos impresos
impresa("x11-neto", dato("G") - dato("caso-gastos-1")); impresa("x11-inv", 1.05 * dato("x11-neto"))
impresa("caso-flujo-2", -(dato("x11-inv") - dato("caso-sin-1")))
impresa("caso-pura-2", dato("caso-flujo-2") + dato("caso-res-local")); igual("caso-pura-2", -pura[0], 0.011)
impresa("caso-res-2", -dato("caso-flujo-2") + dato("caso-pasivo-2"))
assert round(dato("caso-pura-2")) == dato("caso-pura")

# ---------------------------------------------------------------- 11.2 mejor estimación y ajuste del riesgo
v = 1 / (1 + TASA)
vp_primas = sum(vig[k] * G * v**k for k in range(PLAZO))
vp_gastos = sum(vig[k] * gastos(G, k) * v**k for k in range(PLAZO))
vp_sin = sum(vig[k] * q(H, X + k, MORT) * (C + LIQ) * v ** (k + 1) for k in range(PLAZO))
igual("vp-primas", vp_primas); igual("vp-gastos", vp_gastos); igual("vp-sin", vp_sin)
igual("me0", -ME[0]); impresa("me0", -(dato("vp-sin") + dato("vp-gastos") - dato("vp-primas")))
assert dato("me0") == N7["pb-vp"] == N6["pb-vp"]                              # el valor de la prueba de beneficio
igual("me0-99", -me(G, MORT * (1 + MARGEN), TASA)); igual("ar0", AR[0]); impresa("ar0", -dato("me0-99") + dato("me0"))
igual("fc0", -(ME[0] + AR[0])); impresa("fc0", dato("me0") - dato("ar0"))
igual("me0-2", -ME[0]); igual("ar0-2", AR[0])

# ---------------------------------------------------------------- 11.3 el margen de servicio contractual
igual("msc0-2", MSC[0]); assert abs(MSC[0] + ME[0] + AR[0]) < 1e-9
igual("unidades", NT * D["U"][0]); igual("lib-1", lib[1]); igual("msc1-2", MSC[1])
impresa("msc-con-1", 1.05 * dato("msc0-2")); impresa("lib-1", dato("msc-con-1") * dato("nt") / dato("unidades"))
igual("msc1-2", dato("msc-con-1") - dato("lib-1"), 0.0051)
igual("ar1-2", AR[1]); igual("ar-lib-1", AR[0] * (1 + TASA) - AR[1]); impresa("ar-con-1", 1.05 * dato("ar0-2"))
igual("ar-lib-1", dato("ar-con-1") - dato("ar1-2"), 0.0051)
igual("res-1", res[1]); igual("res-1", dato("lib-1") + dato("ar-lib-1"), 0.0051); igual("res-1-0", res[1]); igual("res-20", res[PLAZO])
# el resultado, también por el balance: lo que había más el flujo, con sus intereses, menos lo que se paga y lo que queda
for k in range(1, PLAZO + 1):
    balance = (pasivo[k - 1] + vig[k - 1] * (G - gastos(G, k - 1))) * (1 + TASA) - vig[k - 1] * q(H, X + k - 1, MORT) * (C + LIQ) - pasivo[k]
    assert abs(balance - res[k]) < 1e-8, k
for fila, t in zip(cuadro("cap11_medicion"), (0, 1, 4, 10, 15, 20)):
    celda(fila[0], t); celda(fila[1], ME[t]); celda(fila[2], AR[t]); celda(fila[3], MSC[t]); celda(fila[4], pasivo[t])
    assert int(fila[1]) + int(fila[2]) + int(fila[3]) == int(fila[4])                         # las filas suman con las cifras impresas
    if t:
        celda(fila[5], res[t]); celda(fila[6], pura[t - 1])
    else:
        assert not any(ch.isdigit() for ch in "".join(fila[5:]))              # el año 0 no tiene resultado
igual("vp-res", vp(res[1:], TASA)); assert abs(vp(res[1:], TASA) + ME[0]) < 1e-8 and abs(vp(pura, TASA) + ME[0]) < 1e-8
igual("vp10-niif", vp(res[1:], 0.10)); igual("vp10-pura", vp(pura, 0.10))
igual("pasivo-max", max(pasivo)); igual("pasivo-max-anio", pasivo.index(max(pasivo)))

# ---------------------------------------------------------------- 11.4 el capital de solvencia
PEN = PRIMA_R / renta(I)
igual("pen", PEN); assert dato("pen") == N5["anual-m"]                        # la pensión del capítulo 5
igual("activos", ACTIVOS / 1e6); igual("plazo-a", PLAZO_A)


def obligaciones(tasa, ft=MORT, fr=1.0):
    """Mejor estimación de los temporales recién emitidos y de las rentas, en dólares."""
    return NT * me(G, ft, tasa), NR * PEN * renta(tasa, fr)


ME_T, ME_R = obligaciones(TASA)
igual("me-t", -ME_T / 1e6); igual("me-r", ME_R / 1e6); igual("me-r-pol", ME_R / NR); igual("me-total", (ME_T + ME_R) / 1e6)
impresa("me-total", (dato("nr") * dato("me-r-pol") - dato("nt") * dato("me0-2")) / 1e6)
igual("ch-mort", 15); igual("ch-long", 20); igual("corr-ml", 0.25); igual("corr-mv", 0.25)
CS_MORT = obligaciones(TASA, ft=MORT * 1.15)[0] - ME_T
CS_LONG = obligaciones(TASA, fr=0.80)[1] - ME_R
igual("mort-pol", CS_MORT / NT); igual("long-pol", CS_LONG / NR); igual("cs-mort", CS_MORT / 1e6); igual("cs-long", CS_LONG / 1e6)
impresa("cs-mort", dato("nt") * dato("mort-pol") / 1e6); impresa("cs-long", dato("nr") * dato("long-pol") / 1e6)
CS_VIDA = junto(CS_MORT, CS_LONG, -0.25)
igual("cs-vida", CS_VIDA / 1e6); impresa("cs-vida", junto(dato("cs-mort"), dato("cs-long"), -dato("corr-ml")))
impresa("cs-vida-suma", dato("cs-mort") + dato("cs-long"))


def perdida_tasa(cambio, activos=ACTIVOS, plazo=PLAZO_A):
    """Lo que bajan los fondos propios si la tasa cambia: suben las obligaciones y suben los bonos sin cupón."""
    sube_me = sum(obligaciones(TASA + cambio)) - (ME_T + ME_R)
    sube_act = activos * (((1 + TASA) / (1 + TASA + cambio)) ** plazo - 1)
    return sube_me - sube_act, sube_me, sube_act


baja, baja_me, baja_act = perdida_tasa(-0.01)
sube, sube_me, sube_act = perdida_tasa(+0.01)
igual("int-r", (obligaciones(0.04)[1] - ME_R) / 1e6); igual("int-t", (obligaciones(0.04)[0] - ME_T) / 1e6); igual("int-me", baja_me / 1e6)
impresa("int-me", dato("int-r") + dato("int-t"))
igual("int-factor", (1.05 / 1.04) ** 5); igual("int-act", baja_act / 1e6); impresa("int-act", dato("activos") * (dato("int-factor") - 1))
assert abs(obligaciones(0.04)[1] - NR * PRIMA_R) < 1e-6                         # al 4 %, el valor de cada renta es su prima
CS_INT = max(baja, sube, 0.0)
igual("cs-int", CS_INT / 1e6); impresa("cs-int", dato("int-me") - dato("int-act")); igual("int-sube", -sube / 1e6); assert CS_INT == baja
CS = junto(CS_INT, CS_VIDA, 0.25)
igual("cs", CS / 1e6); impresa("cs", junto(dato("cs-int"), dato("cs-vida"), dato("corr-mv")))
impresa("cs-suma", dato("cs-mort") + dato("cs-long") + dato("cs-int")); impresa("cs-ahorro", dato("cs-suma") - dato("cs"))
impresa("cs-ahorro-pct", 100 * dato("cs-ahorro") / dato("cs-suma")); igual("cs-ahorro-pct", 100 * (1 - CS / (CS_MORT + CS_LONG + CS_INT)))
# margen de riesgo: el capital por los riesgos de vida de cada año futuro, con los contratos que sigan en vigor
cs_mort_t = [NT * vig[t] * (me(G, MORT * 1.15, TASA, t) - me(G, MORT, TASA, t)) if t <= PLAZO else 0.0 for t in range(106 - XR + 1)]
cs_long_t = [NR * vive(M, XR, t) * PEN * (renta(TASA, 0.80, t) - renta(TASA, 1.0, t)) for t in range(106 - XR + 1)]
cs_vida_t = [junto(a, b, -0.25) for a, b in zip(cs_mort_t, cs_long_t)]
assert abs(cs_vida_t[0] - CS_VIDA) < 1e-6 and cs_vida_t[-1] == 0
suma_nueva = sum(max(0.96**t, 0.5) * c / 1.05 ** (t + 1) for t, c in enumerate(cs_vida_t))
suma_ant = sum(c / 1.05 ** (t + 1) for t, c in enumerate(cs_vida_t))
MR = 0.0475 * suma_nueva
igual("coc", 4.75); igual("coc-ant", 6); igual("factor", 0.96); igual("suelo", 0.5)
igual("mr-suma", suma_nueva / 1e6); igual("mr", MR / 1e6); impresa("mr", dato("coc") / 100 * dato("mr-suma")); igual("mr-ant", 0.06 * suma_ant / 1e6)
impresa("prov", dato("me-total") + dato("mr"))
FP = ACTIVOS - ME_T - ME_R - MR
igual("fp", FP / 1e6); impresa("fp", dato("activos") - dato("me-total") - dato("mr"))
igual("ratio", 100 * FP / CS); impresa("ratio", 100 * dato("fp") / dato("cs")); impresa("exceso", dato("fp") - dato("cs")); igual("exceso", (FP - CS) / 1e6, 0.0051)
impresa("mcr-min", 0.25 * dato("cs")); impresa("mcr-max", 0.45 * dato("cs")); igual("mcr-min", 0.25 * CS / 1e6); igual("mcr-max", 0.45 * CS / 1e6, 0.0061)

# ---------------------------------------------------------------- 11.5 vigilar las hipótesis
OCURRIDOS = [15, 18, 15, 17, 19]                                              # datos hipotéticos
expuestos = [NT - sum(OCURRIDOS[:k]) for k in range(5)]
esperados = [e * q(H, X + k) for k, e in enumerate(expuestos)]
for k, fila in enumerate(cuadro("cap11_experiencia")):
    celda(fila[0], k + 1); celda(fila[1], X + k); celda(fila[2], expuestos[k]); celda(fila[3], 1000 * q(H, X + k)); celda(fila[4], esperados[k]); celda(fila[5], OCURRIDOS[k])
    celda(fila[4], float(fila[2]) * float(fila[3]) / 1000)                    # cada fila sale de sus datos impresos
ESP, OCU = sum(esperados), sum(OCURRIDOS)
igual("exp-esp", ESP); impresa("exp-esp", sum(float(f[4]) for f in cuadro("cap11_experiencia")))
igual("exp-ocu", OCU); impresa("exp-ocu", sum(float(f[5]) for f in cuadro("cap11_experiencia")))
igual("exp-expuestos", sum(expuestos)); impresa("exp-expuestos", sum(float(f[2]) for f in cuadro("cap11_experiencia")))
igual("exp-R", OCU / ESP); impresa("exp-R", dato("exp-ocu") / dato("exp-esp"))
igual("exp-esp-hip", MORT * ESP); impresa("exp-esp-hip", 0.90 * dato("exp-esp"))
fac = math.exp(1.96 / math.sqrt(OCU))
igual("exp-fac", fac); igual("exp-lo", OCU / ESP / fac); igual("exp-hi", OCU / ESP * fac)
impresa("exp-lo", dato("exp-R") / dato("exp-fac")); impresa("exp-hi", dato("exp-R") * dato("exp-fac"))
assert dato("exp-lo") < 0.90 < 1.0 < dato("exp-hi")                             # caben la hipótesis y la tabla
igual("exp-plena", (1.96 / 0.05) ** 2); igual("exp-Z", math.sqrt(OCU / (1.96 / 0.05) ** 2)); impresa("exp-Z", math.sqrt(dato("exp-ocu") / dato("exp-plena")))
impresa("exp-1Z", 1 - dato("exp-Z")); impresa("exp-nueva", dato("exp-Z") * dato("exp-R") + dato("exp-1Z") * 0.90)
z_ = math.sqrt(OCU / (1.96 / 0.05) ** 2)
igual("exp-nueva", z_ * OCU / ESP + (1 - z_) * MORT, 0.0006)
igual("exp-por-anio", OCU / 5); impresa("exp-anios", dato("exp-plena") / dato("exp-por-anio")); assert abs((1.96 / 0.05) ** 2 / (OCU / 5) - dato("exp-anios")) < 2

# ================================================================ problemas resueltos
# 1. la renta de la mujer de 65 años
a5, a5m = renta(TASA), renta(TASA, 0.90)
igual("r1-valor", PEN * a5); impresa("r1-me", PRIMA_R - dato("r1-valor")); igual("r1-me", PRIMA_R - PEN * a5)
igual("r1-ar", PEN * (a5m - a5)); igual("r1-estres", PEN * a5m, 1.01); impresa("r1-estres", dato("r1-valor") + dato("r1-ar"))
impresa("r1-msc", dato("r1-me") - dato("r1-ar")); igual("r1-msc", PRIMA_R - PEN * a5m, 1.01)
igual("r1-ar4", PEN * renta(I, 0.90) - PRIMA_R)
pagos = sum(vive(M, XR, k) for k in range(106 - XR))
igual("r1-pagos", pagos); impresa("r1-lib", dato("r1-msc") * 1.05 / dato("r1-pagos")); igual("r1-lib", (PRIMA_R - PEN * a5m) * 1.05 / pagos)
impresa("r1-msc-pct", 100 * dato("r1-msc") / PRIMA_R); assert dato("me-r") == round(dato("nr") * dato("r1-valor") / 1e6, 2)

# 2. una prima con descuento
G2 = 0.95 * G
D2 = medicion(G2)
igual("r2-desc", 5); igual("r2-G", G2); impresa("r2-G", 0.95 * dato("G"))
igual("r2-me", -D2["ME"][0]); igual("r2-ar", D2["AR"][0]); igual("r2-fc", D2["ME"][0] + D2["AR"][0]); impresa("r2-fc", dato("r2-ar") - dato("r2-me"))
assert D2["perdida"] > 0 and max(D2["MSC"]) == 0
igual("r2-perdida-m", NT * D2["perdida"] / 1e6); impresa("r2-perdida-m", dato("nt") * dato("r2-fc") / 1e6)
igual("r2-res-1", D2["res"][1]); igual("r2-res-20", D2["res"][PLAZO]); igual("r2-vp-pos", vp(D2["res"][1:], TASA))
assert abs(vp(D2["res"][1:], TASA) - D2["AR"][0]) < 1e-8                        # el valor de los resultados posteriores es el ajuste
igual("r2-me", dato("r2-vp-pos") - dato("r2-fc"), 0.011)
# cuánto bajan los flujos de cumplimiento por cada dólar de prima: una renta con la mortalidad recargada, menos las comisiones
f99 = MORT * (1 + MARGEN)
a99 = sum(vive(H, X, k, f99) * v**k for k in range(PLAZO))
A99 = sum(vive(H, X, k, f99) * q(H, X + k, f99) * v ** (k + 1) for k in range(PLAZO))
por_dolar = (1 - COM) * a99 - (COM1 - COM)
G_LIM = ((C + LIQ) * A99 + EMISION + ANUAL * a99) / por_dolar                  # la prima que deja en cero los flujos de cumplimiento
assert abs(me(G_LIM, f99, TASA)) < 1e-8
igual("r2-por-dolar", por_dolar); impresa("r2-baja", dato("msc0-2") / dato("r2-por-dolar")); impresa("r2-Glim", dato("G") - dato("r2-baja"))
igual("r2-Glim", G_LIM, 0.01); impresa("r2-desc-lim", 100 * dato("r2-baja") / dato("G")); igual("r2-desc-lim", 100 * (1 - G_LIM / G))

# 3. la hipótesis de mortalidad empeora
T3 = 5
def cambio(nueva):
    """Lo que suben la mejor estimación y el ajuste, por póliza emitida, al cambiar la hipótesis a los cinco años."""
    d_me = vig[T3] * (me(G, nueva, TASA, T3) - me(G, MORT, TASA, T3))
    ar_nuevo = vig[T3] * (me(G, nueva * (1 + MARGEN), TASA, T3) - me(G, nueva, TASA, T3))
    return d_me, ar_nuevo - AR[T3]


igual("r3-anio", T3); igual("r3-msc", MSC[T3])
for clave, nueva in (("92", 0.92), ("95", 0.95)):
    d_me, d_ar = cambio(nueva)
    igual(f"r3-me-{clave}", d_me); igual(f"r3-ar-{clave}", d_ar); impresa(f"r3-d-{clave}", dato(f"r3-me-{clave}") + dato(f"r3-ar-{clave}"))
    igual(f"r3-d-{clave}", d_me + d_ar, 0.011)
impresa("r3-msc-92", dato("r3-msc") - dato("r3-d-92")); impresa("r3-perdida", dato("r3-d-95") - dato("r3-msc"))
igual("r3-msc-92", MSC[T3] - sum(cambio(0.92)), 0.011); igual("r3-perdida", sum(cambio(0.95)) - MSC[T3], 0.011)
impresa("r3-perdida-m", dato("nt") * dato("r3-perdida") / 1e6)
igual("r3-limite", 100 * raiz(lambda m: sum(cambio(m)) - MSC[T3], 0.90, 1.0))
igual("r3-lib-antes", lib[T3 + 1]); igual("r3-unid", D["U"][T3] / vig[T3])
impresa("r3-lib-92", dato("r3-msc-92") * 1.05 / dato("r3-unid")); igual("r3-lib-92", (MSC[T3] - sum(cambio(0.92))) * 1.05 * vig[T3] / D["U"][T3], 0.0051)

# 4. el margen de riesgo de un temporal
cs1 = [c / NT for c in cs_mort_t[:PLAZO + 1]]                                 # capital por mortalidad, por póliza emitida
igual("r4-cs-max", max(cs1)); igual("r4-cs-max-anio", cs1.index(max(cs1)))
for fila, t in zip(cuadro("cap11_costo"), (0, 1, 4, 10, 15, 19)):
    celda(fila[0], t); celda(fila[1], cs1[t]); celda(fila[2], 1.05 ** -(t + 1)); celda(fila[3], max(0.96**t, 0.5))
assert float(cuadro("cap11_costo")[0][1]) == dato("mort-pol") and cs1[PLAZO] == 0
s_ant = sum(cs1[t] / 1.05 ** (t + 1) for t in range(PLAZO)); s_nue = sum(max(0.96**t, 0.5) * cs1[t] / 1.05 ** (t + 1) for t in range(PLAZO))
igual("r4-suma-ant", s_ant); igual("r4-suma", s_nue)
impresa("r4-mr-ant", 0.06 * dato("r4-suma-ant")); impresa("r4-mr", 0.0475 * dato("r4-suma")); igual("r4-mr-ant", 0.06 * s_ant); igual("r4-mr", 0.0475 * s_nue)
impresa("r4-baja", 100 * (1 - dato("r4-mr") / dato("r4-mr-ant"))); igual("r4-baja", 100 * (1 - 0.0475 * s_nue / (0.06 * s_ant)))
igual("r4-mr-m", NT * 0.0475 * s_nue / 1e6); assert abs(dato("r4-mr-m") - dato("nt") * dato("r4-mr") / 1e6) < 0.0051

# 5. cuántas rentas conviene tener
vida = lambda rentas: junto(dato("cs-mort"), rentas * dato("long-pol") / 1e6, -0.25)
impresa("r5-n", dato("cs-mort") * 1e6 / (4 * dato("long-pol"))); igual("r5-n", min(range(3_000), key=vida))       # el mínimo, probando una a una
impresa("r5-igual", dato("cs-mort") * 1e6 / (2 * dato("long-pol"))); igual("r5-igual", raiz(lambda n_: vida(n_) - dato("cs-mort"), 500, 3_000), 0.51)
impresa("r5-long", dato("cs-mort") / 4); igual("r5-min", vida(dato("r5-n"))); impresa("r5-min", dato("cs-mort") * dato("r5-raiz"))
igual("r5-raiz", math.sqrt(1 + 1 / 16 - 1 / 8)); impresa("r5-ahorro", dato("cs-mort") - dato("r5-min")); igual("r5-2000", vida(2_000))
assert abs(vida(dato("nr")) - dato("cs-vida")) < 0.006 and dato("cs-vida") - dato("cs-mort") < dato("cs-long") / 10    # las mil rentas añaden aquí mucho menos capital que solas

# 6. el capital por tasa de interés y el plazo de los bonos
igual("r6-me-baja", baja_me / 1e6); igual("r6-me-sube", -sube_me / 1e6); assert dato("r6-me-baja") == dato("int-me")
b9, s9 = perdida_tasa(-0.01, plazo=9), perdida_tasa(+0.01, plazo=9)
igual("r6-act-baja-9", b9[2] / 1e6); igual("r6-act-sube-9", -s9[2] / 1e6)
impresa("r6-act-baja-9", dato("activos") * ((1.05 / 1.04) ** 9 - 1)); impresa("r6-act-sube-9", dato("activos") * (1 - (1.05 / 1.06) ** 9))
igual("r6-baja-9", b9[0] / 1e6); igual("r6-sube-9", s9[0] / 1e6)
impresa("r6-baja-9", dato("r6-me-baja") - dato("r6-act-baja-9")); impresa("r6-sube-9", dato("r6-act-sube-9") - dato("r6-me-sube"))
impresa("r6-int-9", max(dato("r6-baja-9"), dato("r6-sube-9"))); igual("r6-int-9", max(b9[0], s9[0], 0.0) / 1e6)
cs9 = junto(max(b9[0], s9[0], 0.0), CS_VIDA, 0.25)
igual("r6-cs-9", cs9 / 1e6); impresa("r6-cs-9", junto(dato("r6-int-9"), dato("cs-vida"), 0.25)); igual("r6-ratio-9", 100 * FP / cs9)
impresa("r6-ratio-9", 100 * dato("fp") / dato("r6-cs-9")); impresa("xl-ratio-9", dato("r6-ratio-9"))
b11, s11 = perdida_tasa(-0.01, plazo=11), perdida_tasa(+0.01, plazo=11)
assert s11[0] > 0 > b11[0]                                                    # con bonos a 11 años se pierde cuando las tasas suben
igual("r6-sube-11", s11[0] / 1e6); igual("r6-cs-11", junto(s11[0], CS_VIDA, 0.25) / 1e6)
impresa("r6-ahorro", dato("cs") - dato("r6-cs-9")); igual("r6-ahorro", (CS - cs9) / 1e6, 0.0051)
# el plazo que calza: la derivada exacta de los flujos esperados respecto de la tasa
momento = sum(k * NR * PEN * vive(M, XR, k) * v**k for k in range(106 - XR))
momento += sum(NT * vig[k] * (k * (gastos(G, k) - G) * v**k + (k + 1) * q(H, X + k, MORT) * (C + LIQ) * v ** (k + 1)) for k in range(PLAZO))
igual("r6-plazo", momento / ACTIVOS)

# 7. la experiencia de una cartera mayor
E7, D7 = 612.4, 524
igual("r7-esp", E7); igual("r7-ocu", D7); igual("r7-R", D7 / E7); igual("r7-fac", math.exp(1.96 / math.sqrt(D7)))
impresa("r7-lo", dato("r7-R") / dato("r7-fac")); impresa("r7-hi", dato("r7-R") * dato("r7-fac"))
igual("r7-lo", D7 / E7 / math.exp(1.96 / math.sqrt(D7)), 0.0006); igual("r7-hi", D7 / E7 * math.exp(1.96 / math.sqrt(D7)), 0.0006)
assert dato("r7-lo") < 0.90 < dato("r7-hi") < 1                                 # la tabla queda fuera; la hipótesis, dentro
impresa("r7-Z", math.sqrt(dato("r7-ocu") / dato("exp-plena"))); impresa("r7-1Z", 1 - dato("r7-Z"))
impresa("r7-nueva", dato("r7-Z") * dato("r7-R") + dato("r7-1Z") * 0.90); impresa("r7-veces", dato("r7-ocu") / dato("exp-ocu"))
D7_ = medicion(G, f=dato("r7-nueva"))
igual("r7-fc", -(D7_["ME"][0] + D7_["AR"][0]) + (ME[0] + AR[0])); igual("r7-msc", D7_["MSC"][0]); impresa("r7-msc", dato("msc0-2") + dato("r7-fc"))
assert dato("r7-msc") / dato("msc0-2") > 1 + 2 / 3 and abs(100 * (0.90 - dato("r7-nueva")) - 2.5) < 0.2       # dos puntos y medio; más de dos tercios

# 8. a qué nivel de confianza equivale el ajuste: media y varianza del costo de una póliza, año por año hacia atrás
m1, m2, S = 0.0, 0.0, C + LIQ
for k in range(PLAZO - 1, -1, -1):
    c, qk = gastos(G, k) - G, q(H, X + k, MORT)
    sigue1, sigue2 = qk * S + (1 - qk) * m1, qk * S**2 + (1 - qk) * m2
    m1, m2 = c + v * sigue1, c * c + 2 * c * v * sigue1 + v * v * sigue2
assert abs(m1 - ME[0]) < 1e-8
dt = math.sqrt(m2 - m1**2)
igual("r8-dt", dt); impresa("r8-dt-cartera", dato("r8-dt") / math.sqrt(dato("nt"))); impresa("r8-z", dato("ar0") / dato("r8-dt-cartera"))
igual("r8-nivel", 100 * Phi(dato("r8-z"))); igual("r8-error", 100 / math.sqrt(OCU)); igual("r8-ln", 100 * math.log(1.10))
impresa("r8-z2", dato("r8-ln") / dato("r8-error")); igual("r8-nivel2", 100 * Phi(dato("r8-z2")))
impresa("r8-dt-par", dato("ar0") * dato("r8-error") / dato("r8-ln")); impresa("r8-dt-total", math.hypot(dato("r8-dt-par"), dato("r8-dt-cartera")))
impresa("r8-z3", dato("ar0") / dato("r8-dt-total")); igual("r8-nivel3", 100 * Phi(dato("r8-z3")))
impresa("r8-dt-mil", dato("r8-dt") / math.sqrt(1000)); impresa("r8-z-mil", dato("ar0") / dato("r8-dt-mil")); igual("r8-mil", 100 * Phi(dato("r8-z-mil")))
assert abs(Phi(1.96) - 0.975) < 1e-4 and abs(Phi(0.0) - 0.5) < 1e-9

# ================================================================ ejercicios de sección
# 11.2 diez años después, con otra tasa y con otro margen
T2 = 10
x50 = X + T2
igual("x21-primas", sum(vive(H, x50, j, MORT) * G * v**j for j in range(PLAZO - T2)))
igual("x21-gastos", sum(vive(H, x50, j, MORT) * gastos(G, T2 + j) * v**j for j in range(PLAZO - T2)))
igual("x21-sin", sum(vive(H, x50, j, MORT) * q(H, x50 + j, MORT) * (C + LIQ) * v ** (j + 1) for j in range(PLAZO - T2)))
impresa("x21-me", dato("x21-sin") + dato("x21-gastos") - dato("x21-primas")); igual("x21-me", me(G, MORT, TASA, T2), 0.6)
# con la base técnica es la reserva de prima bruta: aquí, hacia adelante desde la emisión
VG = 0.0
for k in range(T2):
    VG = ((VG + G - gastos(G, k)) * (1 + I) - q(H, X + k) * (C + LIQ)) / (1 - q(H, X + k))
igual("x21-tabla4", VG); assert dato("x21-tabla4") == N7["vg-t-10"] and abs(VG - me(G, 1.0, I, T2)) < 1e-6
igual("x21-90-4", me(G, MORT, I, T2)); impresa("x21-por-mort", dato("x21-tabla4") - dato("x21-90-4")); impresa("x21-por-tasa", dato("x21-90-4") - dato("x21-me"))
assert dato("x21-por-mort") + dato("x21-por-tasa") == N7["vg-t-10"] - dato("x21-me")
igual("x22-me4", -me(G, MORT, 0.04)); igual("x22-me6", -me(G, MORT, 0.06)); assert dato("x22-me4") < dato("me0") < dato("x22-me6")
igual("x23-margen", 5); igual("x23-me", -me(G, MORT * 1.05, TASA)); impresa("x23-ar", dato("me0") - dato("x23-me")); impresa("x23-msc", dato("x23-me"))
igual("x23-ar", me(G, MORT * 1.05, TASA) - ME[0], 0.6); impresa("x23-mitad", dato("ar0") / 2); assert abs(dato("x23-ar") - dato("x23-mitad")) <= 1
# 11.3 el segundo año, un grupo a tres años y un descuento del 10 %
igual("x31-vigor", NT * vig[1]); impresa("x31-unid", dato("unidades") - dato("nt")); igual("x31-unid", NT * D["U"][1], 0.51)
impresa("x31-con", 1.05 * dato("msc1-2")); impresa("x31-lib", dato("x31-con") * dato("x31-vigor") / dato("x31-unid")); impresa("x31-msc", dato("x31-con") - dato("x31-lib"))
igual("x31-lib", lib[2], 0.006); igual("x31-msc", MSC[2], 0.006); assert dato("x31-lib") > dato("lib-1")
for k in (1, 2, 3):                                                           # unidades iguales: un tercio del margen, con sus intereses
    igual(f"x32-lib-{k}", 300 * 1.05**k / 3); assert abs(dato(f"x32-lib-{k}") / 1.05**k - 100) < 0.005
igual("x32-msc-1", 300 * 1.05 - 105); impresa("x32-lib-2", dato("x32-msc-1") * 1.05 / 2); impresa("x32-lib-3", dato("x32-lib-2") * 1.05)
D10 = medicion(0.9 * G)
igual("x33-G", 0.9 * G); igual("x33-me", -D10["ME"][0]); igual("x33-ar", D10["AR"][0])
impresa("x33-fc", dato("x33-ar") - dato("x33-me")); igual("x33-fc", D10["perdida"])
impresa("x33-perdida-m", dato("nt") * dato("x33-fc") / 1e6); impresa("x33-espera-m", dato("nt") * dato("x33-me") / 1e6); impresa("x33-ar-m", dato("nt") * dato("x33-ar") / 1e6)
igual("x33-perdida-m", NT * D10["perdida"] / 1e6); igual("x33-espera-m", -NT * D10["ME"][0] / 1e6); assert round(dato("x33-ar-m") - dato("x33-perdida-m"), 2) == dato("x33-espera-m")
# 11.4 tres riesgos, un dividendo y otras correlaciones
igual("x41-raiz", 4**2 + 3**2 + 2**2 + 2 * 0.25 * 4 * 3 + 2 * 0.5 * 3 * 2 + 0); igual("x41-cs", math.sqrt(41)); impresa("x41-ahorro", 9 - dato("x41-cs"))
igual("x42-min", 130); impresa("x42-fp", 1.30 * dato("cs")); impresa("x42-div", dato("fp") - dato("x42-fp"))


def ratio_con_dividendo(d):
    """Ratio de solvencia si se reparten d dólares en bonos: bajan los fondos propios y cambia el capital por tasa."""
    cap = max(perdida_tasa(-0.01, activos=ACTIVOS - d)[0], perdida_tasa(+0.01, activos=ACTIVOS - d)[0], 0.0)
    return (FP - d) / junto(cap, CS_VIDA, 0.25)


igual("x42-ratio", 100 * ratio_con_dividendo(1e6 * dato("x42-div"))); igual("x42-div-ex", raiz(lambda d: ratio_con_dividendo(d) - 1.30, 0.0, 5e6) / 1e6)
assert dato("x42-ratio") < dato("x42-min") and dato("x42-div-ex") < dato("x42-div") < dato("exceso")
impresa("x43-cero", junto(dato("cs-mort"), dato("cs-long"), 0.0)); impresa("x43-uno", junto(dato("cs-mort"), dato("cs-long"), 1.0))
assert dato("x43-uno") == dato("cs-vida-suma") and dato("cs-vida") < dato("x43-cero") < dato("x43-uno")
# 11.5 otra cartera
igual("x51-esp", 240.0); igual("x51-ocu", 204); igual("x51-R", 204 / 240); igual("x51-fac", math.exp(1.96 / math.sqrt(204)))
impresa("x51-lo", dato("x51-R") / dato("x51-fac")); impresa("x51-hi", dato("x51-R") * dato("x51-fac")); assert dato("x51-lo") < 0.90 < dato("x51-hi") < 1
impresa("x52-Z", math.sqrt(dato("x51-ocu") / dato("exp-plena"))); impresa("x52-1Z", 1 - dato("x52-Z")); impresa("x52-nueva", dato("x52-Z") * dato("x51-R") + dato("x52-1Z") * 0.95)
assert 1 / 3 < (0.95 - dato("x52-nueva")) / (0.95 - dato("x51-R")) < 0.4       # algo más de un tercio del camino
# la hoja de Excel
D20 = medicion(G, margen=0.20)
igual("xl-ar20", D20["AR"][0]); igual("xl-fc20", D20["ME"][0] + D20["AR"][0]); igual("xl-res1-20", D20["res"][1]); assert D20["perdida"] > 0 and dato("xl-ar20") / dato("ar0-2") > 1.9

# ================================================================ problemas propuestos del final
a6, a6m = renta(0.06), renta(0.06, 0.90)
igual("x62-valor", PEN * a6); igual("x62-ar", PEN * (a6m - a6)); impresa("x62-me", PRIMA_R - dato("x62-valor")); impresa("x62-msc", dato("x62-me") - dato("x62-ar"))
impresa("x62-estres", dato("x62-valor") + dato("x62-ar")); igual("x62-estres", PEN * a6m, 1.01); igual("x62-msc", PRIMA_R - PEN * a6m, 1.01)
impresa("x62-con", 1.06 * dato("x62-msc")); impresa("x62-lib", dato("x62-con") / dato("r1-pagos")); igual("x62-lib", 1.06 * (PRIMA_R - PEN * a6m) / pagos, 0.6)
impresa("x62-msc-pct", 100 * dato("x62-msc") / PRIMA_R); assert dato("x62-msc-pct") > 2 * dato("r1-msc-pct")
caps = [100.0, 80.0, 60.0, 40.0, 20.0]
for t, c in enumerate(caps):
    igual(f"x63-d{t}", c / 1.05 ** (t + 1)); igual(f"x63-f{t}", max(0.96**t, 0.5)); igual(f"x63-n{t}", max(0.96**t, 0.5) * c / 1.05 ** (t + 1))
igual("x63-suma-ant", sum(c / 1.05 ** (t + 1) for t, c in enumerate(caps))); impresa("x63-suma-ant", sum(dato(f"x63-d{t}") for t in range(5)))
igual("x63-suma-nue", sum(max(0.96**t, 0.5) * c / 1.05 ** (t + 1) for t, c in enumerate(caps))); impresa("x63-suma-nue", sum(dato(f"x63-n{t}") for t in range(5)))
impresa("x63-ant", 0.06 * dato("x63-suma-ant")); impresa("x63-nue", 0.0475 * dato("x63-suma-nue")); impresa("x63-baja", 100 * (1 - dato("x63-nue") / dato("x63-ant")))
assert 100 * (1 - 0.0475 / 0.06) > 20                                         # casi toda la baja viene de la tasa
impresa("x64-mort", dato("cs-mort") * 12.5 / 15); impresa("x64-long", dato("cs-long") * 17.5 / 20); impresa("x64-vida", junto(dato("x64-mort"), dato("x64-long"), -0.25))
ics_m, ics_l = obligaciones(TASA, ft=MORT * 1.125)[0] - ME_T, obligaciones(TASA, fr=1 - 0.175)[1] - ME_R       # sin suponer proporcionalidad
igual("x64-mort-ex", ics_m / 1e6); igual("x64-long-ex", ics_l / 1e6); igual("x64-vida-ex", junto(ics_m, ics_l, -0.25) / 1e6)

faltan = sorted(set(N.V) - vistas)
print(len(vistas), "de", len(N.V), "comprobadas. Sin segunda vía:", ", ".join(faltan) or "ninguna")

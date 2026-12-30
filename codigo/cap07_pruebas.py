"""Comprueba por una segunda vía los resultados del capítulo 7. Las reservas se obtienen aquí como un fondo que avanza
año por año desde cero, o con seguros y rentas calculados por recursión desde q(x); los ejemplos y los ejercicios se
repiten con los datos impresos, y la simulación se contrasta con la distribución exacta. No usa primas.py ni seguros.py."""
import math

import numpy as np

from cap02_numeros import GRUPO
from cap07_numeros import N
from mortalidad import iess2020

H, M = iess2020("h"), iess2020("m")
num = N.__getitem__
dato = num                                             # el número tal como está impreso
I = 0.04
v, d = 1 / 1.04, 0.04 / 1.04
vistas = set()


def decimales(clave):
    texto = N.V[clave].replace("{,}", "")
    return len(texto.split(".")[1]) if "." in texto else 0


def igual(clave, valor, tol=None):
    """Compara con el número impreso; sin tolerancia solo se admite su redondeo."""
    tol = tol or 0.5 * 10 ** -decimales(clave) + 1e-9
    assert abs(num(clave) - valor) <= tol, (clave, num(clave), valor)
    vistas.add(clave)
    print(f"{clave:16s} libro {num(clave):>12}   segunda vía {valor:.5f}")


def impresa(clave, valor):
    """Una cuenta hecha con los datos impresos debe dar, redondeada, el resultado impreso."""
    assert abs(num(clave) - valor) <= 0.5 * 10 ** -decimales(clave) + 1e-9, ("con los datos impresos", clave, num(clave), valor)


def cuadro(nombre):
    """Celdas numéricas de un cuadro generado para el libro."""
    limpia = lambda c: c.replace("$", "").replace("{,}", "").replace(r"\,\%", "").strip()
    return [[limpia(c) for c in r.rstrip(" \\").split(" & ")] for r in open(f"../numeros/{nombre}.tex", encoding="utf-8").read().strip().split("\n")]


def celda(texto, valor):
    dec = len(texto.split(".")[1]) if "." in texto else 0
    assert abs(float(texto) - valor) <= 0.5 * 10 ** -dec + 1e-9, (texto, valor)


# ---------------------------------------------------------------- piezas, todas por recursión hacia atrás desde q(x)
def q(t, y):
    return 1 - t.l(y + 1) / t.l(y) if y < 105 else 1.0                       # desde la columna de supervivientes


def seguro(t, x, n=None, i=I, fallecimiento=1.0, vida=0.0):
    """Valor de un seguro: paga `fallecimiento` al final del año del fallecimiento y `vida` si llega vivo al final de n años."""
    n = 106 - x if n is None else n
    V, w = vida, 1 / (1 + i)
    for y in range(x + n - 1, x - 1, -1):
        V = w * (q(t, y) * fallecimiento + (1 - q(t, y)) * V)
    return V


def renta(t, x, n=None, i=I, m=1):
    """Renta anticipada de 1 al año en m pagos, n años como mucho; dentro del año, valores en línea recta."""
    n = 106 - x if n is None else n
    a, w = 0.0, 1 / (1 + i)
    for y in range(x + n - 1, x - 1, -1):
        p = 1 - q(t, y)
        a = sum(1 - (j / m) * (1 - w * p) for j in range(m)) / m + w * p * a
    return a


def E(t, n, x, i=I):
    return math.prod((1 - q(t, y)) / (1 + i) for y in range(x, x + n))


def vive(t, x, k):
    return t.l(x + k) / t.l(x)


GASTOS = dict(c1=0.50, c2=0.05, emision=120.0, anual=30.0, liq=200.0)        # los del capítulo 6


def bruta(t, x, n, capital, vida=0.0, i=I, c1=0.50, c2=0.05, emision=120.0, anual=30.0, liq=200.0):
    """Prima bruta anual despejada de la ecuación de equivalencia con gastos."""
    prest = seguro(t, x, n, i, capital, vida)
    fijos = liq * seguro(t, x, n, i) + emision + anual * renta(t, x, n, i)
    return (prest + fijos) / ((1 - c2) * renta(t, x, n, i) - (c1 - c2))


def avanzar(t, x, n, P, capital, vida=0.0, pagos=None, i=I, c1=0.0, c2=0.0, emision=0.0, anual=0.0, liq=0.0):
    """Reserva al final de cada año, vista como el fondo por póliza en vigor: empieza en cero y avanza con la recursión."""
    pagos = n if pagos is None else pagos
    V = [0.0]
    for k in range(n):
        qy = q(t, x + k)
        prima = P if k < pagos else 0.0
        gastos = c2 * prima + anual + ((c1 - c2) * P + emision if k == 0 else 0.0)
        fondo = (V[-1] + prima - gastos) * (1 + i) - qy * (capital + liq)
        V.append(fondo / (1 - qy) if qy < 1 else 0.0)
    return np.array(V)


# ================================================================ el caso
X, n, C, T0 = 40, 20, 80_000, 10
A_t, a_t = seguro(H, X, n), renta(H, X, n)
A40, a40, A50, a50, A65, a65 = seguro(H, 40), renta(H, 40), seguro(H, 50), renta(H, 50), seguro(H, 65), renta(H, 65)
P_t, P_v, P_m, P_20 = C * A_t / a_t, C * A40 / a40, C * seguro(H, X, n, vida=1.0) / a_t, C * A40 / a_t
G_t, G_m, G_v = bruta(H, X, n, C), bruta(H, X, n, C, vida=C), bruta(H, X, None, C)
W_t, W_m = avanzar(H, X, n, P_t, C), avanzar(H, X, n, P_m, C)
W_v, W_20 = avanzar(H, X, 60, P_v, C), avanzar(H, X, 60, P_20, C, pagos=20)   # hasta los 100 años: después el redondeo se amplifica
WG_t, WG_m, WG_v = avanzar(H, X, n, G_t, C, **GASTOS), avanzar(H, X, n, G_m, C, **GASTOS), avanzar(H, X, 60, G_v, C, **GASTOS)
assert abs(W_t[n]) < 1e-6 and abs(W_m[n] - C) < 1e-6 and abs(WG_t[n]) < 1e-6 and abs(WG_m[n] - C) < 1e-6   # el fondo termina en el pago final
igual("caso-pagado-t", T0 * G_t); igual("caso-pagado-m", T0 * G_m); igual("caso-G-m", G_m)
igual("v10-t", W_t[T0]); igual("v10-t2", W_t[T0]); igual("v10-m", W_m[T0]); igual("v10-m2", W_m[T0]); igual("v10-v", W_v[T0]); igual("v10-v2", W_v[T0]); igual("v10-20", W_20[T0])
igual("P-t", P_t); igual("P-v", P_v); igual("P-m", P_m); igual("P-20", P_20)
impresa("caso-pagado-t", 10 * num("G-t")); impresa("caso-pagado-m", 10 * num("G-m"))

# 7.1 mirar hacia adelante
A1, a1 = seguro(H, 50, 10), renta(H, 50, 10)
igual("e1-A", A1); igual("e1-a", a1); igual("e1-prest", C * A1); igual("e1-primas", P_t * a1)
assert abs(C * A1 - P_t * a1 - W_t[T0]) < 1e-6                                # prospectiva y fondo coinciden
impresa("e1-prest", C * dato("e1-A")); impresa("e1-primas", dato("P-t") * dato("e1-a")); impresa("v10-t", C * dato("e1-A") - dato("P-t") * dato("e1-a"))
impresa("v10-t", dato("e1-prest") - dato("e1-primas"))
for r in cuadro("cap07_reservas"):
    t_ = int(r[0])
    for texto, valor in zip(r[1:], (W_t[t_], W_v[t_], W_20[t_], W_m[t_])):
        celda(texto, valor)
igual("vt-max", W_t.max()); igual("vt-max-anio", int(W_t.argmax())); igual("vt-19", W_t[19]); igual("vm-1", W_m[1]); igual("vt-1", W_t[1])
igual("vv-20", W_v[20]); igual("v20-20", W_20[20]); igual("vv-65", W_v[25]); igual("vv-mitad-edad", X + min(k for k in range(61) if W_v[k] >= C / 2))
assert abs(W_20[20] - C * seguro(H, 60)) < 1e-6                               # pagada la póliza, la reserva es el valor del seguro
igual("a40", a40); igual("a50", a50); igual("A40", A40); igual("A50", A50); igual("v10-v-u", 1 - a50 / a40)
igual("Px40", A40 / a40); igual("Px50", A50 / a50); igual("Px50-C", C * A50 / a50); igual("Px-dif", C * (A50 / a50 - A40 / a40))
impresa("v10-v", C * (1 - dato("a50") / dato("a40"))); impresa("v10-v", C * dato("v10-v-u")); impresa("v10-v", dato("Px-dif") * dato("a50"))
impresa("Px-dif", dato("Px50-C") - dato("P-v"))
igual("am40", a_t); igual("v10-m-u", 1 - a1 / a_t)
assert abs(C * (A50 - A40) / (1 - A40) - W_v[T0]) < 1e-6 and abs(C * (1 - a1 / a_t) - W_m[T0]) < 1e-6

# 7.2 mirar hacia atrás
A2, a2, E2 = seguro(H, X, 10), renta(H, X, 10), E(H, 10, X)
igual("e2-A", A2); igual("e2-a", a2); igual("e2-E", E2); igual("e2-cobrado", P_t * a2); igual("e2-pagado", C * A2); igual("e2-queda", P_t * a2 - C * A2)
impresa("v10-t", (dato("P-t") * dato("e2-a") - C * dato("e2-A")) / dato("e2-E"))
# el fondo de 1,000 pólizas, con los supervivientes de la tabla
viv = np.array([1_000 * vive(H, X, k) for k in range(n + 1)])
F, fila = [0.0], {}
for k in range(n):
    primas = viv[k] * P_t; inte = (F[-1] + primas) * I; sin = (viv[k] - viv[k + 1]) * C
    F.append(F[-1] + primas + inte - sin)
    fila[k + 1] = (viv[k], primas / 1e3, inte / 1e3, sin / 1e3, abs(F[-1]) / 1e3, viv[k + 1], abs(F[-1] / viv[k + 1]))
    assert abs(F[-1] / viv[k + 1] - W_t[k + 1]) < 1e-6
for r in cuadro("cap07_fondo"):
    for texto, valor in zip(r[1:], fila[int(r[0])]):
        celda(texto, valor)
F = np.array(F)
igual("fondo-1", F[1] / 1e3); igual("fondo-max", F.max() / 1e6); igual("fondo-max-anio", int(F.argmax())); igual("fondo-vivos1", viv[1])
igual("fondo-primas1", fila[1][1]); igual("fondo-int1", fila[1][2]); igual("fondo-sin1", fila[1][3])
igual("fondo-fallecimientos", 1_000 - viv[n]); igual("fondo-pagado", (1_000 - viv[n]) * C / 1e6)
# con las cifras del cuadro: primas más intereses menos siniestros, y el reparto entre las pólizas que siguen
c = cuadro("cap07_fondo")[0]
assert abs(float(c[2]) + float(c[3]) - float(c[4]) - float(c[5])) < 0.11 and abs(1e3 * float(c[5]) / float(c[6]) - float(c[7])) < 0.6

# 7.3 de un año al siguiente
q50, q40 = q(H, 50), q(H, 40)
igual("q50", q50); igual("q50-8", q50); igual("p50", 1 - q50); igual("e3-fondo", (W_t[T0] + P_t) * 1.04); igual("e3-sin", C * q50); igual("e3-V11", W_t[11]); igual("v11-t", W_t[11])
impresa("e3-fondo", (dato("v10-t2") + dato("P-t")) * 1.04); impresa("e3-sin", C * dato("q50-8")); impresa("e3-V11", (dato("e3-fondo") - dato("e3-sin")) / (1 - dato("q50-8")))
assert abs(C * seguro(H, 51, 9) - P_t * renta(H, 51, 9) - W_t[11]) < 1e-6      # la del año 11, por el método prospectivo


def partes(t, x, W, P, capital, plazo):
    """Capital en riesgo, prima de riesgo y prima de ahorro de cada año, con las reservas del fondo."""
    riesgo = np.array([v * q(t, x + k) * (capital - W[k + 1]) for k in range(plazo)])
    return capital - W[1:plazo + 1], riesgo, P - riesgo


CR_t, RI_t, AH_t = partes(H, X, W_t, P_t, C, n); CR_m, RI_m, AH_m = partes(H, X, W_m, P_m, C, n); CR_v, RI_v, AH_v = partes(H, X, W_v, P_v, C, 59)
assert np.allclose(AH_t, v * W_t[1:] - W_t[:-1]) and np.allclose(AH_m, v * W_m[1:] - W_m[:-1])   # el ahorro es lo que crece la reserva descontada
for r in cuadro("cap07_ahorro"):
    k = int(r[0])
    for texto, valor in zip(r[1:], (W_t[k - 1], AH_t[k - 1], RI_t[k - 1], CR_t[k - 1], W_m[k - 1], AH_m[k - 1], RI_m[k - 1], CR_m[k - 1])):
        celda(texto, valor)
igual("ah-t-1", AH_t[0]); igual("ri-t-1", RI_t[0]); igual("ah-m-1", AH_m[0]); igual("ri-m-1", RI_m[0]); igual("ri-m-pct", 100 * RI_m[0] / P_m)
igual("ah-t-neg", 1 + min(k for k in range(n) if AH_t[k] < 0)); igual("ah-t-20", -AH_t[19]); igual("ri-t-20", RI_t[19]); igual("cr-m-10", CR_m[9]); igual("cr-t-10", CR_t[9])
igual("ri-m-max", RI_m.max()); igual("ri-m-max-anio", 1 + int(RI_m.argmax()))
igual("e3-inicio", W_t[T0] + P_t); igual("e3-media", 0.5 * (W_t[T0] + P_t) + 0.5 * W_t[11])
impresa("e3-media", 0.5 * (dato("v10-t2") + dato("P-t")) + 0.5 * dato("e3-V11"))

# 7.4 reservas con gastos
e1, e2 = 150 + 0.50 * G_t, 30 + 0.05 * G_t
igual("G-t", G_t); igual("G-m", G_m); igual("e4-gastos1", e1); igual("e4-gastos", e2); igual("q40", q40); igual("p40", 1 - q40); igual("e4-cap", C + 200)
igual("vg-t-1", WG_t[1]); igual("vg-t-1-abs", -WG_t[1]); igual("vg-t-2", WG_t[2]); igual("vg-m-1", WG_m[1]); igual("vg-t-10", WG_t[T0]); igual("vg-t-10-2", WG_t[T0])
igual("vg-t-11", WG_t[11]); igual("vg-t-11-2", WG_t[11]); igual("vg-m-10", WG_m[T0]); igual("vg-v-1", WG_v[1])
impresa("e4-gastos1", 150 + 0.50 * dato("G-t")); impresa("e4-gastos", 30 + 0.05 * dato("G-t"))
impresa("vg-t-1", ((dato("G-t") - dato("e4-gastos1")) * 1.04 - dato("q40") * 80_200) / dato("p40"))
# por el método prospectivo: prestaciones, liquidaciones y gastos futuros menos el 95 % de las primas brutas futuras
prosp = lambda G, vida, t_: (C + 200) * seguro(H, X + t_, n - t_) + vida * E(H, n - t_, X + t_) + 30 * renta(H, X + t_, n - t_) - 0.95 * G * renta(H, X + t_, n - t_)
for t_ in range(1, n):
    assert abs(prosp(G_t, 0.0, t_) - WG_t[t_]) < 1e-6 and abs(prosp(G_m, C, t_) - WG_m[t_]) < 1e-6
for r in cuadro("cap07_bruta"):
    t_ = int(r[0])
    for texto, valor in zip(r[1:], (W_t[t_], WG_t[t_], W_t[t_] - WG_t[t_], W_m[t_], WG_m[t_], W_m[t_] - WG_m[t_])):
        celda(texto, valor)
ini = 120 + 0.45 * G_t
igual("ini", ini); igual("ini-0", ini); igual("alfa", ini / a_t); igual("dif-1", W_t[1] - WG_t[1]); igual("dif-10", W_t[T0] - WG_t[T0]); igual("dif-m-1", W_m[1] - WG_m[1])
igual("ini-m", 120 + 0.45 * G_m); igual("vg-neg-hasta", sum(1 for t_ in range(1, n) if WG_t[t_] < 0))
impresa("ini", 120 + 0.45 * dato("G-t")); impresa("alfa", dato("ini") / dato("am40"))
assert abs(WG_t[T0] - (1.0025 * W_t[T0] - ini / a_t * a1)) < 1e-6              # la fórmula del ejercicio 7.10

# 7.5 el resultado de un año y sus fuentes: 1,000 temporales en su año 11
base, riesgo = WG_t[T0] + G_t - e2, C + 200 - WG_t[11]
directo = lambda fallecimientos, gana, mant, n_=1_000, V0=WG_t[T0], V1=WG_t[11], G=G_t: n_ * (V0 + G - mant - 0.05 * G) * (1 + gana) - fallecimientos * (C + 200) - (n_ - fallecimientos) * V1
igual("f-base", base); igual("f-riesgo", riesgo); igual("f-esp", 1_000 * q50); igual("f-esp1", 1_000 * q50)
igual("f-int", (directo(3, 0.052, 30) - directo(3, 0.04, 30)) / 1e3)           # cada fuente, cambiando una sola cosa
igual("f-mort", (directo(3, 0.04, 30) - directo(1_000 * q50, 0.04, 30)) / 1e3)
igual("f-gas", (directo(3, 0.052, 34) - directo(3, 0.052, 30)) / 1e3); igual("f-gas-abs", -(directo(3, 0.052, 34) - directo(3, 0.052, 30)) / 1e3)
igual("f-total", directo(3, 0.052, 34) / 1e3); igual("f-primas", 1_000 * G_t / 1e3); igual("f-riesgo-mil", riesgo / 1e3)
assert abs(directo(1_000 * q50, 0.04, 30)) < 1e-5                              # si todo ocurre como en la base técnica, no sobra ni falta
impresa("f-base", dato("vg-t-10-2") + dato("G-t") - dato("e4-gastos")); impresa("f-riesgo", 80_200 - dato("vg-t-11-2"))
impresa("f-int", 1_000 * (0.052 - 0.04) * dato("f-base") / 1e3); impresa("f-mort", (dato("f-esp") - 3) * dato("f-riesgo") / 1e3); impresa("f-gas", 1_000 * (30 - 34) * 1.052 / 1e3)
impresa("f-total", dato("f-int") + dato("f-mort") + dato("f-gas"))
igual("f5-mort", -(directo(5, 0.04, 30) - directo(1_000 * q50, 0.04, 30)) / 1e3); igual("f5-total", -directo(5, 0.052, 34) / 1e3)
impresa("f5-total", -(dato("f-total") - 2 * dato("f-riesgo") / 1e3))
una_m = dict(n_=1, V0=WG_m[T0], V1=WG_m[11], G=G_m)
igual("f-m-int", directo(q50, 0.05, 30, **una_m) - directo(q50, 0.04, 30, **una_m)); igual("f-m-mort", directo(0.9 * q50, 0.04, 30, **una_m))
igual("f-t-int", directo(q50, 0.05, 30, n_=1) - directo(q50, 0.04, 30, n_=1)); igual("f-t-mort", directo(0.9 * q50, 0.04, 30, n_=1))


# la prueba de beneficio con reservas: cuentas de una generación de pólizas, con mortalidad del 90 % e interés del 5 %
def generacion(W, mort=0.90, gana=0.05):
    vigor, res = 1.0, []
    for k in range(n):
        qy = mort * q(H, X + k)
        gastos = e2 + (ini if k == 0 else 0.0)
        final = vigor * (1 - qy) * W[k + 1] if k < n - 1 else 0.0
        res.append((vigor * W[k] + vigor * (G_t - gastos)) * (1 + gana) - vigor * qy * (C + 200) - final)
        vigor *= 1 - qy
    return np.array(res)


vp = lambda res, tasa: sum(r / (1 + tasa) ** (k + 1) for k, r in enumerate(res))
R0, R1, R2 = generacion(np.zeros(n + 1)), generacion(W_t), generacion(WG_t)
for r in cuadro("cap07_beneficio"):
    k = int(r[0])
    for texto, valor in zip(r[1:], (R0[k - 1], R1[k - 1], R2[k - 1])):
        celda(texto, valor)
igual("pb-vp", vp(R0, 0.05)); assert abs(vp(R1, 0.05) - vp(R0, 0.05)) < 1e-6 and abs(vp(R2, 0.05) - vp(R0, 0.05)) < 1e-6
igual("pb-sin-1", -R0[0]); igual("pb-pura-1", -R1[0]); igual("pb-bruta-1", R2[0]); igual("pb-bruta-20", R2[19]); igual("pb-pura-2", R1[1]); igual("pb-pura-20", R1[19]); igual("pb-sin-20", -R0[19])
igual("pb-vp10-sin", vp(R0, 0.10)); igual("pb-vp10-pura", vp(R1, 0.10)); igual("pb-vp10-bruta", vp(R2, 0.10)); igual("pb-reserva1", (1 - 0.9 * q40) * W_t[1])
impresa("pb-pura-1", dato("pb-sin-1") + dato("pb-reserva1")); igual("pb-sin-cambia", max(k + 1 for k in range(n) if R0[k] > 0)); assert R0[0] < 0 and all(r > 0 for r in R0[1:13]) and all(r < 0 for r in R0[13:])
igual("pb-int-11", 0.01 * base); igual("pb-mort-11", 0.1 * q50 * riesgo); igual("pb-flujo-11", R2[T0] / math.prod(1 - 0.9 * q(H, X + k) for k in range(T0)))
assert all(r > 0 for r in R2) and R1[0] < 0 and all(r > 0 for r in R1[1:])       # lo que dice el texto de las tres series

# 7.6 dejar de pagar
Am, Em = seguro(H, 50, 10, vida=1.0), E(H, 10, 50)
igual("s-rescate", 0.95 * W_m[T0]); igual("s-A", Am); igual("s-saldado", W_m[T0] / Am); igual("s-temp", C * A1); igual("s-resto", W_m[T0] - C * A1)
igual("s-E", Em); igual("s-dif", (W_m[T0] - C * A1) / Em); igual("s-penal", 0.05 * W_m[T0])
impresa("s-rescate", 0.95 * dato("v10-m")); impresa("s-saldado", dato("v10-m") / dato("s-A")); impresa("s-temp", C * dato("e1-A")); impresa("s-dif", dato("s-resto") / dato("s-E"))
assert abs(W_m[T0] / Am * Am - (C * A1 + (W_m[T0] - C * A1) / Em * Em)) < 1e-6   # las dos opciones tienen el mismo valor: la reserva
costo = [C * seguro(H, 50, s) for s in range(1, 11)]
anios = max(s for s in range(1, 11) if costo[s - 1] <= W_t[T0])
igual("s-t-anios", anios); igual("s-t-costo", costo[anios - 1]); igual("s-t-costo1", costo[anios]); igual("s-t-saldado", W_t[T0] / A1); igual("s-v-saldado", W_v[T0] / A50)

# ================================================================ problemas resueltos
# Las claves r1, r2, ... son nombres internos y no cambian; se indica el número con el que el libro imprime cada problema.
# R7.1, claves r1: vida entera pagada en 20 años, y la reserva para el mantenimiento
igual("r1-P", P_20); igual("r1-prest10", C * A50); igual("r1-primas10", P_20 * a1); igual("r1-V10", W_20[T0]); igual("r1-V25", W_20[25]); igual("r1-A65", A65); igual("r1-a65", a65)
igual("r1-mas", W_20[T0] - W_v[T0]); igual("r1-V25-vida", W_v[25]); igual("r1-V10-2", W_20[T0]); igual("r1-V25-2", W_20[25])
rec = 30 * a40 / a_t
igual("r1-rec", rec); igual("r1-gas10", 30 * a50 - rec * a1); igual("r1-gas25", 30 * a65); igual("r1-rec-mas", rec - 30)
Wg = [0.0]                                             # fondo para el mantenimiento: entra el recargo 20 años y salen $30 cada año
for k in range(25):
    Wg.append((Wg[-1] + (rec if k < 20 else 0.0) - 30) * 1.04 / (1 - q(H, X + k)))
assert abs(Wg[10] - (30 * a50 - rec * a1)) < 1e-6 and abs(Wg[25] - 30 * a65) < 1e-6
impresa("r1-V10", C * dato("A50") - dato("r1-P") * dato("e1-a")); impresa("r1-V25", C * dato("r1-A65")); impresa("r1-rec", 30 * dato("a40") / dato("am40"))
impresa("r1-gas10", 30 * dato("a50") - dato("r1-rec") * dato("e1-a")); impresa("r1-gas25", 30 * dato("r1-a65")); impresa("r1-mas", dato("r1-V10") - dato("v10-v"))

# fuera del libro, claves r2: dos reservas dan una tercera
igual("r2-razon", 0.9 * 0.8); igual("r2-V", 1 - 0.9 * 0.8)
a60 = renta(H, 60)
igual("r2-caso-10", 1 - a50 / a40); igual("r2-caso-50", 1 - a60 / a50); igual("r2-caso-20", 1 - a60 / a40)
impresa("r2-caso-20", 1 - (1 - dato("r2-caso-10")) * (1 - dato("r2-caso-50"))); impresa("r2-caso-20", dato("vv-20") / C)
assert abs(avanzar(H, 50, 10, C * A50 / a50, C)[10] / C - (1 - a60 / a50)) < 1e-9

# fuera del libro, claves r3: una probabilidad escondida en dos reservas: se busca p por tanteo
lo, hi = 0.0, 1.0
for _ in range(60):
    p = (lo + hi) / 2
    lo, hi = (p, hi) if v * ((1 - p) + p * 0.600) > 0.585 else (lo, p)
igual("r3-acum", 0.585 * 1.04); igual("r3-p", p); igual("r3-q", 1 - p)
impresa("r3-p", (1 - dato("r3-acum")) / (1 - 0.600)); assert abs((dato("r3-q") + dato("r3-p") * 0.600) / 1.04 - 0.585) < 5e-5

# R7.2, claves r4: la reserva de una pensión comprada a plazos (mujer de 45 años, $500 al mes desde los 65)
a65m = renta(M, 65, m=12)
P4 = 6_000 * E(M, 20, 45) * a65m / renta(M, 45, 20, m=12)
res4 = lambda t_: 6_000 * E(M, 20 - t_, 45 + t_) * a65m - P4 * renta(M, 45 + t_, 20 - t_, m=12) if t_ < 20 else 6_000 * renta(M, 45 + t_, m=12)
igual("r4-P", P4); igual("r4-mes", P4 / 12); assert abs(res4(0)) < 1e-6
for r in cuadro("cap07_pension"):
    t_ = int(r[0])
    celda(r[1], 45 + t_); celda(r[2], res4(t_)); celda(r[3], 100 * vive(M, 45, t_))
r12 = 1.04 ** (1 / 12)
ahorro = P4 / 12 * r12 * (1.04**20 - 1) / (r12 - 1)    # 240 cuotas al principio de cada mes, con sus intereses
igual("r4-V10", res4(10)); igual("r4-V20", res4(20)); igual("r4-V30", res4(30)); igual("r4-ahorro", ahorro); igual("r4-herencia", dato("r4-V20") - dato("r4-ahorro"))
igual("r4-herencia-pct", 100 * (res4(20) / ahorro - 1)); igual("r4-a65", a65m); igual("r4-fallecen", 100 * (1 - vive(M, 45, 20))); igual("r4-E10", E(M, 10, 55)); igual("r4-a55", renta(M, 55, 10, m=12))
impresa("r4-V10", 6_000 * dato("r4-E10") * dato("r4-a65") - dato("r4-P") * dato("r4-a55")); impresa("r4-V20", 6_000 * dato("r4-a65")); impresa("r4-P", 12 * dato("r4-mes"))
assert abs(100 - float(cuadro("cap07_pension")[3][3]) - dato("r4-fallecen")) < 0.051
# mirando hacia atrás: las cuotas de veinte años, con intereses y repartidas entre las que llegan a los 65
assert abs(P4 * renta(M, 45, 20, m=12) / E(M, 20, 45) - res4(20)) < 1e-6

# R7.3, claves r5: una reserva negativa: seguro de crédito de una empresa de cuatro años (Lomax, a = 1.6 y b = 6)
S = lambda t_: (10 / (10 + t_)) ** 1.6
q7 = [1 - S(k + 1) / S(k) for k in range(5)]
A7 = sum(v ** (k + 1) * (S(k) - S(k + 1)) for k in range(5))
P7 = 100_000 * A7 / sum(v**k * S(k) for k in range(5))
P7c = 100_000 * A7 / sum(v**k * S(k) for k in range(4))


def fondo7(P, pagos):
    V = [0.0]
    for k in range(5):
        V.append(((V[-1] + (P if k < pagos else 0.0)) * 1.04 - q7[k] * 100_000) / (1 - q7[k]))
    assert abs(V[5]) < 1e-6
    return V


V7, V7c = fondo7(P7, 5), fondo7(P7c, 4)
for r in cuadro("cap07_credito"):
    celda(r[1], V7[int(r[0])])
for t_ in range(1, 5):
    igual(f"r5-V{t_}", -V7[t_])
igual("r5-P", P7); igual("r5-min-anio", int(np.argmin(V7))); igual("r5-min", -min(V7)); igual("r5-Pc", P7c); igual("r5-Vc1", V7c[1]); igual("r5-Vc4", V7c[4]); igual("r5-pagos", 4)
assert min(V7c[1:5]) > 0 and abs(V7c[4] - 100_000 * v * q7[4]) < 1e-6           # al final del cuarto año queda la prima natural del quinto

# R7.4, claves r6: quinientos mixtos en su año 11
base6, riesgo6, e6 = WG_m[T0] + 0.95 * G_m - 30, C + 200 - WG_m[11], 30 + 0.05 * G_m
dir6 = lambda fallecimientos, gana: directo(fallecimientos, gana, 30, n_=500, V0=WG_m[T0], V1=WG_m[11], G=G_m)
igual("r6-base", base6); igual("r6-riesgo", riesgo6); igual("r6-esp", 500 * q50); igual("r6-int", -(dir6(1, 0.034) - dir6(1, 0.04)) / 1e3)
igual("r6-mort", (dir6(1, 0.04) - dir6(500 * q50, 0.04)) / 1e3); igual("r6-total", -dir6(1, 0.034) / 1e3); igual("r6-V10", WG_m[T0]); igual("r6-V11", WG_m[11]); igual("r6-e", e6)
igual("r6-activos", 500 * base6 / 1e6); igual("r6-punto", 500 * 0.01 * base6 / 1e3); igual("r6-fallecimiento", riesgo6 / 1e3)
impresa("r6-base", dato("r6-V10") + dato("G-m") - dato("r6-e")); impresa("r6-riesgo", 80_200 - dato("r6-V11")); impresa("r6-esp", 500 * dato("q50-8"))
impresa("r6-int", -500 * (0.034 - 0.04) * dato("r6-base") / 1e3); impresa("r6-mort", (dato("r6-esp") - 1) * dato("r6-riesgo") / 1e3); impresa("r6-total", dato("r6-int") - dato("r6-mort"))

# R7.5, claves r7: la tasa técnica baja al 3 % y las primas no cambian
nueva = {"t": C * seguro(H, 50, 10, 0.03) - P_t * renta(H, 50, 10, 0.03), "v": C * seguro(H, 50, i=0.03) - P_v * renta(H, 50, i=0.03),
         "m": C * seguro(H, 50, 10, 0.03, vida=1.0) - P_m * renta(H, 50, 10, 0.03)}
vieja = {"t": W_t[T0], "v": W_v[T0], "m": W_m[T0]}
for r, clave in zip(cuadro("cap07_tasa"), "tvm"):
    celda(r[1], vieja[clave]); celda(r[2], nueva[clave]); celda(r[3], nueva[clave] - vieja[clave]); celda(r[4], 100 * (nueva[clave] / vieja[clave] - 1))
    assert int(r[2]) - int(r[1]) == int(r[3])                                   # el aumento impreso es la resta de las dos reservas impresas
    igual(f"r7-{clave}", nueva[clave]); igual(f"r7-{clave}-mas", nueva[clave] - vieja[clave]); igual(f"r7-{clave}-pct", 100 * (nueva[clave] / vieja[clave] - 1))
igual("r7-a3", renta(H, 50, i=0.03)); igual("r7-A3", seguro(H, 50, i=0.03)); igual("r7-prest3", C * seguro(H, 50, i=0.03)); igual("r7-primas3", P_v * renta(H, 50, i=0.03))
impresa("r7-prest3", C * dato("r7-A3")); impresa("r7-v", dato("r7-prest3") - dato("P-v") * dato("r7-a3"))
# la misma reserva, como valor al 3 % de lo que falta por pagar menos lo que falta por cobrar, año por año
V3 = 0.0
for y in range(59, 49, -1):
    V3 = (q(H, y) * C + (1 - q(H, y)) * V3) / 1.03 - P_t
assert abs(V3 - nueva["t"]) < 1e-6

# R7.6, claves r8: el fondo de pensiones de la empresa, cinco años después
tot = dict(esp=0.0, sin=0.0, vivas=0.0, fondo6=0.0, fondo_sin=0.0)
for (x, _, m), r in zip(GRUPO, cuadro("cap07_empresa")):
    n_ = 65 - x
    ap = 4_800 * E(M, n_, x) * a65m / renta(M, x, n_)
    V5 = ap * renta(M, x, 5) / E(M, 5, x)              # mirando hacia atrás: los aportes con intereses, por cada una que sigue viva
    assert abs(V5 - (4_800 * E(M, n_ - 5, x + 5) * a65m - ap * renta(M, x + 5, n_ - 5))) < 1e-6
    p5 = vive(M, x, 5)
    for texto, valor in zip(r, (x + 5, m, m * p5, ap, V5, m * p5 * V5 / 1e3)):
        celda(texto, valor)
    tot["esp"] += m * p5 * V5; tot["sin"] += m * V5; tot["vivas"] += m * p5
    tot["fondo6"] += m * ap * sum(vive(M, x, k) * 1.06 ** (5 - k) for k in range(5))
    tot["fondo_sin"] += m * ap * 1.04 * (1.04**5 - 1) / 0.04
    ultima = V5
igual("r8-reserva", tot["esp"] / 1e3); igual("r8-vivas", tot["vivas"]); igual("r8-fallecimientos", 220 - tot["vivas"]); igual("r8-sin", tot["sin"] / 1e3); igual("r8-sin-mas", (tot["sin"] - tot["esp"]) / 1e3)
igual("r8-fondo-sin", tot["fondo_sin"] / 1e3); igual("r8-falta-sin", (tot["sin"] - tot["fondo_sin"]) / 1e3); igual("r8-n", sum(g[2] for g in GRUPO)); igual("r8-fondo6", tot["fondo6"] / 1e3)
igual("r8-sobra", dato("r8-fondo6") - dato("r8-reserva")); igual("r8-V61", ultima)
impresa("r8-falta-sin", dato("r8-sin") - dato("r8-fondo-sin")); impresa("r8-reserva", sum(float(r[5]) for r in cuadro("cap07_empresa")))
assert sum(int(r[1]) for r in cuadro("cap07_empresa")) == 220 and abs(sum(float(r[2]) for r in cuadro("cap07_empresa")) - dato("r8-vivas")) < 0.11

# ================================================================ ejercicios, con los datos impresos en cada enunciado
# 7.1 mixto de $30,000 de una mujer de 45 años
P1 = 30_000 * (1 / dato("p1-a45") - d)
igual("p1-a45", renta(M, 45, 15)); igual("p1-a50", renta(M, 50, 10)); igual("p1-A50", seguro(M, 50, 10, vida=1.0)); igual("p1-P", 30_000 * seguro(M, 45, 15, vida=1.0) / renta(M, 45, 15))
igual("p1-V", avanzar(M, 45, 15, 30_000 * seguro(M, 45, 15, vida=1.0) / renta(M, 45, 15), 30_000)[5])
impresa("p1-P", P1); impresa("p1-V", 30_000 * dato("p1-A50") - P1 * dato("p1-a50")); impresa("p1-V", 30_000 * (1 - dato("p1-a50") / dato("p1-a45")))
# 7.2 vida entera de $50,000
igual("p2-P", 50_000 * A40 / a40); igual("p2-V", avanzar(H, 40, 25, 50_000 * A40 / a40, 50_000)[25]); igual("p2-pct", 100 * (1 - a65 / a40))
impresa("p2-P", 50_000 * dato("A40") / dato("a40")); impresa("p2-V", 50_000 * (1 - dato("r1-a65") / dato("a40"))); impresa("p2-pct", 100 * (1 - dato("r1-a65") / dato("a40")))
# 7.3 capital diferido
P_d = C * E(H, 20, 40) / a_t
W_d = avanzar(H, X, n, P_d, 0.0)
s10 = sum(1.04**j for j in range(1, 11))
igual("p3-P", P_d); igual("p3-V", W_d[T0]); igual("p3-V2", dato("v10-m2") - dato("v10-t2")); igual("p3-s", s10); igual("p3-banco", P_d * s10); igual("p3-mas", dato("p3-V") - dato("p3-banco"))
impresa("p3-V", C * dato("s-E") - dato("p3-P") * dato("e1-a")); impresa("p3-banco", dato("p3-P") * dato("p3-s")); assert abs(W_m[T0] - W_t[T0] - W_d[T0]) < 1e-6
assert abs(W_d[n] - C) < 1e-6
# 7.4 el temporal a los cinco años, mirando hacia atrás
igual("p4-A", seguro(H, X, 5)); igual("p4-a", renta(H, X, 5)); igual("p4-E", E(H, 5, X)); igual("p4-V", W_t[5])
impresa("p4-V", (dato("P-t") * dato("p4-a") - C * dato("p4-A")) / dato("p4-E"))
# 7.5 dos años de un fondo de 2,000 vidas enteras de mujeres de 30 años
P5 = 20_000 * seguro(M, 30) / renta(M, 30)
W5 = avanzar(M, 30, 2, P5, 20_000)
igual("p5-P", P5); igual("p5-q30", q(M, 30)); igual("p5-q31", q(M, 31)); igual("p5-V1", W5[1]); igual("p5-V2", W5[2])
igual("p5-f1", 2_000 * vive(M, 30, 1) * W5[1] / 1e3); igual("p5-f2", 2_000 * vive(M, 30, 2) * W5[2] / 1e3); igual("p5-vivas1", 2_000 * vive(M, 30, 1)); igual("p5-vivas2", 2_000 * vive(M, 30, 2))
pp, qa, qb = dato("p5-P"), dato("p5-q30"), dato("p5-q31")
g1 = 2_000 * pp * 1.04 - 2_000 * qa * 20_000; n1 = 2_000 * (1 - qa)
g2 = (g1 + n1 * pp) * 1.04 - n1 * qb * 20_000; n2 = n1 * (1 - qb)
igual("p5-primas1", 2_000 * pp / 1e3); igual("p5-int1", 2_000 * pp * 0.04 / 1e3); igual("p5-sin1", 2_000 * qa * 20_000 / 1e3)
igual("p5-primas2", n1 * pp / 1e3); igual("p5-int2", (g1 + n1 * pp) * 0.04 / 1e3); igual("p5-sin2", n1 * qb * 20_000 / 1e3)
assert abs(dato("p5-primas1") + dato("p5-int1") - dato("p5-sin1") - dato("p5-f1")) < 0.11 and abs(dato("p5-f1") + dato("p5-primas2") + dato("p5-int2") - dato("p5-sin2") - dato("p5-f2")) < 0.16
impresa("p5-f1", g1 / 1e3); impresa("p5-V1", g1 / n1); impresa("p5-f2", g2 / 1e3); impresa("p5-V2", g2 / n2); impresa("p5-vivas1", n1); impresa("p5-vivas2", n2)
# 7.6 la prima con un recargo del 10 %
F6 = avanzar(H, X, 10, 1.1 * P_t, C)[10]               # el fondo por póliza con la prima cobrada
igual("p6-P", 1.1 * P_t); igual("p6-retro", F6); igual("p6-prosp", C * A1 - 1.1 * P_t * a1); igual("p6-dif", F6 - (C * A1 - 1.1 * P_t * a1))
impresa("p6-P", 1.1 * dato("P-t")); impresa("p6-retro", (dato("p6-P") * dato("e2-a") - C * dato("e2-A")) / dato("e2-E")); impresa("p6-prosp", C * dato("e1-A") - dato("p6-P") * dato("e1-a"))
igual("p6-ya", dato("p6-retro") - dato("v10-t")); igual("p6-futuro", dato("v10-t") - dato("p6-prosp")); assert abs(0.1 * P_t * a1 - dato("p6-futuro")) < 1 and abs(0.1 * P_t * a2 / E2 - dato("p6-ya")) < 1
impresa("p6-dif", dato("p6-retro") - dato("p6-prosp")); assert abs(F6 - (C * A1 - 1.1 * P_t * a1) - 0.1 * P_t * a_t / E2) < 1e-6
# 7.7 un paso de la recursión en la vida entera
igual("p7-V11", W_v[11]); igual("p7-cr", C - W_v[11]); igual("p7-riesgo", RI_v[T0]); igual("p7-ahorro", AH_v[T0])
V11 = ((dato("v10-v2") + dato("P-v")) * 1.04 - C * dato("q50-8")) / (1 - dato("q50-8"))
impresa("p7-V11", V11); impresa("p7-cr", C - dato("p7-V11")); impresa("p7-riesgo", v * dato("q50-8") * dato("p7-cr")); impresa("p7-ahorro", dato("P-v") - dato("p7-riesgo"))
# 7.8 temporal a dos años
P8 = 10_000 * (v * 0.010 + v**2 * 0.990 * 0.012) / (1 + v * 0.990)
igual("p8-P", P8); igual("p8-V1", v * 0.012 * 10_000 - P8); igual("p8-nat2", 120 / 1.04); igual("p8-num", 100 + 0.990 * dato("p8-nat2")); igual("p8-den", 2.03)
impresa("p8-P", dato("p8-num") / dato("p8-den")); impresa("p8-V1", dato("p8-nat2") - dato("p8-P"))
impresa("p8-V1", (dato("p8-P") * 1.04 - 0.010 * 10_000) / 0.990); assert abs(((v * 0.012 * 10_000 - P8) + P8) * 1.04 - 0.012 * 10_000) < 1e-9
# 7.9 reserva del mixto a mitad del año 11
igual("p9-V11", W_m[11]); igual("p9-error", dato("P-m") / 2); igual("p9-media", 0.5 * (dato("v10-m") + dato("P-m")) + 0.5 * dato("p9-V11"))
assert abs(0.5 * (W_m[T0] + P_m) + 0.5 * W_m[11] - dato("p9-media")) < 1.0     # con todos los decimales cambia, como mucho, el último dólar
# 7.10 la desviación estándar de la pérdida al emitir, directamente de su distribución
pr = [vive(H, X, k) * q(H, X + k) for k in range(n)] + [vive(H, X, n)]
L = [C * v ** (k + 1) - P_t * (1 - v ** (k + 1)) / d for k in range(n)] + [-P_t * (1 - v**n) / d]
media = sum(p_ * l_ for p_, l_ in zip(pr, L))
igual("p10-de", math.sqrt(sum(p_ * (l_ - media) ** 2 for p_, l_ in zip(pr, L)))); assert abs(media) < 1e-6
hatt = math.sqrt(sum(v ** (2 * (k + 1)) * vive(H, X, k) * (1 - q(H, X + k)) * q(H, X + k) * (C - W_t[k + 1]) ** 2 for k in range(n)))
assert abs(hatt - dato("p10-de")) < 0.5                                         # la suma del enunciado, año por año
term = [v ** (2 * (k + 1)) * pr[k] * (1 - q(H, X + k)) * (C - W_t[k + 1]) ** 2 for k in range(n)]
igual("p10-max-pct", 100 * max(term) / sum(term)); igual("p10-min-pct", 100 * min(term) / sum(term)); igual("p10-max-anio", 1 + term.index(max(term))); igual("p10-min-anio", 1 + term.index(min(term)))
# 7.11 primer año del mixto con gastos
igual("p11-gastos", 150 + 0.50 * G_m); igual("p11-V", WG_m[1]); igual("p11-dif", W_m[1] - WG_m[1])
impresa("p11-gastos", 150 + 0.50 * dato("G-m")); impresa("p11-V", ((dato("G-m") - dato("p11-gastos")) * 1.04 - dato("q40") * 80_200) / (1 - dato("q40"))); impresa("p11-dif", dato("vm-1") - dato("p11-V"))
# 7.12 la reserva de prima bruta a partir de la de prima pura
igual("p12-V", WG_t[T0]); igual("p12-factor", 1 + 200 / C)
igual("p12-c", dato("p12-factor") * dato("v10-t2") - dato("alfa") * dato("e1-a")); assert abs(dato("p12-c") - dato("p12-V")) < 0.011   # un centavo, por el redondeo del recargo
# 7.13 comisión del 80 % el primer año
G13 = bruta(H, X, n, C, c1=0.80)
W13 = avanzar(H, X, n, G13, C, **{**GASTOS, "c1": 0.80})
igual("p13-G", G13); igual("p13-V1", -W13[1]); igual("p13-anio", min(t_ for t_ in range(1, n) if W13[t_] > 0)); igual("p13-ini", 120 + 0.75 * G13); igual("p13-V2", -W13[2]); igual("p13-V3", W13[3]); assert abs(W13[n]) < 1e-6
# 7.14 una póliza con datos sencillos
V14 = ((5_000 + 1_200 - 80) * 1.04 - 0.004 * 50_000) / 0.996
real14 = (5_000 + 1_200 - 80) * 1.055 - 0.003 * 50_000 - 0.997 * V14
igual("p14-V", V14); igual("p14-int", 0.015 * 6_120); igual("p14-mort", 0.001 * (50_000 - V14)); igual("p14-total", real14)
impresa("p14-mort", 0.001 * (50_000 - dato("p14-V"))); impresa("p14-total", dato("p14-int") + dato("p14-mort"))
# 7.15 un año malo: cinco fallecimientos y un interés del 3.5 %
igual("p15-int", -(directo(5, 0.035, 30) - directo(5, 0.04, 30)) / 1e3); igual("p15-mort", -(directo(5, 0.04, 30) - directo(1_000 * q50, 0.04, 30)) / 1e3); igual("p15-total", -directo(5, 0.035, 30) / 1e3)
impresa("p15-int", 1_000 * 0.005 * dato("f-base") / 1e3); impresa("p15-mort", (5 - dato("f-esp")) * dato("f-riesgo") / 1e3); impresa("p15-total", dato("p15-int") + dato("p15-mort")); igual("p15-pct", 100 * dato("p15-mort") / dato("p15-total")); igual("p15-mas", 5 - dato("f-esp"))
# 7.17 rescate y seguro saldado de la vida entera
igual("p17-rescate", 0.90 * W_v[T0]); impresa("p17-rescate", 0.90 * dato("v10-v2")); impresa("s-v-saldado", dato("v10-v2") / dato("A50"))
# 7.18 seguro prorrogado del temporal a los quince años
igual("p18-V", W_t[15]); igual("p18-V2", W_t[15])
for j in range(3):
    igual(f"p18-q{55 + j}", q(H, 55 + j))
qa, qb, qc = dato("p18-q55"), dato("p18-q56"), dato("p18-q57")
c1_ = C * v * qa; c2_ = c1_ + C * v**2 * (1 - qa) * qb; c3_ = c2_ + C * v**3 * (1 - qa) * (1 - qb) * qc
igual("p18-c2", C * seguro(H, 55, 2)); igual("p18-c3", C * seguro(H, 55, 3)); igual("p18-anios", max(s for s in range(1, 6) if C * seguro(H, 55, s) <= W_t[15]))
igual("p18-c1", c1_); assert abs(c1_ - C * v * q(H, 55)) < 1; igual("p18-sobra", W_t[15] - C * seguro(H, 55, 2)); impresa("p18-sobra", dato("p18-V2") - dato("p18-c2"))
impresa("p18-c2", c2_); impresa("p18-c3", c3_); assert c2_ <= dato("p18-V2") < c3_
# 7.19 el mixto a los cinco años
A19, T19, E19 = seguro(H, 45, 15, vida=1.0), seguro(H, 45, 15), E(H, 15, 45)
igual("p19-V", W_m[5]); igual("p19-A", A19); igual("p19-T", T19); igual("p19-E", E19); igual("p19-saldado", W_m[5] / A19); igual("p19-temp", C * T19)
igual("p19-resto", dato("p19-V") - dato("p19-temp")); igual("p19-dif", dato("p19-resto") / dato("p19-E")); impresa("p19-saldado", dato("p19-V") / dato("p19-A")); impresa("p19-temp", C * dato("p19-T"))
assert abs((W_m[5] - C * T19) / E19 - dato("p19-dif")) < 1.5                   # con todos los decimales cambia, como mucho, el último dólar
# 7.21 seguro decreciente a cinco años
b21, q21 = [50_000, 40_000, 30_000, 20_000, 10_000], [0.004, 0.005, 0.006, 0.007, 0.008]
viv21 = [math.prod(1 - z for z in q21[:k]) for k in range(6)]
for pagos, sufijo in ((5, ""), (3, "c")):
    P21 = sum(v ** (k + 1) * viv21[k] * q21[k] * b21[k] for k in range(5)) / sum(v**k * viv21[k] for k in range(pagos))
    V21 = [0.0]
    for k in range(5):
        V21.append(((V21[-1] + (P21 if k < pagos else 0.0)) * 1.04 - q21[k] * b21[k]) / (1 - q21[k]))
    assert abs(V21[5]) < 1e-8
    igual(f"p21-P{sufijo}", P21)
    if pagos == 5:
        igual("p21-num", P21 * sum(v**k * viv21[k] for k in range(5))); igual("p21-den", sum(v**k * viv21[k] for k in range(5))); igual("p21-den3", sum(v**k * viv21[k] for k in range(3)))
        impresa("p21-P", dato("p21-num") / dato("p21-den")); impresa("p21-Pc", dato("p21-num") / dato("p21-den3")); impresa("p21-V1", (dato("p21-P") * 1.04 - 0.004 * 50_000) / 0.996)
    for t_ in range(1, 5):
        igual(f"p21-V{sufijo}{t_}", V21[t_])
# 7.22 el temporal de una trabajadora de 40 años
P22 = C * seguro(M, X, n) / renta(M, X, n)
W22 = avanzar(M, X, n, P22, C)
igual("p22-P", P22); igual("p22-V10", W22[T0]); igual("p22-max", W22.max()); igual("p22-max-anio", int(W22.argmax()))
# 7.23 la empresa, diez años después
tot23 = jub23 = 0.0
for x, _, m in GRUPO:
    n_ = 65 - x
    ap = 4_800 * E(M, n_, x) * a65m / renta(M, x, n_)
    if n_ > 10:
        W = ap * renta(M, x, 10) / E(M, 10, x)          # hacia atrás
    else:
        W = 4_800 * renta(M, x + 10, m=12); jub23 += m * vive(M, x, 10) * W
        assert abs(ap * renta(M, x, n_) / E(M, n_, x) / E(M, 10 - n_, x + n_) - 4_800 * sum(E(M, k, x + n_) / E(M, 10 - n_, x + n_) * (1 - 11 / 24 * (1 - E(M, 1, x + n_ + k))) for k in range(10 - n_)) - W) < 1e-6
    tot23 += m * vive(M, x, 10) * W
igual("p23-vivas", 26 * vive(M, 56, 10)); igual("p23-a66", renta(M, 66, m=12)); igual("p23-persona", 4_800 * dato("p23-a66")); igual("p23-resto", (tot23 - jub23) / 1e6)
igual("p23-jub", dato("p23-vivas") * 4_800 * dato("p23-a66") / 1e6); igual("p23-total", dato("p23-jub") + dato("p23-resto")); igual("p23-jub-pct", 100 * dato("p23-jub") / dato("p23-total"))
assert abs(jub23 / 1e6 - dato("p23-jub")) < 0.006 and abs(tot23 / 1e6 - dato("p23-total")) < 0.006 and abs(100 * jub23 / tot23 - dato("p23-jub-pct")) < 0.5   # con todos los decimales

# 7.24 el fondo de 1,000 temporales a los diez años: distribución exacta, condicionando en los fallecimientos
acum = lambda j: sum(1.04**s for s in range(1, j + 1))                           # j primas de $1 con intereses hasta el final del año j
vivo10 = vive(H, X, 10)
pm = np.array([vive(H, X, j - 1) * q(H, X + j - 1) for j in range(1, 11)])       # fallece en el año j
aporta_vivo = P_t * acum(10)
aporta_fallece = np.array([(P_t * acum(j) - C) * 1.04 ** (10 - j) for j in range(1, 11)])
media1 = vivo10 * aporta_vivo + (pm * aporta_fallece).sum()
de1 = math.sqrt(vivo10 * aporta_vivo**2 + (pm * aporta_fallece**2).sum() - media1**2)
igual("p24-esperado", 1_000 * vivo10 * W_t[T0] / 1e6); igual("p24-de-exacta", math.sqrt(1_000) * de1 / 1e6); assert abs(1_000 * media1 - 1_000 * vivo10 * W_t[T0]) < 1e-4


def cola(extra, umbral, paso=5.0):
    """Probabilidad de que la suma de los `extra` de las pólizas que fallecen supere el umbral (binomial compuesta, con FFT)."""
    idx = np.rint(extra / paso).astype(int)
    largo = 1 << 21
    sev = np.zeros(largo); np.add.at(sev, idx, pm / pm.sum())
    total = np.fft.irfft((vivo10 + pm.sum() * np.fft.rfft(sev)) ** 1_000, largo)
    assert abs(total.sum() - 1) < 1e-9 and total[-1000:].sum() < 1e-12
    return total[int(np.floor(umbral / paso)) + 1:].sum()


neg = cola(aporta_vivo - aporta_fallece, 1_000 * aporta_vivo)                    # el fondo es negativo
falta = cola(aporta_vivo - W_t[T0] - aporta_fallece, 1_000 * (aporta_vivo - W_t[T0]))  # el fondo es menor que la reserva de las que siguen
igual("p24-media", 1_000 * media1 / 1e6, 0.02); igual("p24-de", math.sqrt(1_000) * de1 / 1e6, 0.02); igual("p24-neg", 100 * neg, 0.3); igual("p24-falta", 100 * falta, 1.5)
assert abs(100 * neg - 1.11) < 0.005 and abs(100 * falta - 48.6) < 0.05                      # las cifras exactas que cita el cuaderno del docente
print(f"fondo de 1,000 temporales a los diez años: negativo, {100 * neg:.2f} %; menor que la reserva, {100 * falta:.1f} %")

faltan = sorted(set(N.V) - vistas)
print(len(vistas), "de", len(N.V), "comprobadas. Sin segunda vía:", ", ".join(faltan) or "ninguna")

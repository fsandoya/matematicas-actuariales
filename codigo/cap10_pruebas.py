"""Comprueba por una segunda vía los resultados del capítulo 10. Los valores de los contratos se obtienen aquí por recursión
hacia atrás desde la última edad, y las duraciones, derivando numéricamente el valor respecto de la tasa; las medias y las
varianzas de los descuentos, integrando contra la densidad normal; las probabilidades normales, con la función de error; y
las simulaciones, escenario por escenario y con productos en lugar de sumas de logaritmos, sobre los mismos números
sorteados. Los ejemplos y los ejercicios se repiten con los datos impresos. No usa simulacion.py."""
import math

import numpy as np
from scipy.integrate import quad

from cap04_numeros import N as N4
from cap05_numeros import N as N5
from cap10_numeros import N
from mortalidad import iess2020

H, M = iess2020("h"), iess2020("m")
num = N.__getitem__
dato = num                                             # el número tal como está impreso
I, SIGMA, PRIMA, X, ESC, HOJA, AÑOS = 0.04, 0.05, 60_000, 65, 10_000, 1_000, 40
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
def q(t, y):
    return 1 - t.l(y + 1) / t.l(y) if y < 105 else 1.0                       # desde la columna de supervivientes


def vive(t, x, n):
    """Probabilidad de vivir n años más según la tabla, año por año."""
    return math.prod(1 - q(t, y) for y in range(x, x + n))


def renta(t, x, i, dif=0):
    """Renta vitalicia anticipada de $1, diferida dif años, por recursión hacia atrás."""
    a = 0.0
    for y in range(105, x + dif - 1, -1):
        a = 1 + (1 - q(t, y)) / (1 + i) * a
    return a * vive(t, x, dif) / (1 + i) ** dif


def seguro(t, x, i, n=None):
    """Seguro de $1 pagadero al final del año del fallecimiento, por recursión hacia atrás; temporal si se da n."""
    A = 0.0
    for y in range(105 if n is None else x + n - 1, x - 1, -1):
        A = (q(t, y) + (1 - q(t, y)) * A) / (1 + i)
    return A


def dur(f, i=I, h=1e-6):
    """Duración: menos la derivada del logaritmo del valor respecto de la tasa, por (1 + i)."""
    return -(1 + i) * (math.log(f(i + h)) - math.log(f(i - h))) / (2 * h)


def Phi(z):
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def cuantil(p):
    a, b = -10.0, 10.0
    for _ in range(200):
        m = (a + b) / 2
        a, b = (m, b) if Phi(m) < p else (a, m)
    return (a + b) / 2


def esperanza(g, media, dt):
    """Media de g(W) cuando W es normal: integración numérica contra la densidad."""
    f = lambda w: g(w) * math.exp(-0.5 * ((w - media) / dt) ** 2) / (dt * math.sqrt(2 * math.pi))
    return quad(f, media - 12 * dt, media + 12 * dt, epsabs=1e-14, epsrel=1e-13)[0]


def percentil(muestra, p):
    """Percentil con interpolación lineal entre los valores ordenados."""
    o = sorted(float(x) for x in muestra)
    pos = (len(o) - 1) * p / 100
    k = int(math.floor(pos))
    return o[k] + (pos - k) * (o[min(k + 1, len(o) - 1)] - o[k])


def media(xs):
    return math.fsum(float(x) for x in xs) / len(xs)


def desv(xs):
    m = media(xs)
    return math.sqrt(math.fsum((float(x) - m) ** 2 for x in xs) / (len(xs) - 1))


def et(xs):
    return desv(xs) / math.sqrt(len(xs))


# ---------------------------------------------------------------- datos generales
A65 = renta(M, X, I)
PEN = PRIMA / A65
igual("prima", PRIMA); igual("pen", PEN); igual("sigma", SIGMA); igual("semilla", 2027); igual("semilla-m", 2028)
igual("esc", ESC); igual("esc-hoja", HOJA)
assert M.l(106) == 0 and M.l(105) > 0                                         # la tabla termina a los 106 años
igual("ultima", 106); igual("años", 106 - X - 1)
assert dato("pen") == N5["anual-m"] == N5["r8-P"]                             # la pensión anual del capítulo 5

# ---------------------------------------------------------------- 10.1 cuánto importa la tasa
VAL = {"tem": lambda i: 80_000 * seguro(H, 40, i, 20), "vid": lambda i: 80_000 * seguro(H, 40, i),
       "ren": lambda i: PEN * renta(M, X, i), "dif": lambda i: PEN * renta(M, 45, i, 20)}
filas_sens = cuadro("cap10_sens")
for (c, f), fila in zip(VAL.items(), filas_sens):
    v3, v4, v5, D = f(0.03), f(0.04), f(0.05), dur(f)
    igual(f"s-{c}-3", v3); igual(f"s-{c}-4", v4); igual(f"s-{c}-5", v5); igual(f"s-{c}-D", D)
    igual(f"s-{c}-sube", 100 * (v3 / v4 - 1)); igual(f"s-{c}-baja", 100 * (1 - v5 / v4))
    celda(fila[1], v3); celda(fila[2], v4); celda(fila[3], v5); celda(fila[4], D)
    assert v3 + v5 > 2 * v4                                                   # la curva es convexa
    impresa(f"s-{c}-sube", 100 * (dato(f"s-{c}-3") / dato(f"s-{c}-4") - 1)); impresa(f"s-{c}-baja", 100 * (1 - dato(f"s-{c}-5") / dato(f"s-{c}-4")))
assert dato("s-tem-4") == N4["caso-temp-h"] and dato("s-vid-4") == N4["caso-vida-h"]          # las cifras del capítulo 4
assert abs(dato("s-vid-D") - N4["r3-dur"]) < 0.05                             # la duración del problema resuelto del capítulo 4
igual("a65-3", renta(M, X, 0.03)); igual("a65-4", A65); igual("a65-5", renta(M, X, 0.05))
impresa("s-ren-3", PRIMA * dato("a65-3") / dato("a65-4")); impresa("s-ren-5", PRIMA * dato("a65-5") / dato("a65-4"))
impresa("caso-mas", dato("s-ren-3") - PRIMA); impresa("caso-pct", 100 * (dato("s-ren-3") / PRIMA - 1))
impresa("caso-cartera", 1000 * dato("caso-mas") / 1e6)
Dren, Ddif = dur(VAL["ren"]), dur(VAL["dif"])
igual("s-ren-D3", Dren); igual("s-dif-D3", Ddif)
assert abs(Ddif - Dren - 20) < 1e-6                                           # la diferida es la misma renta, veinte años después
impresa("mod-ren", dato("s-ren-D3") / 1.04); igual("mod-ren", Dren / 1.04)
impresa("est-ren-3", PRIMA * (1 + dato("mod-ren") / 100)); igual("est-ren-3", PRIMA * (1 + Dren / 104))
assert abs(dato("s-ren-3") - dato("est-ren-3") - dato("est-ren-corta")) < 5 and dato("est-ren-corta") % 10 == 0
vistas.add("est-ren-corta")
impresa("mod-vid", dato("s-vid-D") / 1.04); impresa("vid-real", 100 * (dato("s-vid-3") / dato("s-vid-4") - 1))
igual("dif-edad", 45); impresa("dif-veces", dato("s-dif-D") / dato("s-ren-D")); igual("dif-veces", Ddif / Dren)

# ---------------------------------------------------------------- 10.2 rendimientos aleatorios
igual("dos-sube", 9); igual("dos-baja", 1); igual("dos-a", 1 / 1.09); igual("dos-b", 1 / 0.99); igual("dos-fijo", 1 / 1.04)
impresa("dos-E", 0.5 * (dato("dos-a") + dato("dos-b"))); igual("dos-E", 0.5 * (1 / 1.09 + 1 / 0.99))
impresa("dos-ieq", 100 * (1 / dato("dos-E") - 1)); igual("dos-ieq", 100 * (2 / (1 / 1.09 + 1 / 0.99) - 1))
assert abs(0.5 * (9 - 1) - 4) < 1e-12                                         # el rendimiento medio del ejemplo es el 4 %
# la media de la fuerza se busca aquí por tanteo: la que da un rendimiento medio del 4 %
a, b = 0.0, 0.1
for _ in range(100):
    m = (a + b) / 2
    a, b = (m, b) if esperanza(math.exp, m, SIGMA) < 1.04 else (a, m)
DM = (a + b) / 2
igual("dmed", DM); igual("ln104", math.log(1.04)); igual("s2-medio", SIGMA**2 / 2); igual("s2", SIGMA**2)
impresa("dmed", dato("ln104") - dato("s2-medio"))
IEQ = 1 / esperanza(lambda w: math.exp(-w), DM, SIGMA) - 1                    # la tasa que descuenta como el promedio
igual("ieq", 100 * IEQ); impresa("ieq", 100 * (math.exp(dato("dmed") - dato("s2-medio")) - 1))
assert abs(1 + IEQ - 1.04 * math.exp(-SIGMA**2)) < 1e-10
igual("mediana-I", 100 * (math.exp(DM) - 1))
igual("dt-I", 100 * math.sqrt(esperanza(lambda w: math.exp(2 * w), DM, SIGMA) - 1.04**2))
igual("z-pierde", DM / SIGMA); impresa("p-pierde", 100 * Phi(-dato("z-pierde"))); igual("p-pierde", 100 * Phi(-DM / SIGMA))


def Ev(k, pot=1, media_=None, sigma=SIGMA):
    """Media de la potencia pot del valor actual de $1 a k años, integrando."""
    media_ = DM if media_ is None else media_
    return esperanza(lambda w: math.exp(-pot * w), k * media_, sigma * math.sqrt(k))


cv = lambda k, **o: math.sqrt(Ev(k, 2, **o) - Ev(k, **o) ** 2) / Ev(k, **o)
igual("ev20", Ev(20)); impresa("ev20", (1 + dato("ieq") / 100) ** -20); igual("v20", 1.04**-20); igual("ev20-mas", 100 * (Ev(20) * 1.04**20 - 1))
igual("cv20", 100 * cv(20)); igual("cv1", 100 * cv(1)); igual("cv40", 100 * cv(40))
igual("a65-eq", renta(M, X, IEQ)); impresa("ren-eq", PRIMA * dato("a65-eq") / dato("a65-4")); igual("ren-eq", PEN * renta(M, X, IEQ))
impresa("ren-eq-pct", 100 * (dato("a65-eq") / dato("a65-4") - 1)); impresa("ren-eq-mas", dato("ren-eq") - PRIMA)

# ---------------------------------------------------------------- 10.3 el riesgo que no se reparte
CAP, NPL = 10_000, 20
p20 = vive(H, 45, NPL)
igual("cd-cap", CAP); igual("cd-p", p20); impresa("cd-q", 1 - dato("cd-p")); igual("cd-ev2", Ev(NPL, 2)); igual("cd-var-v", Ev(NPL, 2) - Ev(NPL) ** 2)
impresa("cd-var-v", dato("ev20") ** 2 * (math.exp(NPL * SIGMA**2) - 1))
impresa("cd-media", CAP * dato("cd-p") * dato("ev20")); igual("cd-media", CAP * p20 * Ev(NPL), 1.0)
# las dos partes de la varianza, condicionando al descuento: media de la varianza y varianza de la media
dt_w = SIGMA * math.sqrt(NPL)
T_MOR = esperanza(lambda w: (CAP * math.exp(-w)) ** 2 * p20 * (1 - p20), NPL * DM, dt_w)
T_INT = esperanza(lambda w: (CAP * math.exp(-w) * p20) ** 2, NPL * DM, dt_w) - esperanza(lambda w: CAP * math.exp(-w) * p20, NPL * DM, dt_w) ** 2
igual("cd-dt-mor", math.sqrt(T_MOR)); igual("cd-dt-int", math.sqrt(T_INT)); igual("cd-dt-1", math.sqrt(T_MOR + T_INT))
impresa("cd-dt-mor", CAP * math.sqrt(dato("cd-p") * dato("cd-q") * dato("cd-ev2"))); impresa("cd-dt-int", CAP * dato("cd-p") * math.sqrt(dato("cd-var-v")))
for n in (1, 3):
    impresa(f"cd-parte-{n}", 100 * dato("cd-dt-int") ** 2 / (dato("cd-dt-mor") ** 2 / n + dato("cd-dt-int") ** 2))
    igual(f"cd-parte-{n}", 100 * T_INT / (T_MOR / n + T_INT), 0.06)
assert dato("cd-parte-1") < 50 < dato("cd-parte-3")                           # con tres pólizas el interés ya pesa más
igual("cd-dt-400", math.sqrt(T_MOR / 400 + T_INT)); igual("cd-parte-400", 100 * T_INT / (T_MOR / 400 + T_INT))
igual("cd-fijo-400", CAP * (1 + IEQ) ** -NPL * math.sqrt(p20 * (1 - p20) / 400))
igual("cd-cv-lim", 100 * math.sqrt(T_INT) / (CAP * p20 * Ev(NPL))); assert dato("cd-cv-lim") == dato("cv20")
igual("cd-n-igual", T_MOR / T_INT)

# ---------------------------------------------------------------- 10.4 simulación
Z = np.random.default_rng(2027).standard_normal((ESC, AÑOS))                 # los números sorteados son un dato
kp = [vive(M, X, k) for k in range(42)]
assert kp[41] == 0 and kp[40] > 0


def descuentos(sigma=SIGMA, phi=0.0):
    """Valor actual de $1 a k = 0..40 años en cada escenario: productos de 1/(1 + rendimiento)."""
    dm = math.log(1.04) - sigma**2 / 2
    if phi:                                                                   # cada desvío, como suma de las sorpresas anteriores
        desvio = np.array([[sum(phi ** (k - m) * sigma * fila[m] for m in range(k + 1)) for k in range(NPL)] for fila in Z])
        factores = np.exp(dm + desvio)
    else:
        factores = np.exp(dm + sigma * Z)
    v = np.ones((ESC, factores.shape[1] + 1))
    for k in range(factores.shape[1]):
        v[:, k + 1] = v[:, k] / factores[:, k]
    return v


V = descuentos()
igual("sim-ev20", media(V[:, 20])); igual("sim-ev20-et", et(V[:, 20]))
assert abs(media(V[:, 20]) - Ev(20)) < 2 * et(V[:, 20])
GRANDE = [PEN * math.fsum(V[s, k] * kp[k] for k in range(41)) for s in range(ESC)]      # cartera muy grande, por escenario
igual("sim-ren", media(GRANDE)); igual("sim-ren-et", et(GRANDE)); impresa("sim-ren-dif", dato("sim-ren") - dato("ren-eq"))
impresa("sim-ren-veces", dato("sim-ren-dif") / dato("sim-ren-et"))
igual("u", 0.37)
K = max(k for k in range(42) if kp[k] > 0.37)
igual("u-k", K); igual("u-edad", X + K); igual("u-antes", kp[K]); igual("u-despues", kp[K + 1])
assert K == 26 and kp[26] > 0.37 >= kp[27]                                    # las edades escritas en el texto


def retiros(factores, pago, fondo=PRIMA):
    """Número de retiros completos, llevando la cuenta año por año."""
    j = 0
    for k in range(AÑOS + 1):
        if fondo < pago:
            break
        j += 1
        if k < AÑOS:
            fondo = (fondo - pago) * factores[k]
    return j


def pensionista(pago, sigma=SIGMA, cuantos=ESC):
    dm = math.log(1.04) - sigma**2 / 2
    return [retiros([math.exp(dm + sigma * z) for z in Z[s]], pago) for s in range(cuantos)]


J = pensionista(4205)
JF = retiros([1.04] * AÑOS, 4205)
igual("fijo-J", JF); igual("fijo-edad", X + JF); igual("fijo-viva", 100 * kp[JF])
assert JF == 20 and dato("fijo-viva") == N5["r8-85-pct"]                      # los 85 años y el 59.5 % del capítulo 5
VIVE = [kp[j] for j in J]
igual("viva", 100 * media(VIVE)); igual("viva-et", 100 * et(VIVE))
for p in (5, 25, 50, 75, 95):
    igual(f"J-{p}", percentil(J, p)); igual(f"edad-{p}", X + percentil(J, p))
igual("antes-fijo", 100 * sum(j < JF for j in J) / ESC); igual("antes-80", 100 * sum(j <= 15 for j in J) / ESC)
igual("nunca", 100 * sum(j == 41 for j in J) / ESC); igual("hasta-92", 100 * sum(j >= 27 for j in J) / ESC)
igual("viva-80", 100 * kp[15]); igual("viva-92", 100 * kp[27]); igual("sin-80", 100 * sum(kp[15] for j in J if j <= 15) / ESC)
assert dato("edad-5") == 80 and dato("edad-95") == 92 and dato("antes-fijo") > 50

# ---------------------------------------------------------------- 10.5 la cartera de mil rentas
NCAR = 1_000
rng = np.random.default_rng(2028)                                             # los fallecimientos sorteados también son un dato
VIVOS = np.empty((ESC, 41), dtype=np.int64)
VIVOS[:, 0] = NCAR
for k in range(40):
    VIVOS[:, k + 1] = rng.binomial(VIVOS[:, k], 1 - M.q(X + k))
for k in (1, 10, 20, 30, 40):                                                 # los sorteos se parecen a la tabla
    assert abs(VIVOS[:, k].mean() - NCAR * kp[k]) < 4 * math.sqrt(NCAR * kp[k] * (1 - kp[k]) / ESC) + 1e-9, k
igual("car-n", NCAR); igual("car-prima", NCAR * PRIMA / 1e6)
CARTERA = {}
for s, fila in zip((0.0, 0.02, 0.05, 0.08), cuadro("cap10_cartera")):
    v = descuentos(s)
    costo = [PEN * math.fsum(v[e, k] * int(VIVOS[e, k]) for k in range(41)) / NCAR for e in range(ESC)]
    CARTERA[s] = costo
    c = f"car-{round(100 * s)}"
    p995 = percentil(costo, 99.5)
    igual(f"{c}-media", media(costo)); igual(f"{c}-dt", desv(costo)); igual(f"{c}-p", p995); impresa(f"{c}-margen", 100 * (dato(f"{c}-p") / PRIMA - 1))
    celda(fila[1], media(costo)); celda(fila[2], desv(costo)); celda(fila[3], p995); celda(fila[4], 100 * (round(p995) / PRIMA - 1))
# con interés fijo solo queda el azar de los fallecimientos: la varianza de una renta es (2A − A²)/d², y la cartera la divide entre mil
d = 0.04 / 1.04
dt_exacta = PEN * math.sqrt((seguro(M, X, 1.04**2 - 1) - seguro(M, X, I) ** 2) / d**2 / NCAR)
assert abs(dato("car-0-dt") - dt_exacta) < 3 * dt_exacta / math.sqrt(2 * ESC), (dato("car-0-dt"), dt_exacta)
assert abs(dato("car-0-media") - PRIMA) < 3 * dt_exacta / math.sqrt(ESC)
impresa("car-veces", dato("car-5-margen") / dato("car-0-margen")); impresa("car-total", NCAR * dato("car-5-p") / 1e6)
impresa("car-falta", NCAR * (dato("car-5-p") - PRIMA) / 1e6)
orden = sorted(CARTERA[SIGMA])
radio = 1.96 * math.sqrt(ESC * 0.995 * 0.005)
igual("r6-rango", ESC * 0.995); igual("r6-radio", radio); igual("r6-dt-rango", math.sqrt(ESC * 0.995 * 0.005))
igual("r6-bajo", math.floor(9950 - radio)); igual("r6-alto", math.ceil(9950 + radio))
igual("car-ic-bajo", orden[9936 - 1]); igual("car-ic-alto", orden[9964 - 1])
igual("car-et-media", et(CARTERA[SIGMA])); impresa("car-et-media", dato("car-5-dt") / math.sqrt(ESC))
igual("gr-p", percentil(GRANDE, 99.5)); igual("gr-dt", desv(GRANDE)); impresa("gr-margen", 100 * (dato("gr-p") / PRIMA - 1))
igual("z995", cuantil(0.995))

# ---------------------------------------------------------------- la hoja de Excel: los mil primeros escenarios
JH, GH = J[:HOJA], GRANDE[:HOJA]
VH = [kp[j] for j in JH]
igual("h-viva", 100 * media(VH)); igual("h-viva-et", 100 * et(VH))
for p in (5, 50, 95):
    igual(f"h-edad-{p}", X + percentil(JH, p))
igual("h-media", media(GH)); igual("h-dt", desv(GH)); igual("h-et", et(GH)); igual("h-p95", percentil(GH, 95)); igual("h-p995", percentil(GH, 99.5))
impresa("h-dif", abs(dato("h-media") - dato("ren-eq"))); impresa("h-dif-veces", dato("h-dif") / dato("h-et")); impresa("h-viva-dif", abs(dato("h-viva") - dato("viva")))
assert 2.5 < et(VH) / et(VIVE) < 3.7                                          # con diez veces menos escenarios, unas tres veces más error
igual("xl-pago", 3600); igual("xl-sigma", 0.10)
J36 = pensionista(3600)
igual("xl-viva", 100 * media([kp[j] for j in J36[:HOJA]])); igual("xl-viva-libro", 100 * media([kp[j] for j in J36]))
igual("xl-viva-10", 100 * media([kp[j] for j in pensionista(3600, 0.10, HOJA)]))
j36 = retiros([1.04] * AÑOS, 3600)
igual("xl-fijo-edad", X + j36); igual("xl-fijo-viva", 100 * kp[j36])

# ---------------------------------------------------------------- problemas resueltos
# 1. la regla de la duración y sus límites
impresa("r1-mod", dato("s-dif-D3") / 1.04); igual("r1-mod", Ddif / 1.04)
for c, tasa in (("35", 0.035), ("2", 0.02)):
    impresa(f"r1-est-{c}", dato("s-dif-4") * (1 + (0.04 - tasa) * dato("r1-mod"))); igual(f"r1-est-{c}", VAL["dif"](I) * (1 + (0.04 - tasa) * Ddif / 1.04))
    igual(f"r1-ex-{c}", VAL["dif"](tasa))
    impresa(f"r1-err-{c}", 100 * (1 - dato(f"r1-est-{c}") / dato(f"r1-ex-{c}"))); impresa(f"r1-sube-{c}", 100 * (dato(f"r1-ex-{c}") / dato("s-dif-4") - 1))
impresa("r1-pct-35", 0.5 * dato("r1-mod")); impresa("r1-pct-2", 2 * dato("r1-mod"))
# 2. calce con dos bonos
w2 = (dato("s-ren-D") - 5) / 10
impresa("r2-w2", 100 * w2); impresa("r2-w1", 100 * (1 - w2)); impresa("r2-b2", PRIMA * w2); impresa("r2-b1", PRIMA * (1 - w2))
assert abs(dato("r2-b1") * 5 + dato("r2-b2") * 15 - PRIMA * dato("s-ren-D")) < 1e-6 and dato("r2-b1") + dato("r2-b2") == PRIMA
igual("r2-nom1", dato("r2-b1") * 1.04**5); igual("r2-nom2", dato("r2-b2") * 1.04**15)
for c, tasa in (("3", 0.03), ("5", 0.05)):
    igual(f"r2-f1-{c}", (1.04 / (1 + tasa)) ** 5); igual(f"r2-f2-{c}", (1.04 / (1 + tasa)) ** 15)
    impresa(f"r2-act-{c}", dato("r2-b1") * dato(f"r2-f1-{c}") + dato("r2-b2") * dato(f"r2-f2-{c}"))
    igual(f"r2-act-{c}", dato("r2-b1") * 1.04**5 / (1 + tasa) ** 5 + dato("r2-b2") * 1.04**15 / (1 + tasa) ** 15)      # los nominales, descontados
    impresa(f"r2-falta-{c}", dato(f"s-ren-{c}") - dato(f"r2-act-{c}"))
    assert dato(f"r2-falta-{c}") > 0                                          # falta dinero en los dos sentidos
impresa("r2-corto", PRIMA * dato("r2-f1-3")); impresa("r2-corto-falta", dato("s-ren-3") - dato("r2-corto"))
impresa("r2-falta-pct", 100 * dato("r2-falta-3") / dato("s-ren-3")); impresa("r2-corto-pct", 100 * dato("r2-corto-falta") / dato("s-ren-3"))
# 3. lo que puede rendir un fondo en veinte años
F0, NF = 10_000, 20
dt20 = SIGMA * math.sqrt(NF)
igual("r3-media", F0 * esperanza(math.exp, NF * DM, dt20)); igual("r3-media", F0 * 1.04**NF)
impresa("r3-suma", NF * dato("dmed")); igual("r3-dt", dt20); impresa("r3-mediana", F0 * math.exp(dato("r3-suma"))); igual("r3-mediana", F0 * math.exp(NF * DM))
igual("r3-z-media", dt20 / 2); impresa("r3-p-media", 100 * Phi(dato("r3-z-media")))
igual("r3-p-media", 100 * Phi((math.log(1.04**NF) - NF * DM) / dt20))
igual("r3-fijo3", F0 * 1.03**NF); igual("r3-ln3", NF * math.log(1.03))
impresa("r3-z-3", abs(dato("r3-ln3") - dato("r3-suma")) / dato("r3-dt")); impresa("r3-p-3", 100 * Phi(-dato("r3-z-3")))
igual("r3-p-3", 100 * Phi((NF * math.log(1.03) - NF * DM) / dt20))
impresa("r3-p5", F0 * math.exp(dato("r3-suma") - 1.645 * dato("r3-dt"))); igual("r3-p5", F0 * math.exp(NF * DM + cuantil(0.05) * dt20), 3.0)
impresa("r3-p5-tasa", 100 * ((dato("r3-p5") / F0) ** (1 / NF) - 1))
final = [F0 * math.prod(math.exp(DM + SIGMA * z) for z in Z[s, :NF]) for s in range(ESC)]
igual("r3-sim-p", 100 * sum(f < F0 * 1.04**NF for f in final) / ESC); igual("r3-sim-3", 100 * sum(f < F0 * 1.03**NF for f in final) / ESC)
igual("r3-sim-p5", percentil(final, 5))
assert dato("r3-p-media") > 50 and abs(dato("r3-sim-p") - dato("r3-p-media")) < 1.5 and abs(dato("r3-sim-3") - dato("r3-p-3")) < 1.5
# 4. el crédito y la vida entera con interés aleatorio
for c in ("tem", "vid"):
    igual(f"r4-{c}", VAL[c](IEQ)); impresa(f"r4-{c}-pct", 100 * (dato(f"r4-{c}") / dato(f"s-{c}-4") - 1)); impresa(f"r4-{c}-mas", dato(f"r4-{c}") - dato(f"s-{c}-4"))
    impresa(f"r4-{c}-regla", dato(f"s-{c}-D") * dato("r4-punto"))
impresa("r4-punto", (4 - dato("ieq")) / 1.04); igual("r4-punto", 100 * (I - IEQ) / 1.04)
fallece = [vive(H, 40, k) * q(H, 40 + k) for k in range(20)]                  # fallece en el año k + 1
tem = [80_000 * math.fsum(V[s, k + 1] * fallece[k] for k in range(20)) for s in range(ESC)]
igual("r4-sim", media(tem)); igual("r4-sim-et", et(tem))
assert abs(media(tem) - VAL["tem"](IEQ)) < 2 * et(tem)
# 5. cuántas pólizas reparten el riesgo
igual("r5-uno", (Ev(NPL, 2) - Ev(NPL) ** 2) / Ev(NPL, 2)); igual("r5-uno", 1 - math.exp(-NPL * SIGMA**2)); igual("r5-ns2", NPL * SIGMA**2)
impresa("r5-vida", dato("cd-q") / dato("cd-p") / dato("r5-uno")); impresa("r5-fallecimiento", dato("cd-p") / dato("cd-q") / dato("r5-uno"))
igual("r5-vida", T_MOR / T_INT); igual("r5-fallecimiento", p20 / (1 - p20) / (1 - math.exp(-NPL * SIGMA**2)))
# 6. cuántos escenarios hacen falta
impresa("r6-dif", dato("car-5-media") - dato("ren-eq")); impresa("r6-veces", dato("r6-dif") / dato("car-et-media"))
igual("r6-meta", 25); impresa("r6-esc", (dato("car-5-dt") / 25) ** 2); impresa("r6-esc-miles", dato("r6-esc") / 1000)
assert dato("r6-esc-red") == round(dato("r6-esc"), -3); vistas.add("r6-esc-red")
impresa("r6-hoja-et", dato("car-5-dt") / math.sqrt(HOJA)); impresa("r6-ancho", (dato("car-ic-alto") - dato("car-ic-bajo")) / 2)
assert dato("r6-ancho") > 1000 and dato("r6-veces") < 2 and dato("h-dif-veces") < 2
# 7. rendimientos que recuerdan
PHI = 0.5
cov = lambda j, k: sum(PHI ** (j - m) * PHI ** (k - m) for m in range(1, min(j, k) + 1))            # entre los desvíos de los años j y k, sobre σ²
suma = sum(cov(j, k) for j in range(1, NF + 1) for k in range(1, NF + 1))
igual("r7-phi", PHI); igual("r7-suma", suma); impresa("r7-dt", SIGMA * math.sqrt(dato("r7-suma"))); igual("r7-dt", SIGMA * math.sqrt(suma))
igual("r7-dt-0", dt20); igual("r7-veces", math.sqrt(suma) * SIGMA / dt20); igual("r7-limite", 1 / (1 - PHI)); igual("r7-var", SIGMA**2 * suma)
dtp = SIGMA * math.sqrt(suma)
evp = esperanza(lambda w: math.exp(-w), NF * DM, dtp)
cvp = math.sqrt(esperanza(lambda w: math.exp(-2 * w), NF * DM, dtp) - evp**2) / evp
igual("r7-ev", evp); impresa("r7-ev", math.exp(-dato("r3-suma") + dato("r7-dt") ** 2 / 2))
igual("r7-cv4", cvp); impresa("r7-cv4", math.sqrt(math.exp(dato("r7-dt") ** 2) - 1)); igual("r7-cv", 100 * cvp)
igual("r7-ieq", 100 * (evp ** (-1 / NF) - 1))
impresa("r7-dt-cd", CAP * dato("cd-p") * dato("r7-ev") * dato("r7-cv4")); igual("r7-dt-cd", CAP * p20 * evp * cvp, 1.0)
impresa("r7-cd-veces", dato("r7-dt-cd") / dato("cd-dt-int"))
VP = descuentos(SIGMA, PHI)[:, NF]
igual("r7-sim-ev", media(VP)); igual("r7-sim-et", et(VP)); igual("r7-sim-cv", 100 * desv(VP) / media(VP))
assert abs(media(VP) - evp) < 2.5 * et(VP) and 1.9 < dato("r7-cv4") / (dato("cv20") / 100) < 2.05      # “el doble que antes”
# 8. una tasa técnica prudente
for p, fila in zip((50, 75, 90, 95), cuadro("cap10_prudente")):
    fondo = percentil(GRANDE, p)
    a, b = -0.02, 0.2
    for _ in range(100):
        m = (a + b) / 2
        a, b = (m, b) if PEN * renta(M, X, m) > fondo else (a, m)
    tasa = (a + b) / 2
    igual(f"r8-f-{p}", fondo); igual(f"r8-t-{p}", 100 * tasa); igual(f"r8-pen-{p}", PRIMA * PEN / fondo)
    celda(fila[1], fondo); celda(fila[2], 100 * tasa); celda(fila[3], PRIMA * PEN / fondo)
impresa("r8-menos", 100 * (1 - dato("r8-pen-95") / dato("pen"))); igual("r8-a-95", renta(M, X, dato("r8-t-95") / 100)); impresa("r8-chk", PRIMA / dato("r8-a-95"))
assert abs(dato("r8-t-75") - 3) < 0.05 and abs(dato("r8-chk") - dato("r8-pen-95")) <= 3

# ---------------------------------------------------------------- ejercicios de sección
# 10.1
bono = lambda i: sum(50 / (1 + i) ** t for t in range(1, 5)) + 1000 / (1 + i) ** 4
igual("x11-V", bono(I)); igual("x11-D", dur(bono)); igual("x11-ex", bono(0.045))
for t in range(1, 5):
    igual(f"x11-c{t}", (1050 if t == 4 else 50) / 1.04**t)
impresa("x11-V", sum(dato(f"x11-c{t}") for t in range(1, 5))); impresa("x11-D", sum(t * dato(f"x11-c{t}") for t in range(1, 5)) / dato("x11-V"))
impresa("x11-pct", 0.5 * dato("x11-D") / 1.04); impresa("x11-baja", dato("x11-V") * 0.005 * dato("x11-D") / 1.04)
impresa("x11-ex-baja", dato("x11-V") - dato("x11-ex")); assert dato("x11-baja") > dato("x11-ex-baja")
for c in ("tem", "vid"):
    impresa(f"x12-{c}-pct", 0.5 * dato(f"s-{c}-D") / 1.04)
    impresa(f"x12-{c}-est", dato(f"s-{c}-4") * (1 - 0.005 * dato(f"s-{c}-D") / 1.04)); igual(f"x12-{c}-ex", VAL[c](0.045))
    impresa(f"x12-{c}-dif", dato(f"x12-{c}-ex") - dato(f"x12-{c}-est"))
assert dato("x12-vid-dif") > dato("x12-tem-dif") > 0
Ia = sum(1.04**-j * kp[j] * renta(M, X + j, I) for j in range(41))            # la renta creciente, como suma de rentas diferidas
igual("x13-Ia", Ia); impresa("x13-D", dato("x13-Ia") / dato("a65-4") - 1); assert dato("x13-D") == dato("s-ren-D")
# 10.2
S8 = 0.08
d8 = math.log(1.05) - S8**2 / 2
assert abs(esperanza(math.exp, d8, S8) - 1.05) < 1e-10
igual("x22-ln", math.log(1.05)); igual("x22-s2", S8**2 / 2); impresa("x22-d", dato("x22-ln") - dato("x22-s2")); igual("x22-d", d8)
igual("x22-ieq", 100 * (1 / esperanza(lambda w: math.exp(-w), d8, S8) - 1)); impresa("x22-ieq", 100 * (math.exp(dato("x22-d") - dato("x22-s2")) - 1))
igual("x22-z", d8 / S8); impresa("x22-p", 100 * Phi(-dato("x22-z"))); igual("x22-p", 100 * Phi(-d8 / S8))
SERIE = (7.2, -1.5, 4.8, 10.1, 2.3, -3.4, 6.0, 5.5)
logs = [math.log(1 + x / 100) for x in SERIE]
igual("x23-suma", math.fsum(logs)); igual("x23-d", media(logs)); igual("x23-s", desv(logs)); impresa("x23-d", dato("x23-suma") / 8)
impresa("x23-et", 100 * dato("x23-s") / math.sqrt(8))
impresa("x23-bajo", 100 * (dato("x23-d") - 2 * dato("x23-s") / math.sqrt(8))); impresa("x23-alto", 100 * (dato("x23-d") + 2 * dato("x23-s") / math.sqrt(8)))
impresa("x23-rend", 100 * (math.exp(dato("x23-d") + dato("x23-s") ** 2 / 2) - 1)); impresa("x23-ieq", 100 * (math.exp(dato("x23-d") - dato("x23-s") ** 2 / 2) - 1))
igual("x23-rend", 100 * (math.exp(media(logs) + desv(logs) ** 2 / 2) - 1)); igual("x23-ieq", 100 * (math.exp(media(logs) - desv(logs) ** 2 / 2) - 1))
# 10.3
igual("x31-n", 50); impresa("x31-dt", math.sqrt(dato("cd-dt-mor") ** 2 / 50 + dato("cd-dt-int") ** 2)); igual("x31-dt", math.sqrt(T_MOR / 50 + T_INT))
impresa("x31-parte", 100 * dato("cd-dt-int") ** 2 / (dato("cd-dt-mor") ** 2 / 50 + dato("cd-dt-int") ** 2)); igual("x31-parte", 100 * T_INT / (T_MOR / 50 + T_INT))
S2 = 0.02
o2 = dict(media_=math.log(1.04) - S2**2 / 2, sigma=S2)
igual("x32-ev", Ev(NPL, **o2)); impresa("x32-ev", dato("v20") * math.exp(NPL * S2**2)); igual("x32-cv", 100 * cv(NPL, **o2)); impresa("x32-cvf", dato("x32-cv") / 100)
igual("x32-uno", 1 - math.exp(-NPL * S2**2)); impresa("x32-lim", CAP * dato("cd-p") * dato("x32-ev") * dato("x32-cvf"))
igual("x32-lim", CAP * p20 * Ev(NPL, **o2) * cv(NPL, **o2)); impresa("x32-n", dato("cd-q") / dato("cd-p") / dato("x32-uno"))
igual("x32-n", (1 - p20) / p20 * Ev(NPL, 2, **o2) / (Ev(NPL, 2, **o2) - Ev(NPL, **o2) ** 2))
# 10.4
l = lambda edad: round(float(M.l(edad)))
igual("l65", l(65))
for c, u in (("a", 0.81), ("b", 0.05)):
    k = max(j for j in range(42) if kp[j] > u)
    igual(f"x41-u{c}", u); igual(f"x41-k{c}", k); igual(f"x41-e{c}", X + k); impresa(f"x41-l{c}", u * dato("l65"))
    igual(f"x41-l{c}0", l(X + k)); igual(f"x41-l{c}1", l(X + k + 1))
    assert dato(f"x41-l{c}0") > dato(f"x41-l{c}") >= dato(f"x41-l{c}1")       # con las cifras de la tabla impresa
assert dato("x41-ea") == 77 and dato("x41-eb") == 98                          # las edades escritas en el cuaderno
saldo = PRIMA
for n, z in enumerate((0.50, -1.20, 0.30), 1):
    igual(f"x42-z{n}", abs(z)); impresa(f"x42-d{n}", abs(dato("dmed") + SIGMA * z)); impresa(f"x42-f{n}", math.exp(dato("dmed") + SIGMA * z))
    impresa(f"x42-r{n}", abs(100 * (dato(f"x42-f{n}") - 1)))
    saldo = (saldo - dato("pen")) * dato(f"x42-f{n}")
    impresa(f"x42-b{n}", saldo)
    saldo = dato(f"x42-b{n}")
exacto = PRIMA
for z in (0.50, -1.20, 0.30):
    exacto = (exacto - 4205) * math.exp(DM + SIGMA * z)
assert abs(exacto - dato("x42-b3")) < 3
igual("x43-esc", 2500); igual("x43-media", 61_300); igual("x43-dt", 7_400); igual("x43-meta", 50)
impresa("x43-et", dato("x43-dt") / math.sqrt(dato("x43-esc"))); impresa("x43-radio", 1.96 * dato("x43-et"))
impresa("x43-bajo", dato("x43-media") - dato("x43-radio")); impresa("x43-alto", dato("x43-media") + dato("x43-radio")); impresa("x43-n", (dato("x43-dt") / dato("x43-meta")) ** 2)
# 10.5
impresa("x51-total", NCAR * dato("car-2-p") / 1e6); impresa("x51-margen", NCAR * (dato("car-2-p") - PRIMA) / 1e6)
impresa("x52-normal", dato("car-5-media") + dato("z995") * dato("car-5-dt")); impresa("x52-corta", dato("car-5-p") - dato("x52-normal"))
c5, m5 = CARTERA[SIGMA], media(CARTERA[SIGMA])
igual("x52-asim", (math.fsum((x - m5) ** 3 for x in c5) / ESC) / (math.fsum((x - m5) ** 2 for x in c5) / ESC) ** 1.5)
assert dato("x52-asim") > 0 and dato("x52-corta") > 0

# ---------------------------------------------------------------- problemas propuestos del final
w40 = (dato("s-dif-D") - 10) / 30
impresa("x61-w", 100 * w40); impresa("x61-b40", dato("s-dif-4") * w40); impresa("x61-b10", dato("s-dif-4") - dato("x61-b40"))
for n in (10, 40):
    igual(f"x61-f{n}-3", (1.04 / 1.03) ** n); igual(f"x61-f{n}-5", (1.04 / 1.05) ** n)
impresa("x61-act", dato("x61-b10") * dato("x61-f10-3") + dato("x61-b40") * dato("x61-f40-3")); impresa("x61-sobra", dato("x61-act") - dato("s-dif-3"))
impresa("x61-act5", dato("x61-b10") * dato("x61-f10-5") + dato("x61-b40") * dato("x61-f40-5")); impresa("x61-sobra5", dato("x61-act5") - dato("s-dif-5"))
igual("x61-act", dato("x61-b10") * 1.04**10 / 1.03**10 + dato("x61-b40") * 1.04**40 / 1.03**40, 1.0)
assert dato("x61-sobra") > 0 and dato("x61-sobra5") > 0                       # sobra dinero en los dos sentidos
pagos_dif = [PEN * vive(M, 45, t) / 1.04**t if t >= 20 else 0.0 for t in range(61)]
assert sum(pagos_dif[20:46]) / sum(pagos_dif) > 0.9                           # “se concentran entre los 20 y los 45 años”
A0, N30 = 5_000, 30
dt30 = SIGMA * math.sqrt(N30)
igual("x62-media", A0 * esperanza(math.exp, N30 * DM, dt30)); impresa("x62-suma", N30 * dato("dmed")); igual("x62-dt", dt30)
impresa("x62-mediana", A0 * math.exp(dato("x62-suma"))); igual("x62-mediana", A0 * math.exp(N30 * DM), 2.0)
igual("x62-fijo", A0 * 1.03**N30); igual("x62-ln3", N30 * math.log(1.03))
impresa("x62-z", abs(dato("x62-ln3") - dato("x62-suma")) / dato("x62-dt")); impresa("x62-p", 100 * Phi(-dato("x62-z")))
igual("x62-p", 100 * Phi((N30 * math.log(1.03) - N30 * DM) / dt30)); impresa("x62-p5", A0 * math.exp(dato("x62-suma") - 1.645 * dato("x62-dt")))
assert dato("x62-p") < dato("r3-p-3")                                         # a 30 años es menos probable quedar bajo el 3 % fijo
# E(v10 v20) = E(v10² e^{−W'}), con W' la suma de los diez años siguientes, independiente de v10
e10, e20, e10c, e20c = Ev(10), Ev(20), Ev(10, 2), Ev(20, 2)
cruz = e10c * Ev(10)
corr = (cruz - e10 * e20) / math.sqrt((e10c - e10**2) * (e20c - e20**2))
igual("x64-corr", corr); igual("x64-aprox", math.sqrt(0.5))
m10, m20 = media(V[:, 10]), media(V[:, 20])
sim = math.fsum((float(a) - m10) * (float(b) - m20) for a, b in zip(V[:, 10], V[:, 20])) / (ESC - 1) / (desv(V[:, 10]) * desv(V[:, 20]))
igual("x64-sim", sim); assert abs(sim - corr) < 0.02
# el retiro programado: lo que se cobra a los 85 años
rentas = [renta(M, X + k, I) for k in range(21)]
B85 = []
for s in range(ESC):
    fondo = float(PRIMA)
    for k in range(20):
        fondo = (fondo - fondo / rentas[k]) * math.exp(DM + SIGMA * Z[s, k])
    B85.append(fondo / rentas[20])
fondo = float(PRIMA)
for k in range(20):
    fondo = (fondo - fondo / rentas[k]) * 1.04
igual("x65-fijo", fondo / rentas[20]); igual("x65-fijo", PEN * kp[20]); assert dato("x65-fijo") == N5["r8-85"]      # la cifra del capítulo 5
for p in (5, 50, 95):
    igual(f"x65-sim-{p}", percentil(B85, p))
    igual(f"x65-ex-{p}", PEN * kp[20] * math.exp(-NF * SIGMA**2 / 2 + {5: -1.645, 50: 0.0, 95: 1.645}[p] * dt20))
    assert abs(dato(f"x65-sim-{p}") / dato(f"x65-ex-{p}") - 1) < 0.02         # la simulación coincide con la fórmula
igual("x65-factor", math.exp(-NF * SIGMA**2 / 2)); igual("x65-menos", 100 * sum(b < PEN * kp[20] for b in B85) / ESC)
igual("x65-menos-ex", 100 * Phi(dt20 / 2)); assert dato("x65-menos-ex") == dato("r3-p-media")

faltan = sorted(set(N.V) - vistas)
print(len(vistas), "de", len(N.V), "comprobadas. Sin segunda vía:", ", ".join(faltan) or "ninguna")

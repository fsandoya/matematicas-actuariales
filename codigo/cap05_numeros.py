"""Calcula todos los números que imprime el capítulo 5 y los guarda como \\valor{clave}."""
import math

import numpy as np
from scipy.optimize import brentq

from cap02_numeros import GRUPO
from cap03_modelos import constante
from comun import Numeros, filas
from mortalidad import iess2020
from seguros import Valores, renta_trazador, valor_actuarial

N = Numeros("cap05")
guardar = N.guardar
H, M = iess2020("h"), iess2020("m")
T = {"h": H, "m": M}
I, ANIO = 0.04, 2027
v, d, delta = 1 / (1 + I), I / (1 + I), math.log(1 + I)
V = {s: Valores(T[s], I) for s in "hm"}
VH, VM = V["h"], V["m"]
c12 = 11 / 24
guardar("d", d, 5); guardar("v", v, 5)

# ------------------------------------------------------------------ el caso: mujer de 65 años con $60,000
X, C, RETIRO = 65, 60_000, 450
d12 = 12 * (1 - v ** (1 / 12))


def duracion(retiro, capital=C):
    """Años que dura un capital si se retira la misma cantidad al principio de cada mes."""
    r = capital * d12 / (12 * retiro)
    return math.inf if r >= 1 else -math.log(1 - r) / delta


def vivo(t, x, n):
    """Probabilidad de vivir n años más, con n no entero (fallecimientos uniformes en el año)."""
    k = int(n); r = n - k
    return ((1 - r) * t.l(x + k) + r * t.l(x + k + 1)) / t.l(x)


dur = duracion(RETIRO)
guardar("caso-dura", dur, 1); guardar("caso-edad", X + dur, 1); guardar("caso-viva", 100 * vivo(M, X, dur), 0)
PEN = {s: C / 12 / V[s].af(X) for s in "hm"}
for s in "hm":
    W = V[s]
    guardar(f"a-{s}", W.a(X), 3); guardar(f"a2-{s}", W.a(X), 2); guardar(f"am-{s}", W.af(X), 3); guardar(f"pen-{s}", PEN[s], 0); guardar(f"anual-{s}", C / W.a(X), 0); guardar(f"A-{s}", W.A(X), 5)
    guardar(f"e0-{s}", T[s].e0(X), 1)
    n = duracion(PEN[s]); guardar(f"propia-dura-{s}", n, 1); guardar(f"propia-edad-{s}", X + n, 0); guardar(f"propia-viva-{s}", 100 * vivo(T[s], X, n), 0)
guardar("anual-menos", 100 * (1 - VH.a(X) / VM.a(X)), 0); guardar("e0-dif", M.e0(X) - H.e0(X), 0)

# ------------------------------------------------------------------ cuadro de rentas anuales que se compran con $60,000
cierta = VM.cierta
TIPOS = [("Vitalicia", r"$\ax{65}$", lambda W: W.a(X)), ("Temporal a 20 años", r"$\axt{65}{20}$", lambda W: W.a(X, 20)),
         ("Vitalicia, con 10 años garantizados", r"$\axg{65}{10}$", lambda W: cierta(10) + W.a(X, None, 10)),
         ("Diferida 10 años", r"$\axd{10}{65}$", lambda W: W.a(X, None, 10)), ("Cierta a 20 años", r"$\acierta{20}$", lambda W: cierta(20))]
filas("cap05_tipos", [[nom, simb] + [c for s in "mh" for c in ((f(V[s]), 3), (C / f(V[s]), 0))] for nom, simb, f in TIPOS])
for clave, f in (("gar", TIPOS[2][2]), ("dif", TIPOS[3][2]), ("temp", TIPOS[1][2]), ("cierta", TIPOS[4][2])):
    for s in "hm":
        guardar(f"{clave}-{s}", C / f(V[s]), 0); guardar(f"{clave}u-{s}", f(V[s]), 3)
guardar("gar-menos-m", 100 * (1 - TIPOS[0][2](VM) / TIPOS[2][2](VM)), 0); guardar("gar-menos-h", 100 * (1 - TIPOS[0][2](VH) / TIPOS[2][2](VH)), 0)
guardar("dif-viva", 100 * M.tpx(10, X), 0); guardar("dif-veces", VM.a(X) / VM.a(X, None, 10), 1)

# ------------------------------------------------------------------ rentas y seguros
guardar("dual", VM.A(X) + d * VM.a(X), 4)
ED = (55, 60, 65, 70, 75, 80, 85)
filas("cap05_valores", [[(x, 0)] + [c for s in "mh" for c in ((V[s].a(x), 3), (V[s].af(x), 3), (V[s].A(x), 4))] for x in ED])
credito = lambda t, x: 100 * ((1 + I) / (1 - t.q(x)) - 1 - I)
for x in (65, 75, 85, 95):
    for s in "hm":
        guardar(f"cred-{s}{x}", credito(T[s], x), 1)
guardar("rec-q", M.q(65), 5); guardar("rec-a66", VM.a(66), 4)
# un cliente que cancela con probabilidad constante: $25 al mes, 3 % mensual, 1 % de interés mensual
cli = lambda pago, baja, tasa: pago / (1 - (1 - baja) / (1 + tasa))
guardar("cli-a", cli(25, 0.03, 0.01), 0); guardar("cli-b", cli(25, 0.02, 0.01), 0); guardar("cli-sin", 25 / 0.03, 0); guardar("cli-pct", 100 * (cli(25, 0.02, 0.01) / cli(25, 0.03, 0.01) - 1), 0)
guardar("cli-f", cli(1, 0.03, 0.01), 2)

# ------------------------------------------------------------------ pagos mensuales: cuatro métodos
filas("cap05_metodos", [[(x, 0), (VM.a(x), 4), (VM.af(x), 4), (VM.woolhouse(x), 4), (renta_trazador(M, x, I), 4)] for x in (40, 65, 80, 95)])
for nom, val in (("corta", VM.af(X)), ("wool", VM.woolhouse(X)), ("traz", renta_trazador(M, X, I))):
    guardar(f"met-{nom}", val, 4); guardar(f"met-pen-{nom}", C / 12 / val, 2)
guardar("met-error", C * (VM.af(X) / renta_trazador(M, X, I) - 1), 0); guardar("met-mu", -0.5 * math.log((1 - M.q(64)) * (1 - M.q(65))), 5); guardar("c12", c12, 4)
guardar("traz-10", 100 * (Valores(M, 0.10).af(X) / renta_trazador(M, X, 0.10) - 1), 2); guardar("traz-04", 100 * (VM.af(X) / renta_trazador(M, X, I) - 1), 2)
guardar("traz-95", 100 * (VM.af(95) / renta_trazador(M, 95, I) - 1), 1)

# ------------------------------------------------------------------ pensiones que crecen
G = 0.02
for g in (2, 3):
    ie = (1 + I) / (1 + g / 100) - 1
    guardar(f"ie-{g}", 100 * ie, 2)
    for s in "hm":
        guardar(f"ag{g}-{s}", Valores(T[s], ie).a(X), 3); guardar(f"crece{g}-anual-{s}", C / Valores(T[s], ie).a(X), 0); guardar(f"crece{g}-{s}", C / 12 / V[s].af(X, g=g / 100), 0)
        assert abs(Valores(T[s], ie).a(X) - sum((1 + g / 100) ** k * V[s].E(k, X) for k in range(T[s].omega - X))) < 1e-10
P0, P2 = PEN["m"], C / 12 / VM.af(X, g=G)
guardar("crece-menos", 100 * (1 - P2 / P0), 0); cruce = math.log(P0 / P2) / math.log(1 + G); guardar("cruce", cruce, 1); guardar("cruce-edad", X + math.ceil(cruce), 0)
guardar("poder20", P0 / (1 + G) ** 20, 0); guardar("poder20-pct", 100 * (1 - (1 + G) ** -20), 0); guardar("nominal20", P2 * (1 + G) ** 20, 0)

# ------------------------------------------------------------------ el riesgo de vivir más
for s in "hm":
    A1, A2 = VH.A(X) if s == "h" else VM.A(X), Valores(T[s], (1 + I) ** 2 - 1).A(X)
    sd = math.sqrt(A2 - A1**2) / d
    guardar(f"sdY-{s}", sd, 3); guardar(f"cvY-{s}", 100 * sd / V[s].a(X), 0); guardar(f"sdUSD-{s}", C * sd / V[s].a(X), 0)
    for n in (100, 1_000, 10_000):
        guardar(f"margen-{s}-{n}", 100 * 2.326 * sd / V[s].a(X) / math.sqrt(n), 1)
n10 = brentq(lambda n: vivo(M, X, n) - 0.10, 5, 40); guardar("solo10", C * d12 / (12 * (1 - v**n10)), 0); guardar("solo10-edad", X + n10, 0)
cv = lambda s: math.sqrt(Valores(T[s], (1 + I) ** 2 - 1).A(X) - V[s].A(X) ** 2) / d / V[s].a(X)


def renta_mejora(t, x, i, r, anio=ANIO, desde=0):
    """Renta mensual de $1 al año, con mortalidad que mejora r al año desde 2016 (diagonal de la generación)."""
    f, w, p, tot = constante(r), 1 / (1 + i), 1.0, 0.0
    for k in range(t.omega - x):
        q = t.q(x + k) * (f(x + k, anio + k) if x + k < t.omega - 1 else 1.0)
        if k >= desde:
            tot += w**k * p * (1 - c12 * (1 - w * (1 - q)))
        p *= 1 - q
    return tot


def viven_mejora(t, x, n, r, anio=ANIO):
    f, p = constante(r), 1.0
    for k in range(n):
        p *= 1 - t.q(x + k) * f(x + k, anio + k)
    return p


ESC = [("Tabla IESS-2020 y 4\\,\\%", 0.04, 0.0, "base"), ("Mortalidad que mejora un 1\\,\\% anual", 0.04, 0.01, "mej"), ("Tasa del 3\\,\\%", 0.03, 0.0, "tasa"),
       ("Las dos cosas a la vez", 0.03, 0.01, "dos")]
ren = []
for nom, i, r, k in ESC:
    fila = [nom]
    for s in "mh":
        val = 12 * PEN[s] * renta_mejora(T[s], X, i, r)
        guardar(f"esc-{k}-{s}", val, 0); guardar(f"esc-{k}-pct-{s}", 100 * (val / C - 1), 0)
        fila += [(val, 0), "" if k == "base" else rf"$+{100 * (val / C - 1):.0f}$\,\%"]
    ren.append(fila)
assert abs(12 * PEN["m"] * renta_mejora(M, X, 0.04, 0) - C) < 1e-6
filas("cap05_escenarios", ren)

# ================================================================== problemas resueltos
# r1: hombre de 60 años, $500 al mes
W, x1, P1 = VH, 60, 500
r1 = dict(a=W.af(x1), b=W.af(x1, 15), c=W.af(x1, None, 5), d=cierta(10, 12) + W.af(x1, None, 10))
for k, val in r1.items():
    guardar(f"r1-{k}", 12 * P1 * val, 0); guardar(f"r1-u{k}", val, 3)
for x in (60, 65, 70, 75):
    guardar(f"r1-a{x}", W.af(x), 3)
for n in (5, 10, 15):
    guardar(f"r1-E{n}", W.E(n, x1), 5)
guardar("r1-c10", cierta(10, 12), 3); guardar("r1-gar", 12 * P1 * (r1["d"] - r1["a"]), 0); guardar("r1-gar-pct", 100 * (r1["d"] / r1["a"] - 1), 0)
guardar("r1-q10", 100 * H.tqx(10, 60), 0)

# r2: contrato de alquiler de un local, $1,200 al mes por 10 años; la empresa inquilina tiene 4 años (Lomax)
a_, b_, t0 = 1.6, 6.0, 4
S = lambda t: ((b_ + t0) / (b_ + t0 + t)) ** a_
j = np.arange(120)
r2 = 1_200 * (v ** (j / 12) * S(j / 12)).sum(); r2c = 1_200 * (v ** (j / 12)).sum()
guardar("r2", r2, 0); guardar("r2-cierta", r2c, 0); guardar("r2-razon", r2 / r2c, 3); guardar("r2-equiv", 1_200 * r2 / r2c, 0); guardar("r2-S10", 100 * S(10), 0)
E10 = v**10 * S(10); an2 = sum(v**k * S(k) for k in range(10))
guardar("r2-an", an2, 3); guardar("r2-E", E10, 4); guardar("r2-corta", 14_400 * (an2 - c12 * (1 - E10)), 0); guardar("r2-pierde", 100 * (1 - r2 / r2c), 0)

# r3: ¿basta con la esperanza de vida?
for s in "hm":
    e = T[s].e0(X); g3 = (1 - v**e) / d12
    guardar(f"r3-e-{s}", e, 2); guardar(f"r3-c-{s}", g3, 3); guardar(f"r3-usd-{s}", 12 * PEN[s] * g3, 0); guardar(f"r3-pct-{s}", 100 * (g3 / V[s].af(X) - 1), 0); guardar(f"r3-p-{s}", C / 12 / g3, 0)

# r4: una renta para la familia: hombre de 35 años, $1,000 al mes hasta completar 20 años
W4 = VH
c20, t20 = W4.cierta(20, 12), W4.af(35, 20)
r4 = 12_000 * (c20 - t20)
guardar("r4-c", c20, 4); guardar("r4-t", t20, 4); guardar("r4", r4, 0); guardar("r4-temp", 12_000 * c20 * W4.A(35, 20), 0); guardar("r4-cap", 12_000 * c20, 0); guardar("r4-q", 100 * H.tqx(20, 35), 0)
guardar("r4-equiv", r4 / W4.A(35, 20), 0); guardar("r4-menos", 100 * (1 - r4 / (12_000 * c20 * W4.A(35, 20))), 0)

# r5: pensión que devuelve lo que falte por cobrar
k5 = np.arange(M.omega - X); fallece = np.array([M.d(X + k) for k in k5]) / M.l(X)
def total5(P):
    falta = np.maximum(C - 12 * P * (k5 + 1), 0)
    return 12 * P * VM.af(X), (falta * v ** (k5 + 1.0) * fallece).sum()


P5 = brentq(lambda P: sum(total5(P)) - C, 300, PEN["m"])
filas("cap05_devolucion", [[(P, 0), (total5(P)[0], 0), (total5(P)[1], 0), (sum(total5(P)), 0)] for P in (PEN["m"], 330, round(P5))])
guardar("r5-P", P5, 0); guardar("r5-pen", total5(P5)[0], 0); guardar("r5-dev", total5(P5)[1], 0); guardar("r5-menos", 100 * (1 - P5 / PEN["m"]), 0); guardar("r5-resta", PEN["m"] - P5, 0); guardar("r5-anios", C / 12 / P5, 1)
guardar("r5-prob", 100 * M.tqx(math.floor(C / 12 / P5), X), 0)

# r6: lo que esconde una oferta de $330 al mes por $60,000
O = 330
guardar("r6-pct", 100 * O / PEN["m"], 0); guardar("r6-usd", 12 * O * VM.af(X), 0); guardar("r6-a", C / 12 / O, 3)
i6 = brentq(lambda t: Valores(M, t).af(X) - C / 12 / O, 0.01, 0.05); guardar("r6-i", 100 * i6, 1)
guardar("r6-mej", 12 * O * renta_mejora(M, X, I, 0.01), 0); guardar("r6-mej-pct", 100 * 12 * O * renta_mejora(M, X, I, 0.01) / C, 0)
i6m = brentq(lambda t: renta_mejora(M, X, t, 0.01) - C / 12 / O, 0.01, 0.05); guardar("r6-im", 100 * i6m, 1)

# r7: la promesa de la empresa a sus 220 trabajadoras: $400 al mes desde los 65
PENSION = 4_800
tot0 = tot1 = nom0 = 0.0; ren = []
for x, _, m in GRUPO:
    n = 65 - x
    u0 = PENSION * VM.af(x, None, n); u1 = PENSION * renta_mejora(M, x, I, 0.01, desde=n)
    tot0 += m * u0; tot1 += m * u1
    ren.append([(x, 0), (m, 0), (VM.E(n, x), 4), (u0, 0), (m * u0 / 1000, 0), (u1, 0), (m * u1 / 1000, 0)])
    if x in (27, 56):
        guardar(f"r7-u{x}", u0, 0)
filas("cap05_empresa", ren)
guardar("r7-t0", tot0 / 1000, 0); guardar("r7-t1", tot1 / 1000, 0); guardar("r7-m0", tot0 / 1e6, 2); guardar("r7-m1", tot1 / 1e6, 2); guardar("r7-pct", 100 * (tot1 / tot0 - 1), 0); guardar("r7-dif", (tot1 - tot0) / 1e3, 0)
for tasa in (3, 5):
    W7 = Valores(M, tasa / 100); t7 = sum(m * PENSION * W7.af(x, None, 65 - x) for x, _, m in GRUPO)
    guardar(f"r7-i{tasa}", t7 / 1e6, 2); guardar(f"r7-i{tasa}-pct", 100 * abs(t7 / tot0 - 1), 0)

# r8: retiro programado, una vez al año
P8 = C / VM.a(X); saldo, camino = C, []
for k in range(M.omega - X):
    pago = saldo / VM.a(X + k); camino.append((X + k, saldo, pago)); saldo = (saldo - pago) * (1 + I)
assert all(abs(p / P8 - M.tpx(k, X)) < 1e-9 for k, (_, _, p) in enumerate(camino))
filas("cap05_programado", [[(x, 0), (s, 0), (VM.a(x), 3), (p, 0), (M.tpx(x - X, X), 4)] for x, s, p in camino if x in (65, 70, 75, 80, 85, 90, 95)])
guardar("r8-P", P8, 0); guardar("r8-85", camino[20][2], 0); guardar("r8-85-pct", 100 * camino[20][2] / P8, 1); guardar("r8-s85", camino[20][1], 0)

# ================================================================== problemas propuestos
# símbolos: mujer de 70 años, $1,000 al año
W = VM
for k, val in (("a", W.a(70)), ("b", W.a(70, 10)), ("c", W.a(70, None, 5)), ("d", cierta(10) + W.a(70, None, 10)), ("e", W.a(70) - 1)):
    guardar(f"p1-{k}", 1000 * val, 0)
# tabla pequeña al 5 %
w = 1 / 1.05
a90, a902, A90 = 1 + 0.7 * w + 0.3 * w**2, 1 + 0.7 * w, 0.3 * w + 0.4 * w**2 + 0.3 * w**3
guardar("p2-a", a90, 4); guardar("p2-v", a90 - 1, 4); guardar("p2-t", a902, 4); guardar("p2-A", A90, 4); guardar("p2-d", 0.05 / 1.05, 5); assert abs(A90 + 0.05 / 1.05 * a90 - 1) < 1e-12
guardar("p2-I", 1 + 2 * 0.7 * w + 3 * 0.3 * w**2, 4); guardar("p2-d1", 0.7 * w + 0.3 * w**2, 4); guardar("p2-d2", 0.3 * w**2, 4)
# vida lineal: omega = 101, 80 años, 5 %
guardar("p3", sum((21 - k) / 21 * w**k for k in range(1, 21)), 4); guardar("p3-a20", (1 - w**20) / 0.05, 4)
# varianza con dos datos
d4 = 1 / 25; A4 = 1 - d4 * 10; dd4 = 1 - (24 / 25) ** 2; A24 = 1 - dd4 * 6
guardar("p4-A", A4, 2); guardar("p4-2A", A24, 4); guardar("p4-dd", dd4, 4); guardar("p4-var", (A24 - A4**2) / d4**2, 0); guardar("p4-sd", math.sqrt((A24 - A4**2) / d4**2), 1); guardar("p4-usd", 1_000 * math.sqrt((A24 - A4**2) / d4**2), 0)
# crédito de mortalidad
for x in (40, 95):
    guardar(f"p5-{x}", 100 * ((1 + I) / (1 - M.q(x)) - 1), 1)
guardar("p5-q95", M.q(95), 4)
for s in "hm":
    guardar(f"p5-edad-{s}", next(x for x in range(60, 100) if credito(T[s], x) > 2), 0)
# cliente: $30 al mes, 2.5 % de bajas, 0.8 % mensual
guardar("p6-a", cli(30, 0.025, 0.008), 0); guardar("p6-b", cli(30, 0.02, 0.008), 0); guardar("p6-dif", cli(30, 0.02, 0.008) - cli(30, 0.025, 0.008), 0); guardar("p6-meses", 1 / 0.025, 0)
# pagos fraccionados: hombre de 70 años, $50,000
for m_ in (12, 4, 2):
    val = VH.af(70, veces=m_); guardar(f"p7-{m_}", val, 3); guardar(f"p7-pago{m_}", 50_000 / m_ / val, 2)
guardar("p7-a", VH.a(70), 3); guardar("p7-w", VH.woolhouse(70), 3); guardar("p7-pagow", 50_000 / 12 / VH.woolhouse(70), 2)
# mujer de 60 años, $300 cada trimestre durante diez años
guardar("p8-a", VM.a(60, 10), 3); guardar("p8-E", VM.E(10, 60), 4); guardar("p8", 1_200 * VM.af(60, 10, veces=4), 0); guardar("p8-u", VM.af(60, 10, veces=4), 3)
guardar("p8-c", 1_200 * cierta(10, 4), 0); guardar("p8-dif", 1_200 * (cierta(10, 4) - VM.af(60, 10, veces=4)), 0); guardar("p8-mal", 1_200 * (VM.a(60, 10) - 3 / 8), 0)
# renta continua con fuerza constante
guardar("p9-a", 1 / 0.09, 2); guardar("p9-A", 0.05 / 0.09, 4); guardar("p9-pct", 100 * 0.04 / 0.09, 0)
# pensión creciente al 3 %, hombre
Pf, Pc = PEN["h"], C / 12 / VH.af(X, g=0.03); nc = math.log(Pf / Pc) / math.log(1.03)
guardar("p10-P", Pc, 0); guardar("p10-n", nc, 1); guardar("p10-anio", math.ceil(nc) + 1, 0); guardar("p10-edad", X + math.ceil(nc), 0); guardar("p10-prob", 100 * H.tpx(math.ceil(nc), X), 0)
# renta a medida: hombre de 35 años, vencida: 500, 600, ..., 1,000 y cinco años más
pagos = [500 + 100 * k for k in range(6)] + [1_000] * 5
guardar("p12", sum(b * VH.E(k + 1, 35) for k, b in enumerate(pagos)), 0); guardar("p12-cierta", sum(b * v ** (k + 1) for k, b in enumerate(pagos)), 0)
# retiro con un 10 % de riesgo de quedarse sin dinero, hombre de 65
n13 = brentq(lambda n: vivo(H, X, n) - 0.10, 5, 40); guardar("p13-n", n13, 1); guardar("p13-edad", X + n13, 0); R13 = C * d12 / (12 * (1 - v**n13)); guardar("p13-R", R13, 0); guardar("p13-pct", 100 * R13 / PEN["h"], 0)
# cartera: margen del 1 %
for s in "hm":
    guardar(f"p14-{s}", math.ceil((2.326 * cv(s) / 0.01) ** 2), 0)
# conmutación en la tabla pequeña (edades 90 a 92, con v^(x-90) para tener números sencillos)
D = [1000, 700 * w, 300 * w**2]; Cc = [300 * w, 400 * w**2, 300 * w**3]
NN = [sum(D[k:]) for k in range(3)]; MM = [sum(Cc[k:]) for k in range(3)]
filas("cap05_conmuta", [[(90 + k, 0), (D[k], 2), (NN[k], 2), (Cc[k], 2), (MM[k], 2)] for k in range(3)]); assert abs(MM[0] - D[0] + 0.05 / 1.05 * NN[0]) < 1e-9; guardar("p15-a91", NN[1] / D[1], 4)
# conmutación con la tabla de mujeres y el 4 %: los símbolos que da el enunciado y lo que se calcula con ellos
Dx = lambda x: M.l(x) * v**x
Nx = lambda x: sum(Dx(y) for y in range(x, 106))
for x in (65, 85):
    guardar(f"cm-D{x}", Dx(x), 2); guardar(f"cm-N{x}", Nx(x), 2)
guardar("cm-E", N["cm-D85"] / N["cm-D65"], 4); guardar("cm-a", (N["cm-N65"] - N["cm-N85"]) / N["cm-D65"], 3)
assert round(VM.E(20, X), 4) == N["cm-E"] and round(VM.a(X, 20), 3) == N["cm-a"]          # con todos los decimales sale lo mismo
# Buscar objetivo: oferta de $380 al mes a un hombre de 65
guardar("p16-i", 100 * brentq(lambda t: Valores(H, t).af(X) - C / 12 / 380, 0.01, 0.06), 1); guardar("p16-pct", 100 * 380 / PEN["h"], 0)
# esperar tres años
P18 = C * 1.04**3 / 12 / VM.af(68); guardar("p18-P", P18, 0); guardar("p18-pct", 100 * (P18 / PEN["m"] - 1), 0); guardar("p18-C", C * 1.04**3, 0); guardar("p18-int", 100 * (1.04**3 - 1), 0)
guardar("p18-vida", 100 * (VM.af(65) / VM.af(68) - 1), 0); guardar("p18-q", 100 * M.tqx(3, 65), 1); guardar("p18-deja", 36 * PEN["m"], 0); guardar("p18-mas", P18 - PEN["m"], 0); guardar("p18-anios", 3 * PEN["m"] / (P18 - PEN["m"]), 0)
# universidad de la nieta: abuela de 62, cinco pagos de $3,000 desde dentro de 8 años
guardar("p19-a", 3_000 * VM.a(62, 5, 8), 0); guardar("p19-b", 3_000 * v**8 * cierta(5), 0); guardar("p19-dif", 3_000 * (v**8 * cierta(5) - VM.a(62, 5, 8)), 0)
# ahorrar para la pensión: mujer de 50 años, $800 al mes desde los 65, creciendo un 2 %
c65 = 9_600 * VM.af(65, g=0.02); guardar("p20-65", c65, 0); guardar("p20-E", c65 * VM.E(15, 50), 0); guardar("p20-b", c65 * v**15, 0); guardar("p20-pct", 100 * (1 - VM.E(15, 50) / v**15), 0)
# mejora: mujer de 40 años en 2027, $1,000 al mes desde los 65
u0, u1 = 12_000 * VM.af(40, None, 25), 12_000 * renta_mejora(M, 40, I, 0.01, desde=25)
guardar("p21-0", u0, 0); guardar("p21-1", u1, 0); guardar("p21-pct", 100 * (u1 / u0 - 1), 0); guardar("p21-l", 100 * (viven_mejora(M, 40, 25, 0.01) / M.tpx(25, 40) - 1), 1)
guardar("p21-a", 100 * ((u1 / viven_mejora(M, 40, 25, 0.01)) / (u0 / M.tpx(25, 40)) - 1), 0)
# ¿cuándo baja a la mitad el retiro programado?
guardar("p22-edad", next(X + k for k in range(41) if M.tpx(k, X) < 0.5), 0); guardar("p22-med", M.mediana(X), 1)
# riesgo común: la mejora será 0, 1 o 2 % para todos
val = np.array([12 * PEN["m"] * renta_mejora(M, X, I, r) for r in (0.0, 0.01, 0.02)]); entre = val.std()
dentro = C * cv("m")
guardar("p23-m", val.mean(), 0); guardar("p23-entre", entre, 0)
for n in (100, 10_000):
    guardar(f"p23-{n}", math.sqrt(dentro**2 / n + entre**2), 0); guardar(f"p23-solo{n}", dentro / math.sqrt(n), 0)
guardar("p23-0", val[0], 0); guardar("p23-1", val[1], 0); guardar("p23-2", val[2], 0)

N.escribir()
if __name__ == "__main__":
    print("\n".join(f"{k}={x.replace('{,}', ',')}" for k, x in N.V.items()))

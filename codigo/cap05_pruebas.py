"""Comprueba por una segunda vía los resultados del capítulo 5: recursión, mes a mes, simulación y fracciones."""
import math
from fractions import Fraction as Fr

import numpy as np
import sympy as sp
from scipy.integrate import quad

from cap05_numeros import N
from mortalidad import DATOS, iess2020

H, M = iess2020("h"), iess2020("m")
num = N.__getitem__
azar = np.random.default_rng(5027)
v = 1 / 1.04
vistas = set()


def igual(clave, valor, tol=None):
    """Compara con el número impreso; sin tolerancia solo se admite su redondeo."""
    texto = N.V[clave].replace("{,}", "")
    tol = tol or 0.5 * 10 ** -(len(texto.split(".")[1]) if "." in texto else 0) + 1e-9
    assert abs(num(clave) - valor) <= tol, (clave, num(clave), valor)
    vistas.add(clave)
    print(f"{clave:14s} libro {num(clave):>11}   segunda vía {valor:.5f}")


# ---------------------------------------------------------------- rentas por recursión hacia atrás, a partir solo de q(x)
def renta(t, x, i=0.04, g=0.0, m=1, q=None):
    """Vitalicia de 1 al año en m pagos que suben g cada año; q(y, k) permite otra mortalidad."""
    q = q or (lambda y, k: t.q(y))
    a, w, c = 0.0, 1 / (1 + i), (m - 1) / (2 * m)
    for y in range(105, x - 1, -1):
        p = 1 - q(y, y - x) if y < 105 else 0.0
        # los m pagos del año con valores en línea recta entre 1 y w·p
        primero = sum(1 - (j / m) * (1 - w * p) for j in range(m)) / m
        a = primero + w * p * (1 + g) * a
    assert abs(c - (m - 1) / (2 * m)) < 1e-12
    return a


def E(t, n, x, i=0.04):
    return math.prod((1 - t.q(y)) / (1 + i) for y in range(x, x + n))


def cierta(n, m=1, i=0.04):
    """Renta cierta con valores en línea recta dentro de cada año."""
    return sum((1 + i) ** -k * (1 - (j / m) * (1 - 1 / (1 + i))) / m for k in range(n) for j in range(m))


def A(t, x, i=0.04):
    return sum((1 + i) ** -(k + 1) * t.d(x + k) / t.l(x) for k in range(106 - x))


# ---------------------------------------------------------------- el caso: se retira mes a mes hasta agotar el dinero
def dura(retiro, capital=60_000.0, i=0.04):
    r, meses = (1 + i) ** (1 / 12), 0
    while capital >= retiro:
        capital, meses = (capital - retiro) * r, meses + 1
    return (meses + capital / retiro) / 12


def vive(t, x, n):
    k = int(n)
    return t.l(x + k) / t.l(x) * (1 - (n - k) * t.q(x + k))


igual("caso-dura", dura(450), 0.06); igual("caso-edad", 65 + dura(450), 0.06); igual("caso-viva", 100 * vive(M, 65, dura(450)), 0.51)
for t, s in ((H, "h"), (M, "m")):
    a, am = renta(t, 65), renta(t, 65, m=12); P = 5_000 / am
    igual(f"a-{s}", a); igual(f"am-{s}", am); igual(f"pen-{s}", P); igual(f"anual-{s}", 60_000 / a); igual(f"A-{s}", A(t, 65))
    igual(f"propia-dura-{s}", dura(P), 0.06); igual(f"propia-edad-{s}", 65 + dura(P), 0.51); igual(f"propia-viva-{s}", 100 * vive(t, 65, dura(P)), 0.51)
    dif = E(t, 10, 65) * renta(t, 75)
    igual(f"gar-{s}", 60_000 / (cierta(10) + dif)); igual(f"dif-{s}", 60_000 / dif); igual(f"temp-{s}", 60_000 / (a - E(t, 20, 65) * renta(t, 85))); igual(f"cierta-{s}", 60_000 / cierta(20))
    igual(f"gar-menos-{s}", 100 * (1 - a / (cierta(10) + dif)))
    for x in (65, 75, 85, 95):
        igual(f"cred-{s}{x}", 100 * 1.04 * t.q(x) / (1 - t.q(x)))
igual("solo10-edad", 65 + dura(271), 0.6); assert abs(vive(M, 65, dura(271)) - 0.10) < 0.01; vistas.add("solo10")
igual("dif-veces", num("dif-m") / num("anual-m")); igual("dif-viva", 100 * M.l(75) / M.l(65)); igual("dual", A(M, 65) + 0.04 / 1.04 * renta(M, 65))

# ---------------------------------------------------------------- un cliente: simulación de meses de permanencia
for clave, baja in (("cli-a", 0.03), ("cli-b", 0.02)):
    meses = azar.geometric(baja, 2_000_000)                     # número de cuotas que paga
    igual(clave, 25 * (1 - 1.01 ** -meses.astype(float)).mean() / (1 - 1 / 1.01), 1.5)
igual("cli-pct", 100 * (0.04 / 0.03 - 1)); igual("cli-f", 1.01 / 0.04)

# ---------------------------------------------------------------- pagos mensuales: integral suave por Gompertz local y Woolhouse
mu = -0.5 * math.log((1 - M.q(64)) * (1 - M.q(65)))
igual("met-corta", renta(M, 65) - 11 / 24); igual("met-wool", renta(M, 65) - 11 / 24 - 143 / 1728 * (math.log(1.04) + mu)); igual("met-error", 60_000 * (num("met-corta") / num("met-traz") - 1), 0.6)
# comprobación exacta de Woolhouse con una ley de Gompertz, donde se conoce la supervivencia en cualquier instante
sg = lambda t: math.exp(-0.0088 / math.log(1.1) * (1.1**t - 1)) * v**t
exacta, anual = sum(sg(j / 12) for j in range(12 * 60)) / 12, sum(sg(k) for k in range(60))
assert abs(anual - 11 / 24 - 143 / 1728 * (math.log(1.04) + 0.0088) - exacta) < 2e-5 and anual - 11 / 24 - exacta > 2e-3

# ---------------------------------------------------------------- pensiones que crecen: pagos uno por uno
def mensual(t, x, P, i=0.04, g=0.0):
    """Valor de P al mes, sumando los pagos uno por uno con valores en línea recta dentro del año."""
    tot = 0.0
    for k in range(106 - x):
        e0, e1 = E(t, k, x, i), E(t, k + 1, x, i) if x + k < 105 else 0.0
        tot += sum(P * (1 + g) ** k * (e0 + j / 12 * (e1 - e0)) for j in range(12))
    return tot


for t, s in ((H, "h"), (M, "m")):
    for g in (2, 3):
        igual(f"crece{g}-{s}", 60_000 / mensual(t, 65, 1.0, g=g / 100))
P0, P2 = 60_000 / mensual(M, 65, 1.0), 60_000 / mensual(M, 65, 1.0, g=0.02)
igual("cruce-edad", next(65 + k for k in range(50) if P2 * 1.02**k > P0)); igual("poder20", P0 / 1.02**20); igual("poder20-pct", 100 * (1 - 1.02**-20)); igual("crece-menos", 100 * (1 - P2 / P0)); igual("ie-2", 100 * (0.02 / 1.02))

# ---------------------------------------------------------------- riesgo: simulación de vidas
def fallecimientos(t, x, n):
    """Años enteros vividos por n personas de edad x."""
    p = np.array([t.d(x + k) for k in range(106 - x)]); return azar.choice(len(p), size=n, p=p / p.sum())


for t, s in ((H, "h"), (M, "m")):
    K = fallecimientos(t, 65, 1_500_000); Y = (1 - v ** (K + 1.0)) / (1 - v)
    igual(f"sdY-{s}", Y.std(), 0.012); igual(f"cvY-{s}", 100 * Y.std() / Y.mean(), 0.7)
    for n in (100, 1_000, 10_000):
        igual(f"margen-{s}-{n}", 232.6 * Y.std() / Y.mean() / math.sqrt(n), 0.06)
    igual(f"sdUSD-{s}", 60_000 * Y.std() / Y.mean(), 60)
print("proporción que cobra más de lo que pagó, mujeres:", round((Y > renta(M, 65)).mean(), 3)); assert 0.57 < (Y > renta(M, 65)).mean() < 0.63

# ---------------------------------------------------------------- otras hipótesis: mortalidad con mejora, por recursión
mejora = lambda t, r, x: lambda y, k: t.q(y) * ((1 - r) ** (2027 + k - 2016) if y < 105 else 1)
for t, s in ((H, "h"), (M, "m")):
    P = 5_000 / renta(t, 65, m=12)
    for k, i, r in (("mej", 0.04, 0.01), ("tasa", 0.03, 0.0), ("dos", 0.03, 0.01)):
        val = 12 * P * renta(t, 65, i, m=12, q=mejora(t, r, 65)); igual(f"esc-{k}-{s}", val); igual(f"esc-{k}-pct-{s}", 100 * (val / 60_000 - 1))

# ================================================================ problemas resueltos
a12 = lambda t, x, **k: renta(t, x, m=12, **k)
igual("r1-a", mensual(H, 60, 500)); igual("r1-b", 6_000 * (a12(H, 60) - E(H, 15, 60) * a12(H, 75))); igual("r1-c", 6_000 * E(H, 5, 60) * a12(H, 65)); igual("r1-d", 6_000 * (cierta(10, 12) + E(H, 10, 60) * a12(H, 70)))
igual("r1-q10", 100 * (1 - H.l(70) / H.l(60)))
# alquiler: simulación de cierres con la transformada inversa de Lomax
T = 10 * (azar.random(3_000_000) ** (-1 / 1.6) - 1); pagos = np.minimum(np.floor(12 * T) + 1, 120)
igual("r2", 1_200 * ((1 - v ** (pagos / 12)) / (1 - v ** (1 / 12))).mean(), 60); igual("r2-S10", 100 * (T > 10).mean(), 0.6); igual("r2-equiv", 1_200 * num("r2") / num("r2-cierta")); igual("r2-pierde", 100 * (1 - num("r2") / num("r2-cierta")))
igual("r2-cierta", sum(1_200 * v ** (j / 12) for j in range(120))); igual("r2-corta", 14_400 * sum((e0 + e1) / 2 + (e0 - e1) / 24 for e0, e1 in ((v**k * (10 / (10 + k)) ** 1.6, v ** (k + 1) * (10 / (11 + k)) ** 1.6) for k in range(10))))
for t, s in ((H, "h"), (M, "m")):
    e = sum(t.l(y) for y in range(66, 106)) / t.l(65) + 0.5; d12 = 12 * (1 - v ** (1 / 12)); g = (1 - v**e) / d12
    igual(f"r3-e-{s}", e); igual(f"r3-c-{s}", g); igual(f"r3-p-{s}", 5_000 / g); igual(f"r3-pct-{s}", 100 * (g / a12(t, 65) - 1))
# familia: cada pago mensual por la probabilidad de que él ya no viva (valores en línea recta dentro del año)
fam = sum(1_000 * ((v**k - E(H, k, 35)) * (1 - j / 12) + (v ** (k + 1) - E(H, k + 1, 35)) * j / 12) for k in range(20) for j in range(12))
igual("r4", fam); cap = 12_000 * cierta(20, 12); igual("r4-cap", cap); tem = cap * sum(v ** (k + 1) * H.d(35 + k) / H.l(35) for k in range(20)); igual("r4-temp", tem); igual("r4-menos", 100 * (1 - fam / tem))
exacto = sum(1_000 * v ** (m / 12) * (1 - vive(H, 35, m / 12)) for m in range(240)); print("renta familiar con pagos exactos:", round(exacto)); assert abs(exacto / fam - 1) < 0.01
# devolución: simulación de la edad al fallecer con la pensión del libro
K = fallecimientos(M, 65, 3_000_000).astype(float); dev = np.maximum(60_000 - 12 * num("r5-P") * (K + 1), 0) * v ** (K + 1)
igual("r5-dev", dev.mean(), 25); igual("r5-prob", 100 * (dev > 0).mean(), 0.6); igual("r5-anios", 5_000 / num("r5-P")); assert abs(mensual(M, 65, num("r5-P")) + dev.mean() - 60_000) < 60
igual("r5-menos", 100 * (1 - num("r5-P") / P0), 0.51); igual("r5-resta", P0 - num("r5-P"), 0.8)
igual("r6-usd", mensual(M, 65, 330)); igual("r6-pct", 100 * 330 / P0); igual("r6-a", 60_000 / 3_960); assert abs(mensual(M, 65, 330, i=num("r6-i") / 100) - 60_000) < 350; vistas.add("r6-i")
igual("r6-mej", 3_960 * renta(M, 65, m=12, q=mejora(M, 0.01, 65))); assert abs(3_960 * renta(M, 65, num("r6-im") / 100, m=12, q=mejora(M, 0.01, 65)) - 60_000) < 350; vistas.add("r6-im")


def diferida(x, i=0.04, r=0.0):
    """$1 al mes desde los 65 para una mujer de edad x en 2027, con la diagonal de su generación."""
    q = mejora(M, r, x); e = math.prod((1 - q(y, y - x)) / (1 + i) for y in range(x, 65))
    return 12 * e * renta(M, 65, i, m=12, q=lambda y, k: q(y, y - x))


grupo = ((27, 62), (36, 78), (45, 54), (56, 26))
for clave, i, r in (("r7-t0", 0.04, 0.0), ("r7-t1", 0.04, 0.01)):
    igual(clave, sum(n * 400 * diferida(x, i, r) for x, n in grupo) / 1_000)
igual("r7-i3", sum(n * 400 * diferida(x, 0.03) for x, n in grupo) / 1e6); igual("r7-i5", sum(n * 400 * diferida(x, 0.05) for x, n in grupo) / 1e6)
igual("r7-pct", 100 * (num("r7-t1") / num("r7-t0") - 1)); igual("r7-i3-pct", 100 * (num("r7-i3") * 1_000 / num("r7-t0") - 1)); igual("r7-i5-pct", 100 * (1 - num("r7-i5") * 1_000 / num("r7-t0")), 0.6)
if (DATOS / "cepal_ecuador_1950_2010.csv").exists():        # el capítulo 3 necesita las tablas de la CEPAL (datos/LEAME.md)
    from cap03_numeros import N as N3
    print("razón entre pagos sin y con interés:", round(N3["r8-usd0"] / num("r7-m0"), 2), round(N3["r8-usd1"] / num("r7-m1"), 2))
igual("r8-P", 60_000 / renta(M, 65)); igual("r8-85", 60_000 / renta(M, 65) * M.l(85) / M.l(65)); igual("r8-85-pct", 100 * M.l(85) / M.l(65), 0.6); igual("r8-s85", 60_000 / renta(M, 65) * M.l(85) / M.l(65) * renta(M, 85))

# ================================================================ problemas propuestos
igual("p1-a", 1_000 * renta(M, 70)); igual("p1-b", 1_000 * sum(E(M, k, 70) for k in range(10))); igual("p1-c", 1_000 * E(M, 5, 70) * renta(M, 75)); igual("p1-d", 1_000 * (cierta(10) + E(M, 10, 70) * renta(M, 80))); igual("p1-e", 1_000 * E(M, 1, 70) * renta(M, 71))
w = Fr(20, 21); pr = (Fr(3, 10), Fr(4, 10), Fr(3, 10))
igual("p2-a", float(sum(p * sum(w**j for j in range(k + 1)) for k, p in enumerate(pr)))); igual("p2-v", float(sum(p * sum(w**j for j in range(1, k + 1)) for k, p in enumerate(pr)))); igual("p2-t", float(1 + Fr(7, 10) * w))
igual("p2-A", float(sum(p * w ** (k + 1) for k, p in enumerate(pr)))); igual("p2-I", float(sum(p * sum((j + 1) * w**j for j in range(k + 1)) for k, p in enumerate(pr)))); igual("p2-d", 1 / 21)
igual("p2-d1", float(Fr(7, 10) * w + Fr(3, 10) * w**2)); igual("p2-d2", float(Fr(3, 10) * w**2))
a20 = sum(1.05**-k for k in range(1, 21)); igual("p3", (20 - a20) / (21 * 0.05)); igual("p3-a20", a20); igual("p3", sum(1 / 21 * sum(1.05**-j for j in range(1, k + 1)) for k in range(21)))
d = Fr(1, 25); A1, A2 = 1 - d * 10, 1 - (1 - Fr(24, 25) ** 2) * 6; igual("p4-var", float((A2 - A1**2) / d**2)); igual("p4-sd", math.sqrt((A2 - A1**2) / d**2)); igual("p4-usd", 1_000 * math.sqrt((A2 - A1**2) / d**2)); igual("p4-A", float(A1)); igual("p4-2A", float(A2)); igual("p4-dd", float(1 - Fr(24, 25) ** 2))
igual("p5-40", 100 * (1.04 / (1 - M.q(40)) - 1)); igual("p5-95", 100 * (1.04 / (1 - M.q(95)) - 1)); igual("p5-q95", M.q(95))
for t, s in ((H, "h"), (M, "m")):
    x = int(num(f"p5-edad-{s}")); assert 1.04 * t.q(x) / (1 - t.q(x)) > 0.02 >= 1.04 * t.q(x - 1) / (1 - t.q(x - 1)); vistas.add(f"p5-edad-{s}")
igual("p6-a", sum(30 * (0.975 / 1.008) ** k for k in range(5_000))); igual("p6-b", sum(30 * (0.98 / 1.008) ** k for k in range(5_000))); igual("p6-dif", 30 * 1.008 * (1 / 0.028 - 1 / 0.033)); igual("p6-meses", sum(0.975**k for k in range(5_000)))
for m in (12, 4, 2):
    igual(f"p7-pago{m}", 50_000 / m / renta(H, 70, m=m)); igual(f"p7-{m}", renta(H, 70, m=m))
mu70 = -0.5 * math.log((1 - H.q(69)) * (1 - H.q(70))); igual("p7-pagow", 50_000 / 12 / (renta(H, 70) - 11 / 24 - 143 / 1728 * (math.log(1.04) + mu70)))
igual("p8", 1_200 * (num("p8-a") - 3 / 8 * (1 - num("p8-E"))), 1); igual("p8-c", 1_200 * cierta(10, 4)); igual("p8-a", sum(E(M, k, 60) for k in range(10))); igual("p8-E", E(M, 10, 60)); igual("p8-u", num("p8") / 1_200, 1e-3)
igual("p9-a", quad(lambda t: math.exp(-0.09 * t), 0, 500)[0]); igual("p9-A", quad(lambda t: 0.05 * math.exp(-0.09 * t), 0, 500)[0]); igual("p9-pct", 100 * 0.04 * quad(lambda t: math.exp(-0.09 * t), 0, 500)[0])
Pf, Pc = 60_000 / mensual(H, 65, 1.0), 60_000 / mensual(H, 65, 1.0, g=0.03); ed = next(65 + k for k in range(50) if Pc * 1.03**k > Pf)
igual("p10-P", Pc); igual("p10-edad", ed); igual("p10-prob", 100 * H.l(ed) / H.l(65)); igual("p10-anio", ed - 65 + 1)
b = [500, 600, 700, 800, 900, 1_000] + [1_000] * 5; igual("p12", sum(x * E(H, k, 35) for k, x in enumerate(b, 1))); igual("p12-cierta", sum(x * v**k for k, x in enumerate(b, 1)))
assert abs(vive(H, 65, dura(num("p13-R"))) - 0.10) < 0.01; igual("p13-edad", 65 + dura(num("p13-R")), 0.7); igual("p13-pct", 100 * num("p13-R") / Pf, 0.6); vistas |= {"p13-R"}
for t, s in ((H, "h"), (M, "m")):
    j2 = 1.04**2 - 1; var = (A(t, 65, j2) - A(t, 65) ** 2) / (0.04 / 1.04) ** 2; igual(f"p14-{s}", math.ceil((232.6 * math.sqrt(var) / renta(t, 65)) ** 2))
assert abs(mensual(H, 65, 380, i=num("p16-i") / 100) - 60_000) < 350; igual("p16-pct", 100 * 380 / Pf); vistas.add("p16-i")
igual("p18-C", 60_000 * 1.04**3); igual("p18-P", 60_000 * 1.04**3 / mensual(M, 68, 1.0)); igual("p18-pct", 100 * (60_000 * 1.04**3 / mensual(M, 68, 1.0) / P0 - 1)); igual("p18-int", 100 * (1.04**3 - 1)); igual("p18-vida", 100 * (a12(M, 65) / a12(M, 68) - 1)); igual("p18-q", 100 * (1 - M.l(68) / M.l(65)))
igual("p19-a", 3_000 * sum(E(M, k, 62) for k in range(8, 13))); igual("p19-b", 3_000 * sum(v**k for k in range(8, 13)))
c65 = mensual(M, 65, 800, g=0.02); igual("p20-65", c65); igual("p20-E", c65 * E(M, 15, 50)); igual("p20-b", c65 * v**15); igual("p20-pct", 100 * (1 - M.l(65) / M.l(50)))
u0, u1 = 1_000 * diferida(40), 1_000 * diferida(40, r=0.01); igual("p21-0", u0); igual("p21-1", u1); igual("p21-pct", 100 * (u1 / u0 - 1))
llega = math.prod((1 - M.q(y) * 0.99 ** (11 + y - 40)) / (1 - M.q(y)) for y in range(40, 65)); igual("p21-l", 100 * (llega - 1)); igual("p21-a", 100 * (u1 / u0 / llega - 1))
K = fallecimientos(M, 65, 1_000_000) + azar.random(1_000_000); igual("p22-med", 65 + np.median(K), 0.1); ed = next(65 + k for k in range(41) if M.l(65 + k) / M.l(65) < 0.5); igual("p22-edad", ed)
val = [12 * P0 * renta(M, 65, m=12, q=mejora(M, r, 65)) for r in (0, 0.01, 0.02)]
for k in range(3):
    igual(f"p23-{k}", val[k])
tau = math.sqrt(sum((x - sum(val) / 3) ** 2 for x in val) / 3); igual("p23-entre", tau); igual("p23-m", sum(val) / 3)
for n in (100, 10_000):
    # se simula la mejora común y el promedio de n pensiones
    medio = np.array(val)[azar.integers(0, 3, 2_000_000)] + num("sdUSD-m") / math.sqrt(n) * azar.standard_normal(2_000_000)
    igual(f"p23-{n}", medio.std(), 8); igual(f"p23-solo{n}", num("sdUSD-m") / math.sqrt(n), 0.6)

# ---------------------------------------------------------------- identidades con símbolos, en una tabla general de tres edades
q0, q1, i = sp.symbols("q0 q1 i", positive=True); V = 1 / (1 + i); D = i / (1 + i); p0, p1 = 1 - q0, 1 - q1
a2, a1 = sp.Integer(1), 1 + V * p1; a0 = 1 + V * p0 * a1; A2_ = V; A1_ = V * q1 + V * p1 * A2_; A0_ = V * q0 + V * p0 * A1_
E1, E2 = V * p0, V**2 * p0 * p1
assert sp.simplify(A0_ + D * a0 - 1) == 0 and sp.simplify((a0 - 1) * (1 + i) - p0 * a1) == 0                         # dualidad y recursión
assert sp.simplify((1 + E1) - (E1 + E2) - (1 - E2)) == 0                                                             # p:relaciones5 a), n = 2
assert sp.simplify(V * p1 / E2 - (1 + i) / p0) == 0                                                                  # b)
assert sp.simplify(V * p0 - (a0 - 1) / a1) == 0 and sp.simplify(V * p0 - a0 / a1) != 0                               # c)
assert sp.simplify((1 + E1) - (a0 - E2 * a2)) == 0 and sp.simplify((1 + E1) - (a0 - a2)) != 0                        # d)
D_, C_ = [1, V * p0, V**2 * p0 * p1], [V * q0, V**2 * p0 * q1, V**3 * p0 * p1]                                       # p:conmutacion5
assert all(sp.simplify(sum(C_[k:]) - (D_[k] - D * sum(D_[k:]))) == 0 for k in range(3))

# ---------------------------------------------------------------- piezas intermedias que también se imprimen
igual("d", 1 - v); igual("c12", 11 / 24); igual("a2-m", renta(M, 65)); igual("a2-h", renta(H, 65))
for t, s in ((H, "h"), (M, "m")):
    igual(f"e0-{s}", sum(t.l(y) for y in range(66, 106)) / t.l(65) + 0.5)
for n in (5, 10, 15):
    igual(f"r1-E{n}", H.l(60 + n) / H.l(60) / 1.04**n)
for x in (60, 65, 70, 75):
    igual(f"r1-a{x}", a12(H, x))
igual("r1-c10", cierta(10, 12)); igual("r1-gar-pct", 100 * (num("r1-d") / num("r1-a") - 1))
for k in "bcd":
    igual(f"r1-u{k}", num(f"r1-{k}") / 6_000)
igual("r2-an", sum(v**k * (10 / (10 + k)) ** 1.6 for k in range(10))); igual("r2-E", v**10 * 0.5**1.6); igual("r4-c", cierta(20, 12)); igual("r4-t", mensual(H, 35, 1.0) / 12 - E(H, 20, 35) * mensual(H, 55, 1.0) / 12)
igual("r6-mej-pct", num("r6-mej") / 600); igual("r7-m0", num("r7-t0") / 1_000); igual("r7-m1", num("r7-t1") / 1_000); vistas.add("r5-P")
wool = lambda x, i: renta(M, x, i) - 11 / 24 - 143 / 1728 * (math.log(1 + i) - 0.5 * math.log((1 - M.q(x - 1)) * (1 - M.q(x))))
igual("traz-10", 100 * ((renta(M, 65, 0.10) - 11 / 24) / wool(65, 0.10) - 1), 0.011); igual("traz-95", 100 * ((renta(M, 95) - 11 / 24) / wool(95, 0.04) - 1), 0.051); igual("met-traz", wool(65, 0.04), 2e-4)
igual("p8-dif", num("p8-c") - num("p8"), 1.01); igual("p8-mal", 1_200 * (num("p8-a") - 0.375), 1); igual("p15-a91", 1 + 300 / 700 / 1.05)
# símbolos de conmutación de la tabla de mujeres, hechos solo con q(x); y las respuestas, también con los datos impresos
lM = {15: 100_000.0}
for y in range(15, 105):
    lM[y + 1] = lM[y] * (1 - M.q(y))
Dm = {y: lM[y] * v**y for y in lM}; Nm = {y: sum(Dm[z] for z in range(y, 106)) for y in (65, 85)}
igual("cm-D65", Dm[65]); igual("cm-N65", Nm[65]); igual("cm-D85", Dm[85]); igual("cm-N85", Nm[85])
igual("cm-E", E(M, 20, 65)); igual("cm-a", renta(M, 65) - E(M, 20, 65) * renta(M, 85))
igual("cm-E", num("cm-D85") / num("cm-D65")); igual("cm-a", (num("cm-N65") - num("cm-N85")) / num("cm-D65"))
igual("p18-deja", 36 * P0); igual("p18-mas", num("p18-P") - P0, 0.6); igual("p18-anios", 3 * P0 / (60_000 * 1.04**3 / mensual(M, 68, 1.0) - P0)); igual("p19-dif", num("p19-b") - num("p19-a"), 1.01)
faltan = sorted(set(N.V) - vistas)
print("Todo coincide. Claves sin segunda vía (auxiliares):", ", ".join(faltan))

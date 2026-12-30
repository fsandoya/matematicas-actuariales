"""Comprueba por una segunda vía los resultados del capítulo 4: simulación, integrales, fracciones y recursiones."""
import math
from fractions import Fraction as Fr

import numpy as np
import sympy as sp
from scipy.integrate import quad

from cap02_numeros import GRUPO
from cap04_numeros import N
from mortalidad import iess2020

H, M = iess2020("h"), iess2020("m")
num = N.__getitem__
azar = np.random.default_rng(4027)
v = 1 / 1.04
delta = math.log(1.04)


def igual(clave, valor, tol):
    assert abs(num(clave) - valor) <= tol, (clave, num(clave), valor)
    print(f"{clave:14s} libro {num(clave):>11}   segunda vía {valor:.5f}")


def mitad(dec):
    """Tolerancia que solo admite el redondeo a dec decimales."""
    return 0.5 * 10**-dec + 1e-9


# ---------------------------------------------------------------- valores por recursión hacia atrás, sin sumas
def A(t, x, i=0.04, k=1):
    """Vida entera; con k=2, el segundo momento."""
    a = 1.0
    for y in range(105, x - 1, -1):
        a = (t.q(y) + (1 - t.q(y)) * a) / (1 + i) ** k if y < 105 else (1 + i) ** -k
    return a


def E(t, n, x, i=0.04):
    e = 1.0
    for y in range(x, x + n):
        e *= (1 - t.q(y)) / (1 + i)
    return e


def temp(t, x, n, i=0.04, k=1):
    j = (1 + i) ** k - 1
    return A(t, x, i, k) - E(t, n, x, j) * A(t, x + n, i, k)


for t, s in ((H, "h"), (M, "m")):
    igual(f"caso-temp-{s}", 80_000 * temp(t, 40, 20), 0.51); igual(f"caso-dot-{s}", 80_000 * E(t, 20, 40), 0.51)
    igual(f"caso-mix-{s}", 80_000 * (temp(t, 40, 20) + E(t, 20, 40)), 0.51); igual(f"caso-vida-{s}", 80_000 * A(t, 40), 0.51)
    igual(f"caso-dif-{s}", 80_000 * E(t, 20, 40) * A(t, 60), 0.51)
igual("temp-menos", 100 * (1 - temp(M, 40, 20) / temp(H, 40, 20)), 0.51); igual("rec-A40", A(H, 40), mitad(5)); igual("rec-A41", A(H, 41), mitad(5))
igual("i3-vida", 80_000 * A(H, 40, 0.03), 0.51); igual("i3-vida-pct", 100 * (A(H, 40, 0.03) / A(H, 40) - 1), 0.51)
igual("i3-temp-pct", 100 * (temp(H, 40, 20, 0.03) / temp(H, 40, 20) - 1), 0.51)

# ---------------------------------------------------------------- pago inmediato: integral con fallecimientos uniformes en cada año
def continuo(t, x, n):
    tot = 0.0
    for k in range(n):
        tot += t.d(x + k) / t.l(x) * quad(lambda s: math.exp(-delta * (k + s)), 0, 1)[0]
    return tot


igual("inm-temp", 80_000 * continuo(H, 40, 20), 0.51); igual("inm-mix", 80_000 * (continuo(H, 40, 20) + E(H, 20, 40)), 0.51)
igual("gar", 12_000 * quad(lambda t: 0.06 * math.exp(-(0.06 + delta) * t), 0, 5)[0], 0.51); igual("gar-entera", quad(lambda t: 0.06 * math.exp(-(0.06 + delta) * t), 0, 500)[0], mitad(4))

# ---------------------------------------------------------------- desgravamen: saldo mes a mes y simulación de deudores
j, cuota = 0.0075, num("cuota")
igual("cuota", 80_000 / sum(1.0075**-m for m in range(1, 241)), 0.006)
sal = [80_000.0]
for m in range(240):
    sal.append(sal[-1] * (1 + j) - 80_000 / sum(1.0075**-m for m in range(1, 241)))
assert abs(sal[-1]) < 1e-6
igual("saldo-10", sal[120], 0.51); igual("saldo-19", sal[228], 0.51)
for t, s in ((H, "h"), (M, "m")):
    # hacia atrás: valor del seguro y de la base al principio de cada año
    w = b = 0.0
    for k in range(19, -1, -1):
        q = t.q(40 + k); w = v * (q * sal[12 * k] + (1 - q) * w); b = sal[12 * k] + v * (1 - q) * b
    igual(f"des-{s}", w, 0.51); igual(f"des-tasa-{s}", 100 * w / b, mitad(2)); igual(f"des-base-{s}", b, 0.51); igual(f"des-cobro-{s}", 0.005 * b, 0.51)
    lx = np.array([t.l(40 + k) for k in range(67)]) / t.l(40)
    T = np.interp(azar.random(1_500_000), 1 - lx, np.arange(67.0))            # vida futura con fallecimientos uniformes en el año
    mes = np.floor(12 * T).astype(int); z = np.where(mes < 240, np.array(sal)[np.minimum(mes, 240)] * v ** ((mes + 1) / 12), 0.0)
    igual(f"des-mes-{s}", z.mean(), 4 * z.std() / math.sqrt(len(z)) + 0.5)

# ---------------------------------------------------------------- distribución: simulación de la vida de 1.5 millones de hombres
lx = np.array([H.l(40 + k) for k in range(67)]) / H.l(40)
K = np.floor(np.interp(azar.random(1_500_000), 1 - lx, np.arange(67.0))).astype(int)
paga = 80_000 * v ** (K + 1.0)
for nom, z in (("temp", np.where(K < 20, paga, 0)), ("mix", np.where(K < 20, paga, 80_000 * v**20)), ("vida", paga)):
    igual(f"caso-{nom}-h", z.mean(), 4 * z.std() / math.sqrt(len(z)) + 0.5); igual(f"sd-{nom}", z.std(), 0.005 * z.std())
igual("sd-vida", 80_000 * math.sqrt(A(H, 40, 0.04, 2) - A(H, 40) ** 2), 0.51)
sdt = 80_000 * math.sqrt(temp(H, 40, 20, 0.04, 2) - temp(H, 40, 20) ** 2); igual("sd-temp", sdt, 0.51)
igual("sd-mix", 80_000 * math.sqrt(temp(H, 40, 20, 0.04, 2) + E(H, 20, 40, 0.0816) - (temp(H, 40, 20) + E(H, 20, 40)) ** 2), 0.51)
igual("cv-temp", sdt / 80_000 / temp(H, 40, 20), mitad(2)); igual("fondo-temp-100", 80_000 * temp(H, 40, 20) + 2.32635 * sdt / 10, 0.6)
peor = 1.0; w = 0.0
for k in range(20):
    q = 1.1 * H.q(40 + k); w += peor * q * v ** (k + 1); peor *= 1 - q
igual("peor10-pct", 100 * (w / temp(H, 40, 20) - 1), 0.51)

# ================================================================ problemas resueltos
igual("r1-a", 50_000 * A(M, 35), 0.51); igual("r1-b", 50_000 * temp(M, 35, 10), 0.51); igual("r1-c", 50_000 * E(M, 10, 35) * A(M, 45), 0.51)
igual("r1-d", 50_000 * (E(M, 25, 35) * A(M, 60) - E(M, 30, 35) * A(M, 65)), 0.51); igual("r1-prob", (M.l(60) - M.l(65)) / M.l(35), mitad(4))
pi = 9_000.0                                              # devolución de la prima: iteración de punto fijo
for _ in range(60):
    pi = 20_000 * E(M, 20, 45) + pi * temp(M, 45, 20)
igual("r2-pi", pi, 0.51); igual("r2-banco", 20_000 / 1.04**20, 0.51)
h = 1e-5
igual("r3-der", -(A(H, 40, 0.04 + h) - A(H, 40, 0.04 - h)) / (2 * h), mitad(3)); igual("r3-ex", 80_000 * A(H, 40, 0.035), 0.51)
igual("r3-IA", sum(E(H, k, 40) * A(H, 40 + k) for k in range(66)), mitad(3))          # creciente = suma de diferidos
igual("r3-lin", 80_000 * (A(H, 40) + 0.005 * num("r3-der")), 0.6)
q = sp.symbols("q", positive=True); q = sp.solve(sp.Eq(sp.Rational(106, 100) * sp.Rational(2, 5), q + (1 - q) * sp.Rational(2, 5)), q)[0]
assert q == sp.Rational(1, 25); m2 = q / (sp.Rational(106, 100) ** 2 - 1 + q)
igual("r4-2A", float(m2), mitad(4)); igual("r4-sd", math.sqrt(m2 - sp.Rational(4, 25)), mitad(3))
n = azar.geometric(0.04, 2_000_000); assert abs((1.06**-n.astype(float)).mean() - 0.4) < 0.001 and abs((1.06**-n.astype(float)).std() - num("r4-sd")) < 0.001
t5 = azar.exponential(1 / 0.0025, 4_000_000); acc = azar.random(4_000_000) < 0.2; z = np.where(t5 < 10, np.where(acc, 60_000, 30_000) * np.exp(-0.04 * t5), 0)
igual("r5-E", z.mean(), 4 * z.std() / 2_000); igual("r5-sd", z.std(), 25)
igual("r5-E", 90 * quad(lambda t: math.exp(-0.0425 * t), 0, 10)[0], 0.51); igual("r5-p", 100 * (t5 < 10).mean(), 0.06)
igual("r5-sd", math.sqrt((30_000**2 * 0.002 + 60_000**2 * 0.0005) * quad(lambda t: math.exp(-0.0825 * t), 0, 10)[0] - (90 * quad(lambda t: math.exp(-0.0425 * t), 0, 10)[0]) ** 2), 0.51)
S6 = lambda t, t0: ((6 + t0) / (6 + t0 + t)) ** 1.6
for nom, t0 in (("n", 0), ("v", 4)):
    w = b = 0.0
    for k, s in zip((2, 1, 0), (20_000, 40_000, 60_000)):
        p = S6(k + 1, t0) / S6(k, t0); w = v * ((1 - p) * 0.6 * s + p * w); b = s + v * p * b
    igual(f"r6-{nom}", w, 0.51); igual(f"r6-{nom}-tasa", 100 * w / b, mitad(1))
print("Parte del costo que cae en el primer año:", [round(num(f"r6-{a}-c1") / num(f"r6-{a}"), 2) for a in "nv"])
fallecimientos = sum(azar.binomial(a, t.q(x), 1_000_000) for x, h_, m_ in GRUPO for a, t in ((h_, H), (m_, M)))
igual("r7-fallecimientos", fallecimientos.mean(), 0.004); igual("r7-prima", 20_000 * v * fallecimientos.mean(), 80); igual("r7-p3mas", (fallecimientos >= 3).mean(), 0.0015)
for k in range(3):
    igual(f"r7-p{k}", (fallecimientos == k).mean(), 0.0025)
assert (fallecimientos <= 3).mean() > 0.99 > (fallecimientos <= 2).mean()
def tasa(t, x):
    w = b = 0.0
    for k in range(19, -1, -1):
        q = t.q(x + k); w = v * (q * sal[12 * k] + (1 - q) * w); b = sal[12 * k] + v * (1 - q) * b
    return 100 * w / b


igual("r8-30m", tasa(M, 30), mitad(2)); igual("r8-60h", tasa(H, 60), mitad(2)); assert tasa(H, 60) / tasa(M, 30) > 20
for t, s in ((H, "h"), (M, "m")):
    c = int(num(f"r8-cruce-{s}")); assert tasa(t, c - 1) < 0.5 < tasa(t, c)

# ================================================================ problemas propuestos
igual("p1-v", 1 / 1.05, mitad(5)); igual("p1-i12", 12 * (math.exp(math.log(1.05) / 12) - 1), mitad(5)); igual("p1-dobla", 0.69315 / 0.04879, 0.06); igual("p1-vp", 10_000 * 1.05**-8, 0.006)
ms = [1, 2, 4, 12, 365]; js = [m * (1.05 ** (1 / m) - 1) for m in ms]; assert all(a > b for a, b in zip(js, js[1:])) and js[-1] > math.log(1.05)
sup20 = math.prod(1 - H.q(40 + k) for k in range(20))          # de mil hombres de 40 años, los que llegan a los 60
igual("vivos1000-h", 1000 * sup20, 0.5); igual("fallecimientos1000-h", 1000 * (1 - sup20), 0.5)
# tasa técnica: segunda vía con logaritmos, y la cuenta de b) con la cifra impresa en a)
igual("p23-4", 100_000 * math.exp(-25 * math.log(1.04)), 0.5); igual("p23-3", 100_000 * math.exp(-25 * math.log(1.03)), 0.5)
igual("p23-pct", 100 * ((1.04 / 1.03) ** 25 - 1), 0.5); igual("p23-acum", 100_000 * (1.03 / 1.04) ** 25, 0.5)
igual("p23-falta", 100_000 * (1 - (1.03 / 1.04) ** 25), 0.5); assert abs(num("p23-4") * 1.03**25 - num("p23-acum")) < 1
igual("p2-a", 1000 * temp(H, 30, 15), 0.006); igual("p2-b", 1000 * (E(H, 10, 30) * A(H, 40) - E(H, 30, 30) * A(H, 60)), 0.006)
igual("p2-c", 1000 * E(H, 30, 30), 0.006); igual("p2-d", 1000 * (temp(H, 30, 15) + E(H, 15, 30)), 0.006)
w = Fr(20, 21); a92 = w; a91 = w * (Fr(4, 7) + Fr(3, 7) * a92); a90 = w * (Fr(3, 10) + Fr(7, 10) * a91); e90 = w**2 * Fr(3, 10)
igual("p3-A", float(a90), mitad(4)); igual("p3-E", float(e90), mitad(4)); igual("p3-M", float(a90 + e90 * (1 - a92)), mitad(4)); igual("p3-A91", float(a91), mitad(4))
w2 = w**2; b92 = w2; b91 = w2 * (Fr(4, 7) + Fr(3, 7) * b92); b90 = w2 * (Fr(3, 10) + Fr(7, 10) * b91)
igual("p3-2A", float(b90), mitad(4)); igual("p3-sd", math.sqrt(b90 - a90**2), mitad(4))
for t in (H, M):                                          # el mixto nunca tiene menos valor que v^n
    for x in range(20, 86, 5):
        for n in (1, 10, 20):
            assert temp(t, x, n) + E(t, n, x) >= v**n - 1e-12 and abs(temp(t, x, n) + E(t, n, x) - A(t, x) - E(t, n, x) * (1 - A(t, x + n))) < 1e-12
a77 = sp.symbols("a"); a77 = sp.solve(sp.Eq(sp.Rational(103, 100) * sp.Rational(4, 5), sp.Rational(73, 1000) + sp.Rational(927, 1000) * a77), a77)[0]
igual("p5-A77", float(a77), mitad(4))
F, n = 1e6 * 80 * temp(H, 40, 20), 1000.0                 # fondo de 1,000 asegurados: valor prospectivo
igual("p6-F0", F / 1e6, mitad(3)); igual("p6-F1", 1000 * (1 - H.q(40)) * 80_000 * temp(H, 41, 19) / 1e6, mitad(3))
igual("p6-vivos", 1000 * H.l(50) / H.l(40), 0.06); igual("p6-F10", 1000 * H.l(50) / H.l(40) * 80_000 * temp(H, 50, 10) / 1e6, mitad(3)); igual("p6-porvivo", 80_000 * temp(H, 50, 10), 0.51)
T = azar.exponential(50, 4_000_000); z = np.where(T > 5, np.exp(-0.04 * T), 0)
igual("p7-E", z.mean(), 0.0004); igual("p7-var", z.var(), 0.0003); igual("p7-med", np.median(z), 0.001); igual("p7-0", (z == 0).mean(), 0.0006)
igual("p7-E", quad(lambda t: 0.02 * math.exp(-0.06 * t), 5, 800)[0], mitad(4)); igual("p7-var", quad(lambda t: 0.02 * math.exp(-0.1 * t), 5, 800)[0] - quad(lambda t: 0.02 * math.exp(-0.06 * t), 5, 800)[0] ** 2, mitad(4))
igual("p8-bien", 80_000 * (continuo(M, 40, 20) + E(M, 20, 40)), 0.51); igual("p8-mal", 80_000 * 0.04 / delta * (temp(M, 40, 20) + E(M, 20, 40)), 0.51)
igual("p8-dif", 80_000 * (0.04 / delta - 1) * E(M, 20, 40), 0.51)
s_ = [Fr(1), Fr(99, 100), Fr(99, 100) * Fr(98, 100)]; q_ = [Fr(1, 100), Fr(2, 100), Fr(3, 100)]; w = Fr(25, 26); un = [w ** (k + 1) * s_[k] * q_[k] for k in range(3)]
I3, D3, A3 = sum((k + 1) * un[k] for k in range(3)), sum((3 - k) * un[k] for k in range(3)), sum(un); assert I3 + D3 == 4 * A3
igual("p9-I", float(I3), mitad(5)); igual("p9-D", float(D3), mitad(5)); igual("p9-A", float(A3), mitad(5))
igual("p10-a", 1000 * sum(temp(H, 40, n) for n in range(1, 11)), 0.006)                # decreciente = suma de temporales
igual("p10-b", 1000 * (sum(temp(H, 40, n) for n in range(1, 5)) + 6 * temp(H, 40, 5)), 0.006)
igual("p11-E", 50_000 / 1.02 * A(M, 35, 1.04 / 1.02 - 1), 0.51); igual("p11-i", 100 * (0.02 / 1.02), mitad(4)); igual("p11-fijo", 50_000 * A(M, 35), 0.51)
igual("p12-p", (paga > 80_000 * A(H, 40)).mean(), 0.0015); lim = 40 + math.log(1 / A(H, 40)) / delta; assert int(lim) == num("p12-edad")
igual("p12-95", np.quantile(paga, 0.95), 1.0)
for nom, t0 in (("temp", (temp(H, 40, 20), temp(H, 40, 20, 0.04, 2))), ("vida", (A(H, 40), A(H, 40, 0.04, 2)))):
    m, n = t0[0], int(num(f"p13-{nom}")); margen = lambda k: 2.32635 * math.sqrt((t0[1] - m**2) / k) / m; assert margen(n) <= 0.1 < margen(n - 2); print(f"p13-{nom:10s} libro {n}")
z1, z2 = np.where(K < 20, v ** (K + 1.0), 0), np.where(K >= 20, v**20, 0)
igual("p14-vt", z1.var(), 2e-4); igual("p14-ve", z2.var(), 1e-4); igual("p14-cov", np.cov(z1, z2)[0, 1], 1e-4); igual("p14-vm", (z1 + z2).var(), 3e-5)
i_ = num("p21-i") / 100; assert 80_000 * A(H, 40, i_ - 0.00006) > 25_000 > 80_000 * A(H, 40, i_ + 0.00006); print("p21-i          libro", num("p21-i"))
for t in (H, M):                                          # p:vf4 a): el temporal crece con la edad
    y = [temp(t, x, 20) for x in range(40, 81)]; assert all(a < b for a, b in zip(y, y[1:]))
pm = 80_000 * (temp(H, 40, 20) + E(H, 20, 40)); igual("p16-tir", 100 * (math.exp(math.log(80_000 / pm) / 20) - 1), mitad(2)); igual("p16-tir5", 100 * (math.exp(math.log(80_000 / pm) / 5) - 1), mitad(1))
igual("p16-cara", 1.1 * pm, 0.51); igual("p16-tir10", 100 * ((80_000 / 1.1 / pm) ** 0.05 - 1), mitad(2))
u = 12 * azar.random(4_000_000); igual("p17-E", (5_000 * 1.08**-u).mean(), 2.5); igual("p17-3", np.where(u < 3, 5_000 * 1.08**-u, 0).mean(), 4)
igual("p17-E", quad(lambda t: 5_000 / 12 * 1.08**-t, 0, 12)[0], 0.51); igual("p17-3", quad(lambda t: 5_000 / 12 * 1.08**-t, 0, 3)[0], 0.51)
for nom, n in (("temp", 20), ("vida", 66)):
    w = 0.0
    for k in range(n - 1, -1, -1):
        q = 1.0 if 40 + k == 105 else H.q(40 + k) * 0.99 ** (11 + k); w = v * (q + (1 - q) * w)
    igual(f"p18-{nom}", 80_000 * w, 0.51); igual(f"p18-{nom}-pct", 100 * (1 - w / (temp(H, 40, 20) if n == 20 else A(H, 40))), 0.51)
w = 0.0
for s in (20_000, 40_000, 60_000):
    p = math.exp(-0.16); w = v * ((1 - p) * 0.6 * s + p * w)
igual("p19", w, 0.51)
gr = sum((40_000 if x >= 45 else 20_000) * azar.binomial(a, t.q(x), 1_000_000) for x, h_, m_ in GRUPO for a, t in ((h_, H), (m_, M))) * v
igual("p22-prima", gr.mean(), 120); igual("p22-sd", gr.std(), 100)
S = np.zeros(400_000)                                     # 100 temporales: fallecimientos uno a uno
for _ in range(100):
    kk = np.floor(np.interp(azar.random(400_000), 1 - lx, np.arange(67.0))).astype(int); S += np.where(kk < 20, 80_000 * v ** (kk + 1.0), 0)
S /= 100
igual("sim-100", np.quantile(S, 0.99), 40); igual("sim-supera", 100 * (S > num("fondo-temp-100")).mean(), 0.12); igual("p20-99", np.quantile(S, 0.99), 40); igual("p20-95", np.quantile(S, 0.95), 25)
igual("p20-0", 100 * (S == 0).mean(), 0.02)
print("Todo coincide.")

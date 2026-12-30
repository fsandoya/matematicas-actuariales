"""Calcula todos los números que imprime el capítulo 4 y los guarda como \\valor{clave}."""
import math

import numpy as np
from scipy.stats import norm

from cap02_numeros import GRUPO
from cap03_modelos import constante
from comun import Numeros, filas
from mortalidad import RAIZ, Tabla, iess2020
from seguros import Valores, valor_actuarial

N = Numeros("cap04")
guardar = N.guardar
H, M = iess2020("h"), iess2020("m")
T = {"h": H, "m": M}
I = 0.04
VH, VM = Valores(H, I), Valores(M, I)
V = {"h": VH, "m": VM}
v = 1 / (1 + I)
Z95, Z99 = 1.96, norm.ppf(0.99)

# ------------------------------------------------------------------ interés
delta = math.log(1 + I)
guardar("v", v, 5); guardar("delta", delta, 5); guardar("i12", 12 * ((1 + I) ** (1 / 12) - 1), 5); guardar("d", I / (1 + I), 5)
guardar("idelta", I / delta, 4); guardar("vp20", 80_000 * v**20, 0)

# ------------------------------------------------------------------ el caso: 40 años, $80,000, 20 años
X, C, PL = 40, 80_000, 20
CASO = {}
for s in "hm":
    t, W = T[s], V[s]
    CASO[s] = dict(temp=valor_actuarial(t, X, np.ones(PL), I), dot=valor_actuarial(t, X, np.zeros(PL), I, 1.0), mix=valor_actuarial(t, X, np.ones(PL), I, 1.0),
                   vida=valor_actuarial(t, X, np.ones(t.omega - X), I), dif=(W.diferido(PL, X), 0))
    for k, (m, _) in CASO[s].items():
        guardar(f"caso-{k}-{s}", C * m, 0); guardar(f"caso-{k}u-{s}", m, 5)
    guardar(f"p20-{s}", t.tpx(PL, X), 4); guardar(f"q20-{s}", t.tqx(PL, X), 4); guardar(f"fallecimientos1000-{s}", 1000 * t.tqx(PL, X), 0); guardar(f"vivos1000-{s}", 1000 * t.tpx(PL, X), 0)
filas("cap04_caso", [[nom, simb] + [(C * CASO[s][k][0], 0) for s in "hm"] for nom, simb, k in (
    ("Temporal a 20 años", r"$\Atemp{40}{20}$", "temp"), ("Capital diferido 20 años", r"$\Epuro{20}{40}$", "dot"),
    ("Mixto a 20 años", r"$\Amix{40}{20}$", "mix"), ("Diferido 20 años", r"$\Adif{20}{40}$", "dif"), ("Vida entera", r"$\Ax{40}$", "vida"))])

# ------------------------------------------------------------------ recursión y cuadro de valores
guardar("rec-q", H.q(40), 5); guardar("rec-A41", VH.A(41), 5); guardar("rec-A40", VH.A(40), 5); guardar("rec-riesgo", 1 - VH.A(41), 5)
filas("cap04_valores", [[(x, 0)] + [(g, 4) for s in "hm" for g in (V[s].A(x), V[s].A(x, 20), V[s].E(20, x), V[s].mixto(x, 20))] for x in (25, 35, 45, 55, 65)])
for tasa in (3, 5):
    W = Valores(H, tasa / 100)
    guardar(f"i{tasa}-vida", C * W.A(X), 0); guardar(f"i{tasa}-temp", C * W.A(X, PL), 0)
    guardar(f"i{tasa}-vida-pct", 100 * abs(W.A(X) / VH.A(X) - 1), 0); guardar(f"i{tasa}-temp-pct", 100 * abs(W.A(X, PL) / VH.A(X, PL) - 1), 0)

# ------------------------------------------------------------------ pago inmediato
guardar("inm-temp", C * I / delta * VH.A(X, PL), 0); guardar("inm-mix", C * (I / delta * VH.A(X, PL) + VH.E(PL, X)), 0)
guardar("inm-pct", 100 * (I / delta - 1), 1)
mu, dl, cost, pz = 0.06, delta, 12_000, 5
gar = mu / (mu + dl) * (1 - math.exp(-(mu + dl) * pz))
guardar("gar-u", gar, 4); guardar("gar", cost * gar, 0); guardar("gar-entera", mu / (mu + dl), 4); guardar("gar-F", 1 - math.exp(-mu * pz), 4)

# ------------------------------------------------------------------ desgravamen
J, NM = 0.09 / 12, 240
CUOTA = C * J / (1 - (1 + J) ** -NM)
saldo = lambda meses: CUOTA * (1 - (1 + J) ** -(NM - meses)) / J
B = np.array([saldo(12 * k) for k in range(PL)])
guardar("cuota", CUOTA, 2)
def desgravamen(tabla, x, B=B, i=I):
    """Prima única y tasa anual sobre el saldo que la reemplaza."""
    prima = valor_actuarial(tabla, x, B, i)[0]
    base = sum(B[k] * (1 + i) ** -k * tabla.tpx(k, x) for k in range(len(B)))
    return prima, prima / base, base


def desgravamen_mensual(tabla, x):
    """Lo mismo mes a mes, con fallecimientos uniformes en cada año y pago al final del mes."""
    w, total = (1 + I) ** (-1 / 12), 0.0
    for k in range(PL):
        for m in range(12):
            total += saldo(12 * k + m) * w ** (12 * k + m + 1) * tabla.d(x + k) / 12 / tabla.l(x)
    return total


for s in "hm":
    p, r, base = desgravamen(T[s], X)
    guardar(f"des-{s}", p, 0); guardar(f"des-tasa-{s}", 100 * r, 2); guardar(f"des-mes-{s}", desgravamen_mensual(T[s], X), 0)
    guardar(f"des-base-{s}", base, 0); guardar(f"des-cobro-{s}", 0.005 * base, 0)
for k in (0, 1, 10, 19):
    guardar(f"saldo-{k}", B[k], 0)
costo = np.array([B[k] * v ** (k + 1) * H.d(X + k) / H.l(X) for k in range(PL)])
guardar("des-max", costo.max(), 0); guardar("des-maxk", costo.argmax() + 1, 0); guardar("des-c1", costo[0], 0)
guardar("des-c10", costo[9], 0); guardar("des-c20", costo[19], 0)

# ------------------------------------------------------------------ de la persona a la cartera
for k in ("temp", "mix", "vida"):
    m, sd = CASO["h"][k]
    guardar(f"sd-{k}", C * sd, 0); guardar(f"cv-{k}", sd / m, 2)
    for n in (100, 1_000, 10_000):
        guardar(f"fondo-{k}-{n}", C * (m + Z99 * sd / math.sqrt(n)), 0); guardar(f"rec-{k}-{n}", 100 * Z99 * sd / m / math.sqrt(n), 0 if n < 10_000 or k == "temp" else 1)
filas("cap04_fondo", [[nom, (C * CASO["h"][k][0], 0), (C * CASO["h"][k][1], 0)] + [(C * (CASO["h"][k][0] + Z99 * CASO["h"][k][1] / math.sqrt(n)), 0) for n in (100, 1_000, 10_000)]
      for nom, k in (("Temporal", "temp"), ("Mixto", "mix"), ("Vida entera", "vida"))])
azar = np.random.default_rng(40)
prob = np.append([H.d(X + k) / H.l(X) for k in range(PL)], H.tpx(PL, X))
z = np.append(C * v ** (np.arange(PL) + 1.0), 0.0)
SUMAS = np.concatenate([azar.multinomial(100, prob, 100_000) @ z for _ in range(5)]) / 100
guardar("sim-100", round(np.quantile(SUMAS, 0.99), -1), 0); guardar("sim-supera", 100 * (SUMAS > N["fondo-temp-100"]).mean(), 1)
peor = Tabla(X, [1.1 * H.q(X + k) for k in range(PL)] + [1.0])
guardar("peor10", C * valor_actuarial(peor, X, np.ones(PL), I)[0], 0); guardar("peor10-pct", 100 * (valor_actuarial(peor, X, np.ones(PL), I)[0] / VH.A(X, PL) - 1), 1)
guardar("temp-menos", 100 * (1 - VM.A(X, PL) / VH.A(X, PL)), 0); guardar("razon-mix", VH.mixto(X, PL) / VH.A(X, PL), 0); guardar("i2", 100 * ((1 + I) ** 2 - 1), 2)
guardar("z-min", C * v**20, 0); guardar("z-max", C * v, 0)

# ================================================================== problemas resueltos
# r1: mujer de 35 años, $50,000
W = VM
for k, val in (("a", W.A(35)), ("b", W.A(35, 10)), ("c", W.diferido(10, 35)), ("d", W.diferido(25, 35, 5))):
    guardar(f"r1-{k}", 50_000 * val, 0); guardar(f"r1-u{k}", val, 5)
guardar("r1-prob", M.diferida(25, 5, 35), 4)
# r2: capital con devolución de la prima, mujer de 45 años
E2, A2 = VM.E(20, 45), VM.A(45, 20)
r2 = 20_000 * E2 / (1 - A2)
guardar("r2-E", E2, 5); guardar("r2-A", A2, 5); guardar("r2-pi", r2, 0); guardar("r2-banco", 20_000 * v**20, 0); guardar("r2-solo", 20_000 * E2, 0)
guardar("r2-dif", 20_000 * v**20 - r2, 0); guardar("r2-p", M.tpx(20, 45), 4); guardar("r2-dev", r2 * A2, 0)
# r3: derivada respecto del interés
IA40 = VH.IA(40); A40 = VH.A(40)
guardar("r3-IA", IA40, 3); guardar("r3-A", A40, 4); guardar("r3-der", v * IA40, 3)
guardar("r3-lin", 80_000 * (A40 + 0.005 * v * IA40), 0); guardar("r3-ex", 80_000 * Valores(H, 0.035).A(40), 0); guardar("r3-dur", IA40 / A40, 1)
guardar("r3-sube", 100 * (Valores(H, 0.035).A(40) / A40 - 1), 0)
# r4: A constante (problema que ya no está en el libro)
q4 = 0.4 * 0.06 / (1 - 0.4)
m2 = q4 / (1.06**2 - (1 - q4))
guardar("r4-q", q4, 2); guardar("r4-2A", m2, 4); guardar("r4-var", m2 - 0.16, 4); guardar("r4-sd", math.sqrt(m2 - 0.16), 3); guardar("r4-media", 1 / q4, 0)
# r5: doble indemnización
m1, ma, d5, n5 = 0.0020, 0.0005, 0.04, 10
fac = lambda d: (1 - math.exp(-(m1 + ma + d) * n5)) / (m1 + ma + d)
e5 = (30_000 * m1 + 60_000 * ma) * fac(d5); e52 = (30_000**2 * m1 + 60_000**2 * ma) * fac(2 * d5)
guardar("r5-fac", fac(d5), 3); guardar("r5-E", e5, 0); guardar("r5-sd", math.sqrt(e52 - e5**2), 0); guardar("r5-solo", 30_000 * (m1 + ma) * fac(d5), 0)
guardar("r5-fac2", fac(2 * d5), 3); guardar("r5-pct", 100 * ma / (m1 + ma), 0); guardar("r5-p", 100 * (1 - math.exp(-(m1 + ma) * n5)), 1)
# r6: crédito de una empresa con la ley de Lomax
a6, b6, tasa6 = 1.6, 6.0, I
S6 = lambda t, t0: ((b6 + t0) / (b6 + t0 + t)) ** a6
SAL6 = [60_000, 40_000, 20_000]
for nom, t0 in (("n", 0), ("v", 4)):
    pr = [S6(k, t0) - S6(k + 1, t0) for k in range(3)]
    ex = sum(0.6 * SAL6[k] * v ** (k + 1) * pr[k] for k in range(3)); ba = sum(SAL6[k] * v**k * S6(k, t0) for k in range(3))
    for k in range(3):
        guardar(f"r6-{nom}{k + 1}", pr[k], 4)
    guardar(f"r6-{nom}", ex, 0); guardar(f"r6-{nom}-tasa", 100 * ex / ba, 1)
    for k in range(3):
        guardar(f"r6-{nom}-c{k + 1}", 0.6 * SAL6[k] * v ** (k + 1) * pr[k], 0)
# r7: seguro de grupo de la empresa, un año, $20,000 por persona
b7 = 20_000
fallecimientos = sum(h * H.q(x) + m * M.q(x) for x, h, m in GRUPO)
var7 = sum(h * H.q(x) * (1 - H.q(x)) + m * M.q(x) * (1 - M.q(x)) for x, h, m in GRUPO)
guardar("r7-fallecimientos", fallecimientos, 3); guardar("r7-prima", b7 * v * fallecimientos, 0); guardar("r7-persona", b7 * v * fallecimientos / 400, 2); guardar("r7-sd", b7 * v * math.sqrt(var7), 0)
dist = np.array([1.0])
for x, h, m in GRUPO:
    for q, n in ((H.q(x), h), (M.q(x), m)):
        for _ in range(n):
            dist = np.convolve(dist, [1 - q, q])
for k in range(5):
    guardar(f"r7-p{k}", dist[k], 3)
guardar("r7-p3mas", 1 - dist[:3].sum(), 3); guardar("r7-p4mas", 1 - dist[:4].sum(), 4); guardar("r7-normal", b7 * v * (fallecimientos + Z99 * math.sqrt(var7)), 0); guardar("r7-tres", b7 * v * 3, 0)
filas("cap04_grupo", [[(x, 0), (h, 0), (H.q(x), 5), (h * H.q(x), 3), (m, 0), (M.q(x), 5), (m * M.q(x), 3)] for x, h, m in GRUPO])
# r8: una tasa igual para todos
R8 = {(x, s): 100 * desgravamen(T[s], x)[1] for x in (30, 40, 50, 60) for s in "hm"}
filas("cap04_tasas", [[(x, 0)] + [c for s in "hm" for c in ((desgravamen(T[s], x)[0], 0), (R8[x, s], 2))] for x in (30, 40, 50, 60)])
cruce = {s: next(x for x in range(25, 70) if desgravamen(T[s], x)[1] > 0.005) for s in "hm"}
guardar("r8-cruce-h", cruce["h"], 0); guardar("r8-cruce-m", cruce["m"], 0)
guardar("r8-30m", R8[30, "m"], 2); guardar("r8-60h", R8[60, "h"], 2); guardar("r8-veces", R8[60, "h"] / R8[30, "m"], 0)

# ================================================================== problemas propuestos
# interés al 5 %
guardar("p1-v", 1 / 1.05, 5); guardar("p1-d", math.log(1.05), 5); guardar("p1-i12", 12 * (1.05 ** (1 / 12) - 1), 5); guardar("p1-vp", 10_000 / 1.05**8, 2); guardar("p1-dobla", math.log(2) / math.log(1.05), 1)
# tasa técnica: $100,000 dentro de 25 años, al 4 % y al 3 %
_ap4, _ap3 = 100_000 / 1.04**25, 100_000 / 1.03**25
guardar("p23-4", _ap4, 0); guardar("p23-3", _ap3, 0); guardar("p23-pct", 100 * (_ap3 / _ap4 - 1), 0)
guardar("p23-acum", _ap4 * 1.03**25, 0); guardar("p23-falta", 100_000 - _ap4 * 1.03**25, 0)
# símbolos: hombre de 30 años, $1,000
for k, val in (("a", VH.A(30, 15)), ("b", VH.diferido(10, 30, 20)), ("c", VH.E(30, 30)), ("d", VH.mixto(30, 15))):
    guardar(f"p2-{k}", 1000 * val, 2)
# tabla pequeña: l = 1000, 700, 300, 0; 5 %
L3 = [1000, 700, 300, 0]; w = 1 / 1.05
A3 = sum(w ** (k + 1) * (L3[k] - L3[k + 1]) / 1000 for k in range(3)); T3 = sum(w ** (k + 1) * (L3[k] - L3[k + 1]) / 1000 for k in range(2)); E3 = w**2 * 0.3
A32 = sum(w ** (2 * (k + 1)) * (L3[k] - L3[k + 1]) / 1000 for k in range(3))
guardar("p3-A", A3, 4); guardar("p3-T", T3, 4); guardar("p3-E", E3, 4); guardar("p3-M", T3 + E3, 4); guardar("p3-2A", A32, 4); guardar("p3-sd", math.sqrt(A32 - A3**2), 4)
A91 = w * (400 / 700) + w**2 * (300 / 700)
guardar("p3-A91", A91, 4); guardar("p3-A92", w, 4)
# recursión hacia delante
guardar("p5-A77", (0.8 * 1.03 - 0.073) / 0.927, 4); guardar("p5-riesgo", 1 - (0.8 * 1.03 - 0.073) / 0.927, 4)
# el fondo de 1,000 asegurados
F = 1000 * C * VH.A(40, 20); guardar("p6-F0", F / 1e6, 3)
vivos = 1000.0
for k in range(20):
    mu_ = vivos * H.q(40 + k); F = F * (1 + I) - C * mu_; vivos -= mu_
    if k == 0:
        guardar("p6-F1", F / 1e6, 3); guardar("p6-m1", mu_, 2)
    if k == 9:
        guardar("p6-F10", F / 1e6, 3); guardar("p6-vivos", vivos, 1); guardar("p6-porvivo", F / vivos, 0); guardar("p6-A50", C * VH.A(50, 10), 0)
assert abs(F) < 1e-3
# fuerza constante, diferido 5 años
mu7, d7 = 0.02, 0.04
e7 = mu7 / (mu7 + d7) * math.exp(-5 * (mu7 + d7)); e72 = mu7 / (mu7 + 2 * d7) * math.exp(-5 * (mu7 + 2 * d7))
guardar("p7-E", e7, 4); guardar("p7-var", e72 - e7**2, 4); guardar("p7-0", 1 - math.exp(-5 * mu7), 4)
t7 = -math.log(0.5 - (1 - math.exp(-5 * mu7))) / mu7                 # quienes fallecen antes de cinco años tienen valor 0 y cuentan en la mitad inferior
guardar("p7-t", t7, 1); guardar("p7-med", math.exp(-d7 * t7), 3)
# mixto con pago inmediato, mujer de 40 años, $80,000
bien = C * (I / delta * VM.A(40, 20) + VM.E(20, 40)); mal = C * I / delta * VM.mixto(40, 20)
guardar("p8-bien", bien, 0); guardar("p8-mal", mal, 0); guardar("p8-fin", C * VM.mixto(40, 20), 0); guardar("p8-dif", mal - bien, 0)
# creciente más decreciente, tres años
q9 = [0.01, 0.02, 0.03]; pr9 = [0.01, 0.99 * 0.02, 0.99 * 0.98 * 0.03]
g9 = lambda b: sum(b[k] * v ** (k + 1) * pr9[k] for k in range(3))
guardar("p9-I", g9([1, 2, 3]), 5); guardar("p9-D", g9([3, 2, 1]), 5); guardar("p9-A", g9([1, 1, 1]), 5)
# decreciente: hombre de 40 años
dec = np.arange(10_000, 0, -1000.0)
guardar("p10-a", valor_actuarial(H, 40, dec, I)[0], 2); guardar("p10-b", valor_actuarial(H, 40, dec[:5], I)[0], 2)
# capital que crece un 2 %: mujer de 35 años
b11 = 50_000 * 1.02 ** np.arange(0.0, M.omega - 35)
guardar("p11-E", valor_actuarial(M, 35, b11, I)[0], 0); guardar("p11-i", 100 * (1.04 / 1.02 - 1), 4); guardar("p11-fijo", 50_000 * VM.A(35), 0)
assert abs(valor_actuarial(M, 35, b11, I)[0] - 50_000 / 1.02 * Valores(M, 1.04 / 1.02 - 1).A(35)) < 1e-6
# distribución de la vida entera
zk = C * v ** (np.arange(H.omega - 40) + 1.0); pk = np.array([H.d(40 + k) for k in range(H.omega - 40)]) / H.l(40)
E12 = (zk * pk).sum()
guardar("p12-p", pk[zk > E12].sum(), 3); kmax = int(np.where(zk > E12)[0].max()); guardar("p12-edad", 40 + kmax + 1, 0)
acum = np.cumsum(pk); k95 = int(np.argmax(acum >= 0.05)); guardar("p12-95", zk[k95], 0); guardar("p12-edad95", 40 + k95, 0)
# cuántas pólizas
for k in ("temp", "vida"):
    m, sd = CASO["h"][k]; guardar(f"p13-{k}", math.ceil((Z99 * sd / (0.10 * m)) ** 2), 0)
# covarianza y varianza del mixto
a_, e_ = VH.A(40, 20), VH.E(20, 40)
vt, ve = CASO["h"]["temp"][1] ** 2, CASO["h"]["dot"][1] ** 2
guardar("p14-vt", vt, 5); guardar("p14-ve", ve, 5); guardar("p14-cov", -a_ * e_, 5); guardar("p14-vm", vt + ve - 2 * a_ * e_, 5); assert abs(CASO["h"]["mix"][1] ** 2 - (vt + ve - 2 * a_ * e_)) < 1e-12
# el mixto como inversión
pm = C * VH.mixto(40, 20)
guardar("p16-tir", 100 * ((C / pm) ** (1 / 20) - 1), 2); guardar("p16-tir5", 100 * ((C / pm) ** (1 / 5) - 1), 1); guardar("p16-tir10", 100 * ((C / (1.1 * pm)) ** (1 / 20) - 1), 2); guardar("p16-cara", 1.1 * pm, 0)
# equipo con vida uniforme en 12 años, 8 %
d17 = math.log(1.08); guardar("p17-E", 5_000 * (1 - math.exp(-12 * d17)) / (12 * d17), 0); guardar("p17-3", 5_000 * (1 - math.exp(-3 * d17)) / (12 * d17), 0); guardar("p17-p3", 0.25, 2)
# mejora de la mortalidad: hombre de 40 años en 2027
def con_mejora(tabla, x, n, r):
    t, vivos_, tot = constante(r), 1.0, 0.0
    for k in range(n):
        q = tabla.q(x + k) * (t(x + k, 2027 + k) if x + k < tabla.omega - 1 else 1.0)
        tot, vivos_ = tot + v ** (k + 1) * vivos_ * q, vivos_ * (1 - q)
    return tot


for nom, n in (("temp", 20), ("vida", H.omega - 40)):
    x1 = con_mejora(H, 40, n, 0.01); x0 = con_mejora(H, 40, n, 0.0); assert abs(x0 - VH.A(40, n)) < 1e-12
    guardar(f"p18-{nom}", C * x1, 0); guardar(f"p18-{nom}-pct", 100 * (1 - x1 / x0), 0)
# crédito de una empresa: fuerza constante igual a la inicial de Lomax
f19 = a6 / (b6 + 4); pr = [math.exp(-f19 * k) - math.exp(-f19 * (k + 1)) for k in range(3)]
p19 = sum(0.6 * SAL6[k] * v ** (k + 1) * pr[k] for k in range(3))
guardar("p19-mu", f19, 2); guardar("p19", p19, 0); guardar("p19-pct", 100 * (p19 / N["r6-v"] - 1), 0)
# 100 pólizas: distribución exacta por convolución (unidades de $100)
u = 100; tam = 2**13
base = np.zeros(tam)
for pz_, zz in zip(prob, z):
    lo = int(zz // u); fr = zz / u - lo; base[lo] += pz_ * (1 - fr); base[lo + 1] += pz_ * fr
FX = np.fft.irfft(np.fft.rfft(base, 2**17) ** 100, 2**17).cumsum()
guardar("p20-99", u * np.argmax(FX >= 0.99) / 100, 0); guardar("p20-95", u * np.argmax(FX >= 0.95) / 100, 0); guardar("p20-n95", C * (a_ + 1.645 * CASO["h"]["temp"][1] / 10), 0)
guardar("p20-0", 100 * H.tpx(20, 40) ** 100, 2)

# Buscar objetivo: tasa con la que la vida entera tiene un valor de $25,000
from scipy.optimize import brentq
guardar("p21-i", 100 * brentq(lambda t: C * Valores(H, t).A(40) - 25_000, 0.02, 0.05), 2)
# seguro de grupo con dos capitales
cap = lambda x: 40_000 if x >= 45 else 20_000
p22 = v * sum(cap(x) * (h * H.q(x) + m * M.q(x)) for x, h, m in GRUPO)
guardar("p22-prima", p22, 0); guardar("p22-pct", 100 * (p22 / (b7 * v * fallecimientos) - 1), 0)
p22s = v * math.sqrt(sum(cap(x) ** 2 * (h * H.q(x) * (1 - H.q(x)) + m * M.q(x) * (1 - M.q(x))) for x, h, m in GRUPO))
guardar("p22-sd", p22s, 0); guardar("p22-sdpct", 100 * (p22s / (b7 * v * math.sqrt(var7)) - 1), 0)

N.escribir()
fuente = (RAIZ / "codigo/seguros.py").read_text(encoding="utf-8")
frag = fuente.split("# --- inicio valor ---\n")[1].split("# --- fin valor ---")[0].rstrip() + "\n"
(RAIZ / "numeros/cap04_valor.py").write_text(frag, encoding="utf-8")
if __name__ == "__main__":
    print("\n".join(f"{k}={x.replace('{,}', ',')}" for k, x in N.V.items()))

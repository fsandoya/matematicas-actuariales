"""Calcula todos los números que imprime el capítulo 3 y los guarda como \\valor{clave}."""
import math

import numpy as np
from scipy.stats import norm

from cap02_ajuste import ajustar
from cap02_numeros import GRUPO
from cap03_modelos import (alisar, cepal, constante, esperanza_abreviada, esperanza_generacion, fondo, kaplan_meier,
                           lee_carter, proyectar)
from comun import Numeros, filas
from mortalidad import RAIZ, iess2020

N = Numeros("cap03")
guardar, cientifica = N.guardar, N.cientifica
H, M = iess2020("h"), iess2020("m")
T = {"h": H, "m": M}
Z95 = 1.96
fuerza = lambda t, x: -np.log(1 - t.q(x))                  # fuerza media de un año de edad

# ------------------------------------------------------------------ caso inicial
for s in "hm":
    x, e = cepal(s, "e")
    i = list(x).index(65)
    guardar(f"e65-1950-{s}", e[i, 0], 1); guardar(f"e65-2010-{s}", e[i, -1], 1)
    guardar(f"per-{s}", T[s].e0(65), 2)
    g = esperanza_generacion(T[s], 65, 2057, constante(0.01))
    guardar(f"gen-{s}", g, 2); guardar(f"gen-dif-{s}", g - T[s].e0(65), 1); guardar(f"gen-pct-{s}", 100 * (g / T[s].e0(65) - 1), 0)

for y, t in ((65, 2057), (66, 2058)):
    guardar(f"gen-q{y}", M.q(y), 5); guardar(f"gen-f{y}", 0.99 ** (t - 2016), 4); guardar(f"gen-qq{y}", M.q(y) * 0.99 ** (t - 2016), 5)

# ------------------------------------------------------------------ años-persona
# (edad al entrar, edad al salir, 1 si fallece)
SEIS = {"A": (65.0, 68.0, 0), "B": (65.5, 67.25, 1), "C": (66.0, 68.5, 0), "D": (65.25, 66.75, 0), "E": (67.0, 67.5, 1), "F": (65.75, 68.75, 0)}
tramo = lambda a, b, y: max(0.0, min(b, y + 1) - max(a, y))
for y in range(65, 69):
    for p, (a, b, _) in SEIS.items():
        guardar(f"ap-{p}-{y}", tramo(a, b, y), 2)
    guardar(f"ap-T-{y}", sum(tramo(a, b, y) for a, b, _ in SEIS.values()), 2)
    guardar(f"ap-fallecimientos-{y}", sum(m for a, b, m in SEIS.values() if y <= b < y + 1 and m), 0)
guardar("ap-total", sum(b - a for a, b, _ in SEIS.values()), 2)
guardar("ap-m67", 2 / sum(tramo(a, b, 67) for a, b, _ in SEIS.values()), 2)

# ------------------------------------------------------------------ tasas del fondo
edad, E, D = fondo()
guardar("f-E", E.sum(), 0); guardar("f-D", D.sum(), 0)
g70 = (edad >= 70) & (edad <= 74)
E70, D70 = E[g70].sum(), D[g70].sum()
m70 = D70 / E70
factor = lambda d: math.exp(Z95 / math.sqrt(d))
guardar("f-E70", E70, 0); guardar("f-D70", D70, 0); guardar("f-m70", m70, 5); guardar("f-q70", 1 - math.exp(-m70), 5)
guardar("f-fac70", factor(D70), 3); guardar("f-lo70", m70 / factor(D70), 4); guardar("f-hi70", m70 * factor(D70), 4)
guardar("f-pct70", 100 * Z95 / math.sqrt(D70), 0)
esp = E * np.array([fuerza(H, int(x)) for x in edad])
guardar("f-iess70", esp[g70].sum() / E70, 5)
R = D.sum() / esp.sum()
guardar("f-esp", esp.sum(), 0); guardar("f-R", R, 3); guardar("f-Rlo", R / factor(D.sum()), 3); guardar("f-Rhi", R * factor(D.sum()), 3)
guardar("f-Rpct", 100 * Z95 / math.sqrt(D.sum()), 1)
guardar("f-D60", D[0], 0); guardar("f-E60", E[0], 0); guardar("f-pct60", 100 * Z95 / math.sqrt(D[0]), 0)

# ------------------------------------------------------------------ Kaplan-Meier: 20 microempresas, 36 meses
CIERRES = [5, 8, 8, 12, 15, 21, 27, 30]
CENSURAS = [10, 14, 18, 24, 24, 33] + [36] * 6
KM = kaplan_meier(CIERRES + CENSURAS, [1] * len(CIERRES) + [0] * len(CENSURAS))
filas("cap03_km", [[(t, 0), (n, 0), (d, 0), (1 - d / n, 4), (S, 4)] for t, n, d, S, _ in KM])
S36, se36 = KM[-1][3], KM[-1][4]
guardar("km-S36", S36, 3); guardar("km-F36", 1 - S36, 3); guardar("km-se36", se36, 3); guardar("km-lo", S36 - Z95 * se36, 2); guardar("km-hi", S36 + Z95 * se36, 2)
S24 = next(S for t, _, _, S, _ in reversed(KM) if t <= 24)
guardar("km-S24", S24, 3)
guardar("km-ingenuo1", 1 - len(CIERRES) / 20, 2)
guardar("km-n2", len(CIERRES) + 6, 0); guardar("km-ingenuo2", 6 / (len(CIERRES) + 6), 2)
guardar("km-pct", 100 * (1 - S36), 0)

# ------------------------------------------------------------------ alisado
LAMBDAS = [10, 100, 1_000, 3_000, 10_000, 100_000]
AL, renglones = {}, []
for lam in LAMBDAS:
    g, k = alisar(D, E, lam)
    esperados = E * np.exp(g)
    chi = ((D - esperados) ** 2 / esperados).sum()
    AL[lam] = dict(g=g, k=k, chi=chi, aic=chi + 2 * k, error=100 * np.sqrt(np.mean((np.exp(g) / (0.9 * esp / E) - 1) ** 2)))
    renglones.append([(lam, 0), (k, 1), (chi, 1), (chi + 2 * k, 1), (AL[lam]["error"], 1)])
filas("cap03_alisado", renglones)
MEJOR = min(LAMBDAS, key=lambda v: AL[v]["aic"])
assert MEJOR == 3_000
gm = AL[MEJOR]
guardar("al-k", gm["k"], 1); guardar("al-chi", gm["chi"], 1); guardar("al-gl", len(edad) - gm["k"], 0)
esp_g = E * np.exp(gm["g"])
signos = np.sign(D - esp_g)
guardar("al-mas", (signos > 0).sum(), 0); guardar("al-rachas", 1 + (np.diff(signos) != 0).sum(), 0); guardar("al-n", len(edad), 0)
guardar("al-Desp", esp_g.sum(), 0)
bruta = np.sqrt(np.mean((D / E / (0.9 * esp / E) - 1) ** 2))
guardar("al-errbruta", 100 * bruta, 0); guardar("al-err", gm["error"], 0)
for y in (65, 75, 85, 95):
    j = y - 60
    guardar(f"al-q{y}", 1 - math.exp(-math.exp(gm["g"][j])), 4); guardar(f"al-v{y}", 1 - (1 - H.q(y)) ** 0.9, 4)
# pendiente de la recta que resulta con lambda enorme (Gompertz)
g_inf, _ = alisar(D, E, 1e9)
guardar("al-cinf", math.exp(np.diff(g_inf).mean()), 4)

# ------------------------------------------------------------------ mejoras observadas en Ecuador
xs, mh = cepal("h"); _, mm = cepal("m")
a80, a00, a10 = 3, 5, 6                                   # columnas de 1980, 2000 y 2010
ritmo = lambda m, i, a, b: 100 * (1 - (m[i, b] / m[i, a]) ** (1 / (10 * (b - a))))
renglones = []
for y in (60, 65, 70, 75, 80):
    i = list(xs).index(y)
    r = [f"{y}--{y + 4}"]
    for m in (mh, mm):
        r += [(1000 * m[i, a80], 1), (1000 * m[i, a10], 1), (ritmo(m, i, a80, a10), 2), (ritmo(m, i, a00, a10), 2)]
    renglones.append(r)
filas("cap03_mejoras", renglones)

# ------------------------------------------------------------------ Lee-Carter con las tablas de la CEPAL
LC = {}
for s, m in (("h", mh), ("m", mm)):
    alfa, beta, kappa, var = lee_carter(m[:-1])            # el grupo abierto de 100 y más queda fuera
    LC[s] = dict(alfa=alfa, beta=beta, kappa=kappa, var=var, m=m)
    der, _ = proyectar(kappa, 1)
    guardar(f"lc-var-{s}", 100 * var, 1); guardar(f"lc-der-{s}", der, 2); guardar(f"lc-sig-{s}", np.diff(kappa).std(ddof=1), 2)
    guardar(f"lc-k0-{s}", kappa[0], 2); guardar(f"lc-k6-{s}", kappa[-1], 2)
    for y in (0, 25, 65, 80):
        guardar(f"lc-r{y}-{s}", 100 * (1 - math.exp(beta[list(xs).index(y)] * der / 10)), 1)


def e65_lc(s, delta):
    """Esperanza a los 65 si kappa cambia en delta desde 2010; parte de las tasas de 2010."""
    m = LC[s]["m"][:, -1].copy()
    m[:-1] *= np.exp(LC[s]["beta"] * delta)
    return esperanza_abreviada(xs, m, 65)


renglones = []
for paso, anio in ((0, 2010), (1, 2020), (2, 2030), (3, 2040), (4, 2050)):
    r = [str(anio)]
    for s in "hm":
        c, de = proyectar(LC[s]["kappa"], paso) if paso else (0.0, 0.0)
        e = [e65_lc(s, c + z * de) for z in (0, Z95, -Z95)]
        LC[s][anio] = e
        r += [(e[0], 1), f"{e[1]:.1f}--{e[2]:.1f}" if paso else ""]
    renglones.append(r)
filas("cap03_proyeccion", renglones)            # cuadro que la tercera edición no imprime; el texto usa sus claves
for s in "hm":
    guardar(f"lc-e2050-{s}", LC[s][2050][0], 1); guardar(f"lc-lo2050-{s}", LC[s][2050][1], 1); guardar(f"lc-hi2050-{s}", LC[s][2050][2], 1)
    guardar(f"lc-gana-{s}", (LC[s][2050][0] - LC[s][2010][0]) / 4, 1)

# ------------------------------------------------------------------ la trabajadora y el trabajador de 35 años en 2027
def mejora_lc(s, delta=None):
    """Factor de mejora de Lee-Carter por edad simple; sin mejora desde los 100 años."""
    b, der = LC[s]["beta"], proyectar(LC[s]["kappa"], 1)[0] if delta is None else delta
    return lambda y, t: math.exp(b[np.searchsorted(xs, y, side="right") - 1] * der * (t - 2016) / 10) if y < 100 else 1.0


def largo_plazo(y):
    """Ritmo de mejora de largo plazo de la escala MP-2021 (SOA), en tanto por uno."""
    return float(np.interp(y, [62, 80, 95, 115], [0.0135, 0.0110, 0.0040, 0.0]))


mejora_mp = lambda y, t: (1 - largo_plazo(y)) ** (t - 2016)
ESC = {}
for s in "hm":
    ESC[s] = [T[s].e0(65), esperanza_generacion(T[s], 65, 2057, constante(0.01)), esperanza_generacion(T[s], 65, 2057, mejora_mp),
              esperanza_generacion(T[s], 65, 2057, mejora_lc(s))]
    # margen: la deriva se mueve 1,96 desviaciones estándar de su estimación (41 años desde 2016)
    d, n = np.diff(LC[s]["kappa"]), 6
    h = 4.1
    de = math.sqrt(h * d.var(ddof=1) + h**2 * d.var(ddof=1) / n) / h
    ESC[s] += [esperanza_generacion(T[s], 65, 2057, mejora_lc(s, d.mean() + z * de)) for z in (Z95, -Z95)]
filas("cap03_escenarios", [[nom] + [c for s in "hm" for c in ((ESC[s][j], 2), (100 * (ESC[s][j] / ESC[s][0] - 1), 0))] for j, nom in enumerate(
    ["Tabla de período, sin mejora", r"Mejora del 1\,\% anual", "Escala de la SOA", "Lee--Carter, datos de Ecuador"])])
for s in "hm":
    guardar(f"esc-lc-{s}", ESC[s][3], 1); guardar(f"esc-lo-{s}", ESC[s][4], 1); guardar(f"esc-hi-{s}", ESC[s][5], 1); guardar(f"esc-mp-{s}", ESC[s][2], 1)

# ------------------------------------------------------------------ pandemia (ONU, ambos sexos)
import csv
with open(RAIZ / "datos/onu_ecuador_e0_e65.csv", encoding="utf-8") as fh:
    ONU = {int(r["anio"]): (float(r["e0"]), float(r["edad_65"]) - 65) for r in csv.DictReader(fh)}
for a in (1990, 2010, 2019, 2020, 2021, 2023):
    guardar(f"onu-{a}", ONU[a][1], 1)
guardar("onu-caida", ONU[2019][1] - ONU[2020][1], 1)

# ================================================================== problemas resueltos
# r1: solo los casos terminados
mu, c = 0.10, 5
F = 1 - math.exp(-mu * c)
guardar("r1-F", F, 4); guardar("r1-media", 1 / mu - c * math.exp(-mu * c) / F, 2); guardar("r1-exp", F / mu, 3); guardar("r1-pct", 100 * F, 0)
# r2: dos carteras
DA, EA, DB, EB = 43, 21_500, 61, 18_200
raz = (DB / EB) / (DA / EA)
se = math.sqrt(1 / DA + 1 / DB)
guardar("r2-DA", DA, 0); guardar("r2-EA", EA, 0); guardar("r2-DB", DB, 0); guardar("r2-EB", EB, 0)
guardar("r2-mA", 1000 * DA / EA, 2); guardar("r2-mB", 1000 * DB / EB, 2); guardar("r2-raz", raz, 3); guardar("r2-ln", math.log(raz), 4)
guardar("r2-se", se, 4); guardar("r2-z", math.log(raz) / se, 2); guardar("r2-lo", raz * math.exp(-Z95 * se), 2); guardar("r2-hi", raz * math.exp(Z95 * se), 2)
guardar("r2-p", 2 * (1 - norm.cdf(math.log(raz) / se)), 3); guardar("r2-w", EB / (EA + EB), 4); guardar("r2-tot", DA + DB, 0)
from scipy.stats import binomtest
guardar("r2-pexacta", binomtest(DB, DA + DB, EB / (EA + EB)).pvalue, 3)
# r3: negocios que entran tarde
TARDE = [(0, 2, 1), (0, 5, 0), (1, 3, 1), (1, 6, 0), (2, 4, 1), (3, 6, 1), (3, 7, 0), (4, 7, 0)]
a_, b_, c_ = zip(*TARDE)
r3 = kaplan_meier(b_, c_, a_); r3mal = kaplan_meier(b_, c_)
filas("cap03_tarde", [[(t, 0), (n, 0), (d, 0), (S, 4), (nm, 0), (Sm, 4)] for (t, n, d, S, _), (_, nm, _, Sm, _) in zip(r3, r3mal)])
guardar("r3-S", r3[-1][3], 3); guardar("r3-mal", r3mal[-1][3], 3)
# r4: Gompertz con c conocida
_, Bg, cg, _ = ajustar(H, 35, 90, makeham=False)
suma = (E * cg ** (edad + 0.5)).sum()
B4 = D.sum() / suma
guardar("r4-c", cg, 4); cientifica("r4-Btabla", Bg); cientifica("r4-B", B4); guardar("r4-raz", B4 / Bg, 3); cientifica("r4-suma", suma, 4)
guardar("r4-mu75", B4 * cg**75, 4)
from scipy.optimize import minimize
lv = lambda p: -(D * (p[0] + p[1] * (edad + 0.5 - 75)) - E * np.exp(p[0] + p[1] * (edad + 0.5 - 75))).sum()
sol = minimize(lv, [math.log(0.03), 0.09], method="Nelder-Mead", options={"xatol": 1e-11, "fatol": 1e-9, "maxiter": 9000}).x
guardar("r4-cc", math.exp(sol[1]), 4)
# r5: Whittaker a mano
u = np.array([10.0, 16, 12, 18]); K = np.diff(np.eye(4), n=2, axis=0)
g5 = np.linalg.solve(np.eye(4) + K.T @ K, u)
for j in range(4):
    guardar(f"r5-g{j + 1}", g5[j], 2)
guardar("r5-v", (K @ g5)[1], 4)
g5b = np.linalg.solve(np.eye(4) + 100 * K.T @ K, u)
for j in range(4):
    guardar(f"r5-h{j + 1}", g5b[j], 2)
# r6: mejora constante con la ley de Gompertz (mujeres)
_, Bm, cm, _ = ajustar(M, 35, 90, makeham=False)
mu65, gm_ = Bm * cm**65, math.log(cm)
from scipy.integrate import quad
eg = lambda g: quad(lambda t: math.exp(-mu65 / g * (math.exp(g * t) - 1)), 0, 120, limit=300)[0]
guardar("r6-mu65", mu65, 5); guardar("r6-g", gm_, 4); guardar("r6-g2", gm_ - 0.01, 4); guardar("r6-c2", math.exp(gm_ - 0.01), 4)
guardar("r6-dob", math.log(2) / gm_, 1); guardar("r6-dob2", math.log(2) / (gm_ - 0.01), 1); guardar("r6-c", cm, 4)
guardar("r6-e", eg(gm_), 2); guardar("r6-e2", eg(gm_ - 0.01), 2); guardar("r6-dif", eg(gm_ - 0.01) - eg(gm_), 1)
# r7: Lee-Carter a mano
m7 = np.array([[25.0, 20.0, 16.0], [36.6, 32.0, 28.0], [54.7, 50.0, 45.7]])
L7 = np.log(m7 / 1000); al7 = L7.mean(axis=1); Z7 = L7 - al7[:, None]; k7 = Z7.sum(axis=0)
b7 = (Z7 * k7).sum(axis=1) / (k7**2).sum()
for i in range(3):
    guardar(f"r7-a{i + 1}", al7[i], 3); guardar(f"r7-b{i + 1}", b7[i], 3); guardar(f"r7-k{i + 1}", k7[i], 3)
    for j in range(3):
        guardar(f"r7-z{i + 1}{j + 1}", Z7[i, j], 3)
d7 = (k7[2] - k7[0]) / 2
guardar("r7-d", d7, 3)
for i in range(3):
    guardar(f"r7-p{i + 1}", m7[i, 2] * math.exp(b7[i] * d7), 1); guardar(f"r7-caida{i + 1}", 100 * (1 - math.exp(b7[i] * d7)), 0)
_, b7s, k7s, v7 = lee_carter(m7 / 1000)
guardar("r7-var", 100 * v7, 2); guardar("r7-bs", b7s[0], 3); guardar("r7-ks", k7s[0], 3)
# r8: lo que cuesta no proyectar: 220 trabajadoras, $400 al mes desde los 65
PENSION = 12 * 400
def anios_pension(tabla, x, mejora):
    """Años de pensión esperados de quien tiene x años en 2027."""
    vivos = 1.0
    for y in range(x, 65):
        vivos *= 1 - tabla.q(y) * mejora(y, 2027 + y - x)
    return vivos, esperanza_generacion(tabla, 65, 2027 + 65 - x, mejora)


sin, con = 0.0, 0.0
for x, _, n in GRUPO:
    p0, e0 = anios_pension(M, x, constante(0.0)); p1, e1 = anios_pension(M, x, constante(0.01))
    guardar(f"r8-n{x}", n, 0); guardar(f"r8-p{x}", p0, 4); guardar(f"r8-pp{x}", p1, 4); guardar(f"r8-e{x}", e1, 2)
    guardar(f"r8-a{x}", n * p0 * e0, 0); guardar(f"r8-b{x}", n * p1 * e1, 0)
    sin, con = sin + n * p0 * e0, con + n * p1 * e1
guardar("r8-sin", sin, 0); guardar("r8-con", con, 0); guardar("r8-dif", con - sin, 0); guardar("r8-pct", 100 * (con / sin - 1), 0)
guardar("r8-usd", (con - sin) * PENSION / 1e6, 1); guardar("r8-usd0", sin * PENSION / 1e6, 1); guardar("r8-usd1", con * PENSION / 1e6, 1)
guardar("r8-pension", PENSION, 0)

# ================================================================== problemas propuestos
# años-persona a los 39, 40 y 41 de cuatro asegurados
CUATRO = [(40.5, 42.5, 0), (39.75, 41.5, 1), (40.5, 42.0, 0), (39.25, 40.75, 0)]
for y in (39, 40, 41):
    guardar(f"p1-E{y}", sum(tramo(a, b, y) for a, b, _ in CUATRO), 2)
guardar("p1-m41", 1 / sum(tramo(a, b, 41) for a, b, _ in CUATRO), 2)
# una tasa y su margen
D3, E3 = 31, 12_400
guardar("p3-D", D3, 0); guardar("p3-E", E3, 0); guardar("p3-m", D3 / E3, 4); guardar("p3-q", 1 - math.exp(-D3 / E3), 5)
guardar("p3-lo", D3 / E3 / factor(D3), 5); guardar("p3-hi", D3 / E3 * factor(D3), 5)
for s in "hm":
    guardar(f"p3-t{s}", fuerza(T[s], 52), 5)
# factor respecto de una tabla
guardar("p4-R", 29 / 36.1, 3); guardar("p4-lo", 29 / 36.1 / factor(29), 2); guardar("p4-hi", 29 / 36.1 * factor(29), 2); guardar("p4-ee", 29 / 36.1 / math.sqrt(29), 2)
# cuántos fallecimientos
D5 = (Z95 / 0.05) ** 2
guardar("p5-D", D5, 0); guardar("p5-m", fuerza(M, 60), 5); guardar("p5-E", round(D5 / fuerza(M, 60), -3), 0); guardar("p5-anios", D5 / fuerza(M, 60) / 2_000, 0)
# Kaplan-Meier a mano
km6 = kaplan_meier([3, 6, 6, 9, 12, 12, 15, 18, 24, 24], [1, 1, 0, 1, 0, 0, 1, 0, 0, 0])
filas("cap03_km6", [[(t, 0), (n, 0), (d, 0), (S, 4)] for t, n, d, S, _ in km6])
guardar("p6-S12", km6[2][3], 3); guardar("p6-S24", km6[3][3], 3)
# contraste de un alisado
OBS = np.array([8, 13, 14, 12, 16, 22, 25, 24]); ESP = np.array([9.1, 10.6, 12.4, 14.5, 17.0, 19.8, 23.1, 26.9])
from scipy.stats import chi2
guardar("p9-chi", ((OBS - ESP) ** 2 / ESP).sum(), 2); guardar("p9-crit", chi2.ppf(0.95, 5), 2); guardar("p9-obs", OBS.sum(), 0); guardar("p9-esp", ESP.sum(), 1)
# factor de mejora de los hombres de 70 a 74
i70 = list(xs).index(70)
r30, r10 = ritmo(mh, i70, a80, a10) / 100, ritmo(mh, i70, a00, a10) / 100
for a, k in ((a80, "80"), (a00, "00"), (a10, "10")):
    guardar(f"p10-m{k}", mh[i70, a], 5)
guardar("p10-r30", 100 * r30, 2); guardar("p10-r10", 100 * r10, 2)
guardar("p10-a", mh[i70, a10] * (1 - r30) ** 30, 5); guardar("p10-b", mh[i70, a10] * (1 - r10) ** 30, 5)
# período y generación en una tabla pequeña
Q = {90: [0.150, 0.145, 0.140], 91: [0.180, 0.174, 0.168], 92: [0.210, 0.204, 0.198]}
per = [1 - Q[y][0] for y in (90, 91, 92)]; gen = [1 - Q[90 + j][j] for j in range(3)]
guardar("p11-per", np.cumprod(per).sum(), 4); guardar("p11-gen", np.cumprod(gen).sum(), 4)
# deriva y proyección de kappa a 2040, mujeres
c13, de13 = proyectar(LC["m"]["kappa"], 3)
guardar("p13-der", c13 / 3, 2); guardar("p13-k", LC["m"]["kappa"][-1] + c13, 1); guardar("p13-de", de13, 2)
guardar("p13-lo", LC["m"]["kappa"][-1] + c13 - Z95 * de13, 1); guardar("p13-hi", LC["m"]["kappa"][-1] + c13 + Z95 * de13, 1)
# el año de la pandemia dentro de un promedio de nueve
fac = (8 + 1.4) / 9
guardar("p14-pct", 100 * (fac - 1), 1)
for s in "hm":
    from mortalidad import Tabla
    t = Tabla(65, [T[s].q(y) / fac for y in range(65, 105)] + [1.0])
    guardar(f"p14-e{s}", t.e0(65), 2); guardar(f"p14-d{s}", t.e0(65) - T[s].e0(65), 2)
# microempresas con fuerza constante
total = sum(CIERRES + CENSURAS)
mu16 = len(CIERRES) / total
guardar("p16-T", total, 0); guardar("p16-mu", mu16, 4); guardar("p16-S", math.exp(-36 * mu16), 3); guardar("p16-media", 1 / mu16, 0)
guardar("p16-lo", math.exp(-36 * mu16 * factor(8)), 2); guardar("p16-hi", math.exp(-36 * mu16 / factor(8)), 2)
# crédito con la curva de Kaplan-Meier
guardar("p17-perdida", 5_000 * 0.6 * (1 - S36), 0); guardar("p17-24", 5_000 * 0.6 * (1 - S24), 0)
guardar("p17-lo", 3_000 * (1 - S36 - Z95 * se36), 0); guardar("p17-hi", 3_000 * (1 - S36 + Z95 * se36), 0)
# mejora perpetua con fuerza constante
guardar("p18-nunca", math.exp(-0.02 / 0.01), 3); guardar("p18-50", math.exp(-0.02 * 50), 3); guardar("p18-50m", math.exp(-0.02 * (1 - math.exp(-0.5)) / 0.01), 3)
# alisado con terceras diferencias
REJILLA = [10.0**k for k in range(1, 9)]
z3 = {lam: alisar(D, E, lam, 3) for lam in REJILLA}
aic3 = {lam: ((D - E * np.exp(g)) ** 2 / (E * np.exp(g))).sum() + 2 * k for lam, (g, k) in z3.items()}
l3 = min(aic3, key=aic3.get)
guardar("p20-lam", l3, 0); guardar("p20-aic", aic3[l3], 1); guardar("p20-k", z3[l3][1], 1); guardar("p20-aic2", gm["aic"], 1)
for y in (65, 75, 85, 95):
    guardar(f"p20-q{y}", 1 - math.exp(-math.exp(z3[l3][0][y - 60])), 4)
# Lee-Carter solo con las tablas de 1980 a 2010
for s, m in (("h", mh), ("m", mm)):
    _, b21, k21, v21 = lee_carter(m[:-1, 3:])
    m50 = m[:, -1].copy(); m50[:-1] *= np.exp(b21 * proyectar(k21, 4)[0])
    guardar(f"p21-var-{s}", 100 * v21, 1); guardar(f"p21-der-{s}", proyectar(k21, 1)[0], 2); guardar(f"p21-e-{s}", esperanza_abreviada(xs, m50, 65), 1)
    guardar(f"p21-r-{s}", 100 * (1 - math.exp(b21[list(xs).index(65)] * proyectar(k21, 1)[0] / 10)), 1)

N.escribir()
fuente = (RAIZ / "codigo/cap03_modelos.py").read_text(encoding="utf-8")
for corte in ("alisado",):                       # fragmento que se imprime en el capítulo
    frag = fuente.split(f"# --- inicio {corte} ---\n")[1].split(f"# --- fin {corte} ---")[0].rstrip() + "\n"
    (RAIZ / f"numeros/cap03_{corte}.py").write_text(frag, encoding="utf-8")
if __name__ == "__main__":
    print("\n".join(f"{k}={v.replace('{,}', ',')}" for k, v in N.V.items()))

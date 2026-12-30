"""Comprueba por una segunda vía los resultados de los problemas del capítulo 2."""
import csv
import math

import numpy as np
import sympy as sp
from scipy.integrate import quad
from scipy.optimize import brentq, minimize

from cap02_numeros import AJ, GRUPO, N
from mortalidad import DATOS, iess2020

H, M = iess2020("h"), iess2020("m")
num = N.__getitem__
azar = np.random.default_rng(2026)


def igual(clave, valor, tol):
    assert abs(num(clave) - valor) <= tol, (clave, num(clave), valor)
    print(f"{clave:12s} libro {num(clave):>10}   segunda vía {valor:.5f}")


# Esperanzas publicadas por el IESS (columna ex), que usan otro método de cálculo
for t, publicadas in ((H, {15: 63.32, 35: 44.71, 65: 18.39, 74: 12.40, 80: 8.93, 90: 4.27, 100: 0.82}),
                      (M, {15: 68.68, 35: 49.10, 65: 21.49, 74: 14.68, 80: 10.80, 90: 5.13, 100: 0.87})):
    for x, e in publicadas.items():
        assert abs(t.e0(x) - e) < 0.011, (x, t.e0(x), e)
print("Esperanzas de vida: coinciden con las publicadas.")

n = 1_000_000                                           # simulación
v = 80 * (1 - azar.random(n) ** (1 / 0.8)); igual("r1-e", v.mean(), 0.1); igual("r1-sd", v.std(), 0.1); igual("r1-p", (v > 35).mean(), 0.002)
alto = azar.random(n) < 0.3
v = azar.exponential(np.where(alto, 1 / 0.03, 100)); igual("r2-p40", (v > 40).mean(), 0.002); igual("r2-w40", 100 * alto[v > 40].mean(), 0.2)
# edades no enteras, interpolando l directamente
interp = {"udd": lambda x, s: (1 - s) * H.l(x) + s * H.l(x + 1), "fc": lambda x, s: H.l(x) ** (1 - s) * H.l(x + 1) ** s}
for k, l in interp.items():
    igual(f"ej5-{k}", 1 - l(90, 0.5) / l(90, 0), 5e-6)
    igual(f"p10-a-{k}", 1 - l(80, 0.25) / l(80, 0), 5e-6); igual(f"p10-b-{k}", 1 - l(80, 0.75) / l(80, 0.25), 5e-6)
B, c = 0.004 / 15 ** (50 / 30), 15 ** (1 / 30)
v = np.log(1 - np.log(azar.random(n)) * np.log(c) / 0.004) / np.log(c); igual("r7-med", np.median(v), 0.06); igual("r7-p", (v > 30).mean(), 0.002)
# vida simulada con la tabla: media, desviación, mediana
for t, s in ((H, "h"), (M, "m")):
    x = np.arange(35, 106); p = np.array([t.d(y) for y in x]); v = azar.choice(x, n, p=p / p.sum()) + azar.random(n)
    igual(f"e35{s}", v.mean() - 35, 0.05); igual(f"sd35{s}", v.std(), 0.07); igual(f"mediana35{s}", np.median(v), 0.12)
    igual(f"r5-temp{s}", np.minimum(v - 35, 30).mean(), 0.03); igual(f"r5-dif{s}", np.maximum(v - 65, 0).mean(), 0.05)
    igual(f"p65a90{s}", (v > 90).sum() / (v > 65).sum(), 0.002)
v = azar.binomial(140, H.tpx(25, 40), n); igual("r4-cola", (v > 129).mean(), 0.001)
v = azar.binomial(60, M.tpx(20, 60), n); igual("p6-prob", (v > 47).mean(), 0.002)
v = 85 * (-np.log(azar.random(n))) ** (1 / 6); w = v[v > 60]; igual("p1-a", (w > 80).mean(), 0.003); igual("p1-b", ((w > 70) & (w < 75)).mean(), 0.002)
igual("p3", np.exp(-quad(lambda x: 0.0004 + 0.0001 * x, 30, 40)[0]), 5e-5)
v = 6 * (azar.random(n) ** (-1 / 1.6) - 1)
for a in (0, 5, 15):
    w = v[v > a]; igual(f"emp-q3-{a}", (w < a + 3).mean(), 0.004)
v = 10 * (azar.random(n) ** -0.5 - 1); igual("p14-a", (v > 5).mean(), 0.002); igual("p14-b", (v > 15).sum() / (v > 10).sum(), 0.004)
z = np.log(1.1); g = lambda x: np.log(1 - np.log(azar.random(n)) * z / (2e-5 * 1.1**x)) / z
igual("p21-w", 60 + np.log(1.1 ** (0) + 1.1**5) / z, 0.006); assert abs(np.minimum(g(60), g(65)).mean() - g(num("p21-w")).mean()) < 0.05
for s in "hm":
    _, B, c, _ = AJ[s, "g"]; x = np.linspace(60, 110, 500_001); f = B * c**x * np.exp(-B * (c**x - 1) / np.log(c)); igual(f"p24-{s}", x[f.argmax()], 0.06)

# ---- Problemas que aún no tenían segunda vía: se rehacen leyendo el CSV, sin la clase Tabla
with open(DATOS / "iess2020_activos.csv", encoding="utf-8") as fh:
    filas = {int(r["x"]): r for r in csv.DictReader(fh)}
q = {s: {x: float(r[f"qx_{s}"]) for x, r in filas.items()} for s in "hm"}
l = {s: {x: float(r[f"lx_{s}"]) for x, r in filas.items()} for s in "hm"}     # l publicados por el IESS
sobrevive = lambda s, x, y: math.prod(1 - q[s][k] for k in range(x, y))
for s in "hm":                                                              # caso de la empresa y 2.10
    col = 1 if s == "h" else 2
    grupo = [(g[0], g[col]) for g in GRUPO]
    igual(f"caso-media-{s}", sum(k * l[s][65] / l[s][x] for x, k in grupo), 0.06)
    igual(f"p5-a{s}", l[s][60] / l[s][40], 6e-5); igual(f"p5-b{s}", (l[s][50] - l[s][60]) / l[s][40], 6e-5)
    igual(f"r3-a{s}", l[s][65] / l[s][40], 6e-5); igual(f"r3-b{s}", (l[s][60] - l[s][65]) / l[s][40], 6e-5); igual(f"r3-c{s}", 1 - l[s][65] / l[s][60], 6e-5)
v = sum(azar.binomial(g[1], sobrevive("h", g[0], 65), n) + azar.binomial(g[2], sobrevive("m", g[0], 65), n) for g in GRUPO)
igual("caso-media", v.mean(), 0.06); igual("caso-de", v.std(), 0.06)
print("  empresa: P(entre", num("caso-inf"), "y", num("caso-sup"), ") simulada =", round(((v >= num("caso-inf")) & (v <= num("caso-sup"))).mean(), 3))
for pre, s, ex in (("ae", "h", {65: 720, 70: 540, 75: 360}), ("ax", "m", {65: 4200, 70: 3100, 75: 2000})):
    e = sum(k * q[s][x] for x, k in ex.items()); igual(f"{pre}-esp", e, 0.06); igual(f"{pre}-r", num(f"{pre}-obs") / e, 0.006)
    d = azar.poisson(e, n) / e; igual(f"{pre}-lo", np.quantile(d, 0.025), 0.03); igual(f"{pre}-hi", np.quantile(d, 0.975), 0.03)
igual("p2-a", 0.97 / 0.98, 6e-5); igual("p2-b", 0.98 * 0.95, 6e-5); igual("p2-c", 0.98 * 0.95 / 0.97, 6e-5); igual("p2-d", 0.98 * (1 - 0.95), 6e-5)
igual("p4", brentq(lambda k: math.exp(-20 * k) - 0.95, 0, 1), 1e-6)
v = azar.choice(5, n, p=[0.3, 0.3, 0.22, 0.13, 0.05]); igual("p7-e", v.mean(), 0.01); w = v + azar.random(n); igual("p7-e0", w.mean(), 0.01); igual("p7-de", w.std(), 0.01)
igual("p7-m", 300 / quad(lambda t: 1000 - 300 * t, 0, 1)[0], 6e-5)
e66 = sum(sobrevive("h", 66, y) for y in range(67, 106)); igual("p8-e66", e66, 6e-4); igual("p8-e65", sum(sobrevive("h", 65, y) for y in range(66, 106)), 6e-4)
ln = math.log
igual("p12-c", math.exp(ln(0.0245 / 0.0035) / 20), 6e-6); igual("p12-p", math.exp(-quad(lambda y: 0.0035 * 7 ** ((y - 50) / 20), 50, 70)[0]), 6e-5)
igual("p12-dobla", brentq(lambda t: 7 ** (t / 20) - 2, 1, 20), 0.006)
for s in "hm":                                                              # 2.14: ajuste con otro método
    x = np.arange(40, 81); lx = np.array([l[s][k] for k in x]); d = lx * np.array([q[s][k] for k in x])
    f = lambda p: -(d * np.log(-np.expm1(-np.exp(p[0] + p[1] * (x - 60)) * np.expm1(p[1]) / p[1])) - (lx - d) * np.exp(p[0] + p[1] * (x - 60)) * np.expm1(p[1]) / p[1]).sum()
    p = minimize(f, [-4.7, 0.095], method="BFGS").x
    igual(f"p13-c{s}", math.exp(p[1]), 1e-4); igual(f"p13-q90{s}", -math.expm1(-math.exp(p[0] + 30 * p[1]) * math.expm1(p[1]) / p[1]), 2e-4)
igual("p17-3p90", 0.82 * (1 - 820 / 4100) * 2520 / 3280, 6e-4)
for e, k in ((65, ""), (85, "85")):
    a, b = 0.55 * l["m"][e] / l["m"][35], 0.45 * l["h"][e] / l["h"][35]; igual(f"p18-p{k}", a + b, 6e-5); igual("p18-w" + str(e), 100 * a / (a + b), 0.06)
if "p20-e70" in N.V:                                       # solo si está la tabla de la CEPAL (datos/LEAME.md)
    c = [68108, 58708, 46159, 31548, 17088, 6376, 1205]; igual("p20-e70", (5 * (sum(c) - (c[0] + c[-1]) / 2) + 1.5 * c[-1]) / c[0], 0.06)
igual("p22-inv", 2 / ln(l["h"][64] / l["h"][66]), 0.06)
for s in "hm":
    for r_ in (10, 20):
        z, viv = 0.0, 1.0
        for k in range(65, 106):
            m = q[s][k] * (1 - r_ / 100) if k < 105 else 1.0
            z += viv * (1 - m / 2); viv *= 1 - m
        igual(f"p23-{r_}{s}", z, 0.006)
igual("r8-p2", (l["m"][65] / l["m"][45]) ** 2, 6e-5); igual("r8-q52", 1 - l["m"][72] / l["m"][52], 6e-5)
# demostraciones: comprobación simbólica o numérica de los enunciados
t, w, mu_, y = sp.symbols("t w mu y", positive=True)
assert sp.simplify(sp.integrate(1 - t / w, (t, 0, w)) - w / 2) == 0 and sp.simplify(2 * sp.integrate(t * (1 - t / w), (t, 0, w)) - w**2 / 4 - w**2 / 12) == 0
assert sp.simplify(2 * sp.integrate(t * sp.exp(-mu_ * t), (t, 0, sp.oo)) - 2 / mu_**2) == 0
qq, ss = np.meshgrid(np.linspace(0.01, 0.99, 99), np.linspace(0.01, 0.99, 99))
udd, fc, bal = ss * qq, 1 - (1 - qq) ** ss, ss * qq / (1 - (1 - ss) * qq); assert (udd < fc).all() and (fc < bal).all()
B, c = sp.symbols("B c", positive=True); mu = B * c**y; dens = mu * sp.exp(-B * (c**y - 1) / sp.log(c))
assert sp.simplify(sp.diff(dens, y) / dens - (sp.log(c) - mu)) == 0
print("Todo coincide.")

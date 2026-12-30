"""Calcula todos los números del capítulo 2 y los guarda como macros de LaTeX.

Cada resultado que aparece impreso en el capítulo se genera aquí. El texto usa
\\valor{clave}, de modo que al cambiar la tabla basta con volver a ejecutar.
"""
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.stats import binom, norm

from cap02_ajuste import ajustar
from comun import Numeros, filas
from mortalidad import DATOS, Tabla, cepal2010, iess2020

N = Numeros("cap02")
V, guardar, cientifica = N.V, N.guardar, N.cientifica
H, M = iess2020("h"), iess2020("m")
SEXOS = {"h": H, "m": M}

# ---------------------------------------------------------------- caso inicial
# Personal de una empresa hipotética por grupos de edad: (edad, hombres, mujeres)
GRUPO = ((27, 45, 62), (36, 62, 78), (45, 48, 54), (56, 25, 26))
tot = {}
for j, (s, t) in enumerate(SEXOS.items(), 1):
    n = sum(g[j] for g in GRUPO)
    media = sum(g[j] * t.tpx(65 - g[0], g[0]) for g in GRUPO)
    var = sum(g[j] * t.tpx(65 - g[0], g[0]) * t.tqx(65 - g[0], g[0]) for g in GRUPO)
    tot[s] = (n, media, var)
    guardar(f"caso-n-{s}", n, 0); guardar(f"caso-viven-{s}", media, 0); guardar(f"caso-media-{s}", media, 1)
    guardar(f"caso-fallecen-{s}", n - round(media), 0); guardar(f"caso-pct-{s}", 100 * (1 - media / n), 0)
    guardar(f"caso-de-{s}", np.sqrt(var), 1); guardar(f"caso-var-{s}", var, 2)
    guardar(f"caso-p-{s}", t.tpx(30, 35))
    for g in GRUPO:
        guardar(f"caso-p{g[0]}-{s}", t.tpx(65 - g[0], g[0])); guardar(f"caso-e{g[0]}-{s}", g[j] * t.tpx(65 - g[0], g[0]), 1)
        guardar(f"caso-n{g[0]}-{s}", g[j], 0)
media, var = tot["h"][1] + tot["m"][1], tot["h"][2] + tot["m"][2]
guardar("caso-n", tot["h"][0] + tot["m"][0], 0); guardar("caso-media", media, 1); guardar("caso-viven", media, 0); guardar("caso-de", np.sqrt(var), 1)
guardar("caso-inf", media - 1.96 * np.sqrt(var), 0); guardar("caso-sup", media + 1.96 * np.sqrt(var), 0)
guardar("caso-anual", sum(g[1] * H.q(g[0]) + g[2] * M.q(g[0]) for g in GRUPO), 1)

# --------------------------------------- actualización: observados y esperados
def razon(prefijo, t, expuestos, observados):
    esperados = sum(e * t.q(x) for x, e in expuestos.items())
    for x, e in expuestos.items():
        guardar(f"{prefijo}-n{x}", e, 0); guardar(f"{prefijo}-d{x}", e * t.q(x), 1); guardar(f"{prefijo}-q{x}", t.q(x), 5)
    guardar(f"{prefijo}-obs", observados, 0); guardar(f"{prefijo}-esp", esperados, 1); guardar(f"{prefijo}-r", observados / esperados, 2)
    guardar(f"{prefijo}-de", 1 / np.sqrt(esperados), 2); guardar(f"{prefijo}-z", (observados - esperados) / np.sqrt(esperados), 1)
    guardar(f"{prefijo}-absz", abs(observados - esperados) / np.sqrt(esperados), 1)
    guardar(f"{prefijo}-lo", 1 - 1.96 / np.sqrt(esperados), 2); guardar(f"{prefijo}-hi", 1 + 1.96 / np.sqrt(esperados), 2)


razon("ae", H, {65: 720, 70: 540, 75: 360}, 29)
razon("ax", M, {65: 4200, 70: 3100, 75: 2000}, 98)
nd = int(np.ceil((1.96 / 0.1) ** 2)); guardar("ae-n10", nd, 0)          # fallecimientos para un margen del 10 %
guardar("ae-q40", H.q(40), 5); guardar("ae-exp40", round(nd / H.q(40), -3), 0); guardar("ae-n5", int(np.ceil((1.96 / 0.05) ** 2)), 0)
E65 = {1980: (14.0, 15.1), 2000: (17.6, 19.5), 2010: (17.8, 20.1)}        # CEPAL (2017), Ecuador
for j, s in enumerate("hm"):
    guardar(f"act-mas-{s}", 100 * (E65[2010][j] / E65[1980][j] - 1), 0); guardar(f"act-dif-{s}", E65[2010][j] - E65[1980][j], 1)
# hoja de cálculo, ejemplo de la calculadora
guardar("xl-dif", H.diferida(30, 5, 35)); guardar("xl-q5", H.tqx(5, 65)); guardar("xl-temp", H.temporal(35, 30), 2)

# ------------------------------------------------------------ ejemplos 2.1, 2.2
S = lambda x: 1 - (x / 100) ** 2
guardar("ej1-p", S(60) / S(40)); guardar("ej1-dif", (S(60) - S(80)) / S(40))
guardar("ej1-q", 1 - S(41) / S(40))
mu = lambda x: 2 * x / (100**2 - x**2)
guardar("ej2-mu40", mu(40)); guardar("ej2-mu80", mu(80)); guardar("ej2-razon", mu(80) / mu(40), 1)
guardar("ej2-mes", 100 * mu(80) / 12, 2)

# ---------------------------------------------------------------- tabla y e_x
extracto = (15, 20, 30, 35, 40, 50, 60, 65, 70, 80, 90, 100)
columnas = lambda x, con_d: [(float(x), 0)] + [c for t in (H, M) for c in
                                                 ((1000 * t.q(x), 3), (t.l(x), 0), *(((t.d(x), 0),) if con_d else ()), (t.e0(x), 2))]
filas("cap02_extracto", [columnas(x, True) for x in extracto])
filas("tabla_iess", [columnas(x, False) for x in range(15, 106)])

for x in (60, 65, 66):
    guardar(f"l{x}h", H.l(x), 0)
guardar("d65h", H.d(65), 0)
guardar("l35h", H.l(35), 0); guardar("l35m", M.l(35), 0); guardar("l65m", M.l(65), 0)
guardar("mu65h", 0.5 * np.log(H.l(64) / H.l(66)), 5); guardar("q65h", H.q(65), 5)
guardar("m65h", H.d(65) / ((H.l(65) + H.l(66)) / 2), 5)
guardar("L65h", (H.l(65) + H.l(66)) / 2, 0)
guardar("l64h", H.l(64), 0)
for s, t in SEXOS.items():
    for x in (15, 35, 65, 80, 90):
        guardar(f"e{x}{s}", t.e0(x), 2)
        guardar(f"edad{x}{s}", x + t.e0(x), 1)
    guardar(f"abrev65{s}", t.e(65), 2)
    guardar(f"sd35{s}", t.desviacion(35), 1); guardar(f"sd65{s}", t.desviacion(65), 1)
    guardar(f"mediana35{s}", t.mediana(35), 1); guardar(f"moda35{s}", t.moda(35), 0)
    guardar(f"mediana65{s}", t.mediana(65), 1)
    guardar(f"p65a90{s}", t.tpx(25, 65), 3)

# -------------------------------------------------------- edades no enteras
q90 = H.q(90)
guardar("q90h", q90, 5)
for s_, t_ in ((0.5, "05"),):
    guardar("ej5-udd", s_ * q90, 5); guardar("ej5-fc", 1 - (1 - q90) ** s_, 5)
guardar("ej5-mu0", q90, 4); guardar("ej5-mu1", q90 / (1 - q90), 4)
guardar("ej5-mufc", -np.log(1 - q90), 4)

# -------------------------------------------------------------------- ajuste
AJ = {}
for s, t in SEXOS.items():
    for mk, nom in ((False, "g"), (True, "k")):
        A, B, c, lv = AJ[s, nom] = ajustar(t, 35, 90, mk)
        cientifica(f"aj-B-{nom}{s}", B); guardar(f"aj-c-{nom}{s}", c, 4)
        guardar(f"aj-dobla-{nom}{s}", np.log(2) / np.log(c), 1)
        if mk:
            guardar(f"aj-A-{nom}{s}", A, 6)
        guardar(f"aj-pct-{nom}{s}", 100 * (c - 1), 1)


def q_ajuste(par, x):
    A, B, c = par[:3]
    return 1 - np.exp(-A - B * c**x * (c - 1) / np.log(c))


for s, t in SEXOS.items():
    nom = "k" if s == "h" else "g"
    r = {x: q_ajuste(AJ[s, nom], x) / t.q(x) for x in (*range(35, 91), 100)}
    guardar(f"aj-maxdesv-{s}", 100 * max(abs(r[x] - 1) for x in range(45, 91)), 0)
    guardar(f"aj-r100-{s}", 100 * r[100], 0); guardar(f"aj-r35-{s}", 100 * r[35], 0)
    guardar(f"aj-q100-{s}", q_ajuste(AJ[s, nom], 100), 3); guardar(f"ta-q100-{s}", t.q(100), 3)
# ------------------------------------------------------------------ empresas
a, b = 1.6, 6.0                      # parámetros hipotéticos, declarados en el texto
lom = lambda t, a=a, b=b: (1 + t / b) ** (-a)
for t0 in (0, 5, 10, 15):
    guardar(f"emp-q3-{t0}", 1 - lom(t0 + 3) / lom(t0), 3)
    guardar(f"emp-q1-{t0}", 1 - lom(t0 + 1) / lom(t0), 3)
    guardar(f"emp-mu-{t0}", a / (b + t0), 3); guardar(f"emp-e-{t0}", (b + t0) / (a - 1), 1)
guardar("emp-mediana", b * (2 ** (1 / a) - 1), 1); guardar("emp-s10", lom(10), 3)
for t0 in (0, 15):
    guardar(f"emp-perdida-{t0}", 50000 * 0.6 * (1 - lom(t0 + 3) / lom(t0)), 0)

# ================================================ problemas resueltos (r1..r10)
# r1: S(x) = (1 - x/110)^0.8
al, om = 0.8, 110
S = lambda x: (1 - x / om) ** al
guardar("r1-mu30", al / (om - 30), 4); guardar("r1-p", S(65) / S(30)); guardar("r1-e", (om - 30) / (al + 1), 2)
num = quad(lambda t: S(30 + t) / S(30), 0, 80)[0]; assert abs(num - 80 / 1.8) < 1e-6
guardar("r1-num", num, 4)
guardar("r1-varteo", 2 * 80**2 / ((al + 1) * (al + 2)) - (80 / 1.8) ** 2, 1)
guardar("r1-sd", np.sqrt(2 * 80**2 / ((al + 1) * (al + 2)) - (80 / 1.8) ** 2), 1)
# r2: mezcla de dos fuerzas constantes
w, m1, m2 = 0.3, 0.03, 0.01
Sm = lambda t: w * np.exp(-m1 * t) + (1 - w) * np.exp(-m2 * t)
mm = lambda t: (w * m1 * np.exp(-m1 * t) + (1 - w) * m2 * np.exp(-m2 * t)) / Sm(t)
for t in (0, 20, 40):
    guardar(f"r2-mu{t}", mm(t), 4); guardar(f"r2-w{t}", 100 * w * np.exp(-m1 * t) / Sm(t), 1)
guardar("r2-p20", Sm(20)); guardar("r2-p40", Sm(40))
guardar("r2-mal", np.exp(-0.016 * 40)); assert abs(np.exp(-quad(mm, 0, 40)[0]) - Sm(40)) < 1e-9
# r3: probabilidades de la tabla
for s, t in SEXOS.items():
    guardar(f"r3-a{s}", t.tpx(25, 40)); guardar(f"r3-b{s}", t.diferida(20, 5, 40)); guardar(f"r3-c{s}", t.tqx(5, 60))
    guardar(f"r3-p{s}", t.tpx(20, 40))
    guardar(f"r3-l40{s}", t.l(40), 0); guardar(f"r3-l60{s}", t.l(60), 0); guardar(f"r3-l65{s}", t.l(65), 0)
guardar("r3-ambos", H.tpx(25, 40) * M.tpx(25, 40)); guardar("r3-alguno", 1 - H.tqx(25, 40) * M.tqx(25, 40))
# r4: fondo de 140 trabajadores
n, p = 140, H.tpx(25, 40)
med, de = n * p, np.sqrt(n * p * (1 - p))
guardar("r4-p", p); guardar("r4-media", med, 1); guardar("r4-de", de, 2)
k95 = int(binom.ppf(0.95, n, p)); guardar("r4-k", k95, 0); guardar("r4-k1", k95 - 1, 0)
guardar("r4-cola", binom.sf(k95, n, p)); guardar("r4-cola-1", binom.sf(k95 - 1, n, p))
guardar("r4-normal", med + 1.645 * de, 1)
guardar("r4-pct", 100 * 1.645 * de / med, 1); guardar("r4-pct10", 100 * 1.645 * de / med / np.sqrt(10), 1)
# r5: años cotizados y años de pensión
for s, t in SEXOS.items():
    temp = t.temporal(35, 30); dif = t.tpx(30, 35) * t.e0(65)
    assert abs(temp + dif - t.e0(35)) < 1e-9
    guardar(f"r5-temp{s}", temp, 2); guardar(f"r5-dif{s}", dif, 2); guardar(f"r5-razon{s}", temp / dif, 2)
q80 = H.q(80); guardar("r6-q80", q80, 5)
# r7: Gompertz con dos puntos
c = (0.06 / 0.004) ** (1 / 30); B = 0.004 / c**50
guardar("r7-c", c, 5); cientifica("r7-B", B); guardar("r7-dobla", np.log(2) / np.log(c), 2)
Sg = lambda t, x, B=B, c=c: np.exp(-B * c**x * (c**t - 1) / np.log(c))
guardar("r7-p", Sg(30, 50)); med = np.log(1 + np.log(2) * np.log(c) / 0.004) / np.log(c)
guardar("r7-med", med, 2); guardar("r7-edad", 50 + med, 1); assert abs(Sg(med, 50) - 0.5) < 1e-9
guardar("r7-lnc", np.log(c), 5); guardar("r7-num", np.exp(-quad(lambda y: B * c**y, 50, 80)[0]))
# r8: mortalidad agravada, mujer de 45
p = M.tpx(20, 45)
t2 = Tabla(45, np.minimum(1, 2 * M.q_[30:]))
guardar("r8-p", p); guardar("r8-q", 1 - p); guardar("r8-p2", p**2); guardar("r8-q2", 1 - p**2)
guardar("r8-pq", t2.tpx(20, 45)); guardar("r8-qq", t2.tqx(20, 45))
guardar("r8-edad", np.log(2) / np.log(AJ["m", "g"][2]), 1); guardar("r8-q52", M.tqx(20, 52))
guardar("r8-l45", M.l(45), 0); guardar("r8-l65", M.l(65), 0)
guardar("r8-malo", 2 * (1 - p))
# r9: derivada de la esperanza de vida
mu655 = -np.log(1 - H.q(65))
guardar("r9-mu", mu655, 5); guardar("r9-e65", H.e0(65), 3); guardar("r9-e66", H.e0(66), 3)
guardar("r9-dif", H.e0(66) - H.e0(65), 4); emed = (H.e0(65) + H.e0(66)) / 2
guardar("r9-emed", emed, 3); guardar("r9-form", mu655 * emed - 1, 4)
guardar("r9-edad65", 65 + H.e0(65), 2); guardar("r9-edad66", 66 + H.e0(66), 2)

# ======================================================= propuestos (p1..p24)
Sw = lambda x: np.exp(-((x / 85) ** 6))
guardar("p1-a", Sw(80) / Sw(60)); guardar("p1-b", (Sw(70) - Sw(75)) / Sw(60)); guardar("p1-s60", Sw(60)); guardar("p1-s80", Sw(80))
guardar("p1-s70", Sw(70)); guardar("p1-s75", Sw(75))
p5_45 = 0.97 / 0.98
guardar("p2-a", p5_45); guardar("p2-b", 0.98 * 0.95); guardar("p2-c", 0.95 / p5_45); guardar("p2-d", 0.98 - 0.98 * 0.95)
guardar("p3", np.exp(-(0.0004 * 10 + 0.0001 * (40**2 - 30**2) / 2))); guardar("p3-int", 0.0004 * 10 + 0.0001 * 350)
guardar("p4", -np.log(0.95) / 20, 6)
for s, t in SEXOS.items():
    guardar(f"p5-a{s}", t.tpx(20, 40)); guardar(f"p5-b{s}", t.diferida(10, 10, 40))
p = M.tpx(20, 60); med, de = 60 * p, np.sqrt(60 * p * (1 - p))
guardar("p6-p", p); guardar("p6-media", med, 1); guardar("p6-de", de, 2)
guardar("p6-prob", binom.sf(47, 60, p), 3); guardar("p6-normal", norm.sf((47.5 - med) / de), 3)
l = np.array([1000, 700, 400, 180, 50, 0.0]); L = (l[1:] + l[:-1]) / 2
guardar("p7-e", l[1:].sum() / l[0], 2); guardar("p7-e0", L.sum() / l[0], 2); guardar("p7-m", 300 / L[0], 4)
k = np.arange(5); d = -np.diff(l) / 1000; var = (d * (k**2 + k + 1 / 3)).sum() - (L.sum() / 1000) ** 2
guardar("p7-de", np.sqrt(var), 2); guardar("p7-seg", (d * (k**2 + k + 1 / 3)).sum(), 4)
guardar("p8-q", H.q(65), 5); guardar("p8-e66", H.e(66), 3); guardar("p8-e65", H.e(65), 3); guardar("p8-e0", H.e0(65), 2)
assert abs((1 - H.q(65)) * (1 + H.e(66)) - H.e(65)) < 1e-9
guardar("p10-a-udd", 0.25 * q80, 5); guardar("p10-a-fc", 1 - (1 - q80) ** 0.25, 5)
guardar("p10-b-udd", 0.5 * q80 / (1 - 0.25 * q80), 5); guardar("p10-b-fc", 1 - (1 - q80) ** 0.5, 5)
c = (0.0245 / 0.0035) ** (1 / 20); B = 0.0035 / c**50
guardar("p12-c", c, 5); cientifica("p12-B", B); guardar("p12-dobla", np.log(2) / np.log(c), 2)
guardar("p12-p", Sg(20, 50, B, c))
for s, t in SEXOS.items():
    A_, B_, c_, _ = par = ajustar(t, 40, 80, False)
    cientifica(f"p13-B{s}", B_); guardar(f"p13-c{s}", c_, 4); guardar(f"p13-d{s}", np.log(2) / np.log(c_), 1)
    guardar(f"p13-q90{s}", q_ajuste(par, 90)); guardar(f"p13-t90{s}", t.q(90))
S2 = lambda t: (1 + t / 10) ** -2
guardar("p14-a", S2(5)); guardar("p14-b", S2(15) / S2(10)); guardar("p14-e", 20, 0)
wm, wh = 0.55 * M.tpx(30, 35), 0.45 * H.tpx(30, 35)
guardar("p18-p", wm + wh); guardar("p18-w65", 100 * wm / (wm + wh), 1)
wm, wh = 0.55 * M.tpx(50, 35), 0.45 * H.tpx(50, 35)
guardar("p18-p85", wm + wh); guardar("p18-w85", 100 * wm / (wm + wh), 1)
for s, t in SEXOS.items():
    guardar(f"p19-uno{s}", t.e0(65), 2)
guardar("p19-dif", 35 + H.e0(35) - 65, 1)
if (DATOS / "cepal2010_ecuador.csv").exists():             # tabla de la CEPAL, que no se redistribuye con los programas (datos/LEAME.md)
    c10 = cepal2010(); l, x = c10["lx_h"], c10["x"]; n = np.diff(x)
    i = list(x).index(70); L = (l[1:] + l[:-1]) / 2 * n
    e70 = (L[i:].sum() + 1.5 * l[-1]) / l[i]; e0 = (L.sum() + 1.5 * l[-1]) / l[0]
    guardar("p20-e70", e70, 1); guardar("p20-edad", 70 + e70, 1); guardar("p20-e0", e0, 1); guardar("p20-p70", l[i] / l[0], 3)
elif __name__ == "__main__":
    print("Aviso: falta datos/cepal2010_ecuador.csv; se omiten las cifras del problema que usa esa tabla (datos/LEAME.md).")
c = 1.10; ww = np.log(c**60 + c**65) / np.log(c); guardar("p21-w", ww, 2)
guardar("p21-dem", 60 + np.log(1 + c**5) / np.log(c), 2)
mu65 = 0.5 * np.log(H.l(64) / H.l(66)); guardar("p22-inv", 1 / mu65, 1); guardar("p22-e", H.e0(65), 1)
for s, t in SEXOS.items():
    for r_ in (10, 20):
        qq = t.q_[50:].copy(); qq[:-1] *= 1 - r_ / 100
        guardar(f"p23-{r_}{s}", Tabla(65, qq).e0(65), 2)
        guardar(f"p23-g{r_}{s}", Tabla(65, qq).e0(65) - t.e0(65), 2)
for s, t in SEXOS.items():
    _, B_, c_, _ = AJ[s, "g"]
    guardar(f"p24-{s}", np.log(np.log(c_) / B_) / np.log(c_), 1); guardar(f"p24-t{s}", t.moda(65), 0)
# p17: tabla con huecos
l90, q90_, d91, l93 = 5000, 0.18, 820, 2520
l91 = l90 * (1 - q90_); l92 = l91 - d91
guardar("p17-d90", l90 * q90_, 0); guardar("p17-l91", l91, 0); guardar("p17-l92", l92, 0); guardar("p17-q91", d91 / l91, 3)
guardar("p17-d92", l92 - l93, 0); guardar("p17-q92", 1 - l93 / l92, 3); guardar("p17-3p90", l93 / l90, 3)


N.escribir()
if __name__ == "__main__":
    print("\n".join(f"{k}={v.replace('{,}', ',')}" for k, v in V.items()))

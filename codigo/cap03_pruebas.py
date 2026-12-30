"""Comprueba por una segunda vía los resultados del capítulo 3: simulación, sumas directas y optimización numérica."""
import csv
import math
from datetime import date
from fractions import Fraction as Fr

import numpy as np
import sympy as sp
from scipy.integrate import quad
from scipy.optimize import minimize, minimize_scalar

from cap03_modelos import cepal, fondo
from cap03_numeros import N
from mortalidad import abrir_cepal, iess2020

H, M = iess2020("h"), iess2020("m")
T = {"h": H, "m": M}
num = N.__getitem__
azar = np.random.default_rng(3027)


def igual(clave, valor, tol):
    assert abs(num(clave) - valor) <= tol, (clave, num(clave), valor)
    print(f"{clave:12s} libro {num(clave):>10}   segunda vía {valor:.5f}")


def mitad(dec):
    """Tolerancia que solo admite el redondeo a dec decimales."""
    return 0.5 * 10**-dec + 1e-9


# ---------------------------------------------------------------- años-persona, contando días
def dias(entra, sale, nace, y):
    """Años de observación con edad y, contados día a día."""
    d0, d1 = max(entra, date(nace.year + y, nace.month, nace.day)), min(sale, date(nace.year + y + 1, nace.month, nace.day))
    return max(0, (d1 - d0).days) / 365.25


ini, fin = date(2025, 1, 1), date(2027, 1, 1)
cuatro = [(ini, fin, date(1984, 7, 1)), (ini, date(2026, 10, 1), date(1985, 4, 1)), (date(2025, 7, 1), fin, date(1985, 1, 1)), (ini, date(2026, 7, 1), date(1985, 10, 1))]
for y in (39, 40, 41):
    igual(f"p1-E{y}", sum(dias(a, b, n, y) for a, b, n in cuatro), 0.012)
igual("p1-m41", 1 / 2.5, 1e-9)

# ---------------------------------------------------------------- fondo: verosimilitud de Poisson maximizada numéricamente
edad, E, D = fondo()
tabla = np.array([-math.log(1 - H.q(int(x))) for x in edad])
menos_l = lambda th, d, e: -(d * th - e * np.exp(th)).sum()          # th = ln(tasa)
g = (edad >= 70) & (edad <= 74)
th = minimize_scalar(menos_l, args=(D[g], E[g]), bounds=(-6, 0), method="bounded", options={"xatol": 1e-12}).x
igual("f-m70", math.exp(th), 2e-5)
h = 1e-3
curv = (menos_l(th + h, D[g], E[g]) - 2 * menos_l(th, D[g], E[g]) + menos_l(th - h, D[g], E[g])) / h**2
igual("f-lo70", math.exp(th - 1.96 / math.sqrt(curv)), 6e-5); igual("f-hi70", math.exp(th + 1.96 / math.sqrt(curv)), 6e-5)
th = minimize_scalar(menos_l, args=(D, E * tabla), bounds=(-2, 2), method="bounded", options={"xatol": 1e-12}).x
igual("f-R", math.exp(th), 6e-4)
# cobertura del intervalo de R: se repite el estudio muchas veces con la mortalidad verdadera
fallecimientos = azar.poisson(0.9 * (E * tabla).sum(), 200_000)
R = fallecimientos / (E * tabla).sum(); k = np.exp(1.96 / np.sqrt(fallecimientos))
print("El intervalo contiene el valor verdadero en el", round(100 * ((R / k < 0.9) & (R * k > 0.9)).mean(), 1), "% de los estudios simulados")
assert abs(((R / k < 0.9) & (R * k > 0.9)).mean() - 0.95) < 0.003
igual("p3-lo", 0.0025 * math.exp(-1.96 / math.sqrt(31)), 6e-6); igual("p3-hi", 0.0025 * math.exp(1.96 / math.sqrt(31)), 6e-6)
igual("p4-R", 29 / 36.1, mitad(3)); igual("p4-lo", 29 / 36.1 * math.exp(-1.96 / 29**0.5), mitad(2)); igual("p4-hi", 29 / 36.1 * math.exp(1.96 / 29**0.5), mitad(2))
m = azar.poisson(1_537, 400_000); igual("p5-D", 1_537, 0.5); assert abs((np.abs(m / 1_537 - 1) < 0.05).mean() - 0.95) < 0.002
igual("p5-E", 1_536.64 / num("p5-m"), 700); igual("p5-anios", 1_536.64 / num("p5-m") / 2_000, 0.6)

# ---------------------------------------------------------------- Kaplan-Meier con fracciones
def km(datos, t):
    """datos = (entrada, salida, suceso)."""
    S, G = Fr(1), Fr(0)
    for u in sorted({b for a, b, c in datos if c and b <= t}):
        n = sum(a < u <= b for a, b, c in datos); d = sum(c and b == u for a, b, c in datos)
        S *= Fr(n - d, n); G += Fr(d, n * (n - d))
    return S, G


micro = [(0, t, 1) for t in (5, 8, 8, 12, 15, 21, 27, 30)] + [(0, t, 0) for t in (10, 14, 18, 24, 24, 33)] + [(0, 36, 0)] * 6
assert len(micro) == 20
S, G = km(micro, 36); igual("km-S36", float(S), mitad(3)); igual("km-se36", float(S) * math.sqrt(G), mitad(3))
igual("km-lo", float(S) * (1 - 1.96 * math.sqrt(G)), mitad(2)); igual("km-hi", float(S) * (1 + 1.96 * math.sqrt(G)), mitad(2))
S24 = km(micro, 24)[0]; igual("km-S24", float(S24), mitad(3))
igual("p17-perdida", 3_000 * float(1 - S), 0.51); igual("p17-24", 3_000 * float(1 - S24), 0.51)
diez = [(0, t, c) for t, c in zip((3, 6, 9, 15, 6, 12, 12, 18, 24, 24), (1, 1, 1, 1, 0, 0, 0, 0, 0, 0))]
igual("p6-S12", float(km(diez, 12)[0]), mitad(3)); igual("p6-S24", float(km(diez, 24)[0]), mitad(3)); print("   exactos:", km(diez, 12)[0], km(diez, 24)[0])
tarde = [(0, 2, 1), (0, 5, 0), (1, 3, 1), (1, 6, 0), (2, 4, 1), (3, 6, 1), (3, 7, 0), (4, 7, 0)]
igual("r3-S", float(km(tarde, 6)[0]), mitad(3)); igual("r3-mal", float(km([(0, b, c) for _, b, c in tarde], 6)[0]), mitad(3))
# sin censura, Kaplan-Meier es la proporción y Greenwood la varianza binomial
v = azar.integers(1, 9, 12); S, G = km([(0, int(t), 1) for t in v], 5)
assert S == Fr(int((v > 5).sum()), 12) and S**2 * G == S * (1 - S) / 12
# truncamiento: con muchos negocios de vida conocida, el método correcto acierta y el otro no
vida, entra = azar.exponential(8, 40_000), azar.uniform(0, 5, 40_000)
ve = vida > entra; vi, en = np.sort(vida[ve]), np.sort(entra[ve])
r = np.searchsorted(en, vi) - np.arange(len(vi)); orden = np.arange(len(vi), 0, -1); hasta = (vi > 1) & (vi <= 6)
bien, mal = np.prod(1 - 1 / r[hasta]), np.prod(1 - 1 / orden[hasta])
print("Truncamiento simulado: verdad", round(math.exp(-5 / 8), 3), "correcto", round(bien, 3), "ignorándolo", round(mal, 3)); assert abs(bien - math.exp(-5 / 8)) < 0.02 < mal - bien

# ---------------------------------------------------------------- alisado: mínimos cuadrados con filas añadidas
def alisado(D, E, lam, z):
    n = len(D); K = np.diff(np.eye(n), n=z, axis=0)
    A = np.vstack([np.diag(np.sqrt(D)), math.sqrt(lam) * K]); b = np.concatenate([np.sqrt(D) * np.log(D / E), np.zeros(n - z)])
    Q, Rr = np.linalg.qr(A)
    return np.linalg.solve(Rr, Q.T @ b), (Q[:n] ** 2).sum()


g2, k2 = alisado(D, E, 3_000, 2); esp = E * np.exp(g2); chi = ((D - esp) ** 2 / esp).sum()
igual("al-k", k2, mitad(1)); igual("al-chi", chi, mitad(1)); igual("al-Desp", esp.sum(), 0.5); igual("al-mas", (D > esp).sum(), 0)
igual("al-rachas", len("".join("+" if a > b else "-" for a, b in zip(D, esp)).replace("+-", "+ -").replace("-+", "- +").split()), 0)
igual("al-q95", 1 - math.exp(-math.exp(g2[35])), mitad(4)); igual("al-v95", 1 - (1 - H.q(95)) ** 0.9, mitad(4))
aic = {lam: (lambda gk: ((D - E * np.exp(gk[0])) ** 2 / (E * np.exp(gk[0]))).sum() + 2 * gk[1])(alisado(D, E, lam, 3)) for lam in [10.0**j for j in range(1, 9)]}
mejor = min(aic, key=aic.get); igual("p20-lam", mejor, 0); igual("p20-aic", aic[mejor], mitad(1))
g3, k3 = alisado(D, E, mejor, 3); igual("p20-k", k3, mitad(1))
for y in (65, 75, 85, 95):
    igual(f"p20-q{y}", 1 - math.exp(-math.exp(g3[y - 60])), mitad(4))
gi, _ = alisado(D, E, 1e13, 3); par = np.polyfit(edad, gi, 2); assert np.abs(np.polyval(par, edad) - gi).max() < 1e-3    # tiende a una parábola
print("Con terceras diferencias y lambda enorme queda una parábola de curvatura", round(par[0], 6))
# lo que se conserva (demostración p:totales), con pesos cualesquiera
w, u = azar.uniform(1, 50, 30), azar.normal(size=30); K = np.diff(np.eye(30), n=2, axis=0); x = np.arange(30)
gg = np.linalg.solve(np.diag(w) + 77 * K.T @ K, w * u); assert abs((w * (gg - u)).sum()) < 1e-8 and abs((x * w * (gg - u)).sum()) < 1e-6
u = sp.Matrix([10, 16, 12, 18]); K = sp.Matrix([[1, -2, 1, 0], [0, 1, -2, 1]])
g5 = (sp.eye(4) + K.T * K).LUsolve(u); assert (K * g5).applyfunc(sp.nsimplify) == sp.Matrix([sp.Rational(-10, 11), sp.Rational(10, 11)]) and sum(g5) == 56
for j in range(4):
    igual(f"r5-g{j + 1}", float(g5[j]), mitad(2)); igual(f"r5-h{j + 1}", float(((sp.eye(4) + 100 * K.T * K).LUsolve(u))[j]), mitad(2))
obs, esp8 = [8, 13, 14, 12, 16, 22, 25, 24], [9.1, 10.6, 12.4, 14.5, 17.0, 19.8, 23.1, 26.9]
igual("p9-chi", sum((a - b) ** 2 / b for a, b in zip(obs, esp8)), mitad(2)); igual("p9-obs", sum(obs), 0); igual("p9-esp", sum(esp8), mitad(1))
v = azar.chisquare(5, 1_000_000); igual("p9-crit", np.quantile(v, 0.95), 0.05)

# ---------------------------------------------------------------- generaciones: vidas simuladas año a año
def simular(tabla, edad0, anio0, mejora, n=400_000):
    """Edad exacta al fallecer de n personas que recorren su diagonal."""
    vivos, fallecimiento = np.ones(n, bool), np.zeros(n)
    for y in range(edad0, 105):
        q = tabla.q(y) * (mejora(y, anio0 + y - edad0) if y < 104 else 1.0)
        cae = vivos & (azar.random(n) < q)
        fallecimiento[cae] = y + azar.random(cae.sum()); vivos &= ~cae
    fallecimiento[vivos] = 105
    return fallecimiento


uno = lambda y, t: 0.99 ** (t - 2016)
ritmo_soa = lambda y: 0.0135 if y <= 62 else 0.0135 - 0.0025 * (y - 62) / 18 if y <= 80 else 0.011 - 0.007 * (y - 80) / 15 if y <= 95 else 0.004 - 0.004 * (y - 95) / 20
soa = lambda y, t: (1 - ritmo_soa(y)) ** (t - 2016)
for s in "hm":
    igual(f"gen-{s}", simular(T[s], 65, 2057, uno).mean() - 65, 0.05); igual(f"esc-mp-{s}", simular(T[s], 65, 2057, soa).mean() - 65, 0.08)
    sano = lambda y, t: 9 / 9.4
    igual(f"p14-e{s}", simular(T[s], 65, 2057, sano).mean() - 65, 0.05)
igual("p14-pct", 100 * (9.4 / 9 - 1), mitad(1))
sin, con = 0.0, 0.0
for x, n in ((27, 62), (36, 78), (45, 54), (56, 26)):
    a = np.maximum(simular(M, x, 2027, lambda y, t: 1.0) - 65, 0); b = np.maximum(simular(M, x, 2027, uno) - 65, 0)
    igual(f"r8-p{x}", (a > 0).mean(), 0.003); igual(f"r8-pp{x}", (b > 0).mean(), 0.003); igual(f"r8-e{x}", b[b > 0].mean(), 0.07)
    sin, con = sin + n * a.mean(), con + n * b.mean()
igual("r8-sin", sin, 15); igual("r8-con", con, 15); igual("r8-usd", (con - sin) * 4_800 / 1e6, 0.1)
per, gen = 1.0, 1.0; ep = eg = Fr(0)
P = {(90, 0): 150, (91, 0): 180, (92, 0): 210, (91, 1): 174, (92, 2): 198}
f = lambda *k: Fr(1000 - P[k], 1000)
igual("p11-per", float(f(90, 0) + f(90, 0) * f(91, 0) + f(90, 0) * f(91, 0) * f(92, 0)), mitad(4))
igual("p11-gen", float(f(90, 0) + f(90, 0) * f(91, 1) + f(90, 0) * f(91, 1) * f(92, 2)), mitad(4))
xs, mh = cepal("h"); i = list(xs).index(70); m80, m00, m10 = mh[i, 3], mh[i, 5], mh[i, 6]
r30, r10 = 1 - math.exp(math.log(m10 / m80) / 30), 1 - math.exp(math.log(m10 / m00) / 10)
igual("p10-r30", 100 * r30, mitad(2)); igual("p10-r10", 100 * r10, mitad(2)); igual("p10-a", m10 * (m10 / m80), 6e-6); igual("p10-b", m10 * (m10 / m00) ** 3, 6e-6)

# ---------------------------------------------------------------- Lee-Carter por mínimos cuadrados alternados
def lee_carter2(m, vueltas=4000):
    L = np.log(m); a = L.mean(axis=1); Z = L - a[:, None]; k = Z.sum(axis=0)
    for _ in range(vueltas):
        b = Z @ k / (k @ k); k = Z.T @ b / (b @ b)
    k = k * b.sum(); b = b / b.sum()
    return a, b, k, 1 - ((Z - np.outer(b, k)) ** 2).sum() / (Z**2).sum()


def e65(m):
    """Esperanza a los 65 con fallecimientos uniformes en cada grupo de cinco años."""
    l, e = 1.0, 0.0
    for j in range(list(xs).index(65), len(xs) - 1):
        q = 5 * m[j] / (1 + 2.5 * m[j]); e += 5 * l * (1 - q / 2); l *= 1 - q
    return e + l / m[-1]


for s in "hm":
    _, m = cepal(s); a, b, k, v = lee_carter2(m[:-1]); d = (k[-1] - k[0]) / 6; sig = np.std(np.diff(k), ddof=1)
    igual(f"lc-var-{s}", 100 * v, mitad(1)); igual(f"lc-der-{s}", d, mitad(2)); igual(f"lc-sig-{s}", sig, mitad(2)); igual(f"lc-k0-{s}", k[0], mitad(2)); igual(f"lc-k6-{s}", k[-1], mitad(2))
    igual(f"lc-r65-{s}", 100 * (1 - math.exp(b[list(xs).index(65)] * d / 10)), mitad(1))
    m50 = m[:, -1].copy(); m50[:-1] *= np.exp(b * 4 * d); igual(f"lc-e2050-{s}", e65(m50), mitad(1))
    # margen por simulación del paseo aleatorio, con la deriva incierta
    dk = 4 * (d + azar.normal(0, sig / math.sqrt(6), 4_000)) + azar.normal(0, sig, (4_000, 4)).sum(axis=1)
    e = np.sort([e65(np.append(m[:-1, -1] * np.exp(b * z), m[-1, -1])) for z in dk]); igual(f"lc-lo2050-{s}", e[100], 0.12); igual(f"lc-hi2050-{s}", e[3_900], 0.12)
    if s == "m":
        igual("p13-der", d, mitad(2)); igual("p13-k", k[-1] + 3 * d, mitad(1)); igual("p13-de", sig * math.sqrt(3 + 9 / 6), mitad(2))
        igual("p13-lo", k[-1] + 3 * d - 1.96 * sig * math.sqrt(4.5), mitad(1)); igual("p13-hi", k[-1] + 3 * d + 1.96 * sig * math.sqrt(4.5), mitad(1))
    # la diagonal de quien cumple 65 en 2057
    edad_a = lambda y: b[np.searchsorted(xs, y, side="right") - 1] if y < 100 else 0.0
    igual(f"esc-lc-{s}", simular(T[s], 65, 2057, lambda y, t: math.exp(edad_a(y) * d * (t - 2016) / 10)).mean() - 65, 0.08)
    a, b, k, v = lee_carter2(m[:-1, 3:]); d = (k[-1] - k[0]) / 3; m50 = m[:, -1].copy(); m50[:-1] *= np.exp(b * 4 * d)
    igual(f"p21-var-{s}", 100 * v, mitad(1)); igual(f"p21-der-{s}", d, mitad(2)); igual(f"p21-e-{s}", e65(m50), mitad(1)); igual(f"p21-r-{s}", 100 * (1 - math.exp(b[list(xs).index(65)] * d / 10)), mitad(1))
# invariancia
a, b, k, _ = lee_carter2(m[:-1]); c = 3.7; base = a[:, None] + np.outer(b, k)
assert np.allclose(base, (a - c * b)[:, None] + np.outer(b, k + c)) and np.allclose(base, a[:, None] + np.outer(b / c, c * k))
# r7, con los números del enunciado
m7 = np.array([[25.0, 20, 16], [36.6, 32, 28], [54.7, 50, 45.7]]); a, b, k, v = lee_carter2(m7 / 1000)
igual("r7-bs", b[0], mitad(3)); igual("r7-ks", k[0], mitad(3)); igual("r7-var", 100 * v, 0.01); d = (k[2] - k[0]) / 2
for j in range(3):
    igual(f"r7-p{j + 1}", m7[j, 2] * math.exp(b[j] * d), 0.06); igual(f"r7-b{j + 1}", b[j], 0.0011)

# ---------------------------------------------------------------- otros problemas resueltos
v = azar.exponential(10, 1_000_000); fin5 = np.minimum(v, 5)
igual("r1-media", v[v < 5].mean(), 0.01); igual("r1-F", (v < 5).mean(), 0.002); igual("r1-exp", fin5.mean(), 0.01); assert abs((v < 5).sum() / fin5.sum() - 0.10) < 0.001
raz = azar.gamma(61, 1 / 18_200, 1_000_000) / azar.gamma(43, 1 / 21_500, 1_000_000)
igual("r2-raz", 61 / 18_200 / (43 / 21_500), mitad(2)); print("r2: percentiles simulados del cociente", np.quantile(raz, [0.025, 0.975]).round(2))
p = 18_200 / 39_700; bi = [math.comb(104, j) * p**j * (1 - p) ** (104 - j) for j in range(105)]; igual("r2-pexacta", sum(z for z in bi if z <= bi[61] * (1 + 1e-9)), mitad(3))
igual("r2-p", 2 * quad(lambda z: math.exp(-z * z / 2) / math.sqrt(2 * math.pi), num("r2-z"), 12)[0], mitad(3))
c = num("r4-c"); suma = sum(e * quad(lambda s: c ** (y + s), 0, 1)[0] for y, e in zip(edad, E)); print("r4: suma exacta por edad", round(suma, -3)); assert abs(suma / 3.3325e7 - 1) < 2e-3
igual("r4-raz", D.sum() / suma / 4.049e-5, 2e-3)
mu, cc = num("r6-mu65"), 1.0994
q0 = lambda y: 1 - math.exp(-mu * cc ** (y - 65) * (cc - 1) / math.log(cc))
def suma_anual(r):
    vivos, e = 1.0, 0.0
    for y in range(65, 140):
        q = min(1.0, q0(y) * (1 - r) ** (y - 65)); e += vivos * (1 - q / 2); vivos *= 1 - q
    return e
igual("r6-e", suma_anual(0.0), 0.03); igual("r6-e2", suma_anual(0.01), 0.07); igual("r6-dif", suma_anual(0.01) - suma_anual(0.0), 0.06)

# ---------------------------------------------------------------- otros propuestos
total = sum(b for _, b, _ in micro); igual("p16-T", total, 0); lo = lambda z: -(8 * math.log(z) - z * total)
z = minimize_scalar(lo, bounds=(1e-4, 0.2), method="bounded", options={"xatol": 1e-12}).x; igual("p16-mu", z, mitad(4)); igual("p16-S", math.exp(-36 * z), mitad(3)); igual("p16-media", 1 / z, 0.5)
igual("p16-lo", math.exp(-36 * z * math.exp(1.96 / 8**0.5)), mitad(2)); igual("p16-hi", math.exp(-36 * z * math.exp(-1.96 / 8**0.5)), mitad(2))
t, s, r, mu_ = sp.symbols("t s r mu", positive=True)
expr = sp.exp(-sp.integrate(mu_ * sp.exp(-r * s), (s, 0, t))); assert sp.simplify(expr - sp.exp(-mu_ * (1 - sp.exp(-r * t)) / r)) == 0
igual("p18-50m", float(expr.subs({mu_: 0.02, r: 0.01, t: 50})), mitad(3)); igual("p18-nunca", float(sp.limit(expr.subs({mu_: sp.Rational(1, 50), r: sp.Rational(1, 100)}), t, sp.oo)), mitad(3)); igual("p18-50", math.exp(-1), mitad(3))

# ---------------------------------------------------------------- datos: coherencia de las fuentes
with abrir_cepal("cepal_ecuador_1950_2010.csv") as fh:
    filas = list(csv.DictReader(fh))
for s in "hm":
    e = {int(r["anio"]): float(r["e"]) for r in filas if r["sexo"] == s and r["x"] == "65"}; _, m = cepal(s)
    for j, a in enumerate(sorted(e)):
        assert abs(e65(m[:, j]) - e[a]) < 0.06, (s, a)
print("Esperanzas a los 65 años de la CEPAL: reproducidas.\nTodo coincide.")

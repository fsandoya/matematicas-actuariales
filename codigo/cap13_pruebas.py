"""Comprueba por una segunda vía los resultados del capítulo 13. Aquí los datos se leen de los archivos publicados con el
módulo csv; las probabilidades de Poisson, de la binomial negativa y de la lognormal salen de scipy.stats y no de las
fórmulas del capítulo; los valores esperados limitados, de integrar numéricamente la función de supervivencia; las
probabilidades normales, de la función de error; los valores críticos de ji cuadrado, de sus fórmulas cerradas; las
simulaciones, de repetir los sorteos con las mismas semillas, sortear todas las cuantías de una vez y sumarlas por
escenario; los percentiles, de ordenar e interpolar; el triángulo, de completarlo casilla a casilla; la credibilidad, del
análisis de la varianza, y la frecuencia de un conductor según su historial, de integrar numéricamente la distribución a
posteriori. Los ejemplos, los problemas y los ejercicios se repiten con los datos impresos. No usa generales.py,
simulacion.py ni las funciones de lectura de cap13_datos.py.

Recortes del 25 de diciembre de 2026: se siguen comprobando, aunque ya no se imprimen, las claves e2-*, f1-*, s4-*,
t2026-cl-alto y r5-* y el cuadro cap13_bruta.tex (cap13_numeros.py lo explica). Las claves r2-* son ahora las del
ejercicio 13.5, y las claves rN ya no coinciden con el número impreso de los problemas resueltos."""
import csv
import math
import statistics
from collections import Counter

import numpy as np
from scipy import integrate, optimize, stats

from cap13_numeros import N
from mortalidad import RAIZ

num = N.__getitem__
dato = num                                             # el número tal como está impreso
SEMILLA, ESC, HOJA = 2027, 20_000, 1_000
NORMAL = statistics.NormalDist()
vistas = set()


def decimales(clave):
    texto = N.V[clave].replace("{,}", "")
    return len(texto.split(".")[1]) if "." in texto else 0


def igual(clave, valor, tol=None):
    """Compara con el número impreso; sin tolerancia solo se admite su redondeo."""
    tol = tol or 0.5 * 10 ** -decimales(clave) + 1e-9
    assert abs(num(clave) - valor) <= tol, (clave, num(clave), valor)
    vistas.add(clave)
    print(f"{clave:22s} libro {num(clave):>14}   segunda vía {valor:.6f}")


def impresa(clave, valor):
    """Una cuenta hecha con los datos impresos debe dar, redondeada, el resultado impreso."""
    assert abs(num(clave) - valor) <= 0.5 * 10 ** -decimales(clave) + 1e-9, ("con los datos impresos", clave, num(clave), valor)
    vistas.add(clave)


def cuadro(nombre):
    """Celdas de un cuadro generado para el libro."""
    limpia = lambda c: c.replace("$", "").replace("{,}", "").strip()
    return [[limpia(c) for c in r.strip().removesuffix("\\\\").split("&")] for r in open(RAIZ / f"numeros/{nombre}.tex", encoding="utf-8").read().strip().split("\n")]


def celda(texto, valor, tol=None):
    dec = len(texto.split(".")[1]) if "." in texto else 0
    assert abs(float(texto) - valor) <= (tol or 0.5 * 10 ** -dec + 1e-9), (texto, valor)


def leer(nombre):
    with open(RAIZ / f"datos/{nombre}", encoding="utf-8", newline="") as f:
        lector = csv.reader(f)
        cabecera = next(lector)
        return cabecera, list(lector)


# ---------------------------------------------------------------- piezas
def fi(z):
    """Función de distribución normal estándar, con la función de error."""
    return 0.5 * math.erfc(-z / math.sqrt(2))


def logn(mediana, sigma):
    return stats.lognorm(s=sigma, scale=mediana)


def limitado(h, mediana, sigma, potencia=1):
    """E[min(H, h)] o E[min(H, h)²]: integral de la función de supervivencia (por 2x en el segundo caso)."""
    ley = logn(mediana, sigma)
    f = (lambda x: ley.sf(x)) if potencia == 1 else (lambda x: 2 * x * ley.sf(x))
    cortes = [h / 1000, h / 100, h / 10, h / 3]
    return integrate.quad(f, 0, h, points=cortes, epsabs=1e-10, epsrel=1e-12, limit=400)[0]


def percentil(muestra, p):
    """Percentil p (en %) de una muestra: se ordena y se interpola entre los dos valores vecinos."""
    orden = sorted(muestra)
    pos = (len(orden) - 1) * p / 100
    k = int(math.floor(pos))
    return orden[k] + (pos - k) * (orden[min(k + 1, len(orden) - 1)] - orden[k])


def intervalo_percentil(muestra, p):
    """Intervalo del 95 % para el percentil, con los valores ordenados que ocupan los puestos m·p ± 1.96 √(m·p·(1 − p))."""
    orden, m, q = sorted(muestra), len(muestra), p / 100
    radio = NORMAL.inv_cdf(0.975) * math.sqrt(m * q * (1 - q))
    return orden[math.floor(m * q - radio) - 1], orden[min(math.ceil(m * q + radio), m) - 1]


def media_dt(muestra):
    m = math.fsum(muestra) / len(muestra)
    return m, math.sqrt(math.fsum((x - m) ** 2 for x in muestra) / (len(muestra) - 1))


def sortear_cartera(media_n, mediana, sigma, semilla, tope=None, comun=0.0):
    """Costo total por escenario: se sortean el número de siniestros de cada escenario y, de una vez, todas las cuantías."""
    g = np.random.default_rng(semilla)
    factor = g.gamma(1 / comun**2, comun**2, ESC) if comun else 1.0
    n = g.poisson(media_n * factor, ESC)
    h = mediana * np.exp(sigma * g.standard_normal(int(n.sum())))
    if tope:
        h = np.where(h > tope, tope, h)
    return np.bincount(np.repeat(np.arange(ESC), n), weights=h, minlength=ESC)


def total_compuesto(media_n, var_n, media_h, m2_h):
    """Media y desviación estándar del costo total, con el segundo momento de la cuantía."""
    return media_n * media_h, math.sqrt(media_n * m2_h + (var_n - media_n) * media_h**2)


def posterior(k, años, frecuencia, r):
    """Frecuencia esperada de un conductor con k siniestros en esos años: integral numérica sobre la gamma a priori."""
    previa = stats.gamma(r, scale=frecuencia / r)
    peso = lambda t: t**k * math.exp(-años * t) * previa.pdf(t)
    arriba = integrate.quad(lambda t: t * peso(t), 0, np.inf, epsabs=1e-13, epsrel=1e-11, limit=400)[0]
    return arriba / integrate.quad(peso, 0, np.inf, epsabs=1e-13, epsrel=1e-11, limit=400)[0]


Z99, Z995 = 2.326, 2.576                               # como se imprimen
assert round(NORMAL.inv_cdf(0.99), 3) == Z99 and round(NORMAL.inv_cdf(0.995), 3) == Z995

# ================================================================ los datos, leídos de los archivos
cab, pol_ = leer("vehiculos_polizas.csv")
N25 = [int(r[cab.index("siniestros_2025")]) for r in pol_]
N26 = [int(r[cab.index("siniestros_2026")]) for r in pol_]
cab, sin_ = leer("vehiculos_siniestros.csv")
CUAN = [float(r[cab.index("cuantia")]) for r in sin_]
POL, SIN, COSTO = len(N26), len(CUAN), math.fsum(CUAN)
assert sum(N26) == SIN and Counter(int(r[cab.index("poliza")]) for r in sin_) == Counter({i + 1: k for i, k in enumerate(N26) if k})

# ================================================================ el caso y 13.1
igual("semilla", SEMILLA); igual("esc", ESC); igual("esc-hoja", HOJA)
igual("pol", POL); igual("sin", SIN); igual("costo", COSTO)
igual("frec", SIN / POL); igual("frec100", 100 * SIN / POL); igual("sev", COSTO / SIN); igual("pura", COSTO / POL)
impresa("pura", dato("frec") * dato("sev"))
PSI, SEV, PURA = dato("frec"), dato("sev"), dato("pura")
REC, FIJOS, VARIABLES, UTILIDAD = 0.07, 30, 0.20, 0.05
igual("rec-pct", 100 * REC); igual("fijos", FIJOS); igual("var-pct", 100 * VARIABLES); igual("util-pct", 100 * UTILIDAD)
impresa("riesgo", PURA * (1 + REC)); impresa("riesgo-fijos", dato("riesgo") + FIJOS); igual("divisor", 1 - VARIABLES - UTILIDAD)
impresa("bruta", dato("riesgo-fijos") / dato("divisor"))
# la prima bruta es la que, repartida, deja exactamente lo que cada parte pide: se busca la raíz
igual("bruta", optimize.brentq(lambda g: g - (COSTO / POL * (1 + REC) + FIJOS + (VARIABLES + UTILIDAD) * g), 0, 5_000), tol=0.011)
B = dato("bruta")
impresa("b-rec", dato("riesgo") - PURA); impresa("b-var", VARIABLES * B); impresa("b-util", UTILIDAD * B)
igual("sin-esp-pct", 100 * PURA / B)
# la frase que sustituye al cuadro de la prima bruta: centavos de cada dólar de prima, calculados con las cifras impresas
impresa("b-rec-pct", 100 * dato("b-rec") / B); impresa("b-fijos-pct", 100 * FIJOS / B); igual("b-resto-pct", 100 * (VARIABLES + UTILIDAD))
assert abs(dato("sin-esp-pct") + dato("b-rec-pct") + dato("b-fijos-pct") + dato("b-resto-pct") - 100) < 0.05
partes = [PURA, dato("b-rec"), FIJOS, dato("b-var"), dato("b-util")]
assert abs(sum(partes) - B) < 0.011
for fila, v in zip(cuadro("cap13_bruta"), partes):
    celda(fila[1], v); celda(fila[2], 100 * v / B)
assert abs(sum(float(f[2]) for f in cuadro("cap13_bruta")) - 100) < 0.11
# lo que pasó en 2026
igual("prima26", 380); igual("primas26", 380 * POL); igual("gastos26", sum(0.20 * 380 + 30 for _ in range(POL)))
igual("sini26-pct", 100 * COSTO / (380 * POL)); igual("gast26-pct", 100 * (0.20 * 380 + 30) / 380)
impresa("comb26-pct", dato("sini26-pct") + dato("gast26-pct")); igual("result26", sum(380 - (0.20 * 380 + 30) for _ in range(POL)) - COSTO)
assert abs(dato("result26") - dato("primas26") * (1 - dato("comb26-pct") / 100)) < 0.0006 * dato("primas26")
# ejercicios de la sección 13.1
meses = 1_200 * 12 + 300 * 6 + 200 * 3                 # la exposición, contada en meses de póliza
igual("e1-expo", meses / 12); igual("e1-frec", 224 / (meses / 12)); igual("e1-sev", 336_000 / 224); igual("e1-pura", 12 * 336_000 / meses)
impresa("e1-pura", dato("e1-frec") * dato("e1-sev")); igual("e1-pol", 1_200 + 300 + 200); igual("e1-frec-mal", 224 / 1_700)
igual("e2-bruta", optimize.brentq(lambda g: g - (180 * 1.10 + 25 + 0.26 * g), 0, 5_000)); igual("e2-sin-pct", 100 * 180 / dato("e2-bruta"))
igual("e3-cambio-pct", 100 * (0.90 * 1.08 - 1)); igual("e3-baja-pct", 100 * (1 - 0.90 * 1.08)); impresa("e3-pura", PURA * (1 + dato("e3-cambio-pct") / 100))
igual("e3-pura", COSTO / POL * 0.90 * 1.08)

# ================================================================ 13.2 la frecuencia
cuenta = Counter(N26)
n_, s1, s2 = POL, sum(k * c for k, c in cuenta.items()), sum(k * k * c for k, c in cuenta.items())
igual("var", (s2 - s1**2 / n_) / (n_ - 1))
VAR = dato("var")
impresa("r", PSI**2 / (VAR - PSI))
igual("r", optimize.brentq(lambda r: PSI + PSI**2 / r - VAR, 0.1, 50), tol=1e-4)            # la r que reproduce la varianza
R = dato("r")
impresa("var-dif", VAR - PSI); impresa("frec2", PSI**2); impresa("var-sobre-pct", 100 * (VAR / PSI - 1)); impresa("cv-propia-pct", 100 / math.sqrt(R))
igual("cv-propia-pct", 100 * stats.gamma(R, scale=1 / R).std())                              # la gamma de media 1 que reparte las frecuencias
pois, bneg = stats.poisson(PSI), stats.nbinom(R, R / (R + PSI))
assert abs(bneg.mean() - PSI) < 1e-12 and abs(bneg.var() - (PSI + PSI**2 / R)) < 1e-12 and abs(bneg.var() - VAR) < 1e-5
OBS = [cuenta[0], cuenta[1], cuenta[2], sum(c for k, c in cuenta.items() if k >= 3)]
E_P = [POL * pois.pmf(k) for k in range(3)] + [POL * pois.sf(2)]
E_B = [POL * bneg.pmf(k) for k in range(3)] + [POL * bneg.sf(2)]
for k in range(4):
    igual(f"obs-{k}", OBS[k]); igual(f"pois-{k}", E_P[k]); igual(f"bneg-{k}", E_B[k])
igual("obs-3solo", cuenta[3]); igual("obs-4", cuenta[4]); assert max(cuenta) == 4 and sum(OBS) == POL
igual("ji-pois", stats.chisquare(OBS, E_P).statistic); igual("ji-bneg", stats.chisquare(OBS, E_B).statistic)
igual("ji-crit2", -2 * math.log(0.05)); igual("ji-crit1", NORMAL.inv_cdf(0.975) ** 2)        # con 2 grados de libertad es una exponencial; con 1, una normal al cuadrado
for fila, k in zip(cuadro("cap13_frecuencia"), range(4)):
    celda(fila[1], OBS[k]); celda(fila[2], E_P[k]); celda(fila[3], E_B[k])
igual("p0-pois", pois.pmf(0)); igual("p1-pois", pois.pmf(1)); igual("p0-bneg", bneg.pmf(0)); igual("p1-bneg", bneg.pmf(1)); igual("bneg-base", 1 - PSI / (R + PSI)); igual("bneg-paso", 1 - R / (R + PSI))
assert abs(dato("bneg-base") ** R - dato("p0-bneg")) < 2e-5 and abs(dato("p0-bneg") * R * dato("bneg-paso") - dato("p1-bneg")) < 2e-5
igual("dos-obs", OBS[2] + OBS[3]); igual("dos-obs-pct", 100 * (OBS[2] + OBS[3]) / POL); igual("dos-pois-pct", 100 * pois.sf(1)); igual("dos-bneg-pct", 100 * bneg.sf(1))
# ejercicios de la sección 13.2
p10 = stats.poisson(0.10)
igual("f1-p0", p10.pmf(0)); igual("f1-p1", p10.pmf(1)); igual("f1-p2", p10.sf(1)); igual("f1-n0", 5_000 * p10.pmf(0)); igual("f1-n1", 5_000 * p10.pmf(1)); igual("f1-n2", 5_000 * p10.sf(1))
mezcla = [0.20 * stats.poisson.pmf(k, 0.25) + 0.80 * stats.poisson.pmf(k, 0.125) for k in range(60)]        # la ley de la mezcla, término a término
mm = sum(k * p for k, p in enumerate(mezcla)); vm = sum(k * k * p for k, p in enumerate(mezcla)) - mm**2
igual("f2-media", mm); igual("f2-var", vm); igual("f2-p0", mezcla[0]); igual("f2-p0-pois", stats.poisson.pmf(0, mm))
igual("f2-var-propia", vm - mm); igual("f2-r", mm**2 / (vm - mm)); igual("f2-cv-pct", 100 * math.sqrt(0.20 * 0.25**2 + 0.80 * 0.125**2 - 0.15**2) / 0.15)
p6 = stats.poisson(40 * 0.15)
igual("f3-media", p6.mean()); igual("f3-p0-pct", 100 * p6.pmf(0)); igual("f3-p3-pct", 100 * p6.cdf(3)); igual("f3-p10-pct", 100 * p6.sf(10))

# ================================================================ 13.3 la severidad
igual("h-dt", statistics.stdev(CUAN)); igual("h-mediana", statistics.median(CUAN)); igual("h-max", max(CUAN)); igual("h-min", min(CUAN))
impresa("h-cv", dato("h-dt") / SEV)
ORD = sorted(CUAN)
bordes = [0, 500, 1_000, 2_000, 5_000, 10_000, math.inf]
for i, fila in enumerate(cuadro("cap13_bandas")):
    grupo = [x for x in ORD if bordes[i] < x <= bordes[i + 1]]
    igual(f"banda{i}-n", len(grupo)); igual(f"banda{i}-pct", 100 * len(grupo) / SIN); igual(f"banda{i}-costo-pct", 100 * sum(grupo) / COSTO)
    celda(fila[1], len(grupo)); celda(fila[2], 100 * len(grupo) / SIN); celda(fila[3], sum(grupo)); celda(fila[4], 100 * sum(grupo) / COSTO)
caros = [x for x in ORD if x > 5_000]
igual("caros-n", len(caros)); igual("caros-pct", 100 * len(caros) / SIN); igual("caros-costo-pct", 100 * sum(caros) / COSTO)
impresa("caros-n", dato("banda4-n") + dato("banda5-n"))
igual("mediana", statistics.geometric_mean(CUAN)); igual("log-media", math.log(statistics.geometric_mean(CUAN))); igual("sigma", statistics.stdev(math.log(x) for x in CUAN))
MED, SIG = dato("mediana"), dato("sigma")
LEY = logn(MED, SIG)
igual("m-media", LEY.mean()); igual("m-dt", LEY.std()); igual("m-cv", LEY.std() / LEY.mean()); igual("m-factor", LEY.mean() / MED)
impresa("m-media", MED * dato("m-factor"))
EH, DH = dato("m-media"), dato("m-dt")
igual("cola-z", NORMAL.inv_cdf(LEY.cdf(10_000))); igual("cola-obs-n", sum(x > 10_000 for x in CUAN)); igual("cola-obs-pct", 100 * sum(x > 10_000 for x in CUAN) / SIN)
igual("cola-logn-pct", 100 * LEY.sf(10_000)); igual("cola-exp-pct", 100 * stats.expon(scale=SEV).sf(10_000))
tabla_d = cuadro("cap13_deducible")
celda(tabla_d[0][1], 100); celda(tabla_d[0][2], SEV); celda(tabla_d[0][3], PURA); celda(tabla_d[0][5], EH)
for fila, d in zip(tabla_d[1:], (250, 500, 1_000)):
    menores = [x for x in CUAN if x <= d]
    lim = (sum(menores) + d * (SIN - len(menores))) / SIN                                    # los pequeños enteros y d por cada uno de los demás
    igual(f"d{d}-n", SIN - len(menores)); igual(f"d{d}-menos", len(menores)); igual(f"d{d}-pagan-pct", 100 * (1 - len(menores) / SIN))
    igual(f"d{d}-lim", lim); impresa(f"d{d}-costo", SEV - dato(f"d{d}-lim")); igual(f"d{d}-costo", sum(x - d for x in CUAN if x > d) / SIN, tol=0.011)
    impresa(f"d{d}-pura", PSI * dato(f"d{d}-costo")); igual(f"d{d}-pura", sum(x - d for x in CUAN if x > d) / POL, tol=0.011)
    impresa(f"d{d}-baja-pct", 100 * dato(f"d{d}-lim") / SEV)
    igual(f"d{d}-lim-m", limitado(d, MED, SIG)); impresa(f"d{d}-costo-m", EH - dato(f"d{d}-lim-m")); igual(f"d{d}-supera-m-pct", 100 * LEY.sf(d))
    igual(f"d{d}-costo-m", integrate.quad(LEY.sf, d, np.inf, epsabs=1e-9, limit=400)[0], tol=0.011)        # lo que pasa del deducible
    celda(fila[1], dato(f"d{d}-pagan-pct")); celda(fila[2], dato(f"d{d}-costo")); celda(fila[3], dato(f"d{d}-pura")); celda(fila[4], dato(f"d{d}-baja-pct")); celda(fila[5], dato(f"d{d}-costo-m"))
igual("d500-z", math.log(500 / MED) / SIG); impresa("d500-z1", dato("d500-z") - SIG); igual("d500-phi1", fi(dato("d500-z1"))); igual("d500-sf", 1 - fi(dato("d500-z")))
impresa("d500-lim-m", EH * dato("d500-phi1") + 500 * dato("d500-sf"))                         # la cuenta que muestra el ejemplo
lim10 = sum(min(x, 10_000) for x in CUAN) / SIN
igual("l10-lim", lim10); impresa("l10-exceso", SEV - dato("l10-lim")); igual("l10-exceso", sum(x - 10_000 for x in CUAN if x > 10_000) / SIN, tol=0.011)
impresa("l10-pct", 100 * dato("l10-exceso") / SEV)
igual("l10-lim-m", limitado(10_000, MED, SIG)); impresa("l10-exceso-m", EH - dato("l10-lim-m")); impresa("l10-pct-m", 100 * dato("l10-exceso-m") / EH)
# ejercicios de la sección 13.3
la = logn(800, 1.2)
igual("s1-media", la.mean()); igual("s1-dt", la.std()); igual("s1-sup-pct", 100 * la.sf(5_000)); igual("s1-inf-pct", 100 * la.cdf(200))
sb, mb = optimize.fsolve(lambda v: [logn(v[1], v[0]).mean() - 2_400, logn(v[1], v[0]).std() - 3_600], [1.0, 1_000.0], xtol=1e-12)        # los dos parámetros, resolviendo las dos ecuaciones
igual("s2-sigma", sb); igual("s2-mediana", mb)
DIEZ = [120, 340, 480, 650, 900, 1_250, 1_800, 2_600, 4_300, 9_560]
igual("s3-total", sum(DIEZ)); igual("s3-ded-total", sum(x - 500 for x in DIEZ if x > 500)); igual("s3-ded-n", sum(x > 500 for x in DIEZ))
impresa("s3-ded-baja-pct", 100 * (1 - dato("s3-ded-total") / dato("s3-total")))
igual("s3-lim-total", sum(DIEZ) - sum(x - 5_000 for x in DIEZ if x > 5_000)); impresa("s3-lim-baja-pct", 100 * (1 - dato("s3-lim-total") / dato("s3-total")))
igual("s3-capa-total", sum(min(max(x - 500, 0), 4_500) for x in DIEZ))
impresa("s4-capa", dato("l10-lim") - dato("d500-lim")); igual("s4-capa", sum(min(max(x - 500, 0), 9_500) for x in CUAN) / SIN, tol=0.011)
impresa("s4-pura", PSI * dato("s4-capa"))

# ================================================================ 13.4 el costo total de una cartera
M2 = EH**2 + DH**2                                                                            # segundo momento de la cuantía, con los datos impresos
igual("eh2", LEY.moment(2), tol=60); impresa("eh2", M2); igual("m-ratio", math.exp(SIG**2), tol=1e-4); impresa("m-ratio", dato("eh2") / EH**2)
g = np.random.default_rng(SEMILLA)                                                            # la flota: los mismos sorteos que lleva la hoja de Excel
U, ZN = g.random(ESC), g.standard_normal((ESC, 40))
NF = stats.poisson.ppf(U, 100 * PSI).astype(int)
assert NF.max() <= 40
FLOTA = [math.fsum(MED * math.exp(SIG * z) for z in ZN[i, :k]) for i, k in enumerate(NF)]
SIM = {"flota": FLOTA, "peq": sortear_cartera(2_000 * PSI, MED, SIG, SEMILLA + 1).tolist(), "caso": sortear_cartera(20_000 * PSI, MED, SIG, SEMILLA + 2).tolist()}
t_cart, t_perc = cuadro("cap13_carteras"), cuadro("cap13_percentiles")
for fila, fila2, (c, n) in zip(t_cart, t_perc, (("flota", 100), ("peq", 2_000), ("caso", 20_000))):
    igual(f"c-{c}-n", n); igual(f"c-{c}-eq", sum(PSI for _ in range(n)))
    EQ = dato(f"c-{c}-eq")
    impresa(f"c-{c}-ez", EQ * EH); impresa(f"c-{c}-dz", math.sqrt(EQ * dato("eh2")))
    ez, dz = total_compuesto(EQ, EQ, LEY.mean(), LEY.moment(2))                               # con los momentos exactos de la lognormal
    igual(f"c-{c}-ez", ez, tol=0.5 + 2e-5 * ez); igual(f"c-{c}-dz", dz, tol=0.5 + 2e-5 * dz); igual(f"c-{c}-cv", 100 * math.sqrt(math.exp(SIG**2) / EQ), tol=0.006)
    EZ, DZ, CV = dato(f"c-{c}-ez"), dato(f"c-{c}-dz"), dato(f"c-{c}-cv")
    impresa(f"c-{c}-cv", 100 * DZ / EZ); impresa(f"c-{c}-rec", Z99 * CV); impresa(f"c-{c}-n995", EZ + Z995 * DZ)
    igual(f"c-{c}-vq", n * VAR, tol=0.6 if c == "caso" else 0.06)                             # la varianza observada por póliza, por el número de pólizas
    vq = n * bneg.var()
    igual(f"c-{c}-cv-bn", 100 * total_compuesto(EQ, vq, EH, M2)[1] / (EQ * EH))
    total = SIM[c]
    m, s = media_dt(total)
    p995, (bajo, alto) = percentil(total, 99.5), intervalo_percentil(total, 99.5)
    igual(f"c-{c}-s-media", m); igual(f"c-{c}-s-dt", s); igual(f"c-{c}-s995", p995); igual(f"c-{c}-s995-bajo", bajo); igual(f"c-{c}-s995-alto", alto)
    assert bajo < p995 < alto and abs(m / EZ - 1) < 3 * DZ / EZ / math.sqrt(ESC) and abs(s / DZ - 1) < 0.05
    impresa(f"c-{c}-s995-dif", 100 * (dato(f"c-{c}-s995") / dato(f"c-{c}-n995") - 1))
    igual(f"c-{c}-supera", 100 * sum(x > EZ * (1 + dato(f"c-{c}-rec") / 100) for x in total) / ESC)
    impresa(f"c-{c}-capital", dato(f"c-{c}-s995") - EZ); impresa(f"c-{c}-capital-pct", 100 * dato(f"c-{c}-capital") / EZ)
    igual(f"c-{c}-s99", percentil(total, 99)); impresa(f"c-{c}-rec-sim", 100 * (dato(f"c-{c}-s99") / EZ - 1))
    for texto, clave in zip(fila, ("n", "eq", "ez", "dz", "cv", "rec")):
        celda(texto, dato(f"c-{c}-{clave}"))
    for texto, clave in zip(fila2, ("n", "n995", "s995", "s995-dif", "supera", "capital-pct")):
        celda(texto, dato(f"c-{c}-{clave}"))
impresa("flota-prima", 100 * B)
TH = FLOTA[:HOJA]                                                                             # los escenarios de la hoja
igual("hoja-media", math.fsum(TH) / HOJA); igual("hoja-dt", media_dt(TH)[1]); igual("hoja-p95", percentil(TH, 95)); igual("hoja-p99", percentil(TH, 99)); igual("hoja-supera-pct", 100 * sum(x > dato("flota-prima") for x in TH) / HOJA)
igual("esc1-u", U[0]); igual("esc1-n", NF[0]); igual("esc1-total", FLOTA[0]); igual("esc1-z1", ZN[0, 0]); igual("esc1-h1", MED * math.exp(SIG * ZN[0, 0]))
acum = np.cumsum(stats.poisson.pmf(range(41), dato("c-flota-eq")))
igual("esc1-n-antes", NF[0] - 1); igual("esc1-F-antes", acum[NF[0] - 1]); igual("esc1-F", acum[NF[0]])
assert dato("esc1-F-antes") < dato("esc1-u") <= dato("esc1-F") and int(np.searchsorted(acum, U[0])) == NF[0]
impresa("esc1-parte-pct", 100 * dato("esc1-total") / dato("c-flota-ez"))
# factor común del 10 %
igual("comun-pct", 10)
for c, n in (("caso", 20_000), ("diez", 200_000)):
    EQ = n * PSI
    igual(f"comun-{c}-cv", 100 * total_compuesto(EQ, EQ + 0.10**2 * EQ**2, EH, M2)[1] / (EQ * EH))        # número de siniestros con varianza mayor
    igual(f"comun-{c}-sin", 100 * total_compuesto(EQ, EQ, EH, M2)[1] / (EQ * EH))
    assert abs(dato(f"comun-{c}-cv") - math.hypot(dato(f"comun-{c}-sin"), 10)) < 0.006
impresa("comun-caso-sin", dato("c-caso-cv"))
tc = sortear_cartera(dato("c-caso-eq"), MED, SIG, SEMILLA + 3, comun=0.10).tolist()
m, s = media_dt(tc)
igual("comun-s-cv", 100 * s / m); igual("comun-s995", percentil(tc, 99.5)); impresa("comun-capital-pct", 100 * (dato("comun-s995") / dato("c-caso-ez") - 1))
# reaseguro de exceso de pérdida con retención de $5,000
l1, l2 = limitado(5_000, MED, SIG), limitado(5_000, MED, SIG, 2)
igual("ret-media", l1); igual("ret-m2", l2); igual("ret-dt", math.sqrt(l2 - l1**2))
impresa("ret-cedido", EH - dato("ret-media")); igual("ret-cedido", integrate.quad(LEY.sf, 5_000, np.inf, epsabs=1e-9, limit=400)[0], tol=0.011)
impresa("ret-cedido-pct", 100 * dato("ret-cedido") / EH); impresa("ret-retiene-pct", 100 - dato("ret-cedido-pct"))
EQ = dato("c-peq-eq")
igual("ret-supera-pct", 100 * LEY.sf(5_000)); igual("ret-n", EQ * LEY.sf(5_000))
impresa("ret-ez", EQ * dato("ret-media")); impresa("ret-dz", math.sqrt(EQ * dato("ret-m2"))); impresa("ret-cv", 100 * dato("ret-dz") / dato("ret-ez"))
impresa("ret-ced-total", EQ * dato("ret-cedido")); igual("reas-rec-pct", 25); impresa("reas-prima", dato("ret-ced-total") * 1.25)
tr = sortear_cartera(EQ, MED, SIG, SEMILLA + 1, tope=5_000).tolist()                          # los mismos escenarios de la cartera de 2,000 pólizas
assert all(a <= b + 1e-6 for a, b in zip(tr, SIM["peq"])) and abs(media_dt(tr)[0] / dato("ret-ez") - 1) < 0.003
impresa("ret-n995", dato("ret-ez") + Z995 * dato("ret-dz")); igual("ret-s995", percentil(tr, 99.5)); impresa("ret-capital", dato("ret-s995") - dato("ret-ez"))
impresa("ret-capital-baja-pct", 100 * (1 - dato("ret-capital") / dato("c-peq-capital")))
# ejercicios de la sección 13.4
ez, dz = total_compuesto(500, 500, 2_000, 2_000**2 + 3_000**2)
igual("k1-ez", ez); igual("k1-dz", dz); igual("k1-cv", 100 * dz / ez); impresa("k1-p99", dato("k1-ez") + Z99 * dato("k1-dz")); impresa("k1-rec", Z99 * dato("k1-cv"))
impresa("k2-cv", 5 / Z99); impresa("k2-sin", (1 + dato("m-cv") ** 2) * (Z99 / 0.05) ** 2); impresa("k2-pol", round(dato("k2-sin") / PSI, -2))
assert abs(Z99 * 100 * math.sqrt((1 + dato("m-cv") ** 2) / dato("k2-sin")) - 5) < 0.001      # con esos siniestros el recargo es el 5 %
p2 = stats.poisson(2)
for k in range(5):
    igual(f"k3-F{k}", p2.cdf(k))
assert int(p2.ppf(0.83)) == 3 and dato("k3-F2") < 0.83 <= dato("k3-F3")
for k, z in enumerate((0.52, -1.10, 1.75), 1):
    igual(f"k3-h{k}", logn(1_000, 1).ppf(fi(z)))                                              # la cuantía que deja por debajo la misma probabilidad que z
impresa("k3-total", sum(dato(f"k3-h{k}") for k in (1, 2, 3))); igual("k3-esperado", 2 * logn(1_000, 1).mean())
impresa("k4-cv", math.hypot(dato("k1-cv"), 8)); impresa("k4-cv10", math.hypot(dato("k1-cv") / math.sqrt(10), 8))

# ================================================================ 13.5 reservas de siniestros
cab, tri_ = leer("triangulo_rc.csv")
col = lambda r, nombre: r[cab.index(nombre)]
AÑOS = sorted({int(col(r, "ocurrencia")) for r in tri_})
T = len(AÑOS)
PRIMA = {int(col(r, "ocurrencia")): float(col(r, "prima")) for r in tri_}
PAGO = {(int(col(r, "ocurrencia")), int(col(r, "desarrollo"))): float(col(r, "pago")) for r in tri_}
SABIDO = {(int(col(r, "ocurrencia")), int(col(r, "desarrollo"))): col(r, "conocido") == "si" for r in tri_}
assert all(SABIDO[a, j] == (a + j <= 2027) for a, j in SABIDO) and len(PAGO) == T * T
C = {(a, j): sum(PAGO[a, k] for k in range(1, j + 1)) for a in AÑOS for j in range(1, T + 1)}        # pagos acumulados; los futuros son la verdad que el capítulo no usa
igual("tri-sin-pct", 65)
fd_exacto = []
for j in range(1, T):
    filas_ = [a for a in AÑOS if SABIDO[a, j + 1]]
    igual(f"fd-{j}-num", sum(C[a, j + 1] for a in filas_)); igual(f"fd-{j}-den", sum(C[a, j] for a in filas_))
    impresa(f"fd-{j}", dato(f"fd-{j}-num") / dato(f"fd-{j}-den"))
    fd_exacto.append(sum(C[a, j] * (C[a, j + 1] / C[a, j]) for a in filas_) / sum(C[a, j] for a in filas_))        # promedio ponderado de los factores de cada año
    igual(f"fd-{j}", fd_exacto[-1])
FD = [dato(f"fd-{j}") for j in range(1, T)]
for j in range(1, T + 1):
    impresa(f"fa-{j}", math.prod(FD[j - 1:])); igual(f"fa-{j}", math.prod(fd_exacto[j - 1:]), tol=1e-3)        # los factores impresos llevan cuatro decimales
FA = [dato(f"fa-{j}") for j in range(1, T + 1)]
patron = [1 / FA[0]] + [1 / FA[j] - 1 / FA[j - 1] for j in range(1, T)]                       # parte del costo final que se paga en cada año de desarrollo
assert abs(sum(patron) - 1) < 1e-12 and all(p > 0 for p in patron)
t_tri, t_fd, t_res = cuadro("cap13_triangulo"), cuadro("cap13_fd"), cuadro("cap13_reservas")
for j in range(T):
    celda(t_fd[1][j + 1], FA[j])
    if j < T - 1:
        celda(t_fd[0][j + 1], FD[j])
assert t_fd[0][T] == "" and t_fd[1][0] == "Factor acumulado"
for i, a in enumerate(AÑOS):
    j0 = T - i                                                                                # último año de desarrollo conocido
    igual(f"t{a}-prima", PRIMA[a]); igual(f"t{a}-pagado", C[a, j0])
    impresa(f"t{a}-final", dato(f"t{a}-pagado") * FA[j0 - 1]); impresa(f"t{a}-cl", dato(f"t{a}-final") - dato(f"t{a}-pagado"))
    casilla = C[a, j0]
    for j in range(j0, T):                                                                    # se completa la fila casilla a casilla, con los factores sin redondear
        casilla *= fd_exacto[j - 1]
    igual(f"t{a}-final", casilla, tol=1.0); igual(f"t{a}-cl", casilla - C[a, j0], tol=1.0)
    igual(f"t{a}-apriori", 0.65 * PRIMA[a]); impresa(f"t{a}-bf", dato(f"t{a}-apriori") * (1 - 1 / FA[j0 - 1]))
    igual(f"t{a}-bf", dato(f"t{a}-apriori") * sum(patron[j0:]))                               # lo esperado de antemano para los años de desarrollo que faltan
    igual(f"t{a}-verdad", sum(PAGO[a, j] for j in range(1, T + 1) if not SABIDO[a, j])); igual(f"t{a}-pct-pagado", 100 * sum(patron[:j0]))
    # Bornhuetter-Ferguson como mezcla: el costo final es el de chain ladder con peso 1/FA y el esperado de antemano con el resto
    assert abs(C[a, j0] + dato(f"t{a}-bf") - (dato(f"t{a}-final") / FA[j0 - 1] + dato(f"t{a}-apriori") * (1 - 1 / FA[j0 - 1]))) <= 1.0
    for j in range(1, T + 1):
        if SABIDO[a, j]:
            igual(f"tri-{a}-{j}", C[a, j]); celda(t_tri[i][j], C[a, j])
        else:
            assert t_tri[i][j] == "" and f"tri-{a}-{j}" not in N.V
    assert t_res[i][0] == str(a)
    for texto, clave in zip(t_res[i][1:], ("pagado", None, "final", "cl", "apriori", "bf", "verdad")):
        celda(texto, FA[j0 - 1] if clave is None else dato(f"t{a}-{clave}"))
for clave, parte in (("res-cl", "cl"), ("res-bf", "bf"), ("res-verdad", "verdad"), ("tri-pagado", "pagado"), ("tri-final", "final"), ("tri-apriori", "apriori")):
    impresa(clave, sum(dato(f"t{a}-{parte}") for a in AÑOS))
igual("res-verdad", sum(v for k, v in PAGO.items() if not SABIDO[k])); igual("tri-pagado", sum(v for k, v in PAGO.items() if SABIDO[k]))
impresa("res-cl", dato("tri-final") - dato("tri-pagado"))
impresa("res-cl-error-pct", 100 * (1 - dato("res-cl") / dato("res-verdad"))); impresa("res-bf-error-pct", 100 * (1 - dato("res-bf") / dato("res-verdad")))
ind = [C[a, 2] / C[a, 1] for a in AÑOS[:-1]]
for a, v in zip(AÑOS, ind):
    igual(f"ind-{a}", v)
igual("ind-min", min(ind)); igual("ind-max", max(ind)); assert dato("ind-min") < dato("fd-1") < dato("ind-max")
impresa("t2026-esperado1", dato("t2026-apriori") / FA[0]); igual("t2026-esperado1", dato("t2026-apriori") * patron[0])
impresa("t2026-por-mil", 1_000 * (FA[0] - 1)); impresa("fa-1-menos", FA[0] - 1); impresa("t2026-cl-alto", dato("t2026-esperado1") * dato("fa-1-menos"))
impresa("t2026-zeta", 1 / FA[0]); impresa("t2026-uno-menos", 1 - dato("t2026-zeta"))
impresa("t2026-mezcla", dato("t2026-zeta") * dato("t2026-final") + dato("t2026-uno-menos") * dato("t2026-apriori"))
assert abs(dato("t2026-mezcla") - (dato("t2026-pagado") + dato("t2026-bf"))) <= 1                  # la mezcla es el costo final de Bornhuetter-Ferguson
assert abs(dato("t2026-cl-alto") - dato("t2026-bf")) <= 2                                           # si 2026 hubiera empezado como se esperaba, los dos métodos coincidirían
# pagos previstos por año de calendario, con los factores impresos
por_año = Counter()
for i, a in enumerate(AÑOS):
    casilla = C[a, T - i]
    for j in range(T - i + 1, T + 1):
        nueva = casilla * FD[j - 2]
        por_año[a + j - 1] += nueva - casilla
        casilla = nueva
assert sorted(por_año) == list(range(2027, 2032))
for año in range(2027, 2032):
    igual(f"flujo-{año}", por_año[año])
FLUJOS = [dato(f"flujo-{año}") for año in range(2027, 2032)]
impresa("flujo-total", sum(FLUJOS)); assert abs(dato("flujo-total") - dato("res-cl")) <= 3 and all(a > b for a, b in zip(FLUJOS, FLUJOS[1:]))
v = 1 / 1.04
impresa("res-descontada", math.sqrt(1.04) * sum(f * v**k for k, f in enumerate(FLUJOS, 1)))    # cada pago, a mitad de su año
impresa("res-descuento-pct", 100 * (1 - dato("res-descontada") / dato("flujo-total"))); impresa("res-plazo", sum((k - 0.5) * f for k, f in enumerate(FLUJOS, 1)) / dato("flujo-total"))
impresa("res-retraso", dato("res-descontada") * v)
assert abs(dato("res-descontada") - dato("flujo-total") * v ** dato("res-plazo")) < 0.002 * dato("flujo-total")        # descontar todo al plazo medio da casi lo mismo
# ejercicios de la sección 13.5: triángulo de 3 × 3
igual("q1-fd1", (150 + 186) / (100 + 120)); igual("q1-fd2", 165 / 150); impresa("q1-fa1", dato("q1-fd1") * dato("q1-fd2")); igual("q1-fa1", 336 / 220 * 165 / 150)
impresa("q1-final2", 186 * dato("q1-fd2")); impresa("q1-final3", 130 * dato("q1-fa1")); igual("q1-final3", 130 * 336 / 220 * 165 / 150)
impresa("q1-res2", dato("q1-final2") - 186); impresa("q1-res3", dato("q1-final3") - 130); impresa("q1-res", dato("q1-res2") + dato("q1-res3"))
igual("q2-ap2", 0.60 * 320); igual("q2-ap3", 0.60 * 340)
impresa("q2-bf2", dato("q2-ap2") * (1 - 1 / dato("q1-fd2"))); impresa("q2-bf3", dato("q2-ap3") * (1 - 1 / dato("q1-fa1"))); impresa("q2-bf", dato("q2-bf2") + dato("q2-bf3"))
igual("q2-bf2", 192 - 192 * 150 / 165); igual("q2-bf3", 204 - 204 * (220 / 336) * (150 / 165)); impresa("q2-esperado1", dato("q2-ap3") / dato("q1-fa1"))

# ================================================================ 13.6 credibilidad
cab, fl_ = leer("flotas.csv")
AÑOS_F = sorted({int(col(r, "año")) for r in fl_})
K, TF = max(int(col(r, "flota")) for r in fl_), len(AÑOS_F)
X = {(int(col(r, "flota")), int(col(r, "año"))): float(col(r, "costo_por_vehiculo")) for r in fl_}
NSIN = Counter()
for r in fl_:
    NSIN[int(col(r, "flota"))] += int(col(r, "siniestros"))
assert K == 8 and TF == 5 and all(col(r, "vehiculos") == "100" for r in fl_)
medias = {i: math.fsum(X[i, t] for t in AÑOS_F) / TF for i in range(1, K + 1)}
general = math.fsum(X.values()) / (K * TF)
cm_dentro = math.fsum((X[i, t] - medias[i]) ** 2 for i, t in X) / (K * (TF - 1))             # cuadrado medio dentro de las flotas
cm_entre = TF * math.fsum((m - general) ** 2 for m in medias.values()) / (K - 1)             # cuadrado medio entre flotas
igual("fl-total", general); igual("fl-dentro", cm_dentro); igual("fl-var-medias", cm_entre / TF)
impresa("fl-dentro-n", dato("fl-dentro") / TF); impresa("fl-entre", dato("fl-var-medias") - dato("fl-dentro-n")); igual("fl-entre", (cm_entre - cm_dentro) / TF, tol=0.11)
impresa("fl-razon", dato("fl-dentro") / dato("fl-entre")); impresa("fl-zeta", TF / (TF + dato("fl-razon"))); igual("fl-zeta", 1 - cm_dentro / cm_entre, tol=2e-4)
ZETA = dato("fl-zeta")
impresa("fl-resto", 1 - ZETA)
t_fl, t_cr = cuadro("cap13_flotas"), cuadro("cap13_credibilidad")
RELATIVA = [0.60, 0.75, 0.90, 1.00, 1.05, 1.20, 1.40, 1.70]                                   # frecuencia de cada flota en relación con la de la cartera, según el generador
verdad = {i: float(next(col(r, "costo_esperado_verdadero") for r in fl_ if int(col(r, "flota")) == i)) for i in range(1, K + 1)}
for i in range(1, K + 1):
    igual(f"fl{i}-media", medias[i]); igual(f"fl{i}-var", statistics.variance(X[i, t] for t in AÑOS_F)); igual(f"fl{i}-sin", NSIN[i])
    igual(f"fl{i}-verdad", verdad[i]); assert abs(verdad[i] - RELATIVA[i - 1] * 0.15 * 1_000 * math.exp(0.5)) < 0.006
    impresa(f"fl{i}-cred", ZETA * dato(f"fl{i}-media") + dato("fl-resto") * dato("fl-total"))
    assert t_fl[i - 1][0] == t_cr[i - 1][0] == str(i)
    for texto, t in zip(t_fl[i - 1][1:], AÑOS_F):
        igual(f"fl{i}-{t}", X[i, t]); celda(texto, X[i, t])
    celda(t_fl[i - 1][6], dato(f"fl{i}-media")); celda(t_fl[i - 1][7], dato(f"fl{i}-var"))
    celda(t_cr[i - 1][1], dato(f"fl{i}-media")); celda(t_cr[i - 1][2], dato(f"fl{i}-cred")); celda(t_cr[i - 1][3], dato(f"fl{i}-verdad"))
assert abs(statistics.fmean(dato(f"fl{i}-var") for i in range(1, K + 1)) - dato("fl-dentro")) < 0.06
assert abs(statistics.fmean(dato(f"fl{i}-cred") for i in range(1, K + 1)) - dato("fl-total")) < 0.06        # la credibilidad reparte, no cambia el total
error = lambda estimacion: math.sqrt(statistics.fmean((estimacion(i) - verdad[i]) ** 2 for i in range(1, K + 1)))
igual("fl-error-propia", error(lambda i: medias[i])); igual("fl-error-cred", error(lambda i: dato(f"fl{i}-cred"))); igual("fl-error-cartera", error(lambda i: dato("fl-total")))
assert dato("fl-error-cred") < dato("fl-error-propia") < dato("fl-error-cartera")
impresa("fl1-rebaja-propia-pct", 100 * (1 - dato("fl1-media") / dato("fl-total"))); impresa("fl1-rebaja-cred-pct", 100 * (1 - dato("fl1-cred") / dato("fl-total")))
# el conductor
impresa("con-razon", R / PSI)
KC = dato("con-razon")
for n in (1, 2, 3, 5, 10):
    impresa(f"con-zeta{n}-pct", 100 * n / (n + KC)); igual(f"con-zeta{n}-pct", 100 * (1 - posterior(0, n, PSI, R) / PSI), tol=0.06)        # lo que baja la frecuencia tras n años sin siniestros
impresa("con-0", (1 - 1 / (1 + KC)) * PSI); igual("con-0", posterior(0, 1, PSI, R), tol=1e-4)
impresa("con-1", (R + 1) / (KC + 1)); igual("con-1", posterior(1, 1, PSI, R), tol=1e-4); impresa("con-1-sube-pct", 100 * (dato("con-1") / PSI - 1))
# con lo que se sabía al acabar 2025
cuenta25 = Counter(N25)
s1, s2 = sum(k * c for k, c in cuenta25.items()), sum(k * k * c for k, c in cuenta25.items())
igual("a25-sin", sum(N25)); igual("a25-frec", s1 / POL); igual("a25-var", (s2 - s1**2 / POL) / (POL - 1))
F25 = dato("a25-frec")
impresa("a25-r", F25**2 / (dato("a25-var") - F25)); impresa("a25-razon", dato("a25-r") / F25); impresa("a25-zeta", 1 / (1 + dato("a25-razon")))
Z25 = dato("a25-zeta")
for fila, k in zip(cuadro("cap13_cruce"), (0, 1, 2)):
    grupo = [(a, b) for a, b in zip(N25, N26) if (a == k if k < 2 else a >= 2)]
    propios = sum(a for a, _ in grupo) / len(grupo)
    igual(f"x{k}-pol", len(grupo)); igual(f"x{k}-sin", sum(b for _, b in grupo)); igual(f"x{k}-obs", sum(b for _, b in grupo) / len(grupo)); igual(f"x{k}-propios", propios)
    impresa(f"x{k}-pred", Z25 * dato(f"x{k}-propios") + (1 - Z25) * F25)
    veces = Counter(a for a, _ in grupo)                                                      # la integral se hace una vez por cada historial distinto
    igual(f"x{k}-pred", sum(c * posterior(a, 1, F25, dato("a25-r")) for a, c in veces.items()) / len(grupo), tol=3e-4)
    for texto, clave in zip(fila[1:], ("pol", "sin", "obs", "pred")):
        celda(texto, dato(f"x{k}-{clave}"))
assert sum(dato(f"x{k}-pol") for k in range(3)) == POL and sum(dato(f"x{k}-sin") for k in range(3)) == SIN
# credibilidad total
z90 = NORMAL.inv_cdf(0.95)
igual("ct-n", (z90 / 0.05) ** 2); impresa("ct-factor", 1 + dato("h-cv") ** 2); igual("ct-n-costo", (z90 / 0.05) ** 2 * (1 + (statistics.stdev(CUAN) / (COSTO / SIN)) ** 2))
impresa("ct-n-costo", (1.645 / 0.05) ** 2 * dato("ct-factor")); igual("ct-fl1", math.sqrt(NSIN[1] / (z90 / 0.05) ** 2))
assert abs(2 * fi(0.05 * math.sqrt(dato("ct-n"))) - 1 - 0.90) < 0.0002                       # con esos siniestros, el dato cae dentro del 5 % con probabilidad 0.90
# ejercicios de la sección 13.6
igual("v1-prima", 0.4 * 180 + 0.6 * 240)
for n in (1, 3, 9):
    igual(f"v1-zeta{n}", n / (n + 3))
igual("v2-razon", 2 / 0.10); igual("v2-zeta-pct", 100 * (1 - posterior(0, 3, 0.10, 2) / 0.10)); igual("v2-sin", posterior(0, 3, 0.10, 2)); igual("v2-dos", posterior(2, 3, 0.10, 2))
impresa("v2-dos-sube-pct", 100 * (dato("v2-dos") / 0.10 - 1))
igual("v3-95", (NORMAL.inv_cdf(0.975) / 0.05) ** 2); igual("v3-10", (z90 / 0.10) ** 2); igual("v3-parcial", math.sqrt(400 / (z90 / 0.05) ** 2))

# ================================================================ problemas resueltos
# R1: de los datos a la tarifa (seguro de hogar)
meses = 6_400 * 12 + 1_200 * 9 + 900 * 4 + 400 * 6
igual("r1-expo", meses / 12); igual("r1-pol", 6_400 + 1_200 + 900 + 400); igual("r1-frec", 12 * 546 / meses); igual("r1-sev", 1_146_600 / 546); igual("r1-pura", 12 * 1_146_600 / meses)
impresa("r1-pura", dato("r1-frec") * dato("r1-sev")); impresa("r1-sev27", dato("r1-sev") * 1.05); impresa("r1-pura27", dato("r1-frec") * dato("r1-sev27"))
impresa("r1-riesgo", dato("r1-pura27") * 1.15); impresa("r1-bruta", (dato("r1-riesgo") + 20) / 0.70)
igual("r1-bruta", optimize.brentq(lambda g: g - (0.07 * 2_100 * 1.05 * 1.15 + 20 + 0.30 * g), 0, 5_000), tol=0.011)
impresa("r1-sin-pct", 100 * dato("r1-pura27") / dato("r1-bruta")); igual("r1-frec-mal", 546 / 8_900); igual("r1-pura-mal", 1_146_600 / 8_900)
impresa("r1-mal-pct", 100 * (1 - dato("r1-pura-mal") / dato("r1-pura"))); impresa("r1-pct30", 0.30 * dato("r1-bruta")); impresa("r1-chk", dato("r1-riesgo") + 20 + dato("r1-pct30"))
assert dato("r1-chk") == dato("r1-bruta")
# R2: ¿Poisson o binomial negativa? (desde los recortes, ejercicio 13.5 de la sección 13.2)
OTRA = [8_842, 1_031, 112, 13, 2]
polizas2 = [k for k, c in enumerate(OTRA) for _ in range(c)]                                  # una póliza por elemento
igual("r2-sin", sum(polizas2)); igual("r2-media", statistics.fmean(polizas2)); igual("r2-var", statistics.variance(polizas2)); igual("r2-suma2", sum(k * k for k in polizas2))
impresa("r2-var", (dato("r2-suma2") - len(polizas2) * dato("r2-media") ** 2) / (len(polizas2) - 1))
MM, RR = dato("r2-media"), None
impresa("r2-r", MM**2 / (dato("r2-var") - MM))
RR = dato("r2-r")
pois2, bneg2 = stats.poisson(MM), stats.nbinom(RR, RR / (RR + MM))
obs2 = OTRA[:3] + [sum(OTRA[3:])]
e2p = [len(polizas2) * pois2.pmf(k) for k in range(3)] + [len(polizas2) * pois2.sf(2)]
e2b = [len(polizas2) * bneg2.pmf(k) for k in range(3)] + [len(polizas2) * bneg2.sf(2)]
for fila, k in zip(cuadro("cap13_r2"), range(4)):
    igual(f"r2-pois-{k}", e2p[k]); igual(f"r2-bneg-{k}", e2b[k]); celda(fila[1], obs2[k]); celda(fila[2], e2p[k]); celda(fila[3], e2b[k])
igual("r2-ji-pois", stats.chisquare(obs2, e2p).statistic); igual("r2-ji-bneg", stats.chisquare(obs2, e2b).statistic)
igual("r2-crit2", -2 * math.log(0.05)); igual("r2-crit1", NORMAL.inv_cdf(0.975) ** 2)
igual("r2-p0", bneg2.pmf(0)); igual("r2-p1", bneg2.pmf(1)); igual("r2-base", 1 - MM / (RR + MM)); igual("r2-paso", 1 - RR / (RR + MM)); igual("r2-var-chk", bneg2.var())
assert abs(dato("r2-base") ** RR - dato("r2-p0")) < 2e-5 and abs(dato("r2-p0") * RR * dato("r2-paso") - dato("r2-p1")) < 2e-5 and abs(dato("r2-var-chk") - dato("r2-var")) < 2e-5
igual("r2-dos-obs", sum(OTRA[2:])); impresa("r2-dos-pois", dato("r2-pois-2") + dato("r2-pois-3")); igual("r2-dos-pois", len(polizas2) * pois2.sf(1), tol=0.11)
# R3 (impreso como R13.2): el precio de un deducible (hogar: mediana 1,400 y sigma 0.9; frecuencia 0.07)
MH, SH, FH = 1_400, 0.9, 0.07
LH = logn(MH, SH)
igual("r3-media", LH.mean()); impresa("r3-pura", FH * dato("r3-media"))
for d in (500, 1_000):
    igual(f"r3-{d}-z", NORMAL.inv_cdf(LH.cdf(d))); igual(f"r3-{d}-z1", math.log(d / MH) / SH - SH); igual(f"r3-{d}-phi", fi(dato(f"r3-{d}-z1"))); igual(f"r3-{d}-sf", fi(-dato(f"r3-{d}-z")))
    igual(f"r3-{d}-lim", limitado(d, MH, SH)); impresa(f"r3-{d}-lim", dato("r3-media") * dato(f"r3-{d}-phi") + d * dato(f"r3-{d}-sf"))        # la cuenta que muestra el problema
    impresa(f"r3-{d}-costo", dato("r3-media") - dato(f"r3-{d}-lim")); igual(f"r3-{d}-costo", integrate.quad(LH.sf, d, np.inf, epsabs=1e-9, limit=400)[0], tol=0.011)
    impresa(f"r3-{d}-baja-pct", 100 * dato(f"r3-{d}-lim") / dato("r3-media")); impresa(f"r3-{d}-frec", FH * dato(f"r3-{d}-sf")); impresa(f"r3-{d}-pago", dato(f"r3-{d}-costo") / dato(f"r3-{d}-sf"))
    igual(f"r3-{d}-pago", LH.expect(lambda x: x - d, lb=d, conditional=True), tol=0.6)       # pago medio de los siniestros que superan el deducible
    impresa(f"r3-{d}-pura", FH * dato(f"r3-{d}-costo")); impresa(f"r3-{d}-pagan-pct", 100 * dato(f"r3-{d}-sf")); impresa(f"r3-{d}-quita-pct", 100 - dato(f"r3-{d}-pagan-pct"))
impresa("r3-capa", dato("r3-1000-lim") - dato("r3-500-lim")); igual("r3-capa", integrate.quad(LH.sf, 500, 1_000)[0], tol=0.011)
impresa("r3-cota-baja", 500 * dato("r3-1000-sf")); impresa("r3-cota-alta", 500 * dato("r3-500-sf")); assert dato("r3-cota-baja") < dato("r3-capa") < dato("r3-cota-alta")
# R4 (impreso como R13.3): la inflación con un deducible fijo
impresa("r4-mediana", MED * 1.06); impresa("r4-media", EH * 1.06)
L4 = logn(dato("r4-mediana"), SIG)
igual("r4-media", L4.mean(), tol=0.011); igual("r4-lim", limitado(500, dato("r4-mediana"), SIG)); impresa("r4-costo", dato("r4-media") - dato("r4-lim"))
igual("r4-costo", integrate.quad(L4.sf, 500, np.inf, epsabs=1e-9, limit=400)[0], tol=0.011)
impresa("r4-sube-pct", 100 * (dato("r4-costo") / dato("d500-costo-m") - 1)); igual("r4-supera-pct", 100 * L4.sf(500)); igual("r4-ded-nuevo", 500 * 1.06)
igual("r4-chk", dato("r4-media") - limitado(530, dato("r4-mediana"), SIG)); impresa("r4-chk2", 1.06 * dato("d500-costo-m")); assert abs(dato("r4-chk") - dato("r4-chk2")) < 0.011
impresa("r4-pura-antes", PSI * dato("d500-costo-m")); impresa("r4-pura", PSI * dato("r4-costo"))
assert abs(limitado(530, dato("r4-mediana"), SIG) - 1.06 * limitado(500, MED, SIG)) < 0.005      # todo crece un 6 % cuando el deducible también lo hace
# R5: el riesgo de la cartera de hogar (retirado en los recortes: ya no se imprime)
impresa("r5-eq", dato("r1-expo") * dato("r1-frec")); igual("r5-dt-h", LH.std()); impresa("r5-eh2", dato("r3-media") ** 2 + dato("r5-dt-h") ** 2); igual("r5-eh2", LH.moment(2), tol=60)
EQH = dato("r5-eq")
impresa("r5-ez", EQH * dato("r3-media")); impresa("r5-dz", math.sqrt(EQH * dato("r5-eh2"))); impresa("r5-cv", 100 * dato("r5-dz") / dato("r5-ez"))
igual("r5-cv", 100 * math.sqrt(math.exp(SH**2) / EQH), tol=0.006)
impresa("r5-rec", Z99 * dato("r5-cv")); impresa("r5-n995", dato("r5-ez") + Z995 * dato("r5-dz"))
igual("r5-eq3", 3 * EQH); igual("r5-cv3", 100 * math.sqrt(math.exp(SH**2) / (3 * EQH)), tol=0.006); impresa("r5-cv3", 100 * math.sqrt(dato("r5-eh2") / (dato("r5-eq3") * dato("r3-media") ** 2))); impresa("r5-rec3", Z99 * dato("r5-cv3"))        # la cuenta que muestra el problema
impresa("r5-cv-comun", math.hypot(dato("r5-cv"), 15)); impresa("r5-cv3-comun", math.hypot(dato("r5-cv3"), 15))
t5 = sortear_cartera(EQH, MH, SH, SEMILLA + 5).tolist()
m, s = media_dt(t5)
igual("r5-s-media", m); igual("r5-s-dt", s); igual("r5-s995", percentil(t5, 99.5)); igual("r5-s-supera-pct", 100 * sum(x > dato("r5-ez") * (1 + dato("r5-rec") / 100) for x in t5) / ESC)
impresa("r5-s995-dif", 100 * (dato("r5-s995") / dato("r5-n995") - 1))
# R6 (impreso como R13.4): el reaseguro en un ramo de siniestros grandes
MR, SR, NR, RETR = 3_000, 1.5, 120, 25_000
LR = logn(MR, SR)
igual("r6-media", LR.mean()); igual("r6-dt", LR.std())
ez, dz = total_compuesto(NR, NR, dato("r6-media"), dato("r6-media") ** 2 + dato("r6-dt") ** 2)
igual("r6-ez", ez); igual("r6-dz", dz); igual("r6-cv", 100 * dz / ez); igual("r6-cv", 100 * math.sqrt(math.exp(SR**2) / NR))
igual("r6-z", NORMAL.inv_cdf(LR.cdf(RETR))); igual("r6-sf-pct", 100 * LR.sf(RETR)); igual("r6-n", NR * LR.sf(RETR))
igual("r6-lim", limitado(RETR, MR, SR)); igual("r6-m2", limitado(RETR, MR, SR, 2)); impresa("r6-cedido", dato("r6-media") - dato("r6-lim"))
igual("r6-cedido", integrate.quad(LR.sf, RETR, np.inf, epsabs=1e-9, limit=400)[0], tol=0.011); impresa("r6-cedido-pct", 100 * dato("r6-cedido") / dato("r6-media"))
impresa("r6-ret-ez", NR * dato("r6-lim")); impresa("r6-ret-dz", math.sqrt(NR * dato("r6-m2"))); impresa("r6-ret-cv", 100 * dato("r6-ret-dz") / dato("r6-ret-ez"))
impresa("r6-ced-total", NR * dato("r6-cedido")); impresa("r6-prima", NR * dato("r6-cedido") * 1.30); impresa("r6-margen", dato("r6-prima") - dato("r6-ced-total"))
assert abs(dato("r6-ret-ez") + dato("r6-ced-total") - dato("r6-ez")) <= 1
impresa("r6-cap", Z995 * dato("r6-dz")); impresa("r6-ret-cap", Z995 * dato("r6-ret-dz"))
bruto, neto = sortear_cartera(NR, MR, SR, SEMILLA + 6).tolist(), sortear_cartera(NR, MR, SR, SEMILLA + 6, tope=RETR).tolist()
assert all(a <= b + 1e-6 for a, b in zip(neto, bruto))
m, s = media_dt(bruto)
igual("r6-s-media", m); igual("r6-s-dt", s); igual("r6-s-cap", percentil(bruto, 99.5) - dato("r6-ez"))
m, s = media_dt(neto)
igual("r6-s-ret-media", m); igual("r6-s-ret-dt", s); igual("r6-s-ret-cap", percentil(neto, 99.5) - dato("r6-ret-ez"))
impresa("r6-s-cap-baja-pct", 100 * (1 - dato("r6-s-ret-cap") / dato("r6-s-cap"))); impresa("r6-s-cap-dif", 100 * (dato("r6-s-cap") / dato("r6-cap") - 1))
impresa("r6-s-ret-cap-dif", 100 * (dato("r6-s-ret-cap") / dato("r6-ret-cap") - 1))
# R7 y R8 (impresos como R13.5 y R13.6): un triángulo de cuatro años, por chain ladder y por Bornhuetter-Ferguson
T4 = {2023: [400, 640, 736, 773], 2024: [450, 729, 831], 2025: [500, 790], 2026: [560]}
exactos4 = []
for j in (1, 2, 3):
    filas_ = [a for a in T4 if len(T4[a]) > j]
    igual(f"r7-fd{j}-num", sum(T4[a][j] for a in filas_)); igual(f"r7-fd{j}-den", sum(T4[a][j - 1] for a in filas_))
    impresa(f"r7-fd{j}", dato(f"r7-fd{j}-num") / dato(f"r7-fd{j}-den"))
    exactos4.append(sum(T4[a][j] for a in filas_) / sum(T4[a][j - 1] for a in filas_))
F4 = [dato(f"r7-fd{j}") for j in (1, 2, 3)]
for j in (1, 2, 3):
    impresa(f"r7-fa{j}", math.prod(F4[j - 1:])); igual(f"r7-fa{j}", math.prod(exactos4[j - 1:]), tol=3e-4)
A4 = {2023: 1.0, 2024: dato("r7-fa3"), 2025: dato("r7-fa2"), 2026: dato("r7-fa1")}
PR4 = {2023: 1_300, 2024: 1_400, 2025: 1_500, 2026: 1_650}
for a in T4:
    pagado = T4[a][-1]
    impresa(f"r7-{a}-final", pagado * A4[a]); impresa(f"r7-{a}-res", dato(f"r7-{a}-final") - pagado)
    casilla = pagado
    for j in range(len(T4[a]), 4):
        casilla *= exactos4[j - 1]
    igual(f"r7-{a}-final", casilla, tol=0.15)
    igual(f"r8-{a}-ap", 0.62 * PR4[a]); impresa(f"r8-{a}-bf", dato(f"r8-{a}-ap") * (1 - 1 / A4[a])); igual(f"r8-{a}-bf", dato(f"r8-{a}-ap") - dato(f"r8-{a}-ap") / A4[a])
impresa("r7-res", sum(dato(f"r7-{a}-res") for a in (2024, 2025, 2026))); impresa("r8-bf", sum(dato(f"r8-{a}-bf") for a in (2024, 2025, 2026))); impresa("r8-dif", dato("r7-res") - dato("r8-bf"))
impresa("r7-2026-a2", 560 * F4[0]); impresa("r7-2026-a3", 560 * F4[0] * F4[1]); assert abs(dato("r7-2026-a3") * F4[2] - dato("r7-2026-final")) < 0.06
impresa("r7-2026-parte-pct", 100 * dato("r7-2026-res") / dato("r7-res"))
impresa("r8-esperado1", dato("r8-2026-ap") / dato("r7-fa1")); impresa("r8-alto-cl", 700 * (dato("r7-fa1") - 1)); impresa("r8-alto-sube", dato("r8-alto-cl") - dato("r7-2026-res"))
impresa("r8-zeta", 1 / dato("r7-fa1")); impresa("r8-uno-menos", 1 - dato("r8-zeta")); impresa("r8-final-bf", 560 + dato("r8-2026-bf"))
impresa("r8-mezcla", dato("r8-zeta") * dato("r7-2026-final") + dato("r8-uno-menos") * dato("r8-2026-ap")); assert dato("r8-mezcla") == dato("r8-final-bf")
# R9 (impreso como R13.7): credibilidad con tres empresas
TRES = {"A": [150, 310, 90, 250], "B": [380, 200, 330, 290], "C": [300, 470, 280, 390]}
m3 = {c: statistics.fmean(v) for c, v in TRES.items()}
g3 = statistics.fmean(x for v in TRES.values() for x in v)
cmd = sum((x - m3[c]) ** 2 for c, v in TRES.items() for x in v) / (3 * 3)                     # cuadrado medio dentro
cme = 4 * sum((m - g3) ** 2 for m in m3.values()) / 2                                         # cuadrado medio entre
for c, v in TRES.items():
    igual(f"r9-{c}-media", m3[c]); igual(f"r9-{c}-var", statistics.variance(v))
igual("r9-total", g3); igual("r9-dentro", cmd); igual("r9-var-medias", cme / 4); igual("r9-entre", (cme - cmd) / 4)
impresa("r9-dentro", statistics.fmean(dato(f"r9-{c}-var") for c in TRES)); impresa("r9-entre", dato("r9-var-medias") - dato("r9-dentro") / 4)
impresa("r9-razon", dato("r9-dentro") / dato("r9-entre")); impresa("r9-zeta", 4 / (4 + dato("r9-razon"))); igual("r9-zeta", 1 - cmd / cme, tol=1e-4)
impresa("r9-resto", 1 - dato("r9-zeta")); impresa("r9-zeta8", 8 / (8 + dato("r9-razon")))
for c in TRES:
    impresa(f"r9-{c}-cred", dato("r9-zeta") * dato(f"r9-{c}-media") + dato("r9-resto") * dato("r9-total"))
impresa("r9-chk", sum(dato(f"r9-{c}-cred") for c in TRES) / 3); assert dato("r9-chk") == dato("r9-total")
impresa("r9-A-rebaja-pct", 100 * (1 - dato("r9-A-cred") / dato("r9-total"))); impresa("r9-A-propia-pct", 100 * (1 - dato("r9-A-media") / dato("r9-total")))
# R10 (impreso como R13.8): una escala de bonificación
for n in (1, 2, 3, 5):
    impresa(f"r10-frec{n}", (1 - n / (n + KC)) * PSI); igual(f"r10-frec{n}", posterior(0, n, PSI, R), tol=1e-4)
    assert abs(100 * (1 - dato(f"r10-frec{n}") / PSI) - dato(f"con-zeta{n}-pct")) < 0.09      # el descuento es el factor de credibilidad (la frecuencia lleva cuatro decimales)
assert dato("r10-frec1") == dato("con-0")
impresa("r10-uno-en-cinco", (R + 1) / (KC + 5)); igual("r10-uno-en-cinco", posterior(1, 5, PSI, R), tol=1e-4); impresa("r10-uno-en-cinco-pct", 100 * (dato("r10-uno-en-cinco") / PSI - 1))
impresa("r10-dos-en-uno", (R + 2) / (KC + 1)); igual("r10-dos-en-uno", posterior(2, 1, PSI, R), tol=1e-4); impresa("r10-dos-en-uno-pct", 100 * (dato("r10-dos-en-uno") / PSI - 1))
impresa("r10-prima5", PURA * (1 - dato("con-zeta5-pct") / 100)); impresa("r10-divisor", KC + 1); impresa("r10-chk", (R + PSI) / dato("r10-divisor"))
igual("r10-chk", sum(bneg.pmf(k) * posterior(k, 1, PSI, R) for k in range(25)), tol=2e-5)     # las primas del segundo año, promediadas, devuelven la frecuencia de la cartera
impresa("r10-uno-en-uno-rel", dato("con-1") / dato("con-0")); impresa("r10-sin-pct", 100 * dato("obs-0") / POL)

# ================================================================ problemas propuestos finales y ejercicio de Excel
igual("p1-frec", 800 / 5_000); igual("p1-sev", 1_360_000 / 800); igual("p1-pura", 1_360_000 / 5_000)
for sufijo, siniestros in (("", 800), ("2", 1_600)):
    ez, dz = total_compuesto(siniestros, siniestros, 1_700, 1_700**2 * (1 + 1.3**2))
    igual(f"p1-cv{sufijo}", 100 * dz / ez); impresa(f"p1-rec{sufijo}", Z99 * dato(f"p1-cv{sufijo}"))
    impresa(f"p1-bruta{sufijo}", (dato("p1-pura") * (1 + dato(f"p1-rec{sufijo}") / 100) + 35) / 0.78)
    igual(f"p1-bruta{sufijo}", optimize.brentq(lambda g: g - (272 * (1 + dato(f"p1-rec{sufijo}") / 100) + 35 + 0.22 * g), 0, 5_000))
impresa("p1-ahorro", dato("p1-bruta") - dato("p1-bruta2"))
igual("p3-media", statistics.fmean([210, 150, 180])); impresa("p3-zeta", 3 / (3 + dato("fl-razon"))); impresa("p3-prima", dato("p3-zeta") * 180 + (1 - dato("p3-zeta")) * dato("fl-total"))
impresa("p3-razon3", dato("fl-razon") / 3); impresa("p3-zeta3", 3 / (3 + dato("p3-razon3"))); impresa("p3-prima3", dato("p3-zeta3") * 180 + (1 - dato("p3-zeta3")) * dato("fl-total"))
igual("p3-zeta3", 3 * (3 * dato("fl-entre")) / (3 * (3 * dato("fl-entre")) + dato("fl-dentro")), tol=2e-4)        # el triple de varianza entre flotas, en la fórmula completa
igual("p4-m2", limitado(10_000, MED, SIG, 2)); impresa("p4-ret-ez", SIN * dato("l10-lim-m")); impresa("p4-ret-dz", math.sqrt(SIN * dato("p4-m2"))); impresa("p4-ret-cv", 100 * dato("p4-ret-dz") / dato("p4-ret-ez"))
impresa("p4-cedido", SIN * dato("l10-exceso-m")); impresa("p4-prima", dato("p4-cedido") * 1.30); impresa("p4-margen", dato("p4-prima") - dato("p4-cedido"))
impresa("p4-cap", Z995 * dato("c-caso-dz")); impresa("p4-ret-cap", Z995 * dato("p4-ret-dz")); impresa("p4-cap-baja", dato("p4-cap") - dato("p4-ret-cap")); impresa("p4-costo-cap", 0.06 * dato("p4-cap-baja"))
assert dato("p4-costo-cap") < dato("p4-margen")                                               # el capital que se ahorra cuesta menos que el margen del reasegurador
# ejercicio de Excel: 50 vehículos con los mismos sorteos de la hoja
n50 = stats.poisson.ppf(U[:HOJA], 50 * PSI).astype(int)
t50 = [math.fsum(MED * math.exp(SIG * z) for z in ZN[i, :k]) for i, k in enumerate(n50)]
impresa("xl-50-prima", 50 * B); igual("xl-50-media", math.fsum(t50) / HOJA); igual("xl-50-supera-pct", 100 * sum(x > dato("xl-50-prima") for x in t50) / HOJA)
igual("xl-bf-75", sum(round(0.75 * PRIMA[a] * sum(patron[T - i:])) for i, a in enumerate(AÑOS))); impresa("xl-bf-75-sube", dato("xl-bf-75") - dato("res-bf"))
assert abs(dato("xl-bf-75") / dato("res-bf") - 0.75 / 0.65) < 0.001
X2 = dict(X)
X2[1, 2026] = 500.0                                                                           # un mal año de la flota 1
igual("xl-malo", X2[1, 2026])
r1 = lambda x: round(x, 1)
med2 = {i: math.fsum(X2[i, t] for t in AÑOS_F) / TF for i in range(1, K + 1)}
gen2 = r1(statistics.fmean(med2.values()))
den2 = r1(math.fsum((X2[i, t] - med2[i]) ** 2 for i, t in X2) / (K * (TF - 1)))
ent2 = r1(r1(statistics.variance(med2.values())) - r1(den2 / TF))                             # con los redondeos del texto y de la hoja
zeta2 = round(TF / (TF + round(den2 / ent2, 3)), 4)
igual("xl-malo-media", med2[1]); igual("xl-malo-total", gen2); igual("xl-malo-zeta", zeta2); igual("xl-malo-cred", r1(zeta2 * med2[1] + (1 - zeta2) * gen2))
assert dato("xl-malo-zeta") < ZETA and dato("xl-malo-cred") > dato("fl1-cred")

faltan = sorted(set(N.V) - vistas)
print(len(vistas), "de", len(N.V), "comprobadas. Sin segunda vía:", ", ".join(faltan) or "ninguna")

"""Calcula todos los números que imprime el capítulo 13 y los guarda como \\valor{clave}.

Redondeo. Las cuentas que el texto muestra se encadenan con las cifras impresas (imp("clave")), para que puedan repetirse
con una calculadora, y la hoja de Excel redondea en los mismos puntos. Dos casos se apartan de esa regla:

- Los valores esperados limitados de los problemas R13.3 y R13.4 (claves r4 y r6) se calculan de una vez, sin redondear
  los pasos de la fórmula, porque el texto no muestra esos pasos.
- El coeficiente de variación con el triple de pólizas (r5-cv3) sale de la fórmula del coeficiente de variación, y no de
  dividir entre la raíz de 3 el coeficiente ya redondeado. El problema al que pertenecía ya no se imprime.

Recortes del 25 de diciembre de 2026. El capítulo perdió cuatro ejercicios, dos problemas resueltos, un cuadro y dos
figuras. Este programa no se ha podado, para no alterar los sorteos ni las celdas que compara cap13_comprobar.py:
- se siguen calculando, aunque ya no se imprimen, las claves e2-*, f1-*, s4-*, t2026-cl-alto y r5-*, y el cuadro
  cap13_bruta.tex, al que sustituye una frase con las claves b-rec-pct, b-fijos-pct y b-resto-pct;
- las claves r2-* son ahora las del ejercicio 13.5 (p:ajuste13) y no las de un problema resuelto;
- las claves rN ya no coinciden con el número impreso: r1 es R13.1; r3, R13.2; r4, R13.3; r6, R13.4; r7 y r8, R13.5 y
  R13.6; r9, R13.7, y r10, R13.8.

Las claves marcadas con "solo lo muestra la hoja" no aparecen en el texto: son celdas que cap13_comprobar.py compara.
"""
import math

import numpy as np
from scipy.stats import chi2, norm

import generales as G
from cap13_datos import leer_cartera, leer_flotas, leer_triangulo
from comun import Numeros, filas
from simulacion import percentil_con_error

N = Numeros("cap13")
guardar = N.guardar
imp = N.__getitem__                                    # el número tal como queda impreso
r_ = round
N25, N26, CUANTIAS = leer_cartera()                    # siniestros de cada póliza en 2025 y 2026; cuantías de 2026
POL, SIN, COSTO = len(N26), int(N26.sum()), float(CUANTIAS.sum())
ESCENARIOS, HOJA = 20_000, 1_000                       # escenarios del libro y de la hoja de Excel (los primeros del libro)
N.V["semilla"] = str(G.SEMILLA)                        # sin coma de miles
guardar("esc", ESCENARIOS, 0); guardar("esc-hoja", HOJA, 0)

# ------------------------------------------------------------------ caso y 13.1: frecuencia, severidad y primas
guardar("pol", POL, 0); guardar("sin", SIN, 0); guardar("costo", COSTO, 0)
guardar("frec", SIN / POL, 5); guardar("frec100", 100 * SIN / POL, 1)
guardar("sev", COSTO / SIN, 2); guardar("pura", COSTO / POL, 2)
assert r_(imp("frec") * imp("sev"), 2) == imp("pura") and SIN / POL == imp("frec")
REC, FIJOS, VARIABLES, UTILIDAD = 0.07, 30, 0.20, 0.05           # recargo, gastos y utilidad del caso (hipotéticos)
guardar("rec-pct", 100 * REC, 0); guardar("fijos", FIJOS, 0); guardar("var-pct", 100 * VARIABLES, 0); guardar("util-pct", 100 * UTILIDAD, 0)
guardar("riesgo", imp("pura") * (1 + REC), 2); guardar("riesgo-fijos", imp("riesgo") + FIJOS, 2)
guardar("divisor", 1 - VARIABLES - UTILIDAD, 2)
guardar("bruta", imp("riesgo-fijos") / imp("divisor"), 2)
B = imp("bruta")
partes = [("Siniestros esperados (prima pura)", imp("pura")), ("Recargo de seguridad", imp("riesgo") - imp("pura")), ("Gastos fijos", FIJOS),
          ("Gastos variables", VARIABLES * B), ("Utilidad", UTILIDAD * B)]
assert abs(sum(v for _, v in partes) - B) < 0.01
filas("cap13_bruta", [[t, (v, 2), (100 * v / B, 1)] for t, v in partes])
guardar("b-rec", imp("riesgo") - imp("pura"), 2); guardar("b-var", VARIABLES * B, 2); guardar("b-util", UTILIDAD * B, 2)
guardar("sin-esp-pct", 100 * imp("pura") / B, 1)
# centavos de cada dólar de prima: la frase que sustituye al cuadro de la prima bruta (recortes del 2026-12-25)
guardar("b-rec-pct", 100 * imp("b-rec") / B, 1); guardar("b-fijos-pct", 100 * FIJOS / B, 1); guardar("b-resto-pct", 100 * (VARIABLES + UTILIDAD), 0)
assert abs(imp("sin-esp-pct") + imp("b-rec-pct") + imp("b-fijos-pct") + imp("b-resto-pct") - 100) < 0.05
# Lo que pasó en 2026: prima cobrada ese año (hipotética), siniestralidad y ratio combinado
PRIMA26 = 380
guardar("prima26", PRIMA26, 0); guardar("primas26", PRIMA26 * POL, 0)
guardar("gastos26", VARIABLES * PRIMA26 * POL + FIJOS * POL, 0)
guardar("sini26-pct", 100 * COSTO / imp("primas26"), 1); guardar("gast26-pct", 100 * imp("gastos26") / imp("primas26"), 1)
guardar("comb26-pct", imp("sini26-pct") + imp("gast26-pct"), 1)
guardar("result26", imp("primas26") - COSTO - imp("gastos26"), 0)

# Ejercicios de la sección 13.1
# a) exposición con pólizas que no están en vigor todo el año
E1 = dict(todo=1_200, julio=300, abril=200, sin=224, costo=336_000)
expo = E1["todo"] + E1["julio"] * 6 / 12 + E1["abril"] * 3 / 12
guardar("e1-expo", expo, 0); guardar("e1-frec", E1["sin"] / expo, 2); guardar("e1-sev", E1["costo"] / E1["sin"], 0); guardar("e1-pura", E1["costo"] / expo, 0)
guardar("e1-pol", E1["todo"] + E1["julio"] + E1["abril"], 0); guardar("e1-frec-mal", E1["sin"] / imp("e1-pol"), 4)
# b) prima bruta
E2 = dict(pura=180, rec=0.10, fijos=25, var=0.22, util=0.04)
g2 = (E2["pura"] * (1 + E2["rec"]) + E2["fijos"]) / (1 - E2["var"] - E2["util"])
guardar("e2-bruta", g2, 2); guardar("e2-sin-pct", 100 * E2["pura"] / imp("e2-bruta"), 1)
# c) cambian la frecuencia y la severidad
guardar("e3-cambio-pct", 100 * (0.90 * 1.08 - 1), 1); guardar("e3-baja-pct", -imp("e3-cambio-pct"), 1); guardar("e3-pura", imp("pura") * 0.90 * 1.08, 2)

# ------------------------------------------------------------------ 13.2 la frecuencia
guardar("var", float(N26.var(ddof=1)), 5)
PSI = imp("frec")
guardar("r", G.forma_por_momentos(PSI, imp("var")), 4)
R = imp("r")
assert abs(R - G.forma_por_momentos(N26.mean(), N26.var(ddof=1))) < 1e-4
guardar("var-dif", imp("var") - PSI, 5); guardar("frec2", PSI**2, 5); guardar("var-sobre-pct", 100 * (imp("var") / PSI - 1), 1)
guardar("cv-propia-pct", 100 / math.sqrt(R), 1)
CUENTA = np.bincount(N26)                              # pólizas con 0, 1, 2, 3 y 4 siniestros
assert len(CUENTA) == 5
OBS = [int(c) for c in CUENTA[:3]] + [int(CUENTA[3:].sum())]
POIS = G.reparto(lambda k: G.poisson(k, PSI), 3, POL)
BNEG = G.reparto(lambda k: G.binomial_negativa(k, PSI, R), 3, POL)
for k in range(4):
    guardar(f"obs-{k}", OBS[k], 0); guardar(f"pois-{k}", POIS[k], 1); guardar(f"bneg-{k}", BNEG[k], 1)
guardar("obs-3solo", CUENTA[3], 0); guardar("obs-4", CUENTA[4], 0)
guardar("ji-pois", G.distancia(OBS, POIS), 1); guardar("ji-bneg", G.distancia(OBS, BNEG), 2)
guardar("ji-crit2", float(chi2.ppf(0.95, 2)), 2); guardar("ji-crit1", float(chi2.ppf(0.95, 1)), 2)
filas("cap13_frecuencia", [[["0", "1", "2", "3 o más"][k], (OBS[k], 0), (POIS[k], 1), (BNEG[k], 1)] for k in range(4)])
guardar("p0-pois", G.poisson(0, PSI), 5); guardar("p1-pois", G.poisson(1, PSI), 5)            # estas dos solo las muestra la hoja de Excel
guardar("p0-bneg", G.binomial_negativa(0, PSI, R), 5); guardar("p1-bneg", G.binomial_negativa(1, PSI, R), 5)
guardar("bneg-base", R / (R + PSI), 5); guardar("bneg-paso", PSI / (R + PSI), 5)
guardar("dos-obs-pct", 100 * (CUENTA[2:].sum()) / POL, 2); guardar("dos-pois-pct", 100 * (1 - G.poisson(0, PSI) - G.poisson(1, PSI)), 2)
guardar("dos-bneg-pct", 100 * (1 - G.binomial_negativa(0, PSI, R) - G.binomial_negativa(1, PSI, R)), 2)
guardar("dos-obs", CUENTA[2:].sum(), 0)

# Ejercicios de la sección 13.2
# a) Poisson con frecuencia 0.10 en 5,000 pólizas
pa = [G.poisson(k, 0.10) for k in range(2)]
guardar("f1-p0", pa[0], 4); guardar("f1-p1", pa[1], 4); guardar("f1-p2", 1 - sum(pa), 4)
guardar("f1-n0", 5000 * pa[0], 0); guardar("f1-n1", 5000 * pa[1], 0); guardar("f1-n2", 5000 * (1 - sum(pa)), 0)
# b) mezcla de dos grupos de conductores
MEZ = [(0.20, 0.25), (0.80, 0.125)]
media_m = sum(w * f for w, f in MEZ)
var_m = media_m + sum(w * f**2 for w, f in MEZ) - media_m**2
guardar("f2-media", media_m, 2); guardar("f2-var", var_m, 4)
guardar("f2-p0", sum(w * math.exp(-f) for w, f in MEZ), 4); guardar("f2-p0-pois", math.exp(-media_m), 4)
guardar("f2-r", G.forma_por_momentos(media_m, var_m), 1); guardar("f2-var-propia", var_m - media_m, 4); guardar("f2-cv-pct", 100 * math.sqrt(var_m - media_m) / media_m, 0)
# c) flota de 40 vehículos: el total es de Poisson
mf = 40 * 0.15
guardar("f3-media", mf, 0); guardar("f3-p0-pct", 100 * math.exp(-mf), 2)
guardar("f3-p3-pct", 100 * sum(G.poisson(k, mf) for k in range(4)), 1); guardar("f3-p10-pct", 100 * (1 - sum(G.poisson(k, mf) for k in range(11))), 1)

# ------------------------------------------------------------------ 13.3 la severidad
H = CUANTIAS
guardar("h-dt", float(H.std(ddof=1)), 2); guardar("h-mediana", float(np.median(H)), 0); guardar("h-max", float(H.max()), 0); guardar("h-min", float(H.min()), 0)
guardar("h-cv", imp("h-dt") / imp("sev"), 4)
BANDAS = [0, 500, 1_000, 2_000, 5_000, 10_000, math.inf]
NOMBRES = ["Hasta \\$500", "De \\$500 a \\$1{,}000", "De \\$1{,}000 a \\$2{,}000", "De \\$2{,}000 a \\$5{,}000", "De \\$5{,}000 a \\$10{,}000", "Más de \\$10{,}000"]
renglones = []
for i, (a, b) in enumerate(zip(BANDAS, BANDAS[1:])):
    s = (H > a) & (H <= b)
    guardar(f"banda{i}-n", s.sum(), 0); guardar(f"banda{i}-pct", 100 * s.mean(), 1); guardar(f"banda{i}-costo-pct", 100 * H[s].sum() / COSTO, 1)
    renglones.append([NOMBRES[i], (s.sum(), 0), (100 * s.mean(), 1), (H[s].sum(), 0), (100 * H[s].sum() / COSTO, 1)])
filas("cap13_bandas", renglones)
guardar("caros-n", ((H > 5_000).sum()), 0); guardar("caros-pct", 100 * (H > 5_000).mean(), 1); guardar("caros-costo-pct", 100 * H[H > 5_000].sum() / COSTO, 1)
LOG = np.log(H)
guardar("log-media", float(LOG.mean()), 5); guardar("sigma", float(LOG.std(ddof=1)), 4)
guardar("mediana", math.exp(float(LOG.mean())), 2)
assert r_(math.exp(imp("log-media")), 2) == imp("mediana")
MED, SIG = imp("mediana"), imp("sigma")                # el modelo se usa con sus parámetros tal como se imprimen
guardar("m-media", G.logn_media(MED, SIG), 2); guardar("m-dt", G.logn_dt(MED, SIG), 2); guardar("m-cv", G.logn_dt(MED, SIG) / G.logn_media(MED, SIG), 4)
guardar("m-factor", math.exp(SIG**2 / 2), 5)
assert r_(MED * imp("m-factor"), 2) == imp("m-media")
EH, DH = imp("m-media"), imp("m-dt")
for h in (10_000,):
    guardar("cola-z", math.log(h / MED) / SIG, 3)
    guardar("cola-obs-n", (H > h).sum(), 0); guardar("cola-obs-pct", 100 * (H > h).mean(), 2); guardar("cola-logn-pct", 100 * G.logn_supera(h, MED, SIG), 2)
    guardar("cola-exp-pct", 100 * math.exp(-h / imp("sev")), 2)
# Deducible: con los datos y con el modelo
renglones = [["Sin deducible", (100, 1), (imp("sev"), 2), (imp("pura"), 2), "", (EH, 2)]]
for d in (250, 500, 1_000):
    lim, lim_m = G.limitada(H, d), G.logn_limitada(d, MED, SIG)
    guardar(f"d{d}-pagan-pct", 100 * (H > d).mean(), 1); guardar(f"d{d}-lim", lim, 2); guardar(f"d{d}-costo", imp("sev") - imp(f"d{d}-lim"), 2)
    guardar(f"d{d}-pura", PSI * imp(f"d{d}-costo"), 2); guardar(f"d{d}-baja-pct", 100 * imp(f"d{d}-lim") / imp("sev"), 1)
    guardar(f"d{d}-lim-m", lim_m, 2); guardar(f"d{d}-costo-m", EH - imp(f"d{d}-lim-m"), 2); guardar(f"d{d}-supera-m-pct", 100 * G.logn_supera(d, MED, SIG), 1)
    guardar(f"d{d}-n", (H > d).sum(), 0); guardar(f"d{d}-menos", (H <= d).sum(), 0)
    renglones.append([f"\\${d:,}".replace(",", "{,}"), (100 * (H > d).mean(), 1), (imp(f"d{d}-costo"), 2), (imp(f"d{d}-pura"), 2), (imp(f"d{d}-baja-pct"), 1), (imp(f"d{d}-costo-m"), 2)])
filas("cap13_deducible", renglones)
guardar("d500-z", math.log(500 / MED) / SIG, 4); guardar("d500-z1", math.log(500 / MED) / SIG - SIG, 4)
guardar("d500-phi1", float(norm.cdf(imp("d500-z1"))), 5); guardar("d500-sf", float(norm.sf(imp("d500-z"))), 5)
assert abs(EH * imp("d500-phi1") + 500 * imp("d500-sf") - imp("d500-lim-m")) < 0.011
# Límite de $10,000 por siniestro
guardar("l10-lim", G.limitada(H, 10_000), 2); guardar("l10-exceso", imp("sev") - imp("l10-lim"), 2); guardar("l10-pct", 100 * imp("l10-exceso") / imp("sev"), 1)
guardar("l10-lim-m", G.logn_limitada(10_000, MED, SIG), 2); guardar("l10-exceso-m", EH - imp("l10-lim-m"), 2); guardar("l10-pct-m", 100 * imp("l10-exceso-m") / EH, 1)

# Ejercicios de la sección 13.3
# a) lognormal de mediana 800 y sigma 1.2
ma, sa = 800, 1.2
guardar("s1-media", G.logn_media(ma, sa), 0); guardar("s1-dt", G.logn_dt(ma, sa), 0)
guardar("s1-sup-pct", 100 * G.logn_supera(5_000, ma, sa), 2); guardar("s1-inf-pct", 100 * (1 - G.logn_supera(200, ma, sa)), 1)
# b) de la media y la desviación estándar a la mediana y sigma
mb, db = 2_400, 3_600
guardar("s2-sigma", math.sqrt(math.log(1 + (db / mb) ** 2)), 4); guardar("s2-mediana", mb / math.sqrt(1 + (db / mb) ** 2), 0)
# c) diez siniestros a mano
DIEZ = np.array([120, 340, 480, 650, 900, 1_250, 1_800, 2_600, 4_300, 9_560.0])
guardar("s3-total", DIEZ.sum(), 0)
guardar("s3-ded-total", np.maximum(DIEZ - 500, 0).sum(), 0); guardar("s3-ded-n", (DIEZ > 500).sum(), 0)
guardar("s3-ded-baja-pct", 100 * (1 - np.maximum(DIEZ - 500, 0).sum() / DIEZ.sum()), 1)
guardar("s3-lim-total", np.minimum(DIEZ, 5_000).sum(), 0); guardar("s3-lim-baja-pct", 100 * (1 - np.minimum(DIEZ, 5_000).sum() / DIEZ.sum()), 1)
guardar("s3-capa-total", (np.minimum(DIEZ, 5_000) - np.minimum(DIEZ, 500)).sum(), 0)
# d) deducible de 500 y límite de 10,000 a la vez, con los datos del caso
guardar("s4-capa", imp("l10-lim") - imp("d500-lim"), 2); guardar("s4-pura", PSI * imp("s4-capa"), 2)

# ------------------------------------------------------------------ 13.4 el costo total de una cartera
Z99, Z995 = 2.326, 2.576                               # percentiles 99 y 99.5 de la normal estándar, como se imprimen
assert r_(float(norm.ppf(0.99)), 3) == Z99 and r_(float(norm.ppf(0.995)), 3) == Z995
guardar("eh2", EH**2 + DH**2, 0); guardar("m-ratio", (EH**2 + DH**2) / EH**2, 4)
CARTERAS = {"flota": (100, 3), "peq": (2_000, 1), "caso": (20_000, 0)}        # pólizas y decimales con que se imprime el número esperado
SIM, renglones, renglones2 = {}, [], []
for c, (n, dec) in CARTERAS.items():
    guardar(f"c-{c}-n", n, 0); guardar(f"c-{c}-eq", n * PSI, dec)
    EQ = imp(f"c-{c}-eq")
    assert EQ == r_(n * PSI, 6)
    ez, vz = G.momentos_total(EQ, EQ, EH, DH**2)
    guardar(f"c-{c}-ez", ez, 0); guardar(f"c-{c}-dz", math.sqrt(vz), 0); guardar(f"c-{c}-cv", 100 * math.sqrt(vz) / ez, 2)
    EZ, DZ, CV = imp(f"c-{c}-ez"), imp(f"c-{c}-dz"), imp(f"c-{c}-cv")
    guardar(f"c-{c}-rec", Z99 * CV, 1)
    guardar(f"c-{c}-n995", EZ + Z995 * DZ, 0)
    # con la binomial negativa: la varianza del número de siniestros es la observada, mayor que la media
    vq = n * (PSI + PSI**2 / R)
    guardar(f"c-{c}-vq", vq, 1 if c != "caso" else 0)
    guardar(f"c-{c}-cv-bn", 100 * math.sqrt(G.momentos_total(EQ, vq, EH, DH**2)[1]) / ez, 2)
    # simulación
    if c == "flota":
        U, ZN, NF, CF = G.simular_flota(EQ, MED, SIG, ESCENARIOS)
        total = CF.sum(axis=1)
    else:
        _, total = G.simular_cartera(EQ, MED, SIG, ESCENARIOS, G.SEMILLA + (1 if c == "peq" else 2))
    SIM[c] = total
    p, bajo, alto = percentil_con_error(total, 99.5)
    guardar(f"c-{c}-s-media", float(total.mean()), 0); guardar(f"c-{c}-s-dt", float(total.std(ddof=1)), 0)
    guardar(f"c-{c}-s995", p, 0); guardar(f"c-{c}-s995-bajo", bajo, 0); guardar(f"c-{c}-s995-alto", alto, 0)
    guardar(f"c-{c}-s995-dif", 100 * (imp(f"c-{c}-s995") / imp(f"c-{c}-n995") - 1), 1)
    guardar(f"c-{c}-supera", 100 * float((total > EZ * (1 + imp(f"c-{c}-rec") / 100)).mean()), 2)
    guardar(f"c-{c}-capital", imp(f"c-{c}-s995") - EZ, 0); guardar(f"c-{c}-capital-pct", 100 * imp(f"c-{c}-capital") / EZ, 1)
    guardar(f"c-{c}-s99", float(np.percentile(total, 99)), 0); guardar(f"c-{c}-rec-sim", 100 * (imp(f"c-{c}-s99") / EZ - 1), 1)
    renglones.append([(n, 0), (EQ, dec), (EZ, 0), (DZ, 0), (CV, 2), (imp(f"c-{c}-rec"), 1)])
    renglones2.append([(n, 0), (imp(f"c-{c}-n995"), 0), (imp(f"c-{c}-s995"), 0), (imp(f"c-{c}-s995-dif"), 1), (imp(f"c-{c}-supera"), 2), (imp(f"c-{c}-capital-pct"), 1)])
filas("cap13_carteras", renglones); filas("cap13_percentiles", renglones2)
guardar("flota-prima", 100 * B, 0)
# Los primeros escenarios, que son los de la hoja de Excel
TH = SIM["flota"][:HOJA]
guardar("hoja-media", float(TH.mean()), 0); guardar("hoja-dt", float(TH.std(ddof=1)), 0)
for p in (95, 99):                                     # la desviación estándar y el percentil 95 solo los muestra la hoja
    guardar(f"hoja-p{p}", float(np.percentile(TH, p)), 0)
guardar("hoja-supera-pct", 100 * float((TH > imp("flota-prima")).mean()), 1)
# El primer escenario de la flota, paso a paso
guardar("esc1-u", float(U[0]), 4); guardar("esc1-n", int(NF[0]), 0); guardar("esc1-total", float(CF[0].sum()), 0)
guardar("esc1-z1", float(ZN[0, 0]), 4); guardar("esc1-h1", float(CF[0, 0]), 0)
acum_f = np.cumsum([G.poisson(k, imp("c-flota-eq")) for k in range(int(NF[0]) + 1)])
guardar("esc1-F-antes", float(acum_f[-2]), 4); guardar("esc1-F", float(acum_f[-1]), 4); guardar("esc1-n-antes", int(NF[0]) - 1, 0)
assert imp("esc1-F-antes") < imp("esc1-u") <= imp("esc1-F")
guardar("esc1-parte-pct", 100 * imp("esc1-total") / imp("c-flota-ez"), 0)
# Factor común: la frecuencia de cada año cambia para todas las pólizas a la vez
COMUN = 0.10
guardar("comun-pct", 100 * COMUN, 0)
for c, n in (("caso", 20_000), ("diez", 200_000)):
    EQ = n * PSI
    guardar(f"comun-{c}-cv", 100 * math.sqrt((EH**2 + DH**2) / (EQ * EH**2) + COMUN**2), 2)
    guardar(f"comun-{c}-sin", 100 * math.sqrt((EH**2 + DH**2) / (EQ * EH**2)), 2)
_, total_c = G.simular_cartera(imp("c-caso-eq"), MED, SIG, ESCENARIOS, G.SEMILLA + 3, comun=COMUN)
guardar("comun-s-cv", 100 * float(total_c.std(ddof=1) / total_c.mean()), 2); guardar("comun-s995", float(np.percentile(total_c, 99.5)), 0)
guardar("comun-capital-pct", 100 * (imp("comun-s995") / imp("c-caso-ez") - 1), 1)
# Reaseguro de exceso de pérdida: la aseguradora de 2,000 pólizas retiene $5,000 por siniestro
RET, REC_REAS = 5_000, 0.25
l1, l2 = G.logn_limitada(RET, MED, SIG), G.logn_limitada2(RET, MED, SIG)
guardar("ret-media", l1, 2); guardar("ret-dt", math.sqrt(l2 - l1**2), 2); guardar("ret-m2", l2, 0)
guardar("ret-cedido", EH - imp("ret-media"), 2); guardar("ret-cedido-pct", 100 * imp("ret-cedido") / EH, 1); guardar("ret-retiene-pct", 100 - imp("ret-cedido-pct"), 1)
guardar("ret-supera-pct", 100 * G.logn_supera(RET, MED, SIG), 2); guardar("ret-n", imp("c-peq-eq") * G.logn_supera(RET, MED, SIG), 1)
EQ = imp("c-peq-eq")
guardar("ret-ez", EQ * imp("ret-media"), 0); guardar("ret-dz", math.sqrt(EQ * imp("ret-m2")), 0)
guardar("ret-cv", 100 * imp("ret-dz") / imp("ret-ez"), 2)
guardar("ret-ced-total", EQ * imp("ret-cedido"), 0); guardar("reas-rec-pct", 100 * REC_REAS, 0); guardar("reas-prima", imp("ret-ced-total") * (1 + REC_REAS), 0)
_, total_r = G.simular_cartera(EQ, MED, SIG, ESCENARIOS, G.SEMILLA + 1, tope=RET)        # los mismos escenarios, con tope
guardar("ret-n995", imp("ret-ez") + Z995 * imp("ret-dz"), 0)                                 # solo lo muestra la hoja
guardar("ret-s995", float(np.percentile(total_r, 99.5)), 0)
guardar("ret-capital", imp("ret-s995") - imp("ret-ez"), 0); guardar("ret-capital-baja-pct", 100 * (1 - imp("ret-capital") / imp("c-peq-capital")), 0)

# Ejercicios de la sección 13.4
# a) media, desviación estándar, percentil y recargo
ez, vz = G.momentos_total(500, 500, 2_000, 3_000**2)
guardar("k1-ez", ez, 0); guardar("k1-dz", math.sqrt(vz), 0); guardar("k1-cv", 100 * math.sqrt(vz) / ez, 2)
guardar("k1-p99", ez + Z99 * imp("k1-dz"), 0); guardar("k1-rec", Z99 * imp("k1-cv"), 1)
# b) pólizas para que el recargo no pase del 5 %
guardar("k2-cv", 5 / Z99, 3); guardar("k2-sin", (1 + imp("m-cv") ** 2) * (Z99 / 0.05) ** 2, 0); guardar("k2-pol", round(imp("k2-sin") / PSI, -2), 0)
# c) un escenario a mano: Poisson de media 2; mediana 1,000 y sigma 1
acum2 = np.cumsum([G.poisson(k, 2) for k in range(5)])
for k in range(5):
    guardar(f"k3-F{k}", float(acum2[k]), 4)
assert G.inversa_poisson(0.83, 2) == 3
NORM3 = [0.52, -1.10, 1.75]
h3 = [1_000 * math.exp(z) for z in NORM3]
for k, v in enumerate(h3, 1):
    guardar(f"k3-h{k}", v, 0)
guardar("k3-total", sum(imp(f"k3-h{k}") for k in (1, 2, 3)), 0); guardar("k3-esperado", 2 * 1_000 * math.exp(0.5), 0)
# d) factor común del 8 % en la cartera del ejercicio a)
guardar("k4-cv", math.sqrt(imp("k1-cv") ** 2 + 8**2), 2); guardar("k4-cv10", math.sqrt(imp("k1-cv") ** 2 / 10 + 8**2), 2)

# ------------------------------------------------------------------ 13.5 reservas de siniestros
AÑOS, PRIMAS, PAGOS, CONOCIDO = leer_triangulo()
ACUM = PAGOS.cumsum(axis=1)
T = len(AÑOS)
SINIESTRALIDAD = 0.65
guardar("tri-sin-pct", 100 * SINIESTRALIDAD, 0)
fd = G.factores_desarrollo(ACUM, CONOCIDO)
for j in range(1, T):
    guardar(f"fd-{j}", float(fd[j - 1]), 4)
    guardar(f"fd-{j}-num", float(ACUM[CONOCIDO[:, j], j].sum()), 0); guardar(f"fd-{j}-den", float(ACUM[CONOCIDO[:, j], j - 1].sum()), 0)
FD = [imp(f"fd-{j}") for j in range(1, T)]
for j in range(1, T + 1):
    guardar(f"fa-{j}", math.prod(FD[j - 1:]), 4)       # con los factores tal como se imprimen
FA = [imp(f"fa-{j}") for j in range(1, T + 1)]
assert np.allclose(FA, G.factores_acumulados(fd), atol=2e-3)
pagado = np.array([ACUM[i, T - 1 - i] for i in range(T)])
fa_i = np.array([FA[T - 1 - i] for i in range(T)])
final = np.round(pagado * fa_i)
res_cl = final - pagado
apriori = PRIMAS * SINIESTRALIDAD
res_bf = np.round(apriori * (1 - 1 / fa_i))
verdad = ACUM[:, -1] - pagado
assert np.allclose(G.chain_ladder(ACUM, CONOCIDO)[3], res_cl, atol=1.5)
renglones, renglones_t = [], []
for i, a in enumerate(AÑOS):
    guardar(f"t{a}-prima", PRIMAS[i], 0); guardar(f"t{a}-pagado", pagado[i], 0); guardar(f"t{a}-final", final[i], 0); guardar(f"t{a}-cl", res_cl[i], 0)
    guardar(f"t{a}-apriori", apriori[i], 0 if float(apriori[i]).is_integer() else 1); guardar(f"t{a}-bf", res_bf[i], 0); guardar(f"t{a}-verdad", verdad[i], 0)
    guardar(f"t{a}-pct-pagado", 100 / fa_i[i], 1)
    renglones.append([str(a), (pagado[i], 0), (fa_i[i], 4), (final[i], 0), (res_cl[i], 0), (apriori[i], 0), (res_bf[i], 0), (verdad[i], 0)])
    renglones_t.append([str(a)] + [(ACUM[i, j], 0) if CONOCIDO[i, j] else "" for j in range(T)])
    for j in range(T):
        if CONOCIDO[i, j]:
            guardar(f"tri-{a}-{j + 1}", ACUM[i, j], 0)
filas("cap13_triangulo", renglones_t)
filas("cap13_fd", [["Factor de desarrollo"] + [(FD[j], 4) for j in range(T - 1)] + [""], ["Factor acumulado"] + [(FA[j], 4) for j in range(T)]])
filas("cap13_reservas", renglones)
guardar("res-cl", res_cl.sum(), 0); guardar("res-bf", res_bf.sum(), 0); guardar("res-verdad", verdad.sum(), 0); guardar("tri-pagado", pagado.sum(), 0)
guardar("tri-final", final.sum(), 0); guardar("tri-apriori", apriori.sum(), 0)
guardar("res-cl-error-pct", 100 * (1 - imp("res-cl") / imp("res-verdad")), 1); guardar("res-bf-error-pct", 100 * (1 - imp("res-bf") / imp("res-verdad")), 1)
individuales = ACUM[:T - 1, 1] / ACUM[:T - 1, 0]
for i, a in enumerate(AÑOS[:-1]):
    guardar(f"ind-{a}", float(individuales[i]), 2)
guardar("ind-min", float(individuales.min()), 2); guardar("ind-max", float(individuales.max()), 2)
guardar("t2026-esperado1", imp("t2026-apriori") / FA[0], 0)                  # primer pago que se esperaba de 2026, con el ritmo del triángulo
guardar("t2026-por-mil", 1_000 * (FA[0] - 1), 0); guardar("fa-1-menos", FA[0] - 1, 4)
guardar("t2026-cl-alto", imp("t2026-esperado1") * (FA[0] - 1), 0)
guardar("t2026-zeta", 1 / FA[0], 4); guardar("t2026-uno-menos", 1 - imp("t2026-zeta"), 4)
guardar("t2026-mezcla", imp("t2026-zeta") * imp("t2026-final") + imp("t2026-uno-menos") * imp("t2026-apriori"), 0)
# Pagos previstos año por año, con los factores de desarrollo (para descontar la reserva)
proy = ACUM.copy()
for i in range(T):
    for j in range(T - i, T):
        proy[i, j] = proy[i, j - 1] * FD[j - 1]
inc = np.diff(proy, axis=1, prepend=0)
por_año = [sum(inc[i, j] for i in range(T) for j in range(T) if i + j == T - 1 + k) for k in range(1, T)]
for k, v in enumerate(por_año, 1):
    guardar(f"flujo-{2026 + k}", v, 0)
FLUJOS = [imp(f"flujo-{2026 + k}") for k in range(1, T)]
guardar("flujo-total", sum(FLUJOS), 0)
guardar("res-descontada", sum(v * 1.04 ** -(k - 0.5) for k, v in enumerate(FLUJOS, 1)), 0)
guardar("res-descuento-pct", 100 * (1 - imp("res-descontada") / imp("flujo-total")), 1)
guardar("res-plazo", sum((k - 0.5) * v for k, v in enumerate(FLUJOS, 1)) / sum(FLUJOS), 2)
guardar("res-retraso", imp("res-descontada") / 1.04, 0)

# Ejercicios de la sección 13.5: triángulo de 3 × 3, a mano
T3 = np.array([[100, 150, 165.0], [120, 186, 0], [130, 0, 0]])
C3 = np.array([[True, True, True], [True, True, False], [True, False, False]])
f3 = G.factores_desarrollo(T3, C3)
guardar("q1-fd1", float(f3[0]), 4); guardar("q1-fd2", float(f3[1]), 4)
guardar("q1-fa1", imp("q1-fd1") * imp("q1-fd2"), 4)
guardar("q1-final2", 186 * imp("q1-fd2"), 1); guardar("q1-final3", 130 * imp("q1-fa1"), 1)
guardar("q1-res2", imp("q1-final2") - 186, 1); guardar("q1-res3", imp("q1-final3") - 130, 1); guardar("q1-res", imp("q1-res2") + imp("q1-res3"), 1)
PR3, S3 = [300, 320, 340], 0.60
guardar("q2-ap2", PR3[1] * S3, 0); guardar("q2-ap3", PR3[2] * S3, 0)
guardar("q2-bf2", PR3[1] * S3 * (1 - 1 / imp("q1-fd2")), 1); guardar("q2-bf3", PR3[2] * S3 * (1 - 1 / imp("q1-fa1")), 1)
guardar("q2-bf", imp("q2-bf2") + imp("q2-bf3"), 1); guardar("q2-esperado1", imp("q2-ap3") / imp("q1-fa1"), 0)

# ------------------------------------------------------------------ 13.6 credibilidad
AÑOS_F, COSTO_F, NUM_F, VERDAD_F = leer_flotas()
K, TF = COSTO_F.shape
medias, total, dentro, entre, zeta = G.buhlmann(COSTO_F)
varianzas = COSTO_F.var(axis=1, ddof=1)
guardar("fl-total", total, 1); guardar("fl-dentro", dentro, 1)
guardar("fl-var-medias", float(medias.var(ddof=1)), 1)
guardar("fl-dentro-n", imp("fl-dentro") / TF, 1)
guardar("fl-entre", imp("fl-var-medias") - imp("fl-dentro-n"), 1)
guardar("fl-razon", imp("fl-dentro") / imp("fl-entre"), 3)
guardar("fl-zeta", TF / (TF + imp("fl-razon")), 4)
ZETA = imp("fl-zeta")
assert abs(ZETA - zeta) < 2e-4 and abs(imp("fl-entre") - entre) < 0.11
guardar("fl-resto", 1 - ZETA, 4)
renglones, renglones_c, cred = [], [], []
for i in range(K):
    guardar(f"fl{i + 1}-media", float(medias[i]), 1); guardar(f"fl{i + 1}-var", float(varianzas[i]), 1); guardar(f"fl{i + 1}-verdad", float(VERDAD_F[i]), 1)
    guardar(f"fl{i + 1}-sin", int(NUM_F[i].sum()), 0)
    c = ZETA * imp(f"fl{i + 1}-media") + (1 - ZETA) * imp("fl-total")
    guardar(f"fl{i + 1}-cred", c, 1)
    cred.append(imp(f"fl{i + 1}-cred"))
    renglones.append([str(i + 1)] + [(COSTO_F[i, t], 0) for t in range(TF)] + [(medias[i], 1), (varianzas[i], 1)])
    renglones_c.append([str(i + 1), (medias[i], 1), (cred[-1], 1), (VERDAD_F[i], 1)])
    for t in range(TF):
        guardar(f"fl{i + 1}-{AÑOS_F[t]}", COSTO_F[i, t], 0)
filas("cap13_flotas", renglones); filas("cap13_credibilidad", renglones_c)
assert abs(np.mean([imp(f"fl{i + 1}-var") for i in range(K)]) - imp("fl-dentro")) < 0.06
raiz = lambda x: math.sqrt(float(((np.asarray(x) - VERDAD_F) ** 2).mean()))
guardar("fl-error-propia", raiz(medias), 1); guardar("fl-error-cred", raiz(cred), 1); guardar("fl-error-cartera", raiz(np.full(K, imp("fl-total"))), 1)
guardar("fl1-rebaja-propia-pct", 100 * (1 - imp("fl1-media") / imp("fl-total")), 1); guardar("fl1-rebaja-cred-pct", 100 * (1 - imp("fl1-cred") / imp("fl-total")), 1)
# El conductor: frecuencia propia gamma alrededor de la de la cartera
guardar("con-razon", R / PSI, 3)
KC = imp("con-razon")
for n in (1, 2, 3, 5, 10):
    guardar(f"con-zeta{n}-pct", 100 * n / (n + KC), 1)
guardar("con-0", (1 - 1 / (1 + KC)) * PSI, 4); guardar("con-1", (R + 1) / (KC + 1), 4); guardar("con-1-sube-pct", 100 * (imp("con-1") / PSI - 1), 1)
# ¿Habría funcionado? Con lo que se sabía al acabar 2025, frecuencia de 2026 según los siniestros de 2025
guardar("a25-frec", float(N25.mean()), 5); guardar("a25-var", float(N25.var(ddof=1)), 5); guardar("a25-sin", int(N25.sum()), 0)
guardar("a25-r", G.forma_por_momentos(imp("a25-frec"), imp("a25-var")), 4)
guardar("a25-razon", imp("a25-r") / imp("a25-frec"), 3); guardar("a25-zeta", 1 / (1 + imp("a25-razon")), 4)
Z25, F25 = imp("a25-zeta"), imp("a25-frec")
renglones = []
for k, nombre in ((0, "Ninguno"), (1, "Uno"), (2, "Dos o más")):
    s = (N25 == k) if k < 2 else (N25 >= 2)
    propios = float(N25[s].mean())
    guardar(f"x{k}-pol", int(s.sum()), 0); guardar(f"x{k}-sin", int(N26[s].sum()), 0); guardar(f"x{k}-obs", float(N26[s].mean()), 4)
    guardar(f"x{k}-propios", propios, 3); guardar(f"x{k}-pred", Z25 * imp(f"x{k}-propios") + (1 - Z25) * F25, 4)
    renglones.append([nombre, (s.sum(), 0), (N26[s].sum(), 0), (imp(f"x{k}-obs"), 4), (imp(f"x{k}-pred"), 4)])
filas("cap13_cruce", renglones)
# Credibilidad total (de fluctuación limitada)
guardar("ct-n", (1.645 / 0.05) ** 2, 0); guardar("ct-n-costo", (1.645 / 0.05) ** 2 * (1 + imp("h-cv") ** 2), 0)
guardar("ct-factor", 1 + imp("h-cv") ** 2, 4)
guardar("ct-fl1", math.sqrt(imp("fl1-sin") / (1.645 / 0.05) ** 2), 2)
assert abs(G.siniestros_credibilidad_total(0.05, 0.90) - (1.645 / 0.05) ** 2) < 0.5

# Ejercicios de la sección 13.6
guardar("v1-prima", 0.4 * 180 + 0.6 * 240, 0)
for n in (1, 3, 9):
    guardar(f"v1-zeta{n}", n / (n + 3), 2)
guardar("v2-razon", 2 / 0.10, 0); guardar("v2-zeta-pct", 100 * 3 / 23, 1); guardar("v2-sin", (1 - 3 / 23) * 0.10, 4); guardar("v2-dos", (2 + 2) / (20 + 3), 4)
guardar("v2-dos-sube-pct", 100 * (imp("v2-dos") / 0.10 - 1), 1)
guardar("v3-95", (1.96 / 0.05) ** 2, 0); guardar("v3-10", (1.645 / 0.10) ** 2, 0); guardar("v3-parcial", math.sqrt(400 / (1.645 / 0.05) ** 2), 3)

# ------------------------------------------------------------------ problemas resueltos
# R1: seguro de hogar, de los datos a la prima bruta
HOG = dict(todo=6_400, abril=1_200, sept=900, anul=400, sin=546, costo=1_146_600)
expo = HOG["todo"] + HOG["abril"] * 9 / 12 + HOG["sept"] * 4 / 12 + HOG["anul"] * 6 / 12
guardar("r1-expo", expo, 0); guardar("r1-pol", HOG["todo"] + HOG["abril"] + HOG["sept"] + HOG["anul"], 0)
guardar("r1-frec", HOG["sin"] / expo, 2); guardar("r1-sev", HOG["costo"] / HOG["sin"], 0); guardar("r1-pura", HOG["costo"] / expo, 2)
guardar("r1-sev27", imp("r1-sev") * 1.05, 0); guardar("r1-pura27", imp("r1-frec") * imp("r1-sev27"), 2)
guardar("r1-riesgo", imp("r1-pura27") * 1.15, 2)
guardar("r1-bruta", (imp("r1-riesgo") + 20) / 0.70, 2); guardar("r1-sin-pct", 100 * imp("r1-pura27") / imp("r1-bruta"), 1)
guardar("r1-frec-mal", HOG["sin"] / imp("r1-pol"), 4); guardar("r1-pura-mal", HOG["costo"] / imp("r1-pol"), 2)
guardar("r1-mal-pct", 100 * (1 - imp("r1-pura-mal") / imp("r1-pura")), 1)
guardar("r1-pct30", 0.30 * imp("r1-bruta"), 2)
guardar("r1-chk", imp("r1-riesgo") + 20 + imp("r1-pct30"), 2)
# R2: ajuste de Poisson y binomial negativa a otra cartera (desde los recortes, ejercicio 13.5 de la sección 13.2)
OTRA = [8_842, 1_031, 112, 13, 2]
n2 = sum(OTRA)
m2 = sum(k * c for k, c in enumerate(OTRA)) / n2
v2 = (sum(k * k * c for k, c in enumerate(OTRA)) - n2 * m2**2) / (n2 - 1)
guardar("r2-sin", n2 * m2, 0); guardar("r2-media", m2, 4); guardar("r2-var", v2, 5)
guardar("r2-r", G.forma_por_momentos(imp("r2-media"), imp("r2-var")), 3)
M2, R2 = imp("r2-media"), imp("r2-r")
obs2 = OTRA[:3] + [sum(OTRA[3:])]
e2p = G.reparto(lambda k: G.poisson(k, M2), 3, n2); e2b = G.reparto(lambda k: G.binomial_negativa(k, M2, R2), 3, n2)
for k in range(4):
    guardar(f"r2-pois-{k}", e2p[k], 1); guardar(f"r2-bneg-{k}", e2b[k], 1)
guardar("r2-ji-pois", G.distancia(obs2, e2p), 1); guardar("r2-ji-bneg", G.distancia(obs2, e2b), 2)
guardar("r2-p0", (R2 / (R2 + M2)) ** R2, 5); guardar("r2-base", R2 / (R2 + M2), 5); guardar("r2-paso", M2 / (R2 + M2), 5)
guardar("r2-suma2", sum(k * k * c for k, c in enumerate(OTRA)), 0); guardar("r2-var-chk", M2 + M2**2 / R2, 5); guardar("r2-p1", G.binomial_negativa(1, M2, R2), 5)
guardar("r2-crit2", float(chi2.ppf(0.95, 2)), 2); guardar("r2-crit1", float(chi2.ppf(0.95, 1)), 2)
guardar("r2-dos-obs", sum(OTRA[2:]), 0); guardar("r2-dos-pois", imp("r2-pois-2") + imp("r2-pois-3"), 1)
filas("cap13_r2", [[["0", "1", "2", "3 o más"][k], (obs2[k], 0), (e2p[k], 1), (e2b[k], 1)] for k in range(4)])
# R3 (impreso como R13.2): deducible con la fórmula de la lognormal (seguro de hogar: mediana 1,400 y sigma 0.9)
MH, SH, FH = 1_400, 0.9, 0.07
guardar("r3-media", G.logn_media(MH, SH), 2)
for d in (500, 1_000):
    z = math.log(d / MH) / SH
    guardar(f"r3-{d}-z", z, 4); guardar(f"r3-{d}-z1", z - SH, 4)
    guardar(f"r3-{d}-phi", float(norm.cdf(imp(f"r3-{d}-z1"))), 5); guardar(f"r3-{d}-sf", float(norm.sf(imp(f"r3-{d}-z"))), 5)
    guardar(f"r3-{d}-lim", G.logn_limitada(d, MH, SH), 2)
    assert r_(imp("r3-media") * imp(f"r3-{d}-phi") + d * imp(f"r3-{d}-sf"), 2) == imp(f"r3-{d}-lim")       # la cuenta con los números impresos da lo mismo
    guardar(f"r3-{d}-costo", imp("r3-media") - imp(f"r3-{d}-lim"), 2); guardar(f"r3-{d}-baja-pct", 100 * imp(f"r3-{d}-lim") / imp("r3-media"), 1)
    guardar(f"r3-{d}-frec", FH * imp(f"r3-{d}-sf"), 4); guardar(f"r3-{d}-pago", imp(f"r3-{d}-costo") / imp(f"r3-{d}-sf"), 0)
    guardar(f"r3-{d}-pura", FH * imp(f"r3-{d}-costo"), 2)
    guardar(f"r3-{d}-pagan-pct", 100 * imp(f"r3-{d}-sf"), 1); guardar(f"r3-{d}-quita-pct", 100 - imp(f"r3-{d}-pagan-pct"), 1)
guardar("r3-pura", FH * imp("r3-media"), 2)
guardar("r3-capa", imp("r3-1000-lim") - imp("r3-500-lim"), 2); guardar("r3-cota-baja", 500 * imp("r3-1000-sf"), 0); guardar("r3-cota-alta", 500 * imp("r3-500-sf"), 0)
assert imp("r3-cota-baja") < imp("r3-capa") < imp("r3-cota-alta")
# R4 (impreso como R13.3): inflación del 6 % con un deducible fijo de $500 (modelo del caso)
INF = 0.06
guardar("r4-mediana", MED * (1 + INF), 2); guardar("r4-media", EH * (1 + INF), 2)
guardar("r4-lim", G.logn_limitada(500, imp("r4-mediana"), SIG), 2); guardar("r4-costo", imp("r4-media") - imp("r4-lim"), 2)
guardar("r4-sube-pct", 100 * (imp("r4-costo") / imp("d500-costo-m") - 1), 1)
guardar("r4-supera-pct", 100 * G.logn_supera(500, imp("r4-mediana"), SIG), 1)
guardar("r4-ded-nuevo", 500 * (1 + INF), 0)
guardar("r4-chk", imp("r4-media") - G.logn_limitada(imp("r4-ded-nuevo"), imp("r4-mediana"), SIG), 2); guardar("r4-chk2", (1 + INF) * imp("d500-costo-m"), 2)
guardar("r4-pura-antes", PSI * imp("d500-costo-m"), 2); guardar("r4-pura", PSI * imp("r4-costo"), 2)
assert abs(imp("r4-chk") - imp("r4-chk2")) < 0.011
# R5: costo total de la cartera de hogar (retirado en los recortes: ya no se imprime)
EQH = imp("r1-expo") * imp("r1-frec")
guardar("r5-eq", EQH, 0); guardar("r5-dt-h", G.logn_dt(MH, SH), 2)
ez, vz = G.momentos_total(EQH, EQH, imp("r3-media"), imp("r5-dt-h") ** 2)
guardar("r5-ez", ez, 0); guardar("r5-dz", math.sqrt(vz), 0); guardar("r5-cv", 100 * math.sqrt(vz) / ez, 2); guardar("r5-eh2", imp("r3-media") ** 2 + imp("r5-dt-h") ** 2, 0)
guardar("r5-rec", Z99 * imp("r5-cv"), 1); guardar("r5-n995", imp("r5-ez") + Z995 * imp("r5-dz"), 0)
guardar("r5-cv3", 100 * math.sqrt(vz) / ez / math.sqrt(3), 2); guardar("r5-rec3", Z99 * imp("r5-cv3"), 1)
guardar("r5-cv-comun", math.sqrt(imp("r5-cv") ** 2 + 15**2), 2); guardar("r5-cv3-comun", math.sqrt(imp("r5-cv3") ** 2 + 15**2), 2)
_, total5 = G.simular_cartera(EQH, MH, SH, ESCENARIOS, G.SEMILLA + 5)
guardar("r5-s-media", float(total5.mean()), 0); guardar("r5-s-dt", float(total5.std(ddof=1)), 0); guardar("r5-s995", float(np.percentile(total5, 99.5)), 0)
guardar("r5-s-supera-pct", 100 * float((total5 > imp("r5-ez") * (1 + imp("r5-rec") / 100)).mean()), 2)
guardar("r5-eq3", 3 * EQH, 0); guardar("r5-s995-dif", 100 * (imp("r5-s995") / imp("r5-n995") - 1), 1)
# R6 (impreso como R13.4): reaseguro en responsabilidad civil (mediana 3,000, sigma 1.5, 120 siniestros al año, retención 25,000)
MR, SR, NR, RETR = 3_000, 1.5, 120, 25_000
guardar("r6-media", G.logn_media(MR, SR), 2); guardar("r6-dt", G.logn_dt(MR, SR), 2)
ez, vz = G.momentos_total(NR, NR, imp("r6-media"), imp("r6-dt") ** 2)
guardar("r6-ez", ez, 0); guardar("r6-dz", math.sqrt(vz), 0); guardar("r6-cv", 100 * math.sqrt(vz) / ez, 1)
z = math.log(RETR / MR) / SR
guardar("r6-z", z, 4); guardar("r6-sf-pct", 100 * float(norm.sf(z)), 2); guardar("r6-n", NR * float(norm.sf(z)), 1)
guardar("r6-lim", G.logn_limitada(RETR, MR, SR), 2); guardar("r6-m2", G.logn_limitada2(RETR, MR, SR), 0)
guardar("r6-cedido", imp("r6-media") - imp("r6-lim"), 2); guardar("r6-cedido-pct", 100 * imp("r6-cedido") / imp("r6-media"), 1)
guardar("r6-ret-ez", NR * imp("r6-lim"), 0); guardar("r6-ret-dz", math.sqrt(NR * imp("r6-m2")), 0); guardar("r6-ret-cv", 100 * imp("r6-ret-dz") / imp("r6-ret-ez"), 1)
guardar("r6-ced-total", NR * imp("r6-cedido"), 0); guardar("r6-prima", NR * imp("r6-cedido") * 1.30, 0)
guardar("r6-cap", Z995 * imp("r6-dz"), 0); guardar("r6-ret-cap", Z995 * imp("r6-ret-dz"), 0)
guardar("r6-margen", imp("r6-prima") - imp("r6-ced-total"), 0)
_, bruto6 = G.simular_cartera(NR, MR, SR, ESCENARIOS, G.SEMILLA + 6)
_, neto6 = G.simular_cartera(NR, MR, SR, ESCENARIOS, G.SEMILLA + 6, tope=RETR)
guardar("r6-s-media", float(bruto6.mean()), 0); guardar("r6-s-dt", float(bruto6.std(ddof=1)), 0); guardar("r6-s-cap", float(np.percentile(bruto6, 99.5)) - imp("r6-ez"), 0)
guardar("r6-s-ret-media", float(neto6.mean()), 0); guardar("r6-s-ret-dt", float(neto6.std(ddof=1)), 0); guardar("r6-s-ret-cap", float(np.percentile(neto6, 99.5)) - imp("r6-ret-ez"), 0)
guardar("r6-s-cap-baja-pct", 100 * (1 - imp("r6-s-ret-cap") / imp("r6-s-cap")), 0)
guardar("r6-s-cap-dif", 100 * (imp("r6-s-cap") / imp("r6-cap") - 1), 0); guardar("r6-s-ret-cap-dif", 100 * (imp("r6-s-ret-cap") / imp("r6-ret-cap") - 1), 0)
# R7 y R8 (impresos como R13.5 y R13.6): triángulo de 4 × 4 (seguro de transporte, en miles) con chain ladder y Bornhuetter-Ferguson
T4 = np.array([[400, 640, 736, 773.0], [450, 729, 831, 0], [500, 790, 0, 0], [560, 0, 0, 0]])
C4 = np.array([[i + j <= 3 for j in range(4)] for i in range(4)])
f4 = G.factores_desarrollo(T4, C4)
for j in range(1, 4):
    guardar(f"r7-fd{j}", float(f4[j - 1]), 4)
    guardar(f"r7-fd{j}-num", float(T4[C4[:, j], j].sum()), 0); guardar(f"r7-fd{j}-den", float(T4[C4[:, j], j - 1].sum()), 0)
F4 = [imp(f"r7-fd{j}") for j in (1, 2, 3)]
for j in range(1, 4):
    guardar(f"r7-fa{j}", math.prod(F4[j - 1:]), 4)
A4 = [imp(f"r7-fa{j}") for j in (1, 2, 3)] + [1.0]
pag4 = [773, 831, 790, 560]
PR4, S4 = [1_300, 1_400, 1_500, 1_650], 0.62
for i, a in enumerate((2023, 2024, 2025, 2026)):
    fa = A4[3 - i]
    guardar(f"r7-{a}-final", pag4[i] * fa, 1); guardar(f"r7-{a}-res", imp(f"r7-{a}-final") - pag4[i], 1)
    guardar(f"r8-{a}-ap", PR4[i] * S4, 0); guardar(f"r8-{a}-bf", PR4[i] * S4 * (1 - 1 / fa), 1)
guardar("r7-res", sum(imp(f"r7-{a}-res") for a in (2024, 2025, 2026)), 1); guardar("r8-bf", sum(imp(f"r8-{a}-bf") for a in (2024, 2025, 2026)), 1)
guardar("r8-alto-cl", 700 * (A4[0] - 1), 1)
guardar("r8-zeta", 1 / A4[0], 4); guardar("r8-final-bf", 560 + imp("r8-2026-bf"), 1)
guardar("r8-mezcla", imp("r8-zeta") * imp("r7-2026-final") + (1 - imp("r8-zeta")) * imp("r8-2026-ap"), 1)
guardar("r7-2026-a2", 560 * F4[0], 1); guardar("r7-2026-a3", 560 * F4[0] * F4[1], 1)
assert r_(560 * F4[0] * F4[1] * F4[2], 1) == imp("r7-2026-final")
guardar("r7-2026-parte-pct", 100 * imp("r7-2026-res") / imp("r7-res"), 0); guardar("r8-alto-sube", imp("r8-alto-cl") - imp("r7-2026-res"), 1)
guardar("r8-dif", imp("r7-res") - imp("r8-bf"), 1)
guardar("r8-esperado1", imp("r8-2026-ap") / A4[0], 0); guardar("r8-uno-menos", 1 - imp("r8-zeta"), 4)
# R9 (impreso como R13.7): Bühlmann a mano, tres empresas y cuatro años
TRES = np.array([[150, 310, 90, 250], [380, 200, 330, 290], [300, 470, 280, 390.0]])
m3, t3, d3, e3, z3 = G.buhlmann(TRES)
for i, c in enumerate("ABC"):
    guardar(f"r9-{c}-media", float(m3[i]), 0); guardar(f"r9-{c}-var", float(TRES[i].var(ddof=1)), 2)
guardar("r9-total", t3, 2); guardar("r9-dentro", d3, 2); guardar("r9-var-medias", float(m3.var(ddof=1)), 2)
guardar("r9-entre", e3, 2); guardar("r9-razon", imp("r9-dentro") / imp("r9-entre"), 4); guardar("r9-zeta", 4 / (4 + imp("r9-razon")), 4)
for i, c in enumerate("ABC"):
    guardar(f"r9-{c}-cred", imp("r9-zeta") * float(m3[i]) + (1 - imp("r9-zeta")) * imp("r9-total"), 1)
guardar("r9-zeta8", 8 / (8 + imp("r9-razon")), 4)
guardar("r9-chk", sum(imp(f"r9-{c}-cred") for c in "ABC") / 3, 2); guardar("r9-resto", 1 - imp("r9-zeta"), 4)
guardar("r9-A-rebaja-pct", 100 * (1 - imp("r9-A-cred") / imp("r9-total")), 1); guardar("r9-A-propia-pct", 100 * (1 - imp("r9-A-media") / imp("r9-total")), 1)
# R10 (impreso como R13.8): escala de bonificación de un conductor (cartera del caso)
for n in (1, 2, 3, 5):
    guardar(f"r10-frec{n}", (1 - n / (n + KC)) * PSI, 4)
guardar("r10-uno-en-cinco", (R + 1) / (KC + 5), 4); guardar("r10-uno-en-cinco-pct", 100 * (imp("r10-uno-en-cinco") / PSI - 1), 1)
guardar("r10-dos-en-uno", (R + 2) / (KC + 1), 4); guardar("r10-dos-en-uno-pct", 100 * (imp("r10-dos-en-uno") / PSI - 1), 0)
guardar("r10-prima5", imp("pura") * (1 - imp("con-zeta5-pct") / 100), 2)
guardar("r10-chk", (R + PSI) / (KC + 1), 5); guardar("r10-divisor", KC + 1, 3)
guardar("r10-uno-en-uno-rel", imp("con-1") / imp("con-0"), 2); guardar("r10-sin-pct", 100 * imp("obs-0") / POL, 1)

# ------------------------------------------------------------------ ejercicio de Excel y problemas finales
# P1: tarifa de una aseguradora pequeña
P1 = dict(expo=5_000, sin=800, costo=1_360_000, cv=1.3)
guardar("p1-frec", P1["sin"] / P1["expo"], 2); guardar("p1-sev", P1["costo"] / P1["sin"], 0); guardar("p1-pura", P1["costo"] / P1["expo"], 0)
guardar("p1-cv", 100 * math.sqrt((1 + P1["cv"] ** 2) / P1["sin"]), 2); guardar("p1-rec", Z99 * imp("p1-cv"), 1)
guardar("p1-bruta", (imp("p1-pura") * (1 + imp("p1-rec") / 100) + 35) / 0.78, 2)
guardar("p1-cv2", 100 * math.sqrt((1 + P1["cv"] ** 2) / (2 * P1["sin"])), 2); guardar("p1-rec2", Z99 * imp("p1-cv2"), 1)
guardar("p1-bruta2", (imp("p1-pura") * (1 + imp("p1-rec2") / 100) + 35) / 0.78, 2); guardar("p1-ahorro", imp("p1-bruta") - imp("p1-bruta2"), 2)
# P3: una flota nueva con tres años de experiencia
NUEVA = [210, 150, 180]
guardar("p3-media", float(np.mean(NUEVA)), 0); guardar("p3-zeta", 3 / (3 + imp("fl-razon")), 4)
guardar("p3-prima", imp("p3-zeta") * imp("p3-media") + (1 - imp("p3-zeta")) * imp("fl-total"), 1)
guardar("p3-razon3", imp("fl-razon") / 3, 3); guardar("p3-zeta3", 3 / (3 + imp("p3-razon3")), 4)
guardar("p3-prima3", imp("p3-zeta3") * imp("p3-media") + (1 - imp("p3-zeta3")) * imp("fl-total"), 1)
# P4: ¿compensa el reaseguro con retención de $10,000 en la cartera del caso?
l1, l2 = G.logn_limitada(10_000, MED, SIG), G.logn_limitada2(10_000, MED, SIG)
guardar("p4-m2", l2, 0); guardar("p4-ret-ez", SIN * imp("l10-lim-m"), 0); guardar("p4-ret-dz", math.sqrt(SIN * imp("p4-m2")), 0)
guardar("p4-ret-cv", 100 * imp("p4-ret-dz") / imp("p4-ret-ez"), 2)
guardar("p4-cedido", SIN * imp("l10-exceso-m"), 0); guardar("p4-prima", imp("p4-cedido") * 1.30, 0); guardar("p4-margen", imp("p4-prima") - imp("p4-cedido"), 0)
guardar("p4-cap", Z995 * imp("c-caso-dz"), 0); guardar("p4-ret-cap", Z995 * imp("p4-ret-dz"), 0); guardar("p4-cap-baja", imp("p4-cap") - imp("p4-ret-cap"), 0)
guardar("p4-costo-cap", 0.06 * imp("p4-cap-baja"), 0)

# Ejercicio de Excel: los mismos sorteos de la hoja con otros datos
n50 = np.array([G.inversa_poisson(u, 50 * PSI) for u in U[:HOJA]])
t50 = np.array([MED * np.exp(SIG * ZN[i, :k]).sum() for i, k in enumerate(n50)])
guardar("xl-50-prima", 50 * B, 0); guardar("xl-50-supera-pct", 100 * float((t50 > imp("xl-50-prima")).mean()), 1); guardar("xl-50-media", float(t50.mean()), 0)
bf75 = np.round(PRIMAS * 0.75 * (1 - 1 / fa_i))
guardar("xl-bf-75", bf75.sum(), 0); guardar("xl-bf-75-sube", imp("xl-bf-75") - imp("res-bf"), 0)


def cadena_buhlmann(x):
    """Credibilidad de las flotas con los redondeos del texto, que son también los de la hoja."""
    años = x.shape[1]
    m = x.mean(axis=1)
    media, dentro_, vm = r_(float(m.mean()), 1), r_(float(x.var(axis=1, ddof=1).mean()), 1), r_(float(m.var(ddof=1)), 1)
    entre_ = r_(vm - r_(dentro_ / años, 1), 1)
    z = r_(años / (años + r_(dentro_ / entre_, 3)), 4)
    return z, [r_(z * v + (1 - z) * media, 1) for v in m], media


assert cadena_buhlmann(COSTO_F)[0] == ZETA and cadena_buhlmann(COSTO_F)[1] == cred
MALO = COSTO_F.copy()
MALO[0, -1] = 500                                       # la flota 1 tiene un mal año en 2026
z_malo, cred_malo, media_malo = cadena_buhlmann(MALO)
guardar("xl-malo", 500, 0); guardar("xl-malo-media", float(MALO[0].mean()), 1); guardar("xl-malo-zeta", z_malo, 4); guardar("xl-malo-cred", cred_malo[0], 1)
guardar("xl-malo-total", media_malo, 1)

N.escribir()
print(len(N.V), "números del capítulo 13")

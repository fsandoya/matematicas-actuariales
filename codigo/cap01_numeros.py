"""Calcula todos los números que imprime el capítulo 1 y los guarda como \\valor{clave}.

Redondeo. Las cuentas que el texto muestra se encadenan con las cifras impresas (imp("clave")), para que puedan repetirse con
una calculadora. Las utilidades se imprimen con cuatro decimales solo para que el lector vea la cuenta: los equivalentes
ciertos se calculan de una vez, como productos de potencias, porque la exponencial amplifica el redondeo de un logaritmo.

Los datos del mercado de la sección 1.6 están copiados de sus fuentes, que se citan junto a cada uno.
"""
import math

import numpy as np
from scipy.optimize import brentq
from scipy.stats import binom, poisson

import utilidad as U
from comun import Numeros, f, filas
from mortalidad import iess2020

N = Numeros("cap01")
guardar = N.guardar
imp = N.__getitem__                                    # el número tal como queda impreso
r_ = round
LOG, RAIZ2 = U.LOG, U.RAIZ2
H = iess2020("h")

# ------------------------------------------------------------------ el caso: un trabajador de 40 años y un crédito de $80,000
C, W = 80_000, 100_000                                 # capital asegurado y patrimonio de la familia
Q40 = float(H.q(40))
guardar("q40", Q40, 8); guardar("fallecimientos", 100_000 * Q40, 0)
assert imp("q40") == Q40                               # la tabla tiene ocho decimales
guardar("pe", C * Q40, 2)
PE = imp("pe")
REC, FIJOS, VARIABLES, UTILIDAD = 0.10, 20, 0.15, 0.05           # recargo, gastos y utilidad del caso (hipotéticos)
guardar("rec-pct", 100 * REC, 0); guardar("fijos", FIJOS, 0); guardar("var-pct", 100 * VARIABLES, 0); guardar("util-pct", 100 * UTILIDAD, 0)
guardar("riesgo", PE * (1 + REC), 2); guardar("riesgo-fijos", imp("riesgo") + FIJOS, 2)
guardar("divisor", 1 - VARIABLES - UTILIDAD, 2)
guardar("G", imp("riesgo-fijos") / imp("divisor"), 2)
G = imp("G")
guardar("G-sobre", 100 * (G / PE - 1), 0)
PERD, PROB = [0.0, C], [1 - Q40, Q40]                  # la pérdida del caso


def bruta(pura):
    """Prima bruta con los recargos del caso, redondeando como en el texto."""
    return r_((r_(pura * (1 + REC), 2) + FIJOS) / (1 - VARIABLES - UTILIDAD), 2)


assert bruta(PE) == G

# ------------------------------------------------------------------ 1.2 la agricultora
AW, AC, AP = 100_000, 60_000, 0.25
guardar("ag-media", AW - AP * AC, 0); guardar("ag-pe", AP * AC, 0)
guardar("ag-u-alto", math.log(AW), 4); guardar("ag-u-bajo", math.log(AW - AC), 4)
guardar("ag-u-esp", (1 - AP) * imp("ag-u-alto") + AP * imp("ag-u-bajo"), 4)
guardar("ag-u-media", math.log(AW - AP * AC), 4)
AG_EC = AW ** (1 - AP) * (AW - AC) ** AP
assert abs(AG_EC - U.equivalente_cierto(LOG, AW, [0, AC], [1 - AP, AP])) < 1e-6
guardar("ag-ec", AG_EC, 2); guardar("ag-gmax", AW - imp("ag-ec"), 2)
guardar("ag-recargo", imp("ag-gmax") - imp("ag-pe"), 2); guardar("ag-recargo-pct", 100 * imp("ag-recargo") / imp("ag-pe"), 1)
guardar("ag-dt", AC * math.sqrt(AP * (1 - AP)), 2)
assert imp("ag-u-esp") < imp("ag-u-media")

# el caso, con utilidad logarítmica
GMAX = U.prima_maxima(LOG, W, PERD, PROB)
assert abs(GMAX - W * (1 - (1 - C / W) ** Q40)) < 1e-8
guardar("gmax", GMAX, 2); guardar("gmax-veces", imp("gmax") / PE, 2)
assert G < imp("gmax")

# ejercicios de la sección 1.2
# apuesta a cara o sello: gana 12,000 o pierde 10,000
for w_, clave in ((50_000, "p-ap-ec"), (500_000, "p-ap-ec2")):
    guardar(clave, math.sqrt((w_ + 12_000) * (w_ - 10_000)), 2)
assert imp("p-ap-ec") < 50_000 and imp("p-ap-ec2") > 500_000
# raíz cuadrada: 40,000 y una pérdida de 30,000 con probabilidad 0.1
guardar("p-rz-u", 0.9 * math.sqrt(40_000) + 0.1 * math.sqrt(10_000), 0)
guardar("p-rz-ec", imp("p-rz-u") ** 2, 0); guardar("p-rz-gmax", 40_000 - imp("p-rz-ec"), 0)
guardar("p-rz-pe", 0.1 * 30_000, 0); guardar("p-rz-rec", imp("p-rz-gmax") - imp("p-rz-pe"), 0)
assert abs(imp("p-rz-gmax") - U.prima_maxima(RAIZ2, 40_000, [0, 30_000], [0.9, 0.1])) < 1e-6
# utilidad convexa w^2: 10,000 y una pérdida de 6,000 con probabilidad 0.5
guardar("p-cx-u", 0.5 * 10_000**2 + 0.5 * 4_000**2, 0)
guardar("p-cx-ec", math.sqrt(imp("p-cx-u")), 2); guardar("p-cx-gmax", 10_000 - imp("p-cx-ec"), 2); guardar("p-cx-pe", 3_000, 0)
assert imp("p-cx-gmax") < imp("p-cx-pe")

# ------------------------------------------------------------------ 1.3 la aversión al riesgo, medida
GAMMA = 1 / W
N.V["gamma-exp"] = "0.00001"
assert float(N.V["gamma-exp"]) == GAMMA
EXP = U.Utilidad("exp", GAMMA)
guardar("gmax-raiz", U.prima_maxima(RAIZ2, W, PERD, PROB), 2)
guardar("gmax-exp", U.prima_maxima(EXP, W, PERD, PROB), 2)
assert abs(imp("gmax-exp") - math.log(1 - Q40 + Q40 * math.exp(GAMMA * C)) / GAMMA) < 0.005
assert imp("gmax-raiz") < imp("gmax-exp") < G < imp("gmax")       # solo la familia de utilidad logarítmica compra el seguro
# un riesgo pequeño: reparación de 5,000 con probabilidad 0.10
CO_C, CO_P = 5_000, 0.10
guardar("co-pe", CO_C * CO_P, 0); guardar("co-var", CO_C**2 * CO_P * (1 - CO_P), 0); guardar("co-m", W - imp("co-pe"), 0)
guardar("co-aprox", 0.5 * imp("co-var") / imp("co-m"), 2)
guardar("co-gmax", U.prima_maxima(LOG, W, [0, CO_C], [1 - CO_P, CO_P]), 2); guardar("co-rec", imp("co-gmax") - imp("co-pe"), 2)
assert abs(imp("co-aprox") - U.recargo_aproximado(LOG, W, [0, CO_C], [1 - CO_P, CO_P])) < 0.005
# el riesgo del caso
guardar("var-caso", C**2 * Q40 * (1 - Q40), 0)
guardar("pratt-caso", 0.5 * imp("var-caso") / (W - PE), 2); guardar("rec-caso", imp("gmax") - PE, 2)
guardar("dt-caso", C * math.sqrt(Q40 * (1 - Q40)), 2)
SIGMA = C * math.sqrt(Q40 * (1 - Q40))


def recargo_pct(ut, fraccion, w=W, q=Q40):
    """Recargo máximo, en porcentaje de la pérdida esperada, cuando se puede perder una fracción del patrimonio."""
    return 100 * (U.prima_maxima(ut, w, [0, fraccion * w], [1 - q, q]) / (q * fraccion * w) - 1)


guardar("fig-5", recargo_pct(LOG, 0.05), 1); guardar("fig-80", recargo_pct(LOG, 0.80), 1)
assert abs(imp("fig-80") - 100 * (imp("gmax") / PE - 1)) < 0.06
# la riqueza
gmax_w = lambda w: U.prima_maxima(LOG, w, PERD, PROB)
guardar("riq-200", gmax_w(200_000), 2); guardar("riq-1000", gmax_w(1_000_000), 2)
CAPITAL = 50_000_000
GMIN = U.prima_minima(LOG, CAPITAL, PERD, PROB)        # lo menos que pide por cargar con el riesgo
assert r_(GMIN, 2) == r_(gmax_w(CAPITAL), 2)           # al centavo, lo mismo que pagaría por librarse de él
guardar("riq-50000", GMIN, 2); guardar("riq-50000-cent", 100 * (imp("riq-50000") - PE), 0)

# ejercicios de la sección 1.3
# riesgo pequeño: 40,000, pérdida de 2,000 con probabilidad 0.05
guardar("p-pr-exacta", U.prima_maxima(LOG, 40_000, [0, 2_000], [0.95, 0.05]), 2)
guardar("p-pr-pe", 100, 0); guardar("p-pr-var", 2_000**2 * 0.05 * 0.95, 0)
guardar("p-pr-aprox", 100 + 0.5 * imp("p-pr-var") / 39_900, 2)
# calibrar: paga 600 por una pérdida de 10,000 con probabilidad 0.05
CA_C, CA_P, CA_G = 10_000, 0.05, 600
guardar("p-ca-var", CA_C**2 * CA_P * (1 - CA_P), 0)
N.cientifica("p-ca-gamma", 2 * (CA_G - CA_C * CA_P) / imp("p-ca-var"), 2)
ca_exp = brentq(lambda g: math.log(1 - CA_P + CA_P * math.exp(g * CA_C)) / g - CA_G, 1e-7, 1e-3, xtol=1e-16)
N.cientifica("p-ca-gamma-exp", ca_exp, 2)
ca_w = brentq(lambda w: w * (1 - (1 - CA_C / w) ** CA_P) - CA_G, CA_C + 1, 1e7, xtol=1e-9)
guardar("p-ca-w", ca_w, 0)
# la riqueza: 150,000 y el patrimonio con el que el seguro del caso deja de convenir
guardar("p-riq-150", gmax_w(150_000), 2)
w_limite = brentq(lambda w: gmax_w(w) - G, W, 1_000_000, xtol=1e-9)
guardar("p-riq-limite", w_limite, 0)
assert gmax_w(imp("p-riq-limite") - 1) > G > gmax_w(imp("p-riq-limite") + 1)

# ------------------------------------------------------------------ 1.4 el reparto de riesgos
guardar("dos-p0", (1 - AP) ** 2, 4); guardar("dos-p1", 2 * AP * (1 - AP), 3); guardar("dos-p2", AP**2, 4)
guardar("dos-dt", imp("ag-dt") / math.sqrt(2), 2)
DOS_EC = U.equivalente_cierto_parte(LOG, AW, 2, AP, AC)
assert abs(DOS_EC - AW ** 0.5625 * 70_000 ** 0.375 * 40_000 ** 0.0625) < 1e-6
guardar("dos-ec", DOS_EC, 2); guardar("dos-gana", imp("dos-ec") - imp("ag-ec"), 2)
NIVEL = 0.99


def fila_fondo(n):
    """Lo que cambia para cada socio cuando n personas se reparten el riesgo del caso."""
    k = U.siniestros_cubiertos(n, Q40, NIVEL)
    assert binom.cdf(k, n, Q40) >= NIVEL > (binom.cdf(k - 1, n, Q40) if k else 0)
    return dict(esp=n * Q40, dt=SIGMA / math.sqrt(n), rec=W - U.equivalente_cierto_parte(LOG, W, n, Q40, C) - C * Q40, k=k, aporte=C * k / n,
                veces=C * k / n / PE)


FONDO = {n: fila_fondo(n) for n in (10, 100, 1_000, 5_000, 10_000, 100_000)}
dec_rec = {10: 2, 100: 2, 1_000: 3, 10_000: 4, 100_000: 4}
filas("cap01_fondo", [[(n, 0), (FONDO[n]["esp"], 2), (FONDO[n]["dt"], 2), (FONDO[n]["rec"], dec_rec[n]), (FONDO[n]["aporte"], 0), (FONDO[n]["veces"], 2)]
                      for n in dec_rec])
guardar("f-100-recmax", 100 * FONDO[100]["rec"], 0)
guardar("f-10000-esp", FONDO[10_000]["esp"], 1); guardar("f-10000-k", FONDO[10_000]["k"], 0); guardar("f-10000-aporte", FONDO[10_000]["aporte"], 0)
guardar("f-10000-veces", FONDO[10_000]["veces"], 2); guardar("f-100-veces", FONDO[100]["veces"], 1)
assert imp("f-10000-aporte") == C * imp("f-10000-k") / 10_000
guardar("f-G-falla", 100 * U.prob_no_alcanza(10_000, Q40, C, G), 1)
CORR = 0.04
guardar("corr-ej", CORR, 2); guardar("corr-piso", 100 * math.sqrt(CORR), 0)

# ejercicios de la sección 1.4
# dos personas con raíz cuadrada: 40,000, pérdida de 30,000 con probabilidad 0.1
guardar("p-d2-ec", U.equivalente_cierto_parte(RAIZ2, 40_000, 2, 0.1, 30_000), 2); guardar("p-d2-gana", imp("p-d2-ec") - imp("p-rz-ec"), 2)
guardar("p-d2-raiz", math.sqrt(25_000), 4); guardar("p-d2-u", 0.81 * 200 + 0.18 * math.sqrt(25_000) + 0.01 * 100, 4)
# 500 comerciantes: incendio de 18,000 con probabilidad 0.01
FN, FC, FQ, FA = 500, 18_000, 0.01, 250
guardar("p-fo-pe", FC * FQ, 0); guardar("p-fo-dt1", FC * math.sqrt(FQ * (1 - FQ)), 2); guardar("p-fo-dt", FC * math.sqrt(FQ * (1 - FQ) / FN), 2)
guardar("p-fo-cubre", math.floor(FN * FA / FC), 0); guardar("p-fo-falla", 100 * U.prob_no_alcanza(FN, FQ, FC, FA), 1)
fo_k = U.siniestros_cubiertos(FN, FQ, NIVEL)
guardar("p-fo-k", fo_k, 0); guardar("p-fo-aporte", FC * fo_k / FN, 0); guardar("p-fo-veces", FC * fo_k / FN / (FC * FQ), 1)
# mil riesgos con correlación 0.02
guardar("p-co-pct", 100 * math.sqrt(0.02 + 0.98 / 1_000), 1); guardar("p-co-n", 1 / (0.02 + 0.98 / 1_000), 0)
guardar("p-co-millon", 100 * math.sqrt(0.02 + 0.98 / 1_000_000), 1); guardar("p-co-piso", 100 * math.sqrt(0.02), 1)

# ------------------------------------------------------------------ 1.5 la prima: pura, recargos y bruta
guardar("b-rec", imp("riesgo") - PE, 2); guardar("b-var", VARIABLES * G, 2); guardar("b-util", UTILIDAD * G, 2)
assert abs(PE + imp("b-rec") + FIJOS + imp("b-var") + imp("b-util") - G) < 0.005
partes = {"b-pe-pct": PE, "b-rec-pct": imp("b-rec"), "b-fijos-pct": FIJOS}
for clave, v in partes.items():
    guardar(clave, 100 * v / G, 1)
assert abs(sum(imp(k) for k in partes) + 100 * (VARIABLES + UTILIDAD) - 100) < 0.05
# el riesgo pequeño no se asegura
guardar("co-riesgo", imp("co-pe") * (1 + REC), 0); guardar("co-G", (imp("co-riesgo") + FIJOS) / imp("divisor"), 2)
assert imp("co-G") == bruta(imp("co-pe")) and imp("co-G") > imp("co-gmax")
guardar("co-falta", imp("co-G") - imp("co-gmax"), 2)

# ejercicios de la sección 1.5
guardar("p-br-riesgo", 300 * 1.08, 0); guardar("p-br-G", (imp("p-br-riesgo") + 25) / 0.78, 2); guardar("p-br-sin", 100 * 300 / imp("p-br-G"), 1)
# zona de acuerdo: 60,000, utilidad logarítmica, precio = 1.35 veces la pérdida esperada
ZW, ZP = 60_000, 1.35
guardar("p-zo-precio", ZP * 600, 0)
guardar("p-zo-a", U.prima_maxima(LOG, ZW, [0, 3_000], [0.8, 0.2]), 2); guardar("p-zo-b", U.prima_maxima(LOG, ZW, [0, 45_000], [1 - 1 / 75, 1 / 75]), 2)
assert imp("p-zo-a") < imp("p-zo-precio") < imp("p-zo-b") and abs(45_000 / 75 - 600) < 1e-9
# prima mínima de un asegurador con utilidad exponencial
GA = 1e-6
ASEG = U.Utilidad("exp", GA)
guardar("p-mi-caso", U.prima_minima(ASEG, 0.0, PERD, PROB), 2)
assert abs(imp("p-mi-caso") - math.log(1 - Q40 + Q40 * math.exp(GA * C)) / GA) < 0.005
guardar("p-mi-grande", math.log(1 - 0.001 + 0.001 * math.exp(GA * 2_000_000)) / GA, 2); guardar("p-mi-grande-pe", 2_000, 0)
guardar("p-mi-veces", imp("p-mi-grande") / 2_000, 1); guardar("p-mi-m", 1 - 0.001 + 0.001 * math.exp(2), 9)

# ------------------------------------------------------------------ 1.6 el seguro en cifras
# MAPFRE Economics (2026), El mercado asegurador latinoamericano en 2025: primas en millones de dólares
EC_PRIMAS, EC_VIDA, EC_NOVIDA, EC_CREC = 2_368.1, 756.2, 1_611.9, 5.7
AL_PRIMAS, AL_VIDA, AL_NOVIDA, AL_PEN, AL_DEN, AL_VIDA_PCT, AL_BRECHA = 218_345, 91_024, 127_321, 3.10, 343.4, 41.7, 334
assert abs(EC_VIDA + EC_NOVIDA - EC_PRIMAS) < 0.05 and AL_VIDA + AL_NOVIDA == AL_PRIMAS and r_(100 * AL_VIDA / AL_PRIMAS, 1) == AL_VIDA_PCT
EC_PIB = 130_121                                       # BCE (2026), cuentas nacionales trimestrales: PIB nominal de 2025, millones de dólares
EC_POB = 18.1                                          # INEC, proyecciones de población, revisión 2024: millones de habitantes en 2025
MUNDO, EEUU_PCT = 8_479, 44.4                          # Swiss Re Institute (2026), sigma 2/2026: miles de millones de dólares
guardar("ec-primas", EC_PRIMAS, 1); guardar("ec-crec", EC_CREC, 1); guardar("ec-pib", EC_PIB, 0); guardar("ec-pob", EC_POB, 1)
guardar("ec-pen", 100 * EC_PRIMAS / EC_PIB, 2); guardar("ec-den", EC_PRIMAS / EC_POB, 0); guardar("ec-vida-pct", 100 * EC_VIDA / EC_PRIMAS, 1)
guardar("al-primas", AL_PRIMAS, 0); guardar("al-pen", AL_PEN, 2); guardar("al-den", AL_DEN, 0); guardar("al-vida-pct", AL_VIDA_PCT, 1); guardar("al-brecha", AL_BRECHA, 0)
guardar("mundo-primas", MUNDO, 0); guardar("eeuu-pct", EEUU_PCT, 1)
# lo que el recuadro dice con palabras: menos del 3 % del mundo; algo más de la mitad y menos de la mitad; una vez y media
assert 100 * AL_PRIMAS / (1_000 * MUNDO) < 3 and 0.5 < imp("ec-pen") / AL_PEN < 0.65 and imp("ec-den") / AL_DEN < 0.5
assert 1.45 < 1_000 * AL_BRECHA / AL_PRIMAS < 1.6
# ejercicio: un país hipotético
M_PRIMAS, M_VIDA, M_PIB, M_POB = 2_700, 1_000, 90_000, 12
guardar("p-me-pen", 100 * M_PRIMAS / M_PIB, 1); guardar("p-me-den", M_PRIMAS / M_POB, 0); guardar("p-me-vida", 100 * M_VIDA / M_PRIMAS, 1)
guardar("p-me-anios", math.log(4 / imp("p-me-pen")) / math.log(1.07 / 1.04), 1)

# ------------------------------------------------------------------ 1.7 ejercicio con la hoja de Excel: 50,000 socios
FX = fila_fondo(50_000)
guardar("p-xl-esp", FX["esp"], 2); guardar("p-xl-dt", FX["dt"], 2); guardar("p-xl-rec", FX["rec"], 4); guardar("p-xl-k", FX["k"], 0)
guardar("p-xl-aporte", FX["aporte"], 2); guardar("p-xl-veces", FX["veces"], 2)

# ------------------------------------------------------------------ 1.8 problemas resueltos
# R1.1 pérdida uniforme y utilidad raíz cuadrada
RW = 20_000
guardar("r1-pe", RW / 2, 0); guardar("r1-raiz", math.sqrt(RW), 4); guardar("r1-u", 2 / 3 * math.sqrt(RW), 4)
guardar("r1-ec", 4 * RW / 9, 2); guardar("r1-gmax", 5 * RW / 9, 2)
guardar("r1-rec", imp("r1-gmax") - imp("r1-pe"), 2); guardar("r1-rec-pct", 100 * imp("r1-rec") / imp("r1-pe"), 1)
u_mitad = 2 / 3 * (RW**1.5 - (RW / 2) ** 1.5) / (RW / 2)             # pérdida uniforme entre 0 y la mitad del patrimonio
assert abs(u_mitad - 4 / 3 * (1 - 2**-1.5) * math.sqrt(RW)) < 1e-9
guardar("r1b-factor", 4 / 3 * (1 - 2**-1.5), 6); guardar("r1b-u", imp("r1b-factor") * math.sqrt(RW), 4)
guardar("r1b-coef", imp("r1b-factor") ** 2, 7); guardar("r1b-ec", imp("r1b-coef") * RW, 2)
assert abs(imp("r1b-ec") - u_mitad**2) < 0.02
guardar("r1b-gmax", RW - imp("r1b-ec"), 2); guardar("r1b-pe", RW / 4, 0)
guardar("r1b-rec", imp("r1b-gmax") - imp("r1b-pe"), 2); guardar("r1b-rec-pct", 100 * imp("r1b-rec") / imp("r1b-pe"), 1)
guardar("r1-veces", imp("r1-rec") / imp("r1b-rec"), 1)
guardar("r1b-var", (RW / 2) ** 2 / 12, 0); guardar("r1b-m", RW - RW / 4, 0)
guardar("r1b-pratt", 0.5 * imp("r1b-var") / (2 * imp("r1b-m")), 2)
# R1.2 utilidad exponencial: la probabilidad de la pérdida
EG, EC_ = 0.0001, 10_000
renglones = []
for q_ in (0.1, 0.5, 0.9):
    s = f"r2-{int(10 * q_)}"
    guardar(s + "-pe", q_ * EC_, 0); guardar(s + "-var", EC_**2 * q_ * (1 - q_), 0)
    guardar(s + "-m", 1 - q_ + q_ * math.exp(EG * EC_), 6)
    guardar(s + "-gmax", math.log(1 - q_ + q_ * math.exp(EG * EC_)) / EG, 2)
    assert abs(imp(s + "-gmax") - math.log(imp(s + "-m")) / EG) < 0.02
    guardar(s + "-rec", imp(s + "-gmax") - imp(s + "-pe"), 2); guardar(s + "-pratt", 0.5 * EG * imp(s + "-var"), 0)
    renglones.append([(q_, 1), (imp(s + "-pe"), 0), (imp(s + "-gmax"), 2), (imp(s + "-rec"), 2), (imp(s + "-pratt"), 0)])
filas("cap01_exp", renglones)
guardar("r2-e", math.e, 6)
# R1.3 el fondo de los taxistas
TN, TC, TQ, TA, TW = 200, 15_000, 0.02, 400, 30_000
guardar("r3-esp", TN * TQ, 0); guardar("r3-pe", TC * TQ, 0); guardar("r3-dt1", TC * math.sqrt(TQ * (1 - TQ)), 0)
guardar("r3-dt", imp("r3-dt1") / math.sqrt(TN), 2)
guardar("r3-fondo", TN * TA, 0); guardar("r3-cubre", math.floor(TN * TA / TC), 0)
guardar("r3-acum", 100 * binom.cdf(math.floor(TN * TA / TC), TN, TQ), 1); guardar("r3-falla", 100 - imp("r3-acum"), 1)
assert abs(imp("r3-falla") - 100 * U.prob_no_alcanza(TN, TQ, TC, TA)) < 0.051
t_k = U.siniestros_cubiertos(TN, TQ, NIVEL)
guardar("r3-k", t_k, 0); guardar("r3-k-acum", 100 * binom.cdf(t_k, TN, TQ), 2); guardar("r3-k1-acum", 100 * binom.cdf(t_k - 1, TN, TQ), 2)
guardar("r3-aporte", TC * t_k / TN, 0); guardar("r3-veces", imp("r3-aporte") / imp("r3-pe"), 2)
guardar("r3-gmax", U.prima_maxima(LOG, TW, [0, TC], [1 - TQ, TQ]), 2)
guardar("r3-rec-parte", TW - U.equivalente_cierto_parte(LOG, TW, TN, TQ, TC) - TC * TQ, 2)
assert imp("r3-aporte") > imp("r3-gmax") > TA
guardar("r3-rec-cent", 100 * imp("r3-rec-parte"), 0); guardar("r3-parte-ec", imp("r3-pe") + imp("r3-rec-parte"), 2); guardar("r3-gana", imp("r3-gmax") - imp("r3-parte-ec"), 2)
guardar("r3-unidad", TC / TN, 0); guardar("r3-corto", 100 - imp("r3-k-acum"), 2)
guardar("r3-pois-5", 100 * poisson.cdf(5, TN * TQ), 1); guardar("r3-pois-9", 100 * poisson.cdf(9, TN * TQ), 1)
# R1.4 tres riesgos con la misma pérdida esperada
ZONA = [("A", 1_000, 0.5), ("B", 5_000, 0.1), ("C", 80_000, 0.00625)]
guardar("r4-G", bruta(500), 2)
assert imp("r4-G") == imp("co-G")
renglones = []
for nombre, c_, p_ in ZONA:
    assert abs(c_ * p_ - 500) < 1e-9
    gm = U.prima_maxima(LOG, W, [0, c_], [1 - p_, p_])
    guardar(f"r4-{nombre}-gmax", gm, 2); guardar(f"r4-{nombre}-dt", c_ * math.sqrt(p_ * (1 - p_)), 0)
    guardar(f"r4-{nombre}-rec", imp(f"r4-{nombre}-gmax") - 500, 2)
    renglones.append([nombre, (c_, 0), f"${p_:g}$", (imp(f"r4-{nombre}-dt"), 0), (imp(f"r4-{nombre}-gmax"), 2), "Sí" if gm > imp("r4-G") else "No"])
filas("cap01_zona", renglones)
assert imp("r4-A-gmax") < imp("r4-B-gmax") < imp("r4-G") < imp("r4-C-gmax") and imp("r4-B-gmax") == imp("co-gmax")
guardar("r4-C-sobra", imp("r4-C-gmax") - imp("r4-G"), 2)
assert 1.95 < imp("r4-C-gmax") / 500 < 2.05              # "el doble de la pérdida esperada"
for nombre, c_, p_ in (ZONA[0], ZONA[2]):
    guardar(f"r4-{nombre}-var", c_**2 * p_ * (1 - p_), 0); guardar(f"r4-{nombre}-pratt", 0.5 * imp(f"r4-{nombre}-var") / imp("co-m"), 2)
assert imp("r4-A-pratt") == imp("r4-A-rec")
# R1.5 cuánto asegurar
TASA = G / C                                           # precio por dólar asegurado
guardar("r5-tasa", TASA, 7); guardar("r5-dif", imp("r5-tasa") - imp("q40"), 7); guardar("r5-uno", 1 - imp("r5-tasa"), 7)
H_OPT = (W - G) * (TASA - Q40) / (TASA * (1 - TASA))
assert abs(H_OPT - U.retencion_optima(LOG, W, C, Q40, G)) < 0.5
guardar("r5-h", H_OPT, 0)
assert r_((W - G) * imp("r5-dif") / (imp("r5-tasa") * imp("r5-uno"))) == imp("r5-h")       # la misma cuenta, con las cifras impresas
ec_h = lambda h: U.equivalente_cierto_retencion(LOG, W, C, Q40, G, h)
SIN_SEGURO = ec_h(C)
assert abs(SIN_SEGURO - (W - GMAX)) < 1e-6
renglones = []
for h in (0, 20_000, imp("r5-h"), 60_000, C):
    s = f"r5-{int(h)}" if h not in (imp("r5-h"),) else "r5-opt"
    guardar(s + "-prima", G * (C - h) / C, 2); guardar(s + "-ec", ec_h(h), 2); guardar(s + "-gana", imp(s + "-ec") - r_(SIN_SEGURO, 2), 2)
    renglones.append([(h, 0), (C - h, 0), (imp(s + "-prima"), 2), (imp(s + "-ec"), 2), (imp(s + "-gana"), 2)])
filas("cap01_retencion", renglones)
guardar("r5-cubre", C - imp("r5-h"), 0); guardar("r5-cubre-pct", 100 * (C - imp("r5-h")) / C, 0)
guardar("r5-mejora", imp("r5-opt-ec") - imp("r5-0-ec"), 2)
assert all(ec_h(imp("r5-h")) >= ec_h(h) for h in np.linspace(0, C, 801))
assert abs(U.retencion_optima(LOG, W, C, Q40, C * Q40)) < 1.0              # con la prima pura se asegura todo
guardar("r5-A", W - G, 2)
# R1.6 cien agricultores del mismo valle
P_GEN, P_LOC, VN = 0.10, 1 / 6, 100
assert abs(P_GEN + (1 - P_GEN) * P_LOC - AP) < 1e-12
guardar("r6-ambas", P_GEN + (1 - P_GEN) * P_LOC**2, 3); guardar("r6-cov", imp("r6-ambas") - AP**2, 4); guardar("r6-var", AP * (1 - AP), 4)
CORR_V = (P_GEN + (1 - P_GEN) * P_LOC**2 - AP**2) / (AP * (1 - AP))
assert abs(CORR_V - 1 / 3) < 1e-12 and abs(imp("r6-cov") / imp("r6-var") - 1 / 3) < 1e-9
guardar("r6-factor", math.sqrt(CORR_V + (1 - CORR_V) / VN), 4); guardar("r6-dt", imp("ag-dt") * math.sqrt(CORR_V + (1 - CORR_V) / VN), 0)
guardar("r6-dt-indep", imp("ag-dt") / math.sqrt(VN), 0); guardar("r6-piso", 100 * math.sqrt(CORR_V), 1)
k = np.arange(VN + 1)
ec_valle = math.exp(P_GEN * math.log(AW - AC) + (1 - P_GEN) * float((binom.pmf(k, VN, P_LOC) * np.log(AW - AC * k / VN)).sum()))
EC_LOCAL = U.equivalente_cierto_parte(LOG, AW, VN, P_LOC, AC)                # los años sin la gran inundación
guardar("r6-ec-local", EC_LOCAL, 2)
assert abs(ec_valle - (AW - AC) ** P_GEN * EC_LOCAL ** (1 - P_GEN)) < 1e-6
guardar("r6-ec", ec_valle, 2); guardar("r6-gana", imp("r6-ec") - imp("ag-ec"), 2)
guardar("r6-ec-indep", U.equivalente_cierto_parte(LOG, AW, VN, AP, AC), 2); guardar("r6-gana-indep", imp("r6-ec-indep") - imp("ag-ec"), 2)
VALLES = 25
guardar("r6-factor25", imp("r6-factor") / math.sqrt(VALLES), 5)
guardar("r6-dt25", imp("ag-dt") * math.sqrt((CORR_V + (1 - CORR_V) / VN) / VALLES), 0)
assert r_(imp("r6-factor25") * imp("ag-dt")) == imp("r6-dt25")
ec25 = 0.0                                             # 25 valles de 100: se suman los valles inundados y, en los demás, las pérdidas locales
for j in range(VALLES + 1):
    n_loc = VN * (VALLES - j)
    kk = np.arange(n_loc + 1)
    ec25 += binom.pmf(j, VALLES, P_GEN) * float((binom.pmf(kk, n_loc, P_LOC) * np.log(AW - AC * (VN * j + kk) / (VN * VALLES))).sum())
guardar("r6-ec25", math.exp(ec25), 2); guardar("r6-gana25", imp("r6-ec25") - imp("ag-ec"), 2)
guardar("r6-tope", AW - AP * AC - imp("ag-ec"), 2)
assert imp("r6-gana") < imp("r6-gana25") < imp("r6-gana-indep") < imp("r6-tope")

# ------------------------------------------------------------------ 1.9 problemas propuestos
# pérdida uniforme entre 0 y 15,000, con 20,000 y utilidad logarítmica
ua, ub = RW - 15_000, RW
u_log = ((ub * math.log(ub) - ub) - (ua * math.log(ua) - ua)) / (ub - ua)
guardar("p-un-u", u_log, 4); guardar("p-un-ec", math.exp(u_log), 2); guardar("p-un-gmax", RW - imp("p-un-ec"), 2); guardar("p-un-pe", 7_500, 0)
guardar("p-un-rec-pct", 100 * (imp("p-un-gmax") / 7_500 - 1), 1)
# San Petersburgo
guardar("p-sp-ec", math.exp(2 * math.log(2)), 0); guardar("p-sp-tope", 20 + 2**20 * 2.0**-20, 0)
sp_log = math.log(2) * (sum(k_ / 2**k_ for k_ in range(1, 21)) + 20 / 2**20)
guardar("p-sp-ec-tope", math.exp(sp_log), 2)
# deducible: 60,000, daño menor de 2,000 (0.15) o grave de 30,000 (0.05); la aseguradora cobra un 35 % más de lo que espera pagar
DW, DREC, DPER, DPRO = 60_000, ZP, [0, 2_000, 30_000], [0.80, 0.15, 0.05]
guardar("p-de-pe", sum(p * z for z, p in zip(DPER, DPRO)), 0)
guardar("p-de-sin", U.equivalente_cierto(LOG, DW, DPER, DPRO), 2)
guardar("p-de-prima", DREC * imp("p-de-pe"), 0); guardar("p-de-todo", DW - imp("p-de-prima"), 2)
DED = 2_000
guardar("p-de-pe-ded", sum(p * max(z - DED, 0) for z, p in zip(DPER, DPRO)), 0); guardar("p-de-prima-ded", DREC * imp("p-de-pe-ded"), 0)
guardar("p-de-ded", U.equivalente_cierto(LOG, DW, [min(z, DED) for z in DPER], DPRO, imp("p-de-prima-ded")), 2)
guardar("p-de-queda", DW - imp("p-de-prima-ded"), 0); guardar("p-de-queda2", DW - imp("p-de-prima-ded") - DED, 0)
guardar("p-de-gana", imp("p-de-ded") - imp("p-de-sin"), 2)
assert imp("p-de-ded") > imp("p-de-sin") > imp("p-de-todo")
# con el programa: la fila de 5,000 socios
F5 = FONDO[5_000]
guardar("p-cd-esp", F5["esp"], 2); guardar("p-cd-dt", F5["dt"], 2); guardar("p-cd-rec", F5["rec"], 4); guardar("p-cd-k", F5["k"], 0)
guardar("p-cd-aporte", F5["aporte"], 0); guardar("p-cd-veces", F5["veces"], 2)

N.escribir()
if __name__ == "__main__":
    for clave, v in N.V.items():
        print(f"{clave:18s} {v}")

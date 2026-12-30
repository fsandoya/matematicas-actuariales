"""Calcula todos los números que imprime el capítulo 11 y los guarda como \\valor{clave}."""
import math

import numpy as np
from scipy.optimize import brentq

from cap06_numeros import C, G0, GANA, G_T, H, I, M, MORT, PLAZO, TEMP, X
from cap07_numeros import PB0, PB1, PB2, V_T
from comun import Numeros, filas
from primas import valor_presente
from valoracion import Medicion, agregar, flujos, margen_riesgo, mejor_estimacion, renta_vitalicia

N = Numeros("cap11")
guardar = N.guardar
imp = N.__getitem__                                    # el número tal como queda impreso
r = round

# ------------------------------------------------------------------ hipótesis del capítulo (hipotéticas, como dice el texto)
TASA = GANA                                            # tasa de descuento de mercado: 5 %
MARGEN = 0.10                                          # aumento de mortalidad con que se calcula el ajuste del riesgo
NT, NR = 10_000, 1_000                                 # temporales y rentas de la aseguradora
XR, PRIMA_R = 65, 60_000                               # la renta del capítulo 5
PEN = PRIMA_R / renta_vitalicia(M, XR, 1.0, 1.0, I)[0]
ACTIVOS, PLAZO_A = 62e6, 5                             # activos a valor de mercado, en bonos sin cupón a cinco años
CH_MORT, CH_LONG, CH_INT = 0.15, 0.20, 0.01            # choques: mortalidad, longevidad y tasa de interés
CORR_ML, CORR_MV = -0.25, 0.25                         # correlaciones: mortalidad con longevidad, mercado con vida
COC, FACTOR, SUELO, COC_ANT = 0.0475, 0.96, 0.5, 0.06  # costo de capital: regla vigente desde 2027 y regla anterior
n = PLAZO
k_ = np.arange(n + 1.0)
des = (1 + TASA) ** -k_

guardar("G", G_T, 2); guardar("nt", NT, 0); guardar("nr", NR, 0); guardar("mort", 100 * MORT, 0); guardar("tasa", 100 * TASA, 0); guardar("margen", 100 * MARGEN, 0)
guardar("mort-ar", 100 * MORT * (1 + MARGEN), 0)

MED = Medicion(TEMP, G_T, G0, MORT, MARGEN, TASA)
q, prima, gastos, siniestros = flujos(TEMP, G_T, G0, MORT)
vig = MED.vigor
B = mejor_estimacion(TEMP, G_T, G0, MORT, TASA)       # por póliza en vigor
lib_ar = np.concatenate([[0.0], MED.AR[:-1] * (1 + TASA) - MED.AR[1:]])
assert np.allclose(MED.resultado[1:], MED.liberado[1:] + lib_ar[1:])          # si todo ocurre como se espera, el resultado es lo liberado
assert abs(valor_presente(MED.resultado[1:], TASA) + MED.ME[0]) < 1e-8        # y su valor presente es el beneficio esperado

# ------------------------------------------------------------------ el caso: tres cifras para las mismas pólizas
guardar("caso-vigor", NT * vig[1], 0); guardar("caso-reserva", V_T[1], 0); guardar("caso-reserva-m", NT * vig[1] * V_T[1] / 1e6, 2)
guardar("caso-pura", -PB1["firma"][0], 0); guardar("caso-pura-m", -NT * PB1["firma"][0] / 1e6, 2)
guardar("caso-pasivo", -MED.pasivo[1], 0); guardar("caso-pasivo-m", -NT * MED.pasivo[1] / 1e6, 2)
guardar("caso-res-m", NT * MED.resultado[1] / 1e6, 2)

assert imp("caso-reserva") == 131 and imp("caso-pura") == 244                 # las cifras del capítulo 7
# el flujo del primer año, por póliza emitida, y lo que cada norma le resta
guardar("caso-gastos-1", gastos[0], 2); guardar("caso-sin-1", siniestros[0], 2)
flujo1 = (G_T - gastos[0]) * (1 + TASA) - siniestros[0]
assert abs(flujo1 - PB0["firma"][0]) < 1e-9
guardar("caso-flujo-2", -flujo1, 2); guardar("caso-res-2", MED.resultado[1], 2); guardar("caso-pasivo-2", -MED.pasivo[1], 2)
guardar("caso-res-local", vig[1] * V_T[1], 2)                               # reserva de prima pura por póliza emitida
assert abs(-imp("caso-flujo-2") - imp("caso-res-local") - PB1["firma"][0]) < 0.01
assert abs(-imp("caso-flujo-2") + imp("caso-pasivo-2") - imp("caso-res-2")) < 0.011

# ------------------------------------------------------------------ 11.2 mejor estimación y ajuste del riesgo
vp_primas = (vig[:n] * prima * des[:n]).sum(); vp_gastos = (vig[:n] * gastos * des[:n]).sum(); vp_sin = (vig[:n] * siniestros * des[1:]).sum()
assert abs(vp_sin + vp_gastos - vp_primas - MED.ME[0]) < 1e-8
guardar("vp-primas", vp_primas, 0); guardar("vp-gastos", vp_gastos, 0); guardar("vp-sin", vp_sin, 0); guardar("me0", -MED.ME[0], 0)
assert imp("vp-sin") + imp("vp-gastos") - imp("vp-primas") == -imp("me0")
ME99 = mejor_estimacion(TEMP, G_T, G0, MORT * (1 + MARGEN), TASA)
guardar("me0-99", -ME99[0], 0); guardar("ar0", MED.AR[0], 0); guardar("fc0", -(MED.ME[0] + MED.AR[0]), 0)
assert imp("me0") - imp("me0-99") == imp("ar0") and imp("fc0") == imp("me0-99")
        # con la mortalidad de la tabla: la cifra del capítulo 6


# ------------------------------------------------------------------ 11.3 el margen de servicio contractual
guardar("msc0-2", MED.MSC[0], 2)
unidades = NT * vig[:n].sum()
guardar("unidades", unidades, 0)
guardar("msc-con-1", (1 + TASA) * imp("msc0-2"), 2)
guardar("lib-1", MED.liberado[1], 2); guardar("msc1-2", MED.MSC[1], 2)
assert abs(imp("msc-con-1") * NT / imp("unidades") - imp("lib-1")) < 0.005 and abs(imp("msc-con-1") - imp("lib-1") - imp("msc1-2")) < 0.0051
guardar("ar0-2", MED.AR[0], 2); guardar("ar1-2", MED.AR[1], 2); guardar("ar-lib-1", lib_ar[1], 2); guardar("res-1", MED.resultado[1], 2)
guardar("ar-con-1", (1 + TASA) * imp("ar0-2"), 2)
assert abs(imp("ar-con-1") - imp("ar1-2") - imp("ar-lib-1")) < 0.0051
assert abs(imp("ar0-2") * (1 + TASA) - imp("ar1-2") - imp("ar-lib-1")) < 0.0051 and abs(imp("lib-1") + imp("ar-lib-1") - imp("res-1")) < 0.0051
MARCAS = (0, 1, 4, 10, 15, 20)
filas("cap11_medicion", [[(t, 0), (MED.ME[t], 0), (MED.AR[t], 0), (MED.MSC[t], 0), (MED.pasivo[t], 0)] +
                         ([(MED.resultado[t], 0), (PB1["firma"][t - 1], 0)] if t else ["", ""]) for t in MARCAS])
for t in MARCAS:                                                              # las filas del cuadro suman bien con las cifras impresas
    assert r(MED.ME[t]) + r(MED.AR[t]) + r(MED.MSC[t]) == r(MED.pasivo[t]), t
guardar("res-20", MED.resultado[n], 0); guardar("res-1-0", MED.resultado[1], 0)
guardar("vp-res", valor_presente(MED.resultado[1:], TASA), 0); guardar("vp10-niif", valor_presente(MED.resultado[1:], 0.10), 0)
guardar("vp10-pura", valor_presente(PB1["firma"], 0.10), 0)
guardar("pasivo-max", MED.pasivo.max(), 0); guardar("pasivo-max-anio", int(MED.pasivo.argmax()), 0)



# ------------------------------------------------------------------ 11.4 el capital de solvencia
def me_total(tasa, mort_t=MORT, mort_r=1.0):
    """Mejor estimación de la aseguradora, en dólares: temporales recién emitidos y rentas con la prima ya cobrada."""
    return NT * mejor_estimacion(TEMP, G_T, G0, mort_t, tasa)[0], NR * renta_vitalicia(M, XR, PEN, mort_r, tasa)[0]


ME_T, ME_R = me_total(TASA)
guardar("pen", PEN, 0); guardar("activos", ACTIVOS / 1e6, 0); guardar("plazo-a", PLAZO_A, 0)
guardar("me-t", -ME_T / 1e6, 2); guardar("me-r", ME_R / 1e6, 2); guardar("me-r-pol", ME_R / NR, 0)
guardar("me0-2", -MED.ME[0], 2); guardar("me-total", (ME_T + ME_R) / 1e6, 2)
assert r((NR * imp("me-r-pol") - NT * imp("me0-2")) / 1e6, 2) == imp("me-total")          # la cuenta que muestra el texto, póliza por póliza
guardar("ch-mort", 100 * CH_MORT, 0); guardar("ch-long", 100 * CH_LONG, 0); guardar("corr-ml", abs(CORR_ML), 2); guardar("corr-mv", CORR_MV, 2)
CS_MORT = me_total(TASA, mort_t=MORT * (1 + CH_MORT))[0] - ME_T
CS_LONG = me_total(TASA, mort_r=1 - CH_LONG)[1] - ME_R
guardar("mort-pol", CS_MORT / NT, 0); guardar("long-pol", CS_LONG / NR, 0); guardar("cs-mort", CS_MORT / 1e6, 2); guardar("cs-long", CS_LONG / 1e6, 2)
assert r(NT * imp("mort-pol") / 1e6, 2) == imp("cs-mort") and r(NR * imp("long-pol") / 1e6, 2) == imp("cs-long")
VIDA = [[1.0, CORR_ML], [CORR_ML, 1.0]]
CS_VIDA = agregar([CS_MORT, CS_LONG], VIDA)
guardar("cs-vida", CS_VIDA / 1e6, 2); guardar("cs-vida-suma", imp("cs-mort") + imp("cs-long"), 2)
assert r(agregar([imp("cs-mort"), imp("cs-long")], VIDA), 2) == imp("cs-vida")
# tasa de interés: lo que se pierde si la tasa baja o sube un punto
def perdida_tasa(cambio, activos=ACTIVOS, plazo=PLAZO_A):
    t2 = TASA + cambio
    sube_me = sum(me_total(t2)) - (ME_T + ME_R)
    sube_activos = activos * (((1 + TASA) / (1 + t2)) ** plazo - 1)
    return sube_me - sube_activos, sube_me, sube_activos


baja, baja_me, baja_act = perdida_tasa(-CH_INT)
sube, sube_me, sube_act = perdida_tasa(CH_INT)
bt, br = me_total(TASA - CH_INT)
guardar("int-r", (br - ME_R) / 1e6, 2); guardar("int-t", (bt - ME_T) / 1e6, 2); guardar("int-me", baja_me / 1e6, 2); guardar("int-act", baja_act / 1e6, 2)
guardar("int-factor", ((1 + TASA) / (1 + TASA - CH_INT)) ** PLAZO_A, 4)
assert r(imp("int-r") + imp("int-t"), 2) == imp("int-me") and r(imp("activos") * (imp("int-factor") - 1), 2) == imp("int-act")
CS_INT = max(baja, sube, 0.0)
guardar("cs-int", CS_INT / 1e6, 2); guardar("int-sube", -sube / 1e6, 2)
assert CS_INT == baja and r(imp("int-me") - imp("int-act"), 2) == imp("cs-int")
TOTAL = [[1.0, CORR_MV], [CORR_MV, 1.0]]
CS = agregar([CS_INT, CS_VIDA], TOTAL)
guardar("cs", CS / 1e6, 2); guardar("cs-suma", imp("cs-mort") + imp("cs-long") + imp("cs-int"), 2)
assert r(agregar([imp("cs-int"), imp("cs-vida")], TOTAL), 2) == imp("cs")
guardar("cs-ahorro", imp("cs-suma") - imp("cs"), 2); guardar("cs-ahorro-pct", 100 * (1 - imp("cs") / imp("cs-suma")), 0)
# margen de riesgo: el capital de los riesgos de seguro en cada año futuro
vig_r = np.array([M.tpx(k, XR) for k in range(M.omega - XR + 1)])
B115 = mejor_estimacion(TEMP, G_T, G0, MORT * (1 + CH_MORT), TASA)
R0, R80 = renta_vitalicia(M, XR, PEN, 1.0, TASA), renta_vitalicia(M, XR, PEN, 1 - CH_LONG, TASA)
AÑOS = len(vig_r)
cs_mort_t = np.array([NT * vig[t] * (B115[t] - B[t]) if t <= n else 0.0 for t in range(AÑOS)])
cs_long_t = NR * vig_r * (R80 - R0)
cs_vida_t = np.array([agregar([a, b], VIDA) for a, b in zip(cs_mort_t, cs_long_t)])
assert abs(cs_vida_t[0] - CS_VIDA) < 1e-6
MR = margen_riesgo(cs_vida_t, TASA, COC, FACTOR, SUELO)
MR_ANT = margen_riesgo(cs_vida_t, TASA, COC_ANT)
guardar("coc", 100 * COC, 2); guardar("coc-ant", 100 * COC_ANT, 0); guardar("factor", FACTOR, 2); guardar("suelo", SUELO, 1)
guardar("mr", MR / 1e6, 2); guardar("mr-ant", MR_ANT / 1e6, 2); guardar("mr-suma", MR / COC / 1e6, 2)
assert r(imp("coc") / 100 * imp("mr-suma"), 2) == imp("mr")


guardar("prov", imp("me-total") + imp("mr"), 2)
guardar("fp", imp("activos") - imp("me-total") - imp("mr"), 2)
assert r((ACTIVOS - ME_T - ME_R - MR) / 1e6, 2) == imp("fp")
guardar("ratio", 100 * imp("fp") / imp("cs"), 0)
assert abs(imp("ratio") - 100 * (ACTIVOS - ME_T - ME_R - MR) / CS) < 0.5
guardar("exceso", imp("fp") - imp("cs"), 2)
guardar("mcr-min", 0.25 * imp("cs"), 2); guardar("mcr-max", 0.45 * imp("cs"), 2)

# ------------------------------------------------------------------ 11.5 vigilar las hipótesis
EXP_AÑOS = 5
qt = np.array([H.q(X + k) for k in range(n)])
OCURRIDOS = np.array([15, 18, 15, 17, 19])                                    # fallecimientos observados: datos hipotéticos
expuestos = NT - np.concatenate([[0], np.cumsum(OCURRIDOS)[:-1]])             # pólizas en vigor al empezar cada año: nadie cancela
esp = expuestos * qt[:EXP_AÑOS]                                               # fallecimientos esperados con la tabla
for e, q_ in zip(expuestos, qt[:EXP_AÑOS]):                                   # cada fila sale también de los datos impresos
    assert r(e * r(1000 * q_, 4) / 1000, 2) == r(e * q_, 2), (e, q_)
filas("cap11_experiencia", [[(k + 1, 0), (X + k, 0), (expuestos[k], 0), (1000 * qt[k], 4), (esp[k], 2), (OCURRIDOS[k], 0)] for k in range(EXP_AÑOS)])
ESP, OCU = float(esp.sum()), int(OCURRIDOS.sum())
guardar("exp-esp", ESP, 1); guardar("exp-ocu", OCU, 0); guardar("exp-expuestos", expuestos.sum(), 0)
assert r(sum(r(x, 2) for x in esp), 1) == imp("exp-esp")
R_ = OCU / ESP
guardar("exp-R", R_, 3); guardar("exp-esp-hip", MORT * ESP, 1)
assert r(imp("exp-ocu") / imp("exp-esp"), 3) == imp("exp-R") and r(MORT * imp("exp-esp"), 1) == imp("exp-esp-hip")

fac = math.exp(1.96 / math.sqrt(OCU))
guardar("exp-fac", fac, 3); guardar("exp-lo", imp("exp-R") / imp("exp-fac"), 2); guardar("exp-hi", imp("exp-R") * imp("exp-fac"), 2)
assert abs(imp("exp-lo") - R_ / fac) < 0.005 and abs(imp("exp-hi") - R_ * fac) < 0.005
PLENA = (1.96 / 0.05) ** 2
guardar("exp-plena", PLENA, 0); guardar("exp-Z", math.sqrt(OCU / imp("exp-plena")), 3)
guardar("exp-nueva", imp("exp-Z") * imp("exp-R") + (1 - imp("exp-Z")) * MORT, 3); guardar("exp-1Z", 1 - imp("exp-Z"), 3)
assert abs(imp("exp-nueva") - (math.sqrt(OCU / PLENA) * R_ + (1 - math.sqrt(OCU / PLENA)) * MORT)) < 0.0006
guardar("exp-por-anio", OCU / EXP_AÑOS, 0); guardar("exp-anios", imp("exp-plena") / imp("exp-por-anio"), 0)

# ================================================================== problemas resueltos
# 1. la renta de la mujer de 65 años
a5 = renta_vitalicia(M, XR, 1.0, 1.0, TASA)[0]
guardar("r1-valor", PEN * a5, 0); guardar("r1-me", PRIMA_R - imp("r1-valor"), 0)
MARGEN_R = 0.10                                                                # mortalidad un 10 % menor para el ajuste
r1_ar = PEN * (renta_vitalicia(M, XR, 1.0, 1 - MARGEN_R, TASA)[0] - a5)
guardar("r1-ar", r1_ar, 0); guardar("r1-msc", imp("r1-me") - imp("r1-ar"), 0); guardar("r1-estres", PEN * a5 + r1_ar, 0)
assert imp("r1-estres") - imp("r1-valor") == imp("r1-ar") and abs(imp("r1-msc") - (PRIMA_R - PEN * a5 - r1_ar)) < 1.01
r1_ar4 = PEN * (renta_vitalicia(M, XR, 1.0, 1 - MARGEN_R, I)[0]) - PRIMA_R
guardar("r1-ar4", r1_ar4, 0)
pagos = vig_r.sum()                                                            # pagos esperados: una unidad de cobertura por cada uno
guardar("r1-pagos", pagos, 2); guardar("r1-lib", (1 + TASA) * imp("r1-msc") / imp("r1-pagos"), 0)
guardar("r1-msc-pct", 100 * imp("r1-msc") / PRIMA_R, 1)

# 2. una prima con descuento
DESC = 0.05
G2 = G_T * (1 - DESC)
M2 = Medicion(TEMP, G2, G0, MORT, MARGEN, TASA)
guardar("r2-desc", 100 * DESC, 0); guardar("r2-G", G2, 2); guardar("r2-me", -M2.ME[0], 2); guardar("r2-ar", M2.AR[0], 2); guardar("r2-fc", M2.ME[0] + M2.AR[0], 2)
assert abs(imp("r2-ar") - imp("r2-me") - imp("r2-fc")) < 0.0051 and M2.perdida > 0 and M2.MSC.max() == 0
guardar("r2-perdida-m", NT * M2.perdida / 1e6, 2); guardar("r2-res-1", M2.resultado[1], 2); guardar("r2-res-20", M2.resultado[n], 2)
guardar("r2-vp-pos", valor_presente(M2.resultado[1:], TASA), 2)
assert abs(imp("r2-vp-pos") - imp("r2-fc") - imp("r2-me")) < 0.011 and abs(imp("r2-vp-pos") - imp("r2-ar")) < 0.0051
fc = lambda G: (lambda m: m[0])(mejor_estimacion(TEMP, G, G0, MORT * (1 + MARGEN), TASA))
G_LIM = brentq(fc, 250, 400)
guardar("r2-por-dolar", (fc(G_T) - fc(G_T + 1)), 2)                           # lo que baja el valor de los flujos por cada dólar de prima
guardar("r2-baja", imp("msc0-2") / imp("r2-por-dolar"), 2); guardar("r2-Glim", imp("G") - imp("r2-baja"), 2); guardar("r2-desc-lim", 100 * imp("r2-baja") / imp("G"), 1)
assert abs(imp("r2-Glim") - G_LIM) < 0.01

# 3. la hipótesis de mortalidad empeora
T3 = 5
def cambio(nueva):
    Bn = mejor_estimacion(TEMP, G_T, G0, nueva, TASA)
    Bn_ar = mejor_estimacion(TEMP, G_T, G0, nueva * (1 + MARGEN), TASA)
    d_me = vig[T3] * (Bn[T3] - B[T3])
    d_ar = vig[T3] * ((Bn_ar[T3] - Bn[T3]) - (ME99[T3] - B[T3]))
    return d_me, d_ar


guardar("r3-anio", T3, 0); guardar("r3-msc", MED.MSC[T3], 2)
for clave, nueva in (("92", 0.92), ("95", 0.95)):
    d_me, d_ar = cambio(nueva)
    guardar(f"r3-me-{clave}", d_me, 2); guardar(f"r3-ar-{clave}", d_ar, 2); guardar(f"r3-d-{clave}", imp(f"r3-me-{clave}") + imp(f"r3-ar-{clave}"), 2)
    assert abs(imp(f"r3-d-{clave}") - d_me - d_ar) < 0.011
guardar("r3-msc-92", imp("r3-msc") - imp("r3-d-92"), 2); guardar("r3-perdida", imp("r3-d-95") - imp("r3-msc"), 2)
assert imp("r3-msc-92") > 0 and imp("r3-perdida") > 0
guardar("r3-perdida-m", NT * imp("r3-perdida") / 1e6, 2)
guardar("r3-limite", 100 * brentq(lambda m: sum(cambio(m)) - MED.MSC[T3], 0.90, 1.0), 1)
guardar("r3-lib-antes", MED.liberado[T3 + 1], 2)
guardar("r3-lib-92", imp("r3-msc-92") * (1 + TASA) * vig[T3] / vig[T3:n].sum(), 2)
guardar("r3-unid", vig[T3:n].sum() / vig[T3], 2)

# 4. el margen por el costo de capital de un temporal
cs1 = vig * (B115 - B)                                                        # capital por mortalidad, por póliza emitida
guardar("r4-cs-max", cs1.max(), 0); guardar("r4-cs-max-anio", int(cs1.argmax()), 0)
filas("cap11_costo", [[(t, 0), (cs1[t], 0), ((1 + TASA) ** -(t + 1), 4), (max(FACTOR ** t, SUELO), 4)] for t in (0, 1, 4, 10, 15, 19)])
suma_ant = float((cs1[:n] / (1 + TASA) ** (np.arange(n) + 1)).sum())
suma_nue = float((np.maximum(FACTOR ** np.arange(n), SUELO) * cs1[:n] / (1 + TASA) ** (np.arange(n) + 1)).sum())
guardar("r4-suma-ant", suma_ant, 0); guardar("r4-suma", suma_nue, 0)
guardar("r4-mr-ant", COC_ANT * imp("r4-suma-ant"), 0); guardar("r4-mr", COC * imp("r4-suma"), 0)
assert abs(imp("r4-mr-ant") - margen_riesgo(cs1[:n], TASA, COC_ANT)) < 0.51 and abs(imp("r4-mr") - margen_riesgo(cs1[:n], TASA, COC, FACTOR, SUELO)) < 0.51
guardar("r4-baja", 100 * (1 - imp("r4-mr") / imp("r4-mr-ant")), 0); guardar("r4-mr-m", NT * margen_riesgo(cs1[:n], TASA, COC, FACTOR, SUELO) / 1e6, 2)

# 5. cuántas rentas conviene vender
long1 = CS_LONG / NR
vida = lambda rentas: agregar([imp("cs-mort"), rentas * imp("long-pol") / 1e6], VIDA)
guardar("r5-n", imp("cs-mort") * 1e6 / (4 * imp("long-pol")), 0); guardar("r5-igual", imp("cs-mort") * 1e6 / (2 * imp("long-pol")), 0)
guardar("r5-long", imp("cs-mort") / 4, 2); guardar("r5-min", vida(imp("r5-n")), 2); guardar("r5-ahorro", imp("cs-mort") - imp("r5-min"), 2)
guardar("r5-2000", vida(2_000), 2); guardar("r5-raiz", math.sqrt(15 / 16), 4)
assert abs(imp("r5-min") - imp("cs-mort") * math.sqrt(15 / 16)) < 0.006 and abs(vida(imp("r5-igual")) - imp("cs-mort")) < 0.01
assert abs(imp("r5-n") - CS_MORT / (4 * long1)) < 1 and abs(imp("r5-igual") - CS_MORT / (2 * long1)) < 1

# 6. el capital por tasa de interés y el calce
for plazo in (9, 11):
    b_, s_ = perdida_tasa(-CH_INT, plazo=plazo)[0], perdida_tasa(CH_INT, plazo=plazo)[0]
    tot = agregar([max(b_, s_, 0.0), CS_VIDA], TOTAL)
    guardar(f"r6-sube-{plazo}", s_ / 1e6, 2); guardar(f"r6-cs-{plazo}", tot / 1e6, 2)
    if plazo == 9:
        guardar("r6-baja-9", b_ / 1e6, 2); guardar("r6-ratio-9", 100 * (ACTIVOS - ME_T - ME_R - MR) / tot, 0)
    else:
        assert s_ > b_ and s_ > 0                                              # con bonos a 11 años se pierde cuando las tasas suben
act9_baja = ACTIVOS * (((1 + TASA) / (1 + TASA - CH_INT)) ** 9 - 1); act9_sube = ACTIVOS * (1 - ((1 + TASA) / (1 + TASA + CH_INT)) ** 9)
guardar("r6-act-baja-9", act9_baja / 1e6, 2); guardar("r6-act-sube-9", act9_sube / 1e6, 2)
guardar("r6-me-sube", -sube_me / 1e6, 2); guardar("r6-me-baja", baja_me / 1e6, 2)
# duración en dólares: el plazo con el que los activos suben lo mismo que las obligaciones cuando la tasa se mueve muy poco
h = 1e-5
dme = (sum(me_total(TASA - h)) - sum(me_total(TASA + h))) / (2 * h)            # lo que suben las obligaciones por unidad de tasa
guardar("r6-plazo", dme * (1 + TASA) / ACTIVOS, 1)
guardar("r6-int-9", max(imp("r6-baja-9"), imp("r6-sube-9")), 2)
assert r(imp("r6-me-baja") - imp("r6-act-baja-9"), 2) == imp("r6-baja-9") and r(imp("r6-act-sube-9") - imp("r6-me-sube"), 2) == imp("r6-sube-9")
assert r(imp("activos") * ((1.05 / 1.04) ** 9 - 1), 2) == imp("r6-act-baja-9") and r(imp("activos") * (1 - (1.05 / 1.06) ** 9), 2) == imp("r6-act-sube-9")
assert r(agregar([imp("r6-int-9"), imp("cs-vida")], TOTAL), 2) == imp("r6-cs-9")
guardar("r6-ahorro", imp("cs") - imp("r6-cs-9"), 2)

# 7. la experiencia de cinco años: está en 11.5; aquí, una cartera mayor
E7, D7 = 612.4, 524
R7 = D7 / E7
guardar("r7-esp", E7, 1); guardar("r7-ocu", D7, 0); guardar("r7-R", R7, 3); guardar("r7-fac", math.exp(1.96 / math.sqrt(D7)), 3)
guardar("r7-lo", imp("r7-R") / imp("r7-fac"), 3); guardar("r7-hi", imp("r7-R") * imp("r7-fac"), 3)
guardar("r7-Z", math.sqrt(D7 / imp("exp-plena")), 3); guardar("r7-nueva", imp("r7-Z") * imp("r7-R") + (1 - imp("r7-Z")) * MORT, 3); guardar("r7-1Z", 1 - imp("r7-Z"), 3)
assert imp("r7-hi") < 1 and imp("r7-lo") < MORT < imp("r7-hi")
# efecto de la nueva hipótesis sobre los flujos de cumplimiento del temporal recién emitido
nueva7 = imp("r7-nueva")
d7 = mejor_estimacion(TEMP, G_T, G0, nueva7 * (1 + MARGEN), TASA)[0] - ME99[0]
guardar("r7-fc", -d7, 2); guardar("r7-msc", imp("msc0-2") + imp("r7-fc"), 2)
assert d7 < 0 and abs(imp("r7-msc") - Medicion(TEMP, G_T, G0, nueva7, MARGEN, TASA).MSC[0]) < 0.0051
guardar("r7-veces", D7 / OCU, 0)

# 8. a qué nivel de confianza equivale el ajuste
pr = np.append(vig[:n] * q, vig[n])                                           # fallece en cada año, o llega vivo al final
neto = (prima - gastos) * des[:n]
L = np.append([(C + G0.liquidacion) * des[k + 1] - neto[:k + 1].sum() for k in range(n)], -neto.sum())
media = float((pr * L).sum()); dt = float(np.sqrt((pr * L**2).sum() - media**2))
assert abs(media - MED.ME[0]) < 1e-8
Phi = lambda z: 0.5 * (1 + math.erf(z / math.sqrt(2)))
guardar("r8-dt", dt, 0); guardar("r8-dt-cartera", imp("r8-dt") / math.sqrt(NT), 0)
guardar("r8-z", imp("ar0") / imp("r8-dt-cartera"), 2); guardar("r8-nivel", 100 * Phi(imp("r8-z")), 1)
guardar("r8-error", 100 / math.sqrt(OCU), 1); guardar("r8-ln", 100 * math.log(1 + MARGEN), 1)
guardar("r8-z2", imp("r8-ln") / imp("r8-error"), 2); guardar("r8-nivel2", 100 * Phi(imp("r8-z2")), 0)
guardar("r8-dt-par", imp("ar0") * imp("r8-error") / imp("r8-ln"), 0)
guardar("r8-dt-total", math.sqrt(imp("r8-dt-par") ** 2 + imp("r8-dt-cartera") ** 2), 0)
guardar("r8-z3", imp("ar0") / imp("r8-dt-total"), 2); guardar("r8-nivel3", 100 * Phi(imp("r8-z3")), 0)
guardar("r8-dt-mil", imp("r8-dt") / math.sqrt(1_000), 0); guardar("r8-z-mil", imp("ar0") / imp("r8-dt-mil"), 2); guardar("r8-mil", 100 * Phi(imp("r8-z-mil")), 0)

# ================================================================== ejercicios de sección
# 11.1 el flujo del primer año y las dos maneras de contarlo
assert r((imp("G") - imp("caso-gastos-1")) * (1 + TASA) - imp("caso-sin-1"), 2) == -imp("caso-flujo-2")
assert r(-imp("caso-flujo-2") - imp("caso-res-local")) == -imp("caso-pura") and r(-imp("caso-flujo-2") + imp("caso-pasivo-2"), 2) == imp("caso-res-2")
guardar("x11-neto", imp("G") - imp("caso-gastos-1"), 2); guardar("x11-inv", (1 + TASA) * imp("x11-neto"), 2)
guardar("caso-pura-2", imp("caso-flujo-2") + imp("caso-res-local"), 2)
assert r(imp("x11-inv") - imp("caso-sin-1"), 2) == -imp("caso-flujo-2") and abs(imp("caso-pura-2") + PB1["firma"][0]) < 0.011
# 11.2 la mejor estimación diez años después, con otra tasa y con otro margen
T2 = 10
vp = lambda serie, atraso: float(sum(vig[k] / vig[T2] * serie[k] * des[k - T2 + atraso] for k in range(T2, n)))
guardar("x21-primas", vp(prima, 0), 0); guardar("x21-gastos", vp(gastos, 0), 0); guardar("x21-sin", vp(siniestros, 1), 0)
guardar("x21-me", imp("x21-sin") + imp("x21-gastos") - imp("x21-primas"), 0)
assert abs(imp("x21-me") - B[T2]) < 0.6
b_tabla4 = mejor_estimacion(TEMP, G_T, G0, 1.0, I)[T2]                          # con la base técnica es la reserva de prima bruta
b_90_4 = mejor_estimacion(TEMP, G_T, G0, MORT, I)[T2]
guardar("x21-tabla4", b_tabla4, 0); guardar("x21-90-4", b_90_4, 0)
guardar("x21-por-mort", imp("x21-tabla4") - imp("x21-90-4"), 0); guardar("x21-por-tasa", imp("x21-90-4") - imp("x21-me"), 0)
guardar("x22-me4", -mejor_estimacion(TEMP, G_T, G0, MORT, 0.04)[0], 0); guardar("x22-me6", -mejor_estimacion(TEMP, G_T, G0, MORT, 0.06)[0], 0)
guardar("x23-margen", 5, 0); guardar("x23-me", -mejor_estimacion(TEMP, G_T, G0, MORT * 1.05, TASA)[0], 0)
guardar("x23-ar", imp("me0") - imp("x23-me"), 0); guardar("x23-msc", imp("x23-me"), 0); guardar("x23-mitad", imp("ar0") / 2, 0)
assert abs(imp("x23-ar") - (mejor_estimacion(TEMP, G_T, G0, MORT * 1.05, TASA)[0] - MED.ME[0])) < 0.6
# 11.3 el margen en el segundo año, un grupo a tres años y un descuento del 10 %
guardar("x31-vigor", NT * vig[1], 0); guardar("x31-unid", imp("unidades") - NT, 0)
guardar("x31-con", (1 + TASA) * imp("msc1-2"), 2)
guardar("x31-lib", imp("x31-con") * imp("x31-vigor") / imp("x31-unid"), 2); guardar("x31-msc", imp("x31-con") - imp("x31-lib"), 2)
assert abs(imp("x31-lib") - MED.liberado[2]) < 0.006 and abs(imp("x31-msc") - MED.MSC[2]) < 0.006
saldo, vp3 = 300.0, 0.0
for k in (1, 2, 3):
    con = saldo * (1 + TASA); sale = con / (4 - k); saldo = con - sale; vp3 += sale / (1 + TASA) ** k
    guardar(f"x32-lib-{k}", sale, 2)
assert abs(vp3 - 300) < 1e-9 and abs(saldo) < 1e-9
guardar("x32-msc-1", 300 * 1.05 * 2 / 3, 2)
M10 = Medicion(TEMP, 0.9 * G_T, G0, MORT, MARGEN, TASA)
guardar("x33-G", 0.9 * G_T, 2); guardar("x33-me", -M10.ME[0], 0); guardar("x33-ar", M10.AR[0], 0); guardar("x33-fc", imp("x33-ar") - imp("x33-me"), 0)
assert imp("x33-fc") == r(M10.perdida)
guardar("x33-perdida-m", NT * imp("x33-fc") / 1e6, 2); guardar("x33-espera-m", NT * imp("x33-me") / 1e6, 2)
assert r(NT * M10.perdida / 1e6, 2) == imp("x33-perdida-m") and r(-NT * M10.ME[0] / 1e6, 2) == imp("x33-espera-m")
guardar("x33-ar-m", NT * imp("x33-ar") / 1e6, 2)
assert r(imp("x33-ar-m") - imp("x33-perdida-m"), 2) == imp("x33-espera-m")
# 11.4 agregar tres riesgos, un dividendo y otras correlaciones
c3 = [4.0, 3.0, 2.0]
guardar("x41-cs", agregar(c3, [[1, 0.25, 0], [0.25, 1, 0.5], [0, 0.5, 1]]), 2); guardar("x41-ahorro", sum(c3) - imp("x41-cs"), 2); guardar("x41-raiz", 41, 0)
assert abs(imp("x41-cs") - math.sqrt(41)) < 0.005
guardar("x42-min", 130, 0); guardar("x42-fp", 1.30 * imp("cs"), 2); guardar("x42-div", imp("fp") - imp("x42-fp"), 2)
def ratio_con_dividendo(d):
    """Ratio de solvencia si se reparten d dólares en bonos: bajan los fondos propios y sube el capital por tasa."""
    cap = max(perdida_tasa(-CH_INT, activos=ACTIVOS - d)[0], perdida_tasa(CH_INT, activos=ACTIVOS - d)[0], 0.0)
    return (ACTIVOS - d - ME_T - ME_R - MR) / agregar([cap, CS_VIDA], TOTAL)


guardar("x42-ratio", 100 * ratio_con_dividendo(imp("x42-div") * 1e6), 0)
guardar("x42-div-ex", brentq(lambda d: ratio_con_dividendo(d) - 1.30, 0, 5e6) / 1e6, 2)
assert imp("x42-ratio") < 130 and imp("x42-div-ex") < imp("x42-div")
guardar("x43-cero", agregar([imp("cs-mort"), imp("cs-long")], [[1, 0], [0, 1]]), 2); guardar("x43-uno", imp("cs-mort") + imp("cs-long"), 2)
# 11.5 otra cartera
E5, D5 = 240.0, 204
guardar("x51-esp", E5, 1); guardar("x51-ocu", D5, 0); guardar("x51-R", D5 / E5, 2); guardar("x51-fac", math.exp(1.96 / math.sqrt(D5)), 3)
guardar("x51-lo", imp("x51-R") / imp("x51-fac"), 3); guardar("x51-hi", imp("x51-R") * imp("x51-fac"), 3)
assert imp("x51-hi") < 1 and imp("x51-lo") < 0.9 < imp("x51-hi")
guardar("x52-Z", math.sqrt(D5 / imp("exp-plena")), 3); guardar("x52-nueva", imp("x52-Z") * imp("x51-R") + (1 - imp("x52-Z")) * 0.95, 3); guardar("x52-1Z", 1 - imp("x52-Z"), 3)
# la hoja de Excel
M20 = Medicion(TEMP, G_T, G0, MORT, 0.20, TASA)
guardar("xl-ar20", M20.AR[0], 2); guardar("xl-fc20", M20.ME[0] + M20.AR[0], 2); guardar("xl-res1-20", M20.resultado[1], 2)
assert M20.perdida > 0
guardar("xl-ratio-9", imp("r6-ratio-9"), 0)

# ================================================================== problemas propuestos del final
a6 = renta_vitalicia(M, XR, PEN, 1.0, 0.06)[0]
guardar("x62-valor", a6, 0); guardar("x62-ar", renta_vitalicia(M, XR, PEN, 1 - MARGEN_R, 0.06)[0] - a6, 0)
guardar("x62-me", PRIMA_R - imp("x62-valor"), 0); guardar("x62-msc", imp("x62-me") - imp("x62-ar"), 0); guardar("x62-estres", imp("x62-valor") + imp("x62-ar"), 0)
assert abs(imp("x62-msc") - (PRIMA_R - renta_vitalicia(M, XR, PEN, 1 - MARGEN_R, 0.06)[0])) < 1.01
guardar("x62-con", 1.06 * imp("x62-msc"), 0); guardar("x62-lib", 1.06 * imp("x62-msc") / imp("r1-pagos"), 0); guardar("x62-msc-pct", 100 * imp("x62-msc") / PRIMA_R, 1)
assert abs(imp("x62-lib") - 1.06 * (PRIMA_R - renta_vitalicia(M, XR, PEN, 1 - MARGEN_R, 0.06)[0]) / pagos) < 0.6
caps = np.array([100.0, 80.0, 60.0, 40.0, 20.0])
guardar("x63-ant", margen_riesgo(caps, TASA, COC_ANT), 2); guardar("x63-nue", margen_riesgo(caps, TASA, COC, FACTOR, SUELO), 2)
guardar("x63-suma-ant", margen_riesgo(caps, TASA, 1.0), 2); guardar("x63-suma-nue", margen_riesgo(caps, TASA, 1.0, FACTOR, SUELO), 2)
assert r(COC_ANT * imp("x63-suma-ant"), 2) == imp("x63-ant") and r(COC * imp("x63-suma-nue"), 2) == imp("x63-nue")
for t, c in enumerate(caps):                                                   # los sumandos, para el cuaderno del docente
    guardar(f"x63-d{t}", c / (1 + TASA) ** (t + 1), 3); guardar(f"x63-f{t}", max(FACTOR ** t, SUELO), 4); guardar(f"x63-n{t}", max(FACTOR ** t, SUELO) * c / (1 + TASA) ** (t + 1), 3)
assert r(sum(imp(f"x63-d{t}") for t in range(5)), 2) == imp("x63-suma-ant") and r(sum(imp(f"x63-n{t}") for t in range(5)), 2) == imp("x63-suma-nue")
guardar("x63-baja", 100 * (1 - imp("x63-nue") / imp("x63-ant")), 0)
guardar("x64-mort", imp("cs-mort") * 12.5 / 15, 2); guardar("x64-long", imp("cs-long") * 17.5 / 20, 2)
guardar("x64-vida", agregar([imp("x64-mort"), imp("x64-long")], VIDA), 2)
ics_m = me_total(TASA, mort_t=MORT * 1.125)[0] - ME_T; ics_l = me_total(TASA, mort_r=1 - 0.175)[1] - ME_R   # sin suponer proporcionalidad
guardar("x64-mort-ex", ics_m / 1e6, 2); guardar("x64-long-ex", ics_l / 1e6, 2); guardar("x64-vida-ex", agregar([ics_m, ics_l], VIDA) / 1e6, 2)

if __name__ == "__main__":
    N.escribir()
    print("capítulo 11:", len(N.V), "números")

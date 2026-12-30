"""Crea la hoja de cálculo del capítulo 13, con fórmulas visibles y sin macros."""
from openpyxl.utils import get_column_letter as letra

from cap13_datos import leer_cartera, leer_flotas, leer_triangulo
from comun import Libro
from generales import SEMILLA, simular_flota

N25, N26, CUANTIAS = leer_cartera()
AÑOS, PRIMAS, PAGOS, CONOCIDO = leer_triangulo()
AÑOS_F, COSTO_F, _, _ = leer_flotas()
ACUM = PAGOS.cumsum(axis=1)
ESC, COLS = 1_000, 40                                  # escenarios de la hoja y siniestros que admite cada uno
PSI, R, MED, SIG = 0.15185, 1.2991, 964.93, 1.0101     # los parámetros estimados en el capítulo, tal como se imprimen
L_ = Libro("Capítulo 13. Introducción a los seguros generales", [
    "Todos los datos son ficticios: los fabrica el programa cap13_datos.py (semilla %d)." % SEMILLA,
    "Polizas: los 20,000 vehículos del caso, con sus siniestros de 2025 y de 2026.  Siniestros: la cuantía de los 3,037 siniestros de 2026.",
    "Tarifa: frecuencia, severidad, prima pura y prima bruta (sección 13.1).",
    "Frecuencia: leyes de Poisson y binomial negativa ajustadas al número de siniestros por póliza (sección 13.2).",
    "Severidad: ley lognormal ajustada a las cuantías; deducible y límite, con los datos y con el modelo (sección 13.3).",
    "Cartera: media, desviación estándar y percentiles del costo total de un año, con y sin reaseguro (sección 13.4).",
    f"Sorteos y Simulacion: {ESC:,} años simulados de una flota (sección 13.4). Son los primeros {ESC:,} escenarios de los 20,000 del libro.",
    "Triangulo: reserva de siniestros por chain ladder y por Bornhuetter-Ferguson (sección 13.5).",
    "Credibilidad: prima de credibilidad de ocho flotas y de un conductor (sección 13.6).", "",
    "La hoja redondea donde redondea el texto: las cuantías medias a centavos y los totales a dólares. Así sus resultados coinciden con los impresos.",
    "Las hojas Tarifa, Cartera, Simulacion y la parte del conductor de Credibilidad no leen los datos: llevan escritos los parámetros estimados en "
    "las hojas Frecuencia y Severidad, para que pueda cambiarlos.",
    f"La hoja Simulacion admite hasta {COLS} siniestros por escenario. Si aumenta el número de vehículos, compruebe en la celda E47 que la probabilidad acumulada sigue siendo 1.",
    "Para sortear otros escenarios, escriba =ALEATORIO() en la celda B7 de la hoja Sorteos y =DISTR.NORM.ESTAND.INV(ALEATORIO()) en C7, y copie las fórmulas al resto de la tabla.",
])
hoja, cabecera, entrada, formula = L_.hoja, L_.cabecera, L_.entrada, L_.formula
NEGRITA, CURSIVA = L_.fuente(bold=True), L_.fuente(italic=True, color="595959")


def renglones(ws, lista, col="B"):
    """Renglones «rótulo, fórmula, formato» en las columnas A y B. Devuelve la celda de cada uno por su clave."""
    donde = {}
    for fila, clave, rotulo, valor, formato, dato in lista:
        ws[f"A{fila}"] = rotulo
        (entrada if dato else formula)(ws, f"{col}{fila}", valor, formato)
        donde[clave] = f"{col}{fila}"
    return donde


# ---------------------------------------------------------------- Polizas
ws = hoja("Polizas", "Pólizas de vehículos del caso", "Una fila por póliza. Todas estuvieron en vigor los dos años completos. Datos ficticios.", [10, 15, 15])
cabecera(ws, 5, ["Póliza", "Siniestros en 2025", "Siniestros en 2026"]); ws.row_dimensions[5].height = 30
for f, (a, b) in enumerate(zip(N25, N26), 6):
    ws.cell(f, 1, f - 5); ws.cell(f, 2, int(a)); ws.cell(f, 3, int(b))
ws.freeze_panes = "A6"
ULT_P = 5 + len(N26)
P25, P26 = f"Polizas!$B$6:$B${ULT_P}", f"Polizas!$C$6:$C${ULT_P}"

# -------------------------------------------------------------- Siniestros
ws = hoja("Siniestros", "Siniestros de 2026", "Una fila por siniestro, con lo que costó. La columna D es el logaritmo natural de la cuantía. Datos ficticios.", [11, 10, 12, 14])
cabecera(ws, 5, ["Siniestro", "Póliza", "Cuantía", "Logaritmo de la cuantía"]); ws.row_dimensions[5].height = 30
import csv
from mortalidad import RAIZ
with open(RAIZ / "datos/vehiculos_siniestros.csv", encoding="utf-8") as fh:
    lineas = list(csv.DictReader(fh))
assert [float(x["cuantia"]) for x in lineas] == list(CUANTIAS)
for f, x in enumerate(lineas, 6):
    ws.cell(f, 1, int(x["siniestro"])); ws.cell(f, 2, int(x["poliza"])); ws.cell(f, 3, int(float(x["cuantia"]))).number_format = "#,##0"
    formula(ws, f"D{f}", f"=LN(C{f})", "0.0000")
ws.freeze_panes = "A6"
ULT_S = 5 + len(CUANTIAS)
CU, LG = f"Siniestros!$C$6:$C${ULT_S}", f"Siniestros!$D$6:$D${ULT_S}"

# ------------------------------------------------------------------ Tarifa
ws = hoja("Tarifa", "De los datos a la prima bruta", "Escriba los datos del año y los recargos. Los gastos, el recargo y la utilidad del caso son hipotéticos.", [52, 15, 11])
T_ = renglones(ws, [
    (4, "expo", "Exposición: pólizas-año", len(N26), "#,##0", True), (5, "sin", "Siniestros", int(N26.sum()), "#,##0", True),
    (6, "costo", "Costo de los siniestros", int(CUANTIAS.sum()), "$#,##0", True), (7, "rec", "Recargo de seguridad, sobre la prima pura", 0.07, "0.0%", True),
    (8, "fijos", "Gastos fijos por póliza", 30, "$#,##0.00", True), (9, "var", "Gastos variables, sobre la prima bruta", 0.20, "0.0%", True),
    (10, "util", "Utilidad, sobre la prima bruta", 0.05, "0.0%", True), (11, "cobrada", "Prima cobrada ese año por póliza", 380, "$#,##0.00", True),
    (14, "frec", "Frecuencia", "=B5/B4", "0.00000", False), (15, "sev", "Severidad", "=ROUND(B6/B5,2)", "$#,##0.00", False),
    (16, "pura", "Prima pura", "=ROUND(B6/B4,2)", "$#,##0.00", False), (17, "riesgo", "Prima pura con el recargo de seguridad", "=ROUND(B16*(1+B7),2)", "$#,##0.00", False),
    (18, "bruta", "Prima bruta", "=ROUND((B17+B8)/(1-B9-B10),2)", "$#,##0.00", False),
    (21, "c-pura", "Siniestros esperados (prima pura)", "=B16", "$#,##0.00", False), (22, "c-rec", "Recargo de seguridad", "=B17-B16", "$#,##0.00", False),
    (23, "c-fijos", "Gastos fijos", "=B8", "$#,##0.00", False), (24, "c-var", "Gastos variables", "=B9*B18", "$#,##0.00", False),
    (25, "c-util", "Utilidad", "=B10*B18", "$#,##0.00", False),
    (28, "primas", "Primas", "=B11*B4", "$#,##0", False), (29, "gastos", "Gastos", "=B9*B28+B8*B4", "$#,##0", False),
    (30, "sini", "Siniestralidad: siniestros entre primas", "=B6/B28", "0.0%", False), (31, "gast", "Gastos entre primas", "=B29/B28", "0.0%", False),
    (32, "comb", "Ratio combinado", "=ROUND(B30,3)+ROUND(B31,3)", "0.0%", False), (33, "result", "Resultado técnico", "=B28-B6-B29", "$#,##0", False)])
cabecera(ws, 13, ["Resultados", "Valor"]); cabecera(ws, 20, ["De qué se compone la prima bruta", "Dólares", "Parte"]); cabecera(ws, 27, ["El resultado del año, con la prima cobrada", "Valor"])
for f in range(21, 26):
    formula(ws, f"C{f}", f"=B{f}/$B$18", "0.0%")

# -------------------------------------------------------------- Frecuencia
ws = hoja("Frecuencia", "Número de siniestros por póliza", "Lee la columna C de la hoja Polizas. Compara lo observado con las leyes de Poisson y binomial negativa.", [44, 12, 12, 12, 12, 12, 12, 12])
F_ = renglones(ws, [
    (4, "pol", "Pólizas", f"=COUNT({P26})", "#,##0", False), (5, "sin", "Siniestros", f"=SUM({P26})", "#,##0", False),
    (6, "frec", "Frecuencia: siniestros por póliza", "=B5/B4", "0.00000", False), (7, "var", "Varianza del número de siniestros", f"=ROUND(VAR({P26}),5)", "0.00000", False),
    (8, "r", "r de la binomial negativa: media² / (varianza − media)", "=ROUND(B6^2/(B7-B6),4)", "0.0000", False)])
cabecera(ws, 10, ["Siniestros en el año", "Pólizas observadas", "Probabilidad, Poisson", "Pólizas esperadas", "Probabilidad, binomial negativa", "Pólizas esperadas",
                  "(obs − esp)² / esp, Poisson", "(obs − esp)² / esp, binomial negativa"])
ws.row_dimensions[10].height = 60
for k in range(3):
    f = 11 + k
    ws[f"A{f}"] = k; ws[f"A{f}"].alignment = L_.derecha
    formula(ws, f"B{f}", f"=COUNTIF({P26},A{f})", "#,##0")
    formula(ws, f"C{f}", f"=POISSON(A{f},$B$6,0)", "0.00000")
    formula(ws, f"E{f}", "=($B$8/($B$8+$B$6))^$B$8" if k == 0 else f"=E{f - 1}*($B$8+A{f}-1)/A{f}*$B$6/($B$8+$B$6)", "0.00000")
ws["A14"] = "3 o más"; ws["A14"].alignment = L_.derecha
formula(ws, "B14", "=B4-SUM(B11:B13)", "#,##0"); formula(ws, "C14", "=1-SUM(C11:C13)", "0.00000"); formula(ws, "E14", "=1-SUM(E11:E13)", "0.00000")
for f in range(11, 15):
    formula(ws, f"D{f}", f"=$B$4*C{f}", "#,##0.0"); formula(ws, f"F{f}", f"=$B$4*E{f}", "#,##0.0")
    formula(ws, f"G{f}", f"=(B{f}-D{f})^2/D{f}", "0.00"); formula(ws, f"H{f}", f"=(B{f}-F{f})^2/F{f}", "0.00")
ws["A15"] = "Suma: distancia ji cuadrado"; formula(ws, "G15", "=SUM(G11:G14)", "0.00"); formula(ws, "H15", "=SUM(H11:H14)", "0.00")
ws["A15"].font = ws["G15"].font = ws["H15"].font = NEGRITA
ws["A17"] = "Pólizas con dos o más siniestros"
formula(ws, "B17", "=(B13+B14)/B4", "0.00%"); formula(ws, "C17", "=C13+C14", "0.00%"); formula(ws, "E17", "=E13+E14", "0.00%")

# --------------------------------------------------------------- Severidad
ws = hoja("Severidad", "Cuantía de los siniestros", "Lee la hoja Siniestros. Escriba el deducible y el límite: la hoja los aplica a los datos y al modelo lognormal.", [54, 15, 15])
S_ = renglones(ws, [
    (4, "n", "Siniestros", f"=COUNT({CU})", "#,##0", False), (5, "costo", "Costo total", f"=SUM({CU})", "$#,##0", False),
    (6, "sev", "Severidad: costo medio de un siniestro", "=ROUND(B5/B4,2)", "$#,##0.00", False), (7, "dt", "Desviación estándar de las cuantías", f"=STDEV({CU})", "$#,##0.00", False),
    (8, "mediana-datos", "Mediana de las cuantías", f"=MEDIAN({CU})", "$#,##0", False), (9, "log-media", "Media de los logaritmos", f"=ROUND(AVERAGE({LG}),5)", "0.00000", False),
    (10, "mediana", "Mediana del modelo lognormal", "=ROUND(EXP(B9),2)", "$#,##0.00", False), (11, "sigma", "Sigma: desviación estándar de los logaritmos", f"=ROUND(STDEV({LG}),4)", "0.0000", False),
    (12, "media", "Media del modelo", "=ROUND(B10*EXP(B11^2/2),2)", "$#,##0.00", False),
    (13, "dt-m", "Desviación estándar del modelo", "=ROUND(B10*EXP(B11^2/2)*SQRT(EXP(B11^2)-1),2)", "$#,##0.00", False),
    (15, "ded", "Deducible", 500, "$#,##0", True), (16, "lim", "Límite por siniestro", 10_000, "$#,##0", True)])
cabecera(ws, 18, ["Efecto del deducible y del límite", "Con los datos", "Con el modelo"])
z = lambda c: f"LN({c}/$B$10)/$B$11"
limitada_datos = lambda c: f'=ROUND((SUMIF({CU},"<="&{c})+{c}*COUNTIF({CU},">"&{c}))/$B$4,2)'
limitada_modelo = lambda c: f"=ROUND($B$10*EXP($B$11^2/2)*NORMSDIST({z(c)}-$B$11)+{c}*(1-NORMSDIST({z(c)})),2)"
for f, clave, rotulo, datos, modelo, formato in (
        (19, "pagan", "Siniestros que superan el deducible", f'=COUNTIF({CU},">"&B15)/B4', f"=1-NORMSDIST({z('B15')})", "0.0%"),
        (20, "lim-d", "Costo medio hasta el deducible", limitada_datos("B15"), limitada_modelo("B15"), "$#,##0.00"),
        (21, "costo-d", "Costo medio de un siniestro con el deducible", "=B6-B20", "=B12-C20", "$#,##0.00"),
        (22, "baja", "Rebaja del costo que da el deducible", "=B20/B6", "=C20/B12", "0.0%"),
        (23, "supera-l", "Siniestros que superan el límite", f'=COUNTIF({CU},">"&B16)/B4', f"=1-NORMSDIST({z('B16')})", "0.00%"),
        (24, "lim-l", "Costo medio hasta el límite", limitada_datos("B16"), limitada_modelo("B16"), "$#,##0.00"),
        (25, "exceso", "Costo medio por encima del límite", "=B6-B24", "=B12-C24", "$#,##0.00"),
        (26, "exceso-pct", "Parte del costo que queda por encima del límite", "=B25/B6", "=C25/B12", "0.0%"),
        (27, "capa", "Costo medio entre el deducible y el límite", "=B24-B20", "=C24-C20", "$#,##0.00")):
    ws[f"A{f}"] = rotulo; formula(ws, f"B{f}", datos, formato); formula(ws, f"C{f}", modelo, formato)
    S_[clave] = f"B{f}"; S_[clave + "-m"] = f"C{f}"
ws["A29"] = "Prima pura con el deducible (frecuencia de la hoja Frecuencia)"; formula(ws, "B29", "=ROUND(Frecuencia!B6*B21,2)", "$#,##0.00")
ws["A30"] = "Prima pura con el deducible y el límite"; formula(ws, "B30", "=ROUND(Frecuencia!B6*B27,2)", "$#,##0.00")

# ----------------------------------------------------------------- Cartera
ws = hoja("Cartera", "Costo total de una cartera en un año", "El número de siniestros es de Poisson y las cuantías, lognormales. Los percentiles usan la aproximación normal.", [58, 16])
zr = "LN(B10/B6)/B7"
C_ = renglones(ws, [
    (4, "pol", "Pólizas", 2_000, "#,##0", True), (5, "frec", "Frecuencia", PSI, "0.00000", True), (6, "mediana", "Mediana de la cuantía", MED, "$#,##0.00", True),
    (7, "sigma", "Sigma", SIG, "0.0000", True), (8, "r", "r de la binomial negativa", R, "0.0000", True),
    (9, "comun", "Desviación estándar del factor común a todas las pólizas", 0.10, "0.0%", True), (10, "ret", "Retención por siniestro", 5_000, "$#,##0", True),
    (11, "rec-reas", "Recargo del reasegurador", 0.25, "0.0%", True),
    (14, "eq", "Siniestros esperados", "=B4*B5", "#,##0.000", False), (15, "media", "Media de la cuantía", "=ROUND(B6*EXP(B7^2/2),2)", "$#,##0.00", False),
    (16, "dt", "Desviación estándar de la cuantía", "=ROUND(B6*EXP(B7^2/2)*SQRT(EXP(B7^2)-1),2)", "$#,##0.00", False),
    (17, "ez", "Costo esperado", "=ROUND(B14*B15,0)", "$#,##0", False), (18, "dz", "Desviación estándar del costo", "=ROUND(SQRT(B14*(B15^2+B16^2)),0)", "$#,##0", False),
    (19, "cv", "Coeficiente de variación", "=SQRT(B14*(B15^2+B16^2))/(B14*B15)", "0.00%", False),
    (20, "rec", "Recargo de seguridad para el percentil 99 %", "=2.326*ROUND(B19,4)", "0.0%", False),
    (21, "n995", "Percentil 99.5 % del costo", "=B17+2.576*B18", "$#,##0", False), (22, "cap", "Capital: percentil 99.5 % menos costo esperado", "=B21-B17", "$#,##0", False),
    (23, "cv-bn", "Coeficiente de variación con la binomial negativa", "=SQRT(B14*B16^2+B4*(B5+B5^2/B8)*B15^2)/(B14*B15)", "0.00%", False),
    (24, "cv-comun", "Coeficiente de variación con el factor común", "=SQRT(ROUND(B19,4)^2+B9^2)", "0.00%", False),
    (27, "supera", "Siniestros que superan la retención", f"=1-NORMSDIST({zr})", "0.00%", False), (28, "n-ret", "Siniestros al año que la superan", "=B14*B27", "#,##0.0", False),
    (29, "ret-media", "Media del siniestro retenido", f"=ROUND(B6*EXP(B7^2/2)*NORMSDIST({zr}-B7)+B10*(1-NORMSDIST({zr})),2)", "$#,##0.00", False),
    (30, "ret-m2", "Media del cuadrado del siniestro retenido", f"=ROUND(B6^2*EXP(2*B7^2)*NORMSDIST({zr}-2*B7)+B10^2*(1-NORMSDIST({zr})),0)", "#,##0", False),
    (31, "ret-dt", "Desviación estándar del siniestro retenido", "=SQRT(B30-B29^2)", "$#,##0.00", False),
    (32, "ret-ez", "Costo retenido esperado", "=ROUND(B14*B29,0)", "$#,##0", False), (33, "ret-dz", "Desviación estándar del costo retenido", "=ROUND(SQRT(B14*B30),0)", "$#,##0", False),
    (34, "ret-cv", "Coeficiente de variación del costo retenido", "=B33/B32", "0.00%", False),
    (35, "ced", "Costo cedido esperado", "=ROUND(B14*(B15-B29),0)", "$#,##0", False), (36, "prima-reas", "Prima del reaseguro", "=ROUND(B35*(1+B11),0)", "$#,##0", False),
    (37, "ret-n995", "Percentil 99.5 % del costo retenido", "=B32+2.576*B33", "$#,##0", False), (38, "ret-cap", "Capital con el reaseguro", "=B37-B32", "$#,##0", False)])
cabecera(ws, 13, ["Sin reaseguro", "Valor"]); cabecera(ws, 26, ["Con reaseguro de exceso de pérdida", "Valor"])

# ----------------------------------------------------------------- Sorteos
U, ZN = (x[:ESC] for x in simular_flota(100 * PSI, MED, SIG, 20_000)[:2])        # los primeros escenarios del libro
wn = hoja("Sorteos", "Números sorteados", f"Una fila por escenario: un número entre 0 y 1 y {COLS} normales estándar. Generados con la semilla {SEMILLA}; son valores, no fórmulas.",
          [10, 12] + [9] * COLS)
F0, F1 = 7, 6 + ESC
wn["A5"] = "Siniestro"; wn["A5"].font = CURSIVA
cabecera(wn, 6, ["Escenario", "Número entre 0 y 1"] + [f"Normal {k}" for k in range(1, COLS + 1)]); wn.row_dimensions[6].height = 30
for k in range(1, COLS + 1):
    wn.cell(5, 2 + k, k)
for e in range(ESC):
    wn.cell(F0 + e, 1, e + 1); wn.cell(F0 + e, 2, float(U[e])).number_format = "0.0000"
    for k in range(COLS):
        wn.cell(F0 + e, 3 + k, float(ZN[e, k])).number_format = "0.0000"
wn.freeze_panes = "C7"
PRIMERA, ULTIMA = letra(3), letra(2 + COLS)             # columnas de la primera y de la última normal

# -------------------------------------------------------------- Simulacion
ws = hoja("Simulacion", "El costo de una flota, escenario por escenario", "Cada fila de la derecha es un año posible. El número de siniestros sale del número sorteado y de la tabla de Poisson.",
          [40, 13, 2, 8, 12, 2, 11, 11, 11, 13])
K0, K1 = 7, 7 + COLS                                    # filas de la tabla de Poisson: de 0 a 40 siniestros
COSTOS = f"$J${F0}:$J${F1}"
M_ = renglones(ws, [
    (4, "veh", "Vehículos", 100, "#,##0", True), (5, "frec", "Frecuencia", PSI, "0.00000", True), (6, "mediana", "Mediana de la cuantía", MED, "$#,##0.00", True),
    (7, "sigma", "Sigma", SIG, "0.0000", True), (8, "prima", "Prima de toda la flota", 38_612, "$#,##0", True),
    (11, "eq", "Siniestros esperados", "=B4*B5", "0.000", False), (12, "s-media", "Costo medio", f"=AVERAGE({COSTOS})", "$#,##0", False),
    (13, "s-dt", "Desviación estándar", f"=STDEV({COSTOS})", "$#,##0", False), (14, "s-p95", "Percentil 95 %", f"=PERCENTILE({COSTOS},0.95)", "$#,##0", False),
    (15, "s-p99", "Percentil 99 %", f"=PERCENTILE({COSTOS},0.99)", "$#,##0", False),
    (16, "s-supera", "Costo mayor que la prima", f'=COUNTIF({COSTOS},">"&B8)/COUNT({COSTOS})', "0.0%", False),
    (19, "media", "Media de la cuantía", "=ROUND(B6*EXP(B7^2/2),2)", "$#,##0.00", False),
    (20, "dt", "Desviación estándar de la cuantía", "=ROUND(B6*EXP(B7^2/2)*SQRT(EXP(B7^2)-1),2)", "$#,##0.00", False),
    (21, "ez", "Costo esperado", "=ROUND(B11*B19,0)", "$#,##0", False), (22, "dz", "Desviación estándar del costo", "=ROUND(SQRT(B11*(B19^2+B20^2)),0)", "$#,##0", False)])
cabecera(ws, 10, [f"Resultados de los {ESC:,} escenarios", "Valor"]); cabecera(ws, 18, ["Con las fórmulas de la sección 13.4", "Valor"])
cabecera(ws, 6, ["k", "P(Q ≤ k)"], col=4)
for k in range(COLS + 1):
    f = K0 + k
    ws[f"D{f}"] = k
    formula(ws, f"E{f}", f"=POISSON(D{f},$B$11,1)", "0.0000")
cabecera(ws, 6, ["Escenario", "Número sorteado", "Siniestros", "Costo total"], col=7); ws.row_dimensions[6].height = 30
ACUMULADA = f"$E${K0}:$E${K1 - 1}"                       # de 0 a 39 siniestros: así el número nunca pasa de 40
for e in range(ESC):
    f = F0 + e
    ws.cell(f, 7, e + 1)
    formula(ws, f"H{f}", f"=Sorteos!B{f}", "0.0000")
    formula(ws, f"I{f}", f'=COUNTIF({ACUMULADA},"<"&H{f})', "0")
    formula(ws, f"J{f}", f"=$B$6*SUMPRODUCT(EXP($B$7*Sorteos!{PRIMERA}{f}:{ULTIMA}{f})*(Sorteos!${PRIMERA}$5:${ULTIMA}$5<=I{f}))", "#,##0")
ws.freeze_panes = "A7"

# --------------------------------------------------------------- Triangulo
T = len(AÑOS)
ws = hoja("Triangulo", "Reserva de siniestros con un triángulo de pagos", "Pagos acumulados al final de cada año de desarrollo, en miles de dólares. Cambie los datos y la hoja recalcula las reservas.",
          [24, 12, 12, 12, 12, 12, 12, 12])
cabecera(ws, 4, ["Año de ocurrencia", "Primas"] + [f"Año {j}" for j in range(1, T + 1)])
col = lambda j: letra(3 + j)                            # columna del año de desarrollo j + 1
for i, a in enumerate(AÑOS):
    f = 5 + i
    ws[f"A{f}"] = int(a); entrada(ws, f"B{f}", int(PRIMAS[i]), "#,##0")
    for j in range(T - i):
        entrada(ws, f"{col(j)}{f}", int(ACUM[i, j]), "#,##0")
ws["A12"], ws["A13"] = "Factor de desarrollo", "Factor acumulado"
for j in range(T - 1):                                  # del año j + 1 al j + 2, con los años de ocurrencia que tienen los dos datos
    u = 5 + T - 2 - j
    formula(ws, f"{col(j)}12", f"=ROUND(SUM({col(j + 1)}5:{col(j + 1)}{u})/SUM({col(j)}5:{col(j)}{u}),4)", "0.0000")
    formula(ws, f"{col(j)}13", f"=ROUND(PRODUCT({col(j)}12:${col(T - 2)}12),4)", "0.0000")
formula(ws, f"{col(T - 1)}13", 1, "0.0000")
ws["A14"] = "Siniestralidad esperada"; entrada(ws, "B14", 0.65, "0.0%")
ws["A15"] = "Tasa de descuento"; entrada(ws, "B15", 0.04, "0.0%")
cabecera(ws, 17, ["Año de ocurrencia", "Pagado", "Factor acumulado", "Costo final", "Reserva chain ladder", "Costo esperado", "Reserva B-F"])
ws.row_dimensions[17].height = 45
for i in range(T):
    f, j = 18 + i, T - 1 - i                            # j: último año de desarrollo conocido
    formula(ws, f"A{f}", f"=A{5 + i}", "0"); formula(ws, f"B{f}", f"={col(j)}{5 + i}", "#,##0"); formula(ws, f"C{f}", f"={col(j)}13", "0.0000")
    formula(ws, f"D{f}", f"=ROUND(B{f}*C{f},0)", "#,##0"); formula(ws, f"E{f}", f"=D{f}-B{f}", "#,##0")
    formula(ws, f"F{f}", f"=B{5 + i}*$B$14", "#,##0"); formula(ws, f"G{f}", f"=ROUND(F{f}*(1-1/C{f}),0)", "#,##0")
ws["A24"] = "Total"; ws["A24"].font = NEGRITA
for c in "BDEFG":
    formula(ws, f"{c}24", f"=SUM({c}18:{c}23)", "#,##0"); ws[f"{c}24"].font = NEGRITA
cabecera(ws, 26, ["Triángulo completado", ""] + [f"Año {j}" for j in range(1, T + 1)])
for i in range(T):
    f = 27 + i
    formula(ws, f"A{f}", f"=A{5 + i}", "0")
    for j in range(T):
        formula(ws, f"{col(j)}{f}", f"={col(j)}{5 + i}" if j < T - i else f"={col(j - 1)}{f}*{col(j - 1)}$12", "#,##0")
cabecera(ws, 34, ["Año de pago", "Pagos previstos", "Años hasta el pago", "Valor actual"]); ws.row_dimensions[34].height = 30
for k in range(1, T):                                   # pagos del año 2026 + k: una diagonal del triángulo completado
    f = 34 + k
    piezas = [f"({col(j)}{27 + i}-{col(j - 1)}{27 + i})" for i in range(T) for j in range(1, T) if i + j == T - 1 + k]
    ws[f"A{f}"] = int(AÑOS[-1]) + k
    formula(ws, f"B{f}", "=ROUND(" + "+".join(piezas) + ",0)", "#,##0"); formula(ws, f"C{f}", k - 0.5, "0.0"); formula(ws, f"D{f}", f"=B{f}*(1+$B$15)^-C{f}", "#,##0.0")
ws["A40"] = "Total"; formula(ws, "B40", "=SUM(B35:B39)", "#,##0"); formula(ws, "D40", "=SUM(D35:D39)", "#,##0")
ws["A40"].font = ws["B40"].font = ws["D40"].font = NEGRITA
ws["A41"] = "Plazo medio de los pagos, en años"; formula(ws, "B41", "=SUMPRODUCT(B35:B39,C35:C39)/B40", "0.00")

# ------------------------------------------------------------ Credibilidad
K, TF = COSTO_F.shape
ws = hoja("Credibilidad", "Credibilidad: la experiencia propia y la de la cartera", "Arriba, ocho flotas de 100 vehículos; en el centro, un conductor; abajo, los siniestros de 2025 y 2026 de la hoja Polizas.",
          [50, 11, 11, 11, 11, 11, 11, 12, 12])
cabecera(ws, 4, ["Flota: costo por vehículo y año"] + [str(a) for a in AÑOS_F] + ["Media", "Varianza", "Prima de credibilidad"]); ws.row_dimensions[4].height = 30
for i in range(K):
    f = 5 + i
    ws[f"A{f}"] = i + 1; ws[f"A{f}"].alignment = L_.derecha
    for t in range(TF):
        entrada(ws, f"{letra(2 + t)}{f}", int(COSTO_F[i, t]), "#,##0")
    formula(ws, f"G{f}", f"=AVERAGE(B{f}:F{f})", "#,##0.0"); formula(ws, f"H{f}", f"=VAR(B{f}:F{f})", "#,##0.0")
    formula(ws, f"I{f}", f"=ROUND($B$21*G{f}+(1-$B$21)*$B$15,1)", "#,##0.0")
B_ = renglones(ws, [
    (15, "total", "Media de las flotas", "=ROUND(AVERAGE(G5:G12),1)", "#,##0.0", False), (16, "dentro", "Varianza dentro de las flotas: promedio de las varianzas", "=ROUND(AVERAGE(H5:H12),1)", "#,##0.0", False),
    (17, "var-medias", "Varianza de las medias", "=ROUND(VAR(G5:G12),1)", "#,##0.0", False),
    (18, "dentro-n", "Parte de esa varianza que es azar: la de dentro, entre los años", "=ROUND(B16/COUNT(B5:F5),1)", "#,##0.0", False),
    (19, "entre", "Varianza entre flotas", "=ROUND(B17-B18,1)", "#,##0.0", False), (20, "razon", "Varianza dentro, dividida entre la varianza entre flotas", "=ROUND(B16/B19,3)", "0.000", False),
    (21, "zeta", "Factor de credibilidad de la experiencia de una flota", "=ROUND(COUNT(B5:F5)/(COUNT(B5:F5)+B20),4)", "0.0000", False),
    (25, "frec", "Frecuencia de la cartera", PSI, "0.00000", True), (26, "r", "r de la binomial negativa", R, "0.0000", True),
    (27, "años", "Años de experiencia del conductor", 1, "0", True), (28, "sin", "Siniestros que ha tenido en esos años", 1, "0", True),
    (30, "con-razon", "r dividido entre la frecuencia", "=ROUND(B26/B25,3)", "0.000", False), (31, "con-zeta", "Factor de credibilidad", "=B27/(B27+B30)", "0.0%", False),
    (32, "con-frec", "Frecuencia esperada para el año siguiente", "=ROUND(B31*B28/B27+(1-B31)*B25,4)", "0.0000", False),
    (33, "con-cambio", "Diferencia con la frecuencia de la cartera", "=B32/B25-1", "0.0%", False),
    (37, "a25-frec", "Frecuencia de 2025", f"=SUM({P25})/COUNT({P25})", "0.00000", False), (38, "a25-var", "Varianza de 2025", f"=ROUND(VAR({P25}),5)", "0.00000", False),
    (39, "a25-r", "r de la binomial negativa", "=ROUND(B37^2/(B38-B37),4)", "0.0000", False), (40, "a25-razon", "r dividido entre la frecuencia", "=ROUND(B39/B37,3)", "0.000", False),
    (41, "a25-zeta", "Factor de credibilidad de un año de experiencia", "=ROUND(1/(1+B40),4)", "0.0000", False)])
ws["A14"], ws["A24"], ws["A36"] = "Las ocho flotas", "Un conductor", "¿Habría funcionado? Con lo que se sabía al acabar 2025"
ws["A14"].font = ws["A24"].font = ws["A36"].font = NEGRITA
cabecera(ws, 43, ["Siniestros en 2025", "Pólizas", "Siniestros en 2026", "Frecuencia en 2026", "Siniestros propios en 2025", "Frecuencia anunciada"]); ws.row_dimensions[43].height = 45
for f, nombre, criterio in ((44, "Ninguno", "0"), (45, "Uno", "1"), (46, "Dos o más", '">=2"')):
    ws[f"A{f}"] = nombre
    formula(ws, f"B{f}", f"=COUNTIF({P25},{criterio})", "#,##0"); formula(ws, f"C{f}", f"=SUMIF({P25},{criterio},{P26})", "#,##0")
    formula(ws, f"D{f}", f"=ROUND(C{f}/B{f},4)", "0.0000"); formula(ws, f"E{f}", f"=ROUND(SUMIF({P25},{criterio},{P25})/B{f},3)", "0.000")
    formula(ws, f"F{f}", f"=ROUND($B$41*E{f}+(1-$B$41)*$B$37,4)", "0.0000")

CELDAS = {"Tarifa": T_, "Frecuencia": F_, "Severidad": S_, "Cartera": C_, "Simulacion": M_, "Credibilidad": B_}
if __name__ == "__main__":
    L_.guardar("cap13_generales")
    print("hoja del capítulo 13 escrita")

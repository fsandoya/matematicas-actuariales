"""Crea la hoja de cálculo del capítulo 10, con fórmulas visibles y sin macros."""
from openpyxl.utils import get_column_letter as letra

from comun import Libro
from mortalidad import iess2020
from simulacion import SEMILLA, normales

H, M = iess2020("h"), iess2020("m")
ESC, AÑOS = 1_000, 40                                  # escenarios de la hoja y rendimientos de cada uno
L_ = Libro("Capítulo 10. Interés aleatorio y simulación", [
    "Tabla: tablas IESS-2020 de afiliados activos.",
    "Hipotesis: rendimiento medio y desviación estándar del fondo, y la persona. Los dos primeros son hipotéticos: cámbielos para ver cuánto pesan.",
    "Sensibilidad: valor y duración de una renta, y lo que cambia el valor cuando cambia la tasa (sección 10.1).",
    f"Normales: {ESC:,} escenarios de {AÑOS} números normales estándar, uno por año. Son los primeros {ESC:,} de los 10,000 del libro (semilla {SEMILLA}).",
    "Retiro: la persona que retira cada año una cantidad fija de su fondo (sección 10.4).",
    "Cartera: lo que cuesta una pensión en cada escenario cuando la cartera es grande (sección 10.5).", "",
    "Cada fila de las hojas Retiro y Cartera es un escenario. La fila Fijo repite la cuenta con el rendimiento medio todos los años.",
    "Para sortear otros escenarios, escriba =DISTR.NORM.ESTAND.INV(ALEATORIO()) en la celda B7 de la hoja Normales y copie la fórmula al resto de la tabla. "
    "Los resultados cambiarán cada vez que Excel recalcule: esa variación es el error de simulación.",
    "Las rentas se pagan al principio de cada año. La cartera es grande: los fallecimientos ocurren en la proporción que dice la tabla.",
    "Fuente de la tabla: IESS, Dirección Actuarial de Investigación y Estadística, Tablas de Mortalidad IESS-2020, período 2012-2020.",
])
hoja, cabecera, entrada, formula = L_.hoja, L_.cabecera, L_.entrada, L_.formula
NEGRITA, CURSIVA = L_.fuente(bold=True), L_.fuente(italic=True, color="595959")

# ------------------------------------------------------------------ Tabla
ws = hoja("Tabla", "Tablas IESS-2020 de afiliados activos", "Cambie q(x) y todo el libro se recalcula.", [9, 13, 13, 13, 13])
ws.cell(4, 2, "Hombres").font = ws.cell(4, 4, "Mujeres").font = NEGRITA
cabecera(ws, 5, ["Edad x", "q(x)", "l(x)", "q(x)", "l(x)"])
P, U = 6, 97                                          # filas de las edades 15 y 106
for f, x in enumerate(range(15, 107), P):
    ws.cell(f, 1, x)
    for t, q, l in ((H, "B", "C"), (M, "D", "E")):
        if x < 106:
            entrada(ws, f"{q}{f}", round(float(t.q(x)), 8), "0.00000000")
        formula(ws, f"{l}{f}", 100000 if f == P else f"={l}{f-1}*(1-{q}{f-1})", "#,##0.00")
ws.freeze_panes = "B6"
lx = lambda edad, sexo: f'INDEX(Tabla!$C${P}:$E${U},{edad}-14,IF({sexo}="H",1,3))'
vive = lambda k, edad, sexo: f"=IF({edad}+{k}<=106,{lx(f'{edad}+{k}', sexo)}/{lx(edad, sexo)},0)"

# -------------------------------------------------------------- Hipotesis
ws = hoja("Hipotesis", "Hipótesis del capítulo", "Sirven para las hojas Retiro y Cartera. El rendimiento medio y su desviación estándar son hipotéticos.", [62, 12])
for f, r, dato, nf in ((4, "Rendimiento medio anual del fondo", 0.04, "0.00%"), (5, "Desviación estándar de la fuerza del interés de un año", 0.05, "0.000"),
                       (6, "Sexo (H o M)", "M", None), (7, "Edad (de 65 a 100 años)", 65, "0")):
    ws[f"A{f}"] = r; entrada(ws, f"B{f}", dato, nf); ws[f"B{f}"].alignment = L_.derecha
L_.lista(ws, "B6", "HM"); L_.entero(ws, "B7", 65, 100)
ws["A9"] = "Media de la fuerza del interés de un año"; formula(ws, "B9", "=LN(1+B4)-B5^2/2", "0.00000")
ws["A10"] = "Tasa equivalente: descuenta como el promedio de los escenarios"; formula(ws, "B10", "=EXP(B9-B5^2/2)-1", "0.000%")
REND, SIG, SEXO, EDAD, MEDIA, IEQ = (f"Hipotesis!$B${f}" for f in (4, 5, 6, 7, 9, 10))

# ----------------------------------------------------------- Sensibilidad
ws = hoja("Sensibilidad", "Valor y duración de una renta", "Escriba los datos de la renta y las dos tasas. A la derecha está la cuenta, año por año.", [47, 13, 3, 8, 7, 11, 12, 12, 13, 13])
for f, r, dato, nf in ((4, "Sexo (H o M)", "M", None), (5, "Edad", 65, "0"), (6, "Años hasta el primer pago", 0, "0"), (7, "Pago anual", 4204.5, "$#,##0.00"),
                       (8, "Tasa de interés", 0.04, "0.00%"), (9, "Tasa nueva", 0.03, "0.00%")):
    ws[f"A{f}"] = r; entrada(ws, f"B{f}", dato, nf); ws[f"B{f}"].alignment = L_.derecha
L_.lista(ws, "B4", "HM"); L_.entero(ws, "B5", 15, 105); L_.entero(ws, "B6", 0, 60)
S0, S1 = 5, 96                                         # filas de los años 0 y 91
col = lambda c: f"${c}${S0}:${c}${S1}"
cabecera(ws, 11, ["Resultados", "Valor"])
for f, r, fo, nf in ((12, "Valor con la tasa de interés", f"=SUM({col('H')})", "$#,##0"), (13, "Duración, en años", f"=SUM({col('I')})/B12", "0.00"),
                     (14, "Cambio del valor por cada punto que baja la tasa", "=B13/(1+B8)/100", "0.00%"), (15, "Valor con la tasa nueva", f"=SUM({col('J')})", "$#,##0"),
                     (16, "Valor estimado con la duración", "=B12*(1-(B9-B8)*B13/(1+B8))", "$#,##0"), (17, "Diferencia entre el valor y su estimación", "=B15-B16", "$#,##0")):
    ws[f"A{f}"] = r; formula(ws, f"B{f}", fo, nf)
cabecera(ws, 4, ["Años, k", "Edad", "Vive k años", "Pago esperado", "Valor presente", "k × valor presente", "Valor presente, tasa nueva"], col=4)
ws.row_dimensions[4].height = 45
for k in range(S1 - S0 + 1):
    f = S0 + k
    ws[f"D{f}"] = k
    formula(ws, f"E{f}", f"=$B$5+D{f}", "0")
    formula(ws, f"F{f}", vive(f"D{f}", "$B$5", "$B$4"), "0.000000")
    formula(ws, f"G{f}", f"=IF(D{f}>=$B$6,$B$7*F{f},0)", "#,##0.00")
    formula(ws, f"H{f}", f"=G{f}*(1+$B$8)^-D{f}", "#,##0.00")
    formula(ws, f"I{f}", f"=D{f}*H{f}", "#,##0.00")
    formula(ws, f"J{f}", f"=G{f}*(1+$B$9)^-D{f}", "#,##0.00")
ws.freeze_panes = "A5"

# --------------------------------------------------------------- Normales
Z = normales(ESC, AÑOS)
assert (Z == normales(10_000, AÑOS)[:ESC]).all()       # son los primeros escenarios del libro
wn = hoja("Normales", "Números normales estándar", f"Una fila por escenario y una columna por año. Generados con la semilla {SEMILLA}; son valores, no fórmulas.", [10] + [9] * AÑOS)
F0, F1 = 7, 6 + ESC                                    # filas del primer y del último escenario, en las tres hojas
cabecera(wn, 6, ["Escenario"] + [f"Año {k}" for k in range(1, AÑOS + 1)])
for e in range(ESC):
    wn.cell(F0 + e, 1, e + 1)
    for k in range(AÑOS):
        wn.cell(F0 + e, 2 + k, float(Z[e, k])).number_format = "0.0000"
wn.freeze_panes = "B7"

# ----------------------------------------------------------------- Retiro y Cartera: lo que tienen en común
C0 = 7                                                 # columna G: el año 0
ULT, FIN = letra(C0 + AÑOS), letra(C0 + AÑOS + 1)      # columnas de los años 40 y 41


def tabla_escenarios(ws, titulos, anchos_k):
    """Filas 3 y 4 con los años y la probabilidad de vivirlos; fila 5 de títulos; fila 6, el caso fijo; después, los escenarios."""
    ws["D3"], ws["D4"] = "Años, k", "Vive k años"
    ws["D3"].font = ws["D4"].font = CURSIVA
    for k in range(AÑOS + 2):
        c = letra(C0 + k)
        ws[f"{c}3"] = k
        formula(ws, f"{c}4", vive(f"{c}$3", EDAD, SEXO), "0.0000")
        ws.column_dimensions[c].width = anchos_k
    cabecera(ws, 5, titulos + [f"Año {k}" for k in range(AÑOS + 1)], col=4)
    ws.row_dimensions[5].height = 45
    ws[f"D{F0 - 1}"] = "Fijo"
    for e in range(ESC):
        ws.cell(F0 + e, 4, e + 1)
    ws.freeze_panes = f"G{F0 - 1}"


# ----------------------------------------------------------------- Retiro
wr = hoja("Retiro", "Retirar cada año una cantidad fija del fondo", "La persona y los rendimientos están en la hoja Hipotesis. Cada fila es un escenario.", [41, 11, 2, 10, 11, 12])
for f, r, dato in ((4, "Fondo inicial", 60000), (5, "Retiro al principio de cada año", 4205)):
    wr[f"A{f}"] = r; entrada(wr, f"B{f}", dato, "$#,##0")
tabla_escenarios(wr, ["Escenario", "Años con retiro completo", "Vive al acabarse el fondo"], 11)
RJ, RP = f"$E${F0}:$E${F1}", f"$F${F0}:$F${F1}"
cabecera(wr, 7, [f"Resultados ({ESC:,} escenarios)", "Valor"]); cabecera(wr, 13, ["Con el rendimiento medio fijo", "Valor"])
for f, r, fo, nf in ((8, "Vive más que su dinero", f"=AVERAGE({RP})", "0.0%"), (9, "Error estándar de esa probabilidad", f"=STDEV({RP})/SQRT(COUNT({RP}))", "0.0%"),
                     (10, "Edad al acabarse: percentil 5 %", f"={EDAD}+PERCENTILE({RJ},0.05)", "0.0"), (11, "Edad al acabarse: mediana", f"={EDAD}+PERCENTILE({RJ},0.5)", "0.0"),
                     (12, "Edad al acabarse: percentil 95 %", f"={EDAD}+PERCENTILE({RJ},0.95)", "0.0"),
                     (14, "Edad al acabarse el fondo", f"={EDAD}+E{F0 - 1}", "0"), (15, "Vive más que su dinero", f"=F{F0 - 1}", "0.0%")):
    wr[f"A{f}"] = r; formula(wr, f"B{f}", fo, nf)
for f in range(F0 - 1, F1 + 1):
    formula(wr, f"E{f}", f'=COUNTIF(G{f}:{ULT}{f},">="&$B$5)', "0")
    formula(wr, f"F{f}", f"=INDEX($G$4:${FIN}$4,E{f}+1)", "0.0000")
    formula(wr, f"G{f}", "=$B$4", "#,##0")
    for k in range(1, AÑOS + 1):
        antes, rinde = letra(C0 + k - 1), f"(1+{REND})" if f < F0 else f"EXP({MEDIA}+{SIG}*Normales!{letra(1 + k)}{f})"
        formula(wr, f"{letra(C0 + k)}{f}", f"=MAX({antes}{f}-$B$5,0)*{rinde}", "#,##0")

# ---------------------------------------------------------------- Cartera
wc = hoja("Cartera", "Lo que cuesta una pensión en cada escenario", "Cartera grande. A la derecha, el valor actual de $1 pagadero cada año, escenario por escenario.", [47, 12, 2, 10, 13, 3])
wc["A4"] = "Prima única por póliza"; entrada(wc, "B4", 60000, "$#,##0")
wc["A5"] = "Tasa técnica con la que se calculó la pensión"; entrada(wc, "B5", 0.04, "0.00%")
tabla_escenarios(wc, ["Escenario", "Valor de la pensión", ""], 9)
KS, PS = f"$G$3:${ULT}$3", f"$G$4:${ULT}$4"
CV = f"$E${F0}:$E${F1}"
wc["A6"] = "Pensión anual que compra la prima"; formula(wc, "B6", f"=B4/SUMPRODUCT({PS},(1+B5)^-{KS})", "$#,##0.00")
cabecera(wc, 8, [f"Valor de la pensión en los {ESC:,} escenarios", "Valor"])
for f, r, fo, nf in ((9, "Media", f"=AVERAGE({CV})", "$#,##0"), (10, "Media exacta, con la tasa equivalente", f"=B6*SUMPRODUCT({PS},(1+{IEQ})^-{KS})", "$#,##0"),
                     (11, "Desviación estándar", f"=STDEV({CV})", "$#,##0"), (12, "Error estándar de la media", f"=B11/SQRT(COUNT({CV}))", "$#,##0"),
                     (13, "Percentil 95 %", f"=PERCENTILE({CV},0.95)", "$#,##0"), (14, "Percentil 99.5 %", f"=PERCENTILE({CV},0.995)", "$#,##0"),
                     (15, "Margen sobre la prima con el percentil 99.5 %", "=B14/B4-1", "0.0%"), (16, "Con el rendimiento medio todos los años", f"=E{F0 - 1}", "$#,##0")):
    wc[f"A{f}"] = r; formula(wc, f"B{f}", fo, nf)
for f in range(F0 - 1, F1 + 1):
    formula(wc, f"E{f}", f"=$B$6*SUMPRODUCT({PS},G{f}:{ULT}{f})", "#,##0")
    formula(wc, f"G{f}", 1, "0.0000")
    for k in range(1, AÑOS + 1):
        antes = letra(C0 + k - 1)
        formula(wc, f"{letra(C0 + k)}{f}", f"={antes}{f}/(1+{REND})" if f < F0 else f"={antes}{f}*EXP(-({MEDIA}+{SIG}*Normales!{letra(1 + k)}{f}))", "0.0000")
wc[f"{FIN}3"] = wc[f"{FIN}4"] = None                   # la cartera solo usa los años 0 a 40

L_.guardar("cap10_interes")
print("hoja del capítulo 10 escrita")

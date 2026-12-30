"""Crea la hoja de cálculo del capítulo 6, con fórmulas visibles y sin macros."""
from comun import Libro
from mortalidad import iess2020

H, M = iess2020("h"), iess2020("m")
L_ = Libro("Capítulo 6. Primas", [
    "Tabla: tablas IESS-2020 de afiliados activos.",
    "Prima: prima pura y prima bruta de un seguro, con pagos anuales o fraccionados (secciones 6.1, 6.3 y 6.4).",
    "Calculo: el detalle año por año que usa la hoja Prima.",
    "Perdida: la pérdida del asegurador y la prima con margen de seguridad (sección 6.2).",
    "Beneficio: la prueba de beneficio (sección 6.5 y problema R6.8).", "",
    "Los pagos de varias veces al año se valoran con la regla corta de la sección 5.3.",
    "Las hojas Perdida y Beneficio suponen primas anuales, aunque en la hoja Prima se elija otra cosa.",
    "Fuente de la tabla: IESS, Dirección Actuarial de Investigación y Estadística, Tablas de Mortalidad IESS-2020, período 2012-2020.",
    "La tasa técnica del 4 % y los gastos son hipótesis de trabajo.",
])
hoja, cabecera, entrada, formula = L_.hoja, L_.cabecera, L_.entrada, L_.formula
NEGRITA, CURSIVA = L_.fuente(bold=True), L_.fuente(italic=True, color="595959")
F0, F1 = 6, 96                                         # filas del primer año y del último en las hojas de detalle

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
ele = lambda edad, sexo: f'INDEX(Tabla!$C${P}:$E${U},MIN({edad},106)-14,IF({sexo}="H",1,3))'

# ------------------------------------------------------------------ Prima
ws = hoja("Prima", "Prima de un seguro", "Elija el seguro y escriba sus datos. La hoja Calculo muestra el detalle.", [50, 16, 60])
TIPOS = ["Vida entera", "Temporal", "Mixto", "Capital diferido"]
DATOS = ((4, "Tipo de seguro", "Temporal", None), (5, "Sexo (H o M)", "H", None), (6, "Edad, x", 40, "0"), (7, "Plazo del seguro en años, n", 20, "0"),
         (8, "Años de pago de primas (0 = todo el plazo)", 0, "0"), (9, "Capital asegurado", 80000, "$#,##0"), (10, "Tasa técnica anual, i", 0.04, "0.00%"),
         (11, "Pagos de prima en cada año, m", 1, "0"))
GASTOS = ((13, "Comisión del primer año, parte de la prima", 0.50, "0%"), (14, "Comisión de los demás años, parte de la prima", 0.05, "0%"), (15, "Emisión de la póliza", 120, "$#,##0"),
          (16, "Mantenimiento, al principio de cada año", 30, "$#,##0"), (17, "Liquidación de cada siniestro", 200, "$#,##0"))
for f, r, dato, nf in DATOS + GASTOS:
    ws[f"A{f}"] = r; entrada(ws, f"B{f}", dato, nf); ws[f"B{f}"].alignment = L_.derecha
L_.lista(ws, "B4", TIPOS); L_.lista(ws, "B5", "HM"); L_.entero(ws, "B6", 15, 104); L_.entero(ws, "B7", 1, 90); L_.entero(ws, "B8", 0, 90); L_.entero(ws, "B11", 1, 365)
for f, nota in ((4, "La vida entera no usa el plazo."), (8, "Por ejemplo, 20 en una vida entera que se paga en 20 años."), (11, "1 = anual, 4 = trimestral, 12 = mensual.")):
    ws[f"C{f}"] = nota; ws[f"C{f}"].font = CURSIVA
cabecera(ws, 12, ["Gastos", "Dato"]); cabecera(ws, 18, ["Resultado", "Valor"])
R = lambda col: f"Calculo!{col}{F0}:{col}{F1}"
FIJOS = f"B17*SUM({R('M')})+B15+B16*SUM({R('L')})"
for f, r, fo, nf in ((19, "Prima única pura", f"=SUM({R('H')})", "$#,##0"), (20, "Valor de $1 al año en las fechas de las primas", f"=SUM({R('K')})", "0.0000"),
                     (21, "Prima pura de un año", "=B19/B20", "$#,##0.00"), (22, "Cada pago de la prima pura", "=B21/B11", "$#,##0.00"),
                     (23, "Prima bruta de un año", f"=(B19+{FIJOS})/((1-B14)*B20-(B13-B14)*Calculo!K{F0})", "$#,##0.00"),
                     (24, "Cada pago de la prima bruta", "=B23/B11", "$#,##0.00"), (25, "Recargo sobre la prima pura", "=B23/B21-1", "0.0%")):
    ws[f"A{f}"] = r; formula(ws, f"B{f}", fo, nf)
ws["A27"] = "Otras maneras de fraccionar la prima pura (sección 6.3)"; ws["A27"].font = NEGRITA
for f, r, fo in ((28, "Sin carácter liberatorio, cada pago", f"=B19/(B20+(B11-1)/(2*B11)*SUM({R('M')}))/B11"), (29, "Prorrateable, cada pago", f"=B19/(B20-SUM({R('M')})/(2*B11))/B11")):
    ws[f"A{f}"] = r; formula(ws, f"B{f}", fo, "$#,##0.00")

# ---------------------------------------------------------------- Calculo
S = "Prima!$B${}".format
wc = hoja("Calculo", "Detalle año por año", "Cada fila es un año del seguro. No escriba aquí.", [7, 7, 11, 11, 11, 11, 11, 12, 8, 12, 11, 11, 11])
wc["A3"] = "Años de seguro"; formula(wc, "C3", f'=IF({S(4)}="Vida entera",106-{S(6)},{S(7)})', "0")
wc["E3"] = "Años de primas"; formula(wc, "G3", f"=IF({S(8)}=0,C3,MIN({S(8)},C3))", "0")
wc["C3"].font = wc["G3"].font = NEGRITA
cabecera(wc, 5, ["Año", "Edad", "Vive al empezar", "Fallece en el año", "Pago si fallece", "Pago si vive", "Descuento", "Prestaciones", "¿Hay prima?", "Ajuste por pagos en el año", "Primas", "En vigor", "Fallecimiento con pago"])
wc.row_dimensions[5].height = 45
for k in range(F1 - F0 + 1):
    f = F0 + k
    wc[f"A{f}"] = k + 1
    formula(wc, f"B{f}", f"={S(6)}+A{f}-1", "0")
    formula(wc, f"C{f}", f"={ele(f'B{f}', S(5))}/{ele(S(6), S(5))}", "0.00000")
    formula(wc, f"D{f}", f"=({ele(f'B{f}', S(5))}-{ele(f'B{f}+1', S(5))})/{ele(S(6), S(5))}", "0.00000")
    formula(wc, f"E{f}", f'=IF(AND(A{f}<=$C$3,{S(4)}<>"Capital diferido"),{S(9)},0)', "#,##0")
    formula(wc, f"F{f}", f'=IF(AND(A{f}=$C$3,OR({S(4)}="Mixto",{S(4)}="Capital diferido")),{S(9)},0)', "#,##0")
    formula(wc, f"G{f}", f"=(1+{S(10)})^-A{f}", "0.00000")
    formula(wc, f"H{f}", f"=G{f}*(D{f}*E{f}+(C{f}-D{f})*F{f})", "#,##0.00")
    formula(wc, f"I{f}", f"=IF(A{f}<=$G$3,1,0)", "0")
    formula(wc, f"J{f}", f"=1-({S(11)}-1)/(2*{S(11)})*(1-IF(C{f}>0,(C{f}-D{f})/C{f},0)/(1+{S(10)}))", "0.00000")
    formula(wc, f"K{f}", f"=I{f}*C{f}*G{f}*(1+{S(10)})*J{f}", "0.00000")
    formula(wc, f"L{f}", f"=IF(A{f}<=$C$3,C{f}*G{f}*(1+{S(10)}),0)", "0.00000")
    formula(wc, f"M{f}", f"=IF(E{f}>0,D{f}*G{f},0)", "0.00000")
wc.freeze_panes = f"A{F0}"

# ---------------------------------------------------------------- Perdida
ANUAL = f"SUMPRODUCT({R('I')},{R('C')},{R('G')})*(1+{S(10)})"          # renta de $1 con primas anuales
wp = hoja("Perdida", "Pérdida del asegurador al emitir", "A la derecha, la pérdida según el año del fallecimiento. Supone primas anuales y no cuenta los gastos.", [50, 16, 3, 9, 9, 13, 16, 14])
formula(wp, "B4", f"={S(19)}/({ANUAL})", "$#,##0.00"); entrada(wp, "B5", 0, "0.0%"); formula(wp, "B6", "=B4*(1+B5)", "$#,##0.00"); entrada(wp, "B7", 1000, "#,##0"); entrada(wp, "B8", 0.01, "0.0%")
for f, r in ((4, "Prima pura anual"), (5, "Recargo de seguridad"), (6, "Prima anual que se prueba"), (7, "Pólizas de la cartera, N"), (8, "Probabilidad de pérdida que se acepta")):
    wp[f"A{f}"] = r
L_.entero(wp, "B7", 1, 100000000)
cabecera(wp, 10, ["Resultado", "Valor"])
PR, PE = f"F5:F{F1}", f"H5:H{F1}"
for f, r, fo, nf in ((11, "Pérdida esperada por póliza", f"=SUMPRODUCT({PR},{PE})", "$#,##0.00"), (12, "Desviación estándar de la pérdida", f"=SQRT(SUMPRODUCT({PR},{PE},{PE})-B11^2)", "$#,##0"),
                     (13, "Probabilidad de que una póliza deje pérdida", f"=SUMPRODUCT({PR}*({PE}>0))", "0.0%"),
                     (14, "Pérdida por póliza que la cartera supera con esa probabilidad", "=B11+NORMSINV(1-B8)*B12/SQRT(B7)", "$#,##0.00")):
    wp[f"A{f}"] = r; formula(wp, f"B{f}", fo, nf)
wp["A16"] = "Para hallar la prima con margen: Datos > Análisis de hipótesis > Buscar objetivo,"; wp["A17"] = "definir la celda B14 con el valor 0 cambiando la celda B5."
wp["A16"].font = wp["A17"].font = CURSIVA
cabecera(wp, 4, ["Año del fallecimiento", "Edad", "Probabilidad", "Valor de las primas pagadas", "Pérdida"], col=4)
wp.row_dimensions[4].height = 45
CIERTA = lambda j: f"$B$6*(1-(1+{S(10)})^-{j})*(1+{S(10)})/{S(10)}"   # valor de j primas seguras
wp["D5"] = "Vive"; wp["D5"].alignment = L_.centro
formula(wp, "E5", f"={S(6)}+Calculo!$C$3", "0"); formula(wp, "F5", f"=1-SUM(F{F0}:F{F1})", "0.00000"); formula(wp, "G5", f"={CIERTA('Calculo!$G$3')}", "#,##0.00")
formula(wp, "H5", f'=IF(OR({S(4)}="Mixto",{S(4)}="Capital diferido"),{S(9)},0)*(1+{S(10)})^-Calculo!$C$3-G5', "#,##0.00")
for f in range(F0, F1 + 1):
    formula(wp, f"D{f}", f"=Calculo!A{f}", "0"); formula(wp, f"E{f}", f"=Calculo!B{f}", "0")
    formula(wp, f"F{f}", f"=IF(D{f}<=Calculo!$C$3,Calculo!D{f},0)", "0.00000")
    formula(wp, f"G{f}", f"={CIERTA(f'MIN(D{f},Calculo!$G$3)')}", "#,##0.00")
    formula(wp, f"H{f}", f"=Calculo!E{f}*Calculo!G{f}-G{f}", "#,##0.00")

# -------------------------------------------------------------- Beneficio
wb_ = hoja("Beneficio", "Prueba de beneficio", "A la derecha, los flujos de cada año. Supone primas anuales.", [50, 16, 3, 7, 11, 11, 10, 10, 10, 11, 11, 11, 11])
formula(wb_, "B4", f"=({S(19)}+{S(17)}*SUM({R('M')})+{S(15)}+{S(16)}*SUM({R('L')}))/((1-{S(14)})*{ANUAL}-({S(13)}-{S(14)}))", "$#,##0.00")
entrada(wb_, "B5", 0, "0.0%"); formula(wb_, "B6", "=B4*(1+B5)", "$#,##0.00")
for f, dato, nf in ((7, 0.90, "0%"), (8, 0.05, "0.00%"), (9, 1.0, "0%"), (10, 0.0, "0%"), (11, 0.0, "0%")):
    entrada(wb_, f"B{f}", dato, nf)
for f, r in ((4, "Prima bruta anual"), (5, "Cambio en la prima"), (6, "Prima que se prueba"), (7, "Mortalidad esperada, respecto de la tabla"), (8, "Interés que gana el dinero"),
             (9, "Gastos de emisión y mantenimiento, respecto de los previstos"), (10, "Cancelaciones al final del primer año"), (11, "Cancelaciones al final de cada año siguiente")):
    wb_[f"A{f}"] = r
wb_.column_dimensions["A"].width = 54
cabecera(wb_, 13, ["Resultado", "Valor"])
B0, B1 = 5, 95
col = lambda c: f"{c}{B0}:{c}{B1}"
for f, r, fo, nf in ((14, "Valor presente de los flujos esperados", f"=SUMPRODUCT({col('L')},(1+B8)^-{col('D')})", "$#,##0.00"),
                     (15, "Valor presente de las primas esperadas", f"=SUMPRODUCT({col('F')},{col('G')},(1+B8)^(1-{col('D')}))", "$#,##0.00"),
                     (16, "Margen de beneficio", "=B14/B15", "0.0%"), (17, "Fondo al final del plazo", f"=INDEX({col('M')},Calculo!C3)", "$#,##0.00")):
    wb_[f"A{f}"] = r; formula(wb_, f"B{f}", fo, nf)
cabecera(wb_, 4, ["Año", "Mortalidad esperada", "En vigor al empezar", "Prima", "Gastos", "Intereses", "Siniestros", "Flujo", "Flujo esperado", "Fondo"], col=4)
wb_.row_dimensions[4].height = 45
for k in range(B1 - B0 + 1):
    f, c = B0 + k, F0 + k
    formula(wb_, f"D{f}", f"=Calculo!A{c}", "0")
    formula(wb_, f"E{f}", f"=MIN(1,$B$7*IF(Calculo!C{c}>0,Calculo!D{c}/Calculo!C{c},0))", "0.00000")
    formula(wb_, f"F{f}", 1 if k == 0 else f"=IF(D{f}<=Calculo!$C$3,F{f-1}*(1-E{f-1})*(1-IF(D{f-1}=1,$B$10,$B$11)),0)", "0.0000")
    formula(wb_, f"G{f}", f"=$B$6*Calculo!I{c}", "#,##0.00")
    formula(wb_, f"H{f}", f"=G{f}*{S(14)}+IF(D{f}<=Calculo!$C$3,$B$9*{S(16)},0)+IF(D{f}=1,$B$9*{S(15)}+({S(13)}-{S(14)})*G{f},0)", "#,##0.00")
    formula(wb_, f"I{f}", f"=(G{f}-H{f})*$B$8", "#,##0.00")
    formula(wb_, f"J{f}", f"=E{f}*(Calculo!E{c}+IF(Calculo!E{c}>0,{S(17)},0))+(1-E{f})*Calculo!F{c}", "#,##0.00")
    formula(wb_, f"K{f}", f"=G{f}-H{f}+I{f}-J{f}", "#,##0.00")
    formula(wb_, f"L{f}", f"=F{f}*K{f}", "#,##0.00")
    formula(wb_, f"M{f}", f"=L{f}" if k == 0 else f"=IF(D{f}<=Calculo!$C$3,M{f-1}*(1+$B$8)+L{f},0)", "#,##0.00")

L_.guardar("cap06_primas")

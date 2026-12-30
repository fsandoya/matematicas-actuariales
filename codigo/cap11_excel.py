"""Crea la hoja de cálculo del capítulo 11, con fórmulas visibles y sin macros."""
from cap11_numeros import ACTIVOS, CH_INT, CH_LONG, CH_MORT, COC, CORR_ML, CORR_MV, FACTOR, MARGEN, MORT, NR, NT, OCURRIDOS, PEN, PLAZO_A, SUELO, TASA, X, XR, expuestos
from comun import Libro
from mortalidad import iess2020

H, M = iess2020("h"), iess2020("m")
L_ = Libro("Capítulo 11. Práctica y regulación", [
    "Tabla: tablas IESS-2020 de afiliados activos.",
    "Contrato: un seguro temporal medido con hipótesis actuales: mejor estimación, ajuste del riesgo y margen de servicio contractual (secciones 11.2 y 11.3).",
    "Medicion: el detalle año por año de la hoja Contrato. No escriba aquí.",
    "Capital: una aseguradora con esos temporales y una cartera de rentas: capital de solvencia, margen de riesgo y ratio (sección 11.4).",
    "Proyeccion: el detalle año por año de la hoja Capital. No escriba aquí.",
    "Experiencia: fallecimientos ocurridos frente a esperados y la hipótesis que resulta (sección 11.5).", "",
    "Las primas y los gastos se pagan al principio de cada año y los siniestros al final. Los importes de la hoja Contrato son por póliza emitida.",
    "Fuente de la tabla: IESS, Dirección Actuarial de Investigación y Estadística, Tablas de Mortalidad IESS-2020, período 2012-2020.",
    "Las hipótesis, los gastos, los choques, las correlaciones y los fallecimientos ocurridos son datos hipotéticos para aprender el método: no son los de ninguna norma ni los de ninguna aseguradora.",
])
hoja, cabecera, entrada, formula = L_.hoja, L_.cabecera, L_.entrada, L_.formula
NEGRITA, CURSIVA = L_.fuente(bold=True), L_.fuente(italic=True, color="595959")
F0, F1 = 6, 95                                         # filas del primer año y del último en la hoja Medicion
P0, P1 = 6, 96                                         # filas de los años 0 y 90 en la hoja Proyeccion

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
q_tabla = lambda edad, sexo: f'IF({edad}>=106,1,INDEX(Tabla!$B${P}:$D${U},MIN({edad},106)-14,IF({sexo}="H",1,3)))'

# ------------------------------------------------------------------ Contrato
ws = hoja("Contrato", "Un seguro temporal con hipótesis actuales", "Importes por póliza emitida. La hoja Medicion muestra el detalle año por año.", [58, 16, 60])
DATOS = ((4, "Sexo (H o M)", "H", None), (5, "Edad al contratar, x", X, "0"), (6, "Plazo del seguro en años, n", 20, "0"), (7, "Capital asegurado", 80000, "$#,##0"),
         (8, "Tasa técnica de la tarifa", 0.04, "0.00%"), (9, "Descuento sobre la prima de tarifa", 0.0, "0.0%"))
GASTOS = ((11, "Comisión del primer año, parte de la prima", 0.50, "0%"), (12, "Comisión de los demás años, parte de la prima", 0.05, "0%"), (13, "Emisión de la póliza", 120, "$#,##0"),
          (14, "Mantenimiento, al principio de cada año", 30, "$#,##0"), (15, "Liquidación de cada siniestro", 200, "$#,##0"))
ACTUALES = ((17, "Mortalidad esperada, respecto de la tabla", MORT, "0.0%"), (18, "Tasa de descuento", TASA, "0.00%"), (19, "Aumento de la mortalidad para el ajuste del riesgo", MARGEN, "0.0%"))
for f, r, dato, nf in DATOS + GASTOS + ACTUALES + ((29, "Años transcurridos desde la emisión, t", 1, "0"),):
    ws[f"A{f}"] = r; entrada(ws, f"B{f}", dato, nf); ws[f"B{f}"].alignment = L_.derecha
L_.lista(ws, "B4", "HM"); L_.entero(ws, "B5", 15, 104); L_.entero(ws, "B6", 1, 90); L_.entero(ws, "B29", 1, 90)
for f, nota in ((9, "Con 0 % se cobra la prima bruta del capítulo 6."), (17, "Lo que la aseguradora espera, no lo que dice la tarifa."), (18, "La de mercado en la fecha de la medición."),
                (19, "El ajuste es lo que costaría esa mortalidad mayor."), (29, "Un número entero, no mayor que el plazo.")):
    ws[f"C{f}"] = nota; ws[f"C{f}"].font = CURSIVA
cabecera(ws, 10, ["Gastos", "Dato"]); cabecera(ws, 16, ["Hipótesis actuales", "Dato"]); cabecera(ws, 20, ["Al emitir", "Valor"]); cabecera(ws, 28, ["Al cabo de t años", "Valor"])
R = lambda col: f"Medicion!{col}{F0}:{col}{F1}"
for f, r, fo, nf in (
        (21, "Prima bruta anual de la tarifa", "=((B7+B15)*Medicion!K3+B13+B14*Medicion!G3)/((1-B12)*Medicion!G3-(B11-B12))", "$#,##0.00"),
        (22, "Prima bruta anual que se cobra", "=B21*(1-B9)", "$#,##0.00"),
        (23, "Mejor estimación", f"=Medicion!K{F0}", "$#,##0.00"),
        (24, "Ajuste del riesgo", f"=Medicion!L{F0}-Medicion!K{F0}", "$#,##0.00"),
        (25, "Flujos de efectivo procedentes del cumplimiento", "=B23+B24", "$#,##0.00"),
        (26, "Margen de servicio contractual", "=MAX(0,-B25)", "$#,##0.00"),
        (27, "Pérdida que se reconoce al emitir", "=MAX(0,B25)", "$#,##0.00"),
        (30, "Mejor estimación", f"=INDEX({R('M')},B29)", "$#,##0.00"),
        (31, "Ajuste del riesgo", f"=INDEX({R('N')},B29)", "$#,##0.00"),
        (32, "Margen de servicio contractual", f"=INDEX({R('R')},B29)", "$#,##0.00"),
        (33, "Pasivo del contrato", "=B30+B31+B32", "$#,##0.00"),
        (34, "Resultado esperado de ese año", f"=INDEX({R('T')},B29)", "$#,##0.00"),
        (35, "Valor al emitir de todos los resultados esperados", f"=SUMPRODUCT({R('T')},(1+B18)^-{R('A')})-B27", "$#,##0.00")):
    ws[f"A{f}"] = r; formula(ws, f"B{f}", fo, nf)
ws["B26"].font = ws["B33"].font = NEGRITA

# ---------------------------------------------------------------- Medicion
S = "Contrato!$B${}".format
wm = hoja("Medicion", "Detalle año por año del contrato", "Cada fila es un año del seguro. Las columnas M a S son importes al final del año, por póliza emitida. No escriba aquí.",
          [6, 6, 10, 10, 10, 10, 10, 10, 10, 11, 12, 12, 12, 11, 11, 11, 10, 11, 11, 11])
wm["A3"] = "Años de seguro"; formula(wm, "C3", f"=MIN({S(6)},106-{S(5)})", "0")
wm["E3"] = "Renta de la tarifa"; formula(wm, "G3", f"=SUMPRODUCT(D{F0}:D{F1},(1+{S(8)})^-(A{F0}:A{F1}-1))", "0.0000")
wm["I3"] = "Seguro de la tarifa"; formula(wm, "K3", f"=SUMPRODUCT(D{F0}:D{F1},C{F0}:C{F1},(1+{S(8)})^-A{F0}:A{F1})", "0.000000")
wm["C3"].font = wm["G3"].font = wm["K3"].font = NEGRITA
cabecera(wm, 5, ["Año", "Edad", "q(x) de la tabla", "Vive al empezar, según la tabla", "Fallecimiento esperado", "Fallecimiento con el aumento", "En vigor al empezar", "Prima", "Gastos", "Siniestros esperados",
                 "Mejor estimación al empezar, por póliza en vigor", "La misma, con el aumento de mortalidad", "Mejor estimación", "Ajuste del riesgo", "Unidades de cobertura que faltan",
                 "Margen con intereses", "Margen liberado", "Margen de servicio contractual", "Pasivo del contrato", "Resultado esperado"])
wm.row_dimensions[5].height = 72
PAGO = f"({S(7)}+{S(15)})"
for k in range(F1 - F0 + 1):
    f = F0 + k
    sig = (lambda c: f"{c}{f + 1}") if f < F1 else (lambda c: "0")              # la fila del año siguiente
    dentro = f"A{f}<=$C$3"
    wm[f"A{f}"] = k + 1
    formula(wm, f"B{f}", f"={S(5)}+A{f}-1", "0")
    formula(wm, f"C{f}", f"=IF({dentro},{q_tabla(f'B{f}', S(4))},0)", "0.00000")
    formula(wm, f"D{f}", f"=IF({dentro},{'1' if k == 0 else f'D{f-1}*(1-C{f-1})'},0)", "0.00000")
    formula(wm, f"E{f}", f"=MIN(1,{S(17)}*C{f})", "0.00000")
    formula(wm, f"F{f}", f"=MIN(1,{S(17)}*(1+{S(19)})*C{f})", "0.00000")
    formula(wm, f"G{f}", f"=IF({dentro},{'1' if k == 0 else f'G{f-1}*(1-E{f-1})'},0)", "0.00000")
    formula(wm, f"H{f}", f"=IF({dentro},{S(22)},0)", "#,##0.00")
    formula(wm, f"I{f}", f"=IF({dentro},{S(12)}*H{f}+{S(14)}+IF(A{f}=1,{S(13)}+({S(11)}-{S(12)})*H{f},0),0)", "#,##0.00")
    formula(wm, f"J{f}", f"=E{f}*{PAGO}", "#,##0.00")
    formula(wm, f"K{f}", f"=IF({dentro},I{f}-H{f}+(J{f}+(1-E{f})*{sig('K')})/(1+{S(18)}),0)", "#,##0.00")
    formula(wm, f"L{f}", f"=IF({dentro},I{f}-H{f}+(F{f}*{PAGO}+(1-F{f})*{sig('L')})/(1+{S(18)}),0)", "#,##0.00")
    formula(wm, f"M{f}", f"={sig('G')}*{sig('K')}", "#,##0.00")
    formula(wm, f"N{f}", f"={sig('G')}*({sig('L')}-{sig('K')})", "#,##0.00")
    formula(wm, f"O{f}", f"=SUM(G{f}:G${F1})", "0.0000")
    formula(wm, f"P{f}", f"=IF({dentro},{S(26) if k == 0 else f'R{f-1}'}*(1+{S(18)}),0)", "#,##0.00")
    formula(wm, f"Q{f}", f"=IF(O{f}>0,P{f}*G{f}/O{f},0)", "#,##0.00")
    formula(wm, f"R{f}", f"=P{f}-Q{f}", "#,##0.00")
    formula(wm, f"S{f}", f"=M{f}+N{f}+R{f}", "#,##0.00")
    antes = f"({S(25)}+{S(26)})" if k == 0 else f"S{f-1}"
    formula(wm, f"T{f}", f"=IF({dentro},({antes}+G{f}*(H{f}-I{f}))*(1+{S(18)})-G{f}*J{f}-S{f},0)", "#,##0.00")
wm.freeze_panes = f"C{F0}"

# ----------------------------------------------------------------- Capital
wc = hoja("Capital", "Capital de solvencia de una aseguradora", "Tiene los temporales de la hoja Contrato, recién emitidos, y unas rentas vitalicias con la prima ya cobrada.", [60, 16, 58])
ENTRADAS = ((4, "Temporales en vigor", NT, "#,##0"), (5, "Rentas vitalicias en vigor", NR, "#,##0"), (6, "Sexo de quienes cobran las rentas (H o M)", "M", None), (7, "Edad de quienes cobran las rentas", XR, "0"),
            (8, "Pensión anual, al principio de cada año", PEN, "$#,##0.00"), (9, "Activos, a valor de mercado", ACTIVOS, "$#,##0"), (10, "Plazo de los bonos sin cupón, en años", PLAZO_A, "0"),
            (12, "Mortalidad: aumento de las probabilidades de fallecimiento", CH_MORT, "0.0%"), (13, "Longevidad: disminución de las probabilidades de fallecimiento", CH_LONG, "0.0%"),
            (14, "Tasa de interés: lo que sube o baja", CH_INT, "0.00%"), (15, "Correlación entre mortalidad y longevidad", CORR_ML, "0.00"), (16, "Correlación entre tasa de interés y riesgos de vida", CORR_MV, "0.00"),
            (17, "Tasa del costo de capital", COC, "0.00%"), (18, "Factor anual del costo de capital", FACTOR, "0.00"), (19, "Suelo del factor", SUELO, "0.00"))
for f, r, dato, nf in ENTRADAS:
    wc[f"A{f}"] = r; entrada(wc, f"B{f}", dato, nf); wc[f"B{f}"].alignment = L_.derecha
L_.lista(wc, "B6", "HM"); L_.entero(wc, "B7", 15, 105); L_.entero(wc, "B4", 0, 100000000); L_.entero(wc, "B5", 0, 100000000)
for f, nota in ((8, "La de $60,000 de prima única del capítulo 5."), (10, "Todos los activos vencen ese año."), (17, "Con 6 %, factor 1 y suelo 0 se obtiene la regla europea anterior."),
                (14, "El mismo cambio en todos los plazos.")):
    wc[f"C{f}"] = nota; wc[f"C{f}"].font = CURSIVA
cabecera(wc, 11, ["Choques, correlaciones y costo de capital", "Dato"]); cabecera(wc, 20, ["Mejor estimación", "Valor"]); cabecera(wc, 24, ["Capital de solvencia", "Valor"]); cabecera(wc, 32, ["Solvencia", "Valor"])
Y = lambda c: f"Proyeccion!{c}{P0}"
T_ = S(18)
for f, r, fo, nf in (
        (21, "De los temporales", f"=B4*{Y('C')}", "$#,##0"),
        (22, "De las rentas", f"=B5*{Y('K')}", "$#,##0"),
        (23, "Total", "=B21+B22", "$#,##0"),
        (25, "Por mortalidad", f"={Y('G')}", "$#,##0"),
        (26, "Por longevidad", f"={Y('O')}", "$#,##0"),
        (27, "Por los riesgos de vida, juntos", f"={Y('P')}", "$#,##0"),
        (28, "Pérdida si la tasa baja", f"=B4*{Y('E')}+B5*{Y('M')}-B23-B9*(((1+{T_})/(1+{T_}-B14))^B10-1)", "$#,##0"),
        (29, "Pérdida si la tasa sube", f"=B4*{Y('F')}+B5*{Y('N')}-B23-B9*(((1+{T_})/(1+{T_}+B14))^B10-1)", "$#,##0"),
        (30, "Por tasa de interés", "=MAX(B28,B29,0)", "$#,##0"),
        (31, "Capital de solvencia", "=SQRT(B30^2+B27^2+2*B16*B30*B27)", "$#,##0"),
        (33, "Margen de riesgo", f"=B17*SUM(Proyeccion!S{P0}:S{P1})", "$#,##0"),
        (34, "Provisiones técnicas: mejor estimación más margen de riesgo", "=B23+B33", "$#,##0"),
        (35, "Fondos propios: activos menos provisiones técnicas", "=B9-B34", "$#,##0"),
        (36, "Ratio de solvencia", "=B35/B31", "0.0%")):
    wc[f"A{f}"] = r; formula(wc, f"B{f}", fo, nf)
wc["B31"].font = wc["B36"].font = NEGRITA

# -------------------------------------------------------------- Proyeccion
K_ = "Capital!$B${}".format
wp = hoja("Proyeccion", "Detalle año por año del capital", "Cada fila es un momento: dentro de 0, 1, 2... años. Las columnas C a F y K a N son valores por póliza o por renta en vigor. No escriba aquí.",
          [6, 10, 11, 11, 11, 11, 13, 6, 10, 10, 12, 12, 12, 12, 13, 13, 9, 10, 13])
cabecera(wp, 4, ["", "Temporales", "", "", "", "", "", "Rentas", "", "", "", "", "", "", "", "Las dos carteras", "", "", ""])
cabecera(wp, 5, ["Años", "En vigor", "Mejor estimación", "Con el choque de mortalidad", "Con la tasa más baja", "Con la tasa más alta", "Capital por mortalidad", "Edad", "q(x) de la tabla", "En vigor",
                 "Valor de la renta", "Con el choque de longevidad", "Con la tasa más baja", "Con la tasa más alta", "Capital por longevidad", "Capital por los riesgos de vida", "Factor", "Descuento",
                 "Capital con factor y descuento"])
wp.row_dimensions[5].height = 58
for k in range(P1 - P0 + 1):
    f = P0 + k
    sig = (lambda c: f"{c}{f + 1}") if f < P1 else (lambda c: "0")
    hay = f < P1                                                               # la hoja Medicion llega hasta el año 90
    dentro = f"A{f}<Medicion!$C$3"
    med = lambda c: f"Medicion!{c}{f}"
    wp[f"A{f}"] = k
    q_ch = f"MIN(1,(1+{K_(12)})*{med('E')})"
    if hay:
        formula(wp, f"B{f}", f"={med('G')}", "0.00000")
        formula(wp, f"C{f}", f"={med('K')}", "#,##0.00")
        formula(wp, f"D{f}", f"=IF({dentro},{med('I')}-{med('H')}+({q_ch}*{PAGO}+(1-{q_ch})*{sig('D')})/(1+{T_}),0)", "#,##0.00")
        formula(wp, f"E{f}", f"=IF({dentro},{med('I')}-{med('H')}+({med('J')}+(1-{med('E')})*{sig('E')})/(1+{T_}-{K_(14)}),0)", "#,##0.00")
        formula(wp, f"F{f}", f"=IF({dentro},{med('I')}-{med('H')}+({med('J')}+(1-{med('E')})*{sig('F')})/(1+{T_}+{K_(14)}),0)", "#,##0.00")
    else:
        for c in "BCDEF":
            formula(wp, f"{c}{f}", 0, "#,##0.00")
    formula(wp, f"G{f}", f"={K_(4)}*B{f}*(D{f}-C{f})", "#,##0")
    formula(wp, f"H{f}", f"={K_(7)}+A{f}", "0")
    formula(wp, f"I{f}", f"={q_tabla(f'H{f}', K_(6))}", "0.00000")
    formula(wp, f"J{f}", 1 if k == 0 else f"=J{f-1}*(1-I{f-1})", "0.00000")
    viva = f"H{f}<106"
    formula(wp, f"K{f}", f"=IF({viva},{K_(8)}+(1-I{f})*{sig('K')}/(1+{T_}),0)", "#,##0.00")
    formula(wp, f"L{f}", f"=IF({viva},{K_(8)}+(1-(1-{K_(13)})*I{f})*{sig('L')}/(1+{T_}),0)", "#,##0.00")
    formula(wp, f"M{f}", f"=IF({viva},{K_(8)}+(1-I{f})*{sig('M')}/(1+{T_}-{K_(14)}),0)", "#,##0.00")
    formula(wp, f"N{f}", f"=IF({viva},{K_(8)}+(1-I{f})*{sig('N')}/(1+{T_}+{K_(14)}),0)", "#,##0.00")
    formula(wp, f"O{f}", f"={K_(5)}*J{f}*(L{f}-K{f})", "#,##0")
    formula(wp, f"P{f}", f"=SQRT(G{f}^2+O{f}^2+2*{K_(15)}*G{f}*O{f})", "#,##0")
    formula(wp, f"Q{f}", f"=MAX({K_(18)}^A{f},{K_(19)})", "0.0000")
    formula(wp, f"R{f}", f"=(1+{T_})^-(A{f}+1)", "0.0000")
    formula(wp, f"S{f}", f"=P{f}*Q{f}*R{f}", "#,##0")
wp.freeze_panes = f"B{P0}"

# ------------------------------------------------------------- Experiencia
we = hoja("Experiencia", "Fallecimientos ocurridos frente a esperados", "Escriba, para cada año de observación, la edad, las pólizas expuestas y los fallecimientos ocurridos.", [44, 12, 12, 12, 13, 12, 44])
for f, r, dato, nf in ((4, "Sexo (H o M)", "H", None), (5, "Hipótesis vigente de mortalidad, respecto de la tabla", MORT, "0.0%"), (6, "Valor de la normal para el nivel de confianza", 1.96, "0.00"),
                       (7, "Error que se admite para dar credibilidad plena", 0.05, "0%")):
    we[f"A{f}"] = r; entrada(we, f"B{f}", dato, nf); we[f"B{f}"].alignment = L_.derecha
L_.lista(we, "B4", "HM")
we["C6"] = "1.96 para el 95 %."; we["C6"].font = CURSIVA
cabecera(we, 9, ["Año de observación", "Edad", "Expuestos", "q(x) de la tabla", "Esperados con la tabla", "Ocurridos"])
E0, E1 = 10, 19
for k in range(E1 - E0 + 1):
    f = E0 + k
    we[f"A{f}"] = k + 1
    if k < len(OCURRIDOS):
        entrada(we, f"B{f}", X + k, "0"); entrada(we, f"C{f}", int(expuestos[k]), "#,##0"); entrada(we, f"F{f}", int(OCURRIDOS[k]), "0")
    else:
        for c, nf in (("B", "0"), ("C", "#,##0"), ("F", "0")):
            entrada(we, f"{c}{f}", None, nf)
    formula(we, f"D{f}", f'=IF(B{f}>=15,INDEX(Tabla!$B${P}:$D${U},MIN(B{f},106)-14,IF($B$4="H",1,3)),0)', "0.0000000")
    formula(we, f"E{f}", f"=C{f}*D{f}", "0.00")
cabecera(we, 21, ["Resultado", "Valor"])
for f, r, fo, nf in (
        (22, "Fallecimientos esperados con la tabla", f"=SUM(E{E0}:E{E1})", "0.0"),
        (23, "Fallecimientos ocurridos", f"=SUM(F{E0}:F{E1})", "0"),
        (24, "Razón entre ocurridos y esperados, R", "=B23/B22", "0.000"),
        (25, "Fallecimientos esperados con la hipótesis vigente", "=B5*B22", "0.0"),
        (26, "Límite inferior de R", "=B24/EXP(B6/SQRT(B23))", "0.000"),
        (27, "Límite superior de R", "=B24*EXP(B6/SQRT(B23))", "0.000"),
        (28, "Fallecimientos que dan credibilidad plena", "=(B6/B7)^2", "#,##0"),
        (29, "Credibilidad de la experiencia", "=MIN(1,SQRT(B23/B28))", "0.000"),
        (30, "Hipótesis nueva, respecto de la tabla", "=B29*B24+(1-B29)*B5", "0.000")):
    we[f"A{f}"] = r; formula(we, f"B{f}", fo, nf)
we["B30"].font = NEGRITA

L_.guardar("cap11_practica")
print("hoja del capítulo 11 escrita")

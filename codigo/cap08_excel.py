"""Crea la hoja de cálculo del capítulo 8, con fórmulas visibles y sin macros."""
from comun import Libro
from mortalidad import iess2020

H, M = iess2020("h"), iess2020("m")
L_ = Libro("Capítulo 8. Varias vidas", [
    "Tabla: tablas IESS-2020 de afiliados activos.",
    "Pareja: datos de las dos personas y resultados: rentas, pensiones, seguros, probabilidades y orden de los fallecimientos (secciones 8.1 a 8.6).",
    "Calculo: el detalle año por año, con la probabilidad de que viva cada una, las dos o alguna.", "",
    "Las rentas se pagan al principio de cada año y los seguros al final del año del fallecimiento. Las pensiones mensuales usan la regla corta: restar 11/24.",
    "Las dos vidas son independientes cuando el choque común es 0. Con un choque mayor que 0 las dos pueden fallecer a la vez: la mortalidad de cada una no cambia,",
    "pero viven juntas más tiempo. El choque no debe superar la menor q(x) de las edades de la pareja.",
    "Fuente de la tabla: IESS, Dirección Actuarial de Investigación y Estadística, Tablas de Mortalidad IESS-2020, período 2012-2020.",
    "La tasa técnica del 4 % y los demás datos son hipótesis de trabajo.",
])
hoja, cabecera, entrada, formula = L_.hoja, L_.cabecera, L_.entrada, L_.formula
NEGRITA, CURSIVA = L_.fuente(bold=True), L_.fuente(italic=True, color="595959")
F0, F1 = 6, 97                                         # filas de los años 0 y 91 en la hoja de detalle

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

# ------------------------------------------------------------------ Pareja
ws = hoja("Pareja", "Rentas y seguros sobre dos vidas", "Escriba los datos de las dos personas. La hoja Calculo muestra el detalle año por año.", [58, 14, 44])
DATOS = ((4, "Sexo de la primera persona, x (H o M)", "M", None), (5, "Edad de x", 65, "0"), (6, "Sexo de la segunda persona, y (H o M)", "H", None), (7, "Edad de y", 68, "0"),
         (8, "Tasa técnica anual, i", 0.04, "0.00%"), (9, "Capital para comprar la pensión", 60000, "$#,##0"), (10, "Parte de la pensión que queda para y si fallece x", 0.60, "0%"),
         (11, "Años para las probabilidades y la viudedad, t", 20, "0"), (12, "Choque común (0 si las vidas son independientes)", 0, "0.0000"))
for f, r, dato, nf in DATOS:
    ws[f"A{f}"] = r; entrada(ws, f"B{f}", dato, nf); ws[f"B{f}"].alignment = L_.derecha
L_.lista(ws, "B4", "HM"); L_.lista(ws, "B6", "HM"); L_.entero(ws, "B5", 15, 104); L_.entero(ws, "B7", 15, 104); L_.entero(ws, "B11", 0, 90)
R = lambda col: f"Calculo!${col}${F0}:${col}${F1}"
SIN = "Solo con vidas independientes (choque 0)."
cabecera(ws, 14, ["Rentas de $1 al año, pagadas al principio", "Valor"]); cabecera(ws, 22, ["Pensión mensual que compra el capital", "Valor"])
cabecera(ws, 28, ["Seguros de $1, pagados al final del año", "Valor"]); cabecera(ws, 35, ["Dentro de t años", "Probabilidad"]); cabecera(ws, 41, ["Años de vida y orden de los fallecimientos", "Valor"])
for f, r, fo, nf, nota in (
        (15, "Mientras viva x", f"=SUMPRODUCT({R('D')},{R('E')})", "0.000", None),
        (16, "Mientras viva y", f"=SUMPRODUCT({R('D')},{R('F')})", "0.000", None),
        (17, "Mientras vivan los dos", f"=SUMPRODUCT({R('D')},{R('G')})", "0.000", None),
        (18, "Mientras viva alguno", "=B15+B16-B17", "0.000", None),
        (19, "Para y, desde que fallezca x (reversión)", "=B16-B17", "0.000", None),
        (20, "La misma, solo si x fallece en los próximos t años", f"=SUMPRODUCT({R('D')},{R('L')})", "0.000", SIN),
        (23, "Solo mientras viva x", "=B9/(12*(B15-11/24))", "$#,##0.00", None),
        (24, "Mientras viva alguno de los dos", "=B9/(12*(B18-11/24))", "$#,##0.00", None),
        (25, "Con reversión: mientras viva x", "=B9/(12*(B15-11/24+B10*B19))", "$#,##0.00", None),
        (26, "Con reversión: para y, cuando x haya fallecido", "=B10*B25", "$#,##0.00", None),
        (29, "Al fallecimiento de x", "=1-B8/(1+B8)*B15", "0.00000", None),
        (30, "Al fallecimiento de y", "=1-B8/(1+B8)*B16", "0.00000", None),
        (31, "Al primer fallecimiento", "=1-B8/(1+B8)*B17", "0.00000", None),
        (32, "Al segundo fallecimiento", "=B29+B30-B31", "0.00000", None),
        (33, "Al fallecimiento de x, solo si y sigue con vida", f"=SUMPRODUCT({R('D')},{R('K')})/(1+B8)", "0.00000", SIN),
        (36, "Viven los dos", f"=INDEX({R('G')},B11+1)", "0.00%", None),
        (37, "Solo vive x", f"=INDEX({R('E')},B11+1)-B36", "0.00%", None),
        (38, "Solo vive y", f"=INDEX({R('F')},B11+1)-B36", "0.00%", None),
        (39, "No vive ninguno", "=1-B36-B37-B38", "0.00%", None),
        (42, "Años enteros que se espera que vivan los dos", f"=SUM({R('G')})-1", "0.00", None),
        (43, "Años enteros que se espera que viva alguno", f"=SUM({R('H')})-1", "0.00", None),
        (44, "Probabilidad de que x fallezca antes que y", f"=SUM({R('K')})", "0.0%", SIN)):
    ws[f"A{f}"] = r; formula(ws, f"B{f}", fo, nf)
    if nota:
        ws[f"C{f}"] = nota; ws[f"C{f}"].font = CURSIVA
ws["C12"] = "No mayor que la menor q(x) de las edades de la pareja."; ws["C12"].font = CURSIVA

# ---------------------------------------------------------------- Calculo
S = "Pareja!$B${}".format
wc = hoja("Calculo", "Detalle año por año", "Cada fila es un año contado desde hoy. No escriba aquí.", [7, 8, 8, 11, 10, 10, 10, 10, 11, 11, 14, 14])
cabecera(wc, 5, ["Años, k", "Edad de x", "Edad de y", "Descuento", "Vive x", "Vive y", "Viven los dos", "Vive alguno", "q de x en el año", "q de y en el año",
                 "x fallece en el año e y le sobrevive", "y vive y x falleció en los primeros t años"])
wc.row_dimensions[5].height = 58
for k in range(F1 - F0 + 1):
    f = F0 + k
    wc[f"A{f}"] = k
    formula(wc, f"B{f}", f"={S(5)}+A{f}", "0"); formula(wc, f"C{f}", f"={S(7)}+A{f}", "0")
    formula(wc, f"D{f}", f"=(1+{S(8)})^-A{f}", "0.00000")
    formula(wc, f"E{f}", f"={ele(f'B{f}', S(4))}/{ele(S(5), S(4))}", "0.00000")
    formula(wc, f"F{f}", f"={ele(f'C{f}', S(6))}/{ele(S(7), S(6))}", "0.00000")
    formula(wc, f"G{f}", f"=E{f}*F{f}*EXP({S(12)}*A{f})", "0.00000")
    formula(wc, f"H{f}", f"=E{f}+F{f}-G{f}", "0.00000")
    formula(wc, f"I{f}", f"=IF(E{f}>0,1-{ele(f'B{f}+1', S(4))}/{ele(f'B{f}', S(4))},0)", "0.00000")
    formula(wc, f"J{f}", f"=IF(F{f}>0,1-{ele(f'C{f}+1', S(6))}/{ele(f'C{f}', S(6))},0)", "0.00000")
    formula(wc, f"K{f}", f"=G{f}*I{f}*(1-J{f}/2)", "0.00000")
    formula(wc, f"L{f}", f"=F{f}*(1-INDEX($E${F0}:$E${F1},MIN(A{f},{S(11)})+1))", "0.00000")
wc.freeze_panes = f"B{F0}"

L_.guardar("cap08_dos_vidas")
print("hoja del capítulo 8 escrita")

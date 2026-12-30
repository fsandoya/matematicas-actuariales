"""Crea la hoja de cálculo del capítulo 5, con fórmulas visibles y sin macros."""
from cap02_numeros import GRUPO
from comun import Libro
from mortalidad import iess2020

H, M = iess2020("h"), iess2020("m")
L_ = Libro("Capítulo 5. Rentas de supervivencia", [
    "Tabla: tablas IESS-2020 de afiliados activos.",
    "Renta: valor de cualquier renta del capítulo y pago que se compra con un capital (secciones 5.1 a 5.4).",
    "Calculo: el detalle año por año que usa la hoja Renta.",
    "Valores: renta vitalicia de $1 para todas las edades, por recursión, y crédito de mortalidad (sección 5.2).",
    "Retiro: cuánto dura un capital propio y retiro programado (sección 5.5 y problema R5.8).",
    "Conmutacion: los símbolos D, N, C y M (sección 5.6).",
    "Empresa: valor de las pensiones prometidas a un grupo, con mejora de la mortalidad (problema R5.7).", "",
    "Los pagos de varias veces al año se valoran con la regla corta de la sección 5.3.",
    "Fuente de la tabla: IESS, Dirección Actuarial de Investigación y Estadística, Tablas de Mortalidad IESS-2020, período 2012-2020.",
    "La tasa técnica del 4 % es una hipótesis de trabajo.",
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
ele = lambda edad, sexo: f'INDEX(Tabla!$C${P}:$E${U},MIN({edad},106)-14,IF({sexo}="H",1,3))'

# ------------------------------------------------------------------ Renta
ws = hoja("Renta", "Valor de una renta de supervivencia", "Elija el tipo de renta y sus datos. La hoja Calculo muestra el detalle.", [52, 18, 62])
TIPOS = ["Vitalicia", "Temporal", "Diferida", "Garantizada", "Cierta", "A medida"]
for f, r, dato, nf in ((4, "Tipo de renta", "Vitalicia", None), (5, "Sexo (H o M)", "M", None), (6, "Edad, x", 65, "0"), (7, "Plazo, espera o garantía en años, n", 10, "0"),
                       (8, "Tasa técnica anual, i", 0.04, "0.00%"), (9, "Crecimiento anual de los pagos, g", 0, "0.00%"), (10, "Pagos en cada año, m", 12, "0"), (11, "Capital disponible", 60000, "$#,##0")):
    ws[f"A{f}"] = r; entrada(ws, f"B{f}", dato, nf); ws[f"B{f}"].alignment = L_.derecha
L_.lista(ws, "B4", TIPOS); L_.lista(ws, "B5", "HM"); L_.entero(ws, "B6", 15, 104); L_.entero(ws, "B7", 0, 90); L_.entero(ws, "B10", 1, 365)
for f, nota in ((4, "A medida: escriba los pagos anuales en la columna H de la hoja Calculo."), (7, "La vitalicia y la renta a medida no usan este dato."), (10, "1 = anual, 4 = trimestral, 12 = mensual.")):
    ws[f"C{f}"] = nota; ws[f"C{f}"].font = CURSIVA
cabecera(ws, 12, ["Resultado", "Valor"])
R = "Calculo!{0}6:{0}96".format
for f, r, fo, nf in ((13, "Valor de una renta de $1 al año", f"=SUMPRODUCT({R('C')},{R('D')},{R('E')},{R('F')})", "0.0000"), (14, "Renta anual que se compra", "=B11/B13", "$#,##0"),
                     (15, "Cada pago (el primero, si crecen)", "=B14/B10", "$#,##0.00"), (16, "Edad esperada al fallecer", f"=B6+SUMPRODUCT(Calculo!$I$7:$I$96)+0.5", "0.0")):
    ws[f"A{f}"] = r; formula(ws, f"B{f}", fo, nf)

# ---------------------------------------------------------------- Calculo
wc = hoja("Calculo", "Detalle año por año", "Cada fila es un año de la renta. No escriba aquí, salvo en la columna H.", [8, 8, 14, 12, 12, 14, 14, 14, 14])
cabecera(wc, 5, ["Año", "Edad", "Prob. de cobrar", "Pago", "Descuento", "Ajuste por pagos en el año", "Producto", "A medida", "Prob. de vivir"])
S = "Renta!$B${}".format
for k in range(91):
    f = 6 + k
    wc[f"A{f}"] = k + 1
    formula(wc, f"B{f}", f"={S(6)}+A{f}-1", "0")
    formula(wc, f"I{f}", f"={ele(f'B{f}', S(5))}/{ele(S(6), S(5))}", "0.00000")
    # se cobra con seguridad dentro de la garantía; con la probabilidad de vivir en los demás casos
    formula(wc, f"C{f}", f'=IF({S(4)}="Cierta",IF(A{f}<={S(7)},1,0),IF({S(4)}="Garantizada",IF(A{f}<={S(7)},1,I{f}),IF({S(4)}="Temporal",IF(A{f}<={S(7)},I{f},0),IF({S(4)}="Diferida",IF(A{f}>{S(7)},I{f},0),I{f}))))', "0.00000")
    formula(wc, f"D{f}", f'=IF({S(4)}="A medida",H{f},(1+{S(9)})^IF({S(4)}="Diferida",MAX(0,A{f}-1-{S(7)}),A{f}-1))', "0.0000")
    formula(wc, f"E{f}", f"=(1+{S(8)})^(1-A{f})", "0.00000")
    sigue = f"IF(I{f}>0,{ele(f'B{f}+1', S(5))}/{ele(f'B{f}', S(5))},0)"
    formula(wc, f"F{f}", f'=1-({S(10)}-1)/(2*{S(10)})*(1-IF(AND(OR({S(4)}="Cierta",{S(4)}="Garantizada"),A{f}<={S(7)}),1,{sigue})/(1+{S(8)}))', "0.00000")
    formula(wc, f"G{f}", f"=C{f}*D{f}*E{f}*F{f}", "0.00000")
    entrada(wc, f"H{f}", 0 if k == 0 or k > 11 else min(1000, 400 + 100 * k), "#,##0")
wc.freeze_panes = "A6"

# ---------------------------------------------------------------- Valores
ws = hoja("Valores", "Renta vitalicia de $1 al año, con el primer pago inmediato", "Se calcula de la última edad hacia atrás: cada fila usa la siguiente.", [10, 14, 14, 16, 16, 18, 18])
ws["A3"] = "Tasa i"; entrada(ws, "B3", 0.04, "0.00%")
cabecera(ws, 5, ["Edad x", "Hombres, pago anual", "Mujeres, pago anual", "Hombres, pago mensual", "Mujeres, pago mensual", "Crédito de mortalidad, hombres", "Crédito de mortalidad, mujeres"])
for f, x in enumerate(range(15, 106), 6):
    ws.cell(f, 1, x)
    for a, q, am, cr in (("B", "B", "D", "F"), ("C", "D", "E", "G")):
        formula(ws, f"{a}{f}", f"=1+(1-Tabla!{q}{f})*{a}{f+1}/(1+$B$3)" if x < 105 else 1, "0.0000")
        formula(ws, f"{am}{f}", f"={a}{f}-11/24", "0.0000")
        if x < 105:
            formula(ws, f"{cr}{f}", f"=(1+$B$3)/(1-Tabla!{q}{f})-(1+$B$3)", "0.00%")
ws.row_dimensions[5].height = 45
ws.freeze_panes = "B6"

# ----------------------------------------------------------------- Retiro
ws = hoja("Retiro", "¿Cuánto dura un capital propio?", "Arriba, un retiro mensual fijo. Abajo, el retiro programado, que se recalcula cada año.", [46, 16, 16, 16, 16])
for f, r, dato, nf in ((4, "Capital", 60000, "$#,##0"), (5, "Retiro mensual", 450, "$#,##0"), (6, "Tasa anual", 0.04, "0.00%"), (7, "Edad", 65, "0"), (8, "Sexo (H o M)", "M", None)):
    ws[f"A{f}"] = r; entrada(ws, f"B{f}", dato, nf); ws[f"B{f}"].alignment = L_.derecha
L_.entero(ws, "B7", 15, 104); L_.lista(ws, "B8", "HM")
lx = lambda e: ele(e, "$B$8")
for f, r, fo, nf in ((10, "Años que dura el dinero (99 = no se acaba)", "=IF(B4*(1-(1+B6)^(-1/12))/B5>=1,99,-LN(1-B4*(1-(1+B6)^(-1/12))/B5)/LN(1+B6))", "0.0"),
                     (11, "Edad a la que se acaba", '=IF(B10=99,"No se acaba",B7+B10)', "0.0"),
                     (12, "Probabilidad de seguir viva entonces", f"=IF(B7+B10>=106,0,((1-B10+INT(B10))*{lx('B7+INT(B10)')}+(B10-INT(B10))*{lx('B7+INT(B10)+1')})/{lx('B7')})", "0.0%"),
                     (13, "Pensión vitalicia mensual por el mismo capital", '=B4/12/(INDEX(C18:C108,1)-11/24)', "$#,##0")):
    ws[f"A{f}"] = r; formula(ws, f"B{f}", fo, nf); ws[f"B{f}"].alignment = L_.derecha
ws["A15"] = "Retiro programado"; ws["A15"].font = NEGRITA
ws["A16"] = "Cada año se retira el saldo dividido para el valor de la renta a la edad cumplida. Pagos anuales."; ws["A16"].font = CURSIVA
cabecera(ws, 17, ["Edad", "Saldo", "Renta de $1", "Retiro del año", "Prob. de vivir"])
for k in range(91):
    f = 18 + k
    formula(ws, f"A{f}", f"=$B$7+{k}", "0"); ws[f"A{f}"].alignment = L_.centro
    formula(ws, f"C{f}", f"=IF(A{f}>105,1,1+IF(A{f}=105,0,{lx(f'A{f}+1')}/{lx(f'A{f}')}*C{f+1}/(1+$B$6)))" if k < 90 else 1, "0.000")
    formula(ws, f"B{f}", "=B4" if k == 0 else f"=IF(A{f}>105,0,(B{f-1}-D{f-1})*(1+$B$6))", "$#,##0")
    formula(ws, f"D{f}", f"=IF(A{f}>105,0,B{f}/C{f})", "$#,##0"); formula(ws, f"E{f}", f"={lx(f'A{f}')}/{lx('$B$7')}", "0.0000")

# ------------------------------------------------------------ Conmutacion
ws = hoja("Conmutacion", "Símbolos de conmutación", "D(x) = v^x l(x); N(x) suma D desde x; C(x) = v^(x+1) d(x); M(x) suma C desde x.", [10, 14, 14, 16, 14, 14, 14, 14])
ws["A3"] = "Tasa i"; entrada(ws, "B3", 0.04, "0.00%"); ws["C3"] = "Sexo (H o M)"; entrada(ws, "D3", "M"); L_.lista(ws, "D3", "HM")
cabecera(ws, 5, ["Edad x", "l(x)", "D(x)", "N(x)", "C(x)", "M(x)", "N(x)/D(x)", "M(x)/D(x)"])
for f, x in enumerate(range(15, 106), 6):
    ws.cell(f, 1, x)
    formula(ws, f"B{f}", f'=IF($D$3="H",Tabla!C{f},Tabla!E{f})', "#,##0.00"); formula(ws, f"C{f}", f"=B{f}*(1+$B$3)^-A{f}", "#,##0.000")
    formula(ws, f"D{f}", f"=C{f}+D{f+1}" if x < 105 else f"=C{f}", "#,##0.000")
    formula(ws, f"E{f}", f"=(B{f}-B{f+1})*(1+$B$3)^-(A{f}+1)" if x < 105 else f"=B{f}*(1+$B$3)^-(A{f}+1)", "#,##0.0000")
    formula(ws, f"F{f}", f"=E{f}+F{f+1}" if x < 105 else f"=E{f}", "#,##0.000"); formula(ws, f"G{f}", f"=D{f}/C{f}", "0.0000"); formula(ws, f"H{f}", f"=F{f}/C{f}", "0.0000")
ws.freeze_panes = "B6"

# ---------------------------------------------------------------- Empresa
ws = hoja("Empresa", "Pensiones prometidas a un grupo de trabajadoras", "Con mejora cero se obtiene el valor con la tabla. Cada edad recorre su propia diagonal.", [46, 14, 14, 14, 14, 14, 14])
for f, r, dato, nf in ((4, "Pensión mensual", 400, "$#,##0"), (5, "Edad de jubilación", 65, "0"), (6, "Tasa técnica anual", 0.04, "0.00%"), (7, "Mejora anual de la mortalidad", 0, "0.0%"), (8, "Año de valoración", 2027, "0"),
                       (9, "Sexo (H o M)", "M", None)):
    ws[f"A{f}"] = r; entrada(ws, f"B{f}", dato, nf); ws[f"B{f}"].alignment = L_.derecha
L_.lista(ws, "B9", "HM"); ws["C8"] = "La tabla corresponde a 2016, el centro de su período."; ws["C8"].font = CURSIVA
cabecera(ws, 11, ["", *[f"Grupo {g}" for g in range(1, 5)], "Total"])
for f, r in ((12, "Edad"), (13, "Personas"), (14, "Valor por persona"), (15, "Valor del grupo")):
    ws[f"A{f}"] = r
for c, (x, _, m) in zip("BCDE", GRUPO):
    entrada(ws, f"{c}12", x); entrada(ws, f"{c}13", m)
    formula(ws, f"{c}14", f"=12*$B$4*SUMPRODUCT(({c}19:{c}109)*({c}12+$A19:$A109>=$B$5)*(1+$B$6)^-$A19:$A109*(1-11/24*(1-IF({c}19:{c}109>0,{c}20:{c}110/({c}19:{c}109+({c}19:{c}109=0)),0)/(1+$B$6))))", "$#,##0")
    formula(ws, f"{c}15", f"={c}13*{c}14", "$#,##0")
formula(ws, "F13", "=SUM(B13:E13)", "#,##0"); formula(ws, "F15", "=SUM(B15:E15)", "$#,##0"); ws["F15"].font = NEGRITA
ws["A17"] = "Probabilidad de vivir t años más"; ws["A17"].font = NEGRITA
cabecera(ws, 18, ["t", *[f"Grupo {g}" for g in range(1, 5)]])
for t in range(92):
    f = 19 + t
    ws[f"A{f}"] = t; ws[f"A{f}"].alignment = L_.centro
    for c in "BCDE":
        q = f'INDEX(Tabla!$B$6:$D$96,{c}$12+$A{f-1}-14,IF($B$9="H",1,3))'
        formula(ws, f"{c}{f}", 1 if t == 0 else f"=IF({c}$12+$A{f}>105,0,{c}{f-1}*(1-{q}*(1-$B$7)^($B$8-2016+$A{f-1})))", "0.00000")

L_.guardar("cap05_rentas")

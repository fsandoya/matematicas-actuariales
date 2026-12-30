"""Crea la hoja de cálculo del capítulo 4, con fórmulas visibles y sin macros."""
from cap02_numeros import GRUPO
from comun import Libro
from mortalidad import iess2020

H, M = iess2020("h"), iess2020("m")
L_ = Libro("Capítulo 4. Seguros de vida", [
    "Tabla: tablas IESS-2020 de afiliados activos.",
    "Seguro: prima única de cualquier seguro del capítulo y fondo de una cartera (secciones 4.2 y 4.6).",
    "Calculo: el detalle año por año que usa la hoja Seguro.",
    "Valores: valor de $1 para todas las edades, por recursión (sección 4.3).",
    "Desgravamen: saldo de un crédito, prima única y tasa anual equivalente (sección 4.5).",
    "Grupo: seguro de vida de un año para el personal de una empresa (problema R4.6).", "",
    "Fuente de la tabla: IESS, Dirección Actuarial de Investigación y Estadística, Tablas de Mortalidad IESS-2020, período 2012-2020.",
    "La tasa técnica del 4 % es una hipótesis de trabajo.",
])
hoja, cabecera, entrada, formula = L_.hoja, L_.cabecera, L_.entrada, L_.formula
NEGRITA = L_.fuente(bold=True)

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
ele = lambda edad, sexo: f'INDEX(Tabla!$C${P}:$E${U},{edad}-14,IF({sexo}="H",1,3))'

# ----------------------------------------------------------------- Seguro
ws = hoja("Seguro", "Prima única de un seguro de vida", "Elija el tipo de seguro y sus datos. La hoja Calculo muestra el detalle.", [52, 18, 60])
TIPOS = ["Temporal", "Mixto", "Capital diferido", "Vida entera", "Diferido", "A medida"]
for f, r, dato, nf in ((4, "Tipo de seguro", "Temporal", None), (5, "Sexo (H o M)", "H", None), (6, "Edad, x", 40, "0"), (7, "Plazo o años de espera, n", 20, "0"),
                       (8, "Tasa técnica anual, i", 0.04, "0.00%"), (9, "Capital", 80000, "$#,##0"), (10, "Número de pólizas", 1000, "#,##0")):
    ws[f"A{f}"] = r; entrada(ws, f"B{f}", dato, nf); ws[f"B{f}"].alignment = L_.derecha
L_.lista(ws, "B4", TIPOS); L_.lista(ws, "B5", "HM"); L_.entero(ws, "B6", 15, 104); L_.entero(ws, "B7", 1, 90)
ws["C4"] = "A medida: escriba los pagos en la columna G de la hoja Calculo."; ws["C4"].font = L_.fuente(italic=True, color="595959")
cabecera(ws, 11, ["Resultado", "Valor"])
R = "Calculo!{0}6:{0}96".format
for f, r, fo, nf in ((12, "Prima única pura", f"=SUMPRODUCT({R('C')},{R('D')},{R('E')})", "$#,##0"),
                     (13, "Desviación estándar del valor presente", f"=SQRT(SUMPRODUCT({R('C')},{R('D')}^2,{R('E')}^2)-B12^2)", "$#,##0"),
                     (14, "Probabilidad de que haya algún pago", f"=SUMPRODUCT({R('C')}*({R('D')}>0))", "0.0000"),
                     (15, "Fondo por póliza, con 99 % de confianza", "=B12+NORMSINV(0.99)*B13/SQRT(B10)", "$#,##0"),
                     (16, "Fondo total", "=B10*B15", "$#,##0")):
    ws[f"A{f}"] = r; formula(ws, f"B{f}", fo, nf)

# ---------------------------------------------------------------- Calculo
wc = hoja("Calculo", "Detalle año por año", "La última fila es el pago al final del plazo si la persona vive. No escriba aquí, salvo en la columna G.", [10, 10, 15, 14, 15, 14, 16])
cabecera(wc, 5, ["Año", "Edad", "Probabilidad", "Pago", "Factor", "Producto", "A medida"])
S = "Seguro!$B${}".format
for k in range(90):
    f = 6 + k
    wc[f"A{f}"] = k + 1
    formula(wc, f"B{f}", f"={S(6)}+A{f}-1", "0")
    formula(wc, f"C{f}", f"=IF(B{f}>105,0,({ele(f'MIN(B{f},105)', S(5))}-{ele(f'MIN(B{f}+1,106)', S(5))})/{ele(S(6), S(5))})", "0.00000")
    formula(wc, f"D{f}", f'=IF({S(4)}="Vida entera",{S(9)},IF({S(4)}="Diferido",IF(A{f}>{S(7)},{S(9)},0),IF({S(4)}="A medida",G{f},IF(OR({S(4)}="Capital diferido",A{f}>{S(7)}),0,{S(9)}))))', "$#,##0")
    formula(wc, f"E{f}", f"=(1+{S(8)})^-A{f}", "0.00000")
    formula(wc, f"F{f}", f"=C{f}*D{f}*E{f}", "$#,##0.00")
    entrada(wc, f"G{f}", max(0, 80000 - 4000 * k), "$#,##0")
wc["A96"] = "Vive"
formula(wc, "B96", f"={S(6)}+{S(7)}", "0")
formula(wc, "C96", f'=IF(OR({S(4)}="Mixto",{S(4)}="Capital diferido"),{ele(f"MIN(B96,106)", S(5))}/{ele(S(6), S(5))},0)', "0.00000")
formula(wc, "D96", f'=IF(OR({S(4)}="Mixto",{S(4)}="Capital diferido"),{S(9)},0)', "$#,##0")
formula(wc, "E96", f"=(1+{S(8)})^-{S(7)}", "0.00000"); formula(wc, "F96", "=C96*D96*E96", "$#,##0.00")
wc.freeze_panes = "A6"

# ---------------------------------------------------------------- Valores
ws = hoja("Valores", "Valor de $1 pagadero al final del año del fallecimiento", "Se calcula de la última edad hacia atrás: cada fila usa la siguiente.", [10, 14, 14, 16, 16])
ws["A3"] = "Tasa i"; entrada(ws, "B3", 0.04, "0.00%")
cabecera(ws, 5, ["Edad x", "Hombres, A(x)", "Mujeres, A(x)", "Hombres, varianza", "Mujeres, varianza"])
ws["G5"], ws["H5"] = "Segundo momento H", "Segundo momento M"
for c in "GH":
    ws[f"{c}5"].font = NEGRITA; ws.column_dimensions[c].width = 20
for f, x in enumerate(range(15, 106), 6):
    ws.cell(f, 1, x)
    for a, q, s, va in (("B", "B", "G", "D"), ("C", "D", "H", "E")):
        for c, base in ((a, "(1+$B$3)"), (s, "(1+$B$3)^2")):
            formula(ws, f"{c}{f}", f"=(Tabla!{q}{f}+(1-Tabla!{q}{f})*{c}{f+1})/{base}" if x < 105 else f"=1/{base}", "0.00000")
        formula(ws, f"{va}{f}", f"={s}{f}-{a}{f}^2", "0.00000")
ws.freeze_panes = "B6"

# ------------------------------------------------------------ Desgravamen
ws = hoja("Desgravamen", "Seguro de desgravamen de un crédito", "Paga el saldo del principio del año si el deudor fallece en ese año. Plazo máximo, 30 años.", [44, 14, 3, 8, 14, 14, 14, 14, 14])
for f, r, dato, nf in ((4, "Importe del crédito", 80000, "$#,##0"), (5, "Tasa nominal del crédito, pagos mensuales", 0.09, "0.00%"), (6, "Plazo en años (30 como máximo)", 20, "0"),
                       (7, "Edad del deudor", 40, "0"), (8, "Sexo (H o M)", "H", None), (9, "Tasa técnica anual", 0.04, "0.00%"), (10, "Tasa que cobra el banco sobre el saldo", 0.005, "0.00%")):
    ws[f"A{f}"] = r; entrada(ws, f"B{f}", dato, nf); ws[f"B{f}"].alignment = L_.derecha
L_.lista(ws, "B8", "HM"); L_.entero(ws, "B6", 1, 30); L_.entero(ws, "B7", 15, 90)
for f, r, fo, nf in ((12, "Cuota mensual", "=B4*(B5/12)/(1-(1+B5/12)^(-12*B6))", "$#,##0.00"), (13, "Prima única pura", "=SUM(H6:H35)", "$#,##0"),
                     (14, "Tasa anual pura sobre el saldo", "=B13/SUM(I6:I35)", "0.00%"), (15, "Valor presente de lo que cobra el banco", "=B10*SUM(I6:I35)", "$#,##0")):
    ws[f"A{f}"] = r; formula(ws, f"B{f}", fo, nf)
cabecera(ws, 5, ["Año", "Saldo", "Prob. de fallecer", "Factor", "Costo", "Base"], 4)
for f, k in enumerate(range(30), 6):
    ws[f"D{f}"] = k + 1
    formula(ws, f"E{f}", f"=IF(D{f}>$B$6,0,$B$12*(1-(1+$B$5/12)^(-12*($B$6-D{f}+1)))/($B$5/12))", "$#,##0")
    lx, l0, l1 = ele("$B$7", "$B$8"), ele(f"MIN($B$7+D{f}-1,106)", "$B$8"), ele(f"MIN($B$7+D{f},106)", "$B$8")
    formula(ws, f"F{f}", f"=({l0}-{l1})/{lx}", "0.00000")
    formula(ws, f"G{f}", f"=(1+$B$9)^-D{f}", "0.00000")
    formula(ws, f"H{f}", f"=E{f}*F{f}*G{f}", "$#,##0.00")
    formula(ws, f"I{f}", f"=E{f}*{l0}/{lx}*(1+$B$9)^(1-D{f})", "$#,##0")

# ------------------------------------------------------------------ Grupo
ws = hoja("Grupo", "Seguro de vida de un año para una empresa", "Escriba edades, personas y capital. Deje en cero los tramos que no use.", [39, 14, 14, 14, 14, 14])
for f, r, dato, nf in ((4, "Capital por persona", 20000, "$#,##0"), (5, "Tasa técnica anual", 0.04, "0.00%")):
    ws[f"A{f}"] = r; entrada(ws, f"B{f}", dato, nf)
cabecera(ws, 7, ["Edad", "Hombres", "Fallecimientos", "Mujeres", "Fallecimientos", "Varianza"])
for f, (e, h, m) in enumerate((*GRUPO, (40, 0, 0), (40, 0, 0)), 8):
    entrada(ws, f"A{f}", e); ws[f"A{f}"].alignment = L_.centro; entrada(ws, f"B{f}", h); entrada(ws, f"D{f}", m)
    qh, qm = f"INDEX(Tabla!$B${P}:$B${U},$A{f}-14)", f"INDEX(Tabla!$D${P}:$D${U},$A{f}-14)"
    formula(ws, f"C{f}", f"=B{f}*{qh}", "0.000"); formula(ws, f"E{f}", f"=D{f}*{qm}", "0.000")
    formula(ws, f"F{f}", f"=C{f}*(1-{qh})+E{f}*(1-{qm})", "0.000")
for f, r, fo, nf in ((15, "Personas", "=SUM(B8:B13)+SUM(D8:D13)", "#,##0"), (16, "Fallecimientos esperados", "=SUM(C8:C13)+SUM(E8:E13)", "0.000"),
                     (17, "Prima pura del grupo", "=B4*B16/(1+B5)", "$#,##0"), (18, "Prima pura por persona", "=B17/B15", "$#,##0.00"),
                     (19, "Desviación estándar del pago, descontado", "=B4*SQRT(SUM(F8:F13))/(1+B5)", "$#,##0")):
    ws[f"A{f}"] = r; formula(ws, f"B{f}", fo, nf)
cabecera(ws, 21, ["Fallecimientos en el año", "Probabilidad", "Pago"])
for f, k in enumerate(range(6), 22):
    ws[f"A{f}"] = k; ws[f"A{f}"].alignment = L_.centro
    formula(ws, f"B{f}", f"=POISSON(A{f},$B$16,FALSE)", "0.000"); formula(ws, f"C{f}", f"=A{f}*$B$4", "$#,##0")
ws["A28"] = "Probabilidades aproximadas con la distribución de Poisson."; ws["A28"].font = L_.fuente(italic=True, color="595959")

L_.guardar("cap04_seguros")

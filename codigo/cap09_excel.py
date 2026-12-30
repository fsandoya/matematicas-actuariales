"""Crea la hoja de cálculo del capítulo 9, con fórmulas visibles y sin macros."""
from comun import Libro
from mortalidad import iess2020

H, M = iess2020("h"), iess2020("m")
L_ = Libro("Capítulo 9. Decrementos múltiples y modelos de varios estados", [
    "Tabla: tablas IESS-2020 de afiliados activos.",
    "Hipotesis: tasa técnica y tasas de invalidez y de rotación. Son hipótesis del libro, no tablas publicadas: cámbielas para ver cuánto pesan.",
    "Trabajador: salidas de la empresa y valor de las promesas del plan para una persona (secciones 9.1, 9.2 y 9.6).",
    "Calculo: la tabla de decrementos de esa persona, año por año.",
    "Rentas: renta vitalicia de una persona de la tabla y de una persona inválida, a cada edad, por recursión.",
    "Estados: el modelo activo, inválido, fallecido y la renta de invalidez (sección 9.4).",
    "Continuo: la enfermedad con recuperación, resuelta con pasos de un mes (sección 9.5).", "",
    "Dentro de cada año las fuerzas de salida son constantes. Las rentas anuales se pagan al principio del año y los capitales al final del año de la salida.",
    "Las pensiones mensuales usan la regla corta: restar 11/24. La pensión de invalidez empieza al final del año de la invalidez.",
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
qx = lambda edad, sexo: f'INDEX(Tabla!$B${P}:$D${U},{edad}-14,IF({sexo}="H",1,3))'

# -------------------------------------------------------------- Hipotesis
ws = hoja("Hipotesis", "Hipótesis del capítulo", "Se aplican a todas las hojas. Las tasas de invalidez y de rotación son hipotéticas.", [52, 12, 4, 9, 12, 12])
HIP = ((4, "Tasa técnica anual, i", 0.04, "0.00%"), (5, "Invalidez: tasa a los 30 años", 0.0005, "0.0000"), (6, "Invalidez: factor por cada año más de edad", 1.08, "0.00"),
       (7, "Rotación: tasa a edades altas", 0.02, "0.00"), (8, "Rotación: tasa adicional a los 20 años", 0.10, "0.00"), (9, "Rotación: factor por cada año más de edad", 0.9, "0.00"),
       (10, "Inválidos: parte de la supervivencia de la tabla", 0.97, "0.00"))
for f, r, dato, nf in HIP:
    ws[f"A{f}"] = r; entrada(ws, f"B{f}", dato, nf)
ws["A12"] = "Para quitar la rotación, escriba 0 en B7 y en B8. Los factores de B6 y B9 deben ser mayores que 0."; ws["A12"].font = CURSIVA
cabecera(ws, 4, ["Edad", "Invalidez", "Rotación"], col=4)
for f, x in enumerate((20, 30, 40, 50, 60), 5):
    ws[f"D{f}"] = x
    formula(ws, f"E{f}", f"=$B$5*$B$6^(D{f}-30)", "0.00000"); formula(ws, f"F{f}", f"=$B$7+$B$8*$B$9^(D{f}-20)", "0.00000")
TASA, INV_A, INV_B, ROT_A, ROT_B, ROT_C, SUP = (f"Hipotesis!$B${f}" for f in range(4, 11))

# ------------------------------------------------------------- Trabajador
ws = hoja("Trabajador", "Salidas de la empresa y valor de las promesas", "Escriba los datos de la persona. La hoja Calculo muestra su tabla de decrementos.", [50, 14, 46])
DATOS = ((4, "Sexo (H o M)", "H", None), (5, "Edad", 45, "0"), (6, "Edad de jubilación", 65, "0"),
         (7, "Pensión mensual de jubilación y de invalidez", 300, "$#,##0"), (8, "Capital por fallecimiento en servicio", 20000, "$#,##0"))
for f, r, dato, nf in DATOS:
    ws[f"A{f}"] = r; entrada(ws, f"B{f}", dato, nf); ws[f"B{f}"].alignment = L_.derecha
L_.lista(ws, "B4", "HM"); L_.entero(ws, "B5", 15, 74); L_.entero(ws, "B6", 50, 75)
ws["C6"] = "Mayor que la edad, y 60 años más como máximo."; ws["C6"].font = CURSIVA
F0, F1 = 6, 66                                         # filas de los años 0 y 60 en la hoja Calculo
R = lambda col: f"Calculo!${col}${F0}:${col}${F1}"
cabecera(ws, 10, ["Cómo saldrá de la empresa", "Probabilidad"]); cabecera(ws, 16, ["Valor de las promesas", "Valor"])
for f, r, fo, nf in (
        (11, "Jubilación en la empresa", f"=INDEX({R('K')},B6-B5+1)", "0.00%"),
        (12, "Fallecimiento en servicio", f"=SUMPRODUCT({R('K')},{R('H')})", "0.00%"),
        (13, "Invalidez", f"=SUMPRODUCT({R('K')},{R('I')})", "0.00%"),
        (14, "Rotación (renuncia o despido)", f"=SUMPRODUCT({R('K')},{R('J')})", "0.00%"),
        (17, "Pensión de jubilación", f"=12*B7*(1+{TASA})^-(B6-B5)*B11*(INDEX(Rentas!$C$6:$C$96,B6-14)-11/24)", "$#,##0"),
        (18, "Pensión de invalidez", f"=12*B7*SUMPRODUCT({R('L')},{R('K')},{R('I')},{R('M')})/(1+{TASA})", "$#,##0"),
        (19, "Capital por fallecimiento en servicio", f"=B8*SUMPRODUCT({R('L')},{R('K')},{R('H')})/(1+{TASA})", "$#,##0"),
        (20, "Total", "=SUM(B17:B19)", "$#,##0"),
        (21, "Renta de $1 al año mientras siga en la empresa", f"=SUMPRODUCT({R('L')},{R('K')},{R('C')})", "0.000"),
        (22, "Aporte anual que financia las promesas", "=B20/B21", "$#,##0")):
    ws[f"A{f}"] = r; formula(ws, f"B{f}", fo, nf)
ws["A20"].font = ws["B20"].font = NEGRITA

# ---------------------------------------------------------------- Calculo
T = "Trabajador!$B${}".format
wc = hoja("Calculo", "Tabla de decrementos de la persona", "Cada fila es un año contado desde hoy. No escriba aquí.", [7, 7, 8, 11, 11, 11, 11, 11, 11, 11, 11, 11, 12])
cabecera(wc, 5, ["Años, k", "Edad", "Trabaja (1 o 0)", "Tasa de fallecimiento", "Tasa de invalidez", "Tasa de rotación", "Sigue un año", "Sale por fallecimiento",
                 "Sale por invalidez", "Sale por rotación", "Sigue al empezar el año", "Descuento", "Pensión de inválido de $1 al año"])
wc.row_dimensions[5].height = 58
for k in range(F1 - F0 + 1):
    f = F0 + k
    wc[f"A{f}"] = k
    formula(wc, f"B{f}", f"={T(5)}+A{f}", "0")
    formula(wc, f"C{f}", f"=IF(B{f}<{T(6)},1,0)", "0")
    formula(wc, f"D{f}", f"=IF(C{f}=1,{qx(f'B{f}', T(4))},0)", "0.000000")
    formula(wc, f"E{f}", f"=IF(C{f}=1,{INV_A}*{INV_B}^(B{f}-30),0)", "0.000000")
    formula(wc, f"F{f}", f"=IF(C{f}=1,{ROT_A}+{ROT_B}*{ROT_C}^(B{f}-20),0)", "0.000000")
    formula(wc, f"G{f}", f"=C{f}*(1-D{f})*(1-E{f})*(1-F{f})", "0.000000")
    for col, tasa in (("H", "D"), ("I", "E"), ("J", "F")):
        formula(wc, f"{col}{f}", f"=IF(C{f}=1,LN(1-{tasa}{f})/LN(G{f})*(1-G{f}),0)", "0.000000")
    formula(wc, f"K{f}", 1 if k == 0 else f"=K{f-1}*G{f-1}", "0.000000")
    formula(wc, f"L{f}", f"=(1+{TASA})^-A{f}", "0.00000")
    formula(wc, f"M{f}", f"=IF(C{f}=1,INDEX(Rentas!$E$6:$E$96,B{f}+1-14)-11/24,0)", "0.0000")
wc.freeze_panes = f"B{F0}"

# ----------------------------------------------------------------- Rentas
wr = hoja("Rentas", "Rentas vitalicias de $1 al año, por recursión", "Para el sexo de la hoja Trabajador. Cada renta sale de la de la edad siguiente. No escriba aquí.", [9, 13, 13, 13, 13])
cabecera(wr, 5, ["Edad", "Vive un año (tabla)", "Renta (tabla)", "Vive un año (inválido)", "Renta (inválido)"])
wr.row_dimensions[5].height = 32
for f, y in enumerate(range(15, 106), 6):
    wr[f"A{f}"] = y
    formula(wr, f"B{f}", f"=1-{qx(f'A{f}', T(4))}", "0.000000")
    formula(wr, f"C{f}", 1 if y == 105 else f"=1+B{f}*C{f+1}/(1+{TASA})", "0.0000")
    formula(wr, f"D{f}", f"={SUP}*B{f}", "0.000000")
    formula(wr, f"E{f}", 1 if y == 105 else f"=1+D{f}*E{f+1}/(1+{TASA})", "0.0000")
wr.freeze_panes = "B6"

# ---------------------------------------------------------------- Estados
we = hoja("Estados", "Activo, inválido, fallecido: la cadena año por año", "Sin rotación. Las hipótesis están en la hoja Hipotesis.",
          [44, 13, 3, 7, 7, 11, 11, 11, 11, 11, 11, 11, 11, 11, 9])
for f, r, dato, nf in ((4, "Sexo (H o M)", "H", None), (5, "Edad", 40, "0"), (6, "Edad a la que termina el contrato", 65, "0"), (7, "Renta anual durante la invalidez", 6000, "$#,##0")):
    we[f"A{f}"] = r; entrada(we, f"B{f}", dato, nf); we[f"B{f}"].alignment = L_.derecha
L_.lista(we, "B4", "HM"); L_.entero(we, "B5", 15, 74); L_.entero(we, "B6", 16, 75)
E0, E1 = 5, 65                                         # filas de los años 0 y 60
S = lambda col: f"${col}${E0}:${col}${E1}"
cabecera(we, 9, ["Rentas de $1 al año y prima", "Valor"]); cabecera(we, 14, ["Al terminar el contrato", "Probabilidad"])
for f, r, fo, nf in ((10, "Mientras siga activo (primas)", f"=SUMPRODUCT({S('N')},{S('K')},{S('O')})", "0.0000"),
                     (11, "Mientras esté inválido (renta)", f"=SUMPRODUCT({S('N')},{S('L')},{S('O')})", "0.0000"),
                     (12, "Prima pura anual", "=B7*B11/B10", "$#,##0.00"),
                     (15, "Activo", f"=INDEX({S('K')},B6-B5+1)", "0.00%"), (16, "Inválido", f"=INDEX({S('L')},B6-B5+1)", "0.00%"), (17, "Fallecido", "=1-B15-B16", "0.00%")):
    we[f"A{f}"] = r; formula(we, f"B{f}", fo, nf)
cabecera(we, 4, ["Años, k", "Edad", "Tasa de fallecimiento", "Tasa de invalidez", "Sigue activo un año", "Pasa a inválido", "Sigue inválido un año", "Activo", "Inválido", "Fallecido",
                 "Descuento", "Cuenta (1 o 0)"], col=4)
we.row_dimensions[4].height = 45
for k in range(E1 - E0 + 1):
    f = E0 + k
    we[f"D{f}"] = k
    dentro = f"E{f}<$B$6"
    formula(we, f"E{f}", f"=$B$5+D{f}", "0")
    formula(we, f"F{f}", f"=IF({dentro},{qx(f'E{f}', '$B$4')},0)", "0.000000")
    formula(we, f"G{f}", f"=IF({dentro},{INV_A}*{INV_B}^(E{f}-30),0)", "0.000000")
    formula(we, f"H{f}", f"=IF({dentro},(1-F{f})*(1-G{f}),0)", "0.000000")
    formula(we, f"I{f}", f"=IF({dentro},LN(1-G{f})/LN(H{f})*(1-H{f}),0)", "0.000000")
    formula(we, f"J{f}", f"=IF({dentro},{SUP}*(1-F{f}),0)", "0.000000")
    formula(we, f"K{f}", 1 if k == 0 else f"=K{f-1}*H{f-1}", "0.000000")
    formula(we, f"L{f}", 0 if k == 0 else f"=K{f-1}*I{f-1}+L{f-1}*J{f-1}", "0.000000")
    formula(we, f"M{f}", f"=IF(E{f}<=$B$6,1-K{f}-L{f},0)", "0.000000")
    formula(we, f"N{f}", f"=(1+{TASA})^-D{f}", "0.00000")
    formula(we, f"O{f}", f"=IF({dentro},1,0)", "0")
we.freeze_panes = "A5"

# --------------------------------------------------------------- Continuo
wt = hoja("Continuo", "Enfermedad con recuperación: pasos de un mes", "Estados: sano (0), enfermo (1) y fallecido (2). Las intensidades son hipotéticas y constantes.", [48, 13, 3, 8, 9, 12, 12, 12, 11])
for f, r, dato, nf in ((4, "Intensidad de enfermar, de 0 a 1", 0.08, "0.000"), (5, "Intensidad de sanar, de 1 a 0", 1.5, "0.000"), (6, "Intensidad de fallecer estando sano, de 0 a 2", 0.002, "0.000"),
                       (7, "Intensidad de fallecer estando enfermo, de 1 a 2", 0.03, "0.000"), (8, "Renta al final de cada mes de enfermedad", 1000, "$#,##0")):
    wt[f"A{f}"] = r; entrada(wt, f"B{f}", dato, nf)
C0, C1 = 5, 125                                        # filas de los meses 0 y 120
cabecera(wt, 10, ["Contrato a diez años", "Valor"]); cabecera(wt, 15, ["Probabilidad de cada estado", "Al cabo de 1 año"]); wt.row_dimensions[15].height = 30
cabecera(wt, 15, ["Al cabo de 10 años"], col=3); wt.column_dimensions["C"].width = 13
for f, r, fo, nf in ((11, "Valor de la renta", f"=B8*SUMPRODUCT($I${C0 + 1}:$I${C1},$G${C0 + 1}:$G${C1})", "$#,##0.00"),
                     (12, "Renta de $1 al principio de cada mes de salud", f"=SUMPRODUCT($I${C0}:$I${C1 - 1},$F${C0}:$F${C1 - 1})", "0.000"),
                     (13, "Prima mensual", "=B11/B12", "$#,##0.00")):
    wt[f"A{f}"] = r; formula(wt, f"B{f}", fo, nf)
for f, r, col in ((16, "Sano", "F"), (17, "Enfermo", "G"), (18, "Fallecido", "H")):
    wt[f"A{f}"] = r; formula(wt, f"B{f}", f"={col}{C0 + 12}", "0.00%"); formula(wt, f"C{f}", f"={col}{C1}", "0.00%")
cabecera(wt, 4, ["Mes, n", "Años, t", "Sano", "Enfermo", "Fallecido", "Descuento"], col=4)
for n in range(C1 - C0 + 1):
    f = C0 + n
    wt[f"D{f}"] = n
    formula(wt, f"E{f}", f"=D{f}/12", "0.000")
    formula(wt, f"F{f}", 1 if n == 0 else f"=F{f-1}+(G{f-1}*$B$5-F{f-1}*($B$4+$B$6))/12", "0.000000")
    formula(wt, f"G{f}", 0 if n == 0 else f"=G{f-1}+(F{f-1}*$B$4-G{f-1}*($B$5+$B$7))/12", "0.000000")
    formula(wt, f"H{f}", f"=1-F{f}-G{f}", "0.000000")
    formula(wt, f"I{f}", f"=(1+{TASA})^-E{f}", "0.00000")
wt.freeze_panes = "A5"

L_.guardar("cap09_decrementos")
print("hoja del capítulo 9 escrita")

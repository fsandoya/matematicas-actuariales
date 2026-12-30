"""Crea la hoja de cálculo del capítulo 7, con fórmulas visibles y sin macros."""
from comun import Libro
from mortalidad import iess2020

H, M = iess2020("h"), iess2020("m")
L_ = Libro("Capítulo 7. Reservas matemáticas", [
    "Tabla: tablas IESS-2020 de afiliados activos.",
    "Poliza: datos del seguro, sus primas y sus reservas al cabo de los años que se indiquen (secciones 7.1, 7.2, 7.4 y 7.6).",
    "Calculo: el detalle año por año, con la reserva vista hacia adelante y hacia atrás y las dos partes de la prima (sección 7.3).",
    "Resultado: lo que gana o pierde una cartera en un año, separado por fuentes (sección 7.5).",
    "Beneficio: la prueba de beneficio con reservas (sección 7.5).", "",
    "Las primas se pagan al principio de cada año. La reserva se calcula al final de cada año, antes de cobrar la prima siguiente.",
    "Fuente de la tabla: IESS, Dirección Actuarial de Investigación y Estadística, Tablas de Mortalidad IESS-2020, período 2012-2020.",
    "La tasa técnica del 4 % y los gastos son hipótesis de trabajo.",
    "Pasados los 100 años casi nadie sigue vivo, y el fondo por póliza en vigor de la hoja Calculo puede apartarse algunos dólares de la reserva: es el redondeo de la computadora.",
])
hoja, cabecera, entrada, formula = L_.hoja, L_.cabecera, L_.entrada, L_.formula
NEGRITA, CURSIVA = L_.fuente(bold=True), L_.fuente(italic=True, color="595959")
F0, F1 = 6, 96                                         # filas del primer año y del último en la hoja de detalle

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

# ------------------------------------------------------------------ Poliza
ws = hoja("Poliza", "Reservas de un seguro", "Escriba los datos del seguro y los años transcurridos. La hoja Calculo muestra el detalle.", [56, 16, 58])
TIPOS = ["Vida entera", "Temporal", "Mixto", "Capital diferido"]
DATOS = ((4, "Tipo de seguro", "Temporal", None), (5, "Sexo (H o M)", "H", None), (6, "Edad al contratar, x", 40, "0"), (7, "Plazo del seguro en años, n", 20, "0"),
         (8, "Años de pago de primas (0 = todo el plazo)", 0, "0"), (9, "Capital asegurado", 80000, "$#,##0"), (10, "Tasa técnica anual, i", 0.04, "0.00%"))
GASTOS = ((12, "Comisión del primer año, parte de la prima", 0.50, "0%"), (13, "Comisión de los demás años, parte de la prima", 0.05, "0%"), (14, "Emisión de la póliza", 120, "$#,##0"),
          (15, "Mantenimiento, al principio de cada año", 30, "$#,##0"), (16, "Liquidación de cada siniestro", 200, "$#,##0"))
for f, r, dato, nf in DATOS + GASTOS + ((21, "Años transcurridos desde la emisión, t", 10, "0"),):
    ws[f"A{f}"] = r; entrada(ws, f"B{f}", dato, nf); ws[f"B{f}"].alignment = L_.derecha
L_.lista(ws, "B4", TIPOS); L_.lista(ws, "B5", "HM"); L_.entero(ws, "B6", 15, 104); L_.entero(ws, "B7", 1, 90); L_.entero(ws, "B8", 0, 90); L_.entero(ws, "B21", 1, 90)
for f, nota in ((4, "La vida entera no usa el plazo."), (8, "Por ejemplo, 20 en una vida entera que se paga en 20 años."), (21, "Un número entero, menor que el plazo.")):
    ws[f"C{f}"] = nota; ws[f"C{f}"].font = CURSIVA
cabecera(ws, 11, ["Gastos", "Dato"]); cabecera(ws, 17, ["Primas", "Valor"]); cabecera(ws, 20, ["Reservas", "Valor"]); cabecera(ws, 28, ["Si deja de pagar", "Valor"])
R = lambda col: f"Calculo!{col}{F0}:{col}{F1}"
N_, T_ = "Calculo!C3", "B21"
for f, r, fo, nf in (
        (18, "Prima pura anual", f"=SUM({R('H')})/SUM({R('J')})", "$#,##0.00"),
        (19, "Prima bruta anual", f"=(SUM({R('H')})+B16*SUM({R('L')})+B14+B15*SUM({R('K')}))/((1-B13)*SUM({R('J')})-(B12-B13)*Calculo!J{F0})", "$#,##0.00"),
        (22, "Valor de las prestaciones futuras", f"=INDEX({R('N')},{T_})", "$#,##0.00"),
        (23, "Valor de las primas puras futuras", f"=B18*INDEX({R('O')},{T_})", "$#,##0.00"),
        (24, "Reserva de prima pura", "=B22-B23", "$#,##0.00"),
        (25, "La misma reserva, mirando hacia atrás", f"=INDEX({R('Q')},{T_})", "$#,##0.00"),
        (26, "Reserva de prima bruta", f"=INDEX({R('V')},{T_})", "$#,##0.00"),
        (27, "Primas brutas pagadas hasta entonces", f"=B19*MIN({T_},Calculo!G3)", "$#,##0"),
        (29, "Seguro saldado: capital que queda asegurado", "=IF(B22>0,B9*B24/B22,0)", "$#,##0"),
        (30, "Seguro prorrogado: años completos de cobertura", f'=COUNTIF({R("W")},"<="&B24)', "0"),
        (31, "Capital que además cobra si llega vivo al final",
         f"=IF(AND(B30>0,B30={N_}-{T_},INDEX({R('F')},{N_})>0),(B24-INDEX({R('W')},{N_}))*INDEX({R('C')},{T_}+1)*(1+B10)^-{T_}/((INDEX({R('C')},{N_})-INDEX({R('D')},{N_}))*INDEX({R('G')},{N_})),0)", "$#,##0")):
    ws[f"A{f}"] = r; formula(ws, f"B{f}", fo, nf)

# ---------------------------------------------------------------- Calculo
S = "Poliza!$B${}".format
wc = hoja("Calculo", "Detalle año por año", "Cada fila es un año del seguro. Las reservas son las del final del año. No escriba aquí.",
          [6, 6, 10, 10, 10, 10, 10, 11, 7, 10, 10, 10, 12, 12, 10, 12, 12, 12, 10, 11, 10, 12, 13])
wc["A3"] = "Años de seguro"; formula(wc, "C3", f'=IF({S(4)}="Vida entera",106-{S(6)},MIN({S(7)},106-{S(6)}))', "0")
wc["E3"] = "Años de primas"; formula(wc, "G3", f"=IF({S(8)}=0,C3,MIN({S(8)},C3))", "0")
wc["C3"].font = wc["G3"].font = NEGRITA
cabecera(wc, 5, ["Año", "Edad", "Vive al empezar", "Fallece en el año", "Pago si fallece", "Pago si vive", "Descuento", "Prestaciones", "¿Hay prima?", "Primas", "En vigor", "Fallecimiento con pago",
                 "Probabilidad de fallecer", "Prestaciones futuras", "Primas futuras de $1", "Reserva de prima pura", "Fondo por póliza en vigor", "Capital en riesgo", "Prima de riesgo",
                 "Prima de ahorro", "Gastos futuros", "Reserva de prima bruta", "Costo de seguir asegurado desde t"])
wc.row_dimensions[5].height = 58
todo = lambda col: f"${col}${F0}:${col}${F1}"
for k in range(F1 - F0 + 1):
    f = F0 + k
    sig = f"{{}}{f + 1}:{{}}${F1}".format             # desde la fila siguiente hasta la última
    wc[f"A{f}"] = k + 1
    formula(wc, f"B{f}", f"={S(6)}+A{f}-1", "0")
    formula(wc, f"C{f}", f"={ele(f'B{f}', S(5))}/{ele(S(6), S(5))}", "0.00000")
    formula(wc, f"D{f}", f"=({ele(f'B{f}', S(5))}-{ele(f'B{f}+1', S(5))})/{ele(S(6), S(5))}", "0.00000")
    formula(wc, f"E{f}", f'=IF(AND(A{f}<=$C$3,{S(4)}<>"Capital diferido"),{S(9)},0)', "#,##0")
    formula(wc, f"F{f}", f'=IF(AND(A{f}=$C$3,OR({S(4)}="Mixto",{S(4)}="Capital diferido")),{S(9)},0)', "#,##0")
    formula(wc, f"G{f}", f"=(1+{S(10)})^-A{f}", "0.00000")
    formula(wc, f"H{f}", f"=G{f}*(D{f}*E{f}+(C{f}-D{f})*F{f})", "#,##0.00")
    formula(wc, f"I{f}", f"=IF(A{f}<=$G$3,1,0)", "0")
    formula(wc, f"J{f}", f"=I{f}*C{f}*G{f}*(1+{S(10)})", "0.00000")
    formula(wc, f"K{f}", f"=IF(A{f}<=$C$3,C{f}*G{f}*(1+{S(10)}),0)", "0.00000")
    formula(wc, f"L{f}", f"=IF(E{f}>0,D{f}*G{f},0)", "0.00000")
    formula(wc, f"M{f}", f"=IF(C{f}>0,D{f}/C{f},0)", "0.00000")
    if f < F1:
        formula(wc, f"N{f}", f"=IF(A{f}<$C$3,SUM({sig('H', 'H')})/(C{f + 1}*G{f}),IF(A{f}=$C$3,F{f},0))", "#,##0.00")
        formula(wc, f"O{f}", f"=IF(A{f}<$C$3,SUM({sig('J', 'J')})/(C{f + 1}*G{f}),0)", "0.0000")
        formula(wc, f"U{f}", f"=IF(A{f}<$C$3,({S(16)}*SUM({sig('L', 'L')})+{S(15)}*SUM({sig('K', 'K')}))/(C{f + 1}*G{f}),0)", "#,##0.00")
    else:
        formula(wc, f"N{f}", f"=IF(A{f}=$C$3,F{f},0)", "#,##0.00"); formula(wc, f"O{f}", 0, "0.0000"); formula(wc, f"U{f}", 0, "#,##0.00")
    formula(wc, f"P{f}", f"=N{f}-{S(18)}*O{f}", "#,##0.00")
    antes = "0" if k == 0 else f"Q{f - 1}"
    formula(wc, f"Q{f}", f"=IF(AND(A{f}<=$C$3,M{f}<1),(({antes}+{S(18)}*I{f})*(1+{S(10)})-M{f}*E{f})/(1-M{f}),0)", "#,##0.00")
    formula(wc, f"R{f}", f"=IF(A{f}<=$C$3,E{f}-P{f},0)", "#,##0.00")
    formula(wc, f"S{f}", f"=IF(A{f}<=$C$3,M{f}*R{f}/(1+{S(10)}),0)", "#,##0.00")
    formula(wc, f"T{f}", f"=IF(A{f}<=$C$3,P{f}/(1+{S(10)})-{'0' if k == 0 else f'P{f - 1}'},0)", "#,##0.00")
    formula(wc, f"V{f}", f"=IF(A{f}<$C$3,N{f}+U{f}-{S(19)}*(1-{S(13)})*O{f},IF(A{f}=$C$3,F{f},0))", "#,##0.00")
    formula(wc, f"W{f}", f'=IF(AND(A{f}>{S(21)},A{f}<=$C$3),SUMPRODUCT(({todo("A")}>{S(21)})*({todo("A")}<=A{f})*{todo("D")}*{todo("E")}*{todo("G")})'
                         f'/(INDEX({todo("C")},{S(21)}+1)*(1+{S(10)})^-{S(21)}),"")', "#,##0.00")
wc.freeze_panes = f"C{F0}"

# -------------------------------------------------------------- Resultado
wr = hoja("Resultado", "Resultado de un año por fuentes", "Una cartera de pólizas iguales a la de la hoja Poliza, que empieza un año cualquiera desde el segundo.", [62, 16, 50])
for f, r, dato, nf in ((4, "Año de la póliza que se analiza", 11, "0"), (5, "Pólizas en vigor al empezar el año", 1000, "#,##0"), (6, "Fallecimientos en el año", 3, "0"),
                       (7, "Interés que ganó el dinero", 0.052, "0.00%"), (8, "Gasto de mantenimiento por póliza", 34, "$#,##0.00")):
    wr[f"A{f}"] = r; entrada(wr, f"B{f}", dato, nf)
L_.entero(wr, "B4", 2, 90); L_.entero(wr, "B5", 1, 100000000); L_.entero(wr, "B6", 0, 100000000)
wr["C4"] = "Del 2 en adelante: el primer año tiene gastos de emisión."; wr["C4"].font = CURSIVA
cabecera(wr, 10, ["Lo previsto por la base técnica", "Valor"]); cabecera(wr, 19, ["Resultado del año", "Valor"])
PAGO = f"INDEX({R('E')},B4)"
for f, r, fo, nf in (
        (11, "Reserva de prima bruta al empezar el año, por póliza", f"=INDEX({R('V')},B4-1)", "$#,##0.00"),
        (12, "Prima bruta", f"=Poliza!B19*INDEX({R('I')},B4)", "$#,##0.00"),
        (13, "Gastos al empezar el año: mantenimiento y comisión", "=Poliza!B15+Poliza!B13*B12", "$#,##0.00"),
        (14, "Probabilidad de fallecer en el año", f"=INDEX({R('M')},B4)", "0.000000"),
        (15, "Fallecimientos esperados", "=B5*B14", "0.000"),
        (16, "Reserva de prima bruta al terminar el año, por póliza", f"=INDEX({R('V')},B4)", "$#,##0.00"),
        (17, "Capital en riesgo, con el gasto de liquidación", f"={PAGO}+IF({PAGO}>0,Poliza!B16,0)-B16", "$#,##0.00"),
        (20, "Por interés", "=B5*(B7-Poliza!B10)*(B11+B12-B13)", "$#,##0"),
        (21, "Por mortalidad", "=(B15-B6)*B17", "$#,##0"),
        (22, "Por gastos", "=B5*(Poliza!B15-B8)*(1+B7)", "$#,##0"),
        (23, "Total", "=SUM(B20:B22)", "$#,##0"),
        (24, "Comprobación: el total, calculado directamente", "=B5*(B11+B12-B8-Poliza!B13*B12)*(1+B7)-B6*(B17+B16)-(B5-B6)*B16", "$#,##0")):
    wr[f"A{f}"] = r; formula(wr, f"B{f}", fo, nf)
wr["B23"].font = NEGRITA

# -------------------------------------------------------------- Beneficio
wb_ = hoja("Beneficio", "Prueba de beneficio con reservas", "A la derecha, el resultado esperado de cada año. Compare las tres opciones de la celda B6.", [56, 16, 3, 6, 11, 10, 10, 10, 11, 10, 11, 11, 11, 11])
for f, r, dato, nf in ((4, "Mortalidad esperada, respecto de la tabla", 0.90, "0%"), (5, "Interés que gana el dinero", 0.05, "0.00%"),
                       (6, "Reserva: 0 = ninguna, 1 = de prima pura, 2 = de prima bruta", 2, "0"), (7, "Tasa para descontar los resultados", 0.05, "0.00%")):
    wb_[f"A{f}"] = r; entrada(wb_, f"B{f}", dato, nf)
L_.entero(wb_, "B6", 0, 2)
cabecera(wb_, 9, ["Resultado", "Valor"])
B0, B1 = 5, 95
col = lambda c: f"{c}{B0}:{c}{B1}"
for f, r, fo, nf in ((10, "Valor presente de los resultados esperados", f"=SUMPRODUCT({col('N')},(1+B7)^-{col('D')})", "$#,##0.00"),
                     (11, "Valor presente de las primas esperadas", f"=SUMPRODUCT({col('F')},{col('G')},(1+B7)^(1-{col('D')}))", "$#,##0.00"),
                     (12, "Margen de beneficio", "=B10/B11", "0.0%"), (13, "Resultado esperado del primer año", f"=N{B0}", "$#,##0.00")):
    wb_[f"A{f}"] = r; formula(wb_, f"B{f}", fo, nf)
cabecera(wb_, 4, ["Año", "Mortalidad esperada", "En vigor al empezar", "Prima", "Gastos", "Reserva al empezar", "Intereses", "Siniestros", "Reserva al terminar", "Resultado", "Resultado esperado"], col=4)
wb_.row_dimensions[4].height = 45
elegida = lambda c: f"IF($B$6=1,Calculo!P{c},IF($B$6=2,Calculo!V{c},0))"
for k in range(B1 - B0 + 1):
    f, c = B0 + k, F0 + k
    formula(wb_, f"D{f}", f"=Calculo!A{c}", "0")
    formula(wb_, f"E{f}", f"=MIN(1,$B$4*Calculo!M{c})", "0.00000")
    formula(wb_, f"F{f}", 1 if k == 0 else f"=IF(D{f}<=Calculo!$C$3,F{f-1}*(1-E{f-1}),0)", "0.0000")
    formula(wb_, f"G{f}", f"={S(19)}*Calculo!I{c}", "#,##0.00")
    formula(wb_, f"H{f}", f"=G{f}*{S(13)}+IF(D{f}<=Calculo!$C$3,{S(15)},0)+IF(D{f}=1,{S(14)}+({S(12)}-{S(13)})*G{f},0)", "#,##0.00")
    formula(wb_, f"I{f}", 0 if k == 0 else f"=IF(D{f}<=Calculo!$C$3,{elegida(c - 1)},0)", "#,##0.00")
    formula(wb_, f"J{f}", f"=(I{f}+G{f}-H{f})*$B$5", "#,##0.00")
    formula(wb_, f"K{f}", f"=E{f}*(Calculo!E{c}+IF(Calculo!E{c}>0,{S(16)},0))+(1-E{f})*Calculo!F{c}", "#,##0.00")
    formula(wb_, f"L{f}", f"=IF(D{f}<Calculo!$C$3,(1-E{f})*{elegida(c)},0)", "#,##0.00")
    formula(wb_, f"M{f}", f"=I{f}+G{f}-H{f}+J{f}-K{f}-L{f}", "#,##0.00")
    formula(wb_, f"N{f}", f"=F{f}*M{f}", "#,##0.00")

L_.guardar("cap07_reservas")

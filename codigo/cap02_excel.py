"""Crea la hoja de cálculo del capítulo 2, con fórmulas visibles y sin macros."""
from openpyxl.formatting.rule import FormulaRule

from cap02_ajuste import ajustar
from cap02_numeros import GRUPO
from comun import Libro
from mortalidad import iess2020

H, M = iess2020("h"), iess2020("m")
L_ = Libro("Capítulo 2. Modelos de supervivencia y tablas de mortalidad", [
    "Tabla: tablas IESS-2020 de afiliados activos y columnas derivadas (secciones 2.3 a 2.5).",
    "Calculadora: probabilidades, esperanza de vida y número de supervivientes de un grupo.",
    "Grupo: jubilados esperados de una empresa con personal de varias edades (secciones 2.3 y 2.5).",
    "Actualizacion: comparación entre fallecimientos observados y esperados (sección 2.3).",
    "Fracciones: las dos hipótesis para edades no enteras (sección 2.6).",
    "Leyes: comparación de la tabla con las leyes de Gompertz y Makeham (sección 2.7).",
    "Empresas: ley de Lomax con parámetros hipotéticos (sección 2.8).", "",
    "Fuente de la tabla: IESS, Dirección Actuarial de Investigación y Estadística, Tablas de Mortalidad IESS-2020, período 2012-2020.",
    "Los valores de q(x) son los publicados. Las demás columnas se calculan aquí con fallecimientos uniformes en cada año.",
])
hoja, cabecera, entrada = L_.hoja, L_.cabecera, L_.entrada
NEGRITA = L_.fuente(bold=True)

# ------------------------------------------------------------------ Tabla
ws = hoja("Tabla", "Tablas IESS-2020 de afiliados activos", "Cambie q(x) o la raíz y todo se recalcula.", [7] + [12, 11, 10, 11, 10] * 2)
ws["A3"] = "Raíz"
entrada(ws, "B3", 100000, "#,##0")
ws.cell(4, 2, "Hombres").font = ws.cell(4, 7, "Mujeres").font = NEGRITA
cabecera(ws, 5, ["Edad x"] + ["q(x)", "l(x)", "d(x)", "L(x)", "e(x)"] * 2)
P, U = 6, 96                                          # filas de las edades 15 y 105
for i, x in enumerate(range(15, 106)):
    f = P + i
    ws.cell(f, 1, x)
    for t, (q, l, d, L, e) in ((H, "BCDEF"), (M, "GHIJK")):
        entrada(ws, f"{q}{f}", round(float(t.q(x)), 8), "0.00000000")
        ws[f"{l}{f}"] = "=$B$3" if f == P else f"={l}{f-1}*(1-{q}{f-1})"
        ws[f"{d}{f}"] = f"={l}{f}*{q}{f}"
        ws[f"{L}{f}"] = f"={l}{f}-{d}{f}/2"
        ws[f"{e}{f}"] = f"=SUM({L}{f}:{L}${U})/{l}{f}"
        for c in (l, d, L):
            ws[f"{c}{f}"].number_format = "#,##0.00"
        ws[f"{e}{f}"].number_format = "0.00"
ws.freeze_panes = "B6"

# ------------------------------------------------------------ Calculadora
ws = hoja("Calculadora", "Probabilidades con la tabla", "Elija sexo, edad y plazos enteros. La suma de edad y plazos no puede pasar de 105.", [58, 16, 44])
datos = [("Sexo (H o M)", "H"), ("Edad actual, x", 35), ("Años de espera, m", 30), ("Años del intervalo, n", 5), ("Número de personas en el grupo", 62)]
for i, (r, v) in enumerate(datos, 4):
    ws.cell(i, 1, r)
    entrada(ws, f"B{i}", v)
L_.lista(ws, "B4", "HM"); L_.entero(ws, "B5", 15, 105); L_.entero(ws, "B6:B7", 0, 90)
ws["A10"] = "Edad y plazos dentro de la tabla"
ws["B10"] = '=IF(B5+B6+B7<=105,"sí","NO")'
ele = lambda edad: f"INDEX(Tabla!$C${P}:$H${U},{edad}-14,IF($B$4=\"H\",1,6))"
filas = [
    ("l(x)", f"={ele('B5')}", "#,##0.00"), ("l(x+m)", f"={ele('(B5+B6)')}", "#,##0.00"), ("l(x+m+n)", f"={ele('(B5+B6+B7)')}", "#,##0.00"),
    ("Probabilidad de vivir m años más", "=B13/B12", "0.0000"), ("Probabilidad de fallecer antes de m años", "=1-B15", "0.0000"),
    ("Probabilidad de fallecer entre x+m y x+m+n", "=(B13-B14)/B12", "0.0000"),
    ("Probabilidad de fallecer en n años, si llega a x+m", "=(B13-B14)/B13", "0.0000"),
    ("Esperanza de vida completa a la edad x", f"=INDEX(Tabla!$F${P}:$K${U},B5-14,IF(B4=\"H\",1,6))", "0.00"),
    ("Esperanza de vida completa a la edad x+m", f"=INDEX(Tabla!$F${P}:$K${U},B5+B6-14,IF(B4=\"H\",1,6))", "0.00"),
    ("Años que se espera vivir en los próximos m", "=B19-B15*B20", "0.00"),
    ("Supervivientes esperados del grupo tras m años", "=B8*B15", "#,##0.0"),
    ("Desviación estándar del número de supervivientes", "=SQRT(B8*B15*B16)", "#,##0.0"),
    ("Límite inferior del 95 % (aproximación normal)", "=B22-1.96*B23", "#,##0"),
    ("Límite superior del 95 % (aproximación normal)", "=B22+1.96*B23", "#,##0"),
]
cabecera(ws, 11, ["Resultado", "Valor"])
for i, (r, fo, nf) in enumerate(filas, 12):
    ws.cell(i, 1, r); ws.cell(i, 2, fo).number_format = nf
ws.conditional_formatting.add("B10", FormulaRule(formula=['B10="NO"'], font=L_.fuente(bold=True, color="C00000")))

# ----------------------------------------------------------------- Grupo
ws = hoja("Grupo", "Jubilados esperados de una empresa", "Escriba la edad media y el número de personas de cada tramo. Deje en cero los tramos que no use.",
          [10, 10, 12, 10.5, 9.5, 9.5, 12, 10.5, 9.5])
ws["A4"] = "Edad de jubilación"
entrada(ws, "D4", 65)
cabecera(ws, 6, ["Edad media", "Hombres", "Prob. de llegar", "Esperados", "Varianza", "Mujeres", "Prob. de llegar", "Esperadas", "Varianza"])
G1, G2 = 7, 12
for f, (e, h, m) in zip(range(G1, G2 + 1), (*GRUPO, (40, 0, 0), (40, 0, 0))):
    entrada(ws, f"A{f}", e); entrada(ws, f"B{f}", h); entrada(ws, f"F{f}", m)
    for n, p, esp, var, col in (("B", "C", "D", "E", "C"), ("F", "G", "H", "I", "H")):
        rango = f"Tabla!${col}${P}:${col}${U}"
        ws[f"{p}{f}"] = f"=INDEX({rango},$D$4-14)/INDEX({rango},$A{f}-14)"; ws[f"{p}{f}"].number_format = "0.0000"
        ws[f"{esp}{f}"] = f"={n}{f}*{p}{f}"; ws[f"{esp}{f}"].number_format = "0.0"
        ws[f"{var}{f}"] = f"={esp}{f}*(1-{p}{f})"; ws[f"{var}{f}"].number_format = "0.00"
ws["A13"] = "Total"
for c, nf in zip("BDEFHI", ("0", "0.0", "0.00") * 2):
    ws[f"{c}13"] = f"=SUM({c}{G1}:{c}{G2})"; ws[f"{c}13"].number_format = nf
for c in "ABCDEFGHI":
    ws[f"{c}13"].font = NEGRITA; ws[f"{c}13"].border = L_.linea_arriba
for f, r, fo, nf in ((15, "Jubilados esperados, total", "=D13+H13", "0.0"), (16, "Desviación estándar", "=SQRT(E13+I13)", "0.0"),
                     (17, "Límite inferior del 95 %", "=D15-1.96*D16", "0"), (18, "Límite superior del 95 %", "=D15+1.96*D16", "0")):
    ws[f"A{f}"] = r; ws[f"D{f}"] = fo; ws[f"D{f}"].number_format = nf

# ---------------------------------------------------------- Actualizacion
ws = hoja("Actualizacion", "¿Sigue siendo válida la tabla?", "Compara los fallecimientos observados con los que anuncia la tabla. Datos de ejemplo hipotéticos.", [46, 16, 16, 16])
ws["A4"] = "Sexo (H o M)"; entrada(ws, "B4", "H"); L_.lista(ws, "B4", "HM")
cabecera(ws, 6, ["Edad", "Años-persona", "q(x)", "Fallecimientos esperados"])
for f, (e, n) in enumerate(((65, 720), (70, 540), (75, 360)), 7):
    entrada(ws, f"A{f}", e); ws[f"A{f}"].alignment = L_.centro; entrada(ws, f"B{f}", n)
    ws[f"C{f}"] = f'=INDEX(Tabla!$B${P}:$G${U},A{f}-14,IF($B$4="H",1,6))'; ws[f"C{f}"].number_format = "0.00000"
    ws[f"D{f}"] = f"=B{f}*C{f}"; ws[f"D{f}"].number_format = "0.0"
ws["A11"] = "Fallecimientos observados"; entrada(ws, "B11", 29)
for f, r, fo, nf in ((12, "Fallecimientos esperados", "=SUM(D7:D9)", "0.0"), (13, "Razón observados / esperados", "=B11/B12", "0.00"),
                     (14, "Límite inferior de la razón por azar (95 %)", "=1-1.96/SQRT(B12)", "0.00"), (15, "Límite superior de la razón por azar (95 %)", "=1+1.96/SQRT(B12)", "0.00")):
    ws[f"A{f}"] = r; ws[f"B{f}"] = fo; ws[f"B{f}"].number_format = nf
ws["A16"] = "Conclusión"; ws["B16"] = '=IF(OR(B13<B14,B13>B15),"La diferencia no se explica solo por azar","Compatible con el azar")'

# ------------------------------------------------------------- Fracciones
ws = hoja("Fracciones", "Edades no enteras", "Probabilidad de fallecer en una fracción s del año y fuerza de mortalidad en ese punto.", [34, 20, 20])
ws["A4"], ws["A5"] = "Probabilidad anual, q(x)", "Fracción de año, s (entre 0 y 1)"
entrada(ws, "B4", round(float(H.q(90)), 8), "0.00000000"); entrada(ws, "B5", 0.5, "0.00")
cabecera(ws, 7, ["", "Fallecimientos uniformes", "Fuerza constante"])
ws["A8"], ws["A9"] = "Probabilidad de fallecer en s", "Fuerza de mortalidad en x+s"
for c, a, b in (("B", "=B5*B4", "=B4/(1-B5*B4)"), ("C", "=1-(1-B4)^B5", "=-LN(1-B4)")):
    ws[f"{c}8"], ws[f"{c}9"] = a, b
    ws[f"{c}8"].number_format = ws[f"{c}9"].number_format = "0.00000"

# ------------------------------------------------------------------ Leyes
ws = hoja("Leyes", "Tabla y leyes de Gompertz y Makeham",
          "Parámetros de máxima verosimilitud, edades 35 a 90. Con Solver puede maximizar la celda de la suma cambiando los parámetros.", [30, 16, 16, 16, 16, 16, 16, 16])
cabecera(ws, 4, ["Parámetro", "H Gompertz", "H Makeham", "M Gompertz"])
par = [ajustar(H, 35, 90, False), ajustar(H, 35, 90, True), ajustar(M, 35, 90, False)]
for f, nombre, j in ((5, "A", 0), (6, "B", 1), (7, "c", 2)):
    ws.cell(f, 1, nombre)
    for c, p in zip("BCD", par):
        entrada(ws, f"{c}{f}", float(p[j]), "0.000000E+00" if j == 1 else "0.000000")
ws["A8"], ws["A9"] = "Años en que se duplica Bc^x", "Suma de la log-verosimilitud"
cabecera(ws, 11, ["Edad x", "Tabla H", "Gompertz H", "Makeham H", "Tabla M", "Gompertz M"])
LP, LU = 12, 12 + 55
for i, x in enumerate(range(35, 91)):
    f, ft = LP + i, P + x - 15
    ws.cell(f, 1, x)
    ws[f"B{f}"], ws[f"E{f}"] = f"=Tabla!B{ft}", f"=Tabla!G{ft}"
    for c, k in (("C", "B"), ("D", "C"), ("F", "D")):
        ws[f"{c}{f}"] = f"=1-EXP(-{k}$5-{k}$6*{k}$7^$A{f}*({k}$7-1)/LN({k}$7))"
    for c in "BCDEF":
        ws[f"{c}{f}"].number_format = "0.000000"
for k, q, l, d in (("B", "C", "C", "D"), ("C", "D", "C", "D"), ("D", "F", "H", "I")):
    ws[f"{k}8"] = f"=LN(2)/LN({k}7)"; ws[f"{k}8"].number_format = "0.00"
    rq = f"{q}{LP}:{q}{LU}"; a, b = P + 20, P + 75
    ws[f"{k}9"] = f"=SUMPRODUCT(Tabla!{d}{a}:{d}{b},LN({rq}))+SUMPRODUCT(Tabla!{l}{a}:{l}{b}-Tabla!{d}{a}:{d}{b},LN(1-{rq}))"
    ws[f"{k}9"].number_format = "#,##0.00"
ws.freeze_panes = "B12"

# --------------------------------------------------------------- Empresas
ws = hoja("Empresas", "Riesgo de quiebra con la ley de Lomax", "Parámetros hipotéticos: en un caso real se estiman con datos.", [46, 16, 16, 16, 16])
for f, r, v, nf in ((4, "Parámetro a (mayor que 1)", 1.6, "0.00"), (5, "Parámetro b (años)", 6, "0.00"), (6, "Plazo del préstamo (años)", 3, "0"),
                    (7, "Importe del préstamo", 50000, "$#,##0"), (8, "Parte que se pierde si hay quiebra", 0.6, "0%")):
    ws.cell(f, 1, r); entrada(ws, f"B{f}", v, nf)
cabecera(ws, 10, ["Antigüedad de la empresa (años)", "", "", "", ""])
for c, v in zip("BCDE", (0, 5, 10, 15)):
    entrada(ws, f"{c}10", v)
    for f, fo, nf in ((11, f"=$B$4/($B$5+{c}10)", "0.000"), (12, f"=1-(1+$B$6/($B$5+{c}10))^(-$B$4)", "0.000"),
                      (13, f"=($B$5+{c}10)/($B$4-1)", "0.0"), (14, f"=$B$7*$B$8*{c}12", "$#,##0")):
        ws[f"{c}{f}"] = fo; ws[f"{c}{f}"].number_format = nf
for f, r in ((11, "Fuerza de quiebra (por año)"), (12, "Probabilidad de quiebra en el plazo"), (13, "Vida restante esperada (años)"), (14, "Pérdida esperada, sin descontar")):
    ws.cell(f, 1, r)

L_.guardar("cap02_supervivencia")

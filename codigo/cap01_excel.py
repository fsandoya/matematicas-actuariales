"""Crea la hoja de cálculo del capítulo 1, con fórmulas visibles y sin macros."""
from cap01_numeros import AL_DEN, AL_PEN, AL_VIDA_PCT, C, EC_PIB, EC_POB, EC_PRIMAS, EC_VIDA, FIJOS, G, GAMMA, M_PIB, M_POB, M_PRIMAS, M_VIDA, NIVEL, Q40, REC, UTILIDAD, VARIABLES, W
from comun import Libro

K_MAX = 300                                            # siniestros que caben en el cuadro de la hoja Reparto
L_ = Libro("Capítulo 1. Seguros, riesgo y utilidad", [
    "Utilidad: el riesgo de una persona, la prima que pide el asegurador y la prima máxima que pagaría el asegurado con tres utilidades (secciones 1.2, 1.3 y 1.5).",
    "Reparto: el mismo riesgo repartido entre N socios independientes, y el aporte fijo que necesita un fondo común (sección 1.4).",
    "Cobertura: cuánto conviene asegurar cuando la prima lleva recargos (sección 1.5 y problema R1.5).",
    "Mercado: penetración y densidad del seguro en un país (sección 1.6).", "",
    "En las tres primeras hojas la pérdida es de todo o nada: ocurre con una probabilidad q y, si ocurre, cuesta C. La pérdida debe ser menor que el patrimonio.",
    f"La hoja Reparto calcula hasta {K_MAX} siniestros en el año: sirve mientras se esperen menos de 200.",
    "La probabilidad del caso es la de fallecer entre los 40 y los 41 años en la tabla IESS-2020 de hombres. Los recargos, los gastos y la utilidad de la prima son hipotéticos.",
    "Fuentes de la hoja Mercado: MAPFRE Economics (2026), El mercado asegurador latinoamericano en 2025; Banco Central del Ecuador (2026), cuentas nacionales",
    "trimestrales; INEC, proyecciones de población, revisión 2024.",
])
hoja, cabecera, entrada, formula = L_.hoja, L_.cabecera, L_.entrada, L_.formula
CURSIVA = L_.fuente(italic=True, color="595959")


def rotulos(ws, pares, col="A"):
    for f, texto in pares:
        ws[f"{col}{f}"] = texto


# ------------------------------------------------------------------ Utilidad
ws = hoja("Utilidad", "Utilidad esperada y prima máxima", "Escriba el riesgo en B4:B7 y los recargos del asegurador en B10:B13.", [50, 15, 15, 15])
for f, r, dato, nf in ((4, "Patrimonio, w", W, "$#,##0"), (5, "Pérdida, C", C, "$#,##0"), (6, "Probabilidad de la pérdida, q", Q40, "0.00000000"),
                       (7, "Aversión al riesgo de la utilidad exponencial", GAMMA, "0.0000000")):
    ws[f"A{f}"] = r; entrada(ws, f"B{f}", dato, nf)
cabecera(ws, 9, ["La prima que pide el asegurador", "Valor"])
for f, r, dato, nf in ((10, "Recargo de seguridad, sobre la prima pura", REC, "0%"), (11, "Gastos fijos por póliza", FIJOS, "$#,##0.00"),
                       (12, "Gastos variables, parte de la prima", VARIABLES, "0%"), (13, "Utilidad, parte de la prima", UTILIDAD, "0%")):
    ws[f"A{f}"] = r; entrada(ws, f"B{f}", dato, nf)
for f, r, fo in ((14, "Prima pura", "=ROUND(B5*B6,2)"), (15, "Prima pura con el recargo de seguridad", "=ROUND(B14*(1+B10),2)"),
                 (16, "Prima bruta, G", "=ROUND((B15+B11)/(1-B12-B13),2)")):
    ws[f"A{f}"] = r; formula(ws, f"B{f}", fo, "$#,##0.00")
cabecera(ws, 18, ["El riesgo", "Valor"])
for f, r, fo, nf in ((19, "Pérdida esperada", "=B5*B6", "$#,##0.00"), (20, "Varianza", "=B5^2*B6*(1-B6)", "#,##0"), (21, "Desviación estándar", "=SQRT(B20)", "$#,##0.00")):
    ws[f"A{f}"] = r; formula(ws, f"B{f}", fo, nf)
cabecera(ws, 23, ["Lo que pagaría el asegurado, según su utilidad", "Logarítmica", "Raíz cuadrada", "Exponencial"])
rotulos(ws, ((24, "Equivalente cierto"), (25, "Prima máxima"), (26, "Recargo máximo"), (27, "Recargo máximo, en % de la pérdida esperada"),
             (28, "Aversión al riesgo en la riqueza esperada"), (29, "Recargo con la fórmula del riesgo pequeño"),
             (30, "¿Le conviene el seguro por la prima bruta?"), (31, "Lo que gana si lo compra")))
formula(ws, "B24", "=EXP((1-B6)*LN(B4)+B6*LN(B4-B5))", "$#,##0.00"); formula(ws, "C24", "=((1-B6)*SQRT(B4)+B6*SQRT(B4-B5))^2", "$#,##0.00")
formula(ws, "D24", "=B4-D25", "$#,##0.00")
formula(ws, "B25", "=B4-B24", "$#,##0.00"); formula(ws, "C25", "=B4-C24", "$#,##0.00"); formula(ws, "D25", "=LN(1-B6+B6*EXP(B7*B5))/B7", "$#,##0.00")
formula(ws, "B28", "=1/(B4-B19)", "0.0000000"); formula(ws, "C28", "=1/(2*(B4-B19))", "0.0000000"); formula(ws, "D28", "=B7", "0.0000000")
for c in "BCD":
    formula(ws, f"{c}26", f"=ROUND({c}25,2)-$B$14", "$#,##0.00"); formula(ws, f"{c}27", f"={c}26/$B$14", "0.0%")
    formula(ws, f"{c}29", f"={c}28*$B$20/2", "$#,##0.00")
    formula(ws, f"{c}30", f'=IF({c}25>=$B$16,"Sí","No")'); ws[f"{c}30"].alignment = L_.derecha
    formula(ws, f"{c}31", f"={c}25-$B$16", "$#,##0.00")

# ------------------------------------------------------------------ Reparto
F0, F1 = 13, 13 + K_MAX
wr = hoja("Reparto", "El riesgo repartido entre N socios", "Los socios pagan a partes iguales las pérdidas de todos. Sus riesgos son independientes.", [52, 15, 3, 12, 14, 14, 14, 16])
for f, r, dato, nf in ((4, "Número de socios, N", 10_000, "#,##0"), (5, "Pérdida de cada socio, C", C, "$#,##0"), (6, "Probabilidad de la pérdida, q", Q40, "0.00000000"),
                       (7, "Patrimonio de cada socio, w", W, "$#,##0"), (8, "Proporción de años en que el aporte fijo debe alcanzar", NIVEL, "0.0%"),
                       (9, "Aporte fijo que se quiere probar", G, "$#,##0.00"), (10, "Correlación entre dos socios (solo cambia B16)", 0, "0.00")):
    wr[f"A{f}"] = r; entrada(wr, f"B{f}", dato, nf)
L_.entero(wr, "B4", 1, 100_000)
P, AC = f"$E${F0}:$E${F1}", f"$F${F0}:$F${F1}"
cabecera(wr, 12, ["Lo que le toca a cada socio", "Valor"])
for f, r, fo, nf in ((13, "Siniestros esperados en el año", "=B4*B6", "0.00"), (14, "Pérdida esperada por socio", "=B5*B6", "$#,##0.00"),
                     (15, "Desviación estándar de un socio solo", "=B5*SQRT(B6*(1-B6))", "$#,##0.00"),
                     (16, "Desviación estándar de la parte de cada socio", "=B15*SQRT(B10+(1-B10)/B4)", "$#,##0.00"),
                     (17, "Equivalente cierto del socio (utilidad logarítmica)", f"=EXP(SUM($H${F0}:$H${F1})/F{F1})", "$#,##0.00"),
                     (18, "Recargo máximo por librarse de su parte", "=B7-B17-B14", "$0.0000")):
    wr[f"A{f}"] = r; formula(wr, f"B{f}", fo, nf)
cabecera(wr, 20, ["El fondo que cobra un aporte fijo", "Valor"])
for f, r, fo, nf in ((21, "Siniestros que no se superan en la proporción de años de B8", f'=COUNTIF({AC},"<"&B8)', "0"),
                     (22, "Aporte que alcanza para pagarlos", "=B5*B21/B4", "$#,##0.00"), (23, "Veces la pérdida esperada", "=B22/B14", "0.00"),
                     (24, "Siniestros que paga el aporte de B9", "=INT(B4*B9/B5+0.000000001)", "0"),
                     (25, "Probabilidad de que el aporte de B9 no alcance", f"=IF(B24>={K_MAX},0,1-INDEX({AC},B24+1))", "0.0%"),
                     (26, "Probabilidad que queda fuera del cuadro (debe ser casi 0)", f"=1-F{F1}", "0.000000")):
    wr[f"A{f}"] = r; formula(wr, f"B{f}", fo, nf)
cabecera(wr, 12, ["Siniestros, k", "Probabilidad", "Acumulada", "Parte de cada socio", "Probabilidad por ln(w − parte)"], col=4)
wr.row_dimensions[12].height = 44
for k in range(K_MAX + 1):
    f = F0 + k
    wr[f"D{f}"] = k
    formula(wr, f"E{f}", f"=IF(D{f}<=$B$4,BINOMDIST(D{f},$B$4,$B$6,0),0)", "0.000000")
    formula(wr, f"F{f}", f"=E{f}" if k == 0 else f"=F{f-1}+E{f}", "0.000000")
    formula(wr, f"G{f}", f"=$B$5*D{f}/$B$4", "$#,##0.00")
    formula(wr, f"H{f}", f"=IF(D{f}<=$B$4,E{f}*LN($B$7-G{f}),0)", "0.000000")

# ------------------------------------------------------------------ Cobertura
wc = hoja("Cobertura", "Cuánto asegurar", "El asegurado conserva una parte h de la pérdida y asegura el resto. La prima es proporcional a lo asegurado. Utilidad logarítmica.",
          [44, 15, 13, 15, 15, 15, 17])
for f, r, dato, nf in ((4, "Patrimonio, w", W, "$#,##0"), (5, "Pérdida, C", C, "$#,##0"), (6, "Probabilidad de la pérdida, q", Q40, "0.00000000"),
                       (7, "Prima por asegurar toda la pérdida", G, "$#,##0.00"), (8, "Retención que se quiere probar, h", 20_000, "$#,##0")):
    wc[f"A{f}"] = r; entrada(wc, f"B{f}", dato, nf)
for f, r, fo, nf in ((10, "Precio por dólar asegurado", "=B7/B5", "0.000000"),
                     (11, "Retención con el mayor equivalente cierto", "=MAX(0,MIN(B5,(B4-B7)*(B10-B6)/(B10*(1-B10))))", "$#,##0"),
                     (12, "Cobertura que conviene comprar", "=B5-B11", "$#,##0"), (13, "Prima de esa cobertura", "=B7*B12/B5", "$#,##0.00")):
    wc[f"A{f}"] = r; formula(wc, f"B{f}", fo, nf)
cabecera(wc, 15, ["Retención, h", "Cobertura", "Prima", "Riqueza sin siniestro", "Riqueza con siniestro", "Equivalente cierto", "Ganancia frente a no asegurarse"])
wc.row_dimensions[15].height = 44
T0, T1 = 16, 36                                        # retenciones del 0 al 100 % de la pérdida, de 5 en 5
for j in range(T1 - T0 + 3):
    f = T0 + j
    formula(wc, f"A{f}", f"=$B$5*{j}/20" if f <= T1 else "=$B$8" if f == T1 + 1 else "=$B$11", "$#,##0")
    formula(wc, f"B{f}", f"=$B$5-A{f}", "$#,##0"); formula(wc, f"C{f}", f"=$B$7*B{f}/$B$5", "$#,##0.00")
    formula(wc, f"D{f}", f"=$B$4-C{f}", "$#,##0.00"); formula(wc, f"E{f}", f"=D{f}-A{f}", "$#,##0.00")
    formula(wc, f"F{f}", f"=EXP((1-$B$6)*LN(D{f})+$B$6*LN(E{f}))", "$#,##0.00"); formula(wc, f"G{f}", f"=F{f}-$F${T1}", "$#,##0.00")
wc[f"H{T1 + 1}"] = "la retención de B8"; wc[f"H{T1 + 2}"] = "la mejor retención, de B11"
wc[f"H{T1 + 1}"].font = wc[f"H{T1 + 2}"].font = CURSIVA
wc.column_dimensions["H"].width = 26

# ------------------------------------------------------------------ Mercado
wm = hoja("Mercado", "Penetración y densidad del seguro", "Primas y PIB en millones de dólares; habitantes en millones. Cambie la fila 6 por los datos de su país.", [30, 13, 13, 13, 13, 13, 13, 13])
cabecera(wm, 4, ["País y año", "Primas", "Primas de Vida", "PIB", "Habitantes", "Penetración", "Densidad", "Parte de Vida"])
wm.row_dimensions[4].height = 30
for f, pais, datos in ((5, "Ecuador, 2025", (EC_PRIMAS, EC_VIDA, EC_PIB, EC_POB)), (6, "Otro país", (M_PRIMAS, M_VIDA, M_PIB, M_POB))):
    wm[f"A{f}"] = pais
    for col, dato, nf in zip("BCDE", datos, ("#,##0.0", "#,##0.0", "#,##0", "#,##0.0")):
        entrada(wm, f"{col}{f}", dato, nf)
    formula(wm, f"F{f}", f"=B{f}/D{f}", "0.00%"); formula(wm, f"G{f}", f"=B{f}/E{f}", "$#,##0"); formula(wm, f"H{f}", f"=C{f}/B{f}", "0.0%")
wm["A8"] = "América Latina, 2025 (referencia)"
entrada(wm, "F8", AL_PEN / 100, "0.00%"); entrada(wm, "G8", AL_DEN, "$#,##0"); entrada(wm, "H8", AL_VIDA_PCT / 100, "0.0%")
entrada(wm, "A6", "Otro país")

L_.guardar("cap01_utilidad")
print("hoja del capítulo 1 escrita")

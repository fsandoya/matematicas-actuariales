"""Crea la hoja de cálculo del capítulo 12, con fórmulas visibles y sin macros."""
from cap12_datos import leer
from cap12_numeros import CANDIDATAS, IX, MINUTOS, NC, P_RESTO, P_TRAMPA, PREGUNTAS, S_TRAMPA
from comun import Libro
from lenguaje import palabras

P = leer()
L_ = Libro("Capítulo 12. Modelos de lenguaje en el trabajo actuarial", [
    "Avisos: 600 avisos sintéticos de accidentes de trabajo, con la referencia (lo que anotaría una persona) y las respuestas de un extractor.",
    "Validacion: matriz de confusión, tasas, margen de error y proporción corregida (secciones 12.2 y 12.3).",
    "Muestra: cuántos avisos hay que revisar y qué se sabe cuando no aparece ningún error (sección 12.3).",
    "Votacion: repetir la pregunta, votar y usar el desacuerdo como alarma; índice kappa (sección 12.4).",
    "Temperatura: de las puntuaciones de un modelo a las probabilidades de sus respuestas (sección 12.1).",
    "RAG: similitud entre una pregunta y las ocho cláusulas de una póliza, que es la búsqueda con la que empieza RAG (sección 12.5).", "",
    "Los avisos son ficticios: los fabrica el programa cap12_datos.py. Las respuestas del extractor tampoco son de ningún modelo real: las fabrica el mismo programa, "
    "con errores sembrados y frecuencias hipotéticas. Por eso se conoce la referencia de los 600 avisos; en la práctica solo se conocería la de los avisos revisados (Muestra = 1).",
    "Puede sustituir las columnas H a L de la hoja Avisos por las respuestas de un modelo de lenguaje a los mismos textos: todo el libro se recalcula.",
    "La póliza de la hoja RAG y las puntuaciones de la hoja Temperatura son hipotéticas.",
])
hoja, cabecera, entrada, formula = L_.hoja, L_.cabecera, L_.entrada, L_.formula
NEGRITA, CURSIVA = L_.fuente(bold=True), L_.fuente(italic=True, color="595959")
SI_NO = {True: "sí", False: "no"}
F0, F1 = 6, 5 + len(P)                                 # filas del primer aviso y del último
R = lambda col: f"Avisos!${col}${F0}:${col}${F1}"     # una columna entera de la hoja Avisos

# ------------------------------------------------------------------ Avisos
ws = hoja("Avisos", "Avisos de accidentes de trabajo (datos sintéticos)", "Las columnas E a G son la referencia; las columnas H a L, las respuestas del extractor. Las columnas M a O son fórmulas.",
          [7, 9, 8, 70, 9, 9, 10, 9, 9, 10, 9, 9, 8, 10, 9])
ws.cell(4, 5, "Referencia").font = ws.cell(4, 8, "Extractor, primera respuesta").font = ws.cell(4, 11, "Cirugía, otras respuestas").font = ws.cell(4, 13, "Tres respuestas").font = NEGRITA
cabecera(ws, 5, ["Aviso", "Muestra", "Oficina", "Texto", "Zona", "Cirugía", "Días de baja", "Zona", "Cirugía", "Días de baja", "Segunda", "Tercera", "Voto", "¿De acuerdo?", "¿Acierta el voto?"])
dias = lambda d: "no consta" if d is None else d
for f, p in enumerate(P, F0):
    ws.cell(f, 1, p["id"]); ws.cell(f, 2, p["muestra"]); ws.cell(f, 3, p["oficina"]); ws.cell(f, 4, p["texto"])
    for col, v in zip("EFGHIJKL", (p["zona"], SI_NO[p["cirugia"]], dias(p["dias"]), p["e1_zona"], SI_NO[p["e1_cirugia"]], dias(p["e1_dias"]), SI_NO[p["e2_cirugia"]], SI_NO[p["e3_cirugia"]])):
        entrada(ws, f"{col}{f}", v)
        ws[f"{col}{f}"].alignment = L_.derecha
    formula(ws, f"M{f}", f'=IF((I{f}="sí")+(K{f}="sí")+(L{f}="sí")>=2,"sí","no")')
    formula(ws, f"N{f}", f'=IF(AND(I{f}=K{f},K{f}=L{f}),"sí","no")')
    formula(ws, f"O{f}", f'=IF(M{f}=F{f},"sí","no")')
    for col in "MNO":
        ws[f"{col}{f}"].alignment = L_.derecha
ws.freeze_panes = f"E{F0}"

# ------------------------------------------------------------------ Validacion
wv = hoja("Validacion", "Validar la extracción con una muestra revisada", "Compara la referencia con la primera respuesta del extractor en los avisos de la muestra elegida.", [52, 19, 19, 12, 46])
wv["A4"] = "Muestra que se valida (1 o 2)"; entrada(wv, "B4", 1, "0"); L_.entero(wv, "B4", 1, 2)
wv["A5"] = "Factor del nivel de confianza (1.96 para el 95 %)"; entrada(wv, "B5", 1.96, "0.00")
cabecera(wv, 7, ["Matriz de confusión de la cirugía", "El extractor dice sí", "El extractor dice no", "Total"])
cuenta = lambda ref, ext: f'=COUNTIFS({R("B")},$B$4,{R("F")},"{ref}",{R("I")},"{ext}")'
for f, nombre, ref in ((8, "Con cirugía, según la referencia", "sí"), (9, "Sin cirugía, según la referencia", "no")):
    wv[f"A{f}"] = nombre
    formula(wv, f"B{f}", cuenta(ref, "sí"), "0"); formula(wv, f"C{f}", cuenta(ref, "no"), "0"); formula(wv, f"D{f}", f"=B{f}+C{f}", "0")
wv["A10"] = "Total"
for col in "BCD":
    formula(wv, f"{col}10", f"={col}8+{col}9", "0")
cabecera(wv, 12, ["Tasas", "Valor"])
for f, nombre, fo in ((13, "Exactitud", "=(B8+C9)/D10"), (14, "Sensibilidad", "=B8/D8"), (15, "Especificidad", "=C9/D9"), (16, "Precisión", "=B8/B10")):
    wv[f"A{f}"] = nombre; formula(wv, f"B{f}", fo, "0.000")
cabecera(wv, 18, ["Margen de error de la exactitud", "Valor"])
for f, nombre, fo in ((19, "Margen", "=B5*SQRT(B13*(1-B13)/D10)"), (20, "Desde", "=B13-B19"), (21, "Hasta", "=B13+B19")):
    wv[f"A{f}"] = nombre; formula(wv, f"B{f}", fo, "0.0%")
cabecera(wv, 23, ["Avisos de la muestra con errores", "Avisos"])
igual = lambda a, b: f"({R(a)}={R(b)})"
distinto = lambda a, b: f"({R(a)}<>{R(b)})"
for f, nombre, fo in ((24, "En la cirugía", "=C8+B9"), (25, "En la zona del cuerpo", f'=SUMPRODUCT(({R("B")}=$B$4)*{distinto("E", "H")})'),
                      (26, "En los días de baja", f'=SUMPRODUCT(({R("B")}=$B$4)*{distinto("G", "J")})'),
                      (27, "Sin ningún error en las tres variables", f'=SUMPRODUCT(({R("B")}=$B$4)*{igual("E", "H")}*{igual("F", "I")}*{igual("G", "J")})')):
    wv[f"A{f}"] = nombre; formula(wv, f"B{f}", fo, "0")
cabecera(wv, 29, ["Corregir el recuento de toda la cartera", "Valor"])
for f, nombre, fo, nf in ((30, "Avisos de la cartera", f'=COUNT({R("A")})', "0"), (31, "Proporción que marca el extractor", f'=COUNTIF({R("I")},"sí")/B30', "0.0%"),
                          (32, "Proporción corregida", "=(B31+B15-1)/(B14+B15-1)", "0.0%"), (33, "Avisos con cirugía, estimados", "=B32*B30", "0"),
                          (34, "Proporción verdadera", f'=COUNTIF({R("F")},"sí")/B30', "0.0%")):
    wv[f"A{f}"] = nombre; formula(wv, f"B{f}", fo, nf)
for f, nota in ((4, "La 2 sirve para medir un prompt nuevo."), (16, "De los avisos que marca, los que tuvieron cirugía."), (32, "Con la sensibilidad y la especificidad de la muestra."),
                (34, "Solo se conoce porque los avisos son sintéticos.")):
    wv[f"E{f}"] = nota; wv[f"E{f}"].font = CURSIVA
wv["B13"].font = wv["B32"].font = NEGRITA

# ------------------------------------------------------------------ Muestra
wm = hoja("Muestra", "Cuántos avisos hay que revisar", "Tamaño de la muestra para un margen de error, y lo que se sabe cuando no aparece ningún error.", [56, 14, 60])
for f, nombre, dato, nf in ((4, "Exactitud que se espera", 0.90, "0.0%"), (5, "Margen de error que se acepta", 0.03, "0.0%"), (6, "Factor del nivel de confianza (1.96 para el 95 %)", 1.96, "0.00"),
                            (7, "Avisos de la cartera", len(P), "#,##0"), (8, "Minutos que lleva revisar un aviso", MINUTOS, "0")):
    wm[f"A{f}"] = nombre; entrada(wm, f"B{f}", dato, nf); wm[f"B{f}"].alignment = L_.derecha
cabecera(wm, 10, ["Tamaño de la muestra", "Valor"])
for f, nombre, fo, nf in ((11, "Avisos que hay que revisar", "=ROUNDUP(B6^2*B4*(1-B4)/B5^2,0)", "#,##0"),
                          (12, "Los mismos, si la cartera es pequeña", "=ROUNDUP(B11/(1+(B11-1)/B7),0)", "#,##0"),
                          (13, "Horas de revisión", "=B12*B8/60", "#,##0.0"), (14, "Horas que llevaría leer toda la cartera", "=B7*B8/60", "#,##0.0")):
    wm[f"A{f}"] = nombre; formula(wm, f"B{f}", fo, nf)
for f, nombre, dato, nf in ((17, "Avisos revisados sin ningún error", 100, "#,##0"), (18, "Confianza", 0.95, "0%"), (22, "Tasa de error que se quiere descartar", 0.02, "0.0%")):
    wm[f"A{f}"] = nombre; entrada(wm, f"B{f}", dato, nf); wm[f"B{f}"].alignment = L_.derecha
cabecera(wm, 16, ["Si no aparece ningún error", "Valor"])
for f, nombre, fo, nf in ((19, "Mayor tasa de error compatible con ese resultado", "=1-(1-B18)^(1/B17)", "0.00%"), (20, "La regla de tres", "=3/B17", "0.00%"),
                          (23, "Avisos sin errores que hacen falta para descartarla", "=ROUNDUP(LN(1-B18)/LN(1-B22),0)", "#,##0")):
    wm[f"A{f}"] = nombre; formula(wm, f"B{f}", fo, nf)
for f, nota in ((12, "Corrección por población finita."), (20, "Solo sirve para una confianza del 95 %."), (4, "Si no se sabe, 50 % da la muestra mayor.")):
    wm[f"C{f}"] = nota; wm[f"C{f}"].font = CURSIVA
wm["B12"].font = wm["B19"].font = NEGRITA

# ------------------------------------------------------------------ Votacion
wt = hoja("Votacion", "Repetir la pregunta y votar", "Arriba, un modelo con dos clases de avisos. Abajo, lo que ocurre en la hoja Avisos con las tres respuestas.", [58, 16, 16, 16, 40])
for f, nombre, dato in ((4, "Probabilidad de acertar un aviso corriente", P_RESTO), (5, "Parte de los avisos que son difíciles", S_TRAMPA), (6, "Probabilidad de acertar un aviso difícil", P_TRAMPA)):
    wt[f"A{f}"] = nombre; entrada(wt, f"B{f}", dato, "0.00"); wt[f"B{f}"].alignment = L_.derecha
cabecera(wt, 8, ["Respuestas que votan", "Acierta en los corrientes", "Acierta en los difíciles", "Exactitud del voto"])
for f, k in enumerate((1, 3, 5, 7, 9), 9):
    entrada(wt, f"A{f}", k, "0"); wt[f"A{f}"].alignment = L_.derecha
    formula(wt, f"B{f}", f"=1-BINOMDIST((A{f}-1)/2,A{f},$B$4,1)", "0.00%"); formula(wt, f"C{f}", f"=1-BINOMDIST((A{f}-1)/2,A{f},$B$6,1)", "0.00%")
    formula(wt, f"D{f}", f"=(1-$B$5)*B{f}+$B$5*C{f}", "0.0%")
cabecera(wt, 15, ["Con tres respuestas, según el modelo", "Valor"])
for f, nombre, fo in ((16, "Avisos con desacuerdo", "=(1-B5)*(1-B4^3-(1-B4)^3)+B5*(1-B6^3-(1-B6)^3)"), (17, "Errores que quedan si una persona revisa los desacuerdos", "=(1-B5)*(1-B4)^3+B5*(1-B6)^3"),
                      (18, "Exactitud final", "=1-B17")):
    wt[f"A{f}"] = nombre; formula(wt, f"B{f}", fo, "0.0%")
cabecera(wt, 20, ["En los avisos de la hoja Avisos", "Valor"])
n_ = f'COUNT({R("A")})'
for f, nombre, fo, nf in ((21, "Exactitud de la primera respuesta", f'=SUMPRODUCT({igual("F", "I")}*1)/{n_}', "0.0%"), (22, "Exactitud del voto de las tres", f'=COUNTIF({R("O")},"sí")/{n_}', "0.0%"),
                          (23, "Avisos con las tres respuestas de acuerdo", f'=COUNTIF({R("N")},"sí")', "0"), (24, "Errores del voto entre ellos", f'=COUNTIFS({R("N")},"sí",{R("O")},"no")', "0"),
                          (25, "Avisos con desacuerdo", f'=COUNTIF({R("N")},"no")', "0"), (26, "Errores del voto entre ellos", f'=COUNTIFS({R("N")},"no",{R("O")},"no")', "0"),
                          (27, "Exactitud si una persona revisa los desacuerdos", f"=1-B24/{n_}", "0.0%")):
    wt[f"A{f}"] = nombre; formula(wt, f"B{f}", fo, nf)
cabecera(wt, 29, ["Acuerdo entre la primera respuesta y la segunda", "Valor"])
for f, nombre, fo, nf in ((30, "Parte de síes de la primera", f'=COUNTIF({R("I")},"sí")/{n_}', "0.000"), (31, "Parte de síes de la segunda", f'=COUNTIF({R("K")},"sí")/{n_}', "0.000"),
                          (32, "Acuerdo observado", f'=SUMPRODUCT({igual("I", "K")}*1)/{n_}', "0.000"), (33, "Acuerdo por azar", "=B30*B31+(1-B30)*(1-B31)", "0.000"),
                          (34, "Índice kappa", "=(B32-B33)/(1-B33)", "0.00")):
    wt[f"A{f}"] = nombre; formula(wt, f"B{f}", fo, nf)
for f, nota in ((9, "Un número impar en cada fila."), (17, "Los errores en los que las tres coinciden."), (27, "Quedan los errores unánimes.")):
    wt[f"E{f}"] = nota; wt[f"E{f}"].font = CURSIVA
wt["B18"].font = wt["B27"].font = wt["B34"].font = NEGRITA

# ------------------------------------------------------------------ Temperatura
wq = hoja("Temperatura", "De las puntuaciones a las probabilidades", "Cambie la temperatura o las puntuaciones. Las puntuaciones del ejemplo son hipotéticas.", [14, 52, 13, 13, 14])
wq["A4"] = "Temperatura"; entrada(wq, "B4", 1.0, "0.00"); wq["B4"].alignment = L_.derecha
cabecera(wq, 6, ["Número", "Qué es en realidad", "Puntuación", "Peso", "Probabilidad"])
T0 = 7
T1 = T0 + len(CANDIDATAS) - 1
for f, (_, valor_, z, que) in enumerate(CANDIDATAS, T0):
    wq[f"A{f}"] = round(valor_, 4); wq[f"A{f}"].number_format = "0.0000"; wq[f"B{f}"] = que
    entrada(wq, f"C{f}", z, "0.0")
    formula(wq, f"D{f}", f"=EXP(C{f}/$B$4)", "0.000"); formula(wq, f"E{f}", f"=D{f}/SUM($D${T0}:$D${T1})", "0.000")
wq[f"B{T1 + 2}"] = "Probabilidad de que dos consultas den el mismo número"; formula(wq, f"E{T1 + 2}", f"=SUMPRODUCT(E{T0}:E{T1},E{T0}:E{T1})", "0.000")
wq[f"E{T0}"].font = NEGRITA

# ------------------------------------------------------------------ RAG
wr = hoja("RAG", "Similitud entre una pregunta y las cláusulas de una póliza", "Escriba en la columna L cuántas veces aparece cada palabra en la pregunta. Las palabras van sin tildes.",
          [16, 5, 5, 5, 5, 5, 5, 5, 5, 13, 9, 12, 12])
wr["A3"] = "Cláusulas"; formula(wr, "J3", f"=COUNT(B5:I5)", "0")
cabecera(wr, 5, ["Cláusula"] + list(range(1, NC + 1)) + ["La más parecida"])
V0 = 9
V1 = V0 + len(IX.vocabulario) - 1
wr["A6"] = "Similitud con la pregunta"
for j in range(NC):
    col = "BCDEFGHI"[j]
    pesos = f"{col}${V0}:{col}${V1}*$K${V0}:$K${V1}"
    formula(wr, f"{col}6", f"=SUMPRODUCT($M${V0}:$M${V1},{pesos})/SQRT(SUMPRODUCT($M${V0}:$M${V1},$M${V0}:$M${V1})*SUMPRODUCT(({pesos})^2))", "0.000")
formula(wr, "J6", "=MATCH(MAX(B6:I6),B6:I6,0)", "0"); wr["J6"].font = NEGRITA
cabecera(wr, 8, ["Palabra"] + list(range(1, NC + 1)) + ["Cláusulas que la contienen", "Peso", "Veces en la pregunta", "Peso en la pregunta"])
wr.row_dimensions[8].height = 44
pregunta = palabras(PREGUNTAS[0])
for f, w in enumerate(IX.vocabulario, V0):
    wr[f"A{f}"] = w
    for j in range(NC):
        entrada(wr, f"{'BCDEFGHI'[j]}{f}", IX.docs[j].count(w), "0")
    formula(wr, f"J{f}", f'=COUNTIF(B{f}:I{f},">0")', "0"); formula(wr, f"K{f}", f"=IF(J{f}>0,LN($J$3/J{f}),0)", "0.0000")
    entrada(wr, f"L{f}", pregunta.count(w), "0"); formula(wr, f"M{f}", f"=L{f}*K{f}", "0.0000")
wr.freeze_panes = f"B{V0}"

L_.guardar("cap12_lenguaje")
print("hoja del capítulo 12 escrita:", len(P), "avisos y", len(IX.vocabulario), "palabras")

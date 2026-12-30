"""Figura y cuadro de fórmulas de la hoja de cálculo del capítulo 12 (requiere LibreOffice para recalcular la hoja)."""
from comun import cuadro_formulas, figura_excel, recalcular

V = recalcular("cap12_lenguaje")
figura_excel("cap12_lenguaje", "Validacion", "A4:D21", "cap12-excel-validacion", "B8", [(1, "4:5"), (2, "8:10"), (3, "13:16"), (4, "19:21")], {"A": 41, "B": 16, "C": 16, "D": 7}, V, cuerpo=8)
cuadro_formulas("cap12_formulas", "cap12_lenguaje", [
    ("Validacion", "B32", r"proporción corregida, \eqref{eq:corregida}"),
    ("Muestra", "B11", r"avisos que hay que revisar, \eqref{eq:tamano12}"),
    ("Muestra", "B19", r"cota sin errores, \eqref{eq:cota12}"),
    ("Votacion", "B10", r"mayoría de tres respuestas, \eqref{eq:mayoria}"),
    ("Temperatura", "E7", r"probabilidad de una respuesta, \eqref{eq:temperatura}"),
    ("RAG", "C6", r"similitud con la cláusula 2, \eqref{eq:similitud}"),
])
print("figura y fórmulas de la hoja del capítulo 12 escritas")

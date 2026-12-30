"""Figuras y cuadro de fórmulas de la hoja de cálculo del capítulo 13 (requiere LibreOffice para recalcular la hoja)."""
from comun import cuadro_formulas, figura_excel, recalcular

V = recalcular("cap13_generales")
figura_excel("cap13_generales", "Simulacion", "A3:J16", "cap13-excel-simulacion", "J7", [(1, "4:8"), (2, "11:16")],
             {"A": 23, "B": 8.5, "C": 1.2, "D": 4.5, "E": 9, "F": 1.2, "G": 9.5, "H": 9, "I": 10.5, "J": 8.5}, V, cuerpo=8)
# Desde los recortes del 25 de diciembre de 2026 el capítulo ya no incluye esta figura; se sigue generando.
figura_excel("cap13_generales", "Triangulo", "A3:H24", "cap13-excel-triangulo", "C12", [(1, "5:10"), (2, "12:13"), (3, "18:24")],
             {"A": 23, "B": 8.4, "C": 8.4, "D": 8.4, "E": 8.4, "F": 8.4, "G": 8.4, "H": 8.4}, V, cuerpo=8)
cuadro_formulas("cap13_formulas", "cap13_generales", [
    ("Frecuencia", "E12", r"un siniestro, binomial negativa"),
    ("Severidad", "C20", r"costo hasta el deducible, \eqref{eq:limitada13}"),
    ("Cartera", "B30", r"media del cuadrado del siniestro retenido"),
    ("Simulacion", "I7", r"siniestros del escenario"),
    ("Triangulo", "C13", r"factor acumulado, \eqref{eq:fd}"),
    ("Credibilidad", "I5", r"prima de credibilidad, \eqref{eq:credibilidad}"),
])
print("figuras y fórmulas de la hoja del capítulo 13 escritas")

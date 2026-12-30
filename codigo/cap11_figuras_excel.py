"""Figura y cuadro de fórmulas de la hoja de cálculo del capítulo 11 (requiere LibreOffice para recalcular la hoja)."""
from comun import cuadro_formulas, figura_excel, recalcular

V = recalcular("cap11_practica")
figura_excel("cap11_practica", "Contrato", "A16:B35", "cap11-excel-contrato", "B26", [(1, "17:19"), (2, "21:27"), (3, "29:35")], {"A": 44, "B": 12}, V, cuerpo=8)
cuadro_formulas("cap11_formulas", "cap11_practica", [
    ("Medicion", "K6", r"mejor estimación, \eqref{eq:me11}"),
    ("Medicion", "Q6", r"margen liberado, \eqref{eq:liberado}"),
    ("Capital", "B31", r"agregación, \eqref{eq:agregar}"),
    ("Proyeccion", "S6", r"un sumando de \eqref{eq:mr}"),
])
print("figura y fórmulas de la hoja del capítulo 11 escritas")

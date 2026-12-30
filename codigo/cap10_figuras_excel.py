"""Figura y cuadro de fórmulas de la hoja de cálculo del capítulo 10 (requiere LibreOffice para recalcular la hoja)."""
from comun import cuadro_formulas, figura_excel, recalcular

V = recalcular("cap10_interes")
figura_excel("cap10_interes", "Retiro", "A3:H15", "cap10-excel-retiro", "B8", [(1, "4:5"), (2, "8:12"), (3, "14:15")],
             {"A": 33, "B": 9, "C": 1.5, "D": 8.5, "E": 9.5, "F": 9.5, "G": 7.5, "H": 7.5}, V, cuerpo=8)
cuadro_formulas("cap10_formulas", "cap10_interes", [
    ("Retiro", "H7", r"saldo un año después"),
    ("Retiro", "F7", r"vivir esos años"),
    ("Cartera", "E7", r"valor de la pensión, \eqref{eq:valorescenario}"),
])
print("figura y fórmulas de la hoja del capítulo 10 escritas")

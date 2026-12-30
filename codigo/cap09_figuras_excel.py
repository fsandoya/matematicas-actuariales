"""Figura y cuadro de fórmulas de la hoja de cálculo del capítulo 9 (requiere LibreOffice para recalcular la hoja)."""
from comun import cuadro_formulas, figura_excel, recalcular

V = recalcular("cap09_decrementos")
figura_excel("cap09_decrementos", "Trabajador", "A4:B22", "cap09-excel-trabajador", "B18", [(1, "4:8"), (2, "11:14"), (3, "17:22")], {"A": 44, "B": 12.5}, V, cuerpo=8)
cuadro_formulas("cap09_formulas", "cap09_decrementos", [
    ("Calculo", "I6", r"invalidez, \eqref{eq:dependientes}"),
    ("Rentas", "E6", r"renta de un inválido"),
    ("Trabajador", "B19", r"capital por fallecimiento, \eqref{eq:planfal}"),
    ("Continuo", "G6", r"paso de Euler, \eqref{eq:euler}"),
])
print("figura y fórmulas de la hoja del capítulo 9 escritas")

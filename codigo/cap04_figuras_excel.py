"""Figuras y cuadro de fórmulas de la hoja de cálculo del capítulo 4 (requiere LibreOffice para recalcular la hoja)."""
from comun import cuadro_formulas, figura_excel, recalcular

V = recalcular("cap04_seguros")
figura_excel("cap04_seguros", "Seguro", "A4:B16", "cap04-excel-seguro", "B12", [(1, "4"), (2, "5:10"), (3, "12:16")], {"A": 48, "B": 16}, V)
figura_excel("cap04_seguros", "Calculo", "A5:G12", "cap04-excel-calculo", "F6", anchos={"A": 7, "B": 7, "C": 14, "D": 12, "E": 12, "F": 13, "G": 13}, valores=V)
cuadro_formulas("cap04_formulas", "cap04_seguros", [
    ("Calculo", "E6", r"descuento, $v^{k+1}$"),
    ("Calculo", "F6", r"un término de \eqref{eq:valor}"),
    ("Seguro", "B12", r"prima única pura"),
    ("Seguro", "B13", r"desviación estándar del valor presente"),
    ("Seguro", "B15", r"fondo por póliza, \eqref{eq:fondo}"),
    ("Valores", "B6", r"recursión \eqref{eq:recursion}"),
])

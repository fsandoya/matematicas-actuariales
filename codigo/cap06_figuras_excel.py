"""Figuras y cuadro de fórmulas de la hoja de cálculo del capítulo 6 (requiere LibreOffice para recalcular la hoja)."""
from comun import cuadro_formulas, figura_excel, recalcular

V = recalcular("cap06_primas")
figura_excel("cap06_primas", "Prima", "A4:B25", "cap06-excel-prima", "B21", [(1, "4"), (2, "5:11"), (3, "13:17"), (4, "19:25")], {"A": 46, "B": 15}, V, cuerpo=8)
figura_excel("cap06_primas", "Beneficio", "D4:M10", "cap06-excel-beneficio", "K5",
             anchos={"D": 5.5, "E": 10.5, "F": 9, "G": 8.5, "H": 8.5, "I": 9, "J": 9.5, "K": 8.5, "L": 9.5, "M": 8.5}, valores=V, cuerpo=8)
cuadro_formulas("cap06_formulas", "cap06_primas", [
    ("Calculo", "H6", r"prestaciones del año, por fallecimiento o por vida"),
    ("Calculo", "K6", r"valor de \$1 de prima pagado ese año"),
    ("Prima", "B21", r"prima pura, \eqref{eq:equivalencia}"),
    ("Prima", "B23", r"prima bruta, \eqref{eq:bruta}"),
    ("Perdida", "B14", r"lado izquierdo de \eqref{eq:percentil}"),
    ("Beneficio", "K5", r"flujo del año, \eqref{eq:flujo}"),
    ("Beneficio", "B14", r"valor presente de los flujos"),
])

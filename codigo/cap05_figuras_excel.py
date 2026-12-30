"""Figuras y cuadro de fórmulas de la hoja de cálculo del capítulo 5 (requiere LibreOffice para recalcular la hoja)."""
from comun import cuadro_formulas, figura_excel, recalcular

V = recalcular("cap05_rentas")
figura_excel("cap05_rentas", "Renta", "A4:B16", "cap05-excel-renta", "B13", [(1, "4"), (2, "5:11"), (3, "13:16")], {"A": 48, "B": 16}, V)
figura_excel("cap05_rentas", "Calculo", "A5:H11", "cap05-excel-calculo", "G6", anchos={"A": 6.5, "B": 6.5, "C": 11, "D": 9, "E": 11.5, "F": 16, "G": 11.5, "H": 11}, valores=V)
cuadro_formulas("cap05_formulas", "cap05_rentas", [
    ("Calculo", "E6", r"descuento, $v^{k}$"),
    ("Calculo", "G6", r"un término de \eqref{eq:renta}, con su ajuste"),
    ("Renta", "B13", r"valor de una renta de \$1 al año"),
    ("Renta", "B14", r"renta anual comprada"),
    ("Renta", "B15", r"importe de cada pago"),
    ("Valores", "B6", r"recursión \eqref{eq:recrenta}"),
])

"""Figura y cuadro de fórmulas de la hoja de cálculo del capítulo 8 (requiere LibreOffice para recalcular la hoja)."""
from comun import cuadro_formulas, figura_excel, recalcular

V = recalcular("cap08_dos_vidas")
figura_excel("cap08_dos_vidas", "Pareja", "A4:B26", "cap08-excel-pareja", "B24", [(1, "4:12"), (2, "15:20"), (3, "23:26")], {"A": 46, "B": 12.5}, V, cuerpo=8)
cuadro_formulas("cap08_formulas", "cap08_dos_vidas", [
    ("Calculo", "G6", r"viven los dos, \eqref{eq:conjunta} y \eqref{eq:choque}"),
    ("Calculo", "H6", r"vive alguno, \eqref{eq:ultimo}"),
    ("Calculo", "K6", r"$x$ fallece en el año antes que $y$, \eqref{eq:orden}"),
    ("Pareja", "B17", r"renta mientras vivan los dos"),
    ("Pareja", "B25", r"pensión con reversión"),
    ("Pareja", "B20", r"viudedad, \eqref{eq:viudedad}"),
    ("Pareja", "B31", r"seguro al primer fallecimiento, \eqref{eq:Axy}"),
])
print("figura y fórmulas de la hoja del capítulo 8 escritas")

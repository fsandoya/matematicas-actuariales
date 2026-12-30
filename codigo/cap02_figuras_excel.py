"""Figuras y cuadro de fórmulas de la hoja de cálculo del capítulo 2 (requiere LibreOffice para recalcular la hoja)."""
from comun import cuadro_formulas, figura_excel, recalcular

V = recalcular("cap02_supervivencia")
figura_excel("cap02_supervivencia", "Tabla", "A3:F13", "cap02-excel-tabla", "F6", valores=V)
figura_excel("cap02_supervivencia", "Calculadora", "A4:B25", "cap02-excel-calculadora", "B12", [(1, "4:8"), (2, "10"), (3, "12:25")], {"A": 47, "B": 16}, V, cuerpo=8)
cuadro_formulas("cap02_formulas", "cap02_supervivencia", [
    ("Tabla", "C6", r"$l_{15}$, la raíz"),
    ("Tabla", "C7", r"$l_{x+1}=l_x\,(1-q_x)$"),
    ("Tabla", "D6", r"$d_x=l_x\,q_x$"),
    ("Tabla", "E6", r"$L_x\approx l_x-\tfrac12\,d_x$"),
    ("Tabla", "F6", r"$\eo{x}=\sum_{y\ge x}L_y\,/\,l_x$"),
    ("Calculadora", "B12", r"$l_x$, buscado en la hoja \emph{Tabla}"),
])

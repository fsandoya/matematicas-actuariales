"""Figura y cuadro de fórmulas de la hoja de cálculo del capítulo 1 (requiere LibreOffice para recalcular la hoja)."""
from comun import cuadro_formulas, figura_excel, recalcular

V = recalcular("cap01_utilidad")
figura_excel("cap01_utilidad", "Utilidad", "A4:D31", "cap01-excel-utilidad", "D25", [(1, "4:7"), (2, "10:16"), (3, "24:31")], {"A": 44, "B": 13.5, "C": 13.5, "D": 13.5}, V, cuerpo=8)
cuadro_formulas("cap01_formulas", "cap01_utilidad", [
    ("Utilidad", "B16", r"prima bruta, \eqref{eq:bruta1}"),
    ("Utilidad", "B24", r"equivalente cierto con la utilidad logarítmica, \eqref{eq:ec}"),
    ("Utilidad", "D25", r"prima máxima con la exponencial, \eqref{eq:exponencial}"),
    ("Utilidad", "B29", r"recargo de un riesgo pequeño, \eqref{eq:pratt}"),
    ("Reparto", "E13", r"probabilidad de $k$ siniestros entre $N$ socios"),
    ("Reparto", "B16", r"desviación estándar de la parte, \eqref{eq:reparto} y \eqref{eq:dependencia}"),
    ("Reparto", "B21", r"siniestros que no se superan 99 años de cada 100"),
    ("Cobertura", "B11", r"retención que más conviene (problema~\ref{r:retencion1})"),
])
print("figura y fórmulas de la hoja del capítulo 1 escritas")

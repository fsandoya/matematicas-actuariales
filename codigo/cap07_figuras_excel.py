"""Figuras y cuadro de fórmulas de la hoja de cálculo del capítulo 7 (requiere LibreOffice para recalcular la hoja)."""
from comun import cuadro_formulas, figura_excel, recalcular

V = recalcular("cap07_reservas")
figura_excel("cap07_reservas", "Poliza", "A17:B31", "cap07-excel-poliza", "B24", [(1, "21"), (2, "22:27"), (3, "29:31")], {"A": 46, "B": 13}, V, cuerpo=8)
figura_excel("cap07_reservas", "Resultado", "A4:B24", "cap07-excel-resultado", "B21", [(1, "4:8"), (2, "11:17"), (3, "20:24")], {"A": 50, "B": 13}, V, cuerpo=8)
cuadro_formulas("cap07_formulas", "cap07_reservas", [
    ("Calculo", "N6", r"prestaciones futuras, por póliza en vigor"),
    ("Calculo", "P6", r"reserva de prima pura, \eqref{eq:prospectiva}"),
    ("Calculo", "Q7", r"la recursión \eqref{eq:recreserva}, hacia adelante"),
    ("Calculo", "S6", r"prima de riesgo, \eqref{eq:ahorroriesgo}"),
    ("Calculo", "V6", r"reserva de prima bruta, \eqref{eq:reservabruta}"),
    ("Poliza", "B29", r"capital del seguro saldado"),
    ("Beneficio", "M5", r"resultado del año, \eqref{eq:resultado}"),
])

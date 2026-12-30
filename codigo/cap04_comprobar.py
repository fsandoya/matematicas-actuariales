"""Comprueba que la hoja de cálculo del capítulo 4 (recalculada con LibreOffice) coincide con Python."""
import subprocess
import tempfile

import numpy as np
from openpyxl import load_workbook

from cap04_numeros import C, CASO, H, I, M, N, T, V, VH, desgravamen
from comun import recalcular
from mortalidad import RAIZ
from seguros import valor_actuarial

wb = recalcular("cap04_seguros")
s, d, g, a = wb["Seguro"], wb["Desgravamen"], wb["Grupo"], wb["Valores"]
cerca = lambda x, y, tol=1e-6: abs(x - y) <= tol * max(1, abs(y))
assert cerca(s["B12"].value, C * CASO["h"]["temp"][0]) and cerca(s["B13"].value, C * CASO["h"]["temp"][1]) and cerca(s["B14"].value, H.tqx(20, 40))
assert abs(s["B15"].value - N["fondo-temp-1000"]) < 0.6
p, r, base = desgravamen(H, 40)
assert cerca(d["B12"].value, N["cuota"], 1e-4) and cerca(d["B13"].value, p) and cerca(d["B14"].value, r) and cerca(d["B15"].value, 0.005 * base)
assert abs(g["B16"].value - N["r7-fallecimientos"]) < 6e-4 and abs(g["B17"].value - N["r7-prima"]) < 0.6 and abs(g["B19"].value - N["r7-sd"]) < 0.6 and abs(g["B18"].value - N["r7-persona"]) < 0.006
assert all(abs(g[f"B{22 + k}"].value - N[f"r7-p{k}"]) < 0.002 for k in range(5))
for f, x in enumerate(range(15, 106), 6):
    for c, w, sx in (("B", "D", "h"), ("C", "E", "m")):
        m, sd = valor_actuarial(T[sx], x, np.ones(T[sx].omega - x), I)
        assert cerca(a[f"{c}{f}"].value, m) and cerca(a[f"{w}{f}"].value, sd**2, 1e-6), (x, sx)
# los demás tipos de seguro: una copia de la hoja por tipo, recalculadas a la vez
casos = {"Mixto": ("M", 40, 20, C * V["m"].mixto(40, 20)), "Capital diferido": ("H", 30, 35, C * VH.E(35, 30)), "Vida entera": ("M", 25, 10, C * V["m"].A(25)),
         "Diferido": ("H", 60, 10, C * VH.diferido(10, 60)), "A medida": ("H", 40, 20, valor_actuarial(H, 40, np.maximum(0, 80_000 - 4_000 * np.arange(66)), I)[0])}
with tempfile.TemporaryDirectory() as tmp:
    for i, (tipo, (sexo, x, n, _)) in enumerate(casos.items()):
        w = load_workbook(RAIZ / "hojas/cap04_seguros.xlsx"); h = w["Seguro"]
        h["B4"], h["B5"], h["B6"], h["B7"] = tipo, sexo, x, n; w.save(f"{tmp}/c{i}.xlsx")
    subprocess.run(["soffice", f"-env:UserInstallation=file://{tmp}/perfil", "--headless", "--convert-to", "xlsx", "--outdir", f"{tmp}/s", *[f"{tmp}/c{i}.xlsx" for i in range(5)]],
                   check=True, capture_output=True, timeout=110)
    for i, (tipo, (*_, valor)) in enumerate(casos.items()):
        v = load_workbook(f"{tmp}/s/c{i}.xlsx", data_only=True)["Seguro"]["B12"].value
        assert cerca(v, valor), (tipo, v, valor); print(f"{tipo:18s} hoja {v:12.2f}   Python {valor:12.2f}")
print("Hoja y Python coinciden.")

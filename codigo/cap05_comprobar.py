"""Comprueba que la hoja de cálculo del capítulo 5 (recalculada con LibreOffice) coincide con Python."""
import subprocess
import tempfile

from openpyxl import load_workbook

from cap05_numeros import C, GRUPO, H, I, M, N, PEN, V, VH, VM, X, camino, credito, duracion, renta_mejora, vivo
from comun import recalcular
from mortalidad import RAIZ

wb = recalcular("cap05_rentas")
r, va, re_, co, em = wb["Renta"], wb["Valores"], wb["Retiro"], wb["Conmutacion"], wb["Empresa"]
cerca = lambda x, y, tol=1e-6: abs(x - y) <= tol * max(1, abs(y))
assert cerca(r["B13"].value, VM.af(X)) and cerca(r["B15"].value, PEN["m"]) and cerca(r["B16"].value, X + M.e0(X), 1e-5)
for f, x in enumerate(range(15, 106), 6):
    for s, a, am, cr in (("h", "B", "D", "F"), ("m", "C", "E", "G")):
        t = V[s].tabla
        assert cerca(va[f"{a}{f}"].value, V[s].a(x)) and cerca(va[f"{am}{f}"].value, V[s].af(x)), x
        if x < 105:
            assert cerca(va[f"{cr}{f}"].value, credito(t, x) / 100)
    assert cerca(co[f"G{f}"].value, VM.a(x)) and cerca(co[f"H{f}"].value, VM.A(x))
for x in (65, 85):                                                                         # los símbolos que imprime el ejercicio de la sección 5.6
    assert round(co[f"C{x - 9}"].value, 2) == N[f"cm-D{x}"] and round(co[f"D{x - 9}"].value, 2) == N[f"cm-N{x}"], x
n = duracion(450); assert cerca(re_["B10"].value, n) and cerca(re_["B12"].value, vivo(M, X, n)) and cerca(re_["B13"].value, PEN["m"])
for k, (x, saldo, pago) in enumerate(camino):
    assert cerca(re_[f"B{18 + k}"].value, saldo, 1e-5) and cerca(re_[f"D{18 + k}"].value, pago, 1e-5) and cerca(re_[f"E{18 + k}"].value, M.tpx(k, X))
assert abs(em["F15"].value / 1000 - N["r7-t0"]) < 0.51
for c, (x, _, m) in zip("BCDE", GRUPO):
    assert cerca(em[f"{c}14"].value, 4_800 * VM.af(x, None, 65 - x)), x
casos = {"Temporal": ("H", 60, 15, 0.0, 12, VH.af(60, 15)), "Diferida": ("M", 50, 15, 0.02, 12, VM.af(50, None, 15, g=0.02)), "Garantizada": ("M", 65, 10, 0.0, 1, VM.cierta(10) + VM.a(65, None, 10)),
         "Cierta": ("H", 40, 20, 0.0, 12, VH.cierta(20, 12)), "Vitalicia": ("M", 65, 0, 0.02, 12, VM.af(65, g=0.02)), "A medida": ("H", 35, 0, 0.0, 1, N["p12"])}
# problema R5.1: con cada prima como capital, la hoja debe devolver un pago de $500
PRIMAS = {"Vitalicia": (0, "r1-a"), "Temporal": (15, "r1-b"), "Diferida": (5, "r1-c"), "Garantizada": (10, "r1-d")}
with tempfile.TemporaryDirectory() as tmp:
    for i, (tipo, (sexo, x, n, g, m, _)) in enumerate(casos.items()):
        w = load_workbook(RAIZ / "hojas/cap05_rentas.xlsx"); h = w["Renta"]
        h["B4"], h["B5"], h["B6"], h["B7"], h["B9"], h["B10"] = tipo, sexo, x, n, g, m; w["Empresa"]["B7"] = 0.01; w.save(f"{tmp}/c{i}.xlsx")
    for tipo, (n, clave) in PRIMAS.items():
        w = load_workbook(RAIZ / "hojas/cap05_rentas.xlsx"); h = w["Renta"]
        h["B4"], h["B5"], h["B6"], h["B7"], h["B11"] = tipo, "H", 60, n, N[clave]; w.save(f"{tmp}/p{tipo}.xlsx")
    subprocess.run(["soffice", f"-env:UserInstallation=file://{tmp}/perfil", "--headless", "--convert-to", "xlsx", "--outdir", f"{tmp}/s", *[f"{tmp}/c{i}.xlsx" for i in range(len(casos))], *[f"{tmp}/p{t}.xlsx" for t in PRIMAS]],
                   check=True, capture_output=True, timeout=110)
    for i, (tipo, (*_, valor)) in enumerate(casos.items()):
        w = load_workbook(f"{tmp}/s/c{i}.xlsx", data_only=True); x = w["Renta"]["B13"].value
        assert cerca(x, valor, 1e-6 if tipo != "A medida" else 1e-4), (tipo, x, valor); print(f"{tipo:12s} hoja {x:12.4f}   Python {valor:12.4f}")
    e = w["Empresa"]
    for tipo in PRIMAS:
        pago = load_workbook(f"{tmp}/s/p{tipo}.xlsx", data_only=True)["Renta"]["B15"].value
        assert abs(pago - 500) < 0.01, (tipo, pago)
    for c, (x, _, m) in zip("BCDE", GRUPO):
        assert cerca(e[f"{c}14"].value, 4_800 * renta_mejora(M, x, I, 0.01, desde=65 - x)), x
    assert abs(e["F15"].value / 1000 - N["r7-t1"]) < 0.51
print("Hoja y Python coinciden.")

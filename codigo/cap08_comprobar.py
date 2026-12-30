"""Comprueba que la hoja de cálculo del capítulo 8 (recalculada con LibreOffice) coincide con Python."""
import subprocess
import tempfile

from openpyxl import load_workbook

from cap08_numeros import B_REV, B_SOLA, B_ULT, CRE, H, I, M, N, PEN, REV, TRA
from comun import recalcular
from dosvidas import Pareja
from mortalidad import RAIZ

cerca = lambda x, y, tol=1e-7: abs(x - y) <= tol * max(1, abs(y))
TABLA = {"H": H, "M": M}
BASE = {"B4": "M", "B5": 65, "B6": "H", "B7": 68, "B8": 0.04, "B9": 60000, "B10": 0.60, "B11": 20, "B12": 0}


def comprobar(w, datos, nombre):
    """Compara las hojas Pareja y Calculo con Python para los datos indicados."""
    g = {**BASE, **datos}
    par = Pareja(TABLA[g["B4"]], g["B5"], TABLA[g["B6"]], g["B7"], g["B8"], g["B12"])
    h, c, t, cap, rev, d = w["Pareja"], w["Calculo"], g["B11"], g["B9"], g["B10"], g["B8"] / (1 + g["B8"])
    esperado = {"B15": par.a("x"), "B16": par.a("y"), "B17": par.a("xy"), "B18": par.a("u"), "B19": par.a("x|y"),
                "B23": cap / (12 * par.am("x")), "B24": cap / (12 * par.am("u")), "B25": cap / (12 * (par.am("x") + rev * par.a("x|y"))),
                "B29": par.A("x"), "B30": par.A("y"), "B31": par.A("xy"), "B32": par.A("u"),
                "B36": par.prob("xy", t), "B37": par.prob("y|x", t), "B38": par.prob("x|y", t), "B39": 1 - par.prob("u", t), "B42": par.e("xy"), "B43": par.e("u")}
    esperado["B26"] = rev * esperado["B25"]
    if g["B12"] == 0:                                  # lo que solo tiene sentido con vidas independientes
        esperado.update({"B20": par.viudedad(t), "B33": par.Aprimero("x"), "B44": par.primero("x")})
    for celda, valor in esperado.items():
        assert cerca(h[celda].value, valor, 1e-7), (nombre, celda, h[celda].value, valor)
    for k in range(0, 92):
        f = 6 + k
        for col, estado in (("E", "x"), ("F", "y"), ("G", "xy"), ("H", "u")):
            p = par.prob(estado, k) if k <= par.n else 0.0
            assert cerca(c[f"{col}{f}"].value, p, 1e-9), (nombre, col, k, c[f"{col}{f}"].value, p)
    print(f"{nombre:10s} conjunta {h['B17'].value:8.4f}   alguno {h['B18'].value:8.4f}   pensiones {h['B23'].value:8.2f} {h['B24'].value:8.2f} {h['B25'].value:8.2f}   primer fallecimiento {h['B31'].value:.5f}")


# ------------------------------------------------------------------ el caso, tal como se entrega la hoja
wb = recalcular("cap08_dos_vidas")
comprobar(wb, {}, "caso")
h = wb["Pareja"]
# cifras impresas que salen de estas mismas celdas
assert round(h["B23"].value) == N["pen-sola"] and round(h["B24"].value) == N["pen-ult"] and round(h["B25"].value) == N["pen-rev"] and round(h["B26"].value) == N["pen-rev-el"]
assert round(h["B17"].value, 4) == N["a-xy"] and round(h["B18"].value, 4) == N["a-u"] and round(100 * h["B44"].value, 1) == round(100 * PEN.primero("x"), 1)
assert round(1e4 * h["B31"].value) == N["seg-xy"] and round(1e4 * h["B32"].value) == N["seg-u"] and round(100 * h["B36"].value, 1) == N["p20-xy"]

# ------------------------------------------------------------------ otras parejas: se cambian los datos y se recalcula
CASOS = {
    "credito": {"B4": "H", "B5": 40, "B6": "M", "B7": 38}, "trabajador": {"B4": "H", "B5": 45, "B6": "M", "B7": 42}, "al-reves": {"B4": "H", "B5": 68, "B6": "M", "B7": 65},
    "esposo-58": {"B7": 58}, "esposo-78": {"B7": 78}, "choque": {"B12": 0.002}, "choque-cr": {"B4": "H", "B5": 40, "B6": "M", "B7": 38, "B12": 0.0005}, "tasa-3": {"B8": 0.03},
    "t-10": {"B11": 10}, "t-0": {"B11": 0}, "rev-100": {"B10": 1.0}, "jovenes": {"B4": "M", "B5": 15, "B6": "H", "B7": 15, "B11": 50}, "mayores": {"B5": 100, "B7": 104, "B11": 3},
    "otra": {"B4": "H", "B5": 65, "B6": "M", "B7": 60, "B9": 100000, "B10": 0.5}, "socios": {"B4": "M", "B5": 45, "B6": "H", "B7": 52, "B11": 15}, "dos-h": {"B4": "H", "B5": 50, "B6": "H", "B7": 55},
}
with tempfile.TemporaryDirectory() as tmp:
    for nombre, datos in CASOS.items():
        w = load_workbook(RAIZ / "hojas/cap08_dos_vidas.xlsx")
        for celda, valor in datos.items():
            w["Pareja"][celda] = valor
        w.save(f"{tmp}/{nombre}.xlsx")
    subprocess.run(["soffice", f"-env:UserInstallation=file://{tmp}/perfil", "--headless", "--convert-to", "xlsx", "--outdir", f"{tmp}/s", *[f"{tmp}/{n}.xlsx" for n in CASOS]],
                   check=True, capture_output=True, timeout=400)
    for nombre, datos in CASOS.items():
        w = load_workbook(f"{tmp}/s/{nombre}.xlsx", data_only=True)
        errores = [f"{ws.title}!{c.coordinate}" for ws in w for fila in ws.iter_rows() for c in fila if isinstance(c.value, str) and c.value.startswith("#")]
        assert not errores, (nombre, errores[:5])
        comprobar(w, datos, nombre)
        if nombre == "trabajador":
            assert round(w["Pareja"]["B20"].value, 4) == N["vi-unidad"] and round(w["Pareja"]["B19"].value, 4) == N["vi-rev"]
        if nombre == "credito":
            assert round(100 * (1 - w["Pareja"]["B36"].value), 1) == N["cr-alguna"]
print(f"Hoja y Python coinciden: el caso y {len(CASOS)} parejas más.")

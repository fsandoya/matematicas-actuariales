"""Comprueba que la hoja de cálculo del capítulo 9 (recalculada con LibreOffice) coincide con Python."""
import subprocess
import tempfile

import numpy as np
from openpyxl import load_workbook

import estados
from cap09_numeros import H, M, N, c12
from comun import recalcular
from estados import Cadena, Decrementos, kolmogorov
from mortalidad import RAIZ

cerca = lambda x, y, tol=1e-7: abs(x - y) <= tol * max(1, abs(y))
TABLA = {"H": H, "M": M}
BASE = {"Hipotesis": {"B4": 0.04, "B5": 0.0005, "B6": 1.08, "B7": 0.02, "B8": 0.10, "B9": 0.9, "B10": 0.97},
        "Trabajador": {"B4": "H", "B5": 45, "B6": 65, "B7": 300, "B8": 20000},
        "Estados": {"B4": "H", "B5": 40, "B6": 65, "B7": 6000},
        "Continuo": {"B4": 0.08, "B5": 1.5, "B6": 0.002, "B7": 0.03, "B8": 1000}}


def comprobar(w, datos, nombre):
    """Compara todas las hojas con Python para los datos indicados."""
    g = {hoja: {**BASE[hoja], **datos.get(hoja, {})} for hoja in BASE}
    hip, tra, est, con = g["Hipotesis"], g["Trabajador"], g["Estados"], g["Continuo"]
    i, sup = hip["B4"], hip["B10"]
    inv = lambda x: hip["B5"] * hip["B6"] ** (x - 30)
    rot = lambda x: hip["B7"] + hip["B8"] * hip["B9"] ** (x - 20)

    def renta(t, y, parte):                             # renta vitalicia anticipada: parte = 1 con la tabla, sup para un inválido
        total, p = 0.0, 1.0
        for k in range(t.omega - y):
            total += (1 + i) ** -k * p
            p *= parte * (1 - t.q(y + k))
        return total

    # Trabajador y Calculo
    t, x, jub = TABLA[tra["B4"]], tra["B5"], tra["B6"]
    n = jub - x
    tasas = {"fal": t.q, "inv": inv}
    if hip["B7"] or hip["B8"]:
        tasas["rot"] = rot
    D = Decrementos(tasas, x, jub)
    h, c = w["Trabajador"], w["Calculo"]
    val_jub = 12 * tra["B7"] * (1 + i) ** -n * D.tp(n, x) * (renta(t, jub, 1.0) - c12)
    val_inv = 12 * tra["B7"] * D.valor(x, i, {"inv": [renta(t, x + k + 1, sup) - c12 for k in range(n)]})
    val_fal = tra["B8"] * D.valor(x, i, {"fal": 1})
    a = D.renta(x, i)
    esperado = {"B11": D.tp(n, x), "B12": D.sale("fal", x), "B13": D.sale("inv", x), "B14": D.sale("rot", x) if "rot" in tasas else 0.0,
                "B17": val_jub, "B18": val_inv, "B19": val_fal, "B20": val_jub + val_inv + val_fal, "B21": a, "B22": (val_jub + val_inv + val_fal) / a}
    for celda, valor in esperado.items():
        assert cerca(h[celda].value, valor), (nombre, "Trabajador", celda, h[celda].value, valor)
    for k in range(n + 1):
        assert cerca(c[f"K{6 + k}"].value, D.tp(k, x), 1e-9), (nombre, "Calculo K", k)
        if k < n:
            for col, j in (("H", "fal"), ("I", "inv")):
                assert cerca(c[f"{col}{6 + k}"].value, D.q(j, x + k), 1e-9), (nombre, "Calculo", col, k)
    # Rentas
    for y in (15, 40, 65, 90, 105):
        assert cerca(w["Rentas"][f"C{y - 9}"].value, renta(t, y, 1.0)) and cerca(w["Rentas"][f"E{y - 9}"].value, renta(t, y, sup)), (nombre, "Rentas", y)

    # Estados
    te, xe, fin = TABLA[est["B4"]], est["B5"], est["B6"]
    ne = fin - xe
    De = Decrementos({"fal": te.q, "inv": inv}, xe, fin)
    matriz = lambda edad: [[1 - De.q("fal", edad) - De.q("inv", edad), De.q("inv", edad), De.q("fal", edad)],
                           [0.0, sup * (1 - te.q(edad)), 1 - sup * (1 - te.q(edad))], [0.0, 0.0, 1.0]]
    C = Cadena(matriz, xe, ne)
    e = w["Estados"]
    a00, a01 = C.renta(0, 0, i, ne), C.renta(0, 1, i, ne)
    for celda, valor in {"B10": a00, "B11": a01, "B12": est["B7"] * a01 / a00, "B15": C.prob(0, 0, ne), "B16": C.prob(0, 1, ne), "B17": C.prob(0, 2, ne)}.items():
        assert cerca(e[celda].value, valor), (nombre, "Estados", celda, e[celda].value, valor)
    for k in range(ne + 1):
        for col, j in (("K", 0), ("L", 1), ("M", 2)):
            assert cerca(e[f"{col}{5 + k}"].value, C.prob(0, j, k), 1e-9), (nombre, "Estados", col, k)

    # Continuo
    mu = [[0, con["B4"], con["B6"]], [con["B5"], 0, con["B7"]], [0, 0, 0]]
    p = kolmogorov(lambda s: mu, [1, 0, 0], 10, 12)
    desc = (1 + i) ** -(np.arange(121) / 12)
    valor, a_sana = con["B8"] * (desc[1:] * p[1:, 1]).sum(), (desc[:120] * p[:120, 0]).sum()
    k = w["Continuo"]
    for celda, esperada in {"B11": valor, "B12": a_sana, "B13": valor / a_sana, "B16": p[12, 0], "B17": p[12, 1], "B18": p[12, 2], "C16": p[120, 0], "C17": p[120, 1], "C18": p[120, 2]}.items():
        assert cerca(k[celda].value, esperada), (nombre, "Continuo", celda, k[celda].value, esperada)
    print(f"{nombre:12s} se jubila {h['B11'].value:7.4f}   promesas {h['B20'].value:10.2f}   aporte {h['B22'].value:8.2f}   prima de invalidez {e['B12'].value:7.2f}   prima de enfermedad {k['B13'].value:6.2f}")


# ------------------------------------------------------------------ los casos del libro, tal como se entrega la hoja
wb = recalcular("cap09_decrementos")
assert estados.SUPERVIVENCIA_INVALIDO == 0.97 and abs(float(estados.tasa_invalidez(30)) - 0.0005) < 1e-15 and abs(float(estados.tasa_rotacion(20)) - 0.12) < 1e-15      # las hipótesis de la hoja son las del programa
comprobar(wb, {}, "caso")
h, e, k = wb["Trabajador"], wb["Estados"], wb["Continuo"]
# cifras impresas que salen de estas mismas celdas
assert round(h["B17"].value) == N["pl-jub"] and round(h["B18"].value) == N["pl-inv"] and round(h["B19"].value) == N["pl-fal"] and round(h["B20"].value) == N["pl-total"]
assert round(h["B21"].value, 3) == N["pl-a"] and round(h["B22"].value) == N["pl-aporte"] and round(h["B11"].value, 5) == N["pl-p"]
assert [round(100 * h[c].value, 1) for c in ("B11", "B12", "B13", "B14")] == [N["e1-pj"], N["e1-pm"], N["e1-pi"], N["e1-pr"]]
assert round(e["B10"].value, 3) == N["ri-a00"] and round(e["B11"].value, 4) == N["ri-a01"] and round(e["B12"].value) == N["ri-P"] and round(e["B12"].value, 2) == N["r5-P"]
assert round(k["B11"].value, 2) == N["en-valor"] and round(k["B12"].value, 3) == N["en-a00"] and round(k["B13"].value, 2) == N["en-P"] and round(k["B17"].value, 4) == N["eu-m-01"]

# ------------------------------------------------------------------ otros datos: se cambian y se recalcula
CASOS = {
    "mujer-36": {"Trabajador": {"B4": "M", "B5": 36}}, "hombre-27": {"Trabajador": {"B5": 27}}, "mujer-56": {"Trabajador": {"B4": "M", "B5": 56}},
    "jubila-60": {"Trabajador": {"B6": 60}}, "m36-sin-rot": {"Trabajador": {"B4": "M", "B5": 36}, "Hipotesis": {"B7": 0, "B8": 0}}, "sin-rotacion": {"Hipotesis": {"B7": 0, "B8": 0}}, "invalidez-x2": {"Hipotesis": {"B5": 0.001}},
    "sin-invalidez": {"Hipotesis": {"B5": 0}}, "tasa-3": {"Hipotesis": {"B4": 0.03}}, "invalido-90": {"Hipotesis": {"B10": 0.90}}, "invalido-100": {"Hipotesis": {"B10": 1.0}},
    "joven": {"Trabajador": {"B5": 15, "B6": 75}, "Estados": {"B5": 15, "B6": 75}}, "mayor": {"Trabajador": {"B5": 64}, "Estados": {"B5": 64}},
    "pension-500": {"Trabajador": {"B7": 500, "B8": 50000}}, "estados-m": {"Estados": {"B4": "M", "B5": 40, "B6": 60, "B7": 9000}}, "estados-50": {"Estados": {"B5": 50}},
    "enfermedad": {"Continuo": {"B4": 0.2, "B5": 3.0, "B6": 0.005, "B7": 0.1, "B8": 2500}}, "sin-sanar": {"Continuo": {"B5": 0}},
}
with tempfile.TemporaryDirectory() as tmp:
    for nombre, datos in CASOS.items():
        w = load_workbook(RAIZ / "hojas/cap09_decrementos.xlsx")
        for hoja, celdas in datos.items():
            for celda, valor in celdas.items():
                w[hoja][celda] = valor
        w.save(f"{tmp}/{nombre}.xlsx")
    subprocess.run(["soffice", f"-env:UserInstallation=file://{tmp}/perfil", "--headless", "--convert-to", "xlsx", "--outdir", f"{tmp}/s", *[f"{tmp}/{n}.xlsx" for n in CASOS]],
                   check=True, capture_output=True, timeout=500)
    for nombre, datos in CASOS.items():
        w = load_workbook(f"{tmp}/s/{nombre}.xlsx", data_only=True)
        errores = [f"{ws.title}!{c.coordinate}" for ws in w for fila in ws.iter_rows() for c in fila if isinstance(c.value, str) and c.value.startswith("#")]
        assert not errores, (nombre, errores[:5])
        comprobar(w, datos, nombre)
        t = w["Trabajador"]
        if nombre == "mujer-36":
            assert round(t["B18"].value) == N["x61-inv"] and round(t["B19"].value) == N["x61-fal"] and round(t["B17"].value) == N["r61-jub"] and round(t["B21"].value, 4) == N["x33-a"] and round(t["B20"].value) == N["r61-total"] and round(t["B22"].value) == N["r61-aporte"]
        if nombre == "m36-sin-rot":
            assert [round(100 * t[c].value, 2) for c in ("B11", "B12", "B13")] == [N["r63-pj"], N["r63-pm"], N["r63-pi"]] and round(t["B20"].value) == N["r63-total"] and t["B14"].value == 0
        if nombre == "mujer-36":
            assert [round(100 * t[c].value, 2) for c in ("B11", "B12", "B13", "B14")] == [N["r63-pj-con"], N["r63-pm-con"], N["r63-pi-con"], N["r63-pr-con"]]
        if nombre == "invalidez-x2":
            assert round(t["B20"].value) == N["r75-total"] and round(t["B22"].value) == N["r75-aporte"] and round(100 * t["B13"].value, 2) == N["r75-pi"]
            assert [round(t[c].value) for c in ("B17", "B18", "B19")] == [N["r75-jub"], N["r75-inv"], N["r75-fal"]]
        if nombre == "jubila-60":
            assert round(t["B17"].value) == N["r72-jub"]
        if nombre == "estados-m":
            assert round(w["Estados"]["B12"].value) == N["r43"]
print(f"Hoja y Python coinciden: el caso y {len(CASOS)} juegos de datos más.")

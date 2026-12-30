"""Comprueba que la hoja de cálculo del capítulo 10 (recalculada con LibreOffice) coincide con Python."""
import math
import subprocess
import tempfile

import numpy as np
from openpyxl import load_workbook

from cap10_numeros import H, M, N
from comun import recalcular
from mortalidad import RAIZ
from simulacion import descuentos, duracion, fuerzas, media_fuerza, normales, pagos_renta, retiro, tasa_equivalente, valor

cerca = lambda x, y, tol=1e-7: abs(x - y) <= tol * max(1, abs(y))
TABLA = {"H": H, "M": M}
ESC, AÑOS, F0 = 1_000, 40, 7                            # escenarios, rendimientos y fila del primer escenario
Z = normales(ESC, AÑOS)
BASE = {"Hipotesis": {"B4": 0.04, "B5": 0.05, "B6": "M", "B7": 65},
        "Sensibilidad": {"B4": "M", "B5": 65, "B6": 0, "B7": 4204.5, "B8": 0.04, "B9": 0.03},
        "Retiro": {"B4": 60000, "B5": 4205},
        "Cartera": {"B4": 60000, "B5": 0.04}}
columna = lambda ws, c: np.array([ws[f"{c}{f}"].value for f in range(F0, F0 + ESC)], dtype=float)


def comprobar(w, datos, nombre):
    """Compara todas las hojas con Python para los datos indicados."""
    g = {hoja: {**BASE[hoja], **datos.get(hoja, {})} for hoja in BASE}
    hip, sen, ret, car = g["Hipotesis"], g["Sensibilidad"], g["Retiro"], g["Cartera"]
    rend, sigma = hip["B4"], hip["B5"]
    media = media_fuerza(rend, sigma)
    ieq = tasa_equivalente(media, sigma)
    assert cerca(w["Hipotesis"]["B9"].value, media) and cerca(w["Hipotesis"]["B10"].value, ieq), (nombre, "Hipotesis")

    # Sensibilidad
    pagos = pagos_renta(TABLA[sen["B4"]], sen["B5"], sen["B7"], sen["B6"])
    v, D, nuevo = valor(pagos, sen["B8"]), duracion(pagos, sen["B8"]), valor(pagos, sen["B9"])
    estimado = v * (1 - (sen["B9"] - sen["B8"]) * D / (1 + sen["B8"]))
    s = w["Sensibilidad"]
    for celda, esperado in {"B12": v, "B13": D, "B14": D / (1 + sen["B8"]) / 100, "B15": nuevo, "B16": estimado, "B17": nuevo - estimado}.items():
        assert cerca(s[celda].value, esperado), (nombre, "Sensibilidad", celda, s[celda].value, esperado)

    # Retiro
    t, x = TABLA[hip["B6"]], hip["B7"]
    kp = np.array([t.tpx(k, x) if x + k <= 106 else 0.0 for k in range(AÑOS + 2)])
    fz = fuerzas(Z, media, sigma)
    saldo, J = retiro(fz, ret["B4"], ret["B5"])
    _, jf = retiro(np.full((1, AÑOS), math.log(1 + rend)), ret["B4"], ret["B5"])
    prob = kp[J]
    h = w["Retiro"]
    esperado = {"B8": prob.mean(), "B9": prob.std(ddof=1) / math.sqrt(ESC), "B10": x + np.percentile(J, 5), "B11": x + np.percentile(J, 50),
                "B12": x + np.percentile(J, 95), "B14": x + int(jf[0]), "B15": kp[int(jf[0])]}
    for celda, valor_ in esperado.items():
        assert cerca(h[celda].value, valor_), (nombre, "Retiro", celda, h[celda].value, valor_)
    assert (columna(h, "E") == J).all() and np.allclose(columna(h, "F"), prob, rtol=1e-9, atol=1e-12), (nombre, "Retiro: columnas E y F")
    for k, c in ((1, "H"), (10, "Q"), (25, "AF"), (40, "AU")):
        assert np.allclose(columna(h, c), saldo[:, k], rtol=1e-9, atol=1e-6), (nombre, "Retiro: saldos del año", k)

    # Cartera
    pen = car["B4"] / float((kp[:-1] * (1 + car["B5"]) ** -np.arange(AÑOS + 1)).sum())
    desc = descuentos(fz)
    costo = pen * (desc * kp[:-1]).sum(axis=1)
    c = w["Cartera"]
    exacta = pen * float((kp[:-1] * (1 + ieq) ** -np.arange(AÑOS + 1)).sum())
    fija = pen * float((kp[:-1] * (1 + rend) ** -np.arange(AÑOS + 1)).sum())
    esperado = {"B6": pen, "B9": costo.mean(), "B10": exacta, "B11": costo.std(ddof=1), "B12": costo.std(ddof=1) / math.sqrt(ESC), "B13": np.percentile(costo, 95),
                "B14": np.percentile(costo, 99.5), "B15": np.percentile(costo, 99.5) / car["B4"] - 1, "B16": fija}
    for celda, valor_ in esperado.items():
        assert cerca(c[celda].value, valor_), (nombre, "Cartera", celda, c[celda].value, valor_)
    assert np.allclose(columna(c, "E"), costo, rtol=1e-9) and np.allclose(columna(c, "AU"), desc[:, 40], rtol=1e-9), (nombre, "Cartera: columnas")
    print(f"{nombre:14s} duración {s['B13'].value:6.3f}   vive más que su dinero {100 * h['B8'].value:5.1f} %   pensión: media {c['B9'].value:9.0f}  percentil 99.5 % {c['B14'].value:9.0f}")


# ------------------------------------------------------------------ el caso del libro, tal como se entrega la hoja
wb = recalcular("cap10_interes")
leidos = np.array([[c.value for c in f] for f in wb["Normales"].iter_rows(min_row=F0, max_row=F0 + ESC - 1, min_col=2, max_col=AÑOS + 1)])
assert leidos.shape == Z.shape and np.abs(leidos - Z).max() < 1e-13                    # los números de la hoja son los del programa
comprobar(wb, {}, "caso")
s, h, c = wb["Sensibilidad"], wb["Retiro"], wb["Cartera"]
# cifras impresas que salen de estas mismas celdas
assert round(s["B12"].value) == N["prima"] and round(s["B13"].value, 2) == N["s-ren-D"] and round(s["B13"].value, 3) == N["s-ren-D3"] and round(100 * s["B14"].value, 3) == N["mod-ren"]
assert round(s["B15"].value) == N["s-ren-3"] and round(s["B16"].value) == N["est-ren-3"] and round(s["B17"].value, -1) == N["est-ren-corta"]
assert round(100 * h["B8"].value, 1) == N["h-viva"] and round(100 * h["B9"].value, 1) == N["h-viva-et"] and h["B14"].value == N["fijo-edad"] and round(100 * h["B15"].value, 1) == N["fijo-viva"]
assert [h[f"B{f}"].value for f in (10, 11, 12)] == [N["h-edad-5"], N["h-edad-50"], N["h-edad-95"]]
assert round(c["B6"].value) == N["pen"] and round(c["B9"].value) == N["h-media"] and round(c["B10"].value) == N["ren-eq"] and round(c["B11"].value) == N["h-dt"]
assert round(c["B12"].value) == N["h-et"] and round(c["B13"].value) == N["h-p95"] and round(c["B14"].value) == N["h-p995"] and round(c["B16"].value) == N["prima"]
assert round(wb["Hipotesis"]["B9"].value, 5) == N["dmed"] and round(100 * wb["Hipotesis"]["B10"].value, 3) == N["ieq"]

# ------------------------------------------------------------------ otros datos: se cambian y se recalcula
CASOS = {
    "retiro-3600": {"Retiro": {"B5": 3600}}, "retiro-3600-10": {"Retiro": {"B5": 3600}, "Hipotesis": {"B5": 0.10}}, "sigma-8": {"Hipotesis": {"B5": 0.08}},
    "sin-azar": {"Hipotesis": {"B5": 0}}, "rend-3": {"Hipotesis": {"B4": 0.03, "B5": 0.02}}, "hombre-70": {"Hipotesis": {"B6": "H", "B7": 70}},
    "edad-100": {"Hipotesis": {"B7": 100}}, "fondo-100": {"Retiro": {"B4": 100000, "B5": 9000}, "Cartera": {"B4": 100000, "B5": 0.03}},
    "sin-retiro": {"Retiro": {"B5": 0}}, "retiro-grande": {"Retiro": {"B5": 70000}},
    "diferida-35": {"Sensibilidad": {"B5": 45, "B6": 20, "B9": 0.035}}, "diferida-2": {"Sensibilidad": {"B5": 45, "B6": 20, "B9": 0.02}},
    "hombre-45": {"Sensibilidad": {"B4": "H", "B5": 45, "B6": 20, "B7": 3600, "B8": 0.05, "B9": 0.06}}, "joven": {"Sensibilidad": {"B5": 15, "B6": 60}},
}
with tempfile.TemporaryDirectory() as tmp:
    for nombre, datos in CASOS.items():
        w = load_workbook(RAIZ / "hojas/cap10_interes.xlsx")
        for hoja, celdas in datos.items():
            for celda, valor_ in celdas.items():
                w[hoja][celda] = valor_
        w.save(f"{tmp}/{nombre}.xlsx")
    subprocess.run(["soffice", f"-env:UserInstallation=file://{tmp}/perfil", "--headless", "--convert-to", "xlsx", "--outdir", f"{tmp}/s", *[f"{tmp}/{n}.xlsx" for n in CASOS]],
                   check=True, capture_output=True, timeout=500)
    for nombre, datos in CASOS.items():
        w = load_workbook(f"{tmp}/s/{nombre}.xlsx", data_only=True)
        errores = [f"{ws.title}!{c.coordinate}" for ws in w for fila in ws.iter_rows() for c in fila if isinstance(c.value, str) and c.value.startswith("#")]
        assert not errores, (nombre, errores[:5])
        comprobar(w, datos, nombre)
        h, s = w["Retiro"], w["Sensibilidad"]
        if nombre == "retiro-3600":
            assert round(100 * h["B8"].value, 1) == N["xl-viva"] and h["B14"].value == N["xl-fijo-edad"] and round(100 * h["B15"].value, 1) == N["xl-fijo-viva"]
        if nombre == "retiro-3600-10":
            assert round(100 * h["B8"].value, 1) == N["xl-viva-10"]
        if nombre == "sin-azar":
            assert h["B8"].value == h["B15"].value and h["B9"].value == 0 and abs(w["Cartera"]["B11"].value) < 1e-6
        if nombre == "sin-retiro":
            assert h["B8"].value == 0                    # el fondo no se acaba nunca
        if nombre == "retiro-grande":
            assert h["B8"].value == 1                    # no alcanza ni para el primer retiro
        if nombre == "diferida-35":
            assert round(s["B12"].value) == N["s-dif-4"] and round(s["B13"].value, 3) == N["s-dif-D3"] and round(s["B16"].value) == N["r1-est-35"] and round(s["B15"].value) == N["r1-ex-35"]
        if nombre == "diferida-2":
            assert round(s["B16"].value) == N["r1-est-2"] and round(s["B15"].value) == N["r1-ex-2"]
print(f"Hoja y Python coinciden: el caso y {len(CASOS)} juegos de datos más.")

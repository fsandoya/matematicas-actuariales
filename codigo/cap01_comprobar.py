"""Comprueba que la hoja de cálculo del capítulo 1 (recalculada con LibreOffice) coincide con Python."""
import math
import subprocess
import tempfile

from openpyxl import load_workbook
from scipy.stats import binom

import utilidad as U
from cap01_excel import K_MAX, T0, T1
from cap01_numeros import AL_DEN, AL_PEN, C, FIJOS, G, GAMMA, N, NIVEL, Q40, REC, UTILIDAD, VARIABLES, W
from comun import recalcular
from mortalidad import RAIZ

cerca = lambda x, y, tol=1e-9: abs(x - y) <= tol * max(1, abs(y))
LOG, RAIZ2 = U.LOG, U.RAIZ2
BASE = {"Utilidad": {"B4": W, "B5": C, "B6": Q40, "B7": GAMMA, "B10": REC, "B11": FIJOS, "B12": VARIABLES, "B13": UTILIDAD},
        "Reparto": {"B4": 10_000, "B5": C, "B6": Q40, "B7": W, "B8": NIVEL, "B9": G, "B10": 0},
        "Cobertura": {"B4": W, "B5": C, "B6": Q40, "B7": G, "B8": 20_000}}
r2 = lambda x: math.floor(x * 100 + 0.5 + 1e-9) / 100           # el redondeo de Excel: la mitad, hacia arriba


def comprobar(w, datos, nombre):
    """Compara las tres hojas de cálculo con Python para los datos indicados."""
    g = {h: {**BASE[h], **datos.get(h, {})} for h in BASE}
    # --- Utilidad
    d, h = g["Utilidad"], w["Utilidad"]
    w_, c_, q_, ga = d["B4"], d["B5"], d["B6"], d["B7"]
    per, pro = [0.0, c_], [1 - q_, q_]
    pura = r2(c_ * q_); riesgo = r2(pura * (1 + d["B10"])); bruta = r2((riesgo + d["B11"]) / (1 - d["B12"] - d["B13"]))
    media, var = U.momentos(per, pro)
    uts = {"B": LOG, "C": RAIZ2, "D": U.Utilidad("exp", ga)}
    esperado = {"B14": pura, "B15": riesgo, "B16": bruta, "B19": media, "B20": var, "B21": math.sqrt(var)}
    for col, ut in uts.items():
        gm = U.prima_maxima(ut, w_, per, pro) if col != "D" else math.log(1 - q_ + q_ * math.exp(ga * c_)) / ga
        esperado.update({f"{col}24": w_ - gm, f"{col}25": gm, f"{col}26": r2(gm) - pura, f"{col}27": (r2(gm) - pura) / pura, f"{col}28": ut.aversion(w_ - media),
                         f"{col}29": 0.5 * ut.aversion(w_ - media) * var, f"{col}31": gm - bruta})
        if abs(gm - bruta) > 1e-6:
            assert h[f"{col}30"].value == ("Sí" if gm >= bruta else "No"), (nombre, col, h[f"{col}30"].value)
    for celda, valor in esperado.items():
        assert cerca(h[celda].value, valor, 1e-9), (nombre, "Utilidad", celda, h[celda].value, valor)
    # --- Reparto
    d, h = g["Reparto"], w["Reparto"]
    n_, c_, q_, w_, nivel, aporte, corr = (d[f"B{i}"] for i in range(4, 11))
    sigma = c_ * math.sqrt(q_ * (1 - q_))
    k = U.siniestros_cubiertos(n_, q_, nivel)
    ec = U.equivalente_cierto_parte(LOG, w_, n_, q_, c_)
    esperado = {"B13": n_ * q_, "B14": c_ * q_, "B15": sigma, "B16": U.desviacion_parte(sigma, n_, corr), "B17": ec, "B18": w_ - ec - c_ * q_, "B21": k,
                "B22": c_ * k / n_, "B23": k / (n_ * q_), "B24": math.floor(n_ * aporte / c_ + 1e-9), "B25": U.prob_no_alcanza(n_, q_, c_, aporte)}
    for celda, valor in esperado.items():
        tol = 1e-6 if celda == "B18" else 1e-9
        assert abs(h[celda].value - valor) <= tol * max(1, abs(valor)) + (1e-6 if celda == "B18" else 0), (nombre, "Reparto", celda, h[celda].value, valor)
    assert abs(h["B26"].value - binom.sf(K_MAX, n_, q_)) < 1e-12 and h["B26"].value < 1e-6, (nombre, "fuera del cuadro", h["B26"].value)
    valores, probs = U.parte(n_, q_, c_)
    for j in range(min(n_, K_MAX) + 1):
        assert cerca(h[f"E{13 + j}"].value, probs[j], 1e-9) and cerca(h[f"G{13 + j}"].value, valores[j], 1e-12), (nombre, "Reparto, fila", j)
    # --- Cobertura
    d, h = g["Cobertura"], w["Cobertura"]
    w_, c_, q_, precio, prueba = (d[f"B{i}"] for i in range(4, 9))
    tasa = precio / c_
    optima = max(0.0, min(c_, (w_ - precio) * (tasa - q_) / (tasa * (1 - tasa))))
    if 0 < optima < c_:
        assert abs(optima - U.retencion_optima(LOG, w_, c_, q_, precio)) < 1.0, (nombre, optima)
    for celda, valor in {"B10": tasa, "B11": optima, "B12": c_ - optima, "B13": precio * (c_ - optima) / c_}.items():
        assert cerca(h[celda].value, valor, 1e-9), (nombre, "Cobertura", celda, h[celda].value, valor)
    sin_seguro = U.equivalente_cierto_retencion(LOG, w_, c_, q_, precio, c_)
    retenciones = [c_ * j / 20 for j in range(21)] + [prueba, optima]
    for f, ret in zip(range(T0, T1 + 3), retenciones):
        ec = U.equivalente_cierto_retencion(LOG, w_, c_, q_, precio, ret)
        assert cerca(h[f"A{f}"].value, ret) and cerca(h[f"F{f}"].value, ec, 1e-11) and abs(h[f"G{f}"].value - (ec - sin_seguro)) < 1e-6, (nombre, "Cobertura, fila", f)
        assert ec <= U.equivalente_cierto_retencion(LOG, w_, c_, q_, precio, optima) + 1e-7, (nombre, "no es la mejor", ret)
    print(f"{nombre:12s} prima bruta {w['Utilidad']['B16'].value:10.2f}   prima máxima {w['Utilidad']['B25'].value:10.2f}   aporte {w['Reparto']['B22'].value:9.2f}"
          f"   retención {w['Cobertura']['B11'].value:10.2f}")


# ------------------------------------------------------------------ el caso, tal como se entrega la hoja
wb = recalcular("cap01_utilidad")
comprobar(wb, {}, "caso")
u, r, c, m = wb["Utilidad"], wb["Reparto"], wb["Cobertura"], wb["Mercado"]
# cifras impresas que salen de estas mismas celdas
assert u["B14"].value == N["pe"] and u["B15"].value == N["riesgo"] and u["B16"].value == N["G"]
for celda, clave, dec in (("B25", "gmax", 2), ("C25", "gmax-raiz", 2), ("D25", "gmax-exp", 2), ("B21", "dt-caso", 2), ("B20", "var-caso", 0), ("B29", "pratt-caso", 2)):
    assert round(u[celda].value, dec) == N[clave], (celda, clave, u[celda].value)
assert round(u["B26"].value, 2) == N["rec-caso"] and round(100 * u["B27"].value, 1) == N["fig-80"] and u["B30"].value == "Sí" and u["C30"].value == "No" and u["D30"].value == "No"
assert round(u["B31"].value, 2) == N["r5-0-gana"]
assert round(r["B13"].value, 1) == N["f-10000-esp"] and r["B21"].value == N["f-10000-k"] and r["B22"].value == N["f-10000-aporte"] and round(r["B23"].value, 2) == N["f-10000-veces"]
assert round(100 * r["B25"].value, 1) == N["f-G-falla"] and round(r["B15"].value, 2) == N["dt-caso"]
assert round(c["B11"].value) == N["r5-h"] and round(c[f"F{T1 + 2}"].value, 2) == N["r5-opt-ec"] and round(c[f"G{T1 + 2}"].value, 2) == N["r5-opt-gana"]
assert round(c["B13"].value, 2) == N["r5-opt-prima"] and round(c[f"F{T0}"].value, 2) == N["r5-0-ec"] and round(c[f"F{T1 + 1}"].value, 2) == N["r5-20000-ec"]
assert round(100 * m["F5"].value, 2) == N["ec-pen"] and round(m["G5"].value) == N["ec-den"] and round(100 * m["H5"].value, 1) == N["ec-vida-pct"]
assert round(100 * m["F6"].value, 1) == N["p-me-pen"] and round(m["G6"].value) == N["p-me-den"] and round(100 * m["H6"].value, 1) == N["p-me-vida"]
assert m["F8"].value == AL_PEN / 100 and m["G8"].value == AL_DEN

# ------------------------------------------------------------------ otros datos: se cambian y se recalcula
CASOS = {
    "cosecha": {"Utilidad": {"B5": 60_000, "B6": 0.25}, "Reparto": {"B4": 2, "B5": 60_000, "B6": 0.25, "B9": 20_000}, "Cobertura": {"B5": 60_000, "B6": 0.25, "B7": 18_000, "B8": 10_000}},
    "reparacion": {"Utilidad": {"B5": 5_000, "B6": 0.10}, "Reparto": {"B4": 100, "B5": 60_000, "B6": 0.25}, "Cobertura": {"B5": 5_000, "B6": 0.10, "B7": 712.5, "B8": 2_500}},
    "raiz": {"Utilidad": {"B4": 40_000, "B5": 30_000, "B6": 0.1, "B7": 0.00003}, "Reparto": {"B4": 100, "B8": 0.95}, "Cobertura": {"B7": C * Q40, "B8": 0}},
    "taxistas": {"Utilidad": {"B4": 30_000, "B5": 15_000, "B6": 0.02}, "Reparto": {"B4": 200, "B5": 15_000, "B6": 0.02, "B7": 30_000, "B9": 400},
                 "Cobertura": {"B4": 30_000, "B5": 15_000, "B6": 0.02, "B7": 420, "B8": 5_000}},
    "comerciantes": {"Utilidad": {"B4": 60_000, "B5": 3_000, "B6": 0.2, "B10": 0.08, "B11": 0, "B12": 0.2, "B13": 0}, "Reparto": {"B4": 500, "B5": 18_000, "B6": 0.01, "B7": 60_000, "B9": 250},
                     "Cobertura": {"B4": 60_000, "B5": 45_000, "B6": 1 / 75, "B7": 810, "B8": 45_000}},
    "mil": {"Utilidad": {"B4": 150_000}, "Reparto": {"B4": 1_000, "B10": 0.04}, "Cobertura": {"B4": 150_000}},
    "cien-mil": {"Utilidad": {"B4": 1_000_000, "B7": 0.000001}, "Reparto": {"B4": 100_000, "B9": 168}, "Cobertura": {"B7": 300, "B8": 80_000}},
    "cinco-mil": {"Utilidad": {"B10": 0.25, "B11": 35, "B12": 0.22, "B13": 0.03}, "Reparto": {"B4": 5_000, "B8": 0.995, "B9": 250, "B10": 0.5}, "Cobertura": {"B7": 150, "B8": 40_000}},
    "uno": {"Utilidad": {"B5": 99_000, "B6": 0.5, "B7": 0.00005}, "Reparto": {"B4": 1, "B9": 0}, "Cobertura": {"B7": 79_000, "B8": 79_999}},
    "diez": {"Utilidad": {"B4": 20_000, "B5": 2_000, "B6": 0.05}, "Reparto": {"B4": 10, "B9": 8_000}, "Cobertura": {"B4": 20_000, "B5": 2_000, "B6": 0.05, "B7": 130, "B8": 100}},
    "valle": {"Utilidad": {"B5": 60_000, "B6": 1 / 6}, "Reparto": {"B4": 100, "B5": 60_000, "B6": 1 / 6, "B10": 1 / 3}, "Cobertura": {"B5": 60_000, "B6": 1 / 6, "B7": 14_000}},
    "50-mil": {"Reparto": {"B4": 50_000}},
}
with tempfile.TemporaryDirectory() as tmp:
    for nombre, datos in CASOS.items():
        w = load_workbook(RAIZ / "hojas/cap01_utilidad.xlsx")
        for hoja_, celdas in datos.items():
            for celda, valor in celdas.items():
                w[hoja_][celda] = valor
        w.save(f"{tmp}/{nombre}.xlsx")
    subprocess.run(["soffice", f"-env:UserInstallation=file://{tmp}/perfil", "--headless", "--convert-to", "xlsx", "--outdir", f"{tmp}/s", *[f"{tmp}/{n}.xlsx" for n in CASOS]],
                   check=True, capture_output=True, timeout=400)
    for nombre, datos in CASOS.items():
        w = load_workbook(f"{tmp}/s/{nombre}.xlsx", data_only=True)
        errores = [f"{ws.title}!{c_.coordinate}" for ws in w for fila in ws.iter_rows() for c_ in fila if isinstance(c_.value, str) and c_.value.startswith("#")]
        assert not errores, (nombre, errores[:5])
        comprobar(w, datos, nombre)
        u, r, c = w["Utilidad"], w["Reparto"], w["Cobertura"]
        if nombre == "cosecha":                        # ejemplos 1.1 y 1.4
            assert round(u["B24"].value, 2) == N["ag-ec"] and round(u["B25"].value, 2) == N["ag-gmax"] and round(r["B17"].value, 2) == N["dos-ec"]
            assert round(r["B16"].value, 2) == N["dos-dt"]
        if nombre == "reparacion":                     # ejemplo 1.3, sección 1.5 y problema R1.6
            assert round(u["B25"].value, 2) == N["co-gmax"] and u["B16"].value == N["co-G"] and u["B30"].value == "No" and round(u["B29"].value, 2) == N["co-aprox"]
            assert round(r["B17"].value, 2) == N["r6-ec-indep"]
        if nombre == "raiz":                           # ejercicio de la sección 1.2; con la prima pura se asegura todo
            assert round(u["C24"].value) == N["p-rz-ec"] and round(u["C25"].value) == N["p-rz-gmax"] and abs(c["B11"].value) < 1e-6
        if nombre == "taxistas":                       # problema R1.3
            assert r["B21"].value == N["r3-k"] and r["B22"].value == N["r3-aporte"] and round(100 * r["B25"].value, 1) == N["r3-falla"]
            assert round(u["B25"].value, 2) == N["r3-gmax"] and round(r["B16"].value, 2) == N["r3-dt"] and round(r["B18"].value, 2) == N["r3-rec-parte"]
        if nombre == "comerciantes":                   # ejercicios de las secciones 1.4 y 1.5
            assert r["B21"].value == N["p-fo-k"] and r["B22"].value == N["p-fo-aporte"] and round(100 * r["B25"].value, 1) == N["p-fo-falla"]
            assert round(u["B25"].value, 2) == N["p-zo-a"] and u["B16"].value == N["p-zo-precio"] and round(r["B16"].value, 2) == N["p-fo-dt"]
        if nombre == "valle":                          # problema R1.6: los años sin la gran inundación
            assert round(r["B17"].value, 2) == N["r6-ec-local"]
        if nombre == "50-mil":                         # ejercicio de la sección 1.7
            assert round(r["B13"].value, 2) == N["p-xl-esp"] and r["B21"].value == N["p-xl-k"] and round(r["B22"].value, 2) == N["p-xl-aporte"]
            assert round(r["B16"].value, 2) == N["p-xl-dt"] and round(r["B18"].value, 4) == N["p-xl-rec"] and round(r["B23"].value, 2) == N["p-xl-veces"]
        if nombre == "mil":
            assert round(u["B25"].value, 2) == N["p-riq-150"]
print(f"Hoja y Python coinciden: el caso y {len(CASOS)} juegos de datos más.")

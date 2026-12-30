"""Comprueba que la hoja de cálculo del capítulo 6 (recalculada con LibreOffice) coincide con Python."""
import subprocess
import tempfile

import numpy as np
from openpyxl import load_workbook
from scipy.optimize import brentq
from scipy.stats import norm

from cap06_numeros import C, CANCELA, FONDO, G0, GANA, G_T, H, I, M, MIXTO, MORT, N, PB, PLAZO, P_T, TEMP, VIDA, VIDA20, X
from comun import recalcular
from mortalidad import RAIZ
from primas import Gastos, diferido, mixto, prueba_beneficio, temporal, valor_presente, vida_entera

cerca = lambda x, y, tol=1e-7: abs(x - y) <= tol * max(1, abs(y))
c12 = 11 / 24
d = I / (1 + I)

# ------------------------------------------------------------------ el caso, tal como se entrega la hoja
wb = recalcular("cap06_primas")
p, pe, be = wb["Prima"], wb["Perdida"], wb["Beneficio"]
assert cerca(p["B19"].value, TEMP.prestaciones()) and cerca(p["B20"].value, TEMP.renta()) and cerca(p["B21"].value, P_T) and cerca(p["B23"].value, G_T) and cerca(p["B25"].value, G_T / P_T - 1)
assert cerca(pe["B4"].value, P_T) and abs(pe["B11"].value) < 1e-6 and cerca(pe["B12"].value, TEMP.momentos(P_T)[1]) and cerca(pe["B13"].value, 1 - TEMP.vivo[-1])
pr, L = TEMP.perdida(P_T)
assert cerca(pe["F5"].value, pr[-1]) and cerca(pe["H5"].value, L[-1])
for k in range(PLAZO):
    assert cerca(pe[f"F{6 + k}"].value, pr[k]) and cerca(pe[f"H{6 + k}"].value, L[k]), k
assert cerca(be["B4"].value, G_T) and cerca(be["B14"].value, valor_presente(PB["firma"], GANA)) and cerca(be["B15"].value, valor_presente(PB["vigor"] * PB["prima"], GANA, adelantado=True))
assert cerca(be["B17"].value, FONDO[-1]) and abs(100 * be["B16"].value - N["pb-margen"]) < 0.051
for k in range(PLAZO):
    f = 5 + k
    for col, clave in (("F", "vigor"), ("G", "prima"), ("H", "gastos"), ("I", "intereses"), ("J", "siniestros"), ("K", "flujo"), ("L", "firma")):
        assert cerca(be[f"{col}{f}"].value, PB[clave][k]), (col, k)
    assert cerca(be[f"M{f}"].value, FONDO[k])
assert all(be[f"L{5 + k}"].value == 0 for k in range(PLAZO, 91))

# ------------------------------------------------------------------ otros seguros: se cambian los datos y se recalcula
PRIMA = {  # nombre: (celdas de la hoja Prima, póliza de Python, gastos, pagos al año)
    "vida": ({"B4": "Vida entera"}, VIDA, G0, 1), "vida20": ({"B4": "Vida entera", "B8": 20}, VIDA20, G0, 1), "mixto": ({"B4": "Mixto"}, MIXTO, G0, 1),
    "diferido": ({"B4": "Capital diferido"}, diferido(H, X, PLAZO, I, C), G0, 1), "mujer": ({"B5": "M"}, temporal(M, X, PLAZO, I, C), G0, 1),
    "mensual": ({"B11": 12}, TEMP, G0, 12), "vida-mensual": ({"B4": "Vida entera", "B11": 12}, VIDA, G0, 12), "mixto-trimestral": ({"B4": "Mixto", "B11": 4}, MIXTO, G0, 4),
    "vida65": ({"B4": "Vida entera", "B8": 25}, vida_entera(H, X, I, C, 25), G0, 1), "vida10": ({"B4": "Vida entera", "B8": 10}, vida_entera(H, X, I, C, 10), G0, 1),
    "unica": ({"B4": "Vida entera", "B8": 1}, vida_entera(H, X, I, C, 1), G0, 1),
    "p9": ({"B4": "Mixto", "B5": "M", "B6": 45, "B7": 15, "B9": 30000, "B13": 0.30, "B14": 0.04, "B15": 90, "B16": 25, "B17": 0}, mixto(M, 45, 15, I, 30_000), Gastos(0.26, 0.04, 90.0, 25.0, 0.0), 1),
    "p11": ({"B13": 0.80}, TEMP, Gastos(0.75, 0.05, 120.0, 30.0, 200.0), 1), "tasa3": ({"B10": 0.03}, temporal(H, X, PLAZO, 0.03, C), G0, 1),
    "pequena": ({"B9": 20000}, temporal(H, X, PLAZO, I, 20_000), G0, 1), "grande": ({"B9": 300000}, temporal(H, X, PLAZO, I, 300_000), G0, 1),
    "joven": ({"B4": "Vida entera", "B5": "M", "B6": 15, "B11": 12}, vida_entera(M, 15, I, C), G0, 12),
}
Z = norm.ppf(0.99)
PERDIDA = {  # prima con margen: con ese recargo, la celda B14 de la hoja Perdida debe ser cero
    "margen-temp": ({}, TEMP, 100), "margen-vida": ({"B4": "Vida entera"}, VIDA, 1000), "margen-mixto": ({"B4": "Mixto"}, MIXTO, 10000),
}
vp_de = lambda mort, gana, G=G_T, g=G0, cancela=None: valor_presente(prueba_beneficio(TEMP, G, g, mort, gana, cancela=cancela)["firma"], gana)
mort_eq = brentq(lambda m_: vp_de(m_, GANA), 0.5, 2.0)
margen = lambda G: vp_de(MORT, GANA, G) / valor_presente(prueba_beneficio(TEMP, G, G0, MORT, GANA)["vigor"] * G, GANA, adelantado=True)
G5 = brentq(lambda G: margen(G) - 0.05, 200, 600)
G125 = Gastos(G0.inicial_pct, G0.anual_pct, 1.25 * G0.inicial, 1.25 * G0.anual, G0.liquidacion)
BENEFICIO = {  # nombre: (celdas de la hoja Beneficio, valor presente esperado)
    "tecnica": ({"B7": 1.0, "B8": I}, 0.0), "mortalidad": ({"B7": 1.0}, vp_de(1.0, GANA)), "interes": ({"B8": I}, vp_de(MORT, I)), "gastos": ({"B9": 1.25}, vp_de(MORT, GANA, g=G125)),
    "cancelaciones": ({"B10": 0.15, "B11": 0.06}, vp_de(MORT, GANA, cancela=CANCELA)), "solo-primer-anio": ({"B10": 0.15}, vp_de(MORT, GANA, cancela=np.array([0.15] + [0.0] * 19))),
    "equilibrio": ({"B7": mort_eq}, 0.0), "margen5": ({"B5": G5 / G_T - 1}, 0.05 * valor_presente(prueba_beneficio(TEMP, G5, G0, MORT, GANA)["vigor"] * G5, GANA, adelantado=True)),
}
with tempfile.TemporaryDirectory() as tmp:
    for grupo, hoja_, casos in (("a", "Prima", PRIMA), ("b", "Prima", PERDIDA), ("c", "Beneficio", BENEFICIO)):
        for nombre, datos in casos.items():
            w = load_workbook(RAIZ / "hojas/cap06_primas.xlsx")
            for celda, valor in datos[0].items():
                w[hoja_][celda] = valor
            if grupo == "b":
                pol, n_ = datos[1], datos[2]
                w["Perdida"]["B5"] = pol.con_margen(n_, Z) / pol.pura() - 1; w["Perdida"]["B7"] = n_
            w.save(f"{tmp}/{grupo}-{nombre}.xlsx")
    archivos = [f"{tmp}/{g}-{n}.xlsx" for g, casos in (("a", PRIMA), ("b", PERDIDA), ("c", BENEFICIO)) for n in casos]
    subprocess.run(["soffice", f"-env:UserInstallation=file://{tmp}/perfil", "--headless", "--convert-to", "xlsx", "--outdir", f"{tmp}/s", *archivos], check=True, capture_output=True, timeout=300)
    abrir = lambda nombre: load_workbook(f"{tmp}/s/{nombre}.xlsx", data_only=True)
    for nombre, (_, pol, g, m) in PRIMA.items():
        w = abrir(f"a-{nombre}"); h = w["Prima"]
        c = (m - 1) / (2 * m)
        A1 = pol.liquidaciones()
        esperado = {"B19": pol.prestaciones(), "B20": pol.renta(m), "B21": pol.pura(m), "B22": pol.pura(m) / m, "B23": pol.bruta(g, m), "B24": pol.bruta(g, m) / m,
                    "B28": pol.prestaciones() / (pol.renta(m) + c * A1) / m, "B29": pol.prestaciones() / (pol.renta(m) - A1 / (2 * m)) / m}
        for celda, valor in esperado.items():
            assert cerca(h[celda].value, valor), (nombre, celda, h[celda].value, valor)
        # la hoja Perdida usa primas anuales: media cero y la misma desviación estándar que Python
        pa = pol.pura(); media, sd = pol.momentos(pa)
        assert cerca(w["Perdida"]["B4"].value, pa) and abs(w["Perdida"]["B11"].value) < 1e-6 * pa and cerca(w["Perdida"]["B12"].value, sd, 1e-6), nombre
        pr_, L_ = pol.perdida(pa)
        assert cerca(w["Perdida"]["B13"].value, pr_[L_ > 0].sum(), 1e-6), nombre
        # la hoja Beneficio, con la base técnica, da cero; con la del ejemplo, lo mismo que Python
        Ga = pol.bruta(g)
        r = prueba_beneficio(pol, Ga, g, MORT, GANA)
        assert cerca(w["Beneficio"]["B4"].value, Ga) and cerca(w["Beneficio"]["B14"].value, valor_presente(r["firma"], GANA), 1e-6), (nombre, w["Beneficio"]["B14"].value, valor_presente(r["firma"], GANA))
        print(f"{nombre:18s} pura {h['B22'].value:10.2f}   bruta {h['B24'].value:10.2f}   Python {pol.pura(m) / m:10.2f} {pol.bruta(g, m) / m:10.2f}")
    for nombre, (_, pol, n_) in PERDIDA.items():
        w = abrir(f"b-{nombre}")["Perdida"]
        assert abs(w["B14"].value) < 1e-6 * pol.pura() and cerca(w["B6"].value, pol.con_margen(n_, Z)), (nombre, w["B14"].value)
        print(f"{nombre:18s} prima con margen {w['B6'].value:10.2f}   percentil {w['B14'].value:.2e}")
    for nombre, (_, valor) in BENEFICIO.items():
        x = abrir(f"c-{nombre}")["Beneficio"]["B14"].value
        assert abs(x - valor) < 1e-6 * G_T, (nombre, x, valor)
        print(f"{nombre:18s} valor de los flujos {x:10.4f}   Python {valor:10.4f}")
# cifras impresas que salen de estas mismas cuentas
assert abs(100 * mort_eq - N["pb-mort-eq"]) < 0.51 and abs(G5 - N["pb-G5"]) < 0.51
assert abs(TEMP.bruta(G0, 12) / 12 - N["caso-Gmes"]) < 0.0051 and abs(VIDA.pura() / (1 - c12 * d) / 12 - N["m-vida-nl-mes"]) < 0.0051
print("Hoja y Python coinciden.")

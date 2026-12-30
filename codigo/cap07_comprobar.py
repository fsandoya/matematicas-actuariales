"""Comprueba que la hoja de cálculo del capítulo 7 (recalculada con LibreOffice) coincide con Python."""
import subprocess
import tempfile

import numpy as np
from openpyxl import load_workbook

from cap07_numeros import (C, DIF, F, G0, GANA, G_M, G_T, G_V, H, I, M, MIXTO, MORT, N, NF, PB0, PB1, PB2, PLAZO, P_T, T0, TEMP, VG_M, VG_T, VG_V, VIDA, VIDA20, V_M, V_T, V_V, X,
                           fuentes)
from comun import recalcular
from mortalidad import RAIZ
from primas import Gastos, mixto, prueba_beneficio, temporal, valor_presente, vida_entera

cerca = lambda x, y, tol=1e-7: abs(x - y) <= tol * max(1, abs(y))
F0 = 6


def valores(pol, t):
    """Lo que debe mostrar la hoja Poliza a los t años: prestaciones futuras, saldado, años de prorrogado y capital al final."""
    v, V_ = pol.v, pol.reservas()
    base = pol.vivo[t] * v**t
    futuras = ((pol.b * pol.desc[1:] * pol.fallece)[t:].sum() + pol.s * pol.desc[pol.n] * pol.vivo[pol.n]) / base
    costo = np.cumsum((pol.b * pol.desc[1:] * pol.fallece)[t:]) / base              # seguir asegurado 1, 2... años más
    anios = int((costo <= V_[t] + 1e-9).sum())
    final = (V_[t] - costo[-1]) / (pol.desc[pol.n] * pol.vivo[pol.n] / base) if anios == pol.n - t and anios > 0 and pol.s > 0 else 0.0
    cap = pol.b.max() if pol.b.max() > 0 else pol.s
    return futuras, (cap * V_[t] / futuras if futuras > 0 else 0.0), anios, final


def comprobar_poliza(w, pol, g, t, nombre):
    """Compara las hojas Poliza y Calculo con Python, año por año."""
    h, c = w["Poliza"], w["Calculo"]
    P, G = pol.pura(), pol.bruta(g)
    V_, VG = pol.reservas(), pol.reservas(g=g, G=G)
    futuras, saldado, anios, final = valores(pol, t)
    esperado = {"B18": P, "B19": G, "B22": futuras, "B23": futuras - V_[t], "B24": V_[t], "B26": VG[t], "B27": G * min(t, pol.m), "B29": saldado, "B30": anios, "B31": final}
    if pol.vivo[t] > 1e-5:
        esperado["B25"] = V_[t]
    for celda, valor in esperado.items():
        assert cerca(h[celda].value, valor, 1e-6), (nombre, celda, h[celda].value, valor)
    assert c["C3"].value == pol.n and c["G3"].value == pol.m, nombre
    for k in range(1, pol.n + 1):
        f = F0 + k - 1
        assert cerca(c[f"P{f}"].value, V_[k], 1e-6) and cerca(c[f"V{f}"].value, VG[k], 1e-6), (nombre, k, c[f"P{f}"].value, V_[k], c[f"V{f}"].value, VG[k])
        if pol.vivo[k] > 1e-5:                         # más allá, el fondo hacia adelante acumula el redondeo de la computadora
            assert cerca(c[f"Q{f}"].value, V_[k], 1e-6), (nombre, k)
        riesgo = pol.v * pol.q[k - 1] * (pol.b[k - 1] - V_[k]); ahorro = pol.v * V_[k] - V_[k - 1]
        assert cerca(c[f"S{f}"].value, riesgo, 1e-6) and cerca(c[f"T{f}"].value, ahorro, 1e-6) and cerca(c[f"S{f}"].value + c[f"T{f}"].value, P if k <= pol.m else 0.0, 1e-6), (nombre, k)
    assert all(abs(c[f"P{f}"].value) < 1e-9 and abs(c[f"V{f}"].value) < 1e-9 for f in range(F0 + pol.n, 97)), nombre
    print(f"{nombre:12s} t = {t:2d}   reserva {h['B24'].value:11.2f}   bruta {h['B26'].value:11.2f}   saldado {h['B29'].value:10.0f}   prorrogado {h['B30'].value:2d} años   Python {V_[t]:11.2f} {VG[t]:11.2f}")


# ------------------------------------------------------------------ el caso, tal como se entrega la hoja
wb = recalcular("cap07_reservas")
comprobar_poliza(wb, TEMP, G0, T0, "caso")
r, b = wb["Resultado"], wb["Beneficio"]
for celda, valor in {"B11": VG_T[T0], "B12": G_T, "B14": TEMP.q[T0], "B15": F["esperados"], "B16": VG_T[T0 + 1], "B17": F["riesgo"], "B20": F["interes"], "B21": F["mortalidad"], "B22": F["gastos"],
                     "B23": F["total"], "B24": F["total"]}.items():
    assert cerca(r[celda].value, valor, 1e-6), (celda, r[celda].value, valor)
assert cerca(b["B10"].value, valor_presente(PB2["firma"], GANA)) and cerca(b["B13"].value, PB2["firma"][0]) and cerca(b["B11"].value, valor_presente(PB2["vigor"] * PB2["prima"], GANA, adelantado=True))
for k in range(PLAZO):
    f = 5 + k
    assert cerca(b[f"N{f}"].value, PB2["firma"][k], 1e-6) and cerca(b[f"M{f}"].value, PB2["flujo"][k], 1e-6) and cerca(b[f"F{f}"].value, PB2["vigor"][k]), k
assert all(b[f"N{5 + k}"].value == 0 for k in range(PLAZO, 91))
# cifras impresas que salen de estas mismas celdas
assert abs(wb["Poliza"]["B24"].value - N["v10-t2"]) < 0.0051 and abs(wb["Poliza"]["B26"].value - N["vg-t-10-2"]) < 0.0051 and wb["Poliza"]["B30"].value == N["s-t-anios"]
assert abs(r["B20"].value / 1e3 - N["f-int"]) < 0.051 and abs(r["B21"].value / 1e3 - N["f-mort"]) < 0.051 and abs(r["B23"].value / 1e3 - N["f-total"]) < 0.051

# ------------------------------------------------------------------ otros seguros: se cambian los datos y se recalcula
G80 = Gastos(0.75, 0.05, 120.0, 30.0, 200.0)
POLIZA = {  # nombre: (celdas de la hoja Poliza, póliza de Python, gastos, años transcurridos)
    "vida": ({"B4": "Vida entera"}, VIDA, G0, 10), "vida20": ({"B4": "Vida entera", "B8": 20}, VIDA20, G0, 10), "vida20-25": ({"B4": "Vida entera", "B8": 20, "B21": 25}, VIDA20, G0, 25),
    "mixto": ({"B4": "Mixto"}, MIXTO, G0, 10), "mixto5": ({"B4": "Mixto", "B21": 5}, MIXTO, G0, 5), "diferido": ({"B4": "Capital diferido"}, DIF, G0, 10),
    "mujer": ({"B5": "M"}, temporal(M, X, PLAZO, I, C), G0, 10), "t15": ({"B21": 15}, TEMP, G0, 15), "t1": ({"B21": 1}, TEMP, G0, 1), "t19": ({"B21": 19}, TEMP, G0, 19),
    "p1": ({"B4": "Mixto", "B5": "M", "B6": 45, "B7": 15, "B9": 30000, "B21": 5}, mixto(M, 45, 15, I, 30_000), G0, 5),
    "tasa3": ({"B10": 0.03}, temporal(H, X, PLAZO, 0.03, C), G0, 10), "comision80": ({"B12": 0.80, "B21": 1}, TEMP, G80, 1),
    "p2": ({"B4": "Vida entera", "B9": 50000, "B21": 25}, vida_entera(H, X, I, 50_000), G0, 25), "joven": ({"B4": "Vida entera", "B5": "M", "B6": 15, "B21": 40}, vida_entera(M, 15, I, C), G0, 40),
    "vida65": ({"B4": "Vida entera", "B21": 64}, VIDA, G0, 64),
}
RESULTADO = {  # nombre: (celdas de Poliza, celdas de Resultado, póliza, reservas brutas, prima bruta, año, pólizas, fallecimientos, interés, mantenimiento)
    "cinco-fallecimientos": ({}, {"B6": 5, "B7": 0.035, "B8": 30}, TEMP, VG_T, G_T, 11, 1000, 5, 0.035, 30.0),
    "mixtos": ({"B4": "Mixto"}, {"B5": 500, "B6": 1, "B7": 0.034, "B8": 30}, MIXTO, VG_M, G_M, 11, 500, 1, 0.034, 30.0),
    "vidas": ({"B4": "Vida entera"}, {"B4": 30, "B5": 200, "B6": 2, "B7": 0.045, "B8": 28}, VIDA, VG_V, G_V, 30, 200, 2, 0.045, 28.0),
    "ultimo": ({"B4": "Mixto"}, {"B4": 20, "B5": 300, "B6": 4, "B7": 0.06, "B8": 30}, MIXTO, VG_M, G_M, 20, 300, 4, 0.06, 30.0),
}
BENEFICIO = {  # nombre: (celdas de Poliza, celdas de Beneficio, póliza, prima bruta, reservas, tasa de descuento)
    "sin": ({}, {"B6": 0}, TEMP, G_T, None, 0.05), "pura": ({}, {"B6": 1}, TEMP, G_T, V_T, 0.05), "sin-10": ({}, {"B6": 0, "B7": 0.10}, TEMP, G_T, None, 0.10),
    "pura-10": ({}, {"B6": 1, "B7": 0.10}, TEMP, G_T, V_T, 0.10), "bruta-10": ({}, {"B7": 0.10}, TEMP, G_T, VG_T, 0.10),
    "mixto-pura": ({"B4": "Mixto"}, {"B6": 1}, MIXTO, G_M, V_M, 0.05), "mixto-bruta": ({"B4": "Mixto"}, {}, MIXTO, G_M, VG_M, 0.05), "vida-bruta": ({"B4": "Vida entera"}, {"B7": 0.08}, VIDA, G_V, VG_V, 0.08),
    "tecnica": ({}, {"B4": 1.0, "B5": I}, TEMP, G_T, VG_T, 0.05),
}
with tempfile.TemporaryDirectory() as tmp:
    for grupo, casos in (("a", POLIZA), ("b", RESULTADO), ("c", BENEFICIO)):
        for nombre, datos in casos.items():
            w = load_workbook(RAIZ / "hojas/cap07_reservas.xlsx")
            for celda, valor in datos[0].items():
                w["Poliza"][celda] = valor
            if grupo != "a":
                for celda, valor in datos[1].items():
                    w["Resultado" if grupo == "b" else "Beneficio"][celda] = valor
            w.save(f"{tmp}/{grupo}-{nombre}.xlsx")
    archivos = [f"{tmp}/{g}-{n}.xlsx" for g, casos in (("a", POLIZA), ("b", RESULTADO), ("c", BENEFICIO)) for n in casos]
    subprocess.run(["soffice", f"-env:UserInstallation=file://{tmp}/perfil", "--headless", "--convert-to", "xlsx", "--outdir", f"{tmp}/s", *archivos], check=True, capture_output=True, timeout=400)
    abrir = lambda nombre: load_workbook(f"{tmp}/s/{nombre}.xlsx", data_only=True)
    for nombre, (_, pol, g, t) in POLIZA.items():
        w = abrir(f"a-{nombre}")
        errores = [f"{ws.title}!{c.coordinate}" for ws in w for fila in ws.iter_rows() for c in fila if isinstance(c.value, str) and c.value.startswith("#")]
        assert not errores, (nombre, errores[:5])
        comprobar_poliza(w, pol, g, t, nombre)
    for nombre, (_, _, pol, VG, G, anio, n_pol, fallecimientos, i_real, mant) in RESULTADO.items():
        x = abrir(f"b-{nombre}")["Resultado"]
        f_ = fuentes(pol, VG, G, anio - 1, n_pol, fallecimientos, i_real, mant)
        for celda, clave in (("B20", "interes"), ("B21", "mortalidad"), ("B22", "gastos"), ("B23", "total"), ("B24", "total")):
            assert cerca(x[celda].value, f_[clave], 1e-6), (nombre, celda, x[celda].value, f_[clave])
        print(f"{nombre:14s} interés {x['B20'].value:12.2f}   mortalidad {x['B21'].value:12.2f}   gastos {x['B22'].value:10.2f}   total {x['B23'].value:12.2f}   Python {f_['total']:12.2f}")
    for nombre, (_, celdas, pol, G, reservas, tasa) in BENEFICIO.items():
        x = abrir(f"c-{nombre}")["Beneficio"]
        mort, gana = celdas.get("B4", MORT), celdas.get("B5", GANA)
        pb = prueba_beneficio(pol, G, G0, mort, gana, reservas)
        valor = valor_presente(pb["firma"], tasa)
        assert abs(x["B10"].value - valor) < 1e-6 * G and cerca(x["B13"].value, pb["firma"][0], 1e-6), (nombre, x["B10"].value, valor)
        for k in range(pol.n):
            assert abs(x[f"N{5 + k}"].value - pb["firma"][k]) < 1e-6 * G, (nombre, k, x[f"N{5 + k}"].value, pb["firma"][k])
        print(f"{nombre:14s} valor de los resultados {x['B10'].value:11.4f}   primer año {x['B13'].value:10.4f}   Python {valor:11.4f}")
# cifras impresas que salen de estas mismas cuentas
assert abs(valor_presente(PB1["firma"], 0.10) - N["pb-vp10-pura"]) < 0.51 and abs(valor_presente(PB0["firma"], 0.10) - N["pb-vp10-sin"]) < 0.51
print("Hoja y Python coinciden.")

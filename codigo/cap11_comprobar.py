"""Comprueba que la hoja de cálculo del capítulo 11 (recalculada con LibreOffice) coincide con Python."""
import math
import subprocess
import tempfile

import numpy as np
from openpyxl import load_workbook

from cap11_numeros import H, M, N
from comun import recalcular
from mortalidad import RAIZ
from primas import Gastos, temporal, valor_presente
from valoracion import Medicion, agregar, margen_riesgo, mejor_estimacion, renta_vitalicia

cerca = lambda x, y, tol=1e-7: abs(x - y) <= tol * max(1, abs(y))
TABLA = {"H": H, "M": M}
F0, FILAS = 6, 90
BASE = {"Contrato": {"B4": "H", "B5": 40, "B6": 20, "B7": 80000, "B8": 0.04, "B9": 0.0, "B11": 0.50, "B12": 0.05, "B13": 120, "B14": 30, "B15": 200, "B17": 0.90, "B18": 0.05, "B19": 0.10, "B29": 1},
        "Capital": {"B4": 10000, "B5": 1000, "B6": "M", "B7": 65, "B8": None, "B9": 62e6, "B10": 5, "B12": 0.15, "B13": 0.20, "B14": 0.01, "B15": -0.25, "B16": 0.25, "B17": 0.0475, "B18": 0.96, "B19": 0.5},
        "Experiencia": {"B4": "H", "B5": 0.90, "B6": 1.96, "B7": 0.05, "filas": [(40, 10000, 15), (41, 9985, 18), (42, 9967, 15), (43, 9952, 17), (44, 9935, 19)]}}
BASE["Capital"]["B8"] = load_workbook(RAIZ / "hojas/cap11_practica.xlsx")["Capital"]["B8"].value      # la pensión, con todos sus decimales


def comprobar(w, datos, nombre):
    """Compara todas las hojas con Python para los datos indicados."""
    d = {hoja: {**BASE[hoja], **datos.get(hoja, {})} for hoja in BASE}
    c, k, e = d["Contrato"], d["Capital"], d["Experiencia"]
    # ---------------------------------------------------------------- Contrato y Medicion
    n = min(c["B6"], 106 - c["B5"])
    pol = temporal(TABLA[c["B4"]], c["B5"], n, c["B8"], c["B7"])
    g = Gastos(c["B11"] - c["B12"], c["B12"], c["B13"], c["B14"], c["B15"])
    tarifa = pol.bruta(g)
    G, mort, tasa, t = tarifa * (1 - c["B9"]), c["B17"], c["B18"], c["B29"]
    med = Medicion(pol, G, g, mort, c["B19"], tasa)
    h, m = w["Contrato"], w["Medicion"]
    esperado = {"B21": tarifa, "B22": G, "B23": med.ME[0], "B24": med.AR[0], "B25": med.ME[0] + med.AR[0], "B26": med.MSC[0], "B27": med.perdida, "B30": med.ME[t], "B31": med.AR[t],
                "B32": med.MSC[t], "B33": med.pasivo[t], "B34": med.resultado[t], "B35": -med.ME[0]}
    for celda, valor in esperado.items():
        assert abs(h[celda].value - valor) < 1e-6 * max(1, abs(G)), (nombre, "Contrato", celda, h[celda].value, valor)
    assert m["C3"].value == n, (nombre, "plazo")
    for a in range(1, FILAS + 1):
        f = F0 + a - 1
        fila = [m[f"{col}{f}"].value for col in "MNRST"]
        py = [med.ME[a], med.AR[a], med.MSC[a], med.pasivo[a], med.resultado[a]] if a <= n else [0.0] * 5
        assert all(abs(x - y) < 1e-6 * max(1, abs(G)) for x, y in zip(fila, py)), (nombre, "Medicion", a, fila, py)
        if a <= n:
            assert cerca(m[f"G{f}"].value, med.vigor[a - 1]) and cerca(m[f"Q{f}"].value, med.liberado[a], 1e-6), (nombre, "Medicion", a)
    assert abs(valor_presente(med.resultado[1:], tasa) - med.perdida + med.ME[0]) < 1e-6 * max(1, abs(G)), nombre
    # ---------------------------------------------------------------- Capital y Proyeccion
    nt, nr, tabla_r, xr, pen, activos, plazo = k["B4"], k["B5"], TABLA[k["B6"]], k["B7"], k["B8"], k["B9"], k["B10"]
    ch_m, ch_l, ch_i, c_ml, c_mv, coc, factor, suelo = (k[f"B{f}"] for f in range(12, 20))
    B = mejor_estimacion(pol, G, g, mort, tasa)
    R0 = renta_vitalicia(tabla_r, xr, pen, 1.0, tasa)
    me_t, me_r = nt * B[0], nr * R0[0]
    Bm = mejor_estimacion(pol, G, g, mort * (1 + ch_m), tasa)
    Rl = renta_vitalicia(tabla_r, xr, pen, 1 - ch_l, tasa)
    vida_m = [[1.0, c_ml], [c_ml, 1.0]]
    cs_mort, cs_long = nt * (Bm[0] - B[0]), nr * (Rl[0] - R0[0])
    cs_vida = agregar([cs_mort, cs_long], vida_m)

    def perdida(cambio):
        t2 = tasa + cambio
        nueva = nt * mejor_estimacion(pol, G, g, mort, t2)[0] + nr * renta_vitalicia(tabla_r, xr, pen, 1.0, t2)[0]
        return nueva - me_t - me_r - activos * (((1 + tasa) / (1 + t2)) ** plazo - 1)

    baja, sube = perdida(-ch_i), perdida(ch_i)
    cs_int = max(baja, sube, 0.0)
    cs = agregar([cs_int, cs_vida], [[1.0, c_mv], [c_mv, 1.0]])
    vig_r = np.array([tabla_r.tpx(j, xr) for j in range(tabla_r.omega - xr + 1)])
    años = max(n + 1, len(vig_r))
    mort_t = np.array([nt * med.vigor[j] * (Bm[j] - B[j]) if j <= n else 0.0 for j in range(años)])
    long_t = np.array([nr * vig_r[j] * (Rl[j] - R0[j]) if j < len(vig_r) else 0.0 for j in range(años)])
    vida_t = np.array([agregar([a, b], vida_m) for a, b in zip(mort_t, long_t)])
    mr = margen_riesgo(vida_t, tasa, coc, factor, suelo)
    fp = activos - me_t - me_r - mr
    x, p = w["Capital"], w["Proyeccion"]
    esperado = {"B21": me_t, "B22": me_r, "B23": me_t + me_r, "B25": cs_mort, "B26": cs_long, "B27": cs_vida, "B28": baja, "B29": sube, "B30": cs_int, "B31": cs, "B33": mr, "B34": me_t + me_r + mr,
                "B35": fp, "B36": fp / cs}
    escala = max(1.0, abs(me_r), abs(me_t), activos)
    for celda, valor in esperado.items():
        tol = 1e-9 * escala if celda != "B36" else 1e-7
        assert abs(x[celda].value - valor) < tol, (nombre, "Capital", celda, x[celda].value, valor)
    for j in range(años):
        f = F0 + j
        assert abs(p[f"G{f}"].value - mort_t[j]) < 1e-9 * escala and abs(p[f"O{f}"].value - long_t[j]) < 1e-9 * escala and abs(p[f"P{f}"].value - vida_t[j]) < 1e-9 * escala, (nombre, "Proyeccion", j)
    assert all(abs(p[f"P{F0 + j}"].value) < 1e-9 * escala for j in range(años, FILAS + 1)), (nombre, "Proyeccion: después del último año")
    # ---------------------------------------------------------------- Experiencia
    tabla_e = TABLA[e["B4"]]
    esp = sum(exp * tabla_e.q(edad) for edad, exp, _ in e["filas"])
    ocu = sum(o for _, _, o in e["filas"])
    R_ = ocu / esp
    fac = math.exp(e["B6"] / math.sqrt(ocu))
    plena = (e["B6"] / e["B7"]) ** 2
    Z = min(1.0, math.sqrt(ocu / plena))
    y = w["Experiencia"]
    for celda, valor in {"B22": esp, "B23": ocu, "B24": R_, "B25": e["B5"] * esp, "B26": R_ / fac, "B27": R_ * fac, "B28": plena, "B29": Z, "B30": Z * R_ + (1 - Z) * e["B5"]}.items():
        assert cerca(y[celda].value, valor), (nombre, "Experiencia", celda, y[celda].value, valor)
    print(f"{nombre:12s} MSC {h['B26'].value:9.2f}  pérdida {h['B27'].value:8.2f}  pasivo en t {h['B33'].value:10.2f}  capital {x['B31'].value / 1e6:8.4f}  margen {x['B33'].value / 1e6:7.4f}  "
          f"ratio {100 * x['B36'].value:7.2f} %  R {y['B24'].value:.4f}  nueva {y['B30'].value:.4f}")
    return h, x, y


# ------------------------------------------------------------------ el caso, tal como se entrega la hoja
wb = recalcular("cap11_practica")
h, x, y = comprobar(wb, {}, "caso")
# cifras impresas que salen de estas mismas celdas
for celda, clave, dec in (("B22", "G", 2), ("B24", "ar0-2", 2), ("B26", "msc0-2", 2), ("B32", "msc1-2", 2), ("B34", "res-1", 2)):
    assert abs(h[celda].value - N[clave]) < 0.5 * 10**-dec + 1e-9, (celda, clave)
assert abs(-h["B23"].value - N["me0-2"]) < 0.0051 and abs(-h["B33"].value - N["caso-pasivo-2"]) < 0.0051 and h["B27"].value == 0
for celda, clave in (("B22", "me-r"), ("B23", "me-total"), ("B25", "cs-mort"), ("B26", "cs-long"), ("B27", "cs-vida"), ("B28", "cs-int"), ("B30", "cs-int"), ("B31", "cs"), ("B33", "mr"), ("B34", "prov"),
                     ("B35", "fp")):
    assert abs(x[celda].value / 1e6 - N[clave]) < 0.0051, (celda, clave, x[celda].value, N[clave])
assert abs(-x["B21"].value / 1e6 - N["me-t"]) < 0.0051 and abs(-x["B29"].value / 1e6 - N["int-sube"]) < 0.0051 and abs(100 * x["B36"].value - N["ratio"]) < 0.51
for celda, clave, dec in (("B22", "exp-esp", 1), ("B24", "exp-R", 3), ("B25", "exp-esp-hip", 1), ("B26", "exp-lo", 2), ("B27", "exp-hi", 2), ("B28", "exp-plena", 0), ("B29", "exp-Z", 3), ("B30", "exp-nueva", 3)):
    assert abs(y[celda].value - N[clave]) < 0.5 * 10**-dec + 1e-9, (celda, clave, y[celda].value, N[clave])

# ------------------------------------------------------------------ otros datos: se cambian las celdas y se recalcula
CASOS = {
    "descuento5": {"Contrato": {"B9": 0.05}}, "descuento10": {"Contrato": {"B9": 0.10, "B29": 20}}, "margen20": {"Contrato": {"B19": 0.20}},
    "tabla-4": {"Contrato": {"B17": 1.0, "B18": 0.04, "B29": 7}}, "tasa6": {"Contrato": {"B18": 0.06, "B29": 10}}, "nueva874": {"Contrato": {"B17": N["r7-nueva"], "B29": 3}},
    "mujer35": {"Contrato": {"B4": "M", "B5": 35, "B6": 30, "B7": 50000, "B29": 15}, "Capital": {"B4": 5000}},
    "hombre60": {"Contrato": {"B5": 60, "B6": 25, "B17": 1.10, "B29": 20, "B11": 0.80, "B13": 200}},
    "anciano": {"Contrato": {"B5": 80, "B6": 30, "B7": 10000, "B29": 26}},
    "bonos9": {"Capital": {"B10": 9}}, "bonos11": {"Capital": {"B10": 11}}, "rentas433": {"Capital": {"B5": 433}}, "rentas2000": {"Capital": {"B5": 2000, "B9": 120e6}},
    "choques-ics": {"Capital": {"B12": 0.125, "B13": 0.175}}, "regla-antes": {"Capital": {"B17": 0.06, "B18": 1.0, "B19": 0.0}},
    "hombres70": {"Capital": {"B6": "H", "B7": 70, "B8": 6000, "B14": 0.005, "B15": 0.0, "B16": 0.5, "B9": 70e6}},
    "sin-rentas": {"Capital": {"B5": 0, "B9": 3e6}},
    "dividendo": {"Capital": {"B9": 62e6 - 1e6 * N["x42-div"]}}, "dividendo-exacto": {"Capital": {"B9": 62e6 - 1e6 * N["x42-div-ex"]}},
    "mujeres50": {"Experiencia": {"B4": "M", "B5": 0.95, "B7": 0.03, "filas": [(50 + j, 20000 - 40 * j, 28 + j) for j in range(10)]}},
    "grande": {"Experiencia": {"B5": 1.0, "B6": 1.645, "filas": [(45 + j, 150000, 300 + 20 * j) for j in range(6)]}},
}
with tempfile.TemporaryDirectory() as tmp:
    for nombre, datos in CASOS.items():
        w = load_workbook(RAIZ / "hojas/cap11_practica.xlsx")
        for hoja, celdas in datos.items():
            for celda, valor in celdas.items():
                if celda == "filas":
                    for j in range(10):
                        edad, exp, ocu = valor[j] if j < len(valor) else (None, None, None)
                        w[hoja][f"B{10 + j}"], w[hoja][f"C{10 + j}"], w[hoja][f"F{10 + j}"] = edad, exp, ocu
                else:
                    w[hoja][celda] = valor
        w.save(f"{tmp}/{nombre}.xlsx")
    subprocess.run(["soffice", f"-env:UserInstallation=file://{tmp}/perfil", "--headless", "--convert-to", "xlsx", "--outdir", f"{tmp}/s", *[f"{tmp}/{n}.xlsx" for n in CASOS]],
                   check=True, capture_output=True, timeout=400)
    for nombre, datos in CASOS.items():
        w = load_workbook(f"{tmp}/s/{nombre}.xlsx", data_only=True)
        errores = [f"{ws.title}!{c.coordinate}" for ws in w for fila in ws.iter_rows() for c in fila if isinstance(c.value, str) and c.value.startswith("#")]
        assert not errores, (nombre, errores[:5])
        h, x, y = comprobar(w, datos, nombre)
        # cifras impresas que salen de estos mismos datos
        if nombre == "descuento5":
            assert abs(h["B27"].value - N["r2-fc"]) < 0.0051 and abs(h["B34"].value - N["r2-res-1"]) < 0.0051 and h["B26"].value == 0
        if nombre == "descuento10":
            assert abs(h["B27"].value - N["x33-fc"]) < 0.51 and abs(h["B22"].value - N["x33-G"]) < 0.0051
        if nombre == "nueva874":
            assert abs(h["B26"].value - N["r7-msc"]) < 0.0051
        if nombre == "margen20":
            assert abs(h["B24"].value - N["xl-ar20"]) < 0.0051 and abs(h["B27"].value - N["xl-fc20"]) < 0.0051 and abs(h["B34"].value - N["xl-res1-20"]) < 0.0051
        if nombre == "bonos9":
            assert abs(x["B31"].value / 1e6 - N["r6-cs-9"]) < 0.0051 and abs(100 * x["B36"].value - N["xl-ratio-9"]) < 0.51
        if nombre == "bonos11":
            assert abs(x["B29"].value / 1e6 - N["r6-sube-11"]) < 0.0051 and abs(x["B31"].value / 1e6 - N["r6-cs-11"]) < 0.0051
        if nombre == "rentas433":
            assert abs(x["B27"].value / 1e6 - N["r5-min"]) < 0.0051
        if nombre == "rentas2000":
            assert abs(x["B27"].value / 1e6 - N["r5-2000"]) < 0.0051
        if nombre == "dividendo":
            assert round(100 * x["B36"].value) == N["x42-ratio"]
        if nombre == "dividendo-exacto":
            assert abs(100 * x["B36"].value - 130) < 0.2
        if nombre == "choques-ics":
            assert abs(x["B25"].value / 1e6 - N["x64-mort-ex"]) < 0.0051 and abs(x["B26"].value / 1e6 - N["x64-long-ex"]) < 0.0051 and abs(x["B27"].value / 1e6 - N["x64-vida-ex"]) < 0.0051
        if nombre == "sin-rentas":
            assert abs(x["B33"].value / 1e6 - N["r4-mr-m"]) < 0.0051
        if nombre == "regla-antes":
            assert abs(x["B33"].value / 1e6 - N["mr-ant"]) < 0.0051
print("Hoja y Python coinciden.")

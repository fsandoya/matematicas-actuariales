"""Comprueba que la hoja de cálculo del capítulo 13 (recalculada con LibreOffice) coincide con Python."""
import math
import subprocess
import tempfile
from decimal import ROUND_HALF_UP, Decimal

import numpy as np
from openpyxl import load_workbook

import generales as G
from cap13_datos import leer_cartera, leer_flotas, leer_triangulo
from cap13_numeros import N
from comun import recalcular
from mortalidad import RAIZ

N25, N26, CUANTIAS = leer_cartera()
AÑOS, PRIMAS, PAGOS, CONOCIDO = leer_triangulo()
_, COSTO_F, _, _ = leer_flotas()
ACUM = PAGOS.cumsum(axis=1)
T = len(AÑOS)
ESC, COLS, F0 = 1_000, 40, 7
U, ZN = (x[:ESC] for x in G.simular_flota(100 * 0.15185, 964.93, 1.0101, 20_000)[:2])
red = lambda x, d: float(Decimal(repr(float(x))).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP))      # como REDONDEAR de Excel
cerca = lambda x, y, tol=1e-9: abs(x - y) <= tol * max(1, abs(y))
BASE = {"Tarifa": {"B4": 20_000, "B5": 3_037, "B6": 4_852_262, "B7": 0.07, "B8": 30, "B9": 0.20, "B10": 0.05, "B11": 380},
        "Severidad": {"B15": 500, "B16": 10_000},
        "Cartera": {"B4": 2_000, "B5": 0.15185, "B6": 964.93, "B7": 1.0101, "B8": 1.2991, "B9": 0.10, "B10": 5_000, "B11": 0.25},
        "Simulacion": {"B4": 100, "B5": 0.15185, "B6": 964.93, "B7": 1.0101, "B8": 38_612},
        "Triangulo": {"B14": 0.65, "B15": 0.04}, "Credibilidad": {"B25": 0.15185, "B26": 1.2991, "B27": 1, "B28": 1},
        "n25": N25, "n26": N26, "cuantias": CUANTIAS, "primas": PRIMAS, "acum": ACUM, "flotas": COSTO_F}


def momentos_lognormal(med, sig):
    return red(G.logn_media(med, sig), 2), red(G.logn_dt(med, sig), 2)


def esperado(g):
    """Lo que debe dar cada hoja con los datos de un caso: las mismas cuentas, hechas con el módulo generales."""
    e = {}
    # ------------------------------------------------------------- Tarifa
    expo, sin, costo, rec, fijos, var, util, cobrada = (g["Tarifa"][f"B{f}"] for f in range(4, 12))
    pura = red(costo / expo, 2)
    riesgo = red(pura * (1 + rec), 2)
    bruta = red((riesgo + fijos) / (1 - var - util), 2)
    primas, gastos = cobrada * expo, var * cobrada * expo + fijos * expo
    partes = [pura, riesgo - pura, fijos, var * bruta, util * bruta]
    e["Tarifa"] = {"B14": sin / expo, "B15": red(costo / sin, 2), "B16": pura, "B17": riesgo, "B18": bruta, "B28": primas, "B29": gastos, "B30": costo / primas,
                   "B31": gastos / primas, "B32": red(costo / primas, 3) + red(gastos / primas, 3), "B33": primas - costo - gastos,
                   **{f"B{21 + i}": v for i, v in enumerate(partes)}, **{f"C{21 + i}": v / bruta for i, v in enumerate(partes)}}
    # --------------------------------------------------------- Frecuencia
    n = g["n26"]
    pol, frec = len(n), n.sum() / len(n)
    varianza = red(n.var(ddof=1), 5)
    r = red(G.forma_por_momentos(frec, varianza), 4)
    obs = [int((n == k).sum()) for k in range(3)] + [int((n >= 3).sum())]
    pp, pb = G.reparto(lambda k: G.poisson(k, frec), 3, 1), G.reparto(lambda k: G.binomial_negativa(k, frec, r), 3, 1)
    e["Frecuencia"] = {"B4": pol, "B5": n.sum(), "B6": frec, "B7": varianza, "B8": r, "G15": G.distancia(obs, pol * pp), "H15": G.distancia(obs, pol * pb),
                       "B17": (obs[2] + obs[3]) / pol, "C17": pp[2] + pp[3], "E17": pb[2] + pb[3]}
    for k in range(4):
        e["Frecuencia"].update({f"B{11 + k}": obs[k], f"C{11 + k}": pp[k], f"D{11 + k}": pol * pp[k], f"E{11 + k}": pb[k], f"F{11 + k}": pol * pb[k]})
    # ---------------------------------------------------------- Severidad
    h, (ded, lim) = g["cuantias"], (g["Severidad"][c] for c in ("B15", "B16"))
    sev = red(h.sum() / len(h), 2)
    lm = red(np.log(h).mean(), 5)
    med, sig = red(math.exp(lm), 2), red(np.log(h).std(ddof=1), 4)
    media, dtm = momentos_lognormal(med, sig)
    ld, ll = red(G.limitada(h, ded), 2), red(G.limitada(h, lim), 2)
    md, ml = red(G.logn_limitada(ded, med, sig), 2), red(G.logn_limitada(lim, med, sig), 2)
    e["Severidad"] = {"B4": len(h), "B5": h.sum(), "B6": sev, "B7": h.std(ddof=1), "B8": float(np.median(h)), "B9": lm, "B10": med, "B11": sig, "B12": media, "B13": dtm,
                      "B19": (h > ded).mean(), "C19": G.logn_supera(ded, med, sig), "B20": ld, "C20": md, "B21": sev - ld, "C21": media - md, "B22": ld / sev, "C22": md / media,
                      "B23": (h > lim).mean(), "C23": G.logn_supera(lim, med, sig), "B24": ll, "C24": ml, "B25": sev - ll, "C25": media - ml, "B26": (sev - ll) / sev,
                      "C26": (media - ml) / media, "B27": ll - ld, "C27": ml - md, "B29": red(frec * (sev - ld), 2), "B30": red(frec * (ll - ld), 2)}
    # ------------------------------------------------------------ Cartera
    pol, frec, med, sig, r, comun, ret, recreas = (g["Cartera"][f"B{f}"] for f in range(4, 12))
    eq = pol * frec
    media, dt = momentos_lognormal(med, sig)
    ez, vz = G.momentos_total(eq, eq, media, dt**2)
    l1, l2 = red(G.logn_limitada(ret, med, sig), 2), red(G.logn_limitada2(ret, med, sig), 0)
    rez, rdz = red(eq * l1, 0), red(math.sqrt(eq * l2), 0)
    ced = red(eq * (media - l1), 0)
    e["Cartera"] = {"B14": eq, "B15": media, "B16": dt, "B17": red(ez, 0), "B18": red(math.sqrt(vz), 0), "B19": math.sqrt(vz) / ez, "B20": 2.326 * red(math.sqrt(vz) / ez, 4),
                    "B21": red(ez, 0) + 2.576 * red(math.sqrt(vz), 0), "B22": 2.576 * red(math.sqrt(vz), 0),
                    "B23": math.sqrt(G.momentos_total(eq, pol * (frec + frec**2 / r), media, dt**2)[1]) / ez, "B24": math.sqrt(red(math.sqrt(vz) / ez, 4) ** 2 + comun**2),
                    "B27": G.logn_supera(ret, med, sig), "B28": eq * G.logn_supera(ret, med, sig), "B29": l1, "B30": l2, "B31": math.sqrt(l2 - l1**2), "B32": rez, "B33": rdz,
                    "B34": rdz / rez, "B35": ced, "B36": red(ced * (1 + recreas), 0), "B37": rez + 2.576 * rdz, "B38": 2.576 * rdz}
    # --------------------------------------------------------- Simulacion
    veh, frec, med, sig, prima = (g["Simulacion"][f"B{f}"] for f in range(4, 9))
    eq = veh * frec
    num = np.array([min(G.inversa_poisson(u, eq), COLS) for u in U])
    total = np.array([med * np.exp(sig * ZN[i, :k]).sum() for i, k in enumerate(num)])
    media, dt = momentos_lognormal(med, sig)
    e["Simulacion"] = {"B11": eq, "B12": total.mean(), "B13": total.std(ddof=1), "B14": np.percentile(total, 95), "B15": np.percentile(total, 99), "B16": (total > prima).mean(),
                       "B19": media, "B20": dt, "B21": red(eq * media, 0), "B22": red(math.sqrt(eq * (media**2 + dt**2)), 0), "num": num, "total": total,
                       "F": np.cumsum([G.poisson(k, eq) for k in range(COLS + 1)])}
    # ---------------------------------------------------------- Triangulo
    acum, primas, (sini, tasa) = g["acum"].astype(float), g["primas"], (g["Triangulo"][c] for c in ("B14", "B15"))
    fd = [red(x, 4) for x in G.factores_desarrollo(acum, CONOCIDO)]
    fa = [red(math.prod(fd[j:]), 4) for j in range(T - 1)] + [1.0]
    tri = {}
    for j in range(T - 1):
        tri[f"{'CDEFG'[j]}12"], tri[f"{'CDEFG'[j]}13"] = fd[j], fa[j]
    tot = np.zeros(5)
    proy = acum.copy()
    for i in range(T):
        j = T - 1 - i
        pagado, final, apriori = acum[i, j], red(acum[i, j] * fa[j], 0), primas[i] * sini
        fila = [pagado, final, final - pagado, apriori, red(apriori * (1 - 1 / fa[j]), 0)]
        tot += fila
        tri.update({f"B{18 + i}": pagado, f"C{18 + i}": fa[j], f"D{18 + i}": final, f"E{18 + i}": fila[2], f"F{18 + i}": apriori, f"G{18 + i}": fila[4]})
        for k in range(j + 1, T):
            proy[i, k] = proy[i, k - 1] * fd[k - 1]
            tri[f"{'CDEFGH'[k]}{27 + i}"] = proy[i, k]
    tri.update(dict(zip(("B24", "D24", "E24", "F24", "G24"), tot)))
    inc = np.diff(proy, axis=1)
    flujos = [red(sum(inc[i, j - 1] for i in range(T) for j in range(1, T) if i + j == T - 1 + k), 0) for k in range(1, T)]
    tri.update({f"B{34 + k}": v for k, v in enumerate(flujos, 1)})
    tri.update({"B40": sum(flujos), "D40": sum(v * (1 + tasa) ** -(k - 0.5) for k, v in enumerate(flujos, 1)), "B41": sum((k - 0.5) * v for k, v in enumerate(flujos, 1)) / sum(flujos)})
    e["Triangulo"] = tri
    # ------------------------------------------------------- Credibilidad
    x = g["flotas"].astype(float)
    años = x.shape[1]
    medias, varianzas = x.mean(axis=1), x.var(axis=1, ddof=1)
    total, dentro, vm = red(medias.mean(), 1), red(varianzas.mean(), 1), red(medias.var(ddof=1), 1)
    dn = red(dentro / años, 1)
    entre = red(vm - dn, 1)
    razon = red(dentro / entre, 3)
    zeta = red(años / (años + razon), 4)
    cre = {"B15": total, "B16": dentro, "B17": vm, "B18": dn, "B19": entre, "B20": razon, "B21": zeta}
    for i in range(len(x)):
        cre.update({f"G{5 + i}": medias[i], f"H{5 + i}": varianzas[i], f"I{5 + i}": red(zeta * medias[i] + (1 - zeta) * total, 1)})
    frec, r, t, k = (g["Credibilidad"][f"B{f}"] for f in range(25, 29))
    kc = red(r / frec, 3)
    z = G.credibilidad_conductor(1, kc, t)                 # años / (años + razón)
    nueva = red(z * k / t + (1 - z) * frec, 4)
    cre.update({"B30": kc, "B31": z, "B32": nueva, "B33": nueva / frec - 1})
    a, b = g["n25"], g["n26"]
    f25 = a.sum() / len(a)
    v25 = red(a.var(ddof=1), 5)
    r25 = red(G.forma_por_momentos(f25, v25), 4)
    k25 = red(r25 / f25, 3)
    z25 = red(1 / (1 + k25), 4)
    cre.update({"B37": f25, "B38": v25, "B39": r25, "B40": k25, "B41": z25})
    for f, s in ((44, a == 0), (45, a == 1), (46, a >= 2)):
        propios = red(a[s].sum() / s.sum(), 3)
        cre.update({f"B{f}": s.sum(), f"C{f}": b[s].sum(), f"D{f}": red(b[s].sum() / s.sum(), 4), f"E{f}": propios, f"F{f}": red(z25 * propios + (1 - z25) * f25, 4)})
    e["Credibilidad"] = cre
    return e


def comprobar(w, cfg, nombre):
    """Compara todas las hojas con Python para los datos de un caso."""
    g = {k: ({**v, **cfg.get(k, {})} if isinstance(v, dict) else cfg.get(k, v)) for k, v in BASE.items()}
    e = esperado(g)
    sim = e["Simulacion"]
    num, total, acumulada = sim.pop("num"), sim.pop("total"), sim.pop("F")
    for hoja, celdas in e.items():
        for celda, valor in celdas.items():
            leido = w[hoja][celda].value
            assert leido is not None and cerca(leido, valor), (nombre, hoja, celda, leido, valor)
    s = w["Simulacion"]
    assert [s[f"I{f}"].value for f in range(F0, F0 + ESC)] == list(num), (nombre, "Simulacion: número de siniestros")
    assert np.allclose([s[f"J{f}"].value for f in range(F0, F0 + ESC)], total, rtol=1e-9, atol=1e-6), (nombre, "Simulacion: costo total")
    assert np.allclose([s[f"E{7 + k}"].value for k in range(COLS + 1)], acumulada, rtol=0, atol=1e-12), (nombre, "Simulacion: tabla de Poisson")
    c, t, b = w["Cartera"], w["Triangulo"], w["Credibilidad"]
    print(f"{nombre:12s} prima bruta {w['Tarifa']['B18'].value:8.2f}   cartera: costo {c['B17'].value:10,.0f}  percentil 99.5 % {c['B21'].value:10,.0f}   "
          f"flota: percentil 99 % {s['B15'].value:7,.0f}   reservas {t['E24'].value:6,.0f} y {t['G24'].value:6,.0f}   credibilidad {b['B21'].value:.4f}")
    return e


# ------------------------------------------------------------------ el caso del libro, tal como se entrega la hoja
wb = recalcular("cap13_generales")
leidos = np.array([[c.value for c in f] for f in wb["Sorteos"].iter_rows(min_row=F0, max_row=F0 + ESC - 1, min_col=2, max_col=2 + COLS)])
assert np.abs(leidos[:, 0] - U).max() < 1e-15 and np.abs(leidos[:, 1:] - ZN).max() < 1e-13            # los números de la hoja son los del programa
assert [c.value for c in wb["Sorteos"][5][2:2 + COLS]] == list(range(1, COLS + 1))
p = wb["Polizas"]
assert [p[f"B{f}"].value for f in range(6, 6 + len(N25))] == list(N25) and [p[f"C{f}"].value for f in range(6, 6 + len(N26))] == list(N26)
assert [wb["Siniestros"][f"C{f}"].value for f in range(6, 6 + len(CUANTIAS))] == list(CUANTIAS)
comprobar(wb, {}, "caso")
pct = lambda celda, dec: round(100 * celda.value, dec)
impresos = lambda hoja, pares: [(k, hoja[c].value) for c, k in pares.items() if not cerca(hoja[c].value, N[k], 1e-12)]
t, f, s, c, m, tr, cr = (wb[h] for h in ("Tarifa", "Frecuencia", "Severidad", "Cartera", "Simulacion", "Triangulo", "Credibilidad"))
# los datos escritos en las hojas Tarifa, Cartera, Simulacion y Credibilidad son los que estiman Frecuencia y Severidad
assert (t["B4"].value, t["B5"].value, t["B6"].value) == (f["B4"].value, f["B5"].value, s["B5"].value)
assert all((h["B5"].value, h["B6"].value, h["B7"].value) == (f["B6"].value, s["B10"].value, s["B11"].value) for h in (c, m))
assert (c["B8"].value, cr["B25"].value, cr["B26"].value) == (f["B8"].value, f["B6"].value, f["B8"].value) and m["B8"].value == N["flota-prima"]
# cifras impresas que salen de estas mismas celdas
assert not impresos(t, {"B14": "frec", "B15": "sev", "B16": "pura", "B17": "riesgo", "B18": "bruta", "B28": "primas26", "B29": "gastos26", "B33": "result26"})
assert [round(t[f"B{k}"].value, 2) for k in (22, 24, 25)] == [N["b-rec"], N["b-var"], N["b-util"]] and pct(t["C21"], 1) == N["sin-esp-pct"]
assert (pct(t["B30"], 1), pct(t["B31"], 1), pct(t["B32"], 1)) == (N["sini26-pct"], N["gast26-pct"], N["comb26-pct"])
assert not impresos(f, {"B4": "pol", "B5": "sin", "B6": "frec", "B7": "var", "B8": "r", "B11": "obs-0", "B12": "obs-1", "B13": "obs-2", "B14": "obs-3"})
for k in range(4):
    assert round(f[f"D{11 + k}"].value, 1) == N[f"pois-{k}"] and round(f[f"F{11 + k}"].value, 1) == N[f"bneg-{k}"]
assert round(f["G15"].value, 1) == N["ji-pois"] and round(f["H15"].value, 2) == N["ji-bneg"]
assert [round(f[x].value, 5) for x in ("C11", "C12", "E11", "E12")] == [N["p0-pois"], N["p1-pois"], N["p0-bneg"], N["p1-bneg"]]
assert (pct(f["B17"], 2), pct(f["C17"], 2), pct(f["E17"], 2)) == (N["dos-obs-pct"], N["dos-pois-pct"], N["dos-bneg-pct"])
assert not impresos(s, {"B4": "sin", "B5": "costo", "B6": "sev", "B8": "h-mediana", "B9": "log-media", "B10": "mediana", "B11": "sigma", "B12": "m-media", "B13": "m-dt",
                        "B20": "d500-lim", "C20": "d500-lim-m", "B21": "d500-costo", "C21": "d500-costo-m", "B24": "l10-lim", "C24": "l10-lim-m", "B25": "l10-exceso",
                        "C25": "l10-exceso-m", "B27": "s4-capa", "B29": "d500-pura", "B30": "s4-pura"})
assert round(s["B7"].value, 2) == N["h-dt"] and (pct(s["B19"], 1), pct(s["C19"], 1), pct(s["B22"], 1)) == (N["d500-pagan-pct"], N["d500-supera-m-pct"], N["d500-baja-pct"])
assert (pct(s["B23"], 2), pct(s["C23"], 2), pct(s["B26"], 1), pct(s["C26"], 1)) == (N["cola-obs-pct"], N["cola-logn-pct"], N["l10-pct"], N["l10-pct-m"])
assert not impresos(c, {"B14": "c-peq-eq", "B15": "m-media", "B16": "m-dt", "B17": "c-peq-ez", "B18": "c-peq-dz", "B29": "ret-media", "B30": "ret-m2", "B32": "ret-ez",
                        "B33": "ret-dz", "B35": "ret-ced-total", "B36": "reas-prima"})
assert (pct(c["B19"], 2), pct(c["B20"], 1), round(c["B21"].value), pct(c["B23"], 2)) == (N["c-peq-cv"], N["c-peq-rec"], N["c-peq-n995"], N["c-peq-cv-bn"])
assert (pct(c["B27"], 2), round(c["B28"].value, 1), round(c["B31"].value, 2), pct(c["B34"], 2), round(c["B37"].value)) == (N["ret-supera-pct"], N["ret-n"], N["ret-dt"], N["ret-cv"], N["ret-n995"])
assert round(c["B15"].value - c["B29"].value, 2) == N["ret-cedido"]
assert [round(m[f"B{k}"].value) for k in (12, 13, 14, 15)] == [N["hoja-media"], N["hoja-dt"], N["hoja-p95"], N["hoja-p99"]] and pct(m["B16"], 1) == N["hoja-supera-pct"]
assert not impresos(m, {"B11": "c-flota-eq", "B21": "c-flota-ez", "B22": "c-flota-dz", "I7": "esc1-n"})
assert (round(m["H7"].value, 4), round(m["J7"].value), round(m[f"E{7 + int(N['esc1-n'])}"].value, 4), round(m[f"E{6 + int(N['esc1-n'])}"].value, 4)) == (N["esc1-u"], N["esc1-total"], N["esc1-F"], N["esc1-F-antes"])
assert round(wb["Sorteos"]["C7"].value, 4) == N["esc1-z1"]
assert not impresos(tr, {**{f"{'CDEFG'[j]}12": f"fd-{j + 1}" for j in range(5)}, **{f"{'CDEFGH'[j]}13": f"fa-{j + 1}" for j in range(6)}, "B24": "tri-pagado", "D24": "tri-final",
                         "E24": "res-cl", "F24": "tri-apriori", "G24": "res-bf", "B40": "flujo-total", **{f"B{34 + k}": f"flujo-{2026 + k}" for k in range(1, 6)}})
for i, a in enumerate(AÑOS):
    assert not impresos(tr, {f"B{18 + i}": f"t{a}-pagado", f"D{18 + i}": f"t{a}-final", f"E{18 + i}": f"t{a}-cl", f"F{18 + i}": f"t{a}-apriori", f"G{18 + i}": f"t{a}-bf"})
assert round(tr["D40"].value) == N["res-descontada"] and round(tr["B41"].value, 2) == N["res-plazo"]
assert not impresos(cr, {"B15": "fl-total", "B16": "fl-dentro", "B17": "fl-var-medias", "B18": "fl-dentro-n", "B19": "fl-entre", "B20": "fl-razon", "B21": "fl-zeta",
                         "B30": "con-razon", "B32": "con-1", "B37": "a25-frec", "B38": "a25-var", "B39": "a25-r", "B40": "a25-razon", "B41": "a25-zeta"})
for i in range(8):
    assert round(cr[f"G{5 + i}"].value, 1) == N[f"fl{i + 1}-media"] and round(cr[f"H{5 + i}"].value, 1) == N[f"fl{i + 1}-var"] and cr[f"I{5 + i}"].value == N[f"fl{i + 1}-cred"]
assert (pct(cr["B31"], 1), pct(cr["B33"], 1)) == (N["con-zeta1-pct"], N["con-1-sube-pct"])
for k in range(3):
    assert not impresos(cr, {f"B{44 + k}": f"x{k}-pol", f"C{44 + k}": f"x{k}-sin", f"D{44 + k}": f"x{k}-obs", f"E{44 + k}": f"x{k}-propios", f"F{44 + k}": f"x{k}-pred"})

# ------------------------------------------------------------------ otros datos: se cambian y se recalcula
HOGAR = {"B4": 7_800, "B5": 0.07, "B6": 1_400, "B7": 0.9, "B9": 0.15}
g = np.random.default_rng(13)
CASOS = {
    "flota": {"Cartera": {"B4": 100}, "Tarifa": {"B4": 1, "B5": 1, "B6": 180, "B7": 0.10, "B8": 25, "B9": 0.22, "B10": 0.04}, "Severidad": {"B15": 250},
              "Simulacion": {"B4": 50}, "acum": np.where(np.arange(T)[:, None] + np.arange(T)[None, :] == T - 1 + 0 * ACUM, ACUM, ACUM), "Credibilidad": {"B27": 5, "B28": 1}},
    "caso-20000": {"Cartera": {"B4": 20_000, "B10": 10_000, "B11": 0.30}, "Tarifa": {"B4": 7_800, "B5": 546, "B6": 1_203_930, "B7": 0.15, "B8": 20, "B9": 0.25, "B10": 0.05},
                   "Severidad": {"B15": 1_000}, "Simulacion": {"B4": 200}, "Triangulo": {"B14": 0.70, "B15": 0.03}, "Credibilidad": {"B27": 1, "B28": 2}},
    "hogar-500": {"Cartera": {**HOGAR, "B10": 500}, "Tarifa": {"B4": 5_000, "B5": 800, "B6": 1_360_000, "B7": 0.135, "B8": 35, "B9": 0.17, "B10": 0.05},
                  "Simulacion": {"B6": 1_200, "B7": 0.8, "B8": 30_000}, "acum": np.round(ACUM * 1.1), "primas": PRIMAS * 2, "Credibilidad": {"B27": 1, "B28": 0}},
    "hogar-1000": {"Cartera": {**HOGAR, "B4": 23_400, "B10": 1_000}, "Credibilidad": {"B27": 5, "B28": 0}, "flotas": np.round(COSTO_F[::-1] * g.uniform(0.7, 1.3, COSTO_F.shape))},
    "rc": {"Cartera": {"B4": 1_200, "B5": 0.10, "B6": 3_000, "B7": 1.5, "B10": 25_000, "B11": 0.30}, "Credibilidad": {"B27": 2, "B28": 0}, "Severidad": {"B15": 300, "B16": 5_000}},
    "diez": {"Cartera": {"B4": 200_000}, "Credibilidad": {"B27": 3, "B28": 0}, "Simulacion": {"B4": 120, "B5": 0.10}},
    "otros-datos": {"n25": N26, "n26": N25, "cuantias": np.round(CUANTIAS * 1.06), "Severidad": {"B15": 530, "B16": 8_000}, "Credibilidad": {"B25": 0.10, "B26": 2, "B27": 3, "B28": 2}},
    "ejercicio": {"Simulacion": {"B4": 50, "B8": N["xl-50-prima"]}, "Triangulo": {"B14": 0.75}, "flotas": COSTO_F.copy()},       # las tres partes del ejercicio de Excel
}
CASOS["ejercicio"]["flotas"][0, -1] = N["xl-malo"]
CASOS["flota"]["acum"] = ACUM.copy(); CASOS["flota"]["acum"][T - 1, 0] = N["t2026-esperado1"]          # primer pago de 2026 igual al que se esperaba
with tempfile.TemporaryDirectory() as tmp:
    for nombre, cfg in CASOS.items():
        w = load_workbook(RAIZ / "hojas/cap13_generales.xlsx")
        for hoja, celdas in cfg.items():
            if isinstance(celdas, dict):
                for celda, valor in celdas.items():
                    w[hoja][celda] = valor
        if "n26" in cfg:
            for i in range(len(N26)):
                w["Polizas"].cell(6 + i, 2, int(cfg["n25"][i])); w["Polizas"].cell(6 + i, 3, int(cfg["n26"][i]))
        if "cuantias" in cfg:
            for i, v in enumerate(cfg["cuantias"]):
                w["Siniestros"].cell(6 + i, 3, int(v))
        for i in range(T):
            if "primas" in cfg:
                w["Triangulo"].cell(5 + i, 2, int(cfg["primas"][i]))
            for j in range(T - i):
                if "acum" in cfg:
                    w["Triangulo"].cell(5 + i, 3 + j, int(cfg["acum"][i, j]))
        if "flotas" in cfg:
            for i, fila in enumerate(cfg["flotas"]):
                for k, v in enumerate(fila):
                    w["Credibilidad"].cell(5 + i, 2 + k, int(v))
        w.save(f"{tmp}/{nombre}.xlsx")
    subprocess.run(["soffice", f"-env:UserInstallation=file://{tmp}/perfil", "--headless", "--convert-to", "xlsx", "--outdir", f"{tmp}/s", *[f"{tmp}/{n}.xlsx" for n in CASOS]],
                   check=True, capture_output=True, timeout=500)
    for nombre, cfg in CASOS.items():
        w = load_workbook(f"{tmp}/s/{nombre}.xlsx", data_only=True)
        errores = [f"{ws.title}!{x.coordinate}" for ws in w for fila in ws.iter_rows() for x in fila if isinstance(x.value, str) and x.value.startswith("#")]
        assert not errores, (nombre, errores[:5])
        comprobar(w, cfg, nombre)
        t, s, c, m, tr, cr = (w[h] for h in ("Tarifa", "Severidad", "Cartera", "Simulacion", "Triangulo", "Credibilidad"))
        if nombre == "flota":
            assert not impresos(c, {"B14": "c-flota-eq", "B17": "c-flota-ez", "B18": "c-flota-dz"}) and (pct(c["B19"], 2), pct(c["B20"], 1), round(c["B21"].value), pct(c["B23"], 2)) == (
                N["c-flota-cv"], N["c-flota-rec"], N["c-flota-n995"], N["c-flota-cv-bn"])
            assert t["B18"].value == N["e2-bruta"] and pct(t["C21"], 1) == N["e2-sin-pct"]
            assert not impresos(s, {"B20": "d250-lim", "C20": "d250-lim-m", "B21": "d250-costo", "C21": "d250-costo-m", "B29": "d250-pura"}) and (pct(s["B19"], 1), pct(s["B22"], 1)) == (
                N["d250-pagan-pct"], N["d250-baja-pct"])
            assert tr["E23"].value == N["t2026-cl-alto"] and cr["B32"].value == N["r10-uno-en-cinco"] and pct(cr["B33"], 1) == N["r10-uno-en-cinco-pct"] and pct(cr["B31"], 1) == N["con-zeta5-pct"]
        if nombre == "caso-20000":
            assert not impresos(c, {"B14": "c-caso-eq", "B17": "c-caso-ez", "B18": "c-caso-dz", "B29": "l10-lim-m", "B30": "p4-m2", "B32": "p4-ret-ez", "B33": "p4-ret-dz", "B35": "p4-cedido",
                                    "B36": "p4-prima"})
            assert (pct(c["B19"], 2), pct(c["B20"], 1), round(c["B21"].value), pct(c["B23"], 2), pct(c["B24"], 2)) == (
                N["c-caso-cv"], N["c-caso-rec"], N["c-caso-n995"], N["c-caso-cv-bn"], N["comun-caso-cv"])
            assert (round(c["B22"].value), round(c["B38"].value), pct(c["B34"], 2)) == (N["p4-cap"], N["p4-ret-cap"], N["p4-ret-cv"])
            assert (t["B16"].value, t["B17"].value, t["B18"].value) == (N["r1-pura27"], N["r1-riesgo"], N["r1-bruta"]) and pct(t["C21"], 1) == N["r1-sin-pct"]
            assert not impresos(s, {"B20": "d1000-lim", "C20": "d1000-lim-m", "B21": "d1000-costo", "C21": "d1000-costo-m", "B29": "d1000-pura"}) and (pct(s["B19"], 1), pct(s["B22"], 1)) == (
                N["d1000-pagan-pct"], N["d1000-baja-pct"])
            assert cr["B32"].value == N["r10-dos-en-uno"] and pct(cr["B33"], 0) == N["r10-dos-en-uno-pct"]
        if nombre == "hogar-500":
            assert not impresos(c, {"B14": "r5-eq", "B15": "r3-media", "B16": "r5-dt-h", "B17": "r5-ez", "B18": "r5-dz", "B29": "r3-500-lim"})
            assert (pct(c["B19"], 2), pct(c["B20"], 1), round(c["B21"].value), pct(c["B24"], 2)) == (N["r5-cv"], N["r5-rec"], N["r5-n995"], N["r5-cv-comun"])
            assert abs(c["B27"].value - N["r3-500-sf"]) < 5e-5 and t["B18"].value == N["p1-bruta"] and cr["B32"].value == N["con-0"]
        if nombre == "hogar-1000":
            assert c["B29"].value == N["r3-1000-lim"] and abs(c["B27"].value - N["r3-1000-sf"]) < 5e-5 and (pct(c["B19"], 2), pct(c["B20"], 1), pct(c["B24"], 2)) == (
                N["r5-cv3"], N["r5-rec3"], N["r5-cv3-comun"])
            assert cr["B32"].value == N["r10-frec5"]
        if nombre == "rc":
            assert not impresos(c, {"B15": "r6-media", "B16": "r6-dt", "B17": "r6-ez", "B18": "r6-dz", "B29": "r6-lim", "B30": "r6-m2", "B32": "r6-ret-ez", "B33": "r6-ret-dz", "B35": "r6-ced-total",
                                    "B36": "r6-prima"})
            assert (pct(c["B19"], 1), pct(c["B27"], 2), round(c["B28"].value, 1), pct(c["B34"], 1), round(c["B22"].value), round(c["B38"].value)) == (
                N["r6-cv"], N["r6-sf-pct"], N["r6-n"], N["r6-ret-cv"], N["r6-cap"], N["r6-ret-cap"])
            assert cr["B32"].value == N["r10-frec2"]
        if nombre == "diez":
            assert (pct(c["B19"], 2), pct(c["B24"], 2)) == (N["comun-diez-sin"], N["comun-diez-cv"]) and cr["B32"].value == N["r10-frec3"]
        if nombre == "otros-datos":
            assert (w["Frecuencia"]["B5"].value, w["Frecuencia"]["B8"].value) == (N["a25-sin"], N["a25-r"])
        if nombre == "ejercicio":
            assert (pct(m["B16"], 1), round(m["B12"].value)) == (N["xl-50-supera-pct"], N["xl-50-media"])
            assert (tr["G24"].value, tr["G24"].value - N["res-bf"], tr["E24"].value) == (N["xl-bf-75"], N["xl-bf-75-sube"], N["res-cl"])
            assert (round(cr["G5"].value, 1), cr["B15"].value, cr["B21"].value, cr["I5"].value) == (N["xl-malo-media"], N["xl-malo-total"], N["xl-malo-zeta"], N["xl-malo-cred"])
print(f"Hoja y Python coinciden: el caso y {len(CASOS)} juegos de datos más.")

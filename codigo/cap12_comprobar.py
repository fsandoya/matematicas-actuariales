"""Comprueba que la hoja de cálculo del capítulo 12 (recalculada con LibreOffice) coincide con Python."""
import math
import subprocess
import tempfile

from openpyxl import load_workbook

from cap12_datos import leer
from cap12_numeros import CANDIDATAS, IX, N, PREGUNTAS
from comun import recalcular
from lenguaje import acuerdo, corregida, cota_sin_errores, matriz, mayoria, palabras, probabilidades, tasas, unanimes, voto
from mortalidad import RAIZ

P = leer()
F0 = 6
SI_NO = {True: "sí", False: "no"}
cerca = lambda x, y, tol=1e-9: abs(x - y) <= tol * max(1, abs(y))
BASE = {"muestra": 1, "primera": "e1", "segunda": "e2", "tercera": "e3", "z": 1.96,
        "Muestra": {"B4": 0.90, "B5": 0.03, "B6": 1.96, "B7": 600, "B8": 4, "B17": 100, "B18": 0.95, "B22": 0.02},
        "Votacion": {"B4": 0.97, "B5": 0.10, "B6": 0.20}, "temperatura": 1.0, "puntos": [c[2] for c in CANDIDATAS], "pregunta": PREGUNTAS[0]}


def preparar(w, cfg):
    """Escribe en el libro los datos de un caso: respuestas del extractor, muestra elegida y datos de las demás hojas."""
    a = w["Avisos"]
    dias = lambda d: "no consta" if d is None else d
    for f, p in enumerate(P, F0):
        e = cfg["primera"]
        a[f"H{f}"], a[f"I{f}"], a[f"J{f}"] = p[f"{e}_zona"], SI_NO[p[f"{e}_cirugia"]], dias(p[f"{e}_dias"])
        a[f"K{f}"], a[f"L{f}"] = SI_NO[p[f"{cfg['segunda']}_cirugia"]], SI_NO[p[f"{cfg['tercera']}_cirugia"]]
    w["Validacion"]["B4"], w["Validacion"]["B5"] = cfg["muestra"], cfg["z"]
    for hoja in ("Muestra", "Votacion"):
        for celda, valor in cfg[hoja].items():
            w[hoja][celda] = valor
    w["Temperatura"]["B4"] = cfg["temperatura"]
    for f, z in enumerate(cfg["puntos"], 7):
        w["Temperatura"][f"C{f}"] = z
    q = palabras(cfg["pregunta"])
    for f, palabra in enumerate(IX.vocabulario, 9):
        w["RAG"][f"L{f}"] = q.count(palabra)


def comprobar(w, cfg, nombre):
    """Compara todas las hojas con Python para los datos de un caso."""
    e, e2, e3 = cfg["primera"], cfg["segunda"], cfg["tercera"]
    M = [p for p in P if p["muestra"] == cfg["muestra"]]
    n = len(P)
    # ---------------------------------------------------------------- Validacion
    v = w["Validacion"]
    vp, fp, fn, vn = matriz([p["cirugia"] for p in M], [p[f"{e}_cirugia"] for p in M])
    t = tasas(vp, fp, fn, vn)
    margen = cfg["z"] * math.sqrt(t["exactitud"] * (1 - t["exactitud"]) / len(M))
    obs = sum(p[f"{e}_cirugia"] for p in P) / n
    cor = corregida(obs, t["sensibilidad"], t["especificidad"])
    bien = lambda p, c: p[f"{e}_{c}"] == p[c]
    esperado = {"B8": vp, "C8": fn, "D8": vp + fn, "B9": fp, "C9": vn, "D9": fp + vn, "B10": vp + fp, "C10": fn + vn, "D10": len(M), "B13": t["exactitud"], "B14": t["sensibilidad"],
                "B15": t["especificidad"], "B16": t["precision"], "B19": margen, "B20": t["exactitud"] - margen, "B21": t["exactitud"] + margen, "B24": fp + fn,
                "B25": sum(not bien(p, "zona") for p in M), "B26": sum(not bien(p, "dias") for p in M), "B27": sum(all(bien(p, c) for c in ("zona", "cirugia", "dias")) for p in M),
                "B30": n, "B31": obs, "B32": cor, "B33": cor * n, "B34": sum(p["cirugia"] for p in P) / n}
    for celda, valor in esperado.items():
        assert cerca(v[celda].value, valor), (nombre, "Validacion", celda, v[celda].value, valor)
    # ---------------------------------------------------------------- Muestra
    m, d = w["Muestra"], cfg["Muestra"]
    n1 = math.ceil(round(d["B6"] ** 2 * d["B4"] * (1 - d["B4"]) / d["B5"] ** 2, 9))
    n2 = math.ceil(round(n1 / (1 + (n1 - 1) / d["B7"]), 9))
    esperado = {"B11": n1, "B12": n2, "B13": n2 * d["B8"] / 60, "B14": d["B7"] * d["B8"] / 60, "B19": cota_sin_errores(d["B17"], d["B18"]), "B20": 3 / d["B17"],
                "B23": math.ceil(round(math.log(1 - d["B18"]) / math.log(1 - d["B22"]), 9))}
    for celda, valor in esperado.items():
        assert cerca(m[celda].value, valor), (nombre, "Muestra", celda, m[celda].value, valor)
    # ---------------------------------------------------------------- Votacion
    x, d = w["Votacion"], cfg["Votacion"]
    pr, s, pt = d["B4"], d["B5"], d["B6"]
    for f, k in enumerate((1, 3, 5, 7, 9), 9):
        fila = [x[f"{c}{f}"].value for c in "BCD"]
        py = [mayoria(pr, k), mayoria(pt, k), (1 - s) * mayoria(pr, k) + s * mayoria(pt, k)]
        assert all(cerca(a, b) for a, b in zip(fila, py)), (nombre, "Votacion", k, fila, py)
    un_mal = (1 - s) * (1 - pr) ** 3 + s * (1 - pt) ** 3
    votos = [voto([p[f"{r}_cirugia"] for r in (e, e2, e3)]) for p in P]
    unan = [len({p[f"{r}_cirugia"] for r in (e, e2, e3)}) == 1 for p in P]
    mal = [a != p["cirugia"] for a, p in zip(votos, P)]
    ob, az, ka = acuerdo([p[f"{e}_cirugia"] for p in P], [p[f"{e2}_cirugia"] for p in P])
    esperado = {"B16": (1 - s) * (1 - unanimes(pr, 3)) + s * (1 - unanimes(pt, 3)), "B17": un_mal, "B18": 1 - un_mal, "B21": sum(p[f"{e}_cirugia"] == p["cirugia"] for p in P) / n,
                "B22": 1 - sum(mal) / n, "B23": sum(unan), "B24": sum(u and q for u, q in zip(unan, mal)), "B25": n - sum(unan), "B26": sum((not u) and q for u, q in zip(unan, mal)),
                "B27": 1 - sum(u and q for u, q in zip(unan, mal)) / n, "B30": sum(p[f"{e}_cirugia"] for p in P) / n, "B31": sum(p[f"{e2}_cirugia"] for p in P) / n, "B32": ob, "B33": az, "B34": ka}
    for celda, valor in esperado.items():
        assert cerca(x[celda].value, valor), (nombre, "Votacion", celda, x[celda].value, valor)
    # ---------------------------------------------------------------- Temperatura
    q = w["Temperatura"]
    pb = probabilidades(cfg["puntos"], cfg["temperatura"])
    for f, valor in enumerate(pb, 7):
        assert cerca(q[f"E{f}"].value, valor), (nombre, "Temperatura", f, q[f"E{f}"].value, valor)
    assert cerca(q["E13"].value, sum(y * y for y in pb)), (nombre, "Temperatura", "coinciden")
    # ---------------------------------------------------------------- RAG
    r = w["RAG"]
    sim = IX.similitudes(cfg["pregunta"])
    for j, col in enumerate("BCDEFGHI"):
        assert cerca(r[f"{col}6"].value, sim[j]), (nombre, "RAG", col, r[f"{col}6"].value, sim[j])
    assert r["J6"].value == sim.index(max(sim)) + 1 and r["J3"].value == len(sim), (nombre, "RAG", "la más parecida")
    print(f"{nombre:14s} VP {v['B8'].value:3.0f} FP {v['B9'].value:3.0f}  exactitud {100 * v['B13'].value:5.1f} %  corregida {100 * v['B32'].value:5.1f} %  muestra {m['B11'].value:5.0f} y {m['B12'].value:5.0f}  "
          f"voto {100 * x['B22'].value:5.1f} %  kappa {x['B34'].value:.3f}  mejor cláusula {r['J6'].value}")
    return v, m, x, q, r


# ------------------------------------------------------------------ el caso, tal como se entrega la hoja
wb = recalcular("cap12_lenguaje")
v, m, x, q, r = comprobar(wb, BASE, "caso")
entera = lambda celda, clave: celda.value == N[clave]
redondo = lambda celda, clave, dec, factor=1: abs(factor * celda.value - N[clave]) < 0.5 * 10**-dec + 1e-9
# cifras impresas que salen de estas mismas celdas
for celda, clave in (("B8", "vp"), ("B9", "fp"), ("C8", "fn"), ("C9", "vn"), ("B24", "m-err-cirugia"), ("B25", "m-err-zona"), ("B26", "m-err-dias"), ("B27", "m-todo"), ("B30", "n")):
    assert entera(v[celda], clave), (celda, clave)
for celda, clave, dec, factor in (("B13", "exactitud", 3, 1), ("B14", "sensibilidad", 3, 1), ("B15", "especificidad", 3, 1), ("B16", "precision", 3, 1), ("B19", "ic-margen", 1, 100), ("B20", "ic-lo", 1, 100),
                                  ("B21", "ic-hi", 1, 100), ("B31", "p-obs", 1, 100), ("B32", "p-cor", 1, 100), ("B33", "n-cor", 0, 1), ("B34", "p-ver", 1, 100)):
    assert redondo(v[celda], clave, dec, factor), (celda, clave, v[celda].value)
assert entera(m["B11"], "n-margen-3") and entera(m["B12"], "r1-finito") and redondo(m["B13"], "r1-horas-finito", 1) and redondo(m["B14"], "horas", 0)
assert redondo(m["B19"], "cota-100", 2, 100) and redondo(m["B20"], "tres-100", 2, 100) and entera(m["B23"], "r1-ncero")
assert redondo(x["B16"], "r4-revisar-2", 2, 100) and redondo(x["B17"], "r4-un-mal", 2, 100)
for f, clave in ((9, "mez-1"), (10, "mez-3"), (11, "mez-5")):
    assert redondo(x[f"D{f}"], clave, 1, 100), clave
assert redondo(x["B10"], "may-97-3", 2, 100) and redondo(x["C10"], "may-20-3", 1, 100) and redondo(x["B11"], "may-97-5", 2, 100) and redondo(x["C11"], "may-20-5", 1, 100)
for celda, clave, dec, factor in (("B16", "r4-revisar", 1, 100), ("B17", "r4-un-mal", 2, 100), ("B18", "r4-ex-final", 1, 100), ("B21", "ex-e1", 1, 100), ("B22", "voto-ex", 1, 100), ("B23", "unan", 0, 1),
                                  ("B24", "unan-mal", 0, 1), ("B25", "nounan", 0, 1), ("B26", "nounan-mal", 0, 1), ("B27", "revisar-ex", 1, 100), ("B32", "ac-obs", 1, 100), ("B33", "ac-azar", 1, 100),
                                  ("B34", "kappa", 2, 1)):
    assert redondo(x[celda], clave, dec, factor), (celda, clave, x[celda].value)
for f, (nombre, *_) in enumerate(CANDIDATAS, 7):
    assert redondo(q[f"E{f}"], f"p-{nombre}-10", 3), nombre
assert redondo(q["E13"], "coinciden-10", 3)
assert redondo(r["C6"], "q1-sim-1", 3) and redondo(r["D6"], "q1-sim-2", 3) and r["J6"].value == N["q1-primera"]

# ------------------------------------------------------------------ otros datos: se cambian las celdas y se recalcula
caso = lambda **cambios: {**BASE, **{k: ({**BASE[k], **c} if isinstance(c, dict) else c) for k, c in cambios.items()}}
CASOS = {
    "muestra-2": caso(muestra=2),
    "instruccion-2": caso(muestra=2, primera="v2"),
    "segunda": caso(primera="e2", segunda="e1"),
    "tercera": caso(primera="e3", segunda="e2", tercera="e1", z=1.645),
    "margen-2": caso(Muestra={"B4": 0.95, "B5": 0.02, "B17": 60}),
    "cartera-60000": caso(Muestra={"B7": 60000, "B22": 0.01, "B18": 0.99}),
    "plan": caso(Muestra={"B4": 0.97, "B5": 0.01, "B7": 60000, "B17": 300}),
    "medio": caso(Muestra={"B4": 0.5, "B5": 0.05, "B6": 1.645, "B7": 2400, "B8": 6, "B17": 30}),
    "voto-80": caso(Votacion={"B4": 0.8, "B5": 0.0}), "voto-90": caso(Votacion={"B4": 0.9, "B5": 0.0}), "voto-mal": caso(Votacion={"B4": 0.2, "B5": 0.0, "B6": 0.6}),
    "mezcla-25": caso(Votacion={"B4": 0.95, "B5": 0.25, "B6": 0.35}),
    "templado": caso(temperatura=0.5), "frio": caso(temperatura=0.2), "tres": caso(puntos=[1.5, 1.0, 0.0, -500.0, -500.0]), "tres-frio": caso(puntos=[1.5, 1.0, 0.0, -500.0, -500.0], temperatura=0.5),
    "pregunta-2": caso(pregunta=PREGUNTAS[1]), "pregunta-3": caso(pregunta=PREGUNTAS[2]), "otra": caso(pregunta="¿Quién cobra el capital si no hay beneficiarios designados?"),
    "sinonimos": caso(pregunta="¿Qué ocurre si el asegurado no abona la cuota?"), "dificiles-25": caso(Votacion={"B5": 0.25}), "tibio": caso(temperatura=0.3),
    "sin-errores-60": caso(Muestra={"B17": 60, "B22": 0.03}),
}
with tempfile.TemporaryDirectory() as tmp:
    for nombre, cfg in CASOS.items():
        w = load_workbook(RAIZ / "hojas/cap12_lenguaje.xlsx")
        preparar(w, cfg)
        w.save(f"{tmp}/{nombre}.xlsx")
    subprocess.run(["soffice", f"-env:UserInstallation=file://{tmp}/perfil", "--headless", "--convert-to", "xlsx", "--outdir", f"{tmp}/s", *[f"{tmp}/{n}.xlsx" for n in CASOS]],
                   check=True, capture_output=True, timeout=500)
    for nombre, cfg in CASOS.items():
        w = load_workbook(f"{tmp}/s/{nombre}.xlsx", data_only=True)
        errores = [f"{ws.title}!{c.coordinate}" for ws in w for fila in ws.iter_rows() for c in fila if isinstance(c.value, str) and c.value.startswith("#")]
        assert not errores, (nombre, errores[:5])
        v, m, x, q, r = comprobar(w, cfg, nombre)
        # cifras impresas que salen de estos mismos datos
        if nombre == "instruccion-2":
            assert all(entera(v[c], k) for c, k in (("B8", "r2-vp"), ("B9", "r2-fp"), ("C8", "r2-fn"), ("C9", "r2-vn"), ("B24", "r2-err-cirugia"), ("B25", "r2-err-zona"), ("B26", "r2-err-dias"), ("B27", "r2-todo")))
            assert redondo(v["B16"], "r2-precision", 1, 100) and redondo(v["B15"], "r2-especificidad", 1, 100) and redondo(v["B31"], "r2-obs-pct", 1, 100) and redondo(v["B32"], "r2-cor", 1, 100)
        if nombre == "muestra-2":
            assert entera(v["B24"], "r2-viejo-m2") and all(entera(v[c_], k) for c_, k in (("B8", "xl-m2-vp"), ("B9", "xl-m2-fp"), ("C8", "xl-m2-fn"), ("C9", "xl-m2-vn")))
            assert all(redondo(v[c_], f"xl-m2-{k}", 1, 100) for c_, k in (("B13", "exactitud"), ("B14", "sensibilidad"), ("B15", "especificidad"), ("B16", "precision"), ("B32", "cor")))
        if nombre == "segunda":
            assert all(entera(v[c], k) for c, k in (("B8", "x94-vp"), ("B9", "x94-fp"), ("C8", "x94-fn"), ("C9", "x94-vn"))) and redondo(v["B16"], "x94-precision", 1, 100)
            assert redondo(x["B21"], "ex-e2", 1, 100)
        if nombre == "tercera":
            assert redondo(x["B21"], "ex-e3", 1, 100)
        if nombre == "margen-2":
            assert entera(m["B11"], "x32-n") and redondo(m["B19"], "x33-cota", 2, 100) and redondo(m["B20"], "x33-tres", 0, 100)
        if nombre == "cartera-60000":
            assert entera(m["B12"], "r1-finito-grande") and redondo(m["B14"], "r1-horas-grande", 0)
        if nombre == "plan":
            assert entera(m["B11"], "x92-n") and redondo(m["B19"], "cota-300", 2, 100)
        if nombre == "voto-80":
            assert redondo(x["D10"], "x41-3", 1, 100) and redondo(x["D11"], "x41-5", 1, 100)
        if nombre == "voto-90":
            assert redondo(x["D10"], "may-90-3", 1, 100) and redondo(x["D11"], "may-90-5", 1, 100)
        if nombre == "voto-mal":
            assert redondo(x["D10"], "may-20-3", 1, 100)
        if nombre in ("templado", "frio"):
            sufijo = {"templado": 5, "frio": 2}[nombre]
            assert all(redondo(q[f"E{f}"], f"p-{c[0]}-{sufijo}", 3) for f, c in enumerate(CANDIDATAS, 7)) and redondo(q["E13"], f"coinciden-{sufijo}", 3)
        if nombre == "tres":
            assert all(redondo(q[f"E{6 + j}"], f"x11-p{j}", 3) for j in (1, 2, 3))
        if nombre == "tres-frio":
            assert all(redondo(q[f"E{6 + j}"], f"x11-q{j}", 3) for j in (1, 2, 3))
        if nombre == "pregunta-2":
            assert r["J6"].value == N["q2-primera"] and redondo(r["E6"], "q2-sim-1", 3) and redondo(r["I6"], "q2-sim-2", 3) and redondo(r["C6"], "q2-sim-suicidio", 3)
        if nombre == "pregunta-3":
            assert r["J6"].value == N["q3-primera"] and redondo(r["H6"], "q3-sim-1", 3) and redondo(r["C6"], "q3-sim-2", 3) and redondo(r["H6"], "r5-sim-7", 3) and redondo(r["C6"], "r5-sim-2", 3)
        if nombre == "sinonimos":
            assert r["J6"].value == N["r5-alt-primera"] and redondo(r["C6"], "r5-alt-sim-2", 3) and r["H6"].value == 0 and redondo(r["I6"], "r5-alt-sim-segunda", 3)
        if nombre == "dificiles-25":
            assert redondo(x["D9"], "xl-voto1-25", 1, 100) and redondo(x["D10"], "xl-voto3-25", 1, 100) and redondo(x["D13"], "xl-voto9-25", 1, 100)
        if nombre == "tibio":
            assert redondo(q["E7"], "xl-p-03", 3) and redondo(q["E13"], "xl-coinc-03", 3)
        if nombre == "sin-errores-60":
            assert redondo(m["B19"], "x33-cota", 2, 100)
print("Hoja y Python coinciden.")

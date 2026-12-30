"""Calcula todos los números que imprime el capítulo 12 y los guarda como \\valor{clave}.

Los avisos de accidentes y las respuestas del extractor son sintéticos: los fabrica cap12_datos.py y están en
datos/avisos_sinteticos.csv. Las puntuaciones del ejemplo de la sección 12.1, la póliza de la sección 12.5 y los
errores sembrados en las respuestas son hipotéticos, como dice el texto.
"""
import math
from collections import Counter

from cap06_numeros import C, H, I, PLAZO, TEMP, VH, X
from cap12_datos import CATEGORIAS, leer
from comun import Numeros, filas
from lenguaje import (Indice, acuerdo, corregida, cota_sin_errores, dos_proporciones, intervalo, intervalo_exacto, matriz, mayoria, muestra_necesaria,
                      probabilidades, tasas, unanimes, voto)
from mortalidad import RAIZ

N = Numeros("cap12")
guardar = N.guardar
imp = N.__getitem__                                    # el número tal como queda impreso
r = round
media = lambda xs: sum(xs) / len(xs)
CAMPOS = ("cirugia", "zona", "dias")

P = leer()
M1 = [p for p in P if p["muestra"] == 1]              # la muestra que revisa una persona
M2 = [p for p in P if p["muestra"] == 2]              # la segunda muestra, para la instrucción revisada
NP, NM = len(P), len(M1)
assert NP == 600 and NM == len(M2) == 150
errores = lambda Q, e, campo: sum(p[f"{e}_{campo}"] != p[campo] for p in Q)

# ------------------------------------------------------------------ el caso
MINUTOS = 4                                            # lo que tarda una persona en leer y codificar un aviso (hipotético)
guardar("n", NP, 0); guardar("minutos", MINUTOS, 0); guardar("horas", NP * MINUTOS / 60, 0)
obs = sum(p["e1_cirugia"] for p in P); ver = sum(p["cirugia"] for p in P)
guardar("caso-obs", obs, 0); guardar("caso-obs-pct", 100 * obs / NP, 1); guardar("caso-ver", ver, 0); guardar("caso-ver-pct", 100 * ver / NP, 1)
costo_si = media([p["costo"] for p in P if p["cirugia"]]); costo_no = media([p["costo"] for p in P if not p["cirugia"]])
costo_marc = media([p["costo"] for p in P if p["e1_cirugia"]]); costo_nomarc = media([p["costo"] for p in P if not p["e1_cirugia"]])
guardar("costo-si", costo_si, 0); guardar("costo-no", costo_no, 0); guardar("costo-marc", costo_marc, 0); guardar("costo-nomarc", costo_nomarc, 0)
guardar("costo-baja", 100 * (1 - costo_marc / costo_si), 0); guardar("costo-total", sum(p["costo"] for p in P), 0); guardar("costo-medio", media([p["costo"] for p in P]), 0)
guardar("costo-veces", costo_si / costo_no, 1)
# la pregunta de la estudiante: la prima pura del temporal del capítulo 6, con dos errores sembrados
A1, AN, D_ = VH.A(X, PLAZO), TEMP.renta(), I / (1 + I)
PRIMA = C * A1 / AN
guardar("prima", PRIMA, 2); guardar("A1", A1, 5); guardar("an", AN, 4); guardar("d", D_, 5)
assert abs(PRIMA - TEMP.pura()) < 1e-9
an_mal = (1 - imp("A1")) / imp("d")                    # error sembrado 1: la relación del seguro mixto, aplicada al temporal
guardar("mal-an", an_mal, 2)
prima_mal = C * imp("A1") / imp("mal-an")
guardar("mal-prima", prima_mal, 2)
entero, decimal = f"{imp('mal-prima'):.2f}".split(".")
errata = float(entero[:-2] + entero[-1] + entero[-2] + "." + decimal)     # error sembrado 2: dos cifras cambiadas de sitio al copiar el resultado
guardar("mal-prima-errata", errata, 2)
assert imp("mal-prima") == 146.33 and errata == 164.33
guardar("mal-prima-pct", 100 * imp("mal-prima-errata") / imp("prima"), 0)
guardar("mal-numerador", C * imp("A1"), 2)

# ------------------------------------------------------------------ 12.1 la palabra siguiente
CANDIDATAS = [("an", AN, 2.0, "la renta temporal anticipada: la respuesta correcta"), ("cierta", VH.cierta(PLAZO), 1.6, "la renta cierta de 20 pagos, sin mortalidad"),
              ("vencida", AN - 1 + VH.E(PLAZO, X), 0.7, "la renta temporal vencida"), ("an41", VH.a(X + 1, PLAZO), 0.4, "la renta de una persona de 41 años"),
              ("vitalicia", VH.a(X), 0.0, "la renta vitalicia")]
PUNTOS = [c[2] for c in CANDIDATAS]
TEMPERATURAS = (1.0, 0.5, 0.2)
ren = []
for nombre, valor_, z, que in CANDIDATAS:
    if nombre != "an":
        guardar(f"cand-{nombre}", valor_, 4)
PROB = {t: probabilidades(PUNTOS, t) for t in TEMPERATURAS}
for j, (nombre, valor_, z, que) in enumerate(CANDIDATAS):
    ren.append([f"${valor_:.4f}$", que, (z, 1)] + [(PROB[t][j], 3) for t in TEMPERATURAS])
    for t in TEMPERATURAS:
        guardar(f"p-{nombre}-{int(10 * t)}", PROB[t][j], 3)
filas("cap12_candidatas", ren)
for t in TEMPERATURAS:
    guardar(f"coinciden-{int(10 * t)}", sum(x * x for x in PROB[t]), 3)
    guardar(f"alguna-mal-{int(10 * t)}", 100 * (1 - PROB[t][0] ** 2), 0)
guardar("exp-2", math.exp(2.0), 3); guardar("exp-suma", sum(math.exp(z) for z in PUNTOS), 3)
assert abs(imp("exp-2") / imp("exp-suma") - imp("p-an-10")) < 0.0006

# ------------------------------------------------------------------ 12.2 la muestra revisada
E1 = {c: errores(M1, "e1", c) for c in CAMPOS}
for c in CAMPOS:
    guardar(f"m-err-{c}", E1[c], 0); guardar(f"m-ex-{c}", 100 * (1 - E1[c] / NM), 1)
todo_bien = sum(all(p[f"e1_{c}"] == p[c] for c in CAMPOS) for p in M1)
guardar("m", NM, 0); guardar("m-horas", NM * MINUTOS / 60, 0); guardar("m-todo", todo_bien, 0); guardar("m-todo-pct", 100 * todo_bien / NM, 0); guardar("m-alguno", NM - todo_bien, 0)
VP, FP, FN, VN = matriz([p["cirugia"] for p in M1], [p["e1_cirugia"] for p in M1])
T1 = tasas(VP, FP, FN, VN)
for k, v in (("vp", VP), ("fp", FP), ("fn", FN), ("vn", VN), ("m-si", VP + FN), ("m-no", FP + VN), ("m-marc", VP + FP), ("m-nomarc", FN + VN), ("m-bien", VP + VN)):
    guardar(k, v, 0)
for k in T1:
    guardar(k, T1[k], 3); guardar(f"{k}-pct", 100 * T1[k], 1)
guardar("precision-de-100", 100 * T1["precision"], 0)
assert imp("vp") + imp("vn") == NM - E1["cirugia"]
# leer los errores: dónde se concentran
fp_pend = sum(p["pendiente"] for p in M1 if p["e1_cirugia"] and not p["cirugia"])
guardar("fp-pend", fp_pend, 0); guardar("m-pend", sum(p["pendiente"] for p in M1), 0); guardar("fp-otros", FP - fp_pend, 0)
ARTICULACIONES = {"muñeca": "brazo", "hombro": "espalda", "cuello": "cabeza", "tobillo": "pierna"}        # articulación -> zona con la que se confunde
articulacion = lambda p: next((z for z in ARTICULACIONES if z in p["texto"]), "cervical" if "cervical" in p["texto"] else None)
mal_zona = [p for p in M1 if p["e1_zona"] != p["zona"]]
conf = Counter(articulacion(p) for p in mal_zona if articulacion(p) and p["e1_zona"] == ARTICULACIONES.get(articulacion(p), "cabeza"))
guardar("zona-conf", sum(conf.values()), 0); guardar("zona-otros", len(mal_zona) - sum(conf.values()), 0)
for z in ("muñeca", "hombro", "tobillo"):
    guardar(f"zona-{z.replace('ñ', 'n')}", conf[z], 0)
guardar("zona-cuello", conf["cervical"], 0)
sin_dias = [p for p in M1 if p["dias"] is None]
inventa = sum(p["e1_dias"] is not None for p in sin_dias)
guardar("dias-sin", len(sin_dias), 0); guardar("dias-inventa", inventa, 0); guardar("dias-otros", E1["dias"] - inventa, 0)
guardar("dias-inventa-pct", 100 * inventa / len(sin_dias), 0)

# cuatro avisos de la muestra para el cuadro de ejemplos y seis de fuera de ella para el ejercicio de lectura
SI_NO = {True: "con cirugía", False: "sin cirugía"}
ficha = lambda zona, cirugia, dias: (zona, SI_NO[cirugia], "no consta" if dias is None else f"{dias} días")


def fila_aviso(p, e="e1", respuesta=True):
    v, s = ficha(p["zona"], p["cirugia"], p["dias"]), ficha(p[f"{e}_zona"], p[f"{e}_cirugia"], p[f"{e}_dias"])
    marca = lambda a, b: a if (a == b or not respuesta) else rf"\textbf{{{a}}}"
    celdas = [str(p["id"]), p["texto"], "; ".join(marca(a, b) for a, b in zip(s, v))]
    return celdas[:2] + ["; ".join(v)] + celdas[2:] if respuesta else celdas


def elegir(Q, criterio, usados, largo=150):
    p = next(p for p in Q if criterio(p) and p["id"] not in usados and len(p["texto"]) <= largo)
    usados.add(p["id"])
    return p


separadas = lambda rs: [r if j == 0 else [r"\addlinespace[2.5pt] " + r[0]] + r[1:] for j, r in enumerate(rs)]    # aire entre filas de varias líneas
bien = lambda p, e="e1": all(p[f"{e}_{c}"] == p[c] for c in CAMPOS)
solo = lambda p, campo, e="e1": all((p[f"{e}_{c}"] != p[c]) == (c == campo) for c in CAMPOS)
usados = set()
EJEMPLOS = [elegir(M1, lambda p: bien(p) and "No requirió" in p["texto"], usados),
            elegir(M1, lambda p: p["pendiente"] and solo(p, "cirugia"), usados),
            elegir(M1, lambda p: "muñeca" in p["texto"] and solo(p, "zona"), usados),
            elegir(M1, lambda p: p["dias"] is None and solo(p, "dias"), usados)]
filas("cap12_ejemplos", separadas([fila_aviso(p) for p in EJEMPLOS]))
for j, p in enumerate(EJEMPLOS, 1):
    guardar(f"ej-id-{j}", p["id"], 0)
RESTO = [p for p in P if p["muestra"] is None]
LECTURA = [elegir(RESTO, lambda p: p["pendiente"] and solo(p, "cirugia") and p["oficina"] == "B", usados, 120),
           elegir(RESTO, lambda p: bien(p) and p["cirugia"], usados, 130),
           elegir(RESTO, lambda p: "tobillo" in p["texto"] and solo(p, "zona"), usados, 130),
           elegir(RESTO, lambda p: bien(p) and "Tto. conservador" in p["texto"], usados, 120),
           elegir(RESTO, lambda p: p["dias"] is not None and solo(p, "dias") and "semanas" in p["texto"], usados, 140),
           elegir(RESTO, lambda p: p["dias"] is None and solo(p, "dias") and p["oficina"] == "B", usados, 120)]
filas("cap12_lectura", separadas([fila_aviso(p, respuesta=False) for p in LECTURA]))
for j, p in enumerate(LECTURA, 1):
    guardar(f"lec-id-{j}", p["id"], 0)
    if p["dias"] is not None:
        guardar(f"lec-dias-{j}", p["dias"], 0)
LECTURA_MAL = [j for j, p in enumerate(LECTURA, 1) if not bien(p)]
assert LECTURA_MAL == [1, 3, 5, 6]

# ------------------------------------------------------------------ 12.3 cuánto se sabe con una muestra
lo, hi = intervalo(VP + VN, NM); elo, ehi = intervalo_exacto(VP + VN, NM)
guardar("ic-margen", 100 * (hi - lo) / 2, 1); guardar("ic-lo", 100 * lo, 1); guardar("ic-hi", 100 * hi, 1); guardar("ice-lo", 100 * elo, 1); guardar("ice-hi", 100 * ehi, 1)
guardar("ic-raiz", math.sqrt(T1["exactitud"] * (1 - T1["exactitud"]) / NM), 4)
for margen in (5, 3, 2, 1):
    guardar(f"n-margen-{margen}", muestra_necesaria(0.90, margen / 100), 0)
for n_ in (30, 100, 150, 300):
    guardar(f"cota-{n_}", 100 * cota_sin_errores(n_), 2); guardar(f"tres-{n_}", 300 / n_, 2)
# la proporción de cirugías: observada, corregida y verdadera
p_obs = obs / NP
p_cor = corregida(p_obs, T1["sensibilidad"], T1["especificidad"])
guardar("p-obs", 100 * p_obs, 1); guardar("p-cor", 100 * p_cor, 1); guardar("p-ver", 100 * ver / NP, 1); guardar("n-cor", NP * p_cor, 0)
guardar("p-directa", 100 * (VP + FN) / NM, 1)
dlo, dhi = intervalo(VP + FN, NM)
guardar("p-directa-lo", 100 * dlo, 0); guardar("p-directa-hi", 100 * dhi, 0)
guardar("p-obs-dec", p_obs, 3)
guardar("cor-num", imp("p-obs-dec") + imp("especificidad") - 1, 3); guardar("cor-den", imp("sensibilidad") + imp("especificidad") - 1, 3)
assert round(100 * imp("cor-num") / imp("cor-den"), 1) == imp("p-cor")
esp_lo, esp_hi = intervalo(VN, FP + VN)
guardar("esp-lo", 100 * esp_lo, 1); guardar("esp-hi", 100 * esp_hi, 1)
guardar("p-cor-lo", 100 * corregida(p_obs, T1["sensibilidad"], esp_lo), 0); guardar("p-cor-hi", 100 * corregida(p_obs, T1["sensibilidad"], esp_hi), 0)
# hacia adelante: lo que observaría el extractor con las tasas de la muestra si la proporción verdadera fuera la real
guardar("p-adelante", 100 * ((ver / NP) * T1["sensibilidad"] + (1 - ver / NP) * (1 - T1["especificidad"])), 1)
# el costo medio de un siniestro con cirugía, visto a través del extractor
guardar("costo-falsos", media([p["costo"] for p in P if p["e1_cirugia"] and not p["cirugia"]]), 0)
VPt, FPt, FNt, VNt = matriz([p["cirugia"] for p in P], [p["e1_cirugia"] for p in P])
guardar("t-vp", VPt, 0); guardar("t-fp", FPt, 0); guardar("t-fn", FNt, 0); guardar("t-vn", VNt, 0); guardar("t-exactitud", 100 * (VPt + VNt) / NP, 1)
guardar("t-precision", 100 * VPt / (VPt + FPt), 0); guardar("t-especificidad", 100 * VNt / (VNt + FPt), 1); guardar("t-sensibilidad", 100 * VPt / (VPt + FNt), 1)

# el recuadro fechado de la sección 12.2: una exactitud del 91 % medida en 100 casos
rlo, rhi = intervalo(91, 100)
guardar("rec-lo", 100 * rlo, 0); guardar("rec-hi", 100 * rhi, 0)

# ------------------------------------------------------------------ 12.4 repetir y votar
EJEC = ("e1", "e2", "e3")
for e in EJEC:
    guardar(f"ex-{e}", 100 * (1 - errores(P, e, "cirugia") / NP), 1)
votos = [voto([p[f"{e}_cirugia"] for e in EJEC]) for p in P]
unan = [len({p[f"{e}_cirugia"] for e in EJEC}) == 1 for p in P]
mal_voto = [v != p["cirugia"] for v, p in zip(votos, P)]
guardar("voto-ex", 100 * (1 - sum(mal_voto) / NP), 1); guardar("voto-mal", sum(mal_voto), 0)
guardar("unan", sum(unan), 0); guardar("unan-pct", 100 * sum(unan) / NP, 1); guardar("nounan", NP - sum(unan), 0); guardar("nounan-pct", 100 * (1 - sum(unan) / NP), 1)
guardar("unan-mal", sum(u and m for u, m in zip(unan, mal_voto)), 0); guardar("nounan-mal", sum((not u) and m for u, m in zip(unan, mal_voto)), 0)
guardar("unan-mal-pct", 100 * imp("unan-mal") / imp("unan"), 1); guardar("nounan-mal-pct", 100 * imp("nounan-mal") / imp("nounan"), 0)
guardar("revisar-quita-pct", 100 * imp("nounan-mal") / imp("voto-mal"), 0)
guardar("revisar-ex", 100 * (1 - imp("unan-mal") / NP), 1); guardar("nounan-horas", imp("nounan") * MINUTOS / 60, 1)
pend = [p for p in P if p["pendiente"]]
guardar("pend", len(pend), 0); guardar("pend-pct", 100 * len(pend) / NP, 1)
guardar("pend-unan-mal", sum(all(p[f"{e}_cirugia"] for e in EJEC) for p in pend), 0); guardar("pend-voto-mal", sum(voto([p[f"{e}_cirugia"] for e in EJEC]) for p in pend), 0)
assert imp("pend-unan-mal") <= imp("unan-mal")
for p_, k in ((0.9, 3), (0.9, 5), (0.75, 3), (0.75, 5), (0.6, 3), (0.6, 5), (0.2, 3)):
    guardar(f"may-{int(100 * p_)}-{k}", 100 * mayoria(p_, k), 1)
guardar("unan-teo-90", 100 * unanimes(0.9, 3), 1); guardar("unan-teo-20", 100 * unanimes(0.2, 3), 1)
# un modelo sencillo del caso: una fracción s de los avisos es una trampa en la que cada respuesta acierta con probabilidad 0.2
S_TRAMPA, P_TRAMPA, P_RESTO = 0.10, 0.20, 0.97
mezcla = lambda k: (1 - S_TRAMPA) * mayoria(P_RESTO, k) + S_TRAMPA * mayoria(P_TRAMPA, k)
guardar("mez-1", 100 * mezcla(1), 1); guardar("mez-3", 100 * mezcla(3), 1); guardar("mez-5", 100 * mezcla(5), 1); guardar("mez-techo", 100 * (1 - S_TRAMPA), 0)
guardar("mez-s", 100 * S_TRAMPA, 0); guardar("mez-p-trampa", 100 * P_TRAMPA, 0); guardar("mez-p-resto", 100 * P_RESTO, 0)
guardar("may-97-3", 100 * mayoria(P_RESTO, 3), 2); guardar("may-97-5", 100 * mayoria(P_RESTO, 5), 2); guardar("may-20-5", 100 * mayoria(P_TRAMPA, 5), 1)
ob, az, ka = acuerdo([p["e1_cirugia"] for p in P], [p["e2_cirugia"] for p in P])
guardar("ac-obs", 100 * ob, 1); guardar("ac-azar", 100 * az, 1); guardar("kappa", ka, 2)

# ------------------------------------------------------------------ 12.5 recuperar la cláusula que responde
# Póliza hipotética de vida de grupo, redactada para el ejemplo
CLAUSULAS = [("Cobertura", "La aseguradora paga el capital asegurado a los beneficiarios si el asegurado fallece por cualquier causa durante la vigencia de la póliza."),
             ("Suicidio", "El suicidio del asegurado queda cubierto solo si ocurre después de dos años de vigencia continua de la póliza."),
             ("Exclusiones", "No se cubre el fallecimiento causado por guerra, por actos delictivos del asegurado o por deportes de alto riesgo no declarados."),
             ("Accidente", "Si el fallecimiento se debe a un accidente, la aseguradora paga un capital adicional igual al capital asegurado."),
             ("Invalidez", "Si el asegurado queda en invalidez total y permanente antes de los 65 años, la aseguradora anticipa el pago del capital asegurado."),
             ("Declaraciones", "Las declaraciones falsas del asegurado sobre su salud permiten a la aseguradora anular la póliza durante los dos primeros años."),
             ("Primas", "La prima se paga por meses anticipados; la falta de pago durante sesenta días deja la póliza sin efecto."),
             ("Beneficiarios", "A falta de beneficiarios designados, el capital asegurado se paga a los herederos legales del asegurado.")]
PREGUNTAS = ["¿Cubre la póliza el suicidio del asegurado durante el primer año?",
             "¿Se paga el capital si el asegurado se quita la vida en el primer año?",
             "¿Qué ocurre si el asegurado deja de pagar la prima?"]
IX = Indice([t for _, t in CLAUSULAS])
SIM = [IX.similitudes(q) for q in PREGUNTAS]
NC = len(CLAUSULAS)
orden = lambda s_: sorted(range(NC), key=lambda j: -s_[j])
negrita = lambda j, s_: rf"$\mathbf{{{s_[j]:.3f}}}$" if j in orden(s_)[:2] else f"${s_[j]:.3f}$"
filas("cap12_clausulas", separadas([[str(j + 1), rf"\emph{{{CLAUSULAS[j][0]}.}} {CLAUSULAS[j][1]}", negrita(j, SIM[0]), negrita(j, SIM[1])] for j in range(NC)]))
guardar("nc", NC, 0); guardar("vocab", len(IX.vocabulario), 0)
for q in range(3):
    o = orden(SIM[q])
    guardar(f"q{q + 1}-primera", o[0] + 1, 0); guardar(f"q{q + 1}-segunda", o[1] + 1, 0)
    guardar(f"q{q + 1}-sim-1", SIM[q][o[0]], 3); guardar(f"q{q + 1}-sim-2", SIM[q][o[1]], 3)
guardar("q2-sim-suicidio", SIM[1][1], 3)
assert (imp("q1-primera"), imp("q1-segunda")) == (2, 3) and imp("q2-primera") == 4 and imp("q3-primera") == 7
# la cuenta a mano de la pregunta 1 con la cláusula del suicidio
vq, vc = IX.vector(IX.docs and __import__("lenguaje").palabras(PREGUNTAS[0])), IX.pesos[1]
guardar("ln8", math.log(NC / 1), 4); guardar("ln2", math.log(NC / 4), 4); guardar("ln87", math.log(NC / 7), 4); guardar("ln4", math.log(NC / 2), 4)
assert abs(IX.rareza["suicidio"] - math.log(NC)) < 1e-12 and abs(IX.rareza["asegurado"] - math.log(NC / 7)) < 1e-12 and abs(IX.rareza["poliza"] - math.log(NC / 4)) < 1e-12
producto = sum(vq[w] * vc.get(w, 0.0) for w in vq)
norma = lambda v_: math.sqrt(sum(x * x for x in v_.values()))
guardar("q1-producto", producto, 3); guardar("q1-norma-q", norma(vq), 3); guardar("q1-norma-c", norma(vc), 3); guardar("q1-palabras-c", len(vc), 0)
assert abs(producto / (norma(vq) * norma(vc)) - SIM[0][1]) < 1e-12 and sorted(w for w in vq if w in vc) == ["asegurado", "poliza", "suicidio"]
assert abs(imp("q1-producto") / (imp("q1-norma-q") * imp("q1-norma-c")) - imp("q1-sim-1")) < 0.0006
vc3 = IX.pesos[2]
guardar("q1-producto-3", sum(vq[w] * vc3.get(w, 0.0) for w in vq), 3); guardar("q1-norma-3", norma(vc3), 3); guardar("q1-palabras-3", len(vc3), 0)
assert sorted(w for w in vq if w in vc3) == ["asegurado", "cubre"] and abs(imp("q1-producto-3") / (imp("q1-norma-q") * imp("q1-norma-3")) - imp("q1-sim-2")) < 0.0006

# ------------------------------------------------------------------ 12.6 una traducción de R a Python con un error sembrado
LX = [float(H.l(x)) for x in range(H.x0, H.omega + 1)]         # l_15, l_16… l_106: en R, lx[1] es l_15; en Python, lx[0]


def renta(lx, x, n, i):
    """Renta temporal anticipada: la traducción correcta."""
    v, pos = 1 / (1 + i), x - 15
    return sum(v**k * lx[pos + k] for k in range(n)) / lx[pos]


def renta_traducida(lx, x, n, i):
    """La traducción con el error sembrado: conserva el «+ 1» de R, que cuenta desde 1."""
    v, pos = 1 / (1 + i), x - 15 + 1
    return sum(v**k * lx[pos + k] for k in range(n)) / lx[pos]


assert abs(renta(LX, X, PLAZO, I) - AN) < 1e-12 and abs(renta_traducida(LX, X, PLAZO, I) - VH.a(X + 1, PLAZO)) < 1e-12
guardar("tr-bien", renta(LX, X, PLAZO, I), 4); guardar("tr-mal", renta_traducida(LX, X, PLAZO, I), 4)
guardar("tr-dif-pct", 100 * (1 - renta_traducida(LX, X, PLAZO, I) / AN), 2)
PRUEBAS_TR = []                                         # (clave, valor esperado, valor obtenido con la traducción, ¿la descubre?)
PRUEBAS_TR.append(("conocido", AN, renta_traducida(LX, X, PLAZO, I)))
PRUEBAS_TR.append(("unpago", 1.0, renta_traducida(LX, X, 1, I)))
p40 = 1 - H.q(X)
rec = 1 + p40 / (1 + I) * renta_traducida(LX, X + 1, PLAZO - 1, I)
PRUEBAS_TR.append(("recursion", renta_traducida(LX, X, PLAZO, I), rec))
PRUEBAS_TR.append(("sininteres", 1 + H.e(X), renta_traducida(LX, X, H.omega - X, 0.0)))
PRUEBAS_TR.append(("cota", VH.cierta(PLAZO), renta_traducida(LX, X, PLAZO, I)))
for clave, esperado, obtenido in PRUEBAS_TR:
    guardar(f"tr-{clave}-esp", esperado, 4); guardar(f"tr-{clave}-obt", obtenido, 4)
assert abs(renta(LX, X, H.omega - X, 0.0) - (1 + H.e(X))) < 1e-9 and abs(1 + p40 / (1 + I) * renta(LX, X + 1, PLAZO - 1, I) - AN) < 1e-12
assert imp("tr-unpago-obt") == 1 and imp("tr-cota-obt") < imp("tr-cota-esp") and imp("tr-recursion-esp") != imp("tr-recursion-obt")
try:
    renta_traducida(LX, 105, 1, I)
    raise AssertionError("la última edad debería fallar")
except ZeroDivisionError:
    pass
assert renta(LX, 105, 1, I) == 1.0
guardar("tr-e40", H.e(X), 2); guardar("tr-e41", H.e(X + 1), 2)

# ------------------------------------------------------------------ 12.8 privacidad y sesgo
cuenta = Counter((p["sexo"], p["edad"], p["ocupacion"], p["zona"]) for p in P)
unicos = sum(cuenta[(p["sexo"], p["edad"], p["ocupacion"], p["zona"])] == 1 for p in P)
guardar("unicos", unicos, 0); guardar("unicos-pct", 100 * unicos / NP, 0)
cuenta3 = Counter((p["sexo"], p["edad"], p["ocupacion"]) for p in P)
guardar("unicos-3", sum(cuenta3[(p["sexo"], p["edad"], p["ocupacion"])] == 1 for p in P), 0); guardar("unicos-3-pct", 100 * imp("unicos-3") / NP, 0)
decada = lambda p: p["edad"] // 10
cuenta10 = Counter((p["sexo"], decada(p), p["ocupacion"], p["zona"]) for p in P)
unicos10 = sum(cuenta10[(p["sexo"], decada(p), p["ocupacion"], p["zona"])] == 1 for p in P)
guardar("unicos-10", unicos10, 0); guardar("unicos-10-pct", 100 * unicos10 / NP, 0)
OF = {o: [p for p in P if p["oficina"] == o] for o in "AB"}
OFM = {o: [p for p in M1 if p["oficina"] == o] for o in "AB"}
for o in "AB":
    guardar(f"of-n-{o}", len(OF[o]), 0); guardar(f"of-err-{o}", errores(OF[o], "e1", "zona"), 0); guardar(f"of-pct-{o}", 100 * errores(OF[o], "e1", "zona") / len(OF[o]), 1)
    guardar(f"ofm-n-{o}", len(OFM[o]), 0); guardar(f"ofm-err-{o}", errores(OFM[o], "e1", "zona"), 0); guardar(f"ofm-pct-{o}", 100 * errores(OFM[o], "e1", "zona") / len(OFM[o]), 1)
z_m, pv_m = dos_proporciones(imp("ofm-err-B"), imp("ofm-n-B"), imp("ofm-err-A"), imp("ofm-n-A"))
z_t, pv_t = dos_proporciones(imp("of-err-B"), imp("of-n-B"), imp("of-err-A"), imp("of-n-A"))
guardar("of-z-m", z_m, 2); guardar("of-p-m", 100 * pv_m, 0); guardar("of-z-t", z_t, 2); guardar("of-p-t", 100 * pv_t, 2)
guardar("of-comun-m", (imp("ofm-err-A") + imp("ofm-err-B")) / NM, 4); guardar("of-comun-t", (imp("of-err-A") + imp("of-err-B")) / NP, 4)
guardar("of-et-m", math.sqrt(imp("of-comun-m") * (1 - imp("of-comun-m")) * (1 / imp("ofm-n-A") + 1 / imp("ofm-n-B"))), 4)
guardar("of-et-t", math.sqrt(imp("of-comun-t") * (1 - imp("of-comun-t")) * (1 / imp("of-n-A") + 1 / imp("of-n-B"))), 4)
guardar("of-dif-m", imp("ofm-err-B") / imp("ofm-n-B") - imp("ofm-err-A") / imp("ofm-n-A"), 4); guardar("of-dif-t", imp("of-err-B") / imp("of-n-B") - imp("of-err-A") / imp("of-n-A"), 4)
assert round(imp("of-dif-m") / imp("of-et-m"), 2) == imp("of-z-m") and round(imp("of-dif-t") / imp("of-et-t"), 2) == imp("of-z-t")

# ================================================================== problemas resueltos
# R1: el tamaño de la muestra
guardar("r1-n3", muestra_necesaria(0.90, 0.03), 0); guardar("r1-n3-exacto", 1.96**2 * 0.9 * 0.1 / 0.03**2, 1)
n_cero = math.ceil(math.log(0.05) / math.log(0.98))
guardar("r1-ncero", n_cero, 0); guardar("r1-ncero-exacto", math.log(0.05) / math.log(0.98), 1); guardar("r1-horas3", imp("r1-n3") * MINUTOS / 60, 1)
guardar("r1-horas-cero", n_cero * MINUTOS / 60, 1); guardar("r1-cota", 100 * cota_sin_errores(n_cero), 2); guardar("r1-cota-menos", 100 * cota_sin_errores(n_cero - 1), 3)
N_GRANDE = 60_000
guardar("r1-grande", N_GRANDE, 0); guardar("r1-horas-grande", N_GRANDE * MINUTOS / 60, 0); guardar("r1-pct-grande", 100 * imp("r1-n3") / N_GRANDE, 2)
guardar("r1-pct-600", 100 * imp("r1-n3") / NP, 0); guardar("r1-un-error", 100 * (1 - 0.98**n_cero - n_cero * 0.02 * 0.98 ** (n_cero - 1)), 0)
assert cota_sin_errores(n_cero) <= 0.02 < cota_sin_errores(n_cero - 1)
finita = lambda n_, total: n_ / (1 + (n_ - 1) / total)        # corrección por población finita
guardar("r1-finito", math.ceil(finita(imp("r1-n3"), NP)), 0); guardar("r1-finito-exacto", finita(imp("r1-n3"), NP), 1); guardar("r1-horas-finito", math.ceil(finita(imp("r1-n3"), NP)) * MINUTOS / 60, 1)
guardar("r1-finito-grande", math.ceil(finita(imp("r1-n3"), N_GRANDE)), 0); guardar("r1-divisor", 1 + (imp("r1-n3") - 1) / NP, 2)

# R2: la instrucción revisada, medida en una muestra nueva
E2 = {c: errores(M2, "v2", c) for c in CAMPOS}
for c in CAMPOS:
    guardar(f"r2-err-{c}", E2[c], 0); guardar(f"r2-ex-{c}", 100 * (1 - E2[c] / NM), 1)
z2, pv2 = dos_proporciones(E1["cirugia"], NM, E2["cirugia"], NM)
guardar("r2-z", z2, 2); guardar("r2-p", 100 * pv2, 1); guardar("r2-comun", (E1["cirugia"] + E2["cirugia"]) / (2 * NM), 4)
guardar("r2-et", math.sqrt(imp("r2-comun") * (1 - imp("r2-comun")) * 2 / NM), 4); guardar("r2-dif", (E1["cirugia"] - E2["cirugia"]) / NM, 4)
guardar("r2-viejo-m2", errores(M2, "e1", "cirugia"), 0)
VP2, FP2, FN2, VN2 = matriz([p["cirugia"] for p in M2], [p["v2_cirugia"] for p in M2])
T2 = tasas(VP2, FP2, FN2, VN2)
for k, v in (("vp", VP2), ("fp", FP2), ("fn", FN2), ("vn", VN2)):
    guardar(f"r2-{k}", v, 0)
for k in T2:
    guardar(f"r2-{k}", 100 * T2[k], 1)
obs2 = sum(p["v2_cirugia"] for p in P)
guardar("r2-obs", obs2, 0); guardar("r2-obs-pct", 100 * obs2 / NP, 1); guardar("r2-cor", 100 * corregida(obs2 / NP, T2["sensibilidad"], T2["especificidad"]), 1)
guardar("r2-fp-pend", sum(p["pendiente"] for p in M2 if p["v2_cirugia"] and not p["cirugia"]), 0)
guardar("r2-todo", sum(all(p[f"v2_{c}"] == p[c] for c in CAMPOS) for p in M2), 0)

# R3: corregir el recuento de otra cartera
N3, MARC3 = 2_400, 610
p3 = MARC3 / N3
c3 = corregida(p3, imp("sensibilidad"), imp("especificidad"))
guardar("r3-n", N3, 0); guardar("r3-marc", MARC3, 0); guardar("r3-obs", 100 * p3, 1); guardar("r3-cor", 100 * c3, 1); guardar("r3-casos", N3 * c3, 0)
guardar("r3-num", p3 + imp("especificidad") - 1, 4); guardar("r3-den", imp("sensibilidad") + imp("especificidad") - 1, 3)
guardar("r3-costo-cor", (imp("r3-casos") * imp("costo-si") + (N3 - imp("r3-casos")) * imp("costo-no")) / 1e6, 2)
guardar("r3-costo-obs", (MARC3 * imp("costo-si") + (N3 - MARC3) * imp("costo-no")) / 1e6, 2)
guardar("r3-exceso", imp("r3-costo-obs") - imp("r3-costo-cor"), 2); guardar("r3-exceso-pct", 100 * (imp("r3-costo-obs") / imp("r3-costo-cor") - 1), 0)
guardar("r3-vuelta", imp("r3-casos") * imp("sensibilidad") + (N3 - imp("r3-casos")) * (1 - imp("especificidad")), 0)
guardar("r3-sobran", MARC3 - imp("r3-casos"), 0); guardar("r3-resto", N3 - imp("r3-casos"), 0); guardar("r3-nomarc", N3 - MARC3, 0)
guardar("r3-vuelta-vp", imp("r3-casos") * imp("sensibilidad"), 1); guardar("r3-vuelta-fp", (N3 - imp("r3-casos")) * (1 - imp("especificidad")), 1); guardar("r3-uno-esp", 1 - imp("especificidad"), 3)

# Votar con tres respuestas y revisar los desacuerdos, con el modelo sencillo de la sección 12.4. Era un problema resuelto que se quitó
# del capítulo el 2026-12-24, igual que el de la similitud a mano. Sus cifras (claves r4- y r5-) siguen aquí porque las muestra la hoja
# (Votacion, B16 a B18, y RAG) y porque el cuaderno del docente usa las de la similitud en el ejercicio de la consulta a la póliza.
nu_resto, nu_trampa = 1 - unanimes(P_RESTO, 3), 1 - unanimes(P_TRAMPA, 3)
guardar("r4-nu-resto", 100 * nu_resto, 2); guardar("r4-nu-trampa", 100 * nu_trampa, 1)
revisar = (1 - S_TRAMPA) * nu_resto + S_TRAMPA * nu_trampa
guardar("r4-revisar", 100 * revisar, 1)
un_mal = (1 - S_TRAMPA) * (1 - P_RESTO) ** 3 + S_TRAMPA * (1 - P_TRAMPA) ** 3
guardar("r4-un-mal", 100 * un_mal, 2); guardar("r4-ex-final", 100 * (1 - un_mal), 1); guardar("r4-trampa-un", 100 * (1 - P_TRAMPA) ** 3, 1)
guardar("r4-resto-un", 100 * (1 - P_RESTO) ** 3, 4)
guardar("r4-avisos", NP * revisar, 0); guardar("r4-horas", NP * revisar * MINUTOS / 60, 1)

# La similitud a mano, con la tercera pregunta y las cláusulas 7 y 2 (cuaderno del docente y hoja RAG)
vq3 = IX.vector(__import__("lenguaje").palabras(PREGUNTAS[2]))
assert sorted(vq3) == ["asegurado", "deja", "ocurre", "prima"]
assert all(abs(vq3[w] - math.log(NC)) < 1e-12 for w in ("prima", "deja", "ocurre"))
guardar("r5-norma-q", norma(vq3), 3); guardar("r5-norma-7", norma(IX.pesos[6]), 3); guardar("r5-norma-2", norma(IX.pesos[1]), 3)
guardar("r5-prod-7", sum(vq3[w] * IX.pesos[6].get(w, 0) for w in vq3), 3); guardar("r5-prod-2", sum(vq3[w] * IX.pesos[1].get(w, 0) for w in vq3), 3)
guardar("r5-sim-7", SIM[2][6], 3); guardar("r5-sim-2", SIM[2][1], 3)
assert sorted(w for w in vq3 if w in IX.pesos[6]) == ["deja", "prima"] and sorted(w for w in vq3 if w in IX.pesos[1]) == ["asegurado", "ocurre"]
assert abs(imp("r5-prod-7") / (imp("r5-norma-q") * imp("r5-norma-7")) - imp("r5-sim-7")) < 0.0006
assert abs(imp("r5-prod-2") / (imp("r5-norma-q") * imp("r5-norma-2")) - imp("r5-sim-2")) < 0.0006

# R6: un seguro temporal traducido con el descuento corrido un año
def seguro(tabla, x, n, i):
    return sum((1 + i) ** -(k + 1) * tabla.d(x + k) for k in range(n)) / tabla.l(x)


def seguro_mal(tabla, x, n, i):
    """Error sembrado: descuenta k años en lugar de k + 1."""
    return sum((1 + i) ** -k * tabla.d(x + k) for k in range(n)) / tabla.l(x)


assert abs(seguro(H, X, PLAZO, I) - A1) < 1e-12 and abs(seguro_mal(H, X, PLAZO, I) - (1 + I) * A1) < 1e-12
guardar("r6-bien", A1, 5); guardar("r6-mal", seguro_mal(H, X, PLAZO, I), 5); guardar("r6-E", VH.E(PLAZO, X), 5)
guardar("r6-ident-esp", 1 - D_ * AN, 5); guardar("r6-ident-obt", seguro_mal(H, X, PLAZO, I) + VH.E(PLAZO, X), 5)
guardar("r6-q", H.tqx(PLAZO, X), 5); guardar("r6-sinint-mal", seguro_mal(H, X, PLAZO, 0.0), 5)
guardar("r6-uno-esp", H.q(X) / (1 + I), 6); guardar("r6-uno-obt", seguro_mal(H, X, 1, I), 6); guardar("r6-q40", H.q(X), 6)
guardar("r6-prima-mal", C * seguro_mal(H, X, PLAZO, I) / AN, 2); guardar("r6-razon", 1 + I, 2)
assert abs(seguro(H, X, PLAZO, 0.0) - H.tqx(PLAZO, X)) < 1e-12 and abs(seguro_mal(H, X, PLAZO, 0.0) - H.tqx(PLAZO, X)) < 1e-12
assert abs(A1 + VH.E(PLAZO, X) - (1 - D_ * AN)) < 1e-12

# R7: la pensión de la mujer de 65 años, con tres errores sembrados
from mortalidad import iess2020
from seguros import Valores
M_ = iess2020("m"); VM = Valores(M_, I)
XR, PRIMA_R, ESP_FALSA = 65, 60_000, 25
guardar("r7-e65", M_.e(XR), 1); guardar("r7-a65", VM.a(XR), 4); guardar("r7-pen", PRIMA_R / VM.a(XR), 0)                 # sin centavos, como en el capítulo 5
a_venc = (1 - (1 + I) ** -ESP_FALSA) / I
guardar("r7-falsa", ESP_FALSA, 0); guardar("r7-avenc", a_venc, 4); guardar("r7-pen-mal", PRIMA_R / imp("r7-avenc"), 2)
n21 = round(M_.e(XR))
guardar("r7-n21", n21, 0); guardar("r7-cierta21", VM.cierta(n21), 4); guardar("r7-pen-21", PRIMA_R / imp("r7-cierta21"), 2)
guardar("r7-baja", 100 * (1 - imp("r7-pen-mal") / imp("r7-pen")), 1); guardar("r7-baja-21", 100 * (1 - imp("r7-pen-21") / imp("r7-pen")), 1)
guardar("r7-v25", (1 + I) ** -ESP_FALSA, 4)
assert n21 == 21 and VM.cierta(n21) > VM.a(XR)

# R8: ¿se equivoca igual con las dos oficinas? (los números son los de la sección 12.8); una muestra de 150 avisos por oficina
pa, pb = imp("of-pct-A") / 100, imp("of-pct-B") / 100
et_150 = math.sqrt(((pa + pb) / 2) * (1 - (pa + pb) / 2) * 2 / 150)
guardar("r8-et-150", et_150, 4); guardar("r8-z-150", (pb - pa) / et_150, 1); guardar("r8-media", (pa + pb) / 2, 3)

# ================================================================== ejercicios
# sección 12.1
PX = probabilidades([1.5, 1.0, 0.0], 1.0); PY = probabilidades([1.5, 1.0, 0.0], 0.5)
for j in range(3):
    guardar(f"x11-p{j + 1}", PX[j], 3); guardar(f"x11-q{j + 1}", PY[j], 3)
guardar("x12-coinciden", 0.6**2 + 0.3**2 + 0.1**2, 2); guardar("x12-cond", 0.6**2 / (0.6**2 + 0.3**2 + 0.1**2), 2); guardar("x12-tres", 0.6**3 + 0.3**3 + 0.1**3, 3); guardar("x12-distintas", 100 * (1 - 0.6**3 - 0.3**3 - 0.1**3), 1)
guardar("x12-cond-pct", 100 * imp("x12-cond"), 0); guardar("x12-falsa-pct", 100 - 100 * imp("x12-cond"), 0)
# sección 12.2
guardar("x22-prec-5", 100 * 0.05 * 0.95 / (0.05 * 0.95 + 0.95 * 0.13), 1); guardar("x22-prec-50", 100 * 0.5 * 0.95 / (0.5 * 0.95 + 0.5 * 0.13), 1)
guardar("x22-prec-18", 100 * 0.185 * 0.95 / (0.185 * 0.95 + 0.815 * 0.13), 1)
# sección 12.3
kp = NM - E1["zona"]
lo_p, hi_p = intervalo(kp, NM)
guardar("x31-bien", kp, 0); guardar("x31-margen", 100 * (hi_p - lo_p) / 2, 1); guardar("x31-lo", 100 * lo_p, 1); guardar("x31-hi", 100 * hi_p, 1)
guardar("x31-p", kp / NM, 3); guardar("x31-q", 1 - imp("x31-p"), 3)
guardar("x32-n", muestra_necesaria(0.95, 0.02), 0); guardar("x32-exacto", 1.96**2 * 0.95 * 0.05 / 0.02**2, 1)
guardar("x33-cota", 100 * cota_sin_errores(60), 2); guardar("x33-tres", 300 / 60, 0)
guardar("x34-cor", 100 * corregida(0.30, 0.90, 0.85), 0); guardar("x34-vuelta", 100 * (0.20 * 0.90 + 0.80 * 0.15), 0)
# sección 12.4
guardar("x41-3", 100 * mayoria(0.8, 3), 1); guardar("x41-5", 100 * mayoria(0.8, 5), 1); guardar("x41-un", 100 * unanimes(0.8, 3), 1)
tab = Counter((p["e1_cirugia"], p["e2_cirugia"]) for p in P)
guardar("x43-ss", tab[(True, True)], 0); guardar("x43-sn", tab[(True, False)], 0); guardar("x43-ns", tab[(False, True)], 0); guardar("x43-nn", tab[(False, False)], 0)
guardar("x43-si-1", tab[(True, True)] + tab[(True, False)], 0); guardar("x43-si-2", tab[(True, True)] + tab[(False, True)], 0)
assert abs(ob - (tab[(True, True)] + tab[(False, False)]) / NP) < 1e-12
# sección 12.6: otra traducción defectuosa, que descuenta un año de más
guardar("x62-valor", AN / (1 + I), 4); guardar("x62-uno", 1 / (1 + I), 4); guardar("x62-rec", 1 + (AN - 1) / (1 + I), 4); guardar("x62-sinint", 1 + H.e(X), 4)
assert abs(1 + (1 - H.q(X)) / (1 + I) * (VH.a(X + 1, PLAZO - 1) / (1 + I)) - (1 + (AN - 1) / (1 + I))) < 1e-12
# sección 12.7
guardar("x71-mal", (1 - H.q(X)) ** PLAZO, 4); guardar("x71-bien", H.tpx(PLAZO, X), 4); guardar("x71-q40", H.q(X), 5); guardar("x71-q59", H.q(X + PLAZO - 1), 5)
guardar("x71-fallecimientos-mal", 1000 * (1 - imp("x71-mal")), 0); guardar("x71-fallecimientos-bien", 1000 * (1 - imp("x71-bien")), 0)
# problemas propuestos del final: tres afirmaciones de un modelo, una de ellas imposible
guardar("x91-mixto", A1 + VH.E(PLAZO, X), 4); guardar("x91-ident", 1 - imp("d") * imp("an"), 4); guardar("x91-falsa", 14.2105, 4); guardar("x91-cierta", VH.cierta(PLAZO), 4)
guardar("x91-prima-mixto", C * (A1 + VH.E(PLAZO, X)) / AN, 2)
assert imp("x91-falsa") > imp("x91-cierta") and imp("x91-mixto") == imp("x91-ident")
# con Python: la segunda ejecución del extractor en la muestra revisada
VPb, FPb, FNb, VNb = matriz([p["cirugia"] for p in M1], [p["e2_cirugia"] for p in M1])
Tb = tasas(VPb, FPb, FNb, VNb)
for k, v in (("vp", VPb), ("fp", FPb), ("fn", FNb), ("vn", VNb)):
    guardar(f"x94-{k}", v, 0)
for k in Tb:
    guardar(f"x94-{k}", 100 * Tb[k], 1)
ob12, az12, ka12 = acuerdo([p["e1_cirugia"] for p in M1], [p["e2_cirugia"] for p in M1])
guardar("x94-acuerdo", 100 * ob12, 1); guardar("x94-kappa", ka12, 2)
# un plan de validación para 60,000 avisos
guardar("x92-errores", N_GRANDE * 0.03, 0); guardar("x92-n", muestra_necesaria(0.97, 0.01), 0); guardar("x92-horas", muestra_necesaria(0.97, 0.01) * MINUTOS / 60, 0)
guardar("x92-exacto", 1.96**2 * 0.97 * 0.03 / 0.01**2, 1)

# ================================================================== cifras añadidas para los problemas y para el ejercicio con Excel
# R1: el margen que queda con la muestra corregida por población finita
nf = imp("r1-finito")
guardar("r1-margen-finito", 100 * 1.96 * math.sqrt(0.9 * 0.1 / nf) * math.sqrt((NP - nf) / (NP - 1)), 2)
guardar("r1-tres", 3 / 0.02, 0)
# R2: la cuenta de la proporción corregida, con las cifras que se imprimen
guardar("r2-obs-dec", obs2 / NP, 4); guardar("r2-esp-dec", T2["especificidad"], 4)
guardar("r2-cor-num", imp("r2-obs-dec") + imp("r2-esp-dec") - 1, 4); guardar("r2-cor-den", imp("r2-esp-dec"), 4)
assert FN2 == 0 and round(100 * imp("r2-cor-num") / imp("r2-cor-den"), 1) == imp("r2-cor")
guardar("r2-pct-viejo", 100 * E1["cirugia"] / NM, 1); guardar("r2-pct-nuevo", 100 * E2["cirugia"] / NM, 1); guardar("r2-total-err", E1["cirugia"] + E2["cirugia"], 0); guardar("r2-2m", 2 * NM, 0)
guardar("r2-marc", VP2 + FP2, 0); guardar("r2-m-si", VP2 + FN2, 0); guardar("r2-m-no", FP2 + VN2, 0); guardar("r2-n-cor", NP * corregida(obs2 / NP, T2["sensibilidad"], T2["especificidad"]), 0)
assert round(imp("r2-dif") / imp("r2-et"), 2) == imp("r2-z"), (imp("r2-dif") / imp("r2-et"), imp("r2-z"))
# R3: la proporción observada con cuatro decimales, para que la cuenta impresa cuadre
guardar("r3-obs-dec", p3, 4)
assert round(imp("r3-obs-dec") + imp("especificidad") - 1, 4) == imp("r3-num") and round(100 * imp("r3-num") / imp("r3-den"), 1) == imp("r3-cor")
# Votación con revisión: las tres salidas posibles suman uno (solo lo muestra la hoja)
guardar("r4-un-bien", 100 * ((1 - S_TRAMPA) * P_RESTO**3 + S_TRAMPA * P_TRAMPA**3), 2); guardar("r4-revisar-2", 100 * revisar, 2)
assert abs(imp("r4-un-bien") + imp("r4-un-mal") + imp("r4-revisar-2") - 100) < 1e-9
# La misma pregunta con otras palabras (solo lo comprueba la hoja RAG)
ALT = "¿Qué ocurre si el asegurado no abona la cuota?"
vqa = IX.vector(__import__("lenguaje").palabras(ALT))
assert sorted(vqa) == ["asegurado", "ocurre"], sorted(vqa)
sim_alt = IX.similitudes(ALT)
orden_alt = sorted(range(NC), key=lambda j: -sim_alt[j])
guardar("r5-alt-norma-q", norma(vqa), 3); guardar("r5-alt-sim-2", sim_alt[1], 3); guardar("r5-alt-sim-7", sim_alt[6], 3)
guardar("r5-alt-primera", orden_alt[0] + 1, 0); guardar("r5-alt-segunda", orden_alt[1] + 1, 0); guardar("r5-alt-sim-segunda", sim_alt[orden_alt[1]], 3)
assert orden_alt[0] == 1 and sim_alt[6] == 0
assert abs(imp("r5-prod-2") / (imp("r5-alt-norma-q") * imp("r5-norma-2")) - imp("r5-alt-sim-2")) < 0.0006
# R6: la identidad con cuatro decimales y la prima sin centavos
guardar("r6-ident-4", 1 - imp("d") * imp("an"), 4); guardar("r6-prima-mal-0", C * seguro_mal(H, X, PLAZO, I) / AN, 0)
assert imp("r6-ident-4") == round(1 - D_ * AN, 4) and round(C * imp("r6-mal") / imp("an")) == imp("r6-prima-mal-0") and round(imp("prima") * 1.04) == imp("r6-prima-mal-0")
assert round(imp("r6-mal") + imp("r6-E"), 5) == imp("r6-ident-obt") and round(imp("r6-mal") / imp("r6-bien"), 2) == imp("r6-razon")
# R7: diferencia con la pensión correcta
guardar("r7-dif", imp("r7-pen") - imp("r7-pen-mal"), 0)
assert round(PRIMA_R / imp("r7-avenc"), 2) == imp("r7-pen-mal") and round(PRIMA_R / imp("r7-cierta21"), 2) == imp("r7-pen-21")
# R8: el contraste ji cuadrado de la tabla de dos por dos da el cuadrado de z
def ji2(k1, n1, k2, n2):
    total, k = n1 + n2, k1 + k2
    esperados = [(n1 * k / total, k1), (n1 * (total - k) / total, n1 - k1), (n2 * k / total, k2), (n2 * (total - k) / total, n2 - k2)]
    return sum((o - e) ** 2 / e for e, o in esperados)


guardar("r8-ji2-m", ji2(imp("ofm-err-B"), imp("ofm-n-B"), imp("ofm-err-A"), imp("ofm-n-A")), 1); guardar("r8-ji2-t", ji2(imp("of-err-B"), imp("of-n-B"), imp("of-err-A"), imp("of-n-A")), 1)
assert round(imp("of-z-m") ** 2, 1) == imp("r8-ji2-m") and round(imp("of-z-t") ** 2, 1) == imp("r8-ji2-t"), (imp("of-z-m") ** 2, imp("r8-ji2-m"), imp("of-z-t") ** 2, imp("r8-ji2-t"))
guardar("r8-dif", pb - pa, 3)
assert round(imp("r8-dif") / imp("r8-et-150"), 1) == imp("r8-z-150")
# ejercicio con Excel: la primera instrucción en la segunda muestra, una cuarta parte de avisos difíciles y otra temperatura
VPx, FPx, FNx, VNx = matriz([p["cirugia"] for p in M2], [p["e1_cirugia"] for p in M2])
Tx = tasas(VPx, FPx, FNx, VNx)
for k, v in (("vp", VPx), ("fp", FPx), ("fn", FNx), ("vn", VNx)):
    guardar(f"xl-m2-{k}", v, 0)
for k in Tx:
    guardar(f"xl-m2-{k}", 100 * Tx[k], 1)
guardar("xl-m2-cor", 100 * corregida(sum(p["e1_cirugia"] for p in P) / NP, Tx["sensibilidad"], Tx["especificidad"]), 1)
for k in (1, 3, 9):
    guardar(f"xl-voto{k}-25", 100 * (0.75 * mayoria(P_RESTO, k) + 0.25 * mayoria(P_TRAMPA, k)), 1)
PZ = probabilidades([c[2] for c in CANDIDATAS], 0.3)
guardar("xl-p-03", PZ[0], 3); guardar("xl-coinc-03", sum(y * y for y in PZ), 3)
# propuestos del final
guardar("x91-prima-redonda", C * (A1 + VH.E(PLAZO, X)) / AN, 0)
assert round(C * imp("x91-mixto") / imp("an")) == imp("x91-prima-redonda")
guardar("x93-ln", -math.log(0.05), 3)
# más cifras de los problemas resueltos
guardar("r1-n3-menos", imp("r1-n3") - 1, 0); guardar("r1-pct-horas", 100 * imp("r1-finito") / NP, 0)
assert abs(imp("r1-n3") / imp("r1-divisor") - imp("r1-finito-exacto")) < 0.05
guardar("r2-prec-dec", T2["precision"], 3)
guardar("r6-q40-5", H.q(X), 5); guardar("r6-uno-esp-5", H.q(X) / (1 + I), 5); guardar("r6-uno-obt-5", seguro_mal(H, X, 1, I), 5)
assert round(imp("r6-q40-5") / 1.04, 5) == imp("r6-uno-esp-5") and imp("r6-uno-obt-5") == imp("r6-q40-5")
guardar("ofm-err", imp("ofm-err-A") + imp("ofm-err-B"), 0); guardar("of-err", imp("of-err-A") + imp("of-err-B"), 0)
assert imp("ofm-err") / NM - imp("of-comun-m") < 5e-5 and imp("of-err") / NP == imp("of-comun-t")

# cifras que solo usan las respuestas y el cuaderno de soluciones
guardar("t-bien", imp("t-vp") + imp("t-vn"), 0); guardar("t-si", imp("t-vp") + imp("t-fn"), 0); guardar("t-no", imp("t-fp") + imp("t-vn"), 0); guardar("t-marc", imp("t-vp") + imp("t-fp"), 0)
guardar("t-precision-1", 100 * imp("t-vp") / imp("t-marc"), 1)
guardar("x34-falsos", 100 * (1 - 0.85), 0)
guardar("x43-acuerdan", imp("x43-ss") + imp("x43-nn"), 0); guardar("x43-p1", imp("x43-si-1") / NP, 4); guardar("x43-p2", imp("x43-si-2") / NP, 4)
# una tabla de tres edades hecha a mano para probar la función traducida: l = 100, 90 y 60; dos pagos sin interés
guardar("x61-bien", (100 + 90) / 100, 2); guardar("x61-mal", (90 + 60) / 90, 2)
guardar("x71-veces", H.q(X + PLAZO - 1) / H.q(X), 1)
si1m, si2m = sum(p["e1_cirugia"] for p in M1), sum(p["e2_cirugia"] for p in M1)
guardar("x94-si-1", si1m, 0); guardar("x94-si-2", si2m, 0); guardar("x94-azar", 100 * az12, 1); guardar("x94-coinciden", round(ob12 * NM), 0); guardar("x94-errores", FPb + FNb, 0)
guardar("x94-dif", 100 * (FPb + FNb - E1["cirugia"]) / NM, 1)
assert abs(az12 - (si1m * si2m + (NM - si1m) * (NM - si2m)) / NM**2) < 1e-12
guardar("xl-m2-err", FPx + FNx, 0)
guardar("x92-pct", 100 * muestra_necesaria(0.97, 0.01) / N_GRANDE, 1)
guardar("x33-p4", 100 * 0.96**60, 1)
assert round(PRIMA_R / imp("r7-a65")) == imp("r7-pen")

if __name__ == "__main__":
    N.escribir()
    print("capítulo 12:", len(N.V), "números")
    for k, v in N.V.items():
        print(f"{k:22s}{v}")
    for a in ("cap12_candidatas", "cap12_ejemplos", "cap12_lectura"):
        print((RAIZ / f"numeros/{a}.tex").read_text(encoding="utf-8"))

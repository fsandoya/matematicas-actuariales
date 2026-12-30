"""Comprueba por una segunda vía los resultados del capítulo 12. Aquí los avisos se leen del archivo publicado con el módulo
csv y se cuentan con matrices de numpy; las probabilidades de una mayoría salen de enumerar todas las combinaciones de
respuestas; el intervalo exacto, de buscar la raíz de las colas de la binomial; la proporción corregida, de resolver la
ecuación por bisección; los tamaños de muestra, de probar uno a uno; el índice kappa, de su fórmula para una tabla de dos
por dos; la comparación de proporciones, del contraste ji cuadrado; las similitudes, de una matriz de palabras por
cláusulas, y las rentas y los seguros, de la columna de supervivientes por recursión. Los ejemplos, los problemas y los
ejercicios se repiten con los datos impresos. No usa lenguaje.py (salvo su lista de palabras vacías, que es un dato),
seguros.py ni primas.py."""
import csv
import itertools
import math
import re
import unicodedata
from collections import Counter

import numpy as np
from scipy import optimize, special, stats

from cap04_numeros import N as N4
from cap06_numeros import N as N6
from cap07_numeros import N as N7
from cap08_numeros import N as N8
from cap12_numeros import N
from lenguaje import VACIAS
from mortalidad import RAIZ, iess2020

H, M = iess2020("h"), iess2020("m")
num = N.__getitem__
dato = num                                             # el número tal como está impreso
C, X, PLAZO, I, MINUTOS = 80_000, 40, 20, 0.04, 4
V = 1 / (1 + I)
vistas = set()


def decimales(clave):
    texto = N.V[clave].replace("{,}", "")
    return len(texto.split(".")[1]) if "." in texto else 0


def igual(clave, valor, tol=None):
    """Compara con el número impreso; sin tolerancia solo se admite su redondeo."""
    tol = tol or 0.5 * 10 ** -decimales(clave) + 1e-9
    assert abs(num(clave) - valor) <= tol, (clave, num(clave), valor)
    vistas.add(clave)
    print(f"{clave:20s} libro {num(clave):>12}   segunda vía {valor:.6f}")


def impresa(clave, valor):
    """Una cuenta hecha con los datos impresos debe dar, redondeada, el resultado impreso."""
    assert abs(num(clave) - valor) <= 0.5 * 10 ** -decimales(clave) + 1e-9, ("con los datos impresos", clave, num(clave), valor)
    vistas.add(clave)


def cuadro(nombre):
    """Celdas de un cuadro generado para el libro."""
    limpia = lambda c: c.replace(r"\addlinespace[2.5pt]", "").replace("$", "").replace("{,}", "").strip()
    return [[limpia(c) for c in r.rstrip(" \\").split(" & ")] for r in open(RAIZ / f"numeros/{nombre}.tex", encoding="utf-8").read().strip().split("\n")]


# ---------------------------------------------------------------- los avisos, leídos del archivo
with open(RAIZ / "datos/avisos_sinteticos.csv", encoding="utf-8", newline="") as f:
    lector = csv.reader(f)
    cabecera = next(lector)
    tabla = list(lector)
col = lambda nombre: np.array([r[cabecera.index(nombre)] for r in tabla])
NP = len(tabla)
cir, pend = col("cirugia") == "si", col("pendiente") == "si"
zona, dias, texto, muestra, oficina, ident = col("zona"), col("dias"), col("texto"), col("muestra"), col("oficina"), col("id").astype(int)
costo = col("costo").astype(float)
R = {e: {"cirugia": col(f"{e}_cirugia") == "si", "zona": col(f"{e}_zona"), "dias": col(f"{e}_dias")} for e in ("e1", "e2", "e3", "v2")}
REF = {"cirugia": cir, "zona": zona, "dias": dias}
m1, m2, resto = muestra == "1", muestra == "2", muestra == ""
NM = int(m1.sum())
assert NP == 600 and NM == int(m2.sum()) == 150 and len(set(ident)) == NP
mal = lambda e, campo: R[e][campo] != REF[campo]            # avisos en que una respuesta falla un campo
bien3 = lambda e: ~mal(e, "cirugia") & ~mal(e, "zona") & ~mal(e, "dias")


def confusion(ref, resp):
    c = Counter(zip(ref.tolist(), resp.tolist()))
    return c[(True, True)], c[(False, True)], c[(True, False)], c[(False, False)]            # VP, FP, FN, VN


def wald(k, n):
    p = k / n
    e = stats.norm.ppf(0.975) * math.sqrt(p * (1 - p) / n)
    return p - e, p + e


def despejar(obs, sens, esp):
    """Proporción verdadera que haría marcar al extractor la proporción observada: se busca por bisección."""
    return optimize.brentq(lambda t: t * sens + (1 - t) * (1 - esp) - obs, -1.0, 2.0, xtol=1e-14)


def mayoria(p, k):
    """Probabilidad de que acierten más de la mitad de k respuestas: suma sobre las 2^k combinaciones."""
    return sum(math.prod(p if a else 1 - p for a in combo) for combo in itertools.product((0, 1), repeat=k) if sum(combo) > k / 2)


def todas_iguales(p, k):
    return sum(math.prod(p if a else 1 - p for a in combo) for combo in itertools.product((0, 1), repeat=k) if sum(combo) in (0, k))


def kappa2(a, b, c, d):
    """Índice kappa de una tabla de dos por dos: a y d son los acuerdos."""
    return 2 * (a * d - b * c) / ((a + b) * (b + d) + (a + c) * (c + d))


def ji2(k1, n1, k2, n2):
    estadistico, p, _, _ = stats.chi2_contingency([[k1, n1 - k1], [k2, n2 - k2]], correction=False)
    return estadistico, p


# ================================================================ el caso
igual("n", NP); igual("minutos", MINUTOS); igual("horas", NP * MINUTOS / 60)
igual("caso-obs", R["e1"]["cirugia"].sum()); igual("caso-obs-pct", 100 * R["e1"]["cirugia"].mean()); igual("caso-ver", cir.sum()); igual("caso-ver-pct", 100 * cir.mean())
marc = R["e1"]["cirugia"]
igual("costo-si", costo[cir].mean()); igual("costo-no", costo[~cir].mean()); igual("costo-marc", costo[marc].mean()); igual("costo-nomarc", costo[~marc].mean())
igual("costo-baja", 100 * (1 - costo[marc].mean() / costo[cir].mean())); igual("costo-total", costo.sum()); igual("costo-medio", costo.mean()); igual("costo-veces", costo[cir].mean() / costo[~cir].mean())
igual("costo-falsos", costo[marc & ~cir].mean())
assert abs(cir.sum() * dato("costo-si") + (~cir).sum() * dato("costo-no") - dato("costo-total")) < NP            # los dos promedios reconstruyen el total

# la prima de la estudiante: de la columna de supervivientes
lh = np.array([H.l(x) for x in range(H.x0, H.omega + 1)], dtype=float)
lm = np.array([M.l(x) for x in range(M.x0, M.omega + 1)], dtype=float)
L = lambda x, l=lh: l[x - 15]


def renta(x, n, i=I, l=lh):
    """Renta temporal anticipada por recursión hacia atrás."""
    a = 0.0
    for k in range(n - 1, -1, -1):
        a = 1 + L(x + k + 1, l) / L(x + k, l) / (1 + i) * a if k < n - 1 else 1.0
    return a


def temporal(x, n, i=I):
    return sum((L(x + k) - L(x + k + 1)) / L(x) * (1 + i) ** -(k + 1) for k in range(n))


A1, AN, D = temporal(X, PLAZO), renta(X, PLAZO), 1 - V
igual("A1", A1); igual("an", AN); igual("d", D); igual("prima", C * A1 / AN)
assert dato("prima") == N6["caso-P2"] == N7["P-t"] and dato("an") == N6["caso-a4"] and dato("A1") == N4["caso-tempu-h"] == N6["caso-A"]
impresa("mal-an", (1 - dato("A1")) / dato("d")); impresa("mal-prima", C * dato("A1") / dato("mal-an")); impresa("mal-numerador", C * dato("A1"))
a, b = N.V["mal-prima"], N.V["mal-prima-errata"]
assert sorted(a) == sorted(b) and [j for j in range(len(a)) if a[j] != b[j]] == [1, 2]; vistas.add("mal-prima-errata")       # dos cifras vecinas cambiadas de sitio
impresa("mal-prima-pct", 100 * dato("mal-prima-errata") / dato("prima"))
assert dato("mal-an") > PLAZO                                                    # una renta de 20 pagos no puede pasar de 20

# ================================================================ 12.1 temperatura
cierta = sum(V**k for k in range(PLAZO))
vencida = sum(V**k * L(X + k) / L(X) for k in range(1, PLAZO + 1))
vitalicia = sum(V**k * L(X + k) / L(X) for k in range(H.omega - X + 1))
VALORES = {"an": AN, "cierta": cierta, "vencida": vencida, "an41": renta(X + 1, PLAZO), "vitalicia": vitalicia}
PUNTOS = {"an": 2.0, "cierta": 1.6, "vencida": 0.7, "an41": 0.4, "vitalicia": 0.0}
for nombre in ("cierta", "vencida", "an41", "vitalicia"):
    igual(f"cand-{nombre}", VALORES[nombre])
assert dato("cand-vitalicia") == N6["a-vida4"] and dato("cand-cierta") > dato("an") > dato("cand-an41") > dato("cand-vencida")
z = np.array(list(PUNTOS.values()))
celdas = cuadro("cap12_candidatas")
for t in (1.0, 0.5, 0.2):
    pr = special.softmax(z / t)
    for j, nombre in enumerate(PUNTOS):
        igual(f"p-{nombre}-{int(10 * t)}", pr[j])
        assert abs(float(celdas[j][3 + (1.0, 0.5, 0.2).index(t)]) - pr[j]) < 0.00051 and abs(float(celdas[j][0]) - VALORES[nombre]) < 0.00006 and float(celdas[j][2]) == PUNTOS[nombre]
    igual(f"coinciden-{int(10 * t)}", np.trace(np.outer(pr, pr))); igual(f"alguna-mal-{int(10 * t)}", 100 * (1 - pr[0] ** 2))
igual("exp-2", np.exp(2.0)); igual("exp-suma", np.exp(z).sum()); impresa("p-an-10", dato("exp-2") / dato("exp-suma"))

# ================================================================ 12.2 la muestra revisada
for campo in ("cirugia", "zona", "dias"):
    igual(f"m-err-{campo}", mal("e1", campo)[m1].sum()); igual(f"m-ex-{campo}", 100 * (1 - mal("e1", campo)[m1].mean()))
igual("m", NM); igual("m-horas", NM * MINUTOS / 60); igual("m-todo", bien3("e1")[m1].sum()); igual("m-todo-pct", 100 * bien3("e1")[m1].mean()); igual("m-alguno", (~bien3("e1"))[m1].sum())
VP, FP, FN, VN = confusion(cir[m1], marc[m1])
for clave, valor in (("vp", VP), ("fp", FP), ("fn", FN), ("vn", VN), ("m-si", VP + FN), ("m-no", FP + VN), ("m-marc", VP + FP), ("m-nomarc", FN + VN), ("m-bien", VP + VN)):
    igual(clave, valor)
TASAS = {"exactitud": (VP + VN) / NM, "sensibilidad": VP / (VP + FN), "especificidad": VN / (VN + FP), "precision": VP / (VP + FP)}
for clave, valor in TASAS.items():
    igual(clave, valor); igual(f"{clave}-pct", 100 * valor)
igual("precision-de-100", 100 * TASAS["precision"])
impresa("exactitud", (dato("vp") + dato("vn")) / dato("m")); impresa("sensibilidad", dato("vp") / dato("m-si")); impresa("especificidad", dato("vn") / dato("m-no")); impresa("precision", dato("vp") / dato("m-marc"))
igual("fp-pend", (marc & ~cir & pend)[m1].sum()); igual("m-pend", pend[m1].sum()); igual("fp-otros", (marc & ~cir & ~pend)[m1].sum())
assert not (pend & cir).any()                                                   # una cirugía pendiente no es una cirugía hecha
CONFUSIONES = {("muñeca", "mano", "brazo"): "zona-muneca", ("hombro", "brazo", "espalda"): "zona-hombro", ("tobillo", "pie", "pierna"): "zona-tobillo", ("cervical", "espalda", "cabeza"): "zona-cuello"}
cuenta = Counter()
for j in np.flatnonzero(m1 & mal("e1", "zona")):
    lugar = re.search("muñeca|hombro|tobillo|cervical", texto[j])
    cuenta[CONFUSIONES.get((lugar.group(0) if lugar else None, zona[j], R["e1"]["zona"][j]), "zona-otros")] += 1
for clave in list(CONFUSIONES.values()) + ["zona-otros"]:
    igual(clave, cuenta[clave])
igual("zona-conf", sum(cuenta[c] for c in CONFUSIONES.values()))
sin_dias = m1 & (dias == "")
igual("dias-sin", sin_dias.sum()); igual("dias-inventa", (sin_dias & (R["e1"]["dias"] != "")).sum()); igual("dias-otros", (m1 & mal("e1", "dias") & (dias != "")).sum())
impresa("dias-inventa-pct", 100 * dato("dias-inventa") / dato("dias-sin"))
# los avisos de los dos cuadros: están donde dice el texto y tienen el error que se anuncia
solo = lambda j, campo: all(bool(mal("e1", c)[j]) == (c == campo) for c in REF)
fila = lambda clave: int(np.flatnonzero(ident == int(dato(clave)))[0])
ej = [fila(f"ej-id-{k}") for k in (1, 2, 3, 4)]
assert all(m1[j] for j in ej) and bien3("e1")[ej[0]] and pend[ej[1]] and solo(ej[1], "cirugia") and "muñeca" in texto[ej[2]] and solo(ej[2], "zona") and dias[ej[3]] == "" and solo(ej[3], "dias")
SI_NO = {True: "con cirugía", False: "sin cirugía"}
ficha = lambda z_, c_, d_: f"{z_}; {SI_NO[bool(c_)]}; " + ("no consta" if d_ == "" else f"{d_} días")
for k, (j, celda) in enumerate(zip(ej, cuadro("cap12_ejemplos")), 1):
    sin_negrita = re.sub(r"\\textbf\{([^}]*)\}", r"\1", celda[3])
    assert celda[0] == str(ident[j]) and celda[1] == texto[j] and celda[2] == ficha(zona[j], cir[j], dias[j]) and sin_negrita == ficha(R["e1"]["zona"][j], R["e1"]["cirugia"][j], R["e1"]["dias"][j]), celda
    assert (r"\textbf" in celda[3]) == (k > 1); vistas.add(f"ej-id-{k}")
lec = [fila(f"lec-id-{k}") for k in range(1, 7)]
assert all(resto[j] for j in lec) and pend[lec[0]] and solo(lec[0], "cirugia") and bien3("e1")[lec[1]] and cir[lec[1]] and "tobillo" in texto[lec[2]] and solo(lec[2], "zona")
assert bien3("e1")[lec[3]] and "semanas" in texto[lec[4]] and solo(lec[4], "dias") and dias[lec[5]] == "" and solo(lec[5], "dias")
for k, (j, celda) in enumerate(zip(lec, cuadro("cap12_lectura")), 1):
    assert celda[0] == str(ident[j]) and celda[1] == texto[j] and celda[2] == ficha(R["e1"]["zona"][j], R["e1"]["cirugia"][j], R["e1"]["dias"][j]), celda
    vistas.add(f"lec-id-{k}")
    if dias[j] != "":
        igual(f"lec-dias-{k}", int(dias[j]))
assert dato("lec-dias-5") == 14 and R["e1"]["dias"][lec[4]] == "2"              # dos semanas leídas como dos días

# ================================================================ 12.3 la muestra
lo, hi = wald(VP + VN, NM)
igual("ic-margen", 100 * (hi - lo) / 2); igual("ic-lo", 100 * lo); igual("ic-hi", 100 * hi); igual("ic-raiz", math.sqrt(TASAS["exactitud"] * (1 - TASAS["exactitud"]) / NM))
impresa("ic-raiz", math.sqrt(dato("exactitud") * (1 - dato("exactitud")) / dato("m"))); impresa("ic-margen", 100 * 1.96 * dato("ic-raiz"))
impresa("ic-lo", dato("exactitud-pct") - dato("ic-margen")); impresa("ic-hi", dato("exactitud-pct") + dato("ic-margen"))
k_ = VP + VN                                                                  # intervalo exacto: cada cola de la binomial toma el valor 2.5 %
igual("ice-lo", 100 * optimize.brentq(lambda p: stats.binom.sf(k_ - 1, NM, p) - 0.025, 1e-9, 1 - 1e-9))
igual("ice-hi", 100 * optimize.brentq(lambda p: stats.binom.cdf(k_, NM, p) - 0.025, 1e-9, 1 - 1e-9))
primero = lambda condicion: next(n for n in itertools.count(1) if condicion(n))
for margen in (5, 3, 2, 1):
    igual(f"n-margen-{margen}", primero(lambda n: 1.96 * math.sqrt(0.9 * 0.1 / n) <= margen / 100 + 1e-15))
assert dato("n-margen-1") / dato("n-margen-2") > 3.99                           # la mitad de margen, cuatro veces más avisos
for n_ in (30, 100, 150, 300):
    igual(f"cota-{n_}", 100 * optimize.brentq(lambda t: (1 - t) ** n_ - 0.05, 0, 1, xtol=1e-14)); igual(f"tres-{n_}", 300 / n_)
    assert dato(f"cota-{n_}") <= dato(f"tres-{n_}")
p_obs = marc.mean()
p_cor = despejar(p_obs, TASAS["sensibilidad"], TASAS["especificidad"])
igual("p-obs", 100 * p_obs); igual("p-cor", 100 * p_cor); igual("p-ver", 100 * cir.mean()); igual("n-cor", NP * p_cor); igual("p-obs-dec", p_obs)
igual("p-directa", 100 * (VP + FN) / NM); dl, dh = wald(VP + FN, NM); igual("p-directa-lo", 100 * dl); igual("p-directa-hi", 100 * dh)
impresa("cor-num", dato("p-obs-dec") + dato("especificidad") - 1); impresa("cor-den", dato("sensibilidad") + dato("especificidad") - 1); impresa("p-cor", 100 * dato("cor-num") / dato("cor-den"))
el, eh = wald(VN, FP + VN)
igual("esp-lo", 100 * el); igual("esp-hi", 100 * eh); igual("p-cor-lo", 100 * despejar(p_obs, TASAS["sensibilidad"], el)); igual("p-cor-hi", 100 * despejar(p_obs, TASAS["sensibilidad"], eh))
igual("p-adelante", 100 * (cir.mean() * VP / (VP + FN) + (1 - cir.mean()) * FP / (FP + VN)))
assert abs(dato("p-cor") - dato("p-ver")) < abs(dato("p-obs") - dato("p-ver")) / 3                                    # la corrección quita casi todo el exceso
VPt, FPt, FNt, VNt = confusion(cir, marc)
for clave, valor in (("t-vp", VPt), ("t-fp", FPt), ("t-fn", FNt), ("t-vn", VNt), ("t-bien", VPt + VNt), ("t-si", VPt + FNt), ("t-no", FPt + VNt), ("t-marc", VPt + FPt)):
    igual(clave, valor)
igual("t-exactitud", 100 * (VPt + VNt) / NP); igual("t-precision", 100 * VPt / (VPt + FPt)); igual("t-precision-1", 100 * VPt / (VPt + FPt)); igual("t-especificidad", 100 * VNt / (VNt + FPt)); igual("t-sensibilidad", 100 * VPt / (VPt + FNt))
impresa("t-exactitud", 100 * dato("t-bien") / dato("n")); impresa("t-sensibilidad", 100 * dato("t-vp") / dato("t-si")); impresa("t-especificidad", 100 * dato("t-vn") / dato("t-no")); impresa("t-precision-1", 100 * dato("t-vp") / dato("t-marc"))
assert dato("ic-lo") < dato("t-exactitud") < dato("ic-hi") and dato("esp-lo") < dato("t-especificidad") < dato("esp-hi")   # los intervalos de la muestra contienen la verdad
rl, rh = wald(91, 100)
igual("rec-lo", 100 * rl); igual("rec-hi", 100 * rh)

# ================================================================ 12.4 repetir la pregunta
tres = np.stack([R[e]["cirugia"] for e in ("e1", "e2", "e3")]).astype(int)
for j, e in enumerate(("e1", "e2", "e3")):
    igual(f"ex-{e}", 100 * (tres[j] == cir).mean())
votos = tres.sum(axis=0) >= 2
unanime = (tres.sum(axis=0) == 0) | (tres.sum(axis=0) == 3)
falla = votos != cir
igual("voto-ex", 100 * (~falla).mean()); igual("voto-mal", falla.sum()); igual("unan", unanime.sum()); igual("unan-pct", 100 * unanime.mean()); igual("nounan", (~unanime).sum()); igual("nounan-pct", 100 * (~unanime).mean())
igual("unan-mal", (unanime & falla).sum()); igual("nounan-mal", (~unanime & falla).sum()); impresa("unan-mal-pct", 100 * dato("unan-mal") / dato("unan")); impresa("nounan-mal-pct", 100 * dato("nounan-mal") / dato("nounan"))
impresa("revisar-quita-pct", 100 * dato("nounan-mal") / dato("voto-mal")); impresa("revisar-ex", 100 * (1 - dato("unan-mal") / dato("n"))); impresa("nounan-horas", dato("nounan") * MINUTOS / 60)
assert dato("unan-mal") + dato("nounan-mal") == dato("voto-mal") and dato("unan") + dato("nounan") == NP
igual("pend", pend.sum()); igual("pend-pct", 100 * pend.mean()); igual("pend-unan-mal", (pend & (tres.sum(axis=0) == 3)).sum()); igual("pend-voto-mal", (pend & votos).sum())
for p_, k in ((0.9, 3), (0.9, 5), (0.75, 3), (0.75, 5), (0.6, 3), (0.6, 5), (0.2, 3), (0.97, 3), (0.97, 5), (0.2, 5)):
    igual(f"may-{int(round(100 * p_))}-{k}", 100 * mayoria(p_, k))
impresa("may-90-3", 100 * (0.9**3 + 3 * 0.9**2 * 0.1))
igual("unan-teo-90", 100 * todas_iguales(0.9, 3)); igual("unan-teo-20", 100 * todas_iguales(0.2, 3))
S, PT, PR = 0.10, 0.20, 0.97
for k in (1, 3, 5):
    igual(f"mez-{k}", 100 * ((1 - S) * mayoria(PR, k) + S * mayoria(PT, k)))
impresa("mez-3", (1 - S) * dato("may-97-3") + S * dato("may-20-3")); impresa("mez-5", (1 - S) * dato("may-97-5") + S * dato("may-20-5"))
igual("mez-techo", 100 * (1 - S)); igual("mez-s", 100 * S); igual("mez-p-trampa", 100 * PT); igual("mez-p-resto", 100 * PR)
serie = [(1 - S) * mayoria(PR, k) + S * mayoria(PT, k) for k in (3, 5, 7, 9, 11, 13)]
assert all(a > b > 1 - S for a, b in zip(serie, serie[1:])) and serie[-1] - (1 - S) < 0.002           # con más respuestas baja hacia el 90 %
e1c, e2c = R["e1"]["cirugia"], R["e2"]["cirugia"]
ss, sn, ns, nn = (e1c & e2c).sum(), (e1c & ~e2c).sum(), (~e1c & e2c).sum(), (~e1c & ~e2c).sum()
igual("x43-ss", ss); igual("x43-sn", sn); igual("x43-ns", ns); igual("x43-nn", nn); igual("x43-si-1", ss + sn); igual("x43-si-2", ss + ns); igual("x43-acuerdan", ss + nn)
igual("x43-p1", (ss + sn) / NP); igual("x43-p2", (ss + ns) / NP)
igual("ac-obs", 100 * (ss + nn) / NP); igual("ac-azar", 100 * ((ss + sn) * (ss + ns) + (ns + nn) * (sn + nn)) / NP**2); igual("kappa", kappa2(ss, sn, ns, nn))
impresa("ac-azar", 100 * (dato("x43-p1") * dato("x43-p2") + (1 - dato("x43-p1")) * (1 - dato("x43-p2")))); impresa("kappa", (dato("ac-obs") - dato("ac-azar")) / (100 - dato("ac-azar")))

# ================================================================ 12.5 la póliza
CLAUSULAS = [re.sub(r"\\emph\{[^}]*\}\s*", "", c[1]) for c in cuadro("cap12_clausulas")]        # el texto impreso, sin el título
PREGUNTAS = ["¿Cubre la póliza el suicidio del asegurado durante el primer año?", "¿Se paga el capital si el asegurado se quita la vida en el primer año?",
             "¿Qué ocurre si el asegurado deja de pagar la prima?", "¿Qué ocurre si el asegurado no abona la cuota?"]


def trocear(t):
    plano = "".join("ñ" if c == "ñ" else unicodedata.normalize("NFD", c)[0] for c in t.lower())
    return [w for w in re.findall(r"[a-zñ0-9]+", plano) if w not in VACIAS]


docs = [trocear(c) for c in CLAUSULAS]
vocab = sorted({w for d in docs for w in d})
TF = np.array([[d.count(w) for w in vocab] for d in docs], dtype=float)           # cláusulas por palabras
NC = len(docs)
IDF = np.log(NC / (TF > 0).sum(axis=0))
W = TF * IDF
vector = lambda pregunta: np.array([trocear(pregunta).count(w) for w in vocab]) * IDF
norma = np.linalg.norm
similitudes = lambda pregunta: W @ vector(pregunta) / (norm_c * norma(vector(pregunta)))
norm_c = norma(W, axis=1)
igual("nc", NC); igual("vocab", len(vocab))
SIM = [similitudes(q) for q in PREGUNTAS]
tabla_c = cuadro("cap12_clausulas")
for q in range(3):
    orden = np.argsort(-SIM[q])
    igual(f"q{q + 1}-primera", orden[0] + 1); igual(f"q{q + 1}-segunda", orden[1] + 1); igual(f"q{q + 1}-sim-1", SIM[q][orden[0]]); igual(f"q{q + 1}-sim-2", SIM[q][orden[1]])
    if q < 2:
        for j in range(NC):
            celda = tabla_c[j][2 + q]
            assert abs(float(re.sub(r"\\mathbf\{([^}]*)\}", r"\1", celda)) - SIM[q][j]) < 0.00051 and ("mathbf" in celda) == (j in orden[:2]), (q, j, celda)
igual("q2-sim-suicidio", SIM[1][1])
pos = vocab.index
for clave, veces in (("ln8", 1), ("ln4", 2), ("ln2", 4), ("ln87", 7)):
    igual(clave, math.log(NC / veces))
assert (TF[:, pos("suicidio")] > 0).sum() == 1 and (TF[:, pos("poliza")] > 0).sum() == 4 and (TF[:, pos("asegurado")] > 0).sum() == 7 and "pagar" not in vocab and "primer" not in vocab
q1 = vector(PREGUNTAS[0])
igual("q1-producto", W[1] @ q1); igual("q1-norma-q", norma(q1)); igual("q1-norma-c", norm_c[1]); igual("q1-palabras-c", (W[1] > 0).sum())
igual("q1-producto-3", W[2] @ q1); igual("q1-norma-3", norm_c[2]); igual("q1-palabras-3", (W[2] > 0).sum())
impresa("q1-producto", dato("ln8") ** 2 + dato("ln2") ** 2 + dato("ln87") ** 2); impresa("q1-sim-1", dato("q1-producto") / (dato("q1-norma-q") * dato("q1-norma-c")))
impresa("q1-producto-3", dato("ln8") ** 2 + dato("ln87") ** 2); impresa("q1-sim-2", dato("q1-producto-3") / (dato("q1-norma-q") * dato("q1-norma-3")))
assert {vocab[j] for j in np.flatnonzero((q1 > 0) & (W[1] > 0))} == {"suicidio", "poliza", "asegurado"} and {vocab[j] for j in np.flatnonzero((q1 > 0) & (W[2] > 0))} == {"cubre", "asegurado"}

# ================================================================ 12.6 la traducción con el error de posición
traducida = lambda x, n, i=I: renta(x + 1, n, i)                                # la función defectuosa calcula la renta de la edad siguiente
e_ = lambda x: sum(L(x + k) / L(x) for k in range(1, H.omega - x + 1))            # esperanza de vida abreviada
igual("tr-bien", AN); igual("tr-mal", traducida(X, PLAZO)); igual("tr-dif-pct", 100 * (1 - traducida(X, PLAZO) / AN)); impresa("tr-dif-pct", 100 * (1 - dato("tr-mal") / dato("tr-bien")))
igual("tr-conocido-esp", AN); igual("tr-conocido-obt", traducida(X, PLAZO)); igual("tr-unpago-esp", 1.0); igual("tr-unpago-obt", traducida(X, 1))
igual("tr-recursion-esp", traducida(X, PLAZO)); igual("tr-recursion-obt", 1 + V * L(X + 1) / L(X) * traducida(X + 1, PLAZO - 1))
igual("tr-sininteres-esp", 1 + e_(X)); igual("tr-sininteres-obt", sum(L(X + 1 + k) / L(X + 1) for k in range(H.omega - X)))
igual("tr-cota-esp", cierta); igual("tr-cota-obt", traducida(X, PLAZO)); igual("tr-e40", e_(X)); igual("tr-e41", e_(X + 1))
impresa("tr-sininteres-obt", 1 + e_(X + 1))
assert dato("tr-mal") == dato("cand-an41") and L(106) == 0 and L(105) > 0        # a los 105 años, la función defectuosa divide entre l_106, que es cero
assert abs(1 + V * L(X + 1) / L(X) * renta(X + 1, PLAZO - 1) - AN) < 1e-12 and abs(sum(L(X + k) / L(X) for k in range(H.omega - X)) - 1 - e_(X)) < 1e-9   # la función correcta pasa las pruebas 3 y 4

# ================================================================ 12.8 privacidad y sesgo
sexo, edad, ocup = col("sexo"), col("edad").astype(int), col("ocupacion")


def unicos(*columnas):
    juntas = np.array(["|".join(str(c[j]) for c in columnas) for j in range(NP)])
    _, inversa, veces = np.unique(juntas, return_inverse=True, return_counts=True)
    return int((veces[inversa] == 1).sum())


igual("unicos", unicos(sexo, edad, ocup, zona)); igual("unicos-3", unicos(sexo, edad, ocup)); igual("unicos-10", unicos(sexo, edad // 10, ocup, zona))
impresa("unicos-pct", 100 * dato("unicos") / NP); impresa("unicos-3-pct", 100 * dato("unicos-3") / NP); impresa("unicos-10-pct", 100 * dato("unicos-10") / NP)
mz = mal("e1", "zona")
for o in "AB":
    de = oficina == o
    igual(f"of-n-{o}", de.sum()); igual(f"of-err-{o}", (de & mz).sum()); igual(f"of-pct-{o}", 100 * mz[de].mean())
    igual(f"ofm-n-{o}", (de & m1).sum()); igual(f"ofm-err-{o}", (de & m1 & mz).sum()); igual(f"ofm-pct-{o}", 100 * mz[de & m1].mean())
igual("of-err", mz.sum()); igual("ofm-err", (mz & m1).sum())
for s, pre in (("m", "ofm"), ("t", "of")):
    kA, nA, kB, nB = dato(f"{pre}-err-A"), dato(f"{pre}-n-A"), dato(f"{pre}-err-B"), dato(f"{pre}-n-B")
    x2, pv = ji2(kB, nB, kA, nA)
    igual(f"of-z-{s}", math.sqrt(x2)); igual(f"of-p-{s}", 100 * pv); igual(f"r8-ji2-{s}", x2); igual(f"of-comun-{s}", (kA + kB) / (nA + nB)); igual(f"of-dif-{s}", kB / nB - kA / nA)
    igual(f"of-et-{s}", math.sqrt((kA + kB) / (nA + nB) * (1 - (kA + kB) / (nA + nB)) * (1 / nA + 1 / nB)))
    impresa(f"of-et-{s}", math.sqrt(dato(f"of-comun-{s}") * (1 - dato(f"of-comun-{s}")) * (1 / nA + 1 / nB))); impresa(f"of-z-{s}", dato(f"of-dif-{s}") / dato(f"of-et-{s}")); impresa(f"r8-ji2-{s}", dato(f"of-z-{s}") ** 2)

# ================================================================ problemas resueltos
# R1
igual("r1-n3-exacto", 1.96**2 * 0.9 * 0.1 / 0.03**2); igual("r1-n3", math.ceil(dato("r1-n3-exacto") - 0.05)); assert dato("r1-n3") == dato("n-margen-3"); igual("r1-n3-menos", dato("r1-n3") - 1)
igual("r1-ncero", primero(lambda n: 0.98**n <= 0.05)); igual("r1-ncero-exacto", math.log(0.05, 0.98)); impresa("r1-horas3", dato("r1-n3") * MINUTOS / 60); impresa("r1-horas-cero", dato("r1-ncero") * MINUTOS / 60)
igual("r1-cota", 100 * (1 - 0.05 ** (1 / dato("r1-ncero")))); igual("r1-cota-menos", 100 * (1 - 0.05 ** (1 / (dato("r1-ncero") - 1)))); assert dato("r1-cota") < 2 < dato("r1-cota-menos")
igual("r1-grande", 60_000); impresa("r1-horas-grande", dato("r1-grande") * MINUTOS / 60); impresa("r1-pct-grande", 100 * dato("r1-n3") / dato("r1-grande")); impresa("r1-pct-600", 100 * dato("r1-n3") / NP)
igual("r1-un-error", 100 * stats.binom.sf(1, int(dato("r1-ncero")), 0.02)); igual("r1-tres", 3 / 0.02)
impresa("r1-divisor", 1 + dato("r1-n3-menos") / NP); impresa("r1-finito-exacto", dato("r1-n3") / dato("r1-divisor")); igual("r1-finito", math.ceil(dato("r1-n3") / (1 + dato("r1-n3-menos") / NP)))
margen_finito = lambda n, total: 1.96 * math.sqrt(0.9 * 0.1 / n) * math.sqrt((total - n) / (total - 1))
assert primero(lambda n: margen_finito(n, NP) <= 0.03) == dato("r1-finito")                                      # el menor tamaño que cumple el margen, probando uno a uno
igual("r1-finito-grande", math.ceil(dato("r1-n3") / (1 + dato("r1-n3-menos") / dato("r1-grande")))); assert 0 <= dato("r1-finito-grande") - primero(lambda n: margen_finito(n, 60_000) <= 0.03) <= 1
impresa("r1-horas-finito", dato("r1-finito") * MINUTOS / 60); igual("r1-margen-finito", 100 * margen_finito(dato("r1-finito"), NP)); impresa("r1-pct-horas", 100 * dato("r1-finito") / NP)
# R2
for campo in ("cirugia", "zona", "dias"):
    igual(f"r2-err-{campo}", mal("v2", campo)[m2].sum()); igual(f"r2-ex-{campo}", 100 * (1 - mal("v2", campo)[m2].mean()))
igual("r2-viejo-m2", mal("e1", "cirugia")[m2].sum()); igual("r2-todo", bien3("v2")[m2].sum())
x2, pv = ji2(dato("m-err-cirugia"), NM, dato("r2-err-cirugia"), NM)
igual("r2-z", math.sqrt(x2)); igual("r2-p", 100 * pv); impresa("r2-total-err", dato("m-err-cirugia") + dato("r2-err-cirugia")); impresa("r2-2m", 2 * NM); impresa("r2-comun", dato("r2-total-err") / dato("r2-2m"))
impresa("r2-et", math.sqrt(dato("r2-comun") * (1 - dato("r2-comun")) * 2 / NM)); igual("r2-dif", (dato("m-err-cirugia") - dato("r2-err-cirugia")) / NM); impresa("r2-z", dato("r2-dif") / dato("r2-et"))
impresa("r2-pct-viejo", 100 * dato("m-err-cirugia") / NM); impresa("r2-pct-nuevo", 100 * dato("r2-err-cirugia") / NM)
v2c = R["v2"]["cirugia"]
VP2, FP2, FN2, VN2 = confusion(cir[m2], v2c[m2])
for clave, valor in (("r2-vp", VP2), ("r2-fp", FP2), ("r2-fn", FN2), ("r2-vn", VN2), ("r2-marc", VP2 + FP2), ("r2-m-si", VP2 + FN2), ("r2-m-no", FP2 + VN2)):
    igual(clave, valor)
igual("r2-exactitud", 100 * (VP2 + VN2) / NM); igual("r2-sensibilidad", 100 * VP2 / (VP2 + FN2)); igual("r2-especificidad", 100 * VN2 / (VN2 + FP2)); igual("r2-precision", 100 * VP2 / (VP2 + FP2))
igual("r2-prec-dec", VP2 / (VP2 + FP2)); igual("r2-esp-dec", VN2 / (VN2 + FP2)); igual("r2-obs", v2c.sum()); igual("r2-obs-pct", 100 * v2c.mean()); igual("r2-obs-dec", v2c.mean())
igual("r2-cor", 100 * despejar(v2c.mean(), VP2 / (VP2 + FN2), VN2 / (VN2 + FP2))); igual("r2-n-cor", NP * despejar(v2c.mean(), VP2 / (VP2 + FN2), VN2 / (VN2 + FP2)))
impresa("r2-cor-num", dato("r2-obs-dec") + dato("r2-esp-dec") - 1); impresa("r2-cor-den", dato("r2-esp-dec")); impresa("r2-cor", 100 * dato("r2-cor-num") / dato("r2-cor-den"))
igual("r2-fp-pend", (m2 & v2c & ~cir & pend).sum())
assert dato("r2-err-cirugia") == dato("r2-fp") + dato("r2-fn") and dato("r2-precision") > dato("precision-pct") and abs(dato("r2-cor") - dato("p-ver")) < abs(dato("r2-obs-pct") - dato("p-ver"))
# R3
N3, MARC3 = 2_400, 610
igual("r3-n", N3); igual("r3-marc", MARC3); igual("r3-obs", 100 * MARC3 / N3); igual("r3-obs-dec", MARC3 / N3)
c3 = despejar(MARC3 / N3, dato("sensibilidad"), dato("especificidad"))
igual("r3-cor", 100 * c3); igual("r3-casos", N3 * c3); impresa("r3-num", dato("r3-obs-dec") + dato("especificidad") - 1); impresa("r3-den", dato("sensibilidad") + dato("especificidad") - 1)
impresa("r3-cor", 100 * dato("r3-num") / dato("r3-den")); impresa("r3-resto", N3 - dato("r3-casos")); impresa("r3-nomarc", N3 - MARC3); impresa("r3-sobran", MARC3 - dato("r3-casos"))
impresa("r3-costo-cor", (dato("r3-casos") * dato("costo-si") + dato("r3-resto") * dato("costo-no")) / 1e6); impresa("r3-costo-obs", (MARC3 * dato("costo-si") + dato("r3-nomarc") * dato("costo-no")) / 1e6)
impresa("r3-exceso", dato("r3-costo-obs") - dato("r3-costo-cor")); impresa("r3-exceso-pct", 100 * (dato("r3-costo-obs") / dato("r3-costo-cor") - 1)); impresa("r3-uno-esp", 1 - dato("especificidad"))
impresa("r3-vuelta-vp", dato("r3-casos") * dato("sensibilidad")); impresa("r3-vuelta-fp", dato("r3-resto") * dato("r3-uno-esp")); impresa("r3-vuelta", dato("r3-vuelta-vp") + dato("r3-vuelta-fp"))
assert dato("r3-vuelta") == MARC3
# R4: las ocho combinaciones de tres respuestas en cada clase de avisos
desacuerdo = lambda p: 1 - todas_iguales(p, 3)
igual("r4-nu-resto", 100 * desacuerdo(PR)); igual("r4-nu-trampa", 100 * desacuerdo(PT)); igual("r4-revisar", 100 * ((1 - S) * desacuerdo(PR) + S * desacuerdo(PT))); igual("r4-revisar-2", 100 * ((1 - S) * desacuerdo(PR) + S * desacuerdo(PT)))
impresa("r4-revisar", (1 - S) * dato("r4-nu-resto") + S * dato("r4-nu-trampa"))
igual("r4-un-mal", 100 * ((1 - S) * (1 - PR) ** 3 + S * (1 - PT) ** 3)); igual("r4-ex-final", 100 * (1 - (1 - S) * (1 - PR) ** 3 - S * (1 - PT) ** 3)); igual("r4-trampa-un", 100 * (1 - PT) ** 3); igual("r4-resto-un", 100 * (1 - PR) ** 3)
igual("r4-un-bien", 100 * ((1 - S) * PR**3 + S * PT**3)); impresa("r4-avisos", NP * dato("r4-revisar-2") / 100); impresa("r4-horas", NP * dato("r4-revisar-2") / 100 * MINUTOS / 60)
assert abs(dato("r4-un-bien") + dato("r4-un-mal") + dato("r4-revisar-2") - 100) < 1e-9 and abs(dato("r4-avisos") / NP - 1 / 8) < 0.005
# R5
q3, qa = vector(PREGUNTAS[2]), vector(PREGUNTAS[3])
assert {vocab[j] for j in np.flatnonzero(q3)} == {"ocurre", "asegurado", "deja", "prima"} and {vocab[j] for j in np.flatnonzero(qa)} == {"ocurre", "asegurado"}
igual("r5-norma-q", norma(q3)); igual("r5-norma-7", norm_c[6]); igual("r5-norma-2", norm_c[1]); igual("r5-prod-7", W[6] @ q3); igual("r5-prod-2", W[1] @ q3); igual("r5-sim-7", SIM[2][6]); igual("r5-sim-2", SIM[2][1])
impresa("r5-norma-q", math.sqrt(3 * dato("ln8") ** 2 + dato("ln87") ** 2)); impresa("r5-prod-7", 2 * dato("ln8") ** 2); impresa("r5-prod-2", dato("ln8") ** 2 + dato("ln87") ** 2)
impresa("r5-sim-7", dato("r5-prod-7") / (dato("r5-norma-q") * dato("r5-norma-7"))); impresa("r5-sim-2", dato("r5-prod-2") / (dato("r5-norma-q") * dato("r5-norma-2")))
orden = np.argsort(-SIM[3])
igual("r5-alt-norma-q", norma(qa)); igual("r5-alt-sim-2", SIM[3][1]); igual("r5-alt-sim-7", SIM[3][6]); igual("r5-alt-primera", orden[0] + 1); igual("r5-alt-segunda", orden[1] + 1); igual("r5-alt-sim-segunda", SIM[3][orden[1]])
impresa("r5-alt-sim-2", dato("r5-prod-2") / (dato("r5-alt-norma-q") * dato("r5-norma-2")))
assert dato("r5-sim-7") == dato("q3-sim-1") and dato("r5-sim-2") == dato("q3-sim-2") and dato("r5-norma-2") == dato("q1-norma-c")
# R6: el seguro temporal con el descuento corrido un año
corrido = lambda x, n, i=I: sum((L(x + k) - L(x + k + 1)) / L(x) * (1 + i) ** -k for k in range(n))
E20 = V**PLAZO * L(X + PLAZO) / L(X)
q40 = 1 - L(X + 1) / L(X)
igual("r6-bien", A1); igual("r6-mal", corrido(X, PLAZO)); igual("r6-E", E20); igual("r6-ident-esp", 1 - D * AN); igual("r6-ident-obt", corrido(X, PLAZO) + E20); igual("r6-q", 1 - L(X + PLAZO) / L(X))
igual("r6-sinint-mal", corrido(X, PLAZO, 0.0)); igual("r6-uno-esp", V * q40); igual("r6-uno-obt", corrido(X, 1)); igual("r6-q40", q40); igual("r6-prima-mal", C * corrido(X, PLAZO) / AN); igual("r6-razon", corrido(X, PLAZO) / A1)
igual("r6-q40-5", q40); igual("r6-uno-esp-5", V * q40); igual("r6-uno-obt-5", corrido(X, 1)); igual("r6-prima-mal-0", C * corrido(X, PLAZO) / AN)
impresa("r6-ident-4", 1 - dato("d") * dato("an")); impresa("r6-ident-obt", dato("r6-mal") + dato("r6-E")); impresa("r6-bien", dato("r6-mal") / 1.04); impresa("r6-uno-esp-5", dato("r6-q40-5") / 1.04)
impresa("r6-ident-esp", dato("r6-bien") + dato("r6-E")); impresa("r6-ident-4", dato("r6-ident-esp"))
assert dato("r6-E") == N4["caso-dotu-h"] and dato("r6-ident-esp") == N4["caso-mixu-h"] and dato("r6-sinint-mal") == dato("r6-q") and abs(temporal(X, PLAZO, 0.0) - dato("r6-q")) < 5e-6
# R7: la pensión de la mujer de 65 años
XR, PRIMA_R = 65, 60_000
a65 = sum(V**k * L(XR + k, lm) / L(XR, lm) for k in range(M.omega - XR + 1))
e65 = sum(L(XR + k, lm) / L(XR, lm) for k in range(1, M.omega - XR + 1))
igual("r7-e65", e65); igual("r7-a65", a65); igual("r7-pen", PRIMA_R / a65); impresa("r7-pen", PRIMA_R / dato("r7-a65")); igual("r7-falsa", 25); igual("r7-avenc", sum(V**k for k in range(1, 26))); igual("r7-v25", V**25)
impresa("r7-pen-mal", PRIMA_R / dato("r7-avenc")); igual("r7-n21", round(e65)); igual("r7-cierta21", sum(V**k for k in range(21))); impresa("r7-pen-21", PRIMA_R / dato("r7-cierta21"))
impresa("r7-baja", 100 * (1 - dato("r7-pen-mal") / dato("r7-pen"))); impresa("r7-baja-21", 100 * (1 - dato("r7-pen-21") / dato("r7-pen"))); impresa("r7-dif", dato("r7-pen") - dato("r7-pen-mal"))
assert dato("r7-a65") == N8["a-x"] and dato("r7-cierta21") > dato("r7-a65") and dato("r7-baja") < 10
# R8
impresa("r8-media", (dato("of-pct-A") + dato("of-pct-B")) / 200); impresa("r8-dif", (dato("of-pct-B") - dato("of-pct-A")) / 100)
impresa("r8-et-150", math.sqrt(dato("r8-media") * (1 - dato("r8-media")) * 2 / NM)); impresa("r8-z-150", dato("r8-dif") / dato("r8-et-150"))
assert dato("r8-z-150") > 1.96 > dato("of-z-m") and dato("of-pct-B") > 2 * dato("of-pct-A")

# ================================================================ ejercicios
for clave, t in (("p", 1.0), ("q", 0.5)):
    pr = special.softmax(np.array([1.5, 1.0, 0.0]) / t)
    for j in range(3):
        igual(f"x11-{clave}{j + 1}", pr[j])
pr = (0.6, 0.3, 0.1)
pares = [c for c in itertools.product(range(3), repeat=2)]; trios = [c for c in itertools.product(range(3), repeat=3)]
prob = lambda c: math.prod(pr[j] for j in c)
igual("x12-coinciden", sum(prob(c) for c in pares if c[0] == c[1])); igual("x12-tres", sum(prob(c) for c in trios if len(set(c)) == 1)); igual("x12-cond", prob((0, 0)) / sum(prob(c) for c in pares if c[0] == c[1]))
igual("x12-distintas", 100 * sum(prob(c) for c in trios if len(set(c)) > 1)); impresa("x12-cond", 0.36 / dato("x12-coinciden"))
for clave, con in (("x22-prec-5", 50), ("x22-prec-18", 185), ("x22-prec-50", 500)):
    igual(clave, 100 * con * 0.95 / (con * 0.95 + (1000 - con) * 0.13))
igual("x31-bien", (~mal("e1", "zona"))[m1].sum()); zl, zh = wald(dato("x31-bien"), NM); igual("x31-margen", 100 * (zh - zl) / 2); igual("x31-lo", 100 * zl); igual("x31-hi", 100 * zh)
igual("x31-p", (~mal("e1", "zona"))[m1].mean()); impresa("x31-q", 1 - dato("x31-p"))
impresa("x31-margen", 100 * 1.96 * math.sqrt(dato("x31-p") * dato("x31-q") / NM)); impresa("m-ex-zona", 100 * dato("x31-bien") / NM)
igual("x12-cond-pct", 100 * prob((0, 0)) / sum(prob(c) for c in pares if c[0] == c[1])); impresa("x12-falsa-pct", 100 - dato("x12-cond-pct"))
igual("x32-exacto", 1.96**2 * 0.95 * 0.05 / 0.02**2); igual("x32-n", primero(lambda n: 1.96 * math.sqrt(0.95 * 0.05 / n) <= 0.02)); igual("x33-cota", 100 * optimize.brentq(lambda t: (1 - t) ** 60 - 0.05, 0, 1, xtol=1e-14))
igual("x33-tres", 300 / 60); igual("x33-p4", 100 * 0.96**60); igual("x34-cor", 100 * despejar(0.30, 0.90, 0.85)); igual("x34-vuelta", 100 * (0.20 * 0.90 + 0.80 * 0.15)); igual("x34-falsos", 100 * despejar(0.0, 0.90, 0.85) * 0 + 100 * (1 - 0.85))
igual("x41-3", 100 * mayoria(0.8, 3)); igual("x41-5", 100 * mayoria(0.8, 5)); igual("x41-un", 100 * todas_iguales(0.8, 3)); impresa("x41-3", 100 * (0.512 + 0.384)); impresa("may-20-3", 100 * (0.008 + 0.096))
for p_ in (0.1, 0.3, 0.5, 0.7, 0.9):                                             # la identidad del ejercicio sobre la mayoría
    assert abs(mayoria(p_, 3) - p_ - p_ * (1 - p_) * (2 * p_ - 1)) < 1e-12
igual("x61-bien", (100 + 90) / 100); igual("x61-mal", (90 + 60) / 90)
igual("x62-valor", V * AN); igual("x62-uno", V); igual("x62-rec", 1 + V * L(X + 1) / L(X) * V * renta(X + 1, PLAZO - 1)); igual("x62-sinint", 1 + e_(X)); impresa("x62-valor", dato("an") / 1.04)
assert dato("x62-rec") != dato("x62-valor") and dato("x62-valor") < dato("tr-cota-esp") and dato("x62-sinint") == dato("tr-sininteres-esp")
igual("x71-mal", (1 - q40) ** PLAZO); igual("x71-bien", L(X + PLAZO) / L(X)); igual("x71-q40", q40); igual("x71-q59", 1 - L(60) / L(59)); igual("x71-veces", (1 - L(60) / L(59)) / q40)
impresa("x71-mal", (1 - dato("x71-q40")) ** PLAZO); impresa("x71-fallecimientos-mal", 1000 * (1 - dato("x71-mal"))); impresa("x71-fallecimientos-bien", 1000 * (1 - dato("x71-bien"))); impresa("x71-veces", dato("x71-q59") / dato("x71-q40"))
assert abs(N7["vt-max"] - 1217) < 1 and N7["vt-max-anio"] == 13                # la reserva del temporal que cita el ejercicio de la sección 12.7
# con Excel
VPx, FPx, FNx, VNx = confusion(cir[m2], marc[m2])
for clave, valor in (("xl-m2-vp", VPx), ("xl-m2-fp", FPx), ("xl-m2-fn", FNx), ("xl-m2-vn", VNx), ("xl-m2-err", FPx + FNx)):
    igual(clave, valor)
igual("xl-m2-exactitud", 100 * (VPx + VNx) / NM); igual("xl-m2-sensibilidad", 100 * VPx / (VPx + FNx)); igual("xl-m2-especificidad", 100 * VNx / (VNx + FPx)); igual("xl-m2-precision", 100 * VPx / (VPx + FPx))
igual("xl-m2-cor", 100 * despejar(p_obs, VPx / (VPx + FNx), VNx / (VNx + FPx))); assert dato("p-cor-lo") < dato("xl-m2-cor") < dato("p-cor-hi") and dato("xl-m2-err") == dato("m-err-cirugia")
for k in (1, 3, 9):
    igual(f"xl-voto{k}-25", 100 * (0.75 * mayoria(PR, k) + 0.25 * mayoria(PT, k)))
assert dato("xl-voto1-25") > dato("xl-voto3-25") > dato("xl-voto9-25")
pr = special.softmax(z / 0.3)
igual("xl-p-03", pr[0]); igual("xl-coinc-03", (pr**2).sum())
# propuestos del final
igual("x91-mixto", A1 + E20); impresa("x91-ident", 1 - dato("d") * dato("an")); igual("x91-cierta", cierta); igual("x91-falsa", 14.2105); igual("x91-prima-mixto", C * (A1 + E20) / AN)
impresa("x91-prima-redonda", C * dato("x91-mixto") / dato("an")); assert dato("x91-falsa") > dato("x91-cierta") and dato("x91-mixto") == dato("x91-ident") == dato("r6-ident-4")
impresa("x92-errores", dato("r1-grande") * 0.03); igual("x92-exacto", 1.96**2 * 0.97 * 0.03 / 0.01**2); igual("x92-n", primero(lambda n: 1.96 * math.sqrt(0.97 * 0.03 / n) <= 0.01)); impresa("x92-horas", dato("x92-n") * MINUTOS / 60)
impresa("x92-pct", 100 * dato("x92-n") / dato("r1-grande")); igual("x93-ln", -math.log(0.05))
for n_ in (5, 30, 100, 1000):                                                   # la regla de tres siempre exagera un poco
    assert 1 - 0.05 ** (1 / n_) <= dato("x93-ln") / n_ + 5e-4 / n_ < 3 / n_ + 1e-3
VPb, FPb, FNb, VNb = confusion(cir[m1], e2c[m1])
for clave, valor in (("x94-vp", VPb), ("x94-fp", FPb), ("x94-fn", FNb), ("x94-vn", VNb), ("x94-errores", FPb + FNb), ("x94-si-1", e1c[m1].sum()), ("x94-si-2", e2c[m1].sum()), ("x94-coinciden", (e1c == e2c)[m1].sum())):
    igual(clave, valor)
igual("x94-exactitud", 100 * (VPb + VNb) / NM); igual("x94-sensibilidad", 100 * VPb / (VPb + FNb)); igual("x94-especificidad", 100 * VNb / (VNb + FPb)); igual("x94-precision", 100 * VPb / (VPb + FPb))
a_, b_, c_, d_ = (e1c & e2c)[m1].sum(), (e1c & ~e2c)[m1].sum(), (~e1c & e2c)[m1].sum(), (~e1c & ~e2c)[m1].sum()
igual("x94-acuerdo", 100 * (a_ + d_) / NM); igual("x94-kappa", kappa2(a_, b_, c_, d_)); igual("x94-azar", 100 * ((a_ + b_) * (a_ + c_) + (c_ + d_) * (b_ + d_)) / NM**2)
impresa("x94-dif", 100 * (dato("x94-errores") - dato("m-err-cirugia")) / NM); assert dato("x94-dif") < dato("ic-margen")

faltan = sorted(set(N.V) - vistas)
print(len(vistas), "de", len(N.V), "comprobadas. Sin segunda vía:", ", ".join(faltan) or "ninguna")

"""Calcula todos los números que imprime el capítulo 10 y los guarda como \\valor{clave}."""
import math

import numpy as np
from scipy.optimize import brentq
from scipy.stats import norm

from comun import Numeros, filas
from mortalidad import RAIZ, iess2020
from simulacion import (SEMILLA, descuentos, duracion, fuerzas, media_fuerza, normales, pagos_renta, pagos_seguro, percentil_con_error, retiro,
                        supervivientes, tasa_equivalente, valor, varianza_suma)

N = Numeros("cap10")
guardar = N.guardar
imp = N.__getitem__                                    # el número tal como queda impreso
H, M = iess2020("h"), iess2020("m")
I, SIGMA = 0.04, 0.05                                  # rendimiento medio y desviación estándar de la fuerza del interés (hipotética)
r = round
PRIMA, RETIRO, X = 60_000, 4_205, 65                   # la mujer del caso: lo que tiene, lo que retira al año y su edad
ESCENARIOS, HOJA = 10_000, 1_000                       # escenarios del libro y de la hoja de Excel (los primeros del libro)
AÑOS = M.omega - X - 1                                 # 40 rendimientos: hasta la última edad de la tabla
kp = np.array([M.tpx(k, X) for k in range(M.omega - X + 1)])     # vivir k años más, k = 0..41 (el último es 0)
assert kp[-1] == 0 and len(kp) == 42
PEN = PRIMA / valor(pagos_renta(M, X), I)              # pensión anual exacta que compran los $60,000 al 4 %
assert r(PEN) == RETIRO
guardar("prima", PRIMA, 0); guardar("pen", RETIRO, 0); guardar("sigma", SIGMA, 2)
N.V["semilla"], N.V["semilla-m"] = str(SEMILLA), str(SEMILLA + 1)       # sin coma de miles
guardar("esc", ESCENARIOS, 0); guardar("esc-hoja", HOJA, 0); guardar("años", AÑOS, 0); guardar("ultima", X + AÑOS + 1, 0)

# ------------------------------------------------------------------ 10.1 cuánto importa la tasa
CONTRATOS = {"tem": pagos_seguro(H, 40, 80_000, 20), "vid": pagos_seguro(H, 40, 80_000), "ren": pagos_renta(M, 65, PEN), "dif": pagos_renta(M, 45, PEN, 20)}
NOMBRES = {"tem": "Temporal a 20 años", "vid": "Vida entera", "ren": "Renta desde hoy", "dif": "Renta diferida"}
renglones = []
for c, pagos in CONTRATOS.items():
    v3, v4, v5, D = valor(pagos, 0.03), valor(pagos, I), valor(pagos, 0.05), duracion(pagos, I)
    guardar(f"s-{c}-3", v3, 0); guardar(f"s-{c}-4", v4, 0); guardar(f"s-{c}-5", v5, 0); guardar(f"s-{c}-D", D, 2)
    guardar(f"s-{c}-sube", 100 * (v3 / v4 - 1), 1); guardar(f"s-{c}-baja", 100 * (1 - v5 / v4), 1)
    renglones.append([NOMBRES[c], (v3, 0), (v4, 0), (v5, 0), (D, 2)])
filas("cap10_sens", renglones)
assert imp("s-ren-4") == PRIMA and imp("s-tem-4") == 3632 and imp("s-vid-4") == 18587        # las cifras de los capítulos 4, 5 y 6
a3, a4, a5 = (valor(pagos_renta(M, X), i) for i in (0.03, 0.04, 0.05))
guardar("a65-3", a3, 4); guardar("a65-4", a4, 4); guardar("a65-5", a5, 4)
assert r(PRIMA * imp("a65-3") / imp("a65-4")) == imp("s-ren-3") and r(PRIMA * imp("a65-5") / imp("a65-4")) == imp("s-ren-5")
guardar("caso-mas", imp("s-ren-3") - PRIMA, 0); guardar("caso-pct", 100 * (imp("s-ren-3") / PRIMA - 1), 1)
guardar("caso-cartera", 1000 * (imp("s-ren-3") - PRIMA) / 1e6, 1)                      # millones que faltarían con 1,000 rentas
assert r(100 * (valor(CONTRATOS["ren"], 0.03) / PRIMA - 1), 1) == imp("caso-pct")
# la regla de la duración en la renta de la mujer del caso
guardar("s-ren-D3", duracion(CONTRATOS["ren"], I), 3); guardar("s-dif-D3", duracion(CONTRATOS["dif"], I), 3)
assert abs(duracion(CONTRATOS["dif"], I) - 20 - duracion(CONTRATOS["ren"], I)) < 1e-9      # la diferida es la misma renta, veinte años después
guardar("mod-ren", imp("s-ren-D3") / (1 + I), 3)
est = PRIMA * (1 + imp("mod-ren") / 100)
guardar("est-ren-3", est, 0); guardar("est-ren-corta", r(imp("s-ren-3") - r(est), -1), 0)
assert r(duracion(CONTRATOS["ren"], I) / 1.04, 3) == imp("mod-ren") and r(PRIMA * (1 + duracion(CONTRATOS["ren"], I) / 104)) == imp("est-ren-3")
guardar("mod-vid", imp("s-vid-D") / (1 + I), 1); guardar("vid-real", 100 * (imp("s-vid-3") / imp("s-vid-4") - 1), 1)
assert r(100 * (valor(CONTRATOS["vid"], 0.03) / valor(CONTRATOS["vid"], I) - 1), 1) == imp("vid-real") == imp("s-vid-sube")
guardar("dif-edad", 45, 0); guardar("dif-veces", imp("s-dif-D") / imp("s-ren-D"), 1)
assert r(duracion(CONTRATOS["dif"], I) / duracion(CONTRATOS["ren"], I), 1) == imp("dif-veces")
assert abs(duracion(CONTRATOS["vid"], I) - 33.5) < 0.05                                 # el plazo medio del problema resuelto del capítulo 4

# ------------------------------------------------------------------ 10.2 rendimientos aleatorios
guardar("dos-sube", 9, 0); guardar("dos-baja", 1, 0)
e2 = 0.5 * (1 / 1.09 + 1 / 0.99)
guardar("dos-a", 1 / 1.09, 5); guardar("dos-b", 1 / 0.99, 5); guardar("dos-E", e2, 4); guardar("dos-fijo", 1 / 1.04, 4)
guardar("dos-ieq", 100 * (1 / imp("dos-E") - 1), 2)
assert r(0.5 * (imp("dos-a") + imp("dos-b")), 4) == imp("dos-E") and r(100 * (1 / e2 - 1), 2) == imp("dos-ieq")
DM = media_fuerza(I, SIGMA)                            # media de la fuerza del interés de un año
IEQ = tasa_equivalente(DM, SIGMA)
guardar("dmed", DM, 5); guardar("ln104", math.log(1.04), 5); guardar("s2-medio", SIGMA**2 / 2, 5); guardar("s2", SIGMA**2, 4)
assert r(imp("ln104") - imp("s2-medio"), 5) == imp("dmed")
guardar("ieq", 100 * IEQ, 3)
assert r(100 * (math.exp(imp("dmed") - imp("s2-medio")) - 1), 3) == imp("ieq") and abs(1.04 * math.exp(-SIGMA**2) - 1 - IEQ) < 1e-15
guardar("mediana-I", 100 * (math.exp(DM) - 1), 2); guardar("dt-I", 100 * 1.04 * math.sqrt(math.exp(SIGMA**2) - 1), 1)
guardar("z-pierde", DM / SIGMA, 2); guardar("p-pierde", 100 * norm.cdf(-DM / SIGMA), 0)
assert r(100 * norm.cdf(-imp("z-pierde")), 0) == imp("p-pierde")


def Ev(k, media=DM, sigma=SIGMA):
    """Media del valor actual de $1 a k años."""
    return math.exp(-k * (media - sigma**2 / 2))


def Ev2(k, media=DM, sigma=SIGMA):
    """Media del cuadrado del valor actual de $1 a k años."""
    return math.exp(-2 * k * media + 2 * k * sigma**2)


def cv(k, sigma=SIGMA):
    """Desviación estándar del valor actual de $1 a k años, dividida por su media."""
    return math.sqrt(math.exp(k * sigma**2) - 1)


guardar("ev20", Ev(20), 4); guardar("v20", 1.04**-20, 4); guardar("ev20-mas", 100 * (Ev(20) * 1.04**20 - 1), 1)
assert r((1 + imp("ieq") / 100) ** -20, 4) == imp("ev20")
guardar("cv20", 100 * cv(20), 1); guardar("cv1", 100 * cv(1), 1); guardar("cv40", 100 * cv(40), 1)
assert abs(Ev2(20) - Ev(20) ** 2 * (1 + cv(20) ** 2)) < 1e-15
aeq = valor(pagos_renta(M, X), IEQ)
guardar("a65-eq", aeq, 4)
guardar("ren-eq", PRIMA * imp("a65-eq") / imp("a65-4"), 0); guardar("ren-eq-pct", 100 * (imp("a65-eq") / imp("a65-4") - 1), 1)
assert r(PEN * aeq) == imp("ren-eq")
guardar("ren-eq-mas", imp("ren-eq") - PRIMA, 0)

# ------------------------------------------------------------------ 10.3 el riesgo que no se reparte
CAP, NPL = 10_000, 20
p20 = H.tpx(NPL, 45)
guardar("cd-cap", CAP, 0); guardar("cd-p", p20, 4); guardar("cd-q", 1 - imp("cd-p"), 4); guardar("cd-ev2", Ev2(NPL), 4); guardar("cd-var-v", Ev2(NPL) - Ev(NPL) ** 2, 5)
media_cd = CAP * p20 * Ev(NPL)
guardar("cd-media", CAP * imp("cd-p") * imp("ev20"), 0)                                 # con los datos impresos
assert abs(media_cd - imp("cd-media")) < 1 and r(imp("ev20") ** 2 * (math.exp(NPL * SIGMA**2) - 1), 5) == imp("cd-var-v")
T_MOR = CAP**2 * p20 * (1 - p20) * Ev2(NPL)            # varianza por la mortalidad, con una sola póliza
T_INT = CAP**2 * p20**2 * (Ev2(NPL) - Ev(NPL) ** 2)    # varianza por el interés, la misma con cualquier número de pólizas
guardar("cd-dt-mor", math.sqrt(T_MOR), 0); guardar("cd-dt-int", math.sqrt(T_INT), 0); guardar("cd-dt-1", math.sqrt(T_MOR + T_INT), 0)
assert r(CAP * math.sqrt(imp("cd-p") * imp("cd-q") * imp("cd-ev2"))) == r(math.sqrt(T_MOR)) and r(CAP * imp("cd-p") * math.sqrt(imp("cd-var-v"))) == r(math.sqrt(T_INT))
dt_fijo = lambda n: CAP * Ev(NPL) * math.sqrt(p20 * (1 - p20) / n)                       # con interés fijo a la tasa equivalente
dt_azar = lambda n: math.sqrt(T_MOR / n + T_INT)
parte = lambda n: 100 * T_INT / (T_MOR / n + T_INT)
for n in (1, 3):                                                                       # con los datos impresos
    guardar(f"cd-parte-{n}", 100 * imp("cd-dt-int") ** 2 / (imp("cd-dt-mor") ** 2 / n + imp("cd-dt-int") ** 2), 1)
    assert abs(imp(f"cd-parte-{n}") - parte(n)) < 0.06
guardar("cd-dt-400", dt_azar(400), 0); guardar("cd-parte-400", parte(400), 1); guardar("cd-fijo-400", dt_fijo(400), 0)
guardar("cd-cv-lim", 100 * math.sqrt(T_INT) / media_cd, 1)
assert r(100 * cv(NPL), 1) == imp("cd-cv-lim") == imp("cv20")                            # en el límite solo queda el interés
guardar("cd-n-igual", T_MOR / T_INT, 1)

# ------------------------------------------------------------------ 10.4 simulación: probar el programa y la pensionista
Z = normales(ESCENARIOS, AÑOS)                         # los mismos números para todo el capítulo
FZ = fuerzas(Z, DM, SIGMA)
V = descuentos(FZ)
et = lambda muestra: float(np.std(muestra, ddof=1) / math.sqrt(len(muestra)))             # error estándar de una media
guardar("sim-ev20", V[:, 20].mean(), 4); guardar("sim-ev20-et", et(V[:, 20]), 4)
assert abs(V[:, 20].mean() - Ev(20)) < 2 * et(V[:, 20])
GRANDE = PEN * (V * kp[:-1]).sum(axis=1)               # valor de una pensión en una cartera muy grande, por escenario
guardar("sim-ren", GRANDE.mean(), 0); guardar("sim-ren-et", et(GRANDE), 0); guardar("sim-ren-dif", imp("sim-ren") - imp("ren-eq"), 0)
guardar("sim-ren-veces", imp("sim-ren-dif") / imp("sim-ren-et"), 1)
assert 0 < imp("sim-ren-veces") < 2
# una vida sorteada
U = 0.37
K = int((kp[1:] > U).sum())
guardar("u", U, 2); guardar("u-k", K, 0); guardar("u-edad", X + K, 0); guardar("u-antes", kp[K], 4); guardar("u-despues", kp[K + 1], 4)
assert imp("u-antes") > U > imp("u-despues")
# la pensionista
SALDO, J = retiro(FZ, PRIMA, RETIRO)
_, Jf = retiro(np.full((1, AÑOS), math.log(1 + I)), PRIMA, RETIRO)
JF = int(Jf[0])
guardar("fijo-J", JF, 0); guardar("fijo-edad", X + JF, 0); guardar("fijo-viva", 100 * kp[JF], 1)
VIVE = kp[J]                                           # probabilidad de seguir viva cuando el fondo ya no alcanza, por escenario
guardar("viva", 100 * VIVE.mean(), 1); guardar("viva-et", 100 * et(VIVE), 1)
PCT = (5, 25, 50, 75, 95)
for p, j in zip(PCT, np.percentile(J, PCT)):
    assert j == int(j)
    guardar(f"J-{p}", j, 0); guardar(f"edad-{p}", X + j, 0)
guardar("antes-fijo", 100 * (J < JF).mean(), 0); guardar("antes-80", 100 * (J <= 15).mean(), 0); guardar("nunca", 100 * (J == AÑOS + 1).mean(), 1)
guardar("hasta-92", 100 * (J >= 27).mean(), 0)
guardar("viva-80", 100 * kp[15], 0); guardar("viva-92", 100 * kp[27], 0)
assert imp("J-5") == 15 and imp("J-95") == 27
guardar("sin-80", 100 * float(((J <= 15) * kp[15]).mean()), 1)                            # viva y sin fondo a los 80

# ------------------------------------------------------------------ 10.5 la cartera de mil rentas
NCAR = 1_000
VIVOS = supervivientes(M, X, NCAR, ESCENARIOS)
guardar("car-n", NCAR, 0); guardar("car-prima", NCAR * PRIMA / 1e6, 0)
SIGMAS = (0.0, 0.02, 0.05, 0.08)
CARTERA, renglones = {}, []
for s in SIGMAS:
    costo = PEN * (descuentos(fuerzas(Z, media_fuerza(I, s), s)) * VIVOS).sum(axis=1) / NCAR         # por póliza
    CARTERA[s] = costo
    c = f"car-{round(100 * s)}"
    p995 = float(np.percentile(costo, 99.5))
    guardar(f"{c}-media", costo.mean(), 0); guardar(f"{c}-dt", costo.std(ddof=1), 0); guardar(f"{c}-p", p995, 0)
    guardar(f"{c}-margen", 100 * (r(p995) / PRIMA - 1), 1)
    renglones.append([f"${s:.2f}$" if s else "0 (interés fijo)", (costo.mean(), 0), (costo.std(ddof=1), 0), (p995, 0), (100 * (r(p995) / PRIMA - 1), 1)])
filas("cap10_cartera", renglones)
guardar("car-veces", imp("car-5-margen") / imp("car-0-margen"), 0)
guardar("car-total", NCAR * imp("car-5-p") / 1e6, 1); guardar("car-falta", NCAR * (imp("car-5-p") - PRIMA) / 1e6, 1)
p995, bajo, alto = percentil_con_error(CARTERA[SIGMA], 99.5)
guardar("car-ic-bajo", bajo, 0); guardar("car-ic-alto", alto, 0)
guardar("car-et-media", et(CARTERA[SIGMA]), 0)
guardar("gr-p", float(np.percentile(GRANDE, 99.5)), 0); guardar("gr-dt", GRANDE.std(ddof=1), 0)
guardar("gr-margen", 100 * (imp("gr-p") / PRIMA - 1), 1)
guardar("z995", norm.ppf(0.995), 3)

# ------------------------------------------------------------------ hoja de Excel: los primeros escenarios y una cartera grande
JH, GH = J[:HOJA], GRANDE[:HOJA]
guardar("h-viva", 100 * kp[JH].mean(), 1); guardar("h-viva-et", 100 * et(kp[JH]), 1)
for p, j in zip((5, 50, 95), np.percentile(JH, (5, 50, 95))):
    guardar(f"h-edad-{p}", X + j, 0 if j == int(j) else 1)
guardar("h-media", GH.mean(), 0); guardar("h-dt", GH.std(ddof=1), 0); guardar("h-et", et(GH), 0); guardar("h-p95", float(np.percentile(GH, 95)), 0)
guardar("h-p995", float(np.percentile(GH, 99.5)), 0)
guardar("h-dif", abs(imp("h-media") - imp("ren-eq")), 0); guardar("h-dif-veces", imp("h-dif") / imp("h-et"), 1)
guardar("h-viva-dif", abs(imp("h-viva") - imp("viva")), 1)


def pensionista(pago, sigma, cuantos=ESCENARIOS):
    """Probabilidad (en %) de que la mujer del caso viva más que su dinero, con los mismos números normales."""
    _, j = retiro(fuerzas(Z[:cuantos], media_fuerza(I, sigma), sigma), PRIMA, pago)
    return 100 * float(kp[j].mean())


guardar("xl-pago", 3600, 0); guardar("xl-viva", pensionista(3600, SIGMA, HOJA), 1); guardar("xl-viva-10", pensionista(3600, 0.10, HOJA), 1)
guardar("xl-viva-libro", pensionista(3600, SIGMA), 1); guardar("xl-sigma", 0.10, 2)
_, j36 = retiro(np.full((1, AÑOS), math.log(1 + I)), PRIMA, 3600)
guardar("xl-fijo-edad", X + int(j36[0]), 0); guardar("xl-fijo-viva", 100 * kp[int(j36[0])], 1)

# ------------------------------------------------------------------ problemas resueltos
# 1. la regla de la duración y sus límites, con la renta diferida
dif = CONTRATOS["dif"]
guardar("r1-mod", imp("s-dif-D3") / (1 + I), 3)
assert r(duracion(dif, I) / 1.04, 3) == imp("r1-mod")
for c, tasa in (("35", 0.035), ("2", 0.02)):
    estimado = imp("s-dif-4") * (1 + (I - tasa) * imp("r1-mod"))
    guardar(f"r1-est-{c}", estimado, 0); guardar(f"r1-ex-{c}", valor(dif, tasa), 0)
    assert r(valor(dif, I) * (1 + (I - tasa) * duracion(dif, I) / 1.04)) == imp(f"r1-est-{c}")                 # lo que da la hoja de Excel
    guardar(f"r1-err-{c}", 100 * (1 - r(estimado) / r(valor(dif, tasa))), 1); guardar(f"r1-sube-{c}", 100 * (r(valor(dif, tasa)) / imp("s-dif-4") - 1), 0)
guardar("r1-pct-35", 100 * 0.005 * imp("r1-mod"), 1); guardar("r1-pct-2", 100 * 0.02 * imp("r1-mod"), 1)
# 2. calce con dos bonos sin cupón
PL1, PL2 = 5, 15
w2 = (imp("s-ren-D") - PL1) / (PL2 - PL1)
B2, B1 = PRIMA * w2, PRIMA * (1 - w2)
guardar("r2-w2", 100 * w2, 1); guardar("r2-w1", 100 * (1 - w2), 1); guardar("r2-b1", B1, 0); guardar("r2-b2", B2, 0)
guardar("r2-nom1", B1 * 1.04**PL1, 0); guardar("r2-nom2", B2 * 1.04**PL2, 0)
sube = lambda n, tasa: (1.04 / (1 + tasa)) ** n        # lo que cambia un bono sin cupón a n años cuando la tasa pasa del 4 % a otra
for c, tasa in (("3", 0.03), ("5", 0.05)):
    guardar(f"r2-f1-{c}", sube(PL1, tasa), 5); guardar(f"r2-f2-{c}", sube(PL2, tasa), 5)
    activo = B1 * sube(PL1, tasa) + B2 * sube(PL2, tasa)
    assert r(B1 * imp(f"r2-f1-{c}") + B2 * imp(f"r2-f2-{c}")) == r(activo)
    guardar(f"r2-act-{c}", activo, 0); guardar(f"r2-falta-{c}", imp(f"s-ren-{c}") - r(activo), 0)
    assert abs(imp(f"r2-nom1") * (1 + tasa) ** -PL1 + imp("r2-nom2") * (1 + tasa) ** -PL2 - activo) < 1
guardar("r2-corto", PRIMA * sube(PL1, 0.03), 0); guardar("r2-corto-falta", imp("s-ren-3") - r(PRIMA * sube(PL1, 0.03)), 0)
guardar("r2-falta-pct", 100 * imp("r2-falta-3") / imp("s-ren-3"), 1); guardar("r2-corto-pct", 100 * imp("r2-corto-falta") / imp("s-ren-3"), 1)
assert abs(B1 * PL1 + B2 * PL2 - PRIMA * imp("s-ren-D")) < 1e-6
# 3. lo que puede rendir un fondo
F0, NF = 10_000, 20
dt20 = SIGMA * math.sqrt(NF)
guardar("r3-media", F0 * 1.04**NF, 0); guardar("r3-suma", NF * imp("dmed"), 4); guardar("r3-dt", dt20, 4)
guardar("r3-mediana", F0 * math.exp(imp("r3-suma")), 0)
assert r(F0 * math.exp(NF * DM)) == imp("r3-mediana")
guardar("r3-z-media", dt20 / 2, 3); guardar("r3-p-media", 100 * norm.cdf(imp("r3-z-media")), 1)
assert r(100 * norm.cdf(dt20 / 2), 1) == imp("r3-p-media")
guardar("r3-fijo3", F0 * 1.03**NF, 0); guardar("r3-ln3", NF * math.log(1.03), 4)
z3 = (imp("r3-ln3") - imp("r3-suma")) / imp("r3-dt")
guardar("r3-z-3", abs(z3), 3); guardar("r3-p-3", 100 * norm.cdf(-imp("r3-z-3")), 1)
assert r(100 * norm.cdf((NF * math.log(1.03) - NF * DM) / dt20), 1) == imp("r3-p-3") and z3 < 0
guardar("r3-p5", F0 * math.exp(imp("r3-suma") - 1.645 * imp("r3-dt")), 0)
assert abs(F0 * math.exp(NF * DM - norm.ppf(0.95) * dt20) - imp("r3-p5")) < 3
guardar("r3-p5-tasa", 100 * ((imp("r3-p5") / F0) ** (1 / NF) - 1), 2)
final = F0 / V[:, NF]                                  # valor final del fondo en cada escenario
guardar("r3-sim-p", 100 * float((final < F0 * 1.04**NF).mean()), 1); guardar("r3-sim-p5", float(np.percentile(final, 5)), 0)
guardar("r3-sim-3", 100 * float((final < F0 * 1.03**NF).mean()), 1)
# 4. el crédito y la vida entera con interés aleatorio
for c in ("tem", "vid"):
    veq = valor(CONTRATOS[c], IEQ)
    guardar(f"r4-{c}", veq, 0); guardar(f"r4-{c}-pct", 100 * (r(veq) / imp(f"s-{c}-4") - 1), 1)
guardar("r4-punto", 100 * (I - IEQ) / (1 + I), 2)
tem_esc = (V[:, : len(CONTRATOS["tem"])] * CONTRATOS["tem"]).sum(axis=1)                 # el temporal en cada escenario, con los fallecimientos de la tabla
guardar("r4-sim", tem_esc.mean(), 0); guardar("r4-sim-et", et(tem_esc), 0)
assert abs(tem_esc.mean() - valor(CONTRATOS["tem"], IEQ)) < 2 * et(tem_esc)
guardar("r4-tem-regla", imp("s-tem-D") * imp("r4-punto"), 1); guardar("r4-vid-regla", imp("s-vid-D") * imp("r4-punto"), 1)
guardar("r4-tem-mas", imp("r4-tem") - imp("s-tem-4"), 0); guardar("r4-vid-mas", imp("r4-vid") - imp("s-vid-4"), 0)
assert r(100 * (0.04 - imp("ieq") / 100) / 1.04, 2) == imp("r4-punto")
# 5. cuántas pólizas reparten el riesgo
guardar("r5-uno", 1 - math.exp(-NPL * SIGMA**2), 5); guardar("r5-ns2", NPL * SIGMA**2, 2)
guardar("r5-vida", imp("cd-q") / imp("cd-p") / imp("r5-uno"), 1); guardar("r5-fallecimiento", imp("cd-p") / imp("cd-q") / imp("r5-uno"), 0)
assert imp("r5-vida") == imp("cd-n-igual") and abs((1 - p20) / p20 / (1 - math.exp(-NPL * SIGMA**2)) - T_MOR / T_INT) < 1e-9
assert r(p20 / (1 - p20) / (1 - math.exp(-NPL * SIGMA**2))) == imp("r5-fallecimiento")
# 6. cuántos escenarios hacen falta
guardar("r6-dif", imp("car-5-media") - imp("ren-eq"), 0); guardar("r6-veces", (imp("car-5-media") - imp("ren-eq")) / imp("car-et-media"), 1)
assert r(imp("car-5-dt") / math.sqrt(ESCENARIOS)) == imp("car-et-media")
guardar("r6-dt-rango", math.sqrt(ESCENARIOS * 0.995 * 0.005), 2); guardar("r6-meta", 25, 0); guardar("r6-esc", (imp("car-5-dt") / 25) ** 2, 0); guardar("r6-esc-red", round(imp("r6-esc"), -3), 0); guardar("r6-esc-miles", (imp("car-5-dt") / 25) ** 2 / 1000, 0)
guardar("r6-hoja-et", imp("car-5-dt") / math.sqrt(HOJA), 0)
radio = 1.96 * math.sqrt(ESCENARIOS * 0.995 * 0.005)
guardar("r6-rango", ESCENARIOS * 0.995, 0); guardar("r6-radio", radio, 1); guardar("r6-bajo", math.floor(ESCENARIOS * 0.995 - radio), 0)
guardar("r6-alto", math.ceil(ESCENARIOS * 0.995 + radio), 0)
orden = np.sort(CARTERA[SIGMA])
assert orden[int(imp("r6-bajo")) - 1] == bajo and orden[int(imp("r6-alto")) - 1] == alto
guardar("r6-ancho", (imp("car-ic-alto") - imp("car-ic-bajo")) / 2, 0)
# 7. rendimientos que se parecen a los del año anterior
PHI = 0.5
var_phi = varianza_suma(NF, SIGMA, PHI)
guardar("r7-phi", PHI, 1); guardar("r7-suma", var_phi / SIGMA**2, 2); guardar("r7-dt", math.sqrt(var_phi), 4); guardar("r7-dt-0", dt20, 4)
guardar("r7-veces", math.sqrt(var_phi) / dt20, 2); guardar("r7-limite", 1 / (1 - PHI), 0)
assert r(SIGMA * math.sqrt(imp("r7-suma")), 4) == imp("r7-dt")
guardar("r7-cv", 100 * math.sqrt(math.exp(var_phi) - 1), 1); guardar("r7-cv4", math.sqrt(math.exp(var_phi) - 1), 4); guardar("r7-var", var_phi, 4)
ev_phi = math.exp(-NF * DM + var_phi / 2)
guardar("r7-ev", ev_phi, 4); guardar("r7-ieq", 100 * (ev_phi ** (-1 / NF) - 1), 2)
guardar("r7-dt-cd", CAP * imp("cd-p") * imp("r7-ev") * imp("r7-cv4"), 0)                # con los datos impresos
assert abs(CAP * p20 * ev_phi * math.sqrt(math.exp(var_phi) - 1) - imp("r7-dt-cd")) < 1
assert r(math.sqrt(math.exp(imp("r7-dt") ** 2) - 1), 4) == imp("r7-cv4") and r(math.exp(-imp("r3-suma") + imp("r7-dt") ** 2 / 2), 4) == imp("r7-ev")
guardar("r7-cd-veces", imp("r7-dt-cd") / imp("cd-dt-int"), 1)
# comprobación con los mismos números normales
VP = descuentos(fuerzas(Z, DM, SIGMA, PHI))[:, NF]
guardar("r7-sim-ev", VP.mean(), 4); guardar("r7-sim-et", et(VP), 4); guardar("r7-sim-cv", 100 * VP.std(ddof=1) / VP.mean(), 1)
assert abs(VP.mean() - ev_phi) < 2.5 * et(VP)
# 8. una tasa técnica prudente
renta_a = lambda tasa: valor(pagos_renta(M, X), tasa)
renglones = []
for p in (50, 75, 90, 95):
    fondo = float(np.percentile(GRANDE, p))
    tasa = brentq(lambda t: PEN * renta_a(t) - fondo, -0.02, 0.2)
    guardar(f"r8-f-{p}", fondo, 0); guardar(f"r8-t-{p}", 100 * tasa, 2); guardar(f"r8-pen-{p}", PRIMA * PEN / fondo, 0)
    renglones.append([rf"{p}\,\%", (fondo, 0), (100 * tasa, 2), (PRIMA * PEN / fondo, 0)])
filas("cap10_prudente", renglones)
guardar("r8-menos", 100 * (1 - imp("r8-pen-95") / RETIRO), 0); guardar("r8-a-95", renta_a(imp("r8-t-95") / 100), 3)
guardar("r8-chk", PRIMA / imp("r8-a-95"), 0)
assert abs(imp("r8-chk") - imp("r8-pen-95")) <= 3                                        # la diferencia es el redondeo de la tasa

# ------------------------------------------------------------------ ejercicios de sección
# 10.1
bono = np.array([0.0, 50.0, 50.0, 50.0, 1050.0])
vb, db = valor(bono, I), duracion(bono, I)
guardar("x11-V", vb, 2); guardar("x11-D", db, 2)
for t in range(1, 5):
    guardar(f"x11-c{t}", bono[t] * 1.04**-t, 2)
assert r(sum(imp(f"x11-c{t}") for t in range(1, 5)), 2) == imp("x11-V")
assert r(sum(t * imp(f"x11-c{t}") for t in range(1, 5)) / imp("x11-V"), 2) == imp("x11-D")
guardar("x11-pct", 100 * 0.005 * imp("x11-D") / 1.04, 2); guardar("x11-baja", imp("x11-V") * 0.005 * imp("x11-D") / 1.04, 2)
guardar("x11-ex", valor(bono, 0.045), 2); guardar("x11-ex-baja", imp("x11-V") - r(valor(bono, 0.045), 2), 2)
for c in ("tem", "vid"):
    guardar(f"x12-{c}-est", imp(f"s-{c}-4") * (1 - 0.005 * imp(f"s-{c}-D") / 1.04), 0); guardar(f"x12-{c}-ex", valor(CONTRATOS[c], 0.045), 0)
    assert imp(f"x12-{c}-est") < imp(f"x12-{c}-ex")                                    # la regla exagera la bajada
    guardar(f"x12-{c}-dif", imp(f"x12-{c}-ex") - imp(f"x12-{c}-est"), 0)
    guardar(f"x12-{c}-pct", 0.5 * imp(f"s-{c}-D") / 1.04, 2)
Ia = sum((k + 1) * 1.04**-k * kp[k] for k in range(len(kp) - 1))                         # renta que paga 1, 2, 3...
guardar("x13-Ia", Ia, 2); guardar("x13-D", imp("x13-Ia") / imp("a65-4") - 1, 2)
assert imp("x13-D") == imp("s-ren-D")
# 10.2
S8, I5 = 0.08, 0.05
d8 = media_fuerza(I5, S8)
guardar("x22-ln", math.log(1.05), 5); guardar("x22-s2", S8**2 / 2, 4); guardar("x22-d", d8, 5); guardar("x22-ieq", 100 * tasa_equivalente(d8, S8), 2)
guardar("x22-z", d8 / S8, 2); guardar("x22-p", 100 * norm.cdf(-imp("x22-z")), 0)
assert r(imp("x22-ln") - imp("x22-s2"), 5) == imp("x22-d") and r(100 * (math.exp(imp("x22-d") - imp("x22-s2")) - 1), 2) == imp("x22-ieq")
assert r(100 * norm.cdf(-d8 / S8), 0) == imp("x22-p")
SERIE = (7.2, -1.5, 4.8, 10.1, 2.3, -3.4, 6.0, 5.5)   # rendimientos anuales hipotéticos, en %
logs = np.log(1 + np.array(SERIE) / 100)
guardar("x23-d", logs.mean(), 4); guardar("x23-s", logs.std(ddof=1), 4)
guardar("x23-suma", logs.sum(), 4); guardar("x23-et", 100 * imp("x23-s") / math.sqrt(8), 1)
assert r(imp("x23-suma") / 8, 4) == imp("x23-d")
guardar("x23-bajo", 100 * (imp("x23-d") - 2 * imp("x23-s") / math.sqrt(8)), 1); guardar("x23-alto", 100 * (imp("x23-d") + 2 * imp("x23-s") / math.sqrt(8)), 1)
guardar("x23-rend", 100 * (math.exp(imp("x23-d") + imp("x23-s") ** 2 / 2) - 1), 2); guardar("x23-ieq", 100 * (math.exp(imp("x23-d") - imp("x23-s") ** 2 / 2) - 1), 2)
assert r(100 * (math.exp(logs.mean() + logs.var(ddof=1) / 2) - 1), 2) == imp("x23-rend") and r(100 * tasa_equivalente(logs.mean(), logs.std(ddof=1)), 2) == imp("x23-ieq")
# 10.3
guardar("x31-n", 50, 0); guardar("x31-dt", math.sqrt(imp("cd-dt-mor") ** 2 / 50 + imp("cd-dt-int") ** 2), 0)
guardar("x31-parte", 100 * imp("cd-dt-int") ** 2 / (imp("cd-dt-mor") ** 2 / 50 + imp("cd-dt-int") ** 2), 1)
assert r(dt_azar(50)) == imp("x31-dt") and r(parte(50), 1) == imp("x31-parte")
S2 = 0.02
d2 = media_fuerza(I, S2)
guardar("x32-ev", Ev(NPL, d2, S2), 4); guardar("x32-cv", 100 * cv(NPL, S2), 2); guardar("x32-uno", 1 - math.exp(-NPL * S2**2), 5)
guardar("x32-cvf", imp("x32-cv") / 100, 4)
guardar("x32-lim", CAP * imp("cd-p") * imp("x32-ev") * imp("x32-cvf"), 0); guardar("x32-n", imp("cd-q") / imp("cd-p") / imp("x32-uno"), 1)
assert r(CAP * p20 * Ev(NPL, d2, S2) * cv(NPL, S2)) == imp("x32-lim") and r((1 - p20) / p20 / (1 - math.exp(-NPL * S2**2)), 1) == imp("x32-n")
# 10.4
lx = lambda edad: r(float(M.l(edad)))
guardar("l65", lx(65), 0)
for c, u in (("a", 0.81), ("b", 0.05)):
    k = int((kp[1:] > u).sum())
    guardar(f"x41-u{c}", u, 2); guardar(f"x41-k{c}", k, 0); guardar(f"x41-e{c}", X + k, 0); guardar(f"x41-l{c}", u * lx(65), 0)
    assert lx(X + k) > u * lx(65) > lx(X + k + 1)
    guardar(f"x41-l{c}0", lx(X + k), 0); guardar(f"x41-l{c}1", lx(X + k + 1), 0)
ZM = (0.50, -1.20, 0.30)
saldo = float(PRIMA)
for n, z in enumerate(ZM, 1):
    guardar(f"x42-z{n}", abs(z), 2)
    guardar(f"x42-f{n}", math.exp(imp("dmed") + SIGMA * z), 5)
    guardar(f"x42-d{n}", abs(imp("dmed") + SIGMA * z), 5); guardar(f"x42-r{n}", abs(100 * (imp(f"x42-f{n}") - 1)), 2)
    saldo = (saldo - RETIRO) * imp(f"x42-f{n}")
    guardar(f"x42-b{n}", saldo, 0)
    saldo = imp(f"x42-b{n}")
s3, _ = retiro(np.array([[DM + SIGMA * z for z in ZM]]), PRIMA, RETIRO)
assert abs(s3[0, 3] - imp("x42-b3")) < 3
guardar("x43-esc", 2500, 0); guardar("x43-media", 61_300, 0); guardar("x43-dt", 7_400, 0); guardar("x43-et", 7_400 / 50, 0)
guardar("x43-radio", 1.96 * 148, 0); guardar("x43-bajo", 61_300 - r(1.96 * 148), 0); guardar("x43-alto", 61_300 + r(1.96 * 148), 0)
guardar("x43-meta", 50, 0); guardar("x43-n", (7_400 / 50) ** 2, 0)
# 10.5
guardar("x51-total", NCAR * imp("car-2-p") / 1e6, 1); guardar("x51-margen", NCAR * (imp("car-2-p") - PRIMA) / 1e6, 1)
guardar("x52-normal", imp("car-5-media") + imp("z995") * imp("car-5-dt"), 0)
guardar("x52-corta", imp("car-5-p") - imp("x52-normal"), 0)
guardar("x52-asim", float(((CARTERA[SIGMA] - CARTERA[SIGMA].mean()) ** 3).mean() / CARTERA[SIGMA].std() ** 3), 1)

# ------------------------------------------------------------------ problemas propuestos del final
# calce de la renta diferida con bonos a 10 y a 40 años
w40 = (imp("s-dif-D") - 10) / 30
c40 = imp("s-dif-4") * w40
guardar("x61-w", 100 * w40, 1); guardar("x61-b40", c40, 0); guardar("x61-b10", imp("s-dif-4") - r(c40), 0)
for n in (10, 40):
    guardar(f"x61-f{n}-3", sube(n, 0.03), 5); guardar(f"x61-f{n}-5", sube(n, 0.05), 5)
act = imp("x61-b10") * imp("x61-f10-3") + imp("x61-b40") * imp("x61-f40-3")
assert abs(act - (imp("x61-b10") * sube(10, 0.03) + imp("x61-b40") * sube(40, 0.03))) < 0.5
guardar("x61-act", act, 0); guardar("x61-sobra", r(act) - imp("s-dif-3"), 0)
act5 = imp("x61-b10") * imp("x61-f10-5") + imp("x61-b40") * imp("x61-f40-5")
assert abs(act5 - (imp("x61-b10") * sube(10, 0.05) + imp("x61-b40") * sube(40, 0.05))) < 0.5
guardar("x61-act5", act5, 0); guardar("x61-sobra5", r(act5) - imp("s-dif-5"), 0)
assert imp("x61-sobra") > 0 and imp("x61-sobra5") > 0
# un aporte a 30 años
A0, N30 = 5_000, 30
dt30 = SIGMA * math.sqrt(N30)
guardar("x62-media", A0 * 1.04**N30, 0); guardar("x62-suma", N30 * imp("dmed"), 4); guardar("x62-dt", dt30, 4)
guardar("x62-mediana", A0 * math.exp(imp("x62-suma")), 0); guardar("x62-fijo", A0 * 1.03**N30, 0); guardar("x62-ln3", N30 * math.log(1.03), 4)
guardar("x62-z", abs((imp("x62-ln3") - imp("x62-suma")) / imp("x62-dt")), 3); guardar("x62-p", 100 * norm.cdf(-imp("x62-z")), 0)
guardar("x62-p5", A0 * math.exp(imp("x62-suma") - 1.645 * imp("x62-dt")), 0)
assert r(100 * norm.cdf((N30 * math.log(1.03) - N30 * DM) / dt30), 0) == imp("x62-p") and abs(A0 * math.exp(N30 * DM) - imp("x62-mediana")) < 2
# correlación entre los descuentos a 10 y a 20 años
corr = math.sqrt((math.exp(10 * SIGMA**2) - 1) / (math.exp(20 * SIGMA**2) - 1))
guardar("x64-corr", corr, 3); guardar("x64-aprox", math.sqrt(0.5), 3); guardar("x64-sim", float(np.corrcoef(V[:, 10], V[:, 20])[0, 1]), 2)
assert abs(imp("x64-sim") - corr) < 0.02
# el retiro programado con rendimientos aleatorios: lo que se cobra a los 85 años
rentas = [valor(pagos_renta(M, X + k), I) for k in range(AÑOS + 1)]
fondo = np.full(ESCENARIOS, float(PRIMA))
for k in range(20):
    fondo = fondo * (1 - 1 / rentas[k]) * np.exp(FZ[:, k])
B85 = fondo / rentas[20]
fijo85 = PEN * kp[20]
guardar("x65-fijo", fijo85, 0)
for p, zq in ((5, -1.645), (50, 0.0), (95, 1.645)):
    guardar(f"x65-ex-{p}", fijo85 * math.exp(-NF * SIGMA**2 / 2 + zq * dt20), 0); guardar(f"x65-sim-{p}", float(np.percentile(B85, p)), 0)
    assert abs(imp(f"x65-sim-{p}") / imp(f"x65-ex-{p}") - 1) < 0.02
guardar("x65-factor", math.exp(-NF * SIGMA**2 / 2), 4)
guardar("x65-menos", 100 * float((B85 < fijo85).mean()), 0); guardar("x65-menos-ex", 100 * norm.cdf(dt20 / 2), 1)

if __name__ == "__main__":
    N.escribir()
    print("capítulo 10:", len(N.V), "números")

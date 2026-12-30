"""Calcula todos los números que imprime el capítulo 6 y los guarda como \\valor{clave}."""
import math

import numpy as np
from scipy.optimize import brentq

from cap02_numeros import GRUPO
from comun import Numeros, filas
from mortalidad import iess2020
from primas import Gastos, Poliza, diferido, mixto, prueba_beneficio, temporal, valor_presente, vida_entera
from seguros import Valores

N = Numeros("cap06")
guardar = N.guardar
H, M = iess2020("h"), iess2020("m")
T = {"h": H, "m": M}
I = 0.04
v, d = 1 / (1 + I), I / (1 + I)
V = {s: Valores(T[s], I) for s in "hm"}
VH, VM = V["h"], V["m"]
Z99 = 2.326
guardar("d", d, 5)

# ------------------------------------------------------------------ el caso: hombre de 40 años, $80,000 a 20 años
X, PLAZO, C = 40, 20, 80_000
G0 = Gastos()                                         # gastos hipotéticos del capítulo
TEMP, VIDA, MIXTO, DIF = (temporal(H, X, PLAZO, I, C), vida_entera(H, X, I, C), mixto(H, X, PLAZO, I, C), diferido(H, X, PLAZO, I, C))
VIDA20 = vida_entera(H, X, I, C, PLAZO)
P_T, P_V, P_M = TEMP.pura(), VIDA.pura(), MIXTO.pura()
G_T, G_V, G_M = TEMP.bruta(G0), VIDA.bruta(G0), MIXTO.bruta(G0)
guardar("caso-unica", TEMP.prestaciones(), 0); guardar("caso-P", P_T, 0); guardar("caso-P2", P_T, 2); guardar("caso-G", G_T, 0); guardar("caso-G2", G_T, 2)
guardar("caso-Gmes", TEMP.bruta(G0, 12) / 12, 2); guardar("caso-Gmes-anual", TEMP.bruta(G0, 12), 0); guardar("caso-total", 20 * G_T, 0)
guardar("caso-A", VH.A(X, PLAZO), 5); guardar("caso-a", TEMP.renta(), 3); guardar("caso-a4", TEMP.renta(), 4)

# ------------------------------------------------------------------ 6.1 primas anuales del caso
CASOS = [("Temporal a 20 años", r"$\Ptemp{40}{20}$", lambda t: temporal(t, X, PLAZO, I, C), "temp"),
         ("Vida entera", r"$\Px{40}$", lambda t: vida_entera(t, X, I, C), "vida"),
         ("Vida entera, 20 primas", r"$\Plim{20}{40}$", lambda t: vida_entera(t, X, I, C, PLAZO), "vida20"),
         ("Mixto a 20 años", r"$\Pmix{40}{20}$", lambda t: mixto(t, X, PLAZO, I, C), "mixto"),
         ("Capital diferido a 20 años", r"$\Pdif{40}{20}$", lambda t: diferido(t, X, PLAZO, I, C), "dif")]
ren = []
for nom, simb, f, clave in CASOS:
    fila = [nom, simb]
    for s in "hm":
        p = f(T[s]); fila += [(p.prestaciones(), 0), (p.pura(), 0)]
        guardar(f"{clave}-unica-{s}", p.prestaciones(), 0); guardar(f"{clave}-P-{s}", p.pura(), 0)
    ren.append(fila)
filas("cap06_primas", ren)
guardar("temp-mujer-menos", 100 * (1 - temporal(M, X, PLAZO, I, C).pura() / P_T), 0)
guardar("vida20-mas", 100 * (VIDA20.pura() / P_V - 1), 0)
guardar("a-vida", VIDA.renta(), 3); guardar("a-vida4", VIDA.renta(), 4); guardar("A-vida", VH.A(X), 5); guardar("inv-a", 1 / VIDA.renta(), 5); guardar("P-vida-u", P_V / C, 5)
assert abs(1 / VIDA.renta() - d - P_V / C) < 1e-12 and abs(1 / MIXTO.renta() - d - P_M / C) < 1e-12
# prima natural y prima nivelada del temporal
NAT = C * v * TEMP.q
guardar("nat-1", NAT[0], 0); guardar("nat-10", NAT[9], 0); guardar("nat-20", NAT[19], 0)
cruce = next(k for k in range(PLAZO) if NAT[k] > P_T); guardar("nat-cruce", cruce + 1, 0); guardar("nat-cruce-edad", X + cruce, 0)
assert abs((NAT * TEMP.desc[:-1] * TEMP.vivo[:-1]).sum() / TEMP.renta() - P_T) < 1e-9          # la nivelada es un promedio de las naturales

# ------------------------------------------------------------------ 6.2 la pérdida del asegurador
pr_v, L_v = VIDA.perdida(P_V)
k_eq = next(k for k in range(len(L_v)) if L_v[k] <= 0)                # primer año de fallecimiento sin pérdida
guardar("vida-L1", L_v[0], 0); guardar("vida-eq-anio", k_eq + 1, 0); guardar("vida-eq-edad", X + k_eq, 0); guardar("vida-prob", 100 * pr_v[:k_eq].sum(), 0)
guardar("vida-L90", -L_v[50], 0); guardar("vida-L90-primas", 51, 0)
sdL_v = VIDA.momentos(P_V)[1]; A1, A2 = VH.A(X), Valores(H, (1 + I) ** 2 - 1).A(X); sdZ_v = C * math.sqrt(A2 - A1**2)
assert abs(sdL_v - sdZ_v / (1 - A1)) < 1e-6 and abs(sdL_v - sdZ_v / (d * VIDA.renta())) < 1e-6
guardar("sdL-vida", sdL_v, 0); guardar("sdZ-vida", sdZ_v, 0); guardar("factor-vida", 1 / (1 - A1), 2); guardar("factor-vida-pct", 100 * (1 / (1 - A1) - 1), 0); guardar("sdL-vida-primas", sdL_v / P_V, 0)
guardar("A2-vida", A2, 5)
pr_t, L_t = TEMP.perdida(P_T); sdL_t = TEMP.momentos(P_T)[1]
guardar("temp-gana", -L_t[-1], 0); guardar("temp-vive", 100 * pr_t[-1], 1); guardar("temp-fallece", 100 * (1 - pr_t[-1]), 1); guardar("temp-L1", L_t[0], 0); guardar("temp-L20", L_t[19], 0)
guardar("sdL-temp", sdL_t, 0); guardar("sdL-temp-primas", sdL_t / P_T, 0); guardar("sdL-mixto", MIXTO.momentos(P_M)[1], 0); guardar("sdL-mixto-primas", MIXTO.momentos(P_M)[1] / P_M, 1)
guardar("sdZ-temp", TEMP.momentos(0)[1], 0)
# percentil con una sola póliza: vida entera, 25 %
ALFA = 0.25
j25 = max(j for j in range(H.omega - X) if H.tqx(j, X) <= ALFA)
P25 = C * v ** (j25 + 1) * d / (1 - v ** (j25 + 1))
guardar("per-j", j25, 0); guardar("per-j1", j25 + 1, 0); guardar("per-edad", X + j25, 0); guardar("per-q", 100 * H.tqx(j25, X), 1); guardar("per-q1", 100 * H.tqx(j25 + 1, X), 1)
guardar("per-P", P25, 0); guardar("per-pct", 100 * (P25 / P_V - 1), 0)
pr_, L_ = VIDA.perdida(P25); assert abs(L_[j25]) < 1e-6 and abs(pr_[:j25].sum() - H.tqx(j25, X)) < 1e-12
# percentil con una cartera: prima con un 1 % de probabilidad de pérdida
ren = []
for nom, p, clave in (("Temporal", TEMP, "temp"), ("Vida entera", VIDA, "vida"), ("Mixto", MIXTO, "mixto")):
    fila = [nom, (p.pura(), 0)]
    for n_ in (100, 1_000, 10_000):
        pm = p.con_margen(n_, Z99); fila += [(pm, 0), rf"{100 * (pm / p.pura() - 1):.0f}\,\%"]
        guardar(f"mar-{clave}-{n_}", pm, 0); guardar(f"mar-{clave}-{n_}-pct", 100 * (pm / p.pura() - 1), 0)
    ren.append(fila)
filas("cap06_margen", ren)
for n_ in (100, 1_000, 10_000):                       # la fórmula cerrada de la vida entera coincide con la búsqueda numérica
    As = A1 + Z99 * math.sqrt(A2 - A1**2) / math.sqrt(n_)
    assert abs(C * d * As / (1 - As) - VIDA.con_margen(n_, Z99)) < 1e-6
As = A1 + Z99 * math.sqrt(A2 - A1**2) / math.sqrt(1_000); guardar("mar-Astar", As, 5); guardar("mar-sdZ", math.sqrt(A2 - A1**2), 5)

# ------------------------------------------------------------------ 6.3 primas mensuales
c12 = 11 / 24
guardar("c12", c12, 4); guardar("temp-a12", TEMP.renta(12), 3); guardar("temp-E", VH.E(PLAZO, X), 4)
guardar("temp-12", TEMP.pura(12), 2); guardar("temp-mes", TEMP.pura(12) / 12, 2); guardar("temp-12-pct", 100 * (TEMP.pura(12) / P_T - 1), 1); guardar("temp-12-mas", TEMP.pura(12) - P_T, 2)
assert abs(TEMP.renta(12) - (TEMP.renta() - c12 * (1 - VH.E(PLAZO, X)))) < 1e-12


def tres(p, A_fallecimiento, veces=12):
    """Prima anual pagada en varias veces: fraccionada, sin carácter liberatorio y prorrateable."""
    c = (veces - 1) / (2 * veces)
    return p.pura(veces), p.pura() / (1 - c * d), p.prestaciones() / (p.renta(veces) - A_fallecimiento / (2 * veces))


ren = []
for nom, p, Am, clave in (("Vida entera", VIDA, VH.A(X), "vida"), ("Temporal", TEMP, VH.A(X, PLAZO), "temp")):
    f3 = tres(p, Am)
    ren.append([nom, (p.pura(), 2)] + [c for val in f3 for c in ((val, 2), (val / 12, 2))])
    for k, val in zip(("fr", "nl", "pr"), f3):
        guardar(f"m-{clave}-{k}", val, 2); guardar(f"m-{clave}-{k}-mes", val / 12, 2); guardar(f"m-{clave}-{k}-pct", 100 * (val / p.pura() - 1), 1)
filas("cap06_fraccion", ren)                     # cuadro que la tercera edición no imprime
guardar("nl-factor", 1 / (1 - c12 * d), 4); guardar("nl-interes", 100 * c12 * d, 2)

# ------------------------------------------------------------------ 6.4 prima bruta
ren = []
for nom, p, clave in (("Temporal", TEMP, "temp"), ("Vida entera", VIDA, "vida"), ("Mixto", MIXTO, "mixto")):
    q_ = p.partes(G0)
    assert abs(q_["pura"] + q_["comisiones"] + q_["administracion"] + q_["liquidacion"] - q_["bruta"]) < 1e-9
    ren.append([nom, (q_["pura"], 0), (q_["comisiones"], 0), (q_["administracion"], 0), (q_["liquidacion"], 0), (q_["bruta"], 0), rf"{100 * (q_['bruta'] / q_['pura'] - 1):.0f}\,\%"])
    for k in ("comisiones", "administracion", "liquidacion", "bruta"):
        guardar(f"g-{clave}-{k[:3]}", q_[k], 0)
    guardar(f"g-{clave}-pct", 100 * (q_["bruta"] / q_["pura"] - 1), 0)
filas("cap06_bruta", ren)
guardar("g-num", TEMP.prestaciones() + G0.liquidacion * VH.A(X, PLAZO) + G0.inicial + G0.anual * TEMP.renta(), 0); guardar("g-den", (1 - G0.anual_pct) * TEMP.renta() - G0.inicial_pct, 3)
guardar("g-liq", G0.liquidacion * VH.A(X, PLAZO), 0); guardar("g-man", G0.anual * TEMP.renta(), 0)
pr_g, L_g = TEMP.perdida(G_T, G0); assert abs((pr_g * L_g).sum()) < 1e-8

# ------------------------------------------------------------------ 6.5 prueba de beneficio (sin reservas)
MORT, GANA = 0.90, 0.05
PB = prueba_beneficio(TEMP, G_T, G0, MORT, GANA)
vp, vpp = valor_presente(PB["firma"], GANA), valor_presente(PB["vigor"] * PB["prima"], GANA, adelantado=True)
FONDO = np.zeros(PLAZO)                                # fondo acumulado por póliza emitida, al final de cada año
for k in range(PLAZO):
    FONDO[k] = (FONDO[k - 1] if k else 0.0) * (1 + GANA) + PB["firma"][k]
assert abs(FONDO[-1] / (1 + GANA) ** PLAZO - vp) < 1e-9
guardar("pb-vp", vp, 0); guardar("pb-vpp", vpp, 0); guardar("pb-margen", 100 * vp / vpp, 1); guardar("pb-f1", PB["flujo"][0], 0); guardar("pb-f2", PB["flujo"][1], 0); guardar("pb-f20", PB["flujo"][19], 0)
guardar("pb-f1-abs", -PB["flujo"][0], 0); guardar("pb-negativo", next(k for k in range(1, PLAZO) if PB["flujo"][k] < 0) + 1, 0); guardar("pb-fondo-max", FONDO.max(), 0); guardar("pb-fondo-anio", int(FONDO.argmax()) + 1, 0); guardar("pb-fondo-fin", FONDO[-1], 0)
guardar("pb-recupera", next(k for k in range(PLAZO) if FONDO[k] > 0) + 1, 0); guardar("pb-suma", PB["firma"].sum(), 0)
filas("cap06_beneficio", [[(k + 1, 0), (PB["vigor"][k], 4), (PB["gastos"][k], 0), (PB["intereses"][k], 0), (PB["siniestros"][k], 0), (PB["flujo"][k], 0), (PB["firma"][k], 0), (FONDO[k], 0)]
                          for k in (0, 1, 4, 9, 14, 19)])
base = prueba_beneficio(TEMP, G_T, G0, 1.0, I); assert abs(valor_presente(base["firma"], I)) < 1e-8      # con la base técnica no queda nada
solo_m = valor_presente(prueba_beneficio(TEMP, G_T, G0, MORT, I)["firma"], I); solo_i = valor_presente(prueba_beneficio(TEMP, G_T, G0, 1.0, GANA)["firma"], GANA)
def fondo_final(mort, gana):
    """Fondo acumulado al final del plazo, por póliza emitida."""
    r = prueba_beneficio(TEMP, G_T, G0, mort, gana)["firma"]
    return float((r * (1 + gana) ** np.arange(PLAZO - 1, -1, -1.0)).sum())


assert abs(fondo_final(MORT, GANA) - FONDO[-1]) < 1e-9 and abs(fondo_final(1.0, I)) < 1e-7
guardar("pb-fin-mort", fondo_final(MORT, I), 0); guardar("pb-fin-int", fondo_final(1.0, GANA), 0); guardar("pb-fin-suma", fondo_final(MORT, I) + fondo_final(1.0, GANA), 0)
guardar("pb-fin-resto", FONDO[-1] - fondo_final(MORT, I) - fondo_final(1.0, GANA), 0)
vp_de = lambda mort, gana, G=G_T, g=G0, **k: valor_presente(prueba_beneficio(TEMP, G, g, mort, gana, **k)["firma"], gana)
guardar("pb-mort-eq", 100 * brentq(lambda m_: vp_de(m_, GANA), 0.5, 2.0), 0)


def margen(G, mort=MORT, gana=GANA):
    r = prueba_beneficio(TEMP, G, G0, mort, gana)
    return valor_presente(r["firma"], gana) / valor_presente(r["vigor"] * r["prima"], gana, adelantado=True)


G10 = brentq(lambda G: margen(G) - 0.10, 200, 600); guardar("pb-G10", G10, 0); guardar("pb-G5", brentq(lambda G: margen(G) - 0.05, 200, 600), 0)

# ================================================================== problemas resueltos
# r1: pagar toda la vida o solo unos años (vida entera de $80,000, hombre de 40)
ren = []
for nom, m_ in (("Mientras viva", None), ("Hasta los 65 años", 25), ("Durante 20 años", 20), ("Durante 10 años", 10), ("Una sola vez", 1)):
    p = vida_entera(H, X, I, C, m_); n_ = p.m
    esperadas = p.vivo[:n_].sum()
    ren.append([nom, (p.renta(), 3), (p.pura(), 0), (esperadas, 1), (p.pura() * esperadas, 0)])
    guardar(f"r1-P{m_ or 0}", p.pura(), 0); guardar(f"r1-n{m_ or 0}", esperadas, 1); guardar(f"r1-tot{m_ or 0}", p.pura() * esperadas, 0)
filas("cap06_limitadas", ren)
guardar("r1-a25", vida_entera(H, X, I, C, 25).renta(), 3); guardar("r1-a10", vida_entera(H, X, I, C, 10).renta(), 3)

# r2: un plan de ahorro que devuelve las primas (mujer de 35 años, $50,000 a los 60)
x2, n2, C2 = 35, 25, 50_000
E2, a2, IA2 = VM.E(n2, x2), VM.a(x2, n2), VM.IA(x2, n2)
P2s, P2d, P2b = C2 * E2 / a2, C2 * E2 / (a2 - IA2), C2 * v**n2 * d / (1 - v**n2)
guardar("r2-E", E2, 5); guardar("r2-a", a2, 4); guardar("r2-IA", IA2, 5); guardar("r2-sin", P2s, 0); guardar("r2-dev", P2d, 0); guardar("r2-banco", P2b, 0)
guardar("r2-dev-mas", P2d - P2s, 0); guardar("r2-dev-pct", 100 * (P2d / P2s - 1), 1); guardar("r2-q", 100 * M.tqx(n2, x2), 1); guardar("r2-acum", (1 - v**n2) / d * (1 + I) ** n2, 3)
# con intereses, la devolución convierte el contrato en una cuenta de ahorro
acum = np.array([((1 + I) ** (k + 1) - 1) / d for k in range(n2)])            # primas de $1 con sus intereses al final del año k+1
P2i = C2 * E2 / (a2 - Poliza(M, x2, I, acum).prestaciones()); assert abs(P2i - P2b) < 1e-8
guardar("r2-check", P2d * a2, 0); guardar("r2-check-E", C2 * E2, 0); guardar("r2-check-IA", P2d * IA2, 0)

# r3: la pensión comprada a plazos (mujer de 45 años, $500 al mes desde los 65)
x3, n3 = 45, 20
val3 = 6_000 * VM.af(x3, None, n3)
guardar("r3-valor", val3, 0); guardar("r3-a65", VM.af(65), 3); guardar("r3-E", VM.E(n3, x3), 5); guardar("r3-a", VM.a(x3, n3), 3); guardar("r3-a12", VM.af(x3, n3), 3)
guardar("r3-anual", val3 / VM.a(x3, n3), 0); guardar("r3-mes", val3 / VM.af(x3, n3) / 12, 2); guardar("r3-c65", 6_000 * VM.af(65), 0)
guardar("r3-anual12", val3 / VM.af(x3, n3), 2); guardar("r3-veces", 500 / (val3 / VM.af(x3, n3) / 12), 1); guardar("r3-banco", 6_000 * VM.af(65) * v**n3 / VM.cierta(n3, 12) / 12, 2)
guardar("r3-banco-pct", 100 * (6_000 * VM.af(65) * v**n3 / VM.cierta(n3, 12) / (val3 / VM.af(x3, n3)) - 1), 0); guardar("r3-q", 100 * M.tqx(n3, x3), 1)

# r4: la prima bruta y el tamaño de la póliza (temporal del caso con otros capitales)
den4 = (1 - G0.anual_pct) * TEMP.renta() - G0.inicial_pct
fijo4 = (G0.liquidacion * VH.A(X, PLAZO) + G0.inicial + G0.anual * TEMP.renta()) / den4
mil4 = 1_000 * VH.A(X, PLAZO) / den4
guardar("r4-fijo", fijo4, 2); guardar("r4-mil", mil4, 3); guardar("r4-mil4", mil4, 4); guardar("r4-pura-mil", 1_000 * P_T / C, 3)
ren = []
for cap in (20_000, 80_000, 300_000):
    p = temporal(H, X, PLAZO, I, cap); G = p.bruta(G0)
    assert abs(G - (fijo4 + mil4 * cap / 1_000)) < 1e-8
    ren.append([(cap, 0), (p.pura(), 0), (G, 0), (1_000 * G / cap, 2), rf"{100 * (G / p.pura() - 1):.0f}\,\%"])
    guardar(f"r4-G{cap // 1000}", G, 0); guardar(f"r4-pct{cap // 1000}", 100 * (G / p.pura() - 1), 0); guardar(f"r4-mil{cap // 1000}", 1_000 * G / cap, 2)
filas("cap06_tamano", ren)

# r5: ¿qué interés paga quien fracciona? Recargo del 8 % por pagar cada mes
REC = 0.08
cuota5 = G_T * (1 + REC) / 12
tasa5 = brentq(lambda j: cuota5 * sum((1 + j) ** (-k / 12) for k in range(12)) - G_T, 0.001, 1.0)
guardar("r5-cuota", cuota5, 2); guardar("r5-total", 12 * cuota5, 2); guardar("r5-mas", 12 * cuota5 - G_T, 2); guardar("r5-tasa", 100 * tasa5, 1)
guardar("r5-aprox", 100 * (lambda dd: dd / (1 - dd))(REC / (1 + REC) / c12), 1); guardar("r5-justo", 100 * (TEMP.pura(12) / P_T - 1), 1); guardar("r5-presta", G_T * c12, 0)
guardar("r5-justo5", 100 * (1 / (1 - c12 * (0.05 / 1.05)) - 1), 1)
guardar("r5-dj", REC / (1 + REC) / c12, 4)

# r6: el aporte anual de la empresa: $400 al mes desde los 65 para 220 trabajadoras
PENSION = 4_800
ren, tot6, val6 = [], 0.0, 0.0
for x, _, m in GRUPO:
    n_ = 65 - x; u = PENSION * VM.af(x, None, n_); ap = u / VM.a(x, n_)
    tot6 += m * ap; val6 += m * u
    ren.append([(x, 0), (m, 0), (n_, 0), (u, 0), (VM.a(x, n_), 3), (ap, 0), (m * ap / 1_000, 1)])
    guardar(f"r6-ap{x}", ap, 0)
filas("cap06_aporte", ren)
guardar("r6-total", tot6, 0); guardar("r6-total-mil", tot6 / 1_000, 1); guardar("r6-persona-mes", tot6 / 220 / 12, 0); guardar("r6-valor", val6 / 1e6, 2); guardar("r6-ap56-mes", N["r6-ap56"] / 12, 0)
guardar("r6-razon", N["r6-ap56"] / N["r6-ap27"], 1); guardar("r6-pct56", 100 * 26 * N["r6-ap56"] / tot6, 0)

# r7: el seguro de crédito de una empresa (Lomax con a = 1.6 y b = 6, empresa de 4 años, $100,000 durante 5 años)
a_, b_, t0, C7, n7 = 1.6, 6.0, 4, 100_000, 5
S7 = lambda t: ((b_ + t0) / (b_ + t0 + t)) ** a_
viv7 = np.array([S7(k) for k in range(n7 + 1)]); q7 = 1 - viv7[1:] / viv7[:-1]
A7 = sum(v ** (k + 1) * (viv7[k] - viv7[k + 1]) for k in range(n7)); a7 = sum(v**k * viv7[k] for k in range(n7))
P7 = C7 * A7 / a7; nat7 = C7 * v * q7
guardar("r7-A", A7, 5); guardar("r7-a", a7, 4); guardar("r7-P", P7, 0); guardar("r7-unica", C7 * A7, 0)
filas("cap06_credito", [[(k + 1, 0), (viv7[k], 4), (q7[k], 4), (nat7[k], 0), (P7, 0), (nat7[k] - P7, 0)] for k in range(n7)])
guardar("r7-nat1", nat7[0], 0); guardar("r7-nat5", nat7[4], 0); guardar("r7-falta1", nat7[0] - P7, 0)
deuda7 = (nat7[0] - P7) * (1 + I) / (1 - q7[0])           # lo que debe cada empresa que sigue abierta, tras un año
guardar("r7-deuda1", deuda7, 0); guardar("r7-q1", 100 * q7[0], 1); guardar("r7-q5", 100 * q7[4], 1)
V7 = np.zeros(n7 + 1)
for k in range(n7 - 1, -1, -1):
    V7[k] = v * (q7[k] * C7 + (1 - q7[k]) * V7[k + 1]) - P7
assert abs(V7[0]) < 1e-8 and abs(V7[1] + deuda7) < 1e-8
guardar("r7-V2", -V7[2], 0)

# r8: tres escenarios para el mismo seguro
CANCELA = np.array([0.15] + [0.06] * (PLAZO - 1))
ESC = [("Base del ejemplo~\\ref{ej:beneficio}", MORT, GANA, None, G0, "base"), ("\\emph{a)} Mortalidad de la tabla", 1.0, GANA, None, G0, "mort"),
       ("\\emph{b)} Interés del 4\\,\\%", MORT, I, None, G0, "int"), ("\\emph{c)} Gastos un 25\\,\\% mayores", MORT, GANA, None, Gastos(G0.inicial_pct, G0.anual_pct, 1.25 * G0.inicial, 1.25 * G0.anual, G0.liquidacion), "gas"),
       ("\\emph{d)} Cancelaciones", MORT, GANA, CANCELA, G0, "can")]
ren = []
for nom, mort, gana, can, g, clave in ESC:
    r = prueba_beneficio(TEMP, G_T, g, mort, gana, cancela=can)
    val = valor_presente(r["firma"], gana); pri = valor_presente(r["vigor"] * r["prima"], gana, adelantado=True)
    ren.append([nom, (val, 0), (pri, 0), rf"${100 * val / pri:.1f}$\,\%".replace("$-", "$-")])
    guardar(f"r8-{clave}", val, 0); guardar(f"r8-{clave}-m", 100 * val / pri, 1)
filas("cap06_escenarios", ren)
r_can = prueba_beneficio(TEMP, G_T, G0, MORT, GANA, cancela=CANCELA)
guardar("r8-vigor10", 100 * r_can["vigor"][10], 0); guardar("r8-vigor20", 100 * r_can["vigor"][19] * (1 - MORT * TEMP.q[19]) * (1 - CANCELA[19]), 0)
solo1 = valor_presente(prueba_beneficio(TEMP, G_T, G0, MORT, GANA, cancela=np.array([0.15] + [0.0] * 19))["firma"], GANA); guardar("r8-solo1", solo1, 0)

# ================================================================== ejercicios
# símbolos: mujer de 35 años, $50,000
W, x_ = VM, 35
datos = dict(A=W.A(x_), A10=W.A(x_, 10), mix25=W.mixto(x_, 25), a=W.a(x_), a10=W.a(x_, 10), a20=W.a(x_, 20), a25=W.a(x_, 25))
for k, val in datos.items():
    guardar(f"p1-{k}", val, 5 if k.startswith(("A", "m")) else 3)
guardar("p1-ra", 50_000 * datos["A"] / datos["a"], 0); guardar("p1-rb", 50_000 * datos["A10"] / datos["a10"], 0); guardar("p1-rc", 50_000 * datos["mix25"] / datos["a25"], 0); guardar("p1-rd", 50_000 * datos["A"] / datos["a20"], 0)
# tabla pequeña al 5 %: vida entera de $1,000 a los 90 años
w = 1 / 1.05; pr2 = np.array([0.3, 0.4, 0.3])
A90, a90 = (pr2 * w ** np.arange(1, 4)).sum(), 1 + 0.7 * w + 0.3 * w**2
Pt = 1_000 * A90 / a90; Lt = np.array([1_000 * w ** (k + 1) - Pt * sum(w**j for j in range(k + 1)) for k in range(3)])
guardar("p2-A", A90, 4); guardar("p2-a", a90, 4); guardar("p2-P", Pt, 2)
for k in range(3):
    guardar(f"p2-L{k + 1}", Lt[k], 2)
assert abs((pr2 * Lt).sum()) < 1e-9
guardar("p2-L2x", -Lt[1], 2); guardar("p2-L3x", -Lt[2], 2)
guardar("p2-sd", math.sqrt((pr2 * Lt**2).sum()), 2)
# identidad con dos datos: renta de 12.5 al 4 %
guardar("p3-P", 10_000 * (1 / 12.5 - d), 2); guardar("p3-q", 0.03, 2); guardar("p3-vq", 10_000 * 0.03 / 1.04, 2)
# dos datos: A = 0.20, 2A = 0.07, i = 5 %
d5 = 0.05 / 1.05; a4 = (1 - 0.20) / d5; P4 = 0.20 / a4; sd4 = math.sqrt(0.07 - 0.04) / 0.8
guardar("p4-a", a4, 1); guardar("p4-P", 10_000 * P4, 2); guardar("p4-sd", 10_000 * sd4, 0); guardar("p4-var", 0.03 / 0.64, 6)
As4 = 0.20 + 1.645 * math.sqrt(0.03) / math.sqrt(400); guardar("p4-As", As4, 5); guardar("p4-Pm", 10_000 * d5 * As4 / (1 - As4), 2); guardar("p4-pct", 100 * (d5 * As4 / (1 - As4) / P4 - 1), 1)
# percentil con una sola póliza en la población lineal: 61 años, omega = 101, 5 %
j5 = 10; P5 = 10_000 * w ** (j5 + 1) * d5 / (1 - w ** (j5 + 1)); A61 = (1 - w**40) / 0.05 / 40; a61 = (1 - A61) / d5
guardar("p5-P", P5, 2); guardar("p5-A", A61, 5); guardar("p5-a", a61, 3); guardar("p5-eq", 10_000 * A61 / a61, 2); guardar("p5-veces", P5 / (10_000 * A61 / a61), 1)
# cuántas pólizas para un recargo del 5 %: vida entera y mixto del caso
def polizas(A, sd, rec=0.05):
    objetivo = (1 + rec) * A / (1 - A); As_ = objetivo / (1 + objetivo)
    return math.ceil((Z99 * sd / (As_ - A)) ** 2)


Amix = VH.mixto(X, PLAZO); A2mix = Valores(H, (1 + I) ** 2 - 1).mixto(X, PLAZO)
guardar("p6-vida", polizas(A1, math.sqrt(A2 - A1**2)), 0); guardar("p6-mixto", polizas(Amix, math.sqrt(A2mix - Amix**2)), 0)
guardar("p6-Amix", Amix, 5); guardar("p6-sdmix", math.sqrt(A2mix - Amix**2), 5); guardar("p6-sdvida", math.sqrt(A2 - A1**2), 5)
assert VIDA.con_margen(N["p6-vida"], Z99) / P_V < 1.05 < VIDA.con_margen(N["p6-vida"] - 1, Z99) / P_V
# prima mensual: mujer de 40 años, vida entera de $80,000
pm = vida_entera(M, X, I, C)
guardar("p7-a", pm.renta(), 3); guardar("p7-A", VM.A(X), 5); guardar("p7-anual", pm.pura(), 2); guardar("p7-mes", pm.pura(12) / 12, 2); guardar("p7-mas", pm.pura(12) - pm.pura(), 0)
guardar("p7-tri", pm.pura(4) / 4, 2); guardar("p7-tri-mas", pm.pura(4) - pm.pura(), 0)
# el mixto del caso con cuotas mensuales y trimestrales: el aumento solo depende de la renta de las primas
guardar("p8-P", P_M, 2); guardar("p8-cuota", MIXTO.pura(12) / 12, 0); guardar("p8-pct", 100 * (MIXTO.pura(12) / P_M - 1), 0)
guardar("p8-tri", MIXTO.pura(4) / 4, 0); guardar("p8-tri-pct", 100 * (MIXTO.pura(4) / P_M - 1), 1)
assert abs(MIXTO.pura(12) / P_M - TEMP.pura(12) / P_T) < 1e-12 and abs(MIXTO.pura(12) / P_M - TEMP.renta() / TEMP.renta(12)) < 1e-12
# prima bruta de un mixto: mujer de 45 años, $30,000 a 15 años
p9 = mixto(M, 45, 15, I, 30_000); g9 = Gastos(0.26, 0.04, 90.0, 25.0, 0.0)
guardar("p9-A", VM.mixto(45, 15), 5); guardar("p9-a", p9.renta(), 4); guardar("p9-P", p9.pura(), 0); guardar("p9-G", p9.bruta(g9), 0); guardar("p9-pct", 100 * (p9.bruta(g9) / p9.pura() - 1), 1)
# prima de inventario: gasto de 0.0005 por dólar de capital y año
gi = 0.0005
guardar("p10-a", C * (P_V / C + gi), 0); guardar("p10-b", C * (VIDA20.pura() / C + gi * VIDA.renta() / VIDA20.renta()), 0); guardar("p10-P20", VIDA20.pura(), 2); guardar("p10-razon", VIDA.renta() / VIDA20.renta(), 3)
guardar("p10-g", C * gi, 0); guardar("p10-g20", C * gi * VIDA.renta() / VIDA20.renta(), 2)
# comisión inicial del 80 %
G11 = TEMP.bruta(Gastos(0.75, 0.05, 120.0, 30.0, 200.0)); guardar("p11-G", G11, 0); guardar("p11-mas", G11 - G_T, 0); guardar("p11-pct", 100 * (G11 / G_T - 1), 1); guardar("p11-com", 0.80 * G11, 0); guardar("p11-anual", 0.30 * G11 / TEMP.renta(), 2)
# flujos a mano: temporal a 3 años
q12 = np.array([0.008, 0.009, 0.010]); fl12 = np.array([(150 - 70) * 1.05 - 80, (150 - 10) * 1.05 - 90, (150 - 10) * 1.05 - 100]); vig12 = np.array([1, 0.992, 0.992 * 0.991])
for k in range(3):
    guardar(f"p12-f{k + 1}", fl12[k], 2); guardar(f"p12-e{k + 1}", vig12[k] * fl12[k], 2)
vp12 = valor_presente(vig12 * fl12, 0.05); vpp12 = valor_presente(vig12 * 150, 0.05, adelantado=True)
guardar("p12-vp", vp12, 2); guardar("p12-vpp", vpp12, 2); guardar("p12-m", 100 * vp12 / vpp12, 1)
# verdadero o falso
guardar("p15-div", TEMP.prestaciones() / 20, 0)
# seguro indexado: capital y primas suben un 4 % al año
e40 = H.e(X); guardar("p16-e", e40, 2); guardar("p16-P", C * v / (1 + e40), 0)
k = np.arange(H.omega - X); fallece = np.array([H.d(X + j) for j in k]) / H.l(X); vivo = np.array([H.tpx(int(j), X) for j in k])
assert abs(C * ((1 + I) ** k * v ** (k + 1.0) * fallece).sum() / ((1 + I) ** k * v ** k.astype(float) * vivo).sum() - C * v / (1 + e40)) < 1e-8
# devolución de primas en una vida entera: mujer de 30 años, $40,000
A30, a30, IA30 = VM.A(30), VM.a(30), VM.IA(30)
guardar("p17-A", A30, 5); guardar("p17-a", a30, 3); guardar("p17-IA", IA30, 4); guardar("p17-P", 40_000 * A30 / (a30 - IA30), 2); guardar("p17-sin", 40_000 * A30 / a30, 2)
guardar("p17-pct", 100 * (a30 / (a30 - IA30) - 1), 0)
# seguro de crédito de una empresa nueva (misma ley de Lomax, t0 = 0)
S18 = lambda t: (b_ / (b_ + t)) ** a_; viv18 = np.array([S18(k) for k in range(n7 + 1)]); q18 = 1 - viv18[1:] / viv18[:-1]
A18 = sum(v ** (k + 1) * (viv18[k] - viv18[k + 1]) for k in range(n7)); a18 = sum(v**k * viv18[k] for k in range(n7))
guardar("p18-P", C7 * A18 / a18, 0); guardar("p18-nat1", C7 * v * q18[0], 0); guardar("p18-nat5", C7 * v * q18[4], 0); guardar("p18-unica", C7 * A18, 0); guardar("p18-mas", 100 * (A18 / a18 / (A7 / a7) - 1), 0)
# jubilación patronal hipotética: pensión, auxilio y ocho años más
b19 = 0.8 * 8_000; a65, A65 = VH.a(65), VH.A(65); a8 = (1 - v**8) / I
val19 = b19 * (a65 + A65 * (1 + a8))
guardar("p19-b", b19, 0); guardar("p19-a", a65, 3); guardar("p19-A", A65, 5); guardar("p19-a8", a8, 4); guardar("p19-valor", val19, 0); guardar("p19-pension", b19 * a65, 0); guardar("p19-fallecimiento", b19 * A65 * (1 + a8), 0)
guardar("p19-E", VH.E(25, 40), 5); guardar("p19-a40", VH.a(40, 25), 3); guardar("p19-aporte", val19 * VH.E(25, 40) / VH.a(40, 25), 0)
# una sola prima para hombres y mujeres
tm = temporal(M, X, PLAZO, I, C)
uni = lambda h: (h * TEMP.prestaciones() + (1 - h) * tm.prestaciones()) / (h * TEMP.renta() + (1 - h) * tm.renta())
guardar("p20-P", uni(0.6), 0); guardar("p20-m", tm.pura(), 2); guardar("p20-mas", 100 * (uni(0.6) / tm.pura() - 1), 0); guardar("p20-h-menos", 100 * (1 - uni(0.6) / P_T), 0)
guardar("p20-P80", uni(0.8), 0); guardar("p20-falta", uni(0.8) - uni(0.6), 0)
guardar("p20-uh", TEMP.prestaciones(), 2); guardar("p20-um", tm.prestaciones(), 2); guardar("p20-ah", TEMP.renta(), 3); guardar("p20-am", tm.renta(), 3)
# sensibilidad a la tasa técnica
for nom, f in (("temp", lambda i: temporal(H, X, PLAZO, i, C)), ("mixto", lambda i: mixto(H, X, PLAZO, i, C)), ("vida", lambda i: vida_entera(H, X, i, C))):
    guardar(f"p21-{nom}-3", f(0.03).pura(), 0); guardar(f"p21-{nom}-pct", 100 * (f(0.03).pura() / f(0.04).pura() - 1), 1)
# simulación de 100 temporales con la prima de la aproximación normal
azar = np.random.default_rng(6027)
PM100 = TEMP.con_margen(100, Z99)
pr100, L100 = TEMP.perdida(PM100)
sim = azar.choice(L100, size=(200_000, 100), p=pr100).sum(axis=1)
guardar("p22-prob", 100 * (sim > 0).mean(), 1)


def prob_perdida(P, n_=100, veces=200_000):
    pr_, L_ = TEMP.perdida(P)
    return (np.random.default_rng(6028).choice(L_, size=(veces, n_), p=pr_).sum(axis=1) > 0).mean()


P_sim = brentq(lambda P: prob_perdida(P) - 0.01, PM100, 2 * PM100, xtol=0.5); guardar("p22-P", P_sim, 0); guardar("p22-pct", 100 * (P_sim / P_T - 1), 0)
guardar("p22-esperados", 100 * (1 - pr_t[-1]), 1)

N.escribir()
if __name__ == "__main__":
    print("\n".join(f"{k}={x.replace('{,}', ',')}" for k, x in N.V.items()))

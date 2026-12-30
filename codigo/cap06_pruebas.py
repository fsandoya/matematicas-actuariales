"""Comprueba por una segunda vía los resultados del capítulo 6: recursiones a partir de q(x), fondos año por año,
la fórmula de Hattendorf para la varianza, tanteo y simulación. No usa primas.py ni seguros.py."""
import math

import numpy as np

from cap02_numeros import GRUPO
from cap06_numeros import N
from mortalidad import iess2020

H, M = iess2020("h"), iess2020("m")
num = N.__getitem__
I = 0.04
v, d = 1 / 1.04, 0.04 / 1.04
Z99 = 2.326
vistas = set()


def igual(clave, valor, tol=None):
    """Compara con el número impreso; sin tolerancia solo se admite su redondeo."""
    texto = N.V[clave].replace("{,}", "")
    tol = tol or 0.5 * 10 ** -(len(texto.split(".")[1]) if "." in texto else 0) + 1e-9
    assert abs(num(clave) - valor) <= tol, (clave, num(clave), valor)
    vistas.add(clave)
    print(f"{clave:16s} libro {num(clave):>12}   segunda vía {valor:.5f}")


# ---------------------------------------------------------------- piezas, todas por recursión hacia atrás desde q(x)
def q(t, y):
    return t.q(y) if y < 105 else 1.0


def seguro(t, x, n=None, i=I, fallecimiento=1.0, vida=0.0):
    """Valor de un seguro: paga `fallecimiento` al final del año del fallecimiento y `vida` si llega vivo al final de n años."""
    n = 106 - x if n is None else n
    V, w = vida, 1 / (1 + i)
    for y in range(x + n - 1, x - 1, -1):
        V = w * (q(t, y) * fallecimiento + (1 - q(t, y)) * V)
    return V


def renta(t, x, n=None, i=I, m=1):
    """Renta anticipada de 1 al año en m pagos, n años como mucho; dentro del año, valores en línea recta."""
    n = 106 - x if n is None else n
    a, w = 0.0, 1 / (1 + i)
    for y in range(x + n - 1, x - 1, -1):
        p = 1 - q(t, y)
        a = sum(1 - (j / m) * (1 - w * p) for j in range(m)) / m + w * p * a
    return a


def E(t, n, x, i=I):
    return math.prod((1 - q(t, y)) / (1 + i) for y in range(x, x + n))


def creciente(t, x, n, i=I):
    """Seguro temporal que paga k+1 si el fallecimiento ocurre en el año k+1."""
    return sum(seguro(t, x + k, n - k, i) * E(t, k, x, i) for k in range(n))


def vive(t, x, k):
    return math.prod(1 - q(t, y) for y in range(x, x + k))


def distribucion(t, x, n, P, capital, vida=0.0, pagos=None, i=I):
    """Probabilidad y pérdida para cada año de fallecimiento y, al final, para quien llega vivo. Primas anuales."""
    pagos, w = n if pagos is None else pagos, 1 / (1 + i)
    pr, L, vivo, primas = [], [], 1.0, 0.0
    for k in range(n):
        if k < pagos:
            primas += P * w**k
        pr.append(vivo * q(t, x + k)); L.append(capital * w ** (k + 1) - primas)
        vivo *= 1 - q(t, x + k)
    pr.append(vivo); L.append(vida * w**n - primas)
    return np.array(pr), np.array(L)


def hattendorf(t, x, n, P, capital, vida=0.0, i=I):
    """Desviación estándar de la pérdida con la fórmula de Hattendorf: suma de las varianzas de cada año."""
    w, V, vivo, var = 1 / (1 + i), 0.0, 1.0, 0.0
    for k in range(n):
        qy = q(t, x + k)
        siguiente = ((V + P) * (1 + i) - qy * capital) / (1 - qy) if qy < 1 else 0.0     # reserva al final del año
        var += w ** (2 * (k + 1)) * vivo * qy * (1 - qy) * (capital - siguiente) ** 2
        V, vivo = siguiente, vivo * (1 - qy)
    assert abs(V - vida) < 1e-6 * max(1.0, capital), (V, vida)                             # la reserva termina en el pago final
    return math.sqrt(var)


def biseccion(f, a, b, pasos=200):
    fa = f(a)
    for _ in range(pasos):
        c = (a + b) / 2
        if (f(c) > 0) == (fa > 0):
            a = c
        else:
            b = c
    return (a + b) / 2


# gastos del capítulo: comisión del 50 % el primer año y del 5 % después, $120 al emitir, $30 al año y $200 por siniestro
def bruta(t, x, n, capital, vida=0.0, pagos=None, i=I, m=1, c1=0.50, c2=0.05, emision=120.0, anual=30.0, liq=200.0, con_fallecimiento=True):
    """Prima bruta anual despejada de la ecuación de equivalencia con gastos."""
    pagos = n if pagos is None else pagos
    prest = seguro(t, x, n, i, capital if con_fallecimiento else 0.0, vida)
    fijos = (liq * seguro(t, x, n, i) if con_fallecimiento else 0.0) + emision + anual * renta(t, x, n, i)
    return (prest + fijos) / ((1 - c2) * renta(t, x, pagos, i, m) - (c1 - c2) * renta(t, x, 1, i, m))


def fondo(t, x, n, G, capital, mort=1.0, gana=I, c1=0.50, c2=0.05, emision=120.0, anual=30.0, liq=200.0, cancela=None):
    """Sigue a una póliza emitida: fondo al final de cada año y primas cobradas, con sus valores presentes."""
    F, vigor, serie, vp_primas, flujos = 0.0, 1.0, [], 0.0, []
    for k in range(n):
        qy = min(1.0, mort * q(t, x + k))
        gastos = c2 * G + anual + ((c1 - c2) * G + emision if k == 0 else 0.0)
        por_poliza = (G - gastos) * (1 + gana) - qy * (capital + liq)
        vp_primas += vigor * G / (1 + gana) ** k
        F = F * (1 + gana) + vigor * por_poliza
        serie.append(F); flujos.append((por_poliza, vigor))
        vigor *= (1 - qy) * (1 - (cancela[k] if cancela else 0.0))
    return np.array(serie), vp_primas, flujos, vigor


# ================================================================ el caso y la sección 6.1
X, n, C = 40, 20, 80_000
A_t, a_t = seguro(H, X, n), renta(H, X, n)
P_t = C * A_t / a_t
G_t = bruta(H, X, n, C)
igual("d", d); igual("caso-unica", C * A_t); igual("caso-P", P_t); igual("caso-P2", P_t); igual("caso-G", G_t); igual("caso-G2", G_t)
G12 = bruta(H, X, n, C, m=12); igual("caso-Gmes", G12 / 12); igual("caso-Gmes-anual", G12); igual("caso-total", 20 * G_t)
igual("caso-A", A_t); igual("caso-a", a_t); igual("caso-a4", a_t)
SEG = {"temp": lambda t: (seguro(t, X, n), n), "vida": lambda t: (seguro(t, X), None), "vida20": lambda t: (seguro(t, X), 20),
       "mixto": lambda t: (seguro(t, X, n, vida=1.0), n), "dif": lambda t: (E(t, n, X), n)}
for clave, f in SEG.items():
    for s, t in (("h", H), ("m", M)):
        Av, pagos = f(t)
        igual(f"{clave}-unica-{s}", C * Av); igual(f"{clave}-P-{s}", C * Av / renta(t, X, pagos))
A_v, a_v = seguro(H, X), renta(H, X)
P_v = C * A_v / a_v
igual("temp-mujer-menos", 100 * (1 - (seguro(M, X, n) / renta(M, X, n)) / (A_t / a_t))); igual("vida20-mas", 100 * (a_v / a_t - 1))
igual("a-vida", a_v); igual("A-vida", A_v); igual("inv-a", 1 / a_v); igual("P-vida-u", 1 / a_v - d)
assert abs(A_v - (1 - d * a_v)) < 1e-12                                                  # dualidad entre seguro y renta
nat = [C * v * q(H, X + k) for k in range(n)]
igual("nat-1", nat[0]); igual("nat-10", nat[9]); igual("nat-20", nat[19])
cruce = min(k for k in range(n) if nat[k] > P_t); igual("nat-cruce", cruce + 1); igual("nat-cruce-edad", X + cruce)
assert nat[cruce - 1] < P_t < nat[cruce]

# ================================================================ 6.2 la pérdida del asegurador
pr_v, L_v = distribucion(H, X, 106 - X, P_v, C)
assert abs(pr_v.sum() - 1) < 1e-12 and abs((pr_v * L_v).sum()) < 1e-6
igual("vida-L1", L_v[0]); k_eq = min(k for k in range(66) if L_v[k] <= 0); igual("vida-eq-anio", k_eq + 1); igual("vida-eq-edad", X + k_eq)
igual("vida-prob", 100 * (1 - vive(H, X, k_eq))); igual("vida-L90", -L_v[50]); igual("vida-L90-primas", 51)
sd_v = hattendorf(H, X, 106 - X, P_v, C)                                                 # Hattendorf, sin usar la distribución
A2_v = seguro(H, X, i=1.04**2 - 1); sdZ_v = C * math.sqrt(A2_v - A_v**2)
igual("sdL-vida", sd_v); igual("sdZ-vida", sdZ_v); igual("factor-vida", sd_v / sdZ_v); igual("factor-vida-pct", 100 * (sd_v / sdZ_v - 1)); igual("sdL-vida-primas", sd_v / P_v)
igual("A2-vida", A2_v)
assert abs(sd_v - math.sqrt((pr_v * L_v**2).sum())) < 1e-6                               # las dos vías de la varianza coinciden
pr_t, L_t = distribucion(H, X, n, P_t, C)
igual("temp-gana", -L_t[-1]); igual("temp-vive", 100 * vive(H, X, n)); igual("temp-fallece", 100 * (1 - vive(H, X, n))); igual("temp-L1", L_t[0]); igual("temp-L20", L_t[19])
sd_t = hattendorf(H, X, n, P_t, C); igual("sdL-temp", sd_t); igual("sdL-temp-primas", sd_t / P_t)
A_m, a_m = seguro(H, X, n, vida=1.0), a_t
P_m = C * A_m / a_m
sd_m = hattendorf(H, X, n, P_m, C, vida=C); igual("sdL-mixto", sd_m); igual("sdL-mixto-primas", sd_m / P_m)
A2_t = seguro(H, X, n, i=1.04**2 - 1); igual("sdZ-temp", C * math.sqrt(A2_t - A_t**2))
# una sola póliza, 25 %
j = max(k for k in range(66) if 1 - vive(H, X, k) <= 0.25)
igual("per-j", j); igual("per-j1", j + 1); igual("per-edad", X + j); igual("per-q", 100 * (1 - vive(H, X, j))); igual("per-q1", 100 * (1 - vive(H, X, j + 1)))
P25 = C / sum(1.04**k for k in range(1, j + 2)); igual("per-P", P25); igual("per-pct", 100 * (P25 / P_v - 1))
pr_, L_ = distribucion(H, X, 106 - X, P25, C)
assert pr_[L_ > 1e-6].sum() <= 0.25 < pr_[distribucion(H, X, 106 - X, P25 - 1, C)[1] > 1e-6].sum()       # con un dólar menos ya se pasa del 25 %


def con_margen(n_años, capital, vida, N_, pura):
    """Prima con la que la media más 2.326 desviaciones de la pérdida media de N pólizas es cero, por tanteo."""
    def objetivo(P):
        pr, L = distribucion(H, X, n_años, P, capital, vida)
        media = (pr * L).sum()
        return media + Z99 * math.sqrt((pr * L**2).sum() - media**2) / math.sqrt(N_)
    return biseccion(objetivo, pura, 5 * pura)


for clave, n_años, vida, pura in (("temp", n, 0.0, P_t), ("vida", 106 - X, 0.0, P_v), ("mixto", n, float(C), P_m)):
    for N_ in (100, 1_000, 10_000):
        pm = con_margen(n_años, C, vida, N_, pura)
        igual(f"mar-{clave}-{N_}", pm); igual(f"mar-{clave}-{N_}-pct", 100 * (pm / pura - 1))
        if clave != "temp":                                                             # fórmula cerrada con A*
            Av, A2 = (A_v, A2_v) if clave == "vida" else (A_m, seguro(H, X, n, i=1.04**2 - 1, vida=1.0))
            As = Av + Z99 * math.sqrt(A2 - Av**2) / math.sqrt(N_)
            assert abs(C * d * As / (1 - As) - pm) < 1e-6
igual("mar-Astar", A_v + Z99 * math.sqrt(A2_v - A_v**2) / math.sqrt(1_000)); igual("mar-sdZ", math.sqrt(A2_v - A_v**2))

# ================================================================ 6.3 primas mensuales
igual("c12", 11 / 24)
a12 = renta(H, X, n, m=12); E20 = E(H, n, X)
igual("temp-a12", a12); igual("temp-E", E20); igual("temp-12", C * A_t / a12); igual("temp-mes", C * A_t / a12 / 12)
igual("temp-12-pct", 100 * (a_t / a12 - 1)); igual("temp-12-mas", C * A_t / a12 - P_t)
assert abs(a12 - (a_t - 11 / 24 * (1 - E20))) < 1e-12
for clave, Av, pagos, Am in (("vida", A_v, None, A_v), ("temp", A_t, n, A_t)):
    am, a1 = renta(H, X, pagos, m=12), renta(H, X, pagos)
    fr = C * Av / am
    # sin carácter liberatorio y prorrateable: se despejan de sus ecuaciones de equivalencia por tanteo
    nl = biseccion(lambda P: P * am - (C * Av - 11 / 24 * P * Am), 0.0, 2 * fr)
    pr = biseccion(lambda P: P * am - (C * Av + P / 24 * Am), 0.0, 2 * fr)
    for k, val in (("fr", fr), ("nl", nl), ("pr", pr)):
        igual(f"m-{clave}-{k}", val); igual(f"m-{clave}-{k}-mes", val / 12); igual(f"m-{clave}-{k}-pct", 100 * (val / (C * Av / a1) - 1))
    assert abs(nl - (C * Av / a1) / (1 - 11 / 24 * d)) < 1e-6                             # la fórmula cerrada coincide
igual("nl-factor", 1 / (1 - 11 / 24 * d)); igual("nl-interes", 100 * 11 / 24 * d)

# ================================================================ 6.4 prima bruta
for clave, n_años, vida, Av, a_ in (("temp", n, 0.0, A_t, a_t), ("vida", 106 - X, 0.0, A_v, a_v), ("mixto", n, float(C), A_m, a_t)):
    G = bruta(H, X, n_años, C, vida)
    A1 = seguro(H, X, n_años)
    com, adm, liq = 0.05 * G + 0.45 * G / a_, (120 + 30 * a_) / a_, 200 * A1 / a_
    igual(f"g-{clave}-com", com); igual(f"g-{clave}-adm", adm); igual(f"g-{clave}-liq", liq); igual(f"g-{clave}-bru", G); igual(f"g-{clave}-pct", 100 * (G / (C * Av / a_) - 1))
    # la pérdida con gastos tiene media cero: se sigue a una póliza con la base técnica y el fondo termina en cero
    if vida == 0.0:
        assert abs(fondo(H, X, n_años, G, C)[0][-1]) < 1e-6
igual("g-num", C * A_t + 200 * A_t + 120 + 30 * a_t); igual("g-den", 0.95 * a_t - 0.45); igual("g-liq", 200 * A_t); igual("g-man", 30 * a_t)
assert abs(num("g-num") / num("g-den") - G_t) < 0.05                                      # la división impresa da la prima impresa

# ================================================================ 6.5 prueba de beneficio
F, vpp, flujos, _ = fondo(H, X, n, G_t, C, mort=0.90, gana=0.05)
vp = F[-1] / 1.05**n
igual("pb-vp", vp); igual("pb-vpp", vpp); igual("pb-margen", 100 * vp / vpp); igual("pb-f1", flujos[0][0]); igual("pb-f1-abs", -flujos[0][0]); igual("pb-f2", flujos[1][0]); igual("pb-f20", flujos[19][0])
igual("pb-negativo", min(k for k in range(1, n) if flujos[k][0] < 0) + 1); igual("pb-fondo-max", F.max()); igual("pb-fondo-anio", int(F.argmax()) + 1); igual("pb-fondo-fin", F[-1])
igual("pb-recupera", min(k for k in range(n) if F[k] > 0) + 1); igual("pb-suma", sum(f * w_ for f, w_ in flujos))
fm, fi = fondo(H, X, n, G_t, C, mort=0.90)[0][-1], fondo(H, X, n, G_t, C, gana=0.05)[0][-1]
igual("pb-fin-mort", fm); igual("pb-fin-int", fi); igual("pb-fin-suma", fm + fi); igual("pb-fin-resto", F[-1] - fm - fi)
igual("pb-mort-eq", 100 * biseccion(lambda m_: fondo(H, X, n, G_t, C, mort=m_, gana=0.05)[0][-1], 0.5, 2.0))
margen = lambda G: (lambda r: r[0][-1] / 1.05**n / r[1])(fondo(H, X, n, G, C, mort=0.90, gana=0.05))
igual("pb-G10", biseccion(lambda G: margen(G) - 0.10, 200, 600)); igual("pb-G5", biseccion(lambda G: margen(G) - 0.05, 200, 600))
# el cuadro 6.6: cada fila, por la segunda vía
filas_libro = [[float(c.replace("$", "").replace("{,}", "")) for c in r.rstrip(" \\").split(" & ")] for r in open("../numeros/cap06_beneficio.tex", encoding="utf-8").read().split("\n")]
for fila in filas_libro:
    k = int(fila[0]) - 1
    f_, vig = flujos[k]
    gastos = 0.05 * G_t + 30 + (0.45 * G_t + 120 if k == 0 else 0.0)
    esperado = [k + 1, vig, gastos, (G_t - gastos) * 0.05, 0.9 * q(H, X + k) * 80_200, f_, f_ * vig, F[k]]
    assert all(abs(a - b) <= (0.00005 if c == 1 else 0.5) + 1e-9 for c, (a, b) in enumerate(zip(fila, esperado))), (fila, esperado)

# ================================================================ problemas resueltos
# R6.1 primas limitadas
for t_, clave in ((None, "0"), (25, "25"), (20, "20"), (10, "10"), (1, "1")):
    a_ = renta(H, X, t_); P = C * A_v / a_
    esperadas = sum(vive(H, X, k) for k in range(t_ or 66))
    igual(f"r1-P{clave}", P); igual(f"r1-n{clave}", esperadas); igual(f"r1-tot{clave}", P * esperadas)
igual("r1-a25", renta(H, X, 25)); igual("r1-a10", renta(H, X, 10))
# R6.2 ahorro con devolución de primas: mujer de 35 años, $50,000 a los 60
E25, a25, IA25 = E(M, 25, 35), renta(M, 35, 25), creciente(M, 35, 25)
dev = 50_000 * E25 / (a25 - IA25)
igual("r2-E", E25); igual("r2-a", a25); igual("r2-IA", IA25); igual("r2-sin", 50_000 * E25 / a25); igual("r2-dev", dev)
banco = 50_000 / sum(1.04**k for k in range(1, 26)); igual("r2-banco", banco); igual("r2-acum", sum(1.04**k for k in range(1, 26)))
igual("r2-dev-mas", dev - 50_000 * E25 / a25); igual("r2-dev-pct", 100 * (dev * a25 / (50_000 * E25) - 1)); igual("r2-q", 100 * (1 - vive(M, 35, 25)))
igual("r2-check", dev * a25); igual("r2-check-E", 50_000 * E25); igual("r2-check-IA", dev * IA25)
# con intereses: se sigue el fondo de una persona que paga la cuota del banco; si fallece se lleva su saldo y a los 60 tiene 50,000
saldo = 0.0
for k in range(25):
    saldo = (saldo + banco) * 1.04
assert abs(saldo - 50_000) < 1e-6
# con devolución sin intereses, por simulación directa del valor presente de lo que paga y recibe cada asegurada
pr = np.array([vive(M, 35, k) * q(M, 35 + k) for k in range(25)] + [vive(M, 35, 25)])
paga = np.array([dev * sum(v**j for j in range(k + 1)) for k in range(25)] + [dev * sum(v**j for j in range(25))])
recibe = np.array([dev * (k + 1) * v ** (k + 1) for k in range(25)] + [50_000 * v**25])
assert abs((pr * (recibe - paga)).sum()) < 1e-6
# R6.3 pensión comprada a plazos: mujer de 45 años, $500 al mes desde los 65
E20m, a65, a45, a45m = E(M, 20, 45), renta(M, 65, m=12), renta(M, 45, 20), renta(M, 45, 20, m=12)
valor = 6_000 * E20m * a65
igual("r3-valor", valor); igual("r3-a65", a65); igual("r3-E", E20m); igual("r3-a", a45); igual("r3-a12", a45m); igual("r3-anual", valor / a45); igual("r3-anual12", valor / a45m)
igual("r3-mes", valor / a45m / 12); igual("r3-c65", 6_000 * a65); igual("r3-veces", 500 / (valor / a45m / 12))
cierta12 = sum(v**k * (1 - (j / 12) * (1 - v)) / 12 for k in range(20) for j in range(12))       # renta cierta mensual, misma regla
igual("r3-banco", 6_000 * a65 * v**20 / cierta12 / 12); igual("r3-banco-pct", 100 * (6_000 * a65 * v**20 / cierta12 / (valor / a45m) - 1)); igual("r3-q", 100 * (1 - vive(M, 45, 20)))
# R6.4 tamaño de la póliza
for miles in (20, 80, 300):
    G = bruta(H, X, n, 1_000 * miles); pura = 1_000 * miles * A_t / a_t
    igual(f"r4-G{miles}", G); igual(f"r4-pct{miles}", 100 * (G / pura - 1)); igual(f"r4-mil{miles}", G / miles)
igual("r4-fijo", bruta(H, X, n, 0.0)); igual("r4-mil", bruta(H, X, n, 1_000.0) - bruta(H, X, n, 0.0)); igual("r4-pura-mil", 1_000 * A_t / a_t)
# la comprobación del resuelto, con las cifras impresas
igual("r4-mil4", bruta(H, X, n, 1_000.0) - bruta(H, X, n, 0.0))
assert abs(num("r4-fijo") + num("r4-mil4") * 80 - num("caso-G2")) < 0.006, "comprobación de R6.4"
# R6.5 interés del fraccionamiento
cuota = G_t * 1.08 / 12
tasa = biseccion(lambda j_: cuota * sum((1 + j_) ** (-k / 12) for k in range(12)) - G_t, 0.01, 1.0)
igual("r5-cuota", cuota); igual("r5-total", 12 * cuota); igual("r5-mas", 0.08 * G_t); igual("r5-tasa", 100 * tasa)
dj = (1 - 1 / 1.08) * 24 / 11; igual("r5-dj", dj); igual("r5-aprox", 100 * dj / (1 - dj)); igual("r5-justo", 100 * (a_t / a12 - 1)); igual("r5-presta", G_t * 11 / 24)
igual("r5-justo5", 100 * (1 / (1 - 11 / 24 * 0.05 / 1.05) - 1))
rec5 = num("r5-justo5") / 100
assert abs(biseccion(lambda j_: G_t * (1 + rec5) / 12 * sum((1 + j_) ** (-k / 12) for k in range(12)) - G_t, 0.001, 1.0) - 0.05) < 0.003   # con ese recargo, la tasa exacta es casi el 5 %
# R6.6 aporte anual de la empresa
total = valor_promesa = 0.0
for x_, _, mujeres in GRUPO:
    val = 4_800 * E(M, 65 - x_, x_) * a65
    ap = val / renta(M, x_, 65 - x_)
    igual(f"r6-ap{x_}", ap); total += mujeres * ap; valor_promesa += mujeres * val
igual("r6-total", total, 1.0); igual("r6-total-mil", total / 1_000); igual("r6-persona-mes", total / 220 / 12); igual("r6-valor", valor_promesa / 1e6)
ap56, ap27 = (4_800 * E(M, 65 - x_, x_) * a65 / renta(M, x_, 65 - x_) for x_ in (56, 27))
igual("r6-ap56-mes", ap56 / 12); igual("r6-razon", ap56 / ap27); igual("r6-pct56", 100 * 26 * ap56 / total)
# R6.7 seguro de crédito de una empresa de cuatro años (Lomax, a = 1.6 y b = 6)
S = lambda k, t0=4: (10 / (10 + k)) ** 1.6 if t0 == 4 else (6 / (6 + k)) ** 1.6
A7 = sum(v ** (k + 1) * (S(k) - S(k + 1)) for k in range(5)); a7 = sum(v**k * S(k) for k in range(5)); P7 = 100_000 * A7 / a7
q7 = [1 - S(k + 1) / S(k) for k in range(5)]
igual("r7-A", A7); igual("r7-a", a7); igual("r7-P", P7); igual("r7-unica", 100_000 * A7); igual("r7-nat1", 100_000 * v * q7[0]); igual("r7-nat5", 100_000 * v * q7[4])
igual("r7-falta1", 100_000 * v * q7[0] - P7); igual("r7-q1", 100 * q7[0]); igual("r7-q5", 100 * q7[4])
# lo que falta por recuperar de cada empresa que sigue: fondo por póliza en vigor, año a año
deuda, por_poliza = 0.0, []
for k in range(5):
    deuda = ((deuda + P7) * 1.04 - q7[k] * 100_000) / (1 - q7[k]); por_poliza.append(deuda)
igual("r7-deuda1", -por_poliza[0]); igual("r7-V2", -por_poliza[1]); assert abs(por_poliza[4]) < 1e-6
assert abs(sum(v**k * S(k) * 100_000 * v * q7[k] for k in range(5)) - 100_000 * A7) < 1e-8      # las primas naturales tienen el mismo valor
# R6.8 escenarios
ESC = {"base": {}, "mort": dict(mort=1.0), "int": dict(gana=0.04), "gas": dict(emision=150.0, anual=37.5), "can": dict(cancela=[0.15] + [0.06] * 19)}
for clave, cambio in ESC.items():
    arg = {"mort": 0.90, "gana": 0.05, **cambio}
    F_, vpp_, _, vig_ = fondo(H, X, n, G_t, C, **arg)
    igual(f"r8-{clave}", F_[-1] / (1 + arg["gana"]) ** n); igual(f"r8-{clave}-m", 100 * F_[-1] / (1 + arg["gana"]) ** n / vpp_)
    if clave == "can":
        igual("r8-vigor20", 100 * vig_)
vig10 = 1.0
for k in range(10):
    vig10 *= (1 - 0.9 * q(H, X + k)) * (1 - (0.15 if k == 0 else 0.06))
igual("r8-vigor10", 100 * vig10)
igual("r8-solo1", fondo(H, X, n, G_t, C, mort=0.90, gana=0.05, cancela=[0.15] + [0.0] * 19)[0][-1] / 1.05**n)


# ================================================================ ejercicios: se resuelven con los datos impresos en el enunciado
dato = num
# 6.1 símbolos: mujer de 35 años, $50,000
for clave, valor_ in (("p1-A", seguro(M, 35)), ("p1-A10", seguro(M, 35, 10)), ("p1-mix25", seguro(M, 35, 25, vida=1.0)), ("p1-a", renta(M, 35)), ("p1-a10", renta(M, 35, 10)),
                      ("p1-a20", renta(M, 35, 20)), ("p1-a25", renta(M, 35, 25))):
    igual(clave, valor_)
igual("p1-ra", 50_000 * dato("p1-A") / dato("p1-a")); igual("p1-rb", 50_000 * dato("p1-A10") / dato("p1-a10")); igual("p1-rc", 50_000 * dato("p1-mix25") / dato("p1-a25")); igual("p1-rd", 50_000 * dato("p1-A") / dato("p1-a20"))
# 6.2 tabla pequeña al 5 %, con fracciones exactas
from fractions import Fraction as Fr
w = Fr(100, 105); pr3 = [Fr(3, 10), Fr(4, 10), Fr(3, 10)]
A90 = sum(p_ * w ** (k + 1) for k, p_ in enumerate(pr3)); a90 = 1 + Fr(7, 10) * w + Fr(3, 10) * w**2
P90 = 1_000 * A90 / a90; L90 = [1_000 * w ** (k + 1) - P90 * sum(w**j_ for j_ in range(k + 1)) for k in range(3)]
assert sum(p_ * l_ for p_, l_ in zip(pr3, L90)) == 0 and A90 == 1 - (1 - w) * a90
igual("p2-A", float(A90)); igual("p2-a", float(a90)); igual("p2-P", float(P90)); igual("p2-L1", float(L90[0])); igual("p2-L2", float(L90[1])); igual("p2-L3", float(L90[2]))
igual("p2-L2x", -float(L90[1])); igual("p2-L3x", -float(L90[2])); igual("p2-sd", math.sqrt(float(sum(p_ * l_**2 for p_, l_ in zip(pr3, L90)))))
# 6.3 identidad
igual("p3-P", 10_000 * (1 / 12.5 - d)); igual("p3-q", 0.03); igual("p3-vq", 10_000 * 0.03 * v)
qc = 0.03; ac = 1 / (1 - v * (1 - qc)); assert abs((1 / ac - d) - v * qc) < 1e-12        # con q constante, P = v q
# 6.4 dos datos al 5 %
d5 = 0.05 / 1.05; a4 = (1 - 0.20) / d5; P4 = 0.20 / a4
igual("p4-a", a4); igual("p4-P", 10_000 * P4); igual("p4-var", (1 + P4 / d5) ** 2 * (0.07 - 0.20**2)); igual("p4-sd", 10_000 * (1 + P4 / d5) * math.sqrt(0.03))
As4 = 0.20 + 1.645 * math.sqrt(0.03) / 20; igual("p4-As", As4)
Pm4 = biseccion(lambda P: (P * a4 - 0.20) * -1 + 1.645 * (1 + P / d5) * math.sqrt(0.03) / 20, P4, 2 * P4)      # E(L) + 1.645 sd/raíz(N) = 0, con L = (1 + P/d) Z - P/d
igual("p4-Pm", 10_000 * Pm4); igual("p4-pct", 100 * (Pm4 / P4 - 1))
# 6.5 población lineal: 61 años, 40 años por delante, 5 %
w5 = 1 / 1.05; j5 = max(k for k in range(41) if k / 40 <= 0.25)
P5 = 10_000 / sum(1.05**k for k in range(1, j5 + 2)); igual("p5-P", P5)
A61 = sum(w5 ** (k + 1) / 40 for k in range(40)); a61 = sum(w5**k * (40 - k) / 40 for k in range(40))
igual("p5-A", A61); igual("p5-a", a61); igual("p5-eq", 10_000 * A61 / a61); igual("p5-veces", P5 / (10_000 * A61 / a61))
# 6.6 número de pólizas para un recargo del 5 %, con los datos impresos
for clave, Av, sd_ in (("vida", dato("A-vida"), dato("p6-sdvida")), ("mixto", dato("p6-Amix"), dato("p6-sdmix"))):
    r = 1.05 * Av / (1 - Av); As = r / (1 + r)
    igual(f"p6-{clave}", math.ceil((Z99 * sd_ / (As - Av)) ** 2))
igual("p6-Amix", A_m); igual("p6-sdmix", math.sqrt(seguro(H, X, n, i=1.04**2 - 1, vida=1.0) - A_m**2)); igual("p6-sdvida", math.sqrt(A2_v - A_v**2))
# 6.7 prima mensual: mujer de 40 años
igual("p7-A", seguro(M, X)); igual("p7-a", renta(M, X)); anual7 = C * dato("p7-A") / dato("p7-a"); igual("p7-anual", anual7, 0.03)
igual("p7-mes", C * dato("p7-A") / (dato("p7-a") - 11 / 24) / 12); igual("p7-mas", C * dato("p7-A") / (dato("p7-a") - 11 / 24) - anual7)
igual("p7-tri", C * dato("p7-A") / (dato("p7-a") - 3 / 8) / 4); igual("p7-tri-mas", C * dato("p7-A") / (dato("p7-a") - 3 / 8) - anual7)
# el mixto del caso con cuotas mensuales y trimestrales
am1, am12, am4 = renta(H, X, n), renta(H, X, n, m=12), renta(H, X, n, m=4)
igual("p8-P", P_m); igual("p8-cuota", C * A_m / am12 / 12); igual("p8-pct", 100 * (am1 / am12 - 1)); igual("p8-tri", C * A_m / am4 / 4); igual("p8-tri-pct", 100 * (am1 / am4 - 1))
# y con los datos impresos: la prima anual del enunciado y las rentas del ejemplo de la sección
a_imp, a12_imp = dato("caso-a"), dato("temp-a12"); a4_imp = a_imp - 3 / 8 * (1 - dato("temp-E"))
igual("p8-cuota", dato("p8-P") * a_imp / a12_imp / 12); igual("p8-pct", 100 * (a_imp / a12_imp - 1)); igual("p8-tri", dato("p8-P") * a_imp / a4_imp / 4); igual("p8-tri-pct", 100 * (a_imp / a4_imp - 1))
# 6.9 prima bruta de un mixto: mujer de 45 años
igual("p9-A", seguro(M, 45, 15, vida=1.0)); igual("p9-a", renta(M, 45, 15))
P9 = 30_000 * dato("p9-A") / dato("p9-a"); G9 = (30_000 * dato("p9-A") + 90 + 25 * dato("p9-a")) / (0.96 * dato("p9-a") - 0.26)
igual("p9-P", P9); igual("p9-G", G9); igual("p9-pct", 100 * (G9 / P9 - 1))
assert abs(bruta(M, 45, 15, 30_000, 30_000.0, c1=0.30, c2=0.04, emision=90.0, anual=25.0, liq=0.0) - G9) < 0.02
# 6.10 prima de inventario, con los datos impresos de cuatro decimales
a40, a4020 = dato("a-vida4"), dato("caso-a4"); igual("a-vida4", a_v)
igual("p10-a", C * (1 / a40 - d + 0.0005)); igual("p10-b", C * ((1 - d * a40) / a4020 + 0.0005 * a40 / a4020)); igual("p10-P20", C * A_v / a_t); igual("p10-razon", a_v / a_t)
igual("p10-g", C * 0.0005); igual("p10-g20", C * 0.0005 * a_v / a_t)
# 6.11 comisión del 80 % el primer año
G11 = dato("g-num") / (0.95 * dato("caso-a") - 0.75)
igual("p11-G", G11); igual("p11-mas", G11 - dato("caso-G2")); igual("p11-pct", 100 * (G11 / dato("caso-G2") - 1)); igual("p11-com", 0.8 * G11); igual("p11-anual", 0.30 * bruta(H, X, n, C, c1=0.80) / a_t)
assert abs(bruta(H, X, n, C, c1=0.80) - G11) < 0.02
# 6.12 flujos a mano
q12 = [0.008, 0.009, 0.010]; vig, vp12, vpp12 = 1.0, 0.0, 0.0
for k in range(3):
    f_ = (150 - 10 - (60 if k == 0 else 0)) * 1.05 - q12[k] * 10_000
    igual(f"p12-f{k + 1}", f_); igual(f"p12-e{k + 1}", vig * f_)
    vp12 += vig * f_ / 1.05 ** (k + 1); vpp12 += vig * 150 / 1.05**k; vig *= 1 - q12[k]
igual("p12-vp", vp12); igual("p12-vpp", vpp12); igual("p12-m", 100 * vp12 / vpp12)
# 6.15 verdadero o falso
igual("p15-div", dato("caso-unica") / 20, 0.6)
# 6.16 capital y primas que suben un 4 %
e40 = sum(vive(H, X, k) for k in range(1, 66)); igual("p16-e", e40); igual("p16-P", C * v / (1 + dato("p16-e")))
num_ = sum(C * 1.04**k * v ** (k + 1) * vive(H, X, k) * q(H, X + k) for k in range(66)); den_ = sum(1.04**k * v**k * vive(H, X, k) for k in range(66))
assert abs(num_ / den_ - C * v / (1 + e40)) < 1e-8
# 6.17 vida entera con devolución de primas: mujer de 30 años
IA30 = creciente(M, 30, 76)
igual("p17-A", seguro(M, 30)); igual("p17-a", renta(M, 30)); igual("p17-IA", IA30)
igual("p17-P", 40_000 * dato("p17-A") / (dato("p17-a") - dato("p17-IA"))); igual("p17-sin", 40_000 * dato("p17-A") / dato("p17-a")); igual("p17-pct", 100 * (dato("p17-a") / (dato("p17-a") - dato("p17-IA")) - 1))
# 6.18 empresa recién creada
S0 = lambda k: (6 / (6 + k)) ** 1.6
A18 = sum(v ** (k + 1) * (S0(k) - S0(k + 1)) for k in range(5)); a18 = sum(v**k * S0(k) for k in range(5))
igual("p18-P", 100_000 * A18 / a18); igual("p18-unica", 100_000 * A18); igual("p18-nat1", 100_000 * v * (1 - S0(1))); igual("p18-nat5", 100_000 * v * (1 - S0(5) / S0(4))); igual("p18-mas", 100 * (A18 / a18 / (A7 / a7) - 1))
# 6.19 jubilación patronal
b19 = 0.8 * 8_000; a8 = sum(v**k for k in range(1, 9))
igual("p19-b", b19); igual("p19-a", renta(H, 65)); igual("p19-A", seguro(H, 65)); igual("p19-a8", a8); igual("p19-E", E(H, 25, 40)); igual("p19-a40", renta(H, 40, 25))
val19 = b19 * (dato("p19-a") + dato("p19-A") * (1 + dato("p19-a8")))
igual("p19-valor", val19); igual("p19-pension", b19 * dato("p19-a")); igual("p19-fallecimiento", b19 * dato("p19-A") * (1 + dato("p19-a8"))); igual("p19-aporte", val19 * dato("p19-E") / dato("p19-a40"))
# pago a pago: pensión al principio de cada año; al fallecer, auxilio al final del año y ocho pagos más
directo = sum(vive(H, 65, k) * v**k * b19 for k in range(41)) + sum(vive(H, 65, k) * q(H, 65 + k) * sum(b19 * v ** (k + 1 + j_) for j_ in range(9)) for k in range(41))
assert abs(directo - b19 * (renta(H, 65) + seguro(H, 65) * (1 + a8))) < 1e-6
# 6.20 una prima para hombres y mujeres, con los datos impresos
uh, um, ah, am_ = dato("p20-uh"), dato("p20-um"), dato("p20-ah"), dato("p20-am")
igual("p20-uh", C * A_t); igual("p20-um", C * seguro(M, X, n)); igual("p20-ah", a_t); igual("p20-am", renta(M, X, n)); igual("p20-m", um / am_)
uni = lambda h: (h * uh + (1 - h) * um) / (h * ah + (1 - h) * am_)
igual("p20-P", uni(0.6)); igual("p20-mas", 100 * (uni(0.6) / (um / am_) - 1)); igual("p20-h-menos", 100 * (1 - uni(0.6) / (uh / ah))); igual("p20-P80", uni(0.8)); igual("p20-falta", uni(0.8) - uni(0.6))
# 6.21 tasa técnica del 3 %
for clave, f in (("temp", lambda i: C * seguro(H, X, n, i) / renta(H, X, n, i)), ("mixto", lambda i: C * seguro(H, X, n, i, vida=1.0) / renta(H, X, n, i)), ("vida", lambda i: C * seguro(H, X, i=i) / renta(H, X, i=i))):
    igual(f"p21-{clave}-3", f(0.03)); igual(f"p21-{clave}-pct", 100 * (f(0.03) / f(0.04) - 1))


# 6.22 cien temporales: probabilidad exacta de pérdida, condicionando en el número de fallecimientos
def prob_perdida(P, N_=100, paso=2.0):
    """P(pérdida total > 0) de N temporales del caso con prima anual P, por convolución en una rejilla de $2."""
    from math import comb

    pr, L = distribucion(H, X, n, P, C)
    q_m = 1 - pr[-1]                                                  # fallece dentro del plazo
    extra = L[:-1] - L[-1]                                            # lo que añade cada fallecimiento a la pérdida total
    umbral = -N_ * L[-1]                                              # hay pérdida si la suma de los extras lo supera
    idx = np.rint(extra / paso).astype(int)
    cond = np.zeros(idx.max() + 1); np.add.at(cond, idx, pr[:-1] / q_m)
    segura = next(m_ for m_ in range(1, N_ + 1) if m_ * extra.min() > umbral)      # con tantos fallecimientos la pérdida es segura
    largo = 1 << int(np.ceil(np.log2(segura * (idx.max() + 1))))
    fc, total = np.fft.rfft(cond, largo), 0.0
    for fallecimientos in range(1, N_ + 1):
        p_m = comb(N_, fallecimientos) * q_m**fallecimientos * (1 - q_m) ** (N_ - fallecimientos)
        if fallecimientos * extra.max() <= umbral:
            continue
        if fallecimientos >= segura:
            total += p_m
        else:
            total += p_m * np.fft.irfft(fc**fallecimientos, largo)[int(np.floor(umbral / paso)) + 1:].sum()
    return total


igual("p22-esperados", 100 * (1 - vive(H, X, n)))
p495 = prob_perdida(num("mar-temp-100"))
igual("p22-prob", 100 * p495, 0.15)
P1 = biseccion(lambda P: prob_perdida(P) - 0.01, 480.0, 600.0, pasos=14)
igual("p22-P", P1, 6.0); igual("p22-pct", 100 * (P1 / P_t - 1), 2.5)
print(f"cien temporales: probabilidad exacta con $495, {100 * p495:.2f} %; prima exacta para el 1 %, ${P1:.1f}")

faltan = sorted(set(N.V) - vistas)
print(len(vistas), "de", len(N.V), "comprobadas. Sin segunda vía:", ", ".join(faltan) or "ninguna")

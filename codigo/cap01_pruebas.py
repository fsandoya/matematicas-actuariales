"""Comprueba por una segunda vía los resultados del capítulo 1. Aquí la probabilidad de fallecimiento se lee del archivo publicado
con el módulo csv; los equivalentes ciertos y las primas máximas y mínimas salen de resolver numéricamente la ecuación que
los define, sin invertir la utilidad ni usar las fórmulas cerradas; las probabilidades binomiales, de su recurrencia; las
de Poisson, de sumar sus términos; las medias y las varianzas, de la distribución completa; la aversión al riesgo, de
derivar numéricamente; las pérdidas uniformes, de integrar numéricamente; la mejor retención, de probar dólar a dólar; la
correlación del valle, de la distribución del número de cosechas perdidas, y el fondo de 25 valles, de convolucionar 25
veces la de uno. Los ejemplos, los problemas y los ejercicios se repiten además con los datos impresos. No usa utilidad.py
ni scipy.stats."""
import csv
import math

import numpy as np
from scipy import integrate, optimize

from cap01_numeros import N
from mortalidad import RAIZ

num = N.__getitem__
vistas = set()


def decimales(clave):
    texto = N.V[clave].replace("{,}", "")
    return len(texto.split(".")[1]) if "." in texto else 0


def igual(clave, valor, tol=None):
    """Compara con el número impreso; sin tolerancia solo se admite su redondeo."""
    tol = tol or 0.5 * 10 ** -decimales(clave) + 1e-9
    assert abs(num(clave) - valor) <= tol, (clave, num(clave), valor)
    vistas.add(clave)
    print(f"{clave:18s} libro {num(clave):>16}   segunda vía {valor:.6f}")


def impresa(clave, valor):
    """Una cuenta hecha con los datos impresos debe dar, redondeada, el resultado impreso."""
    assert abs(num(clave) - valor) <= 0.5 * 10 ** -decimales(clave) + 1e-9, ("con los datos impresos", clave, num(clave), valor)
    vistas.add(clave)


def cientifica(clave, valor):
    """Para los números impresos en notación científica: la mantisa y el exponente deben coincidir."""
    m, e = f"{valor:.2e}".split("e")
    assert N.V[clave] == m + r"\times 10^{" + str(int(e)) + "}", (clave, N.V[clave], valor)
    vistas.add(clave)
    print(f"{clave:18s} libro {N.V[clave]:>16}   segunda vía {valor:.6e}")


def cuadro(nombre):
    """Celdas de un cuadro generado para el libro."""
    limpia = lambda c: c.replace("$", "").replace("{,}", "").strip()
    return [[limpia(c) for c in r.strip().removesuffix("\\\\").split("&")] for r in open(RAIZ / f"numeros/{nombre}.tex", encoding="utf-8").read().strip().split("\n")]


def celda(texto, valor, tol=None):
    dec = len(texto.split(".")[1]) if "." in texto else 0
    assert abs(float(texto) - valor) <= (tol or 0.5 * 10 ** -dec + 1e-9), (texto, valor)


# ---------------------------------------------------------------- piezas
def biseccion(g, a, b, pasos=200):
    ga = g(a)
    assert ga * g(b) < 0
    for _ in range(pasos):
        m = (a + b) / 2
        gm = g(m)
        if ga * gm <= 0:
            b = m
        else:
            a, ga = m, gm
    return (a + b) / 2


def ec(u, w, perdidas, probs, prima=0.0):
    """Riqueza segura con la misma utilidad esperada: se resuelve la ecuación, sin invertir la utilidad."""
    assert abs(math.fsum(probs) - 1) < 1e-12
    eu = math.fsum(p * u(w - prima - z) for z, p in zip(perdidas, probs))
    return optimize.brentq(lambda x: u(x) - eu, w - prima - max(perdidas), w - prima - min(perdidas), xtol=1e-9)


def gmax(u, w, perdidas, probs):
    """Prima máxima: la que deja igual de satisfecho con seguro que sin él."""
    eu = math.fsum(p * u(w - z) for z, p in zip(perdidas, probs))
    return optimize.brentq(lambda g: u(w - g) - eu, 0.0, max(perdidas), xtol=1e-9)


def gmin(u, w, perdidas, probs):
    """Prima mínima de quien carga con el riesgo de otro."""
    return optimize.brentq(lambda g: math.fsum(p * u(w + g - z) for z, p in zip(perdidas, probs)) - u(w), 0.0, max(perdidas), xtol=1e-9)


def desv(valores, probs):
    media = math.fsum(p * v for v, p in zip(valores, probs))
    return math.sqrt(math.fsum(p * (v - media) ** 2 for v, p in zip(valores, probs)))


def aversion(u, w, paso=100.0):
    """Coeficiente de aversión absoluta al riesgo, con derivadas numéricas."""
    return -((u(w + paso) - 2 * u(w) + u(w - paso)) / paso**2) / ((u(w + paso) - u(w - paso)) / (2 * paso))


def binomial(n, q):
    """Probabilidades de 0, 1, ..., n siniestros, por recurrencia."""
    p = np.empty(n + 1)
    p[0] = math.exp(n * math.log1p(-q))
    razon = q / (1 - q)
    for k in range(n):
        p[k + 1] = p[k] * (n - k) / (k + 1) * razon
    assert abs(float(p.sum()) - 1) < 1e-9
    return p


def reparto(p, c, w):
    """Lo que toca a cada socio cuando el número de pérdidas de importe c tiene las probabilidades p y se reparte a partes iguales."""
    n = len(p) - 1
    valores = c * np.arange(n + 1) / n
    media = float((p * valores).sum())
    dt = math.sqrt(float((p * (valores - media) ** 2).sum()))
    cierto = math.exp(float((p * np.log(w - valores)).sum()))
    return dict(media=media, dt=dt, ec=cierto, rec=w - cierto - media, acum=np.cumsum(p), valores=valores)


def fondo(n, q, c, w, nivel=0.99):
    F = reparto(binomial(n, q), c, w)
    k = int(np.argmax(F["acum"] >= nivel))              # menor número de siniestros que no se supera con esa probabilidad
    assert F["acum"][k] >= nivel and (k == 0 or F["acum"][k - 1] < nivel)
    return F | dict(esp=n * q, k=k, aporte=c * k / n)


uexp = lambda g: (lambda x: -math.exp(-g * x))          # utilidad exponencial
cuadrado = lambda x: x * x

# ---------------------------------------------------------------- el caso
with open(RAIZ / "datos/iess2020_activos.csv", encoding="utf-8", newline="") as archivo:
    TABLA = {int(r["x"]): r for r in csv.DictReader(archivo)}
Q40 = float(TABLA[40]["qx_h"])
C, W = 80_000, 100_000
PERD, PROB = [0, C], [1 - Q40, Q40]
igual("q40", Q40)
igual("fallecimientos", 100_000 * (1 - float(TABLA[41]["lx_h"]) / float(TABLA[40]["lx_h"])))        # con los vivos de la tabla
igual("pe", math.fsum(p * z for z, p in zip(PERD, PROB)))
PE = num("pe")
for clave, dato in (("rec-pct", 10), ("fijos", 20), ("var-pct", 15), ("util-pct", 5)):
    igual(clave, dato)
impresa("riesgo", PE * (1 + num("rec-pct") / 100)); impresa("riesgo-fijos", num("riesgo") + num("fijos"))
impresa("divisor", 1 - num("var-pct") / 100 - num("util-pct") / 100); impresa("G", num("riesgo-fijos") / num("divisor"))
G = num("G")
# la prima bruta paga la pérdida esperada, su recargo, los gastos fijos y los porcentajes que se calculan sobre ella misma
igual("G", optimize.brentq(lambda g: g - (PE * 1.10 + 20 + 0.15 * g + 0.05 * g), 0, 10_000))
impresa("G-sobre", 100 * (G / PE - 1))

# ---------------------------------------------------------------- 1.2 la utilidad esperada
AW, AC, AP = 100_000, 60_000, 0.25
APER, APRO = [0, AC], [1 - AP, AP]
igual("ag-media", AW - math.fsum(p * z for z, p in zip(APER, APRO))); igual("ag-pe", math.fsum(p * z for z, p in zip(APER, APRO)))
igual("ag-u-alto", math.log(AW)); igual("ag-u-bajo", math.log(AW - AC)); igual("ag-u-media", math.log(num("ag-media")))
impresa("ag-u-esp", 0.75 * num("ag-u-alto") + 0.25 * num("ag-u-bajo")); igual("ag-u-esp", 0.75 * math.log(AW) + 0.25 * math.log(AW - AC), tol=1e-4)
assert num("ag-u-esp") < num("ag-u-media")                                                    # Jensen
igual("ag-ec", ec(math.log, AW, APER, APRO)); impresa("ag-ec", 100_000**0.75 * 40_000**0.25)
igual("ag-gmax", gmax(math.log, AW, APER, APRO)); impresa("ag-gmax", AW - num("ag-ec"))
impresa("ag-recargo", num("ag-gmax") - num("ag-pe")); impresa("ag-recargo-pct", 100 * num("ag-recargo") / num("ag-pe"))
igual("ag-dt", desv(APER, APRO))
igual("gmax", gmax(math.log, W, PERD, PROB)); impresa("gmax", W * (1 - 0.2 ** num("q40"))); impresa("gmax-veces", num("gmax") / PE)
assert abs(ec(math.log, W, PERD, PROB) - 100_000 ** (1 - Q40) * 20_000**Q40) < 1e-6
assert G < num("gmax")                                                                        # al trabajador le conviene aceptar
# ejercicios
MONEDA = [0.5, 0.5]
igual("p-ap-ec", ec(math.log, 50_000, [-12_000, 10_000], MONEDA)); igual("p-ap-ec2", ec(math.log, 500_000, [-12_000, 10_000], MONEDA))
impresa("p-ap-ec", math.sqrt(62_000 * 40_000)); impresa("p-ap-ec2", math.sqrt(512_000 * 490_000))
assert num("p-ap-ec") < 50_000 and num("p-ap-ec2") > 500_000 and 0.5 * 12_000 - 0.5 * 10_000 == 1_000
RPER, RPRO = [0, 30_000], [0.9, 0.1]
igual("p-rz-u", math.fsum(p * math.sqrt(40_000 - z) for z, p in zip(RPER, RPRO))); impresa("p-rz-u", 0.9 * 200 + 0.1 * 100)
igual("p-rz-ec", ec(math.sqrt, 40_000, RPER, RPRO)); impresa("p-rz-ec", num("p-rz-u") ** 2)
igual("p-rz-gmax", gmax(math.sqrt, 40_000, RPER, RPRO)); impresa("p-rz-gmax", 40_000 - num("p-rz-ec"))
igual("p-rz-pe", 0.1 * 30_000); impresa("p-rz-rec", num("p-rz-gmax") - num("p-rz-pe"))
igual("p-cx-u", 0.5 * cuadrado(10_000) + 0.5 * cuadrado(4_000)); igual("p-cx-ec", ec(cuadrado, 10_000, [0, 6_000], MONEDA)); impresa("p-cx-ec", math.sqrt(num("p-cx-u")))
igual("p-cx-gmax", gmax(cuadrado, 10_000, [0, 6_000], MONEDA)); impresa("p-cx-gmax", 10_000 - num("p-cx-ec")); igual("p-cx-pe", 0.5 * 6_000)
assert num("p-cx-gmax") < num("p-cx-pe")                                                      # quien busca el riesgo no paga ni la prima pura
# con una utilidad lineal, la prima máxima es la pérdida esperada; y U y aU + b dan el mismo equivalente cierto
assert abs(gmax(lambda x: 3 * x + 7, 40_000, RPER, RPRO) - 3_000) < 1e-6
assert abs(ec(lambda x: 5 * math.sqrt(x) - 2, 40_000, RPER, RPRO) - num("p-rz-ec")) < 1e-6

# ---------------------------------------------------------------- 1.3 la aversión al riesgo, medida
GAMMA = 1 / W
igual("gamma-exp", GAMMA)
assert abs(aversion(math.log, W) * W - 1) < 1e-5 and abs(aversion(math.sqrt, W) * 2 * W - 1) < 1e-5 and abs(aversion(uexp(GAMMA), W) / GAMMA - 1) < 1e-5
assert abs(aversion(lambda x: x - x * x / 400_000, 50_000) * 150_000 - 1) < 1e-5              # ejercicio: 1/(200,000 - w)
igual("gmax-raiz", gmax(math.sqrt, W, PERD, PROB)); impresa("gmax-raiz", W - ((1 - Q40) * math.sqrt(W) + Q40 * math.sqrt(W - C)) ** 2)
igual("gmax-exp", gmax(uexp(GAMMA), W, PERD, PROB)); impresa("gmax-exp", math.log(1 - Q40 + Q40 * math.exp(GAMMA * C)) / GAMMA)
assert abs(gmax(uexp(GAMMA), 7 * W, PERD, PROB) - num("gmax-exp")) < 0.005                    # con la exponencial no depende de la riqueza
assert num("gmax-raiz") < num("gmax-exp") < G < num("gmax")                                   # solo la primera familia lo compraría
CPER, CPRO = [0, 5_000], [0.9, 0.1]
igual("co-pe", 0.10 * 5_000); igual("co-var", desv(CPER, CPRO) ** 2); impresa("co-var", 5_000**2 * 0.10 * 0.90); impresa("co-m", W - num("co-pe"))
impresa("co-aprox", 0.5 * num("co-var") / num("co-m")); igual("co-aprox", 0.5 * aversion(math.log, W - 500) * desv(CPER, CPRO) ** 2)
igual("co-gmax", gmax(math.log, W, CPER, CPRO)); impresa("co-gmax", W * (1 - 0.95**0.10)); impresa("co-rec", num("co-gmax") - num("co-pe"))
igual("var-caso", desv(PERD, PROB) ** 2); impresa("var-caso", C**2 * num("q40") * (1 - num("q40"))); igual("dt-caso", desv(PERD, PROB))
impresa("pratt-caso", 0.5 * num("var-caso") / (W - PE)); igual("pratt-caso", 0.5 * aversion(math.log, W - PE) * desv(PERD, PROB) ** 2)
impresa("rec-caso", num("gmax") - PE)
assert num("pratt-caso") < 0.5 * num("rec-caso")                                              # la fórmula se queda muy corta


def recargo_pct(u, fraccion, w=W, q=Q40):
    """Recargo máximo, en porcentaje de la pérdida esperada, cuando se puede perder una fracción del patrimonio."""
    return 100 * (gmax(u, w, [0, fraccion * w], [1 - q, q]) / (q * fraccion * w) - 1)


igual("fig-5", recargo_pct(math.log, 0.05)); igual("fig-80", recargo_pct(math.log, 0.80)); impresa("fig-80", 100 * (num("gmax") / PE - 1))
igual("riq-200", gmax(math.log, 200_000, PERD, PROB)); igual("riq-1000", gmax(math.log, 1_000_000, PERD, PROB))
igual("riq-50000", gmin(math.log, 50_000_000, PERD, PROB)); impresa("riq-50000-cent", 100 * (num("riq-50000") - PE))
assert abs(gmax(math.log, 50_000_000, PERD, PROB) - num("riq-50000")) < 0.005                 # lo que pide por cargar con él y lo que pagaría por librarse
# ejercicios
igual("p-pr-exacta", gmax(math.log, 40_000, [0, 2_000], [0.95, 0.05])); impresa("p-pr-exacta", 40_000 * (1 - 0.95**0.05))
igual("p-pr-pe", 0.05 * 2_000); igual("p-pr-var", desv([0, 2_000], [0.95, 0.05]) ** 2); impresa("p-pr-aprox", 100 + 0.5 * num("p-pr-var") / 39_900)
igual("p-pr-aprox", 100 + 0.5 * aversion(math.log, 39_900) * desv([0, 2_000], [0.95, 0.05]) ** 2)
KPER, KPRO = [0, 10_000], [0.95, 0.05]
igual("p-ca-var", desv(KPER, KPRO) ** 2); cientifica("p-ca-gamma", 2 * (600 - 500) / num("p-ca-var"))
cientifica("p-ca-gamma-exp", biseccion(lambda g: gmax(uexp(g), 0.0, KPER, KPRO) - 600, 1e-6, 1e-3))
igual("p-ca-w", biseccion(lambda w: gmax(math.log, w, KPER, KPRO) - 600, 10_001, 1e7))
igual("p-riq-150", gmax(math.log, 150_000, PERD, PROB)); impresa("p-riq-150", 150_000 * (1 - (70_000 / 150_000) ** num("q40")))
igual("p-riq-limite", biseccion(lambda w: gmax(math.log, w, PERD, PROB) - G, 100_000, 1_000_000))
assert num("p-riq-150") < G

# ---------------------------------------------------------------- 1.4 el reparto de riesgos
p2 = binomial(2, AP)
igual("dos-p0", p2[0]); igual("dos-p1", p2[1]); igual("dos-p2", p2[2])
D2 = reparto(p2, AC, AW)
assert abs(D2["media"] - num("ag-pe")) < 1e-9                                                 # la pérdida esperada no cambia
igual("dos-dt", D2["dt"]); impresa("dos-dt", num("ag-dt") / math.sqrt(2))
igual("dos-ec", D2["ec"]); impresa("dos-ec", 100_000 ** num("dos-p0") * 70_000 ** num("dos-p1") * 40_000 ** num("dos-p2")); impresa("dos-gana", num("dos-ec") - num("ag-ec"))
FONDOS = {n: fondo(n, Q40, C, W) for n in (10, 100, 1_000, 5_000, 10_000, 50_000, 100_000)}
for fila, n in zip(cuadro("cap01_fondo"), (10, 100, 1_000, 10_000, 100_000)):
    F = FONDOS[n]
    assert abs(F["media"] - C * Q40) < 1e-7 and abs(F["dt"] - desv(PERD, PROB) / math.sqrt(n)) < 1e-7      # el teorema del reparto
    for texto, valor in zip(fila, (n, F["esp"], F["dt"], F["rec"], F["aporte"], F["aporte"] / PE)):
        celda(texto, valor)
assert len(cuadro("cap01_fondo")) == 5
igual("f-100-recmax", 100 * FONDOS[100]["rec"]); igual("f-100-veces", FONDOS[100]["aporte"] / PE)
F = FONDOS[10_000]
igual("f-10000-esp", F["esp"]); igual("f-10000-k", F["k"]); igual("f-10000-aporte", F["aporte"]); impresa("f-10000-aporte", C * num("f-10000-k") / 10_000)
impresa("f-10000-veces", num("f-10000-aporte") / PE)
igual("f-G-falla", 100 * (1 - F["acum"][math.floor(10_000 * G / C)]))                           # las primas pagan 27 fallecimientos


def dt_media(n, corr):
    """Desviación estándar de la media de n riesgos de varianza 1 con la misma correlación, con la matriz de covarianzas."""
    S = np.full((n, n), float(corr))
    np.fill_diagonal(S, 1.0)
    pesos = np.full(n, 1 / n)
    return math.sqrt(float(pesos @ S @ pesos))


igual("corr-ej", 0.04); impresa("corr-piso", 100 * math.sqrt(num("corr-ej")))
assert num("corr-piso") / 100 < dt_media(2_000, 0.04) < num("corr-piso") / 100 + 0.002         # se acerca al piso y no lo cruza
# ejercicios
pd = binomial(2, 0.1)
assert np.allclose(pd, [0.81, 0.18, 0.01])
vd = [0, 15_000, 30_000]
igual("p-d2-raiz", math.sqrt(25_000)); igual("p-d2-u", math.fsum(p * math.sqrt(40_000 - v) for v, p in zip(vd, pd)))
impresa("p-d2-u", 0.81 * 200 + 0.18 * num("p-d2-raiz") + 0.01 * 100)
igual("p-d2-ec", ec(math.sqrt, 40_000, vd, [float(p) for p in pd])); impresa("p-d2-ec", num("p-d2-u") ** 2); impresa("p-d2-gana", num("p-d2-ec") - num("p-rz-ec"))
FO = fondo(500, 0.01, 18_000, W)
igual("p-fo-pe", FO["media"]); igual("p-fo-dt1", desv([0, 18_000], [0.99, 0.01])); igual("p-fo-dt", FO["dt"]); impresa("p-fo-dt", 18_000 * math.sqrt(0.01 * 0.99 / 500))
igual("p-fo-cubre", (500 * 250) // 18_000); igual("p-fo-falla", 100 * (1 - FO["acum"][int(num("p-fo-cubre"))]))
igual("p-fo-k", FO["k"]); igual("p-fo-aporte", FO["aporte"]); impresa("p-fo-aporte", 18_000 * num("p-fo-k") / 500); impresa("p-fo-veces", num("p-fo-aporte") / num("p-fo-pe"))
igual("p-co-pct", 100 * dt_media(1_000, 0.02)); impresa("p-co-pct", 100 * math.sqrt(0.02 + 0.98 / 1_000))
impresa("p-co-n", 1 / (0.02 + 0.98 / 1_000)); impresa("p-co-millon", 100 * math.sqrt(0.02 + 0.98 / 1_000_000)); impresa("p-co-piso", 100 * math.sqrt(0.02))
assert abs(dt_media(int(num("p-co-n")), 0.0) - dt_media(1_000, 0.02)) < 0.001                  # 48 riesgos independientes reparten igual

# ---------------------------------------------------------------- 1.5 la prima
impresa("b-rec", num("riesgo") - PE); impresa("b-var", 0.15 * G); impresa("b-util", 0.05 * G)
assert abs(PE + num("b-rec") + 20 + num("b-var") + num("b-util") - G) < 0.011                 # las cinco piezas suman la prima
impresa("b-pe-pct", 100 * PE / G); impresa("b-rec-pct", 100 * num("b-rec") / G); impresa("b-fijos-pct", 100 * 20 / G)
impresa("co-riesgo", num("co-pe") * 1.10); impresa("co-G", (num("co-riesgo") + num("fijos")) / num("divisor")); impresa("co-falta", num("co-G") - num("co-gmax"))
igual("co-G", optimize.brentq(lambda g: g - (500 * 1.10 + 20 + 0.20 * g), 0, 10_000))
assert num("co-G") > num("co-gmax")                                                            # la reparación no se asegura
impresa("r5-0-gana", num("gmax") - G)
# con la prima mínima, quien carga con el riesgo queda igual de satisfecho; y nunca baja de la prima pura
assert gmin(math.log, 50_000_000, PERD, PROB) > C * Q40 and gmin(math.sqrt, 5_000_000, PERD, PROB) > C * Q40
# ejercicios
impresa("p-br-riesgo", 300 * 1.08); impresa("p-br-G", (num("p-br-riesgo") + 25) / 0.78); impresa("p-br-sin", 100 * 300 / num("p-br-G"))
igual("p-br-G", optimize.brentq(lambda g: g - (300 * 1.08 + 25 + 0.18 * g + 0.04 * g), 0, 5_000))
igual("p-zo-precio", 1.35 * 0.2 * 3_000)
assert abs(1.35 * 45_000 / 75 - num("p-zo-precio")) < 1e-9
igual("p-zo-a", gmax(math.log, 60_000, [0, 3_000], [0.8, 0.2])); impresa("p-zo-a", 60_000 * (1 - 0.95**0.2))
igual("p-zo-b", gmax(math.log, 60_000, [0, 45_000], [74 / 75, 1 / 75])); impresa("p-zo-b", 60_000 * (1 - 0.25 ** (1 / 75)))
assert num("p-zo-a") < num("p-zo-precio") < num("p-zo-b")
GA = 1e-6
igual("p-mi-caso", gmin(uexp(GA), 0.0, PERD, PROB)); impresa("p-mi-caso", 1e6 * math.log(1 - num("q40") + num("q40") * math.exp(0.08)))
assert abs(gmin(uexp(GA), 3e6, PERD, PROB) - num("p-mi-caso")) < 0.005                        # no depende del capital
igual("p-mi-m", 0.999 + 0.001 * math.exp(2)); impresa("p-mi-grande", 1e6 * math.log(num("p-mi-m")))
igual("p-mi-grande", gmin(uexp(GA), 0.0, [0, 2_000_000], [0.999, 0.001])); igual("p-mi-grande-pe", 0.001 * 2_000_000)
impresa("p-mi-veces", num("p-mi-grande") / num("p-mi-grande-pe"))

# ---------------------------------------------------------------- 1.6 el seguro en cifras
# los datos de las fuentes, copiados aquí por segunda vez; primas y PIB en millones de dólares
ECUADOR = dict(primas=2_368.1, vida=756.2, no_vida=1_611.9, crece=5.7, pib=130_121, habitantes=18.1)
REGION = dict(primas=218_345, vida=91_024, no_vida=127_321, penetracion=3.10, densidad=343.4, brecha=334)
MUNDO = dict(primas=8_479, eeuu=44.4)                                                          # miles de millones de dólares
igual("ec-primas", ECUADOR["vida"] + ECUADOR["no_vida"]); igual("ec-crec", ECUADOR["crece"]); igual("ec-pib", ECUADOR["pib"]); igual("ec-pob", ECUADOR["habitantes"])
igual("ec-vida-pct", 100 * ECUADOR["vida"] / ECUADOR["primas"])
impresa("ec-pen", 100 * num("ec-primas") / num("ec-pib")); impresa("ec-den", num("ec-primas") / num("ec-pob"))
igual("al-primas", REGION["vida"] + REGION["no_vida"]); igual("al-vida-pct", 100 * REGION["vida"] / REGION["primas"])
igual("al-pen", REGION["penetracion"]); igual("al-den", REGION["densidad"]); igual("al-brecha", REGION["brecha"])
igual("mundo-primas", MUNDO["primas"]); igual("eeuu-pct", MUNDO["eeuu"])
# lo que el recuadro dice con palabras
assert 100 * num("al-primas") / (1_000 * num("mundo-primas")) < 3                             # menos del 3 % de las primas del mundo
assert 0.5 < num("ec-pen") / num("al-pen") < 0.65 and num("ec-den") / num("al-den") < 0.5     # algo más de la mitad; menos de la mitad
assert 1.45 < 1_000 * num("al-brecha") / num("al-primas") < 1.6                               # una vez y media su mercado
# ejercicio
igual("p-me-pen", 100 * 2_700 / 90_000); igual("p-me-den", 2_700 / 12); igual("p-me-vida", 100 * 1_000 / 2_700)
igual("p-me-anios", biseccion(lambda n: 2_700 * 1.07**n / (90_000 * 1.04**n) - 0.04, 0, 60))

# ---------------------------------------------------------------- 1.7 ejercicio con la hoja
F = FONDOS[50_000]
igual("p-xl-esp", F["esp"]); igual("p-xl-dt", F["dt"]); igual("p-xl-rec", F["rec"]); igual("p-xl-k", F["k"]); igual("p-xl-aporte", F["aporte"]); igual("p-xl-veces", F["aporte"] / PE)

# ---------------------------------------------------------------- 1.8 problemas resueltos
# R1.1 pérdida uniforme y utilidad raíz cuadrada
RW = 20_000
integral = lambda g, a, b: integrate.quad(g, a, b, epsabs=1e-11, epsrel=1e-13, limit=400)[0]
u_a = integral(lambda z: math.sqrt(RW - z) / RW, 0, RW)
igual("r1-pe", integral(lambda z: z / RW, 0, RW)); igual("r1-raiz", math.sqrt(RW)); igual("r1-u", u_a); impresa("r1-u", 2 / 3 * num("r1-raiz"))
igual("r1-ec", u_a**2); impresa("r1-ec", 4 / 9 * RW); igual("r1-gmax", RW - u_a**2); impresa("r1-gmax", 5 / 9 * RW)
impresa("r1-rec", num("r1-gmax") - num("r1-pe")); impresa("r1-rec-pct", 100 * num("r1-rec") / num("r1-pe"))
assert abs(RW - num("r1-gmax") - num("r1-ec")) < 0.011 and abs(math.sqrt(num("r1-ec")) - num("r1-u")) < 1e-4           # la comprobación del problema
u_b = integral(lambda z: math.sqrt(RW - z) / (RW / 2), 0, RW / 2)
igual("r1b-factor", u_b / math.sqrt(RW)); impresa("r1b-factor", 4 / 3 * (1 - 2**-1.5)); igual("r1b-u", u_b, tol=1e-4); impresa("r1b-u", num("r1b-factor") * math.sqrt(RW))
impresa("r1b-coef", num("r1b-factor") ** 2); impresa("r1b-ec", num("r1b-coef") * RW); igual("r1b-ec", u_b**2)
impresa("r1b-gmax", RW - num("r1b-ec")); igual("r1b-pe", integral(lambda z: z / (RW / 2), 0, RW / 2))
impresa("r1b-rec", num("r1b-gmax") - num("r1b-pe")); impresa("r1b-rec-pct", 100 * num("r1b-rec") / num("r1b-pe")); impresa("r1-veces", num("r1-rec") / num("r1b-rec"))
igual("r1b-var", integral(lambda z: (z - RW / 4) ** 2 / (RW / 2), 0, RW / 2)); impresa("r1b-var", 10_000**2 / 12); igual("r1b-m", RW - RW / 4)
impresa("r1b-pratt", 0.5 * num("r1b-var") / (2 * num("r1b-m"))); igual("r1b-pratt", 0.5 * aversion(math.sqrt, 15_000) * num("r1b-var"))
assert abs(num("r1b-pratt") / num("r1b-rec") - 1) < 0.03                                       # cerca del exacto
# R1.2 la utilidad exponencial y la probabilidad de la pérdida
EG, EC_ = 0.0001, 10_000
igual("r2-e", math.e)
for fila, q in zip(cuadro("cap01_exp"), (0.1, 0.5, 0.9)):
    s = f"r2-{round(10 * q)}"
    g = gmax(uexp(EG), 0.0, [0, EC_], [1 - q, q])
    igual(s + "-pe", q * EC_); igual(s + "-var", desv([0, EC_], [1 - q, q]) ** 2); igual(s + "-m", 1 - q + q * math.e)
    igual(s + "-gmax", g); impresa(s + "-rec", num(s + "-gmax") - num(s + "-pe")); impresa(s + "-pratt", 0.5 * EG * num(s + "-var"))
    assert num(s + "-pe") < num(s + "-gmax") < EC_
    for texto, valor in zip(fila, (q, q * EC_, g, g - q * EC_, 0.5 * EG * EC_**2 * q * (1 - q))):
        celda(texto, valor)
impresa("r2-1-gmax", EC_ * math.log(num("r2-1-m")))
assert num("r2-1-var") == num("r2-9-var") and num("r2-1-rec") > num("r2-9-rec") and num("r2-5-rec") > num("r2-1-rec")
assert abs(EC_ * math.log(1 - 0 + 0 * math.e)) < 1e-12 and abs(EC_ * math.log(math.e) - EC_) < 1e-9
# R1.3 el fondo de los taxistas
TN, TC, TQ, TA, TW = 200, 15_000, 0.02, 400, 30_000
T = fondo(TN, TQ, TC, TW)
igual("r3-unidad", TC / TN); igual("r3-esp", TN * TQ); igual("r3-pe", T["media"]); impresa("r3-pe", num("r3-unidad") * num("r3-esp"))
igual("r3-dt1", desv([0, TC], [1 - TQ, TQ])); igual("r3-dt", T["dt"]); impresa("r3-dt", num("r3-dt1") / math.sqrt(TN))
impresa("r3-fondo", TN * TA); igual("r3-cubre", (TN * TA) // TC)
igual("r3-acum", 100 * T["acum"][int(num("r3-cubre"))]); impresa("r3-falla", 100 - num("r3-acum")); igual("r3-falla", 100 * (1 - T["acum"][5]), tol=0.051)
igual("r3-k", T["k"]); igual("r3-k-acum", 100 * T["acum"][T["k"]]); igual("r3-k1-acum", 100 * T["acum"][T["k"] - 1]); impresa("r3-corto", 100 - num("r3-k-acum"))
assert T["k"] - 1 == 8 and num("r3-k1-acum") < 99 <= num("r3-k-acum")
impresa("r3-aporte", num("r3-unidad") * num("r3-k")); impresa("r3-veces", num("r3-aporte") / num("r3-pe"))
igual("r3-gmax", gmax(math.log, TW, [0, TC], [1 - TQ, TQ])); impresa("r3-gmax", TW * (1 - 0.5**0.02))
igual("r3-rec-parte", T["rec"]); impresa("r3-rec-cent", 100 * num("r3-rec-parte")); impresa("r3-parte-ec", num("r3-pe") + num("r3-rec-parte"))
impresa("r3-gana", num("r3-gmax") - num("r3-parte-ec"))
assert num("r3-aporte") > num("r3-gmax") > TA and num("r3-veces") > 2
poisson = lambda k, m: math.fsum(math.exp(-m) * m**j / math.factorial(j) for j in range(k + 1))
igual("r3-pois-5", 100 * poisson(5, 4)); igual("r3-pois-9", 100 * poisson(9, 4))
# R1.4 tres riesgos con la misma pérdida esperada
impresa("r4-G", (500 * 1.10 + num("fijos")) / num("divisor"))
ZONA = (("A", 1_000, 0.5), ("B", 5_000, 0.1), ("C", 80_000, 0.00625))
for fila, (nombre, c, p) in zip(cuadro("cap01_zona"), ZONA):
    assert abs(c * p - 500) < 1e-9
    g, s = gmax(math.log, W, [0, c], [1 - p, p]), f"r4-{nombre}"
    igual(s + "-gmax", g); impresa(s + "-gmax", W * (1 - (1 - c / W) ** p)); igual(s + "-dt", desv([0, c], [1 - p, p])); impresa(s + "-rec", num(s + "-gmax") - 500)
    assert fila[0] == nombre and fila[5] == ("Sí" if g > num("r4-G") else "No")
    for texto, valor in zip(fila[1:5], (c, p, desv([0, c], [1 - p, p]), g)):
        celda(texto, valor)
assert [f[5] for f in cuadro("cap01_zona")] == ["No", "No", "Sí"]
impresa("r4-C-sobra", num("r4-C-gmax") - num("r4-G"))
for nombre, c, p in (ZONA[0], ZONA[2]):
    igual(f"r4-{nombre}-var", desv([0, c], [1 - p, p]) ** 2); impresa(f"r4-{nombre}-pratt", 0.5 * num(f"r4-{nombre}-var") / num("co-m"))
assert num("r4-A-pratt") == num("r4-A-rec") and num("r4-C-pratt") < 0.5 * num("r4-C-rec") and 1.95 < num("r4-C-gmax") / 500 < 2.05
# R1.5 cuánto asegurar
RHO = G / C
igual("r5-tasa", RHO); impresa("r5-dif", num("r5-tasa") - num("q40")); impresa("r5-uno", 1 - num("r5-tasa")); impresa("r5-A", W - G)
impresa("r5-h", num("r5-A") * num("r5-dif") / (num("r5-tasa") * num("r5-uno")))


def ec_retencion(h, rho=RHO):
    """Equivalente cierto de quien se queda con h de la pérdida y asegura el resto a rho por dólar."""
    queda = W - rho * (C - h)
    return math.exp((1 - Q40) * math.log(queda) + Q40 * math.log(queda - h))


igual("r5-h", max(range(C + 1), key=ec_retencion))                                             # la mejor retención, probando dólar a dólar
assert max(range(0, C + 1, 10), key=lambda h: ec_retencion(h, Q40)) == 0                       # con la prima pura se asegura todo
RET = ((0, "r5-0"), (20_000, "r5-20000"), (int(num("r5-h")), "r5-opt"), (60_000, "r5-60000"), (C, "r5-80000"))
for fila, (h, s) in zip(cuadro("cap01_retencion"), RET):
    igual(s + "-prima", RHO * (C - h)); igual(s + "-ec", ec_retencion(h)); impresa(s + "-gana", num(s + "-ec") - num("r5-80000-ec"))
    for texto, valor, tol in zip(fila, (h, C - h, RHO * (C - h), ec_retencion(h), ec_retencion(h) - ec_retencion(C)), (None, None, None, None, 0.011)):
        celda(texto, valor, tol)
assert len(cuadro("cap01_retencion")) == 5
impresa("r5-80000-ec", W - num("gmax")); impresa("r5-cubre", C - num("r5-h")); impresa("r5-cubre-pct", 100 * num("r5-cubre") / C)
impresa("r5-mejora", num("r5-opt-ec") - num("r5-0-ec")); impresa("r5-mejora", num("r5-opt-gana") - num("r5-0-gana"))
assert num("r5-opt-ec") > max(num("r5-20000-ec"), num("r5-60000-ec"), num("r5-0-ec"))
# R1.6 cien agricultores del mismo valle
P_GEN, P_LOC, VN = 0.10, 1 / 6, 100
local = binomial(VN, P_LOC)
valle = (1 - P_GEN) * local                                                                    # número de cosechas perdidas en el valle
valle[VN] += P_GEN
k = np.arange(VN + 1)
assert abs(float((valle * k).sum()) / VN - AP) < 1e-12                                         # cada finca pierde uno de cada cuatro años
igual("r6-ambas", float((valle * k * (k - 1)).sum()) / (VN * (VN - 1))); impresa("r6-ambas", 0.10 + 0.90 * (1 / 6) ** 2)
impresa("r6-cov", num("r6-ambas") - 0.25**2); igual("r6-var", 0.25 * 0.75)
assert abs(num("r6-cov") / num("r6-var") - 1 / 3) < 1e-9
V1, VI = reparto(valle, AC, AW), reparto(binomial(VN, AP), AC, AW)
igual("r6-dt", V1["dt"]); impresa("r6-dt", num("r6-factor") * num("ag-dt")); igual("r6-factor", V1["dt"] / desv(APER, APRO)); impresa("r6-factor", math.sqrt(1 / 3 + 2 / 3 / 100))
assert abs(V1["dt"] - desv(APER, APRO) * dt_media(VN, 1 / 3)) < 1e-6                           # la fórmula de los riesgos que van juntos
igual("r6-dt-indep", VI["dt"]); impresa("r6-dt-indep", num("ag-dt") / 10); impresa("r6-piso", 100 * math.sqrt(1 / 3))
igual("r6-ec-local", reparto(local, AC, AW)["ec"]); igual("r6-ec", V1["ec"]); impresa("r6-ec", 40_000**0.10 * num("r6-ec-local") ** 0.90)
impresa("r6-gana", num("r6-ec") - num("ag-ec")); igual("r6-ec-indep", VI["ec"]); impresa("r6-gana-indep", num("r6-ec-indep") - num("ag-ec"))
total = np.array([1.0])                                                                        # 25 valles independientes
for _ in range(25):
    total = np.convolve(total, valle)
V25 = reparto(total, AC, AW)
assert len(total) == 25 * VN + 1 and abs(V25["media"] - num("ag-pe")) < 1e-6
igual("r6-dt25", V25["dt"]); impresa("r6-factor25", num("r6-factor") / 5); impresa("r6-dt25", num("r6-factor25") * num("ag-dt"))
igual("r6-ec25", V25["ec"]); impresa("r6-gana25", num("r6-ec25") - num("ag-ec")); impresa("r6-tope", num("ag-media") - num("ag-ec"))
assert num("ag-ec") < num("r6-ec") < num("r6-ec25") < num("r6-ec-indep") < num("ag-media")     # el orden de la comprobación

# ---------------------------------------------------------------- 1.9 problemas propuestos
u_log = integral(math.log, 5_000, RW) / 15_000
igual("p-un-u", u_log); igual("p-un-ec", math.exp(u_log)); impresa("p-un-gmax", RW - num("p-un-ec")); igual("p-un-pe", integral(lambda z: z / 15_000, 0, 15_000))
impresa("p-un-rec-pct", 100 * (num("p-un-gmax") / num("p-un-pe") - 1))
primitiva = lambda x: x * math.log(x) - x
assert abs((primitiva(20_000) - primitiva(5_000)) / 15_000 - u_log) < 1e-9
igual("p-sp-ec", math.exp(math.fsum(math.log(2**j) / 2**j for j in range(1, 200))))
igual("p-sp-tope", math.fsum(min(2**j, 2**20) / 2**j for j in range(1, 200)))
igual("p-sp-ec-tope", math.exp(math.fsum(math.log(min(2**j, 2**20)) / 2**j for j in range(1, 200))))
assert abs(math.fsum(j / 2**j for j in range(1, 200)) - 2) < 1e-12
DW, DPER, DPRO = 60_000, [0, 2_000, 30_000], [0.80, 0.15, 0.05]
igual("p-de-pe", math.fsum(p * z for z, p in zip(DPER, DPRO))); igual("p-de-sin", ec(math.log, DW, DPER, DPRO)); impresa("p-de-sin", 60_000**0.80 * 58_000**0.15 * 30_000**0.05)
impresa("p-de-prima", 1.35 * num("p-de-pe")); impresa("p-de-todo", DW - num("p-de-prima"))
igual("p-de-pe-ded", math.fsum(p * max(z - 2_000, 0) for z, p in zip(DPER, DPRO))); impresa("p-de-pe-ded", 0.05 * 28_000); impresa("p-de-prima-ded", 1.35 * num("p-de-pe-ded"))
impresa("p-de-queda", DW - num("p-de-prima-ded")); impresa("p-de-queda2", num("p-de-queda") - 2_000)
igual("p-de-ded", ec(math.log, DW, [min(z, 2_000) for z in DPER], DPRO, prima=num("p-de-prima-ded"))); impresa("p-de-ded", num("p-de-queda") ** 0.80 * num("p-de-queda2") ** 0.20)
impresa("p-de-gana", num("p-de-ded") - num("p-de-sin"))
assert num("p-de-ded") > num("p-de-sin") > num("p-de-todo")                                    # conviene el deducible; asegurarlo todo es lo peor
F = FONDOS[5_000]
igual("p-cd-esp", F["esp"]); igual("p-cd-dt", F["dt"]); igual("p-cd-rec", F["rec"]); igual("p-cd-k", F["k"]); igual("p-cd-aporte", F["aporte"]); impresa("p-cd-aporte", C * num("p-cd-k") / 5_000)
igual("p-cd-veces", F["aporte"] / PE)
# la sierra del último ejercicio: el aporte baja mientras no cambia el número de fallecimientos que hay que poder pagar, y salta cuando cambia
aportes = [fondo(n, Q40, C, W)["aporte"] for n in range(2_000, 2_600, 50)]
assert any(b < a for a, b in zip(aportes, aportes[1:])) and any(b > a for a, b in zip(aportes, aportes[1:]))

faltan = sorted(set(N.V) - vistas)
print(len(vistas), "de", len(N.V), "comprobadas. Sin segunda vía:", ", ".join(faltan) or "ninguna")

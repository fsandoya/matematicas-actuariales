"""Fabrica los datos sintéticos del capítulo 13: una cartera de vehículos, un triángulo de pagos y ocho flotas.

Todo es ficticio. Los datos nacen de modelos sencillos con parámetros conocidos, que el capítulo no usa: los estima,
como haría una aseguradora con sus propios datos. Así se puede comparar al final cada estimación con la verdad.

1. Cartera de vehículos: 20,000 pólizas. Cada conductor tiene su propia frecuencia de siniestros (la de la cartera por un
   factor gamma de media 1); el número de siniestros de cada año es de Poisson y la cuantía de cada siniestro es lognormal.
2. Triángulo de responsabilidad civil: seis años de ocurrencia; el costo final de cada año es la prima por la
   siniestralidad esperada, con un desvío al azar, y se paga en seis años según un patrón fijo, con otro desvío en cada pago.
3. Flotas: ocho flotas de 100 vehículos y cinco años. Cada flota tiene su propia frecuencia, que no cambia de un año a otro.

Los archivos de datos/ son la referencia: los programas del capítulo los leen y no vuelven a sortear nada.
"""
import csv
import math

import numpy as np

from mortalidad import DATOS

SEMILLA = 2027
# Cartera de vehículos
POLIZAS, FRECUENCIA, FORMA, MEDIANA, SIGMA = 20_000, 0.15, 1.5, 1_000.0, 1.0
# Triángulo de responsabilidad civil, en miles de dólares
AÑOS = list(range(2021, 2027))
PRIMAS = [3_700, 4_100, 4_500, 4_900, 5_400, 5_900]
SINIESTRALIDAD, PATRON, DESVIO_AÑO, DESVIO_PAGO = 0.65, [0.18, 0.27, 0.23, 0.15, 0.10, 0.07], 0.06, 0.10
# Flotas: frecuencia de cada una en relación con la de la cartera
RELATIVA, VEHICULOS, AÑOS_FLOTA = [0.60, 0.75, 0.90, 1.00, 1.05, 1.20, 1.40, 1.70], 100, list(range(2022, 2027))


def cartera():
    """Siniestros de cada póliza en 2025 y 2026 y cuantía, en dólares enteros, de cada siniestro de 2026."""
    g = np.random.default_rng(SEMILLA)
    propia = FRECUENCIA * g.gamma(FORMA, 1 / FORMA, POLIZAS)            # frecuencia de cada conductor
    n26 = g.poisson(propia)
    cuantias = np.round(np.exp(math.log(MEDIANA) + SIGMA * g.standard_normal(int(n26.sum()))))
    n25 = g.poisson(propia)
    return n25, n26, cuantias.astype(int)


def triangulo():
    """Pagos de cada año de ocurrencia en cada año de desarrollo, en miles: los ya hechos y los que vendrán."""
    g = np.random.default_rng(SEMILLA)
    final = np.array(PRIMAS) * SINIESTRALIDAD * np.exp(DESVIO_AÑO * g.standard_normal(6) - DESVIO_AÑO**2 / 2)
    pagos = final[:, None] * np.array(PATRON)[None, :] * np.exp(DESVIO_PAGO * g.standard_normal((6, 6)) - DESVIO_PAGO**2 / 2)
    return np.round(pagos).astype(int)


def flotas():
    """Número de siniestros y costo por vehículo, en dólares enteros, de cada flota y año."""
    g = np.random.default_rng(SEMILLA)
    rel = np.array(RELATIVA)
    n = g.poisson(FRECUENCIA * rel[:, None] * VEHICULOS, (len(rel), len(AÑOS_FLOTA)))
    costo = np.array([[np.exp(math.log(MEDIANA) + SIGMA * g.standard_normal(k)).sum() for k in fila] for fila in n])
    return n, np.round(costo / VEHICULOS).astype(int)


def costo_verdadero():
    """Costo esperado por vehículo y año de cada flota, según los parámetros con que se fabricaron los datos."""
    return [r * FRECUENCIA * MEDIANA * math.exp(SIGMA**2 / 2) for r in RELATIVA]


def escribir():
    def guardar(nombre, cabecera, filas_):
        with open(DATOS / nombre, "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(cabecera); w.writerows(filas_)

    n25, n26, cuantias = cartera()
    guardar("vehiculos_polizas.csv", ["poliza", "siniestros_2025", "siniestros_2026"], [[i, a, b] for i, (a, b) in enumerate(zip(n25, n26), 1)])
    duenos = np.repeat(np.arange(1, POLIZAS + 1), n26)                  # póliza de cada siniestro de 2026
    guardar("vehiculos_siniestros.csv", ["siniestro", "poliza", "cuantia"], [[i, p, c] for i, (p, c) in enumerate(zip(duenos, cuantias), 1)])
    pagos = triangulo()
    guardar("triangulo_rc.csv", ["ocurrencia", "prima", "desarrollo", "pago", "conocido"],
            [[a, PRIMAS[i], j + 1, pagos[i, j], "si" if i + j <= 5 else "no"] for i, a in enumerate(AÑOS) for j in range(6)])
    n, costo = flotas()
    verdad = costo_verdadero()
    guardar("flotas.csv", ["flota", "año", "vehiculos", "siniestros", "costo_por_vehiculo", "costo_esperado_verdadero"],
            [[i + 1, a, VEHICULOS, n[i, t], costo[i, t], f"{verdad[i]:.2f}"] for i in range(len(RELATIVA)) for t, a in enumerate(AÑOS_FLOTA)])


# ------------------------------------------------------------------ lectura de los archivos publicados
def _leer(nombre):
    with open(DATOS / nombre, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def leer_cartera():
    """Siniestros de cada póliza en 2025 y en 2026, y cuantías de los siniestros de 2026, como vectores."""
    p, s = _leer("vehiculos_polizas.csv"), _leer("vehiculos_siniestros.csv")
    return (np.array([int(r["siniestros_2025"]) for r in p]), np.array([int(r["siniestros_2026"]) for r in p]),
            np.array([float(r["cuantia"]) for r in s]))


def leer_triangulo():
    """Años, primas y pagos de cada año de desarrollo (matriz completa); conocido[i, j] dice si el pago ya se hizo."""
    filas_ = _leer("triangulo_rc.csv")
    años = sorted({int(r["ocurrencia"]) for r in filas_})
    primas = np.array([next(float(r["prima"]) for r in filas_ if int(r["ocurrencia"]) == a) for a in años])
    pagos, conocido = np.zeros((len(años), 6)), np.zeros((len(años), 6), dtype=bool)
    for r in filas_:
        i, j = años.index(int(r["ocurrencia"])), int(r["desarrollo"]) - 1
        pagos[i, j], conocido[i, j] = float(r["pago"]), r["conocido"] == "si"
    return años, primas, pagos, conocido


def leer_flotas():
    """Años, costo por vehículo de cada flota y año, número de siniestros y costo esperado verdadero de cada flota."""
    filas_ = _leer("flotas.csv")
    años = sorted({int(r["año"]) for r in filas_})
    k = max(int(r["flota"]) for r in filas_)
    costo, n, verdad = np.zeros((k, len(años))), np.zeros((k, len(años)), dtype=int), np.zeros(k)
    for r in filas_:
        i, t = int(r["flota"]) - 1, años.index(int(r["año"]))
        costo[i, t], n[i, t], verdad[i] = float(r["costo_por_vehiculo"]), int(r["siniestros"]), float(r["costo_esperado_verdadero"])
    return años, costo, n, verdad


if __name__ == "__main__":
    escribir()
    n25, n26, cuantias = leer_cartera()
    _, _, pagos, conocido = leer_triangulo()
    _, costo, _, _ = leer_flotas()
    print(len(n26), "pólizas;", n26.sum(), "siniestros en 2026 por", f"${cuantias.sum():,.0f};", n25.sum(), "siniestros en 2025;",
          f"pagos conocidos del triángulo: {pagos[conocido].sum():,.0f} miles;", f"costo medio de las flotas: ${costo.mean():,.1f}")

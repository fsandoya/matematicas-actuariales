"""Interés aleatorio y simulación (capítulo 10): duración, rendimientos lognormales, escenarios y carteras."""
import numpy as np

SEMILLA = 2027                                         # con la misma semilla salen siempre los mismos escenarios


# ------------------------------------------------------------------ pagos esperados, valor y duración
def pagos_renta(tabla, x, pago=1.0, diferida=0):
    """Pagos esperados de una renta vitalicia anticipada: el del año k es pago × probabilidad de seguir con vida."""
    return np.array([pago * tabla.tpx(k, x) if k >= diferida else 0.0 for k in range(tabla.omega - x)])


def pagos_seguro(tabla, x, capital=1.0, n=None):
    """Pagos esperados de un seguro de fallecimiento: el del año k + 1 es capital × probabilidad de fallecer en ese año."""
    n = tabla.omega - x if n is None else n
    return np.array([0.0] + [capital * tabla.tpx(k, x) * tabla.q(x + k) for k in range(n)])


def valor(pagos, i):
    """Valor presente de unos pagos esperados; pagos[t] se paga dentro de t años."""
    return float((pagos * (1 + i) ** -np.arange(len(pagos))).sum())


def duracion(pagos, i):
    """Plazo medio de los pagos, cada uno ponderado por su valor presente."""
    t = np.arange(len(pagos))
    return float((t * pagos * (1 + i) ** -t).sum()) / valor(pagos, i)


# ------------------------------------------------------------------ rendimientos lognormales
def media_fuerza(rendimiento, sigma):
    """Media de la fuerza del interés de un año para que el rendimiento esperado sea el indicado."""
    return float(np.log(1 + rendimiento) - sigma**2 / 2)


def tasa_equivalente(media, sigma):
    """Tasa fija que descuenta igual que el promedio de los escenarios."""
    return float(np.exp(media - sigma**2 / 2) - 1)


def varianza_suma(n, sigma, phi=0.0):
    """Varianza de la suma de las fuerzas de n años cuando cada una recuerda una parte phi de la anterior."""
    return sigma**2 * sum(((1 - phi**r) / (1 - phi)) ** 2 for r in range(1, n + 1))


# ------------------------------------------------------------------ escenarios
def normales(escenarios, años, semilla=SEMILLA):
    """Tabla de números normales estándar: una fila por escenario y una columna por año."""
    return np.random.default_rng(semilla).standard_normal((escenarios, años))


def fuerzas(z, media, sigma, phi=0.0):
    """Fuerza del interés de cada año: media + phi × (desvío del año anterior) + sigma × normal."""
    d, desvio = np.empty_like(z), np.zeros(len(z))
    for k in range(z.shape[1]):
        desvio = phi * desvio + sigma * z[:, k]
        d[:, k] = media + desvio
    return d


def descuentos(d):
    """Valor actual de $1 pagadero dentro de k = 0, 1, 2... años, en cada escenario."""
    return np.hstack([np.ones((len(d), 1)), np.exp(-np.cumsum(d, axis=1))])


def retiro(d, fondo, pago):
    """Saldo al empezar cada año y número de retiros completos, por escenario."""
    saldo = np.empty((len(d), d.shape[1] + 1))
    saldo[:, 0] = fondo
    for k in range(d.shape[1]):                 # se retira y el resto rinde un año
        saldo[:, k + 1] = np.maximum(saldo[:, k] - pago, 0) * np.exp(d[:, k])
    return saldo, (saldo >= pago).sum(axis=1)


def supervivientes(tabla, x, personas, escenarios, semilla=SEMILLA + 1):
    """Personas con vida al empezar cada año, sorteadas año por año con una binomial."""
    rng = np.random.default_rng(semilla)
    vivos = np.empty((escenarios, tabla.omega - x), dtype=np.int64)
    vivos[:, 0] = personas
    for k in range(tabla.omega - x - 1):
        vivos[:, k + 1] = rng.binomial(vivos[:, k], 1 - tabla.q(x + k))
    return vivos


def percentil_con_error(muestra, p):
    """Percentil p (en %) y el intervalo del 95 % que dan los valores ordenados."""
    m, orden = len(muestra), np.sort(muestra)
    radio = 1.96 * np.sqrt(m * p / 100 * (1 - p / 100))
    bajo, alto = int(np.floor(m * p / 100 - radio)), int(np.ceil(m * p / 100 + radio))
    return float(np.percentile(muestra, p)), float(orden[bajo - 1]), float(orden[min(alto, m) - 1])

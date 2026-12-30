"""Seguros generales (capítulo 13): frecuencia, severidad, costo total de una cartera, reservas de siniestros y credibilidad."""
import math

import numpy as np
from scipy.special import gammaln
from scipy.stats import norm

SEMILLA = 2027                                         # la misma de todo el libro


# ------------------------------------------------------------------ frecuencia
def poisson(k, frecuencia):
    """Probabilidad de k siniestros cuando el número es de Poisson."""
    return math.exp(-frecuencia) * frecuencia**k / math.factorial(k)


def binomial_negativa(k, frecuencia, r):
    """Probabilidad de k siniestros con media «frecuencia» y varianza frecuencia + frecuencia²/r."""
    return math.exp(gammaln(r + k) - gammaln(r) - gammaln(k + 1) + r * math.log(r / (r + frecuencia)) + k * math.log(frecuencia / (r + frecuencia)))


def forma_por_momentos(media, varianza):
    """Parámetro r de la binomial negativa que reproduce la media y la varianza observadas."""
    return media**2 / (varianza - media)


def reparto(ley, clases, total):
    """Pólizas esperadas con 0, 1, ..., clases − 1 siniestros y, en la última clase, con «clases» o más."""
    p = [ley(k) for k in range(clases)]
    return total * np.array(p + [1 - sum(p)])


def distancia(observados, esperados):
    """Estadístico ji cuadrado: suma de (observado − esperado)² / esperado."""
    o, e = np.asarray(observados, float), np.asarray(esperados, float)
    return float(((o - e) ** 2 / e).sum())


# ------------------------------------------------------------------ severidad: ley lognormal, dada por su mediana y sigma
def logn_media(mediana, sigma):
    return mediana * math.exp(sigma**2 / 2)


def logn_dt(mediana, sigma):
    return logn_media(mediana, sigma) * math.sqrt(math.exp(sigma**2) - 1)


def logn_supera(h, mediana, sigma):
    """Probabilidad de que la cuantía supere h."""
    return float(norm.sf(math.log(h / mediana) / sigma))


def logn_limitada(h, mediana, sigma):
    """Costo medio de un siniestro cuando se paga como máximo h: E[min(H, h)]."""
    z = math.log(h / mediana) / sigma
    return logn_media(mediana, sigma) * float(norm.cdf(z - sigma)) + h * float(norm.sf(z))


def logn_limitada2(h, mediana, sigma):
    """Segundo momento de la cuantía limitada: E[min(H, h)²]."""
    z = math.log(h / mediana) / sigma
    return mediana**2 * math.exp(2 * sigma**2) * float(norm.cdf(z - 2 * sigma)) + h**2 * float(norm.sf(z))


def limitada(cuantias, h):
    """Lo mismo con los datos: promedio de min(cuantía, h)."""
    return float(np.minimum(cuantias, h).mean())


# ------------------------------------------------------------------ costo total de una cartera
def momentos_total(media_n, var_n, media_h, var_h):
    """Media y varianza del costo total: suma de un número aleatorio de cuantías independientes."""
    return media_n * media_h, media_n * var_h + var_n * media_h**2


def inversa_poisson(u, media):
    """Menor k con P(número ≤ k) ≥ u: convierte un número sorteado entre 0 y 1 en un número de siniestros."""
    k, p = 0, math.exp(-media)
    acumulada = p
    while acumulada < u:
        k += 1
        p *= media / k
        acumulada += p
    return k


def simular_flota(media_n, mediana, sigma, escenarios, columnas=40, semilla=SEMILLA):
    """Costo total de una cartera pequeña, escenario por escenario, con los números que también lleva la hoja de Excel.

    Devuelve los números sorteados entre 0 y 1 (uno por escenario), las normales (una fila por escenario), el número de
    siniestros de cada escenario y la cuantía de cada siniestro (0 en las columnas que no se usan).
    """
    g = np.random.default_rng(semilla)
    u, z = g.random(escenarios), g.standard_normal((escenarios, columnas))
    n = np.array([inversa_poisson(x, media_n) for x in u])
    assert n.max() <= columnas
    cuantias = mediana * np.exp(sigma * z) * (np.arange(1, columnas + 1)[None, :] <= n[:, None])
    return u, z, n, cuantias


def simular_cartera(media_n, mediana, sigma, escenarios, semilla, tope=None, comun=0.0):
    """Costo total de una cartera grande en cada escenario; con «tope», cada siniestro se paga solo hasta esa cantidad.

    Si «comun» es mayor que cero, la frecuencia de cada año se multiplica por un factor al azar de media 1 y esa
    desviación estándar (gamma), igual para todas las pólizas.
    """
    g = np.random.default_rng(semilla)
    factor = g.gamma(1 / comun**2, comun**2, escenarios) if comun else np.ones(escenarios)
    n = g.poisson(media_n * factor)
    total = np.empty(escenarios)
    for j, k in enumerate(n):
        h = mediana * np.exp(sigma * g.standard_normal(k))
        total[j] = (np.minimum(h, tope) if tope else h).sum()
    return n, total


# ------------------------------------------------------------------ reservas de siniestros
def factores_desarrollo(acum, conocido):
    """Factores de desarrollo: pagos acumulados al año j + 1 entre los del año j, con los años que tienen los dos datos."""
    k = acum.shape[1]
    return np.array([acum[conocido[:, j + 1], j + 1].sum() / acum[conocido[:, j + 1], j].sum() for j in range(k - 1)])


def factores_acumulados(fd):
    """Factor que lleva los pagos acumulados de cada año de desarrollo hasta el final; el del último año es 1."""
    return np.append(np.cumprod(fd[::-1])[::-1], 1.0)


def chain_ladder(acum, conocido):
    """Último dato de cada año de ocurrencia, factor hasta el final, costo final estimado y reserva."""
    fa = factores_acumulados(factores_desarrollo(acum, conocido))
    ultimo = conocido.sum(axis=1) - 1                  # último año de desarrollo conocido de cada año de ocurrencia
    pagado = acum[np.arange(len(acum)), ultimo]
    return pagado, fa[ultimo], pagado * fa[ultimo], pagado * (fa[ultimo] - 1)


def bornhuetter_ferguson(costo_esperado, fa):
    """Reserva: la parte del costo esperado de antemano que, según el patrón de pagos, falta por pagar."""
    return costo_esperado * (1 - 1 / fa)


# ------------------------------------------------------------------ credibilidad
def buhlmann(x):
    """Credibilidad con datos de varios grupos (filas) y años (columnas).

    Devuelve la media de cada grupo, la media general, la varianza dentro de los grupos, la varianza entre grupos
    y el factor de credibilidad de la experiencia de un grupo.
    """
    x = np.asarray(x, float)
    años = x.shape[1]
    medias = x.mean(axis=1)
    dentro = float(x.var(axis=1, ddof=1).mean())
    entre = float(medias.var(ddof=1) - dentro / años)
    return medias, float(medias.mean()), dentro, entre, años / (años + dentro / entre)


def credibilidad_conductor(frecuencia, r, años):
    """Factor de credibilidad de los años de experiencia de un conductor cuando la frecuencia propia es gamma."""
    return años / (años + r / frecuencia)


def siniestros_credibilidad_total(margen, confianza, cv_cuantia=0.0):
    """Siniestros esperados para que el dato observado quede dentro del margen con la confianza pedida.

    Con cv_cuantia = 0 el dato es la frecuencia; con el coeficiente de variación de la cuantía, el costo total.
    """
    return (float(norm.ppf((1 + confianza) / 2)) / margen) ** 2 * (1 + cv_cuantia**2)

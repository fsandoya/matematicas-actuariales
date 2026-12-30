"""Utilidad esperada, aversión al riesgo y reparto de riesgos: las cuentas del capítulo 1.

Una persona tiene una riqueza w y puede sufrir en el año una pérdida Z, que aquí toma unos pocos valores con probabilidades
conocidas. Su función de utilidad U es creciente y, si teme al riesgo, cóncava.
"""
import math

import numpy as np
from scipy.optimize import brentq, minimize_scalar
from scipy.stats import binom


class Utilidad:
    """Función de utilidad de la riqueza, con su inversa y su coeficiente de aversión absoluta al riesgo.

    tipo: "log" (logarítmica), "raiz" (raíz cuadrada), "exp" (exponencial, con el coeficiente gamma) o "lineal".
    """

    def __init__(self, tipo, gamma=None):
        assert tipo in ("log", "raiz", "exp", "lineal") and (tipo != "exp" or gamma > 0)
        self.tipo, self.gamma = tipo, gamma

    def U(self, w):
        if self.tipo == "log":
            return math.log(w)
        if self.tipo == "raiz":
            return math.sqrt(w)
        if self.tipo == "exp":
            return -math.exp(-self.gamma * w)
        return float(w)

    def inversa(self, u):
        """Riqueza cuya utilidad es u."""
        if self.tipo == "log":
            return math.exp(u)
        if self.tipo == "raiz":
            return u**2
        if self.tipo == "exp":
            return -math.log(-u) / self.gamma
        return float(u)

    def aversion(self, w):
        """Coeficiente de aversión absoluta al riesgo, -U''(w)/U'(w)."""
        return {"log": 1 / w, "raiz": 1 / (2 * w), "exp": self.gamma, "lineal": 0.0}[self.tipo]


LOG, RAIZ2 = Utilidad("log"), Utilidad("raiz")


def momentos(perdidas, probs):
    """Media y varianza de una pérdida que toma unos valores con unas probabilidades."""
    assert abs(math.fsum(probs) - 1) < 1e-12
    media = math.fsum(p * z for z, p in zip(perdidas, probs))
    return media, math.fsum(p * (z - media) ** 2 for z, p in zip(perdidas, probs))


def utilidad_esperada(ut, w, perdidas, probs, prima=0.0):
    """Utilidad esperada de quien paga una prima y soporta la pérdida."""
    return math.fsum(p * ut.U(w - prima - z) for z, p in zip(perdidas, probs))


def equivalente_cierto(ut, w, perdidas, probs, prima=0.0):
    """Riqueza segura que da la misma utilidad que la riqueza incierta w - prima - Z."""
    return ut.inversa(utilidad_esperada(ut, w, perdidas, probs, prima))


def prima_maxima(ut, w, perdidas, probs):
    """Prima con la que asegurarlo todo y no asegurarse dan la misma utilidad esperada."""
    return w - equivalente_cierto(ut, w, perdidas, probs)


def recargo_aproximado(ut, w, perdidas, probs):
    """Aproximación de Pratt al recargo máximo: media aversión, medida en la riqueza esperada, por la varianza."""
    media, varianza = momentos(perdidas, probs)
    return 0.5 * ut.aversion(w - media) * varianza


def prima_minima(ut, capital, perdidas, probs):
    """Prima mínima de quien acepta la pérdida: la que deja su utilidad esperada como estaba."""
    media, varianza = momentos(perdidas, probs)
    f = lambda g: math.fsum(p * ut.U(capital + g - z) for z, p in zip(perdidas, probs)) - ut.U(capital)
    return brentq(f, media, max(perdidas), xtol=1e-12, rtol=1e-15)


# ------------------------------------------------------------------ el reparto entre N personas
def parte(N, q, C):
    """Valores y probabilidades de la parte que toca a cada uno cuando N personas se reparten a partes iguales
    pérdidas independientes de importe C y probabilidad q."""
    k = np.arange(N + 1)
    return C * k / N, binom.pmf(k, N, q)


def equivalente_cierto_parte(ut, w, N, q, C):
    """Equivalente cierto de un socio del fondo, que paga su parte de las pérdidas de todos."""
    valores, probs = parte(N, q, C)
    u = np.log(w - valores) if ut.tipo == "log" else np.sqrt(w - valores) if ut.tipo == "raiz" else -np.exp(-ut.gamma * (w - valores))
    return ut.inversa(float((probs * u).sum()))


def siniestros_cubiertos(N, q, nivel):
    """Menor número de siniestros que no se supera con la probabilidad indicada."""
    return int(binom.ppf(nivel, N, q))


def prob_no_alcanza(N, q, C, aporte):
    """Probabilidad de que las pérdidas del año superen al fondo que forman N aportes iguales."""
    return float(binom.sf(math.floor(N * aporte / C + 1e-9), N, q))


def desviacion_parte(sigma, N, corr=0.0):
    """Desviación estándar de la parte de cada uno cuando la correlación entre dos riesgos cualesquiera es corr."""
    return sigma * math.sqrt(corr + (1 - corr) / N)


# ------------------------------------------------------------------ cuánto asegurar
def equivalente_cierto_retencion(ut, w, C, q, precio, h):
    """Equivalente cierto de quien conserva h de la pérdida C y asegura el resto. El seguro de toda la pérdida
    cuesta 'precio', y el de una parte, en proporción."""
    return equivalente_cierto(ut, w, [0.0, h], [1 - q, q], precio * (C - h) / C)


def retencion_optima(ut, w, C, q, precio):
    """Retención con el mayor equivalente cierto."""
    r = minimize_scalar(lambda h: -equivalente_cierto_retencion(ut, w, C, q, precio, h), bounds=(0, C), method="bounded",
                        options={"xatol": 1e-9})
    return float(r.x)

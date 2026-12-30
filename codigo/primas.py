"""Seguros con primas periódicas: prima pura y bruta, pérdida del asegurador, reservas y prueba de beneficio."""
from dataclasses import dataclass

import numpy as np


@dataclass
class Gastos:
    """Gastos de una póliza. Los porcentajes se aplican a la prima bruta anual."""

    inicial_pct: float = 0.45    # parte de la prima del primer año, además de la de todos los años
    anual_pct: float = 0.05      # parte de cada prima
    inicial: float = 120.0       # al emitir la póliza
    anual: float = 30.0          # al principio de cada año, mientras la póliza siga en vigor
    liquidacion: float = 200.0   # al pagar una prestación por fallecimiento


SIN_GASTOS = Gastos(0.0, 0.0, 0.0, 0.0, 0.0)


class Poliza:
    """Seguro sobre una persona de edad x, con primas al principio de cada año mientras viva.

    fallecimiento[k] se paga al final del año k+1 si la persona fallece en él; vida, al final del plazo si vive.
    pagos es el número de primas anuales; si no se indica, una por cada año del plazo.
    """

    def __init__(self, tabla, x, i, fallecimiento, vida=0.0, pagos=None):
        self.tabla, self.x, self.i, self.v = tabla, x, i, 1 / (1 + i)
        self.b, self.s = np.asarray(fallecimiento, dtype=float), float(vida)
        self.n = len(self.b)
        self.m = self.n if pagos is None else int(pagos)
        self.vivo = np.array([tabla.tpx(k, x) for k in range(self.n + 1)])          # llegar vivo al año k+1
        self.q = np.array([tabla.q(x + k) for k in range(self.n)])
        self.fallece = self.vivo[:-1] * self.q                                       # fallecer en el año k+1
        self.desc = self.v ** np.arange(self.n + 1.0)

    # ------------------------------------------------------------ valores al emitir
    def prestaciones(self, fallecimiento=None):
        """Valor actuarial de lo que paga el seguro."""
        b = self.b if fallecimiento is None else fallecimiento
        return (b * self.desc[1:] * self.fallece).sum() + self.s * self.desc[self.n] * self.vivo[self.n]

    def seguro(self):
        """Valor de $1 pagadero al final del año del fallecimiento, dentro del plazo."""
        return (self.desc[1:] * self.fallece).sum()

    def liquidaciones(self):
        """Valor de $1 de gasto por cada fallecimiento que da derecho a un pago."""
        return (self.desc[1:] * self.fallece * (self.b > 0)).sum()

    def renta(self, veces=1, anios=None):
        """Renta de $1 al año mientras se pagan primas, en varios pagos iguales (regla corta, año por año)."""
        m = self.m if anios is None else anios
        c = (veces - 1) / (2 * veces)
        e = self.desc * self.vivo
        return ((1 - c) * e[:m] + c * e[1:m + 1]).sum() if m < len(e) else ((1 - c) * e[:m]).sum() + c * e[1:].sum()

    def pura(self, veces=1):
        """Prima pura anual por el principio de equivalencia."""
        return self.prestaciones() / self.renta(veces)

    def bruta(self, g, veces=1):
        """Prima bruta anual: su valor iguala el de las prestaciones y los gastos."""
        costo = self.prestaciones() + g.liquidacion * self.liquidaciones() + g.inicial + g.anual * self.renta(1, self.n)
        return costo / ((1 - g.anual_pct) * self.renta(veces) - g.inicial_pct * self.renta(veces, 1))

    def partes(self, g):
        """Reparto de la prima bruta anual: prima pura, comisiones, emisión y mantenimiento, y liquidación."""
        a, G = self.renta(), self.bruta(g)
        return {"pura": self.pura(), "comisiones": g.anual_pct * G + g.inicial_pct * G / a,
                "administracion": (g.inicial + g.anual * self.renta(1, self.n)) / a, "liquidacion": g.liquidacion * self.liquidaciones() / a, "bruta": G}

    # ------------------------------------------------------------ pérdida del asegurador al emitir
    def perdida(self, P, g=SIN_GASTOS):
        """Probabilidades y valores de la pérdida: fallecer en cada año del plazo o llegar vivo al final."""
        k = np.arange(self.n)
        cobradas = np.minimum(k + 1, self.m)                                 # primas pagadas si fallece en el año k+1
        cierta = lambda j: (1 - self.v ** j) / (1 - self.v)                  # valor de j pagos seguros de $1
        en_vigor = lambda j: (1 - self.v ** j) / (1 - self.v)                # años con gasto de mantenimiento
        neta = P * (1 - g.anual_pct)
        L = (self.b + g.liquidacion * (self.b > 0)) * self.desc[1:] - neta * cierta(cobradas) + g.anual * en_vigor(k + 1)
        Ln = self.s * self.desc[self.n] - neta * cierta(self.m) + g.anual * en_vigor(self.n)
        fijo = g.inicial + g.inicial_pct * P
        return np.append(self.fallece, self.vivo[self.n]), np.append(L, Ln) + fijo

    def momentos(self, P, g=SIN_GASTOS):
        """Media y desviación estándar de la pérdida."""
        pr, L = self.perdida(P, g)
        media = (pr * L).sum()
        return media, np.sqrt((pr * L**2).sum() - media**2)

    def con_margen(self, N, z=2.326, g=SIN_GASTOS):
        """Prima con la que una cartera de N pólizas pierde solo con la probabilidad que corresponde a z."""
        from scipy.optimize import brentq

        objetivo = lambda P: self.momentos(P, g)[0] + z * self.momentos(P, g)[1] / np.sqrt(N)
        base = self.bruta(g)
        return brentq(objetivo, base, 50 * base)

    # ------------------------------------------------------------ reservas
    def reservas(self, P=None, g=SIN_GASTOS, G=None):
        """Reserva al final de cada año, de 0 a n, por el método prospectivo y hacia atrás.

        Sin gastos es la reserva de prima pura. Con gastos y la prima bruta G, la reserva de prima bruta.
        """
        P = self.pura() if P is None and G is None else (P if G is None else G)
        V = np.zeros(self.n + 1)
        V[self.n] = self.s
        for k in range(self.n - 1, -1, -1):
            cobra = P * (1 - g.anual_pct) if k < self.m else 0.0
            sale = g.anual + (g.inicial + g.inicial_pct * P if k == 0 else 0.0)
            V[k] = self.v * (self.q[k] * (self.b[k] + g.liquidacion * (self.b[k] > 0)) + (1 - self.q[k]) * V[k + 1]) - cobra + sale
        return V


def vida_entera(tabla, x, i, capital=1.0, pagos=None):
    return Poliza(tabla, x, i, np.full(tabla.omega - x, float(capital)), 0.0, pagos)


def temporal(tabla, x, n, i, capital=1.0, pagos=None):
    return Poliza(tabla, x, i, np.full(n, float(capital)), 0.0, pagos)


def mixto(tabla, x, n, i, capital=1.0, pagos=None):
    return Poliza(tabla, x, i, np.full(n, float(capital)), float(capital), pagos)


def diferido(tabla, x, n, i, capital=1.0, pagos=None):
    """Capital diferido: paga solo si la persona llega viva al final del plazo."""
    return Poliza(tabla, x, i, np.zeros(n), float(capital), pagos)


def prueba_beneficio(pol, G, g, mortalidad=1.0, interes=None, reservas=None, cancela=None):
    """Prueba de beneficio de una póliza con prima bruta anual G.

    mortalidad multiplica las probabilidades de la tabla; interes es la tasa que gana el dinero;
    reservas[k] es la reserva al final del año k; cancela[k], la parte de las pólizas que se cancela al final del año k+1.
    Devuelve un diccionario con una fila por año.
    """
    n = pol.n
    interes = pol.i if interes is None else interes
    V = np.zeros(n + 1) if reservas is None else np.asarray(reservas, dtype=float)
    w = np.zeros(n) if cancela is None else np.asarray(cancela, dtype=float)
    q = np.minimum(mortalidad * pol.q, 1.0)
    prima = np.where(np.arange(n) < pol.m, G, 0.0)
    gastos = prima * g.anual_pct + g.anual
    gastos[0] += g.inicial + g.inicial_pct * G
    fondo = V[:-1] + prima - gastos
    intereses = fondo * interes
    siniestros = q * (pol.b + g.liquidacion * (pol.b > 0))
    sigue = (1 - q) * (1 - w)                                     # sigue en vigor un año después
    final = np.where(np.arange(n) == n - 1, (1 - q) * pol.s, 0.0)  # pago a quienes llegan vivos al final del plazo
    reserva_final = sigue * V[1:]
    reserva_final[-1] = 0.0
    flujo = fondo + intereses - siniestros - final - reserva_final   # por póliza en vigor al principio del año
    vigor = np.concatenate([[1.0], np.cumprod(sigue)])[:-1]          # en vigor al principio de cada año
    return {"vigor": vigor, "prima": prima, "gastos": gastos, "intereses": intereses, "siniestros": siniestros + final,
            "aumento": reserva_final - V[:-1], "flujo": flujo, "firma": vigor * flujo}


def valor_presente(flujos, tasa, adelantado=False):
    """Valor presente de unos importes anuales, al final de cada año o, si se indica, al principio."""
    k = np.arange(len(flujos)) + (0 if adelantado else 1)
    return float((np.asarray(flujos) * (1 + tasa) ** -k.astype(float)).sum())

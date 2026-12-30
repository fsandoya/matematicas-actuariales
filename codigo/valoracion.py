"""Valoración de contratos con hipótesis actuales: mejor estimación, ajuste del riesgo y margen de servicio
contractual de un seguro, y capital de solvencia por choques, con su agregación y el margen por el costo de capital."""
import numpy as np


def flujos(pol, G, g, mortalidad=1.0):
    """Por póliza en vigor al empezar cada año: probabilidad de fallecimiento, prima y gastos (al principio) y siniestros (al final).

    pol es una Poliza de primas.py, G su prima bruta anual y g sus gastos; mortalidad multiplica las probabilidades de la tabla.
    """
    q = np.minimum(mortalidad * pol.q, 1.0)
    prima = np.where(np.arange(pol.n) < pol.m, float(G), 0.0)
    gastos = prima * g.anual_pct + g.anual
    gastos[0] += g.inicial + g.inicial_pct * G
    siniestros = q * (pol.b + g.liquidacion * (pol.b > 0))
    return q, prima, gastos, siniestros


def mejor_estimacion(pol, G, g, mortalidad, i):
    """Por póliza en vigor al final de cada año, de 0 a n: valor de lo que falta por pagar menos el de lo que falta por cobrar."""
    q, prima, gastos, siniestros = flujos(pol, G, g, mortalidad)
    B = np.zeros(pol.n + 1)
    B[pol.n] = pol.s
    for t in range(pol.n - 1, -1, -1):
        B[t] = gastos[t] - prima[t] + (siniestros[t] + (1 - q[t]) * B[t + 1]) / (1 + i)
    return B


class Medicion:
    """Un grupo de contratos iguales medido como pide la NIIF 17, si todo ocurre como se espera.

    Los importes son por póliza emitida y al final de cada año, de 0 a n. mortalidad es la esperada, como parte de la
    tabla; margen, el aumento de mortalidad con que se calcula el ajuste del riesgo; i, la tasa de descuento.
    """

    def __init__(self, pol, G, g, mortalidad, margen, i):
        n = pol.n
        q, prima, gastos, siniestros = flujos(pol, G, g, mortalidad)
        self.vigor = np.concatenate([[1.0], np.cumprod(1 - q)])               # pólizas en vigor al final de cada año
        base = mejor_estimacion(pol, G, g, mortalidad, i)
        self.ME = self.vigor * base
        self.AR = self.vigor * (mejor_estimacion(pol, G, g, mortalidad * (1 + margen), i) - base)
        cumplimiento = self.ME[0] + self.AR[0]
        self.perdida = max(cumplimiento, 0.0)                                 # grupo oneroso: se reconoce al emitir
        self.MSC, self.liberado = np.zeros(n + 1), np.zeros(n + 1)
        self.MSC[0] = max(-cumplimiento, 0.0)
        for k in range(1, n + 1):
            con_intereses = self.MSC[k - 1] * (1 + i)
            self.liberado[k] = con_intereses * self.vigor[k - 1] / self.vigor[k - 1:n].sum()    # unidades de cobertura
            self.MSC[k] = con_intereses - self.liberado[k]
        self.pasivo = self.ME + self.AR + self.MSC
        self.resultado = np.zeros(n + 1)
        self.resultado[0] = -self.perdida
        self.resultado[1:] = (self.pasivo[:-1] + self.vigor[:n] * (prima - gastos)) * (1 + i) - self.vigor[:n] * siniestros - self.pasivo[1:]


def renta_vitalicia(tabla, x, pago, mortalidad, i):
    """Valor, por persona viva al principio de cada año desde la edad x, de una renta anticipada de `pago` al año."""
    años = tabla.omega - x
    a = np.zeros(años + 1)
    for t in range(años - 1, -1, -1):
        a[t] = 1 + (1 - min(mortalidad * tabla.q(x + t), 1.0)) * a[t + 1] / (1 + i)
    return pago * a


def agregar(capitales, correlaciones):
    """Capital conjunto de varios riesgos: la raíz de la suma de los productos, con sus correlaciones."""
    c = np.asarray(capitales, dtype=float)
    return float(np.sqrt(c @ np.asarray(correlaciones, dtype=float) @ c))


def margen_riesgo(capitales, i, costo, factor=1.0, suelo=0.0):
    """Costo de mantener el capital de cada año futuro; capitales[t] es el que hará falta dentro de t años.

    factor y suelo dan menos peso a los capitales lejanos: el del año t se multiplica por el mayor de factor**t y suelo.
    """
    c = np.asarray(capitales, dtype=float)
    t = np.arange(len(c))
    return costo * float((np.maximum(factor ** t, suelo) * c / (1 + i) ** (t + 1)).sum())

"""Valor actuarial de seguros y rentas con una tabla de mortalidad y una tasa de interés anual."""
import numpy as np
from scipy.interpolate import CubicSpline


# --- inicio valor ---
def valor_actuarial(tabla, x, b, i, s=0.0):
    """Media y desviación estándar del valor presente de un seguro de len(b) años.

    Paga b[k] al final del año k+1 si la persona fallece en él.
    Paga s al final del plazo si la persona vive.
    """
    k = np.arange(len(b))
    prob = np.array([tabla.d(x + j) for j in k]) / tabla.l(x)  # fallecimiento en cada año
    prob = np.append(prob, 1 - prob.sum())                     # llegar vivo al final
    z = np.append(b * (1 + i) ** -(k + 1.0), s * (1 + i) ** -float(len(b)))
    media = (z * prob).sum()
    return media, np.sqrt((z**2 * prob).sum() - media**2)
# --- fin valor ---


class Valores:
    """Símbolos actuariales unitarios para una tabla y una tasa de interés."""

    def __init__(self, tabla, i):
        self.tabla, self.i, self.v, self.delta = tabla, i, 1 / (1 + i), np.log(1 + i)

    def _plazo(self, x, n):
        return self.tabla.omega - x if n is None else n

    # ---------------------------------------------------------------- seguros, pago al final del año
    def A(self, x, n=None):
        """Seguro de vida entera o, si se da n, temporal a n años."""
        return valor_actuarial(self.tabla, x, np.ones(self._plazo(x, n)), self.i)[0]

    def E(self, n, x):
        """Capital diferido: 1 dentro de n años si la persona vive."""
        return self.v**n * self.tabla.tpx(n, x)

    def mixto(self, x, n):
        return self.A(x, n) + self.E(n, x)

    def diferido(self, m, x, n=None):
        """Paga si el fallecimiento ocurre después de m años (y antes de m+n, si se da n)."""
        return self.E(m, x) * self.A(x + m, n)

    def IA(self, x, n=None):
        """Creciente: paga k si el fallecimiento ocurre en el año k."""
        return valor_actuarial(self.tabla, x, np.arange(1.0, self._plazo(x, n) + 1), self.i)[0]

    def DA(self, x, n):
        """Decreciente: paga n en el primer año, n-1 en el segundo... 1 en el último."""
        return valor_actuarial(self.tabla, x, np.arange(float(n), 0, -1), self.i)[0]

    # ---------------------------------------------------------------- rentas de 1 al año
    def a(self, x, n=None, m=0):
        """Renta anticipada: un pago al principio de cada año mientras la persona viva."""
        return sum(self.E(k, x) for k in range(m, m + self._plazo(x + m, n)))

    def af(self, x, n=None, m=0, veces=12, g=0.0):
        """Renta de 1 al año en varios pagos iguales, con la regla corta aplicada año por año.

        Empieza dentro de m años y dura n (o mientras viva). Los pagos suben g cada año.
        """
        c = (veces - 1) / (2 * veces)
        return sum((1 + g) ** (k - m) * ((1 - c) * self.E(k, x) + c * self.E(k + 1, x)) for k in range(m, m + self._plazo(x + m, n)))

    def cierta(self, n, veces=1):
        """Renta de n años que se paga viva o no la persona."""
        c = (veces - 1) / (2 * veces)
        return (1 - self.v**n) * (1 / (1 - self.v) - c)

    def woolhouse(self, x, veces=12):
        """Renta vitalicia de 1 al año en varios pagos, con los tres términos de Woolhouse."""
        mu = -0.5 * np.log((1 - self.tabla.q(x - 1)) * (1 - self.tabla.q(x)))
        return self.a(x) - (veces - 1) / (2 * veces) - (veces**2 - 1) / (12 * veces**2) * (self.delta + mu)

    def uniforme(self, x, veces=12):
        """Lo mismo con fallecimientos uniformes en cada año de edad."""
        i, d = self.i, 1 - self.v
        im, dm = veces * ((1 + i) ** (1 / veces) - 1), veces * (1 - self.v ** (1 / veces))
        return i * d / (im * dm) * self.a(x) - (i - im) / (im * dm)


def renta_trazador(tabla, x, i, m=12):
    """Renta vitalicia de $1 al año en m pagos, con un trazador cúbico en l(x)."""
    edades = np.arange(tabla.x0, tabla.omega + 1)
    vivos = CubicSpline(edades, [tabla.l(y) for y in edades])
    t = np.arange(0, tabla.omega - x, 1 / m)                   # momento de cada pago
    return ((1 + i) ** -t * vivos(x + t)).sum() / m / tabla.l(x)

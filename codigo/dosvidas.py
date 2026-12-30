"""Dos vidas: probabilidades, rentas y seguros sobre el estado conjunto y el último superviviente."""
import numpy as np


class Pareja:
    """Dos personas de edades x e y, cada una con su tabla, y una tasa de interés anual.

    Los estados son: "x" e "y", mientras vive cada una; "xy", mientras viven las dos; "u", mientras vive
    alguna; "x|y", cuando (x) ha fallecido e (y) sigue viva; "y|x", lo contrario.
    Las vidas son independientes, salvo por un choque común de fuerza eta que alcanza a las dos a la vez
    y deja intacta la mortalidad de cada una, que es la de su tabla.
    """

    def __init__(self, tx, x, ty, y, i, eta=0.0):
        self.tx, self.x, self.ty, self.y, self.i, self.eta = tx, x, ty, y, i, eta
        self.n = max(tx.omega - x, ty.omega - y)               # años hasta que no queda nadie
        k = np.arange(self.n + 2)
        px = np.array([tx.tpx(int(j), x) for j in k])
        py = np.array([ty.tpx(int(j), y) for j in k])
        pxy = px * py * np.exp(eta * k)
        self.p = {"x": px, "y": py, "xy": pxy, "u": px + py - pxy, "x|y": py - pxy, "y|x": px - pxy}
        self.v = (1 + i) ** -k.astype(float)
        vivo = lambda p: np.where(p[:-1] > 0, p[:-1], 1.0)
        self.q = {"x": 1 - px[1:] / vivo(px), "y": 1 - py[1:] / vivo(py)}     # probabilidad anual de fallecimiento de cada una

    def _fin(self, n, m=0):
        return self.n + 1 if n is None else min(m + n, self.n + 1)

    def prob(self, estado, t):
        """Probabilidad de que el estado dure al menos t años."""
        return self.p[estado][t]

    def e(self, estado):
        """Años enteros que se espera que dure el estado."""
        return self.p[estado][1:].sum()

    def E(self, estado, n):
        """Valor de 1 dentro de n años si el estado dura hasta entonces."""
        return self.v[n] * self.p[estado][n]

    def a(self, estado, n=None, m=0):
        """Renta anticipada de 1 al año mientras dure el estado: empieza dentro de m años y paga n veces como máximo."""
        return (self.v * self.p[estado])[m:self._fin(n, m)].sum()

    def am(self, estado, n=None, m=0, veces=12):
        """La misma renta en varios pagos al año, con la regla corta aplicada año por año."""
        c = (veces - 1) / (2 * veces)
        E, fin = self.v * self.p[estado], self._fin(n, m)
        return ((1 - c) * E[m:fin] + c * E[m + 1:fin + 1]).sum()

    def A(self, estado, n=None):
        """Seguro de 1 al final del año en que termina el estado ("x", "y", "xy" o "u"), dentro de n años."""
        p, fin = self.p[estado], self._fin(n)
        return (self.v[1:fin + 1] * (p[:fin] - p[1:fin + 1])).sum()

    def _primero(self, quien):
        """Probabilidad de que la persona indicada fallezca en cada año y la otra siga viva en ese momento."""
        assert self.eta == 0, "con choque común las dos pueden fallecer a la vez"
        otra = "y" if quien == "x" else "x"
        return self.p["xy"][:-1] * self.q[quien] * (1 - self.q[otra] / 2)   # si fallecen las dos el mismo año, cada orden tiene probabilidad 1/2

    def primero(self, quien, n=None):
        """Probabilidad de que la persona indicada ("x" o "y") fallezca antes que la otra, dentro de n años."""
        return self._primero(quien)[:self._fin(n)].sum()

    def Aprimero(self, quien, n=None):
        """Seguro de 1 al final del año del fallecimiento de la persona indicada, solo si fallece antes que la otra."""
        fin = self._fin(n)
        return (self.v[1:fin + 1] * self._primero(quien)[:fin]).sum()

    def despues(self, t):
        """La misma pareja dentro de t años, si las dos siguen vivas."""
        return Pareja(self.tx, self.x + t, self.ty, self.y + t, self.i, self.eta)

    def viudedad(self, n):
        """Renta de 1 al año para (y) desde el fallecimiento de (x), solo si (x) fallece en los próximos n años."""
        if n > self.n or self.p["xy"][n] == 0:               # no pueden llegar las dos vivas: todo fallecimiento de (x) ocurre antes
            return self.a("x|y")
        return self.a("x|y") - self.E("xy", n) * self.despues(n).a("x|y")

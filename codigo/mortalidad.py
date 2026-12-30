"""Funciones comunes para trabajar con tablas de mortalidad de edades simples."""
import csv
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parent.parent
DATOS = RAIZ / "datos"


def abrir_cepal(nombre):
    """Abre una tabla de la CEPAL de datos/; si falta, dice cómo conseguirla."""
    if not (DATOS / nombre).exists():
        raise SystemExit(f"Falta datos/{nombre}. Las tablas de la CEPAL no se redistribuyen con los programas: "
                         "datos/LEAME.md dice de dónde salen y qué formato debe tener el archivo.")
    return open(DATOS / nombre, encoding="utf-8")


class Tabla:
    """Tabla de mortalidad: se construye desde q_x y se cierra en la última edad."""

    def __init__(self, x0, q, raiz=100_000.0):
        self.x0 = int(x0)
        self.q_ = np.asarray(q, dtype=float)
        self.omega = self.x0 + len(self.q_)          # primera edad sin supervivientes
        self.l_ = raiz * np.concatenate([[1.0], np.cumprod(1 - self.q_)])

    def l(self, x):
        """Supervivientes a la edad x; 0 más allá del final de la tabla."""
        return self.l_[x - self.x0] if x < self.omega else 0.0

    def q(self, x):
        return self.q_[x - self.x0]

    def d(self, x):
        return self.l(x) - self.l(x + 1)

    def tpx(self, t, x):
        return self.l(x + t) / self.l(x)

    def tqx(self, t, x):
        return 1 - self.tpx(t, x)

    def diferida(self, m, n, x):
        """Probabilidad de fallecer entre las edades x+m y x+m+n."""
        return self.tpx(m, x) - self.tpx(m + n, x)

    def e(self, x):
        """Esperanza de vida abreviada."""
        return sum(self.l(y) for y in range(x + 1, self.omega)) / self.l(x)

    def e0(self, x):
        """Esperanza de vida completa con fallecimientos uniformes en cada año."""
        return self.e(x) + 0.5

    def temporal(self, x, n):
        """Años que se espera vivir en los próximos n, con fallecimientos uniformes."""
        return sum((self.l(y) + self.l(y + 1)) / 2 for y in range(x, x + n)) / self.l(x)

    def desviacion(self, x):
        """Desviación estándar de T_x con fallecimientos uniformes en cada año."""
        k = np.arange(self.omega - x)
        prob = np.array([self.d(x + j) for j in k]) / self.l(x)
        media = (prob * (k + 0.5)).sum()
        segundo = (prob * (k**2 + k + 1 / 3)).sum()
        return float(np.sqrt(segundo - media**2))

    def mediana(self, x):
        """Edad a la que sobrevive la mitad de quienes tienen edad x."""
        mitad = self.l(x) / 2
        y = max(z for z in range(x, self.omega) if self.l(z) >= mitad)
        return y + (self.l(y) - mitad) / self.d(y)

    def moda(self, x):
        """Edad con más fallecimientos a partir de x."""
        return max(range(x, self.omega), key=self.d)


def iess2020(sexo):
    """Tabla IESS-2020 de afiliados activos; sexo = 'h' (hombres) o 'm' (mujeres)."""
    with open(DATOS / "iess2020_activos.csv", encoding="utf-8") as f:
        filas = list(csv.DictReader(f))
    return Tabla(filas[0]["x"], [float(r[f"qx_{sexo}"]) for r in filas])


def cepal2010():
    """Tabla abreviada de Ecuador, 2010 (CEPAL): edades y supervivientes por sexo."""
    with abrir_cepal("cepal2010_ecuador.csv") as f:
        filas = list(csv.DictReader(f))
    return {c: np.array([float(r[c]) for r in filas]) for c in ("x", "lx_h", "lx_m")}

"""Varias causas de salida y varios estados: tabla de decrementos múltiples, cadena de estados año por año
y ecuaciones de Kolmogorov en tiempo continuo."""
import numpy as np

# Hipótesis del libro para la invalidez y la rotación (no son tablas publicadas)
SUPERVIVENCIA_INVALIDO = 0.97     # un inválido sobrevive cada año con el 97 % de la probabilidad de la tabla


def tasa_invalidez(x):
    """Tasa independiente anual de invalidez total y permanente a la edad x (hipotética)."""
    return 0.0005 * 1.08 ** (np.asarray(x, dtype=float) - 30)


def tasa_rotacion(x):
    """Tasa independiente anual de renuncia o despido a la edad x (hipotética)."""
    return 0.02 + 0.10 * 0.9 ** (np.asarray(x, dtype=float) - 20)


def dependientes(tasas):
    """De las tasas independientes de un año a las probabilidades de salida por cada causa.

    Supone fuerzas constantes en el año: las fuerzas se suman y cada causa
    recibe del total de salidas una parte proporcional a su fuerza.
    """
    fuerza = {j: -np.log(1 - np.asarray(q, dtype=float)) for j, q in tasas.items()}
    total = sum(fuerza.values())
    sigue = np.exp(-total)                                   # seguir en el grupo
    return {j: f / total * (1 - sigue) for j, f in fuerza.items()}, sigue


def independientes(q):
    """Operación inversa: de las probabilidades de salida a las tasas independientes."""
    total = sum(np.asarray(v, dtype=float) for v in q.values())
    return {j: 1 - (1 - total) ** (np.asarray(v, dtype=float) / total) for j, v in q.items()}


class Decrementos:
    """Tabla de decrementos múltiples entre las edades x0 y x1, desde tasas independientes anuales.

    tasas es un diccionario causa -> función de la edad. A la edad x1 salen todos los que quedan (jubilación).
    """

    def __init__(self, tasas, x0, x1, raiz=100_000.0):
        self.x0, self.x1, self.causas = int(x0), int(x1), tuple(tasas)
        edades = np.arange(self.x0, self.x1)
        self.qi = {j: np.array([float(f(int(x))) for x in edades]) for j, f in tasas.items()}
        self.q_, self.p_ = dependientes(self.qi)
        self.l_ = raiz * np.concatenate([[1.0], np.cumprod(self.p_)])

    def l(self, x):
        """Personas que siguen en el grupo a la edad x."""
        return self.l_[x - self.x0]

    def q(self, j, x):
        """Probabilidad de salir por la causa j entre las edades x y x+1."""
        return self.q_[j][x - self.x0]

    def qt(self, x):
        return 1 - self.p_[x - self.x0]

    def d(self, j, x):
        return self.l(x) * self.q(j, x)

    def tp(self, t, x):
        """Probabilidad de seguir en el grupo t años más."""
        return self.l(x + t) / self.l(x)

    def sale(self, j, x, n=None, m=0):
        """Probabilidad de salir por la causa j entre las edades x+m y x+m+n (hasta el final de la tabla si no se da n)."""
        fin = self.x1 if n is None else x + m + n
        return sum(self.d(j, y) for y in range(x + m, fin)) / self.l(x)

    def renta(self, x, i, n=None, veces=1):
        """Renta anticipada de 1 al año mientras la persona siga en el grupo, n años como máximo (regla corta si hay varios pagos)."""
        n = self.x1 - x if n is None else n
        c = (veces - 1) / (2 * veces)
        e = [(1 + i) ** -k * self.tp(k, x) for k in range(n + 1)]
        return sum((1 - c) * e[k] + c * e[k + 1] for k in range(n))

    def valor(self, x, i, pagos, n=None):
        """Valor actuarial de pagos[j][k], que se paga al final del año k+1 si la salida por la causa j ocurre en él.

        Cada pagos[j] puede ser un número (el mismo todos los años) o una lista con un pago por año.
        """
        n = self.x1 - x if n is None else n
        total = 0.0
        for j, b in pagos.items():
            b = np.full(n, float(b)) if np.isscalar(b) else np.asarray(b, dtype=float)
            total += sum((1 + i) ** -(k + 1) * self.tp(k, x) * self.q(j, x + k) * b[k] for k in range(n))
        return total


class Cadena:
    """Cadena de Markov año por año. matriz(edad) da las probabilidades de paso entre estados en un año."""

    def __init__(self, matriz, x, n):
        self.x, self.n = x, n
        P0 = np.asarray(matriz(x), dtype=float)
        self.P = [np.asarray(matriz(x + k), dtype=float) for k in range(n)]
        assert all(np.allclose(P.sum(axis=1), 1) and (P >= -1e-15).all() for P in self.P)
        self.acum = [np.eye(len(P0))]                       # acum[k][i, j]: de i a j en k años
        for P in self.P:
            self.acum.append(self.acum[-1] @ P)

    def prob(self, i, j, k):
        """Probabilidad de estar en el estado j dentro de k años si hoy se está en el estado i."""
        return self.acum[k][i, j]

    def renta(self, i, j, interes, n=None, m=0, veces=1):
        """Renta anticipada de 1 al año mientras se esté en el estado j, para quien hoy está en i: empieza dentro de m años y paga n veces como máximo."""
        fin = self.n + 1 if n is None else min(m + n, self.n + 1)
        c = (veces - 1) / (2 * veces)
        e = [(1 + interes) ** -k * self.acum[k][i, j] for k in range(self.n + 1)] + [0.0]
        return sum((1 - c) * e[k] + c * e[k + 1] for k in range(m, fin))

    def seguro(self, i, j, h, interes, n=None):
        """Valor de 1 al final del año en que se pasa del estado j al h, para quien hoy está en i."""
        n = self.n if n is None else n
        return sum((1 + interes) ** -(k + 1) * self.acum[k][i, j] * self.P[k][j, h] for k in range(n))


def invalidez_permanente(tabla, x0, x1, con_rotacion=False):
    """Función matriz(edad) del modelo activo (0), inválido (1), fallecido (2) y, si se pide, fuera de la empresa (3).

    Quien queda inválido en un año llega vivo al final de ese año. Desde x1 ya no hay salidas de la actividad por invalidez ni rotación.
    """
    tasas = {"fal": tabla.q, "inv": tasa_invalidez}
    if con_rotacion:
        tasas["rot"] = tasa_rotacion
    dec = Decrementos(tasas, x0, x1)

    def matriz(edad):
        p_tabla = 1 - tabla.q(edad) if edad < tabla.omega else 0.0
        pii = SUPERVIVENCIA_INVALIDO * p_tabla
        if edad < x1:
            qm, qi = dec.q("fal", edad), dec.q("inv", edad)
            qr = dec.q("rot", edad) if con_rotacion else 0.0
        else:
            qm, qi, qr = 1 - p_tabla, 0.0, 0.0
        filas_ = [[1 - qm - qi - qr, qi, qm], [0.0, pii, 1 - pii], [0.0, 0.0, 1.0]]
        if con_rotacion:
            filas_ = [filas_[0] + [qr], filas_[1] + [0.0], filas_[2] + [0.0], [0.0, 0.0, 0.0, 1.0]]
        return filas_

    return matriz, dec


def kolmogorov(intensidades, inicio, años, pasos=12):
    """Probabilidad de cada estado en cada paso; intensidades(t) da la matriz de intensidades en t."""
    h = 1 / pasos
    p = [np.asarray(inicio, dtype=float)]
    for n in range(años * pasos):
        mu = np.asarray(intensidades(n * h), dtype=float)
        entra = p[-1] @ mu                 # llegan desde otros estados
        sale = p[-1] * mu.sum(axis=1)      # se van a otros estados
        p.append(p[-1] + h * (entra - sale))
    return np.array(p)


def exacta(mu, t):
    """Probabilidades de paso al cabo de t años con intensidades constantes: exponencial de la matriz generadora."""
    from scipy.linalg import expm

    mu = np.asarray(mu, dtype=float)
    return expm((mu - np.diag(mu.sum(axis=1))) * t)

"""Estimación, alisado y proyección de la mortalidad (capítulo 3)."""
import csv

import numpy as np

from mortalidad import DATOS, abrir_cepal

ANIOS = list(range(1950, 2011, 10))                      # tablas de la CEPAL disponibles


def fondo():
    """Datos simulados de un fondo de pensiones: edades, años-persona y fallecimientos."""
    with open(DATOS / "fondo_simulado.csv", encoding="utf-8") as f:
        filas = list(csv.DictReader(f))
    return tuple(np.array([float(r[c]) for r in filas]) for c in ("edad", "expuestos", "fallecimientos"))


def cepal(sexo, columna="m"):
    """Edades iniciales de cada grupo y matriz grupo x año de las tablas de la CEPAL, 1950-2010."""
    with abrir_cepal("cepal_ecuador_1950_2010.csv") as f:
        filas = [r for r in csv.DictReader(f) if r["sexo"] == sexo]
    x = sorted({int(r["x"]) for r in filas})
    valor = {(int(r["x"]), int(r["anio"])): float(r[columna]) for r in filas}
    return np.array(x), np.array([[valor[y, a] for a in ANIOS] for y in x])


def kaplan_meier(tiempos, cierre, entrada=None):
    """Tiempos con sucesos, expuestos, sucesos, supervivencia y desviación estándar (Greenwood)."""
    t, c = np.asarray(tiempos, float), np.asarray(cierre, bool)
    a = np.zeros_like(t) if entrada is None else np.asarray(entrada, float)
    S, suma, tabla = 1.0, 0.0, []
    for u in np.unique(t[c]):
        n, d = int(((t >= u) & (a < u)).sum()), int(((t == u) & c).sum())
        S *= 1 - d / n
        suma += d / (n * (n - d)) if n > d else 0.0
        tabla.append((u, n, d, S, S * np.sqrt(suma)))
    return tabla


# --- inicio alisado ---
def alisar(fallecimientos, expuestos, lam, z=2):
    """Whittaker sobre ln(D/E): devuelve la curva y sus parámetros efectivos."""
    W = np.diag(fallecimientos)                             # pesos: número de fallecimientos
    u = np.log(fallecimientos / expuestos)                  # tasas brutas en logaritmos
    K = np.diff(np.eye(len(u)), n=z, axis=0)         # matriz de diferencias
    A = W + lam * K.T @ K
    return np.linalg.solve(A, W @ u), np.trace(np.linalg.solve(A, W))
# --- fin alisado ---


def lee_carter(m):
    """Ajusta ln m = alfa + beta*kappa a una matriz edad x año."""
    alfa = np.log(m).mean(axis=1)                    # perfil medio por edad
    U, s, V = np.linalg.svd(np.log(m) - alfa[:, None], full_matrices=False)
    beta = U[:, 0] / U[:, 0].sum()                   # las betas suman uno
    kappa = s[0] * V[0] * U[:, 0].sum()              # las kappas suman cero
    return alfa, beta, kappa, s[0]**2 / np.sum(s**2)

def proyectar(kappa, h):
    """Cambio esperado de kappa en h pasos y su desviación estándar."""
    pasos = np.diff(kappa)
    deriva, var = pasos.mean(), pasos.var(ddof=1)
    return h * deriva, np.sqrt(h * var + h**2 * var / len(pasos))


def esperanza_abreviada(x, m, desde):
    """Esperanza de vida a una edad de la tabla abreviada, con fallecimientos uniformes en cada grupo."""
    l, total = 1.0, 0.0
    for i in range(list(x).index(desde), len(x)):
        if i == len(x) - 1:
            return total + l / m[i]                        # grupo final, abierto
        n = x[i + 1] - x[i]
        q = n * m[i] / (1 + n * m[i] / 2)
        total, l = total + n * l * (1 - q / 2), l * (1 - q)


def esperanza_generacion(tabla, x, anio, mejora, base=2016):
    """Esperanza completa de quien cumple la edad x en el año dado.

    mejora(y, t) es el factor que multiplica a q_y en el año t; toma el valor 1 en el año base.
    """
    vivos, e = 1.0, 0.0
    for y in range(x, tabla.omega):
        q = tabla.q(y) if y == tabla.omega - 1 else tabla.q(y) * mejora(y, anio + y - x)
        e, vivos = e + vivos * (1 - q / 2), vivos * (1 - q)
    return e


def constante(r, base=2016):
    """Mejora anual r, igual a todas las edades."""
    return lambda y, t: (1 - r) ** (t - base)

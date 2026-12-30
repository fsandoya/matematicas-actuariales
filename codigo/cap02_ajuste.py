"""Ajuste de las leyes de Gompertz y Makeham a la tabla IESS-2020 (capítulo 2)."""
import numpy as np
from scipy.optimize import minimize

from mortalidad import iess2020


def q_ley(p, x):
    """Probabilidad anual con mu_x = A + m*exp(g*(x - 60))."""
    A, m, g = p[0], np.exp(p[1]), np.exp(p[2])
    integral = A + m * np.exp(g * (x - 60)) * (np.exp(g) - 1) / g
    return 1 - np.exp(-integral)

def ajustar(tabla, desde, hasta, makeham=True):
    """Máxima verosimilitud binomial; devuelve A, B, c y la log-verosimilitud."""
    x = np.arange(desde, hasta + 1)
    l = np.array([tabla.l(y) for y in x])     # personas expuestas
    d = np.array([tabla.d(y) for y in x])     # fallecidos

    def menos_logv(p):
        q = q_ley(p if makeham else [0, *p], x)
        if np.any(q <= 0) or np.any(q >= 1):
            return 1e12                       # parámetros imposibles
        return -np.sum(d * np.log(q) + (l - d) * np.log(1 - q))

    inicio = [0.0005, np.log(0.008), np.log(0.1)]
    r = minimize(menos_logv, inicio if makeham else inicio[1:], method="Nelder-Mead",
                 options={"maxiter": 9000, "xatol": 1e-10, "fatol": 1e-8})
    A, m, g = r.x if makeham else (0, *r.x)
    return A, np.exp(m - 60 * np.exp(g)), np.exp(np.exp(g)), -r.fun


if __name__ == "__main__":
    for sexo in "hm":
        t = iess2020(sexo)
        for mk in (False, True):
            A, B, c, lv = ajustar(t, 35, 90, mk)
            print(sexo, "Makeham" if mk else "Gompertz", f"A={A:.6f} B={B:.4e} c={c:.5f} lv={lv:.2f}",
                  "duplica cada", round(np.log(2) / np.log(c), 2))
            q = lambda x: 1 - np.exp(-A - B * c**x * (c - 1) / np.log(c))
            print("   ", [(x, round(q(x) / t.q(x), 3)) for x in (30, 35, 40, 50, 60, 70, 75, 80, 90, 95, 100)])

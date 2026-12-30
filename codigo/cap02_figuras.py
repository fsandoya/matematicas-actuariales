"""Figuras del capítulo 2 en PDF vectorial, legibles en blanco y negro."""
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.optimize import least_squares

from cap02_ajuste import ajustar
from comun import ANCHO, GRIS, GUIONES, NEGRO, eje_log, eje_numeros, preparar_figuras, salvar
from mortalidad import DATOS, cepal2010, iess2020

plt = preparar_figuras()
H, M = iess2020("h"), iess2020("m")

# 1. Fuerza de mortalidad por edad, Ecuador 2010, suavizada con splines
def suavizar(x, l):
    """Spline cúbico de ln(mu) cuya integral en cada grupo reproduce la mortalidad de la tabla.

    La variable del spline es ln(x + 0.5), que da más resolución a los primeros años.
    """
    u = lambda e: np.log(np.asarray(e, dtype=float) + 0.5)
    fuerza = -np.log(l[1:] / l[:-1]) / np.diff(x)
    centros = (x[1:] + x[:-1]) / 2
    nodos, pesos = np.polynomial.legendre.leggauss(12)
    puntos = centros[:, None] + np.diff(x)[:, None] / 2 * nodos
    spline = lambda z: CubicSpline(u(centros), z, bc_type="natural")
    error = lambda z: np.log((np.exp(spline(z)(u(puntos))) * pesos / 2).sum(axis=1) / fuerza)
    r = least_squares(error, np.log(fuerza), xtol=1e-13, ftol=1e-13, gtol=1e-13)
    assert np.abs(r.fun).max() < 1e-6
    return centros, fuerza, lambda e: np.exp(spline(r.x)(u(e)))


if (DATOS / "cepal2010_ecuador.csv").exists():             # tabla de la CEPAL, que no se redistribuye con los programas (datos/LEAME.md)
    t = cepal2010(); x = t["x"]
    fig, ax = plt.subplots(figsize=(ANCHO, 3.1))
    edades = np.concatenate([np.linspace(0, 5, 200), np.linspace(5, 97.5, 600)])
    for col, est, color, marca in (("lx_h", "-", NEGRO, "o"), ("lx_m", GUIONES, GRIS, "s")):
        centros, fuerza, curva = suavizar(x, t[col])
        ax.plot(edades, curva(edades), color=color, ls=est)
        ax.plot(centros, fuerza, marca, ms=3, mfc="white", mec=color, mew=0.8, zorder=3)
    eje_log(ax, [0.0003, 0.001, 0.003, 0.01, 0.03, 0.1, 0.3]); ax.set_ylim(0.0002, 0.5); ax.set_xlim(0, 100)
    ax.set_xlabel("Edad (años)"); ax.set_ylabel("Fuerza de mortalidad\n(por año, escala logarítmica)")
    ax.text(26, 0.0046, "Hombres", ha="center"); ax.text(38, 0.00088, "Mujeres", ha="left")
    salvar(fig, "cap02-fuerza-ecuador")

# 2. l_x y d_x de la tabla IESS-2020
ed = np.arange(15, 106)
fig, (a1, a2) = plt.subplots(1, 2, figsize=(ANCHO, 2.6), gridspec_kw={"wspace": 0.42})
for tab, est, color in ((H, "-", NEGRO), (M, GUIONES, GRIS)):
    a1.plot(ed, [tab.l(y) for y in ed], ls=est, color=color)
    a2.plot(ed, [tab.d(y) for y in ed], ls=est, color=color)
for a in (a1, a2):
    a.set_xlim(15, 105); a.set_xticks([20, 40, 60, 80, 100]); a.set_xlabel("Edad $x$ (años)"); eje_numeros(a.yaxis); a.set_ylim(0)
a1.set_ylabel("Supervivientes, $l_x$"); a2.set_ylabel("Fallecidos en el año, $d_x$")
a1.text(74, 52000, "Hombres", ha="right"); a1.text(87, 71000, "Mujeres", ha="left", fontsize=8.5)
a2.text(74, 2700, "Hombres", ha="right"); a2.text(88, 4150, "Mujeres", ha="right")
a1.set_xlim(15, 108); a2.set_ylim(0, 4500)
salvar(fig, "cap02-lx-dx")

# 3. Edad esperada al fallecer, x + e_x
fig, ax = plt.subplots(figsize=(ANCHO, 2.9))
r = np.arange(15, 101)
ax.plot(r, r, color=GRIS, lw=0.9, ls=":")
for tab, est, color in ((H, "-", NEGRO), (M, GUIONES, GRIS)):
    ax.plot(r, [y + tab.e0(y) for y in r], ls=est, color=color)
ye = 65 + H.e0(65)
ax.annotate("", (65, ye - 0.2), (65, 65.4), arrowprops={"arrowstyle": "<->", "lw": 0.8, "shrinkA": 0, "shrinkB": 0})
ax.text(66, 71.8, "vida que se espera\na un hombre de 65 años", va="center", fontsize=8.5, bbox={"fc": "white", "ec": "none", "pad": 1})
ax.text(30, 77.2, "Hombres", ha="center", va="top"); ax.text(30, 85.4, "Mujeres", ha="center", va="bottom")
ax.text(43, 41.2, "edad actual", rotation=0, ha="left", va="top", fontsize=8.5)
ax.set_xlim(15, 100); ax.set_ylim(30, 103); ax.set_xlabel("Edad actual $x$ (años)"); ax.set_ylabel("Edad esperada al fallecer (años)")
salvar(fig, "cap02-edad-esperada")

# 4. Ajuste de Gompertz y Makeham
fig, ejes = plt.subplots(1, 2, figsize=(ANCHO, 2.9), sharey=True, gridspec_kw={"wspace": 0.1})
for ax, tab, nombre, mk in ((ejes[0], H, "Hombres (Makeham)", True), (ejes[1], M, "Mujeres (Gompertz)", False)):
    A, B, c, _ = ajustar(tab, 35, 90, mk)
    qa = lambda y: 1 - np.exp(-A - B * c**y * (c - 1) / np.log(c))
    y = np.arange(15, 105)
    ax.axvspan(35, 90, color="#e5e5e5", lw=0)
    ax.plot(y[::3], [tab.q(z) for z in y[::3]], "o", ms=3.2, mfc="white", mec=NEGRO, mew=0.8, zorder=3)
    ax.plot(y, qa(y.astype(float)), "-", color=NEGRO, lw=1.4)
    ax.set_title(nombre, fontsize=9); eje_log(ax, [0.0001, 0.001, 0.01, 0.1, 1]); ax.set_ylim(0.00002, 1.5)
    ax.set_xlim(13, 106); ax.set_xticks([20, 40, 60, 80, 100]); ax.set_xlabel("Edad $x$ (años)")
ejes[0].set_ylabel("Probabilidad anual de fallecimiento, $q_x$\n(escala logarítmica)")
ejes[0].annotate("curva ajustada", (68, 0.0175), (66, 0.0011), ha="center", fontsize=8.5, arrowprops={"arrowstyle": "-", "lw": 0.8})
ejes[0].annotate("tabla", (21, 0.00144), (24, 0.012), ha="center", fontsize=8.5, arrowprops={"arrowstyle": "-", "lw": 0.8})
salvar(fig, "cap02-ajuste")

# 5. Personas y empresas
fig, (a1, a2) = plt.subplots(1, 2, figsize=(ANCHO, 2.5), gridspec_kw={"wspace": 0.42})
_, B, c, _ = ajustar(H, 35, 90, False)
y = np.linspace(35, 90, 200); a1.plot(y, B * c**y, color=NEGRO); a1.set_title("Persona", fontsize=9)
u = np.linspace(0, 30, 200); a2.plot(u, 1.6 / (6 + u), color=NEGRO); a2.set_title("Empresa", fontsize=9)
a1.set_xlabel("Edad (años)"); a2.set_xlabel("Años desde la fundación")
a1.set_ylabel("Fuerza de mortalidad (por año)"); a2.set_ylabel("Fuerza de quiebra (por año)")
for a in (a1, a2):
    a.set_ylim(0); eje_numeros(a.yaxis)
a1.set_xlim(35, 90); a2.set_xlim(0, 30)
salvar(fig, "cap02-persona-empresa")

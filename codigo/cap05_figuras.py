"""Figuras del capítulo 5 en PDF vectorial, legibles en blanco y negro."""
import math

import numpy as np

from cap05_numeros import C, G, H, I, M, P0, P2, PEN, V, VM, X, camino, credito, duracion, v, vivo
from comun import ANCHO, CLARO, GRIS, GUIONES, NEGRO, eje_numeros, preparar_figuras, salvar
from seguros import Valores

plt = preparar_figuras()

# 1. Una renta es una suma de capitales diferidos
k = np.arange(M.omega - X)
desc = v ** k.astype(float); sup = np.array([M.tpx(int(j), X) for j in k])
fig, ax = plt.subplots(figsize=(ANCHO, 2.0))
ax.bar(X + k, desc, width=0.78, color=CLARO, lw=0); ax.bar(X + k, desc * sup, width=0.78, color="#4a4a4a", lw=0)
ax.set_xlim(64.3, 105.7); ax.set_ylim(0, 1.03); ax.set_xticks(range(65, 106, 5)); ax.set_xlabel("Edad a la que se hace el pago"); ax.set_ylabel("Valor de cada $1"); ax.grid(axis="x", visible=False)
ax.annotate("no se cobra: la persona ha fallecido", xy=(86.3, 0.37), xytext=(87.3, 0.62), fontsize=8.5, arrowprops=dict(arrowstyle="-", color=GRIS, lw=0.8))
ax.text(72.3, 0.90, "se cobra: valor por el interés y la supervivencia", fontsize=8.5, ha="left")
ax.plot([72.0, 67.1], [0.925, 0.86], color=GRIS, lw=0.8)
eje_numeros(ax.yaxis, "$")
salvar(fig, "cap05-pagos")

# 2. Valor de la renta según la edad, y crédito de mortalidad
fig, (a1, a2) = plt.subplots(1, 2, figsize=(ANCHO, 2.3), gridspec_kw={"wspace": 0.28})
ed = np.arange(40, 101)
for tasa, est, color, lugar in ((0.02, "-", GRIS, (52, 26.0)), (0.04, "-", NEGRO, (50, 19.8)), (0.06, GUIONES, GRIS, (44, 12.6))):
    W = Valores(M, tasa); a1.plot(ed, [W.a(int(x)) for x in ed], ls=est, color=color); a1.text(*lugar, f"{100 * tasa:.0f} %", fontsize=8.5)
a1.set_title("Valor de la renta, mujeres", fontsize=9); a1.set_xlim(40, 100); a1.set_ylim(0, 32); a1.set_xticks([40, 60, 80, 100]); a1.set_ylabel(r"$\ddot{a}_x$"); a1.set_xlabel("Edad (años)")
ed = np.arange(60, 96)
for t, est, color in ((H, "-", NEGRO), (M, GUIONES, GRIS)):
    a2.plot(ed, [credito(t, int(x)) for x in ed], ls=est, color=color)
a2.text(84.5, 15, "Hombres", ha="right", fontsize=8.5); a2.text(88.5, 5.2, "Mujeres", ha="left", fontsize=8.5)
a2.set_title("Crédito de mortalidad", fontsize=9); a2.set_xlim(60, 95); a2.set_ylim(0, 40); a2.set_xlabel("Edad (años)"); a2.set_ylabel("Puntos de interés (%)")
salvar(fig, "cap05-valor-credito")

# 3. Pensión fija y pensión creciente del mismo precio
fig, ejes = plt.subplots(1, 2, figsize=(ANCHO, 2.15), sharey=True, gridspec_kw={"wspace": 0.1})
t = np.linspace(0, 30, 121)
for ax, fija, crece, tit in ((ejes[0], 0 * t + P0, P2 * (1 + G) ** t, "Dólares de cada año"), (ejes[1], P0 * (1 + G) ** -t, 0 * t + P2, "Poder de compra")):
    ax.plot(X + t, fija, color=NEGRO); ax.plot(X + t, crece, color=GRIS, ls=GUIONES); ax.set_title(tit, fontsize=9); ax.set_xlim(65, 95); ax.set_ylim(0, 600); ax.set_xlabel("Edad (años)"); ax.set_xticks([65, 75, 85, 95])
ejes[0].text(93.5, 325, "fija", ha="right", fontsize=8.5); ejes[0].text(84.5, 455, "creciente", ha="right", fontsize=8.5)
ejes[1].text(94, 165, "fija", ha="right", fontsize=8.5); ejes[1].text(94, 315, "creciente", ha="right", fontsize=8.5)
eje_numeros(ejes[0].yaxis, "$"); ejes[0].set_ylabel("Pensión mensual")
salvar(fig, "cap05-poder")

# 4. El riesgo de vivir más: sola y en un fondo
fig, (a1, a2) = plt.subplots(1, 2, figsize=(ANCHO, 2.3), gridspec_kw={"wspace": 0.32})
R = np.linspace(260, 600, 171)
for t_, est, color in ((M, "-", NEGRO), (H, GUIONES, GRIS)):
    y = [100 * vivo(t_, X, duracion(r)) if duracion(r) < 40.9 else 0.0 for r in R]
    a1.plot(R, y, ls=est, color=color)
pm = 100 * vivo(M, X, duracion(PEN["m"])); a1.plot([PEN["m"]], [pm], "o", ms=5, color=NEGRO)
a1.annotate(f"${PEN['m']:.0f}: {pm:.0f} %", xy=(PEN["m"], pm), xytext=(268, 80), fontsize=8.5, arrowprops=dict(arrowstyle="-", color=GRIS, lw=0.8))
a1.text(478, 84, "Mujeres", ha="right", fontsize=8.5); a1.text(455, 53, "Hombres", ha="left", fontsize=8.5)
a1.set_title("Sola: el dinero se acaba antes", fontsize=9); a1.set_xlabel("Retiro mensual"); a1.set_ylabel("Probabilidad (%)"); a1.set_ylim(0, 100); a1.set_xlim(260, 600); a1.set_xticks([300, 400, 500, 600]); eje_numeros(a1.xaxis, "$")
prob = np.array([M.d(X + j) for j in range(M.omega - X)]) / M.l(X)
y = 12 * PEN["m"] / 1000 * np.array([VM.cierta(j, 12) for j in range(M.omega - X + 1)])
altura = 100 * prob * 5 / np.diff(y)                # probabilidad por cada $5,000
a2.fill_between(y, np.append(altura, altura[-1]), step="post", color="#8c8c8c", lw=0); a2.axvline(C / 1000, color=NEGRO, lw=1.2, ls=GUIONES)
a2.text(57.5, 18.0, "precio", ha="right", fontsize=8.5); a2.set_xlim(0, 90); a2.set_xticks([0, 30, 60, 90]); a2.set_ylim(0, 20)
a2.set_title("En un fondo: lo que cobrará", fontsize=9); a2.set_xlabel("Valor presente (miles de $)"); a2.set_ylabel("% por cada $5,000"); a2.grid(axis="x", visible=False)
salvar(fig, "cap05-riesgo")

# 5. Retiro programado, retiro fijo y renta vitalicia
fig, ax = plt.subplots(figsize=(ANCHO, 2.1))
xs = np.array([c[0] for c in camino]); ps = np.array([c[2] for c in camino])
from scipy.interpolate import PchipInterpolator

fino = np.linspace(65, 104, 400)
ax.plot(fino, PchipInterpolator(xs, ps)(fino), color=NEGRO); ax.axhline(ps[0], color=GRIS, lw=1.5, ls=GUIONES)
fin = X + 20                                       # con 4,205 al año, el dinero propio dura 19.8 años
ax.plot([fin, fin], [0, ps[0]], color=GRIS, lw=1.2, ls=":")
ax.text(103.5, ps[0] + 160, "renta vitalicia", ha="right", fontsize=8.5); ax.text(90.6, 1950, "retiro programado", ha="left", fontsize=8.5)
ax.text(fin - 0.6, 900, "un retiro fijo de la misma\ncantidad termina aquí", ha="right", fontsize=8.5, linespacing=1.15)
ax.set_xlim(65, 104); ax.set_ylim(0, 5000); ax.set_xlabel("Edad (años)"); ax.set_ylabel("Pensión al año"); eje_numeros(ax.yaxis, "$"); ax.set_xticks(range(65, 105, 5))
salvar(fig, "cap05-programado")

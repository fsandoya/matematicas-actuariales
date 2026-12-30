"""Figuras del capítulo 3, en grises y en formato vectorial."""
import csv

import numpy as np
from scipy.interpolate import PchipInterpolator

from cap03_modelos import ANIOS, alisar, fondo
from cap03_numeros import AL, CENSURAS, KM, LC, MEJOR, ONU, Z95, xs
from comun import ANCHO, CLARO, GRIS, GUIONES, NEGRO, eje_log, preparar_figuras, salvar
from mortalidad import iess2020

plt = preparar_figuras()
H = iess2020("h")

# 1. Kaplan-Meier de las microempresas
fig, ax = plt.subplots(figsize=(0.8 * ANCHO, 2.05))
t = np.array([0] + [k[0] for k in KM] + [36]); S = np.array([1] + [k[3] for k in KM] + [KM[-1][3]]); de = np.array([0] + [k[4] for k in KM] + [KM[-1][4]])
ax.fill_between(t, np.clip(S - Z95 * de, 0, 1), np.clip(S + Z95 * de, 0, 1), step="post", color=CLARO, lw=0)
ax.step(t, S, where="post", color=NEGRO)
for c in sorted(set(CENSURAS)):
    y = S[np.searchsorted(t, c, side="right") - 1] if c < 36 else S[-1]
    ax.plot([c, c], [y - 0.03, y + 0.03], color=NEGRO, lw=0.9)
ax.set(xlim=(0, 37), ylim=(0, 1.03), xlabel="Meses desde el crédito", ylabel="Proporción aún abierta")
ax.set_xticks(range(0, 37, 6)); ax.grid(axis="x", visible=False)
ax.text(30.6, 0.60, "estimación", ha="left", fontsize=8.5); ax.text(20, 0.27, "margen del 95 %", ha="right", fontsize=8.5)
ax.annotate("", (23, 0.47), (20.2, 0.31), arrowprops=dict(arrowstyle="-", lw=0.75, color=GRIS))
salvar(fig, "cap03-kaplan-meier")

# 2. Tasas brutas y alisadas del fondo
edad, E, D = fondo()
bruta, margen = D / E, np.exp(Z95 / np.sqrt(D))
fig, (a, b) = plt.subplots(1, 2, figsize=(ANCHO, 2.35), sharey=True)
a.vlines(edad, bruta / margen, bruta * margen, color=GRIS, lw=0.9)
a.plot(edad, bruta, "o", ms=2.8, color=NEGRO)
a.plot(edad, [-np.log(1 - H.q(int(x))) for x in edad], ls=GUIONES, color=NEGRO, lw=1.2)
a.annotate("tabla IESS-2020", (82, 0.066), (76.5, 0.0115), fontsize=8.5, arrowprops=dict(arrowstyle="-", lw=0.75, color=GRIS))
b.plot(edad, bruta, "o", ms=2.8, mfc="white", mec=GRIS, mew=0.8)
fina = np.linspace(60, 95, 400)
curva = lambda g: np.exp(PchipInterpolator(edad, g)(fina))
b.plot(fina, curva(alisar(D, E, 10)[0]), color=GRIS, lw=1.0)
b.plot(fina, curva(AL[MEJOR]["g"]), color=NEGRO, lw=1.9)
b.plot(fina, curva(alisar(D, E, 1e9)[0]), color=NEGRO, ls=":", lw=1.3)
b.annotate(r"$\lambda=10$", (69.7, 0.0215), (62.0, 0.055), fontsize=8.5, arrowprops=dict(arrowstyle="-", lw=0.75, color=GRIS))
b.annotate(r"$\lambda=3{,}000$", (80.5, 0.051), (81.5, 0.0215), fontsize=8.5, arrowprops=dict(arrowstyle="-", lw=0.75, color=GRIS))
b.annotate("recta", (62, 0.0088), (67, 0.0062), fontsize=8.5, arrowprops=dict(arrowstyle="-", lw=0.75, color=GRIS))
eje_log(a, [0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5]); a.set_ylim(0.0036, 0.55)
a.set(title="Tasas brutas", xlabel="Edad (años)", ylabel="Fallecimientos por año-persona\n(escala logarítmica)"); b.set(title="Tasas alisadas", xlabel="Edad (años)")
for e in (a, b):
    e.title.set_size(9); e.set_xticks(range(60, 96, 10))
fig.tight_layout(w_pad=1.0)
salvar(fig, "cap03-alisado")

# 3. Las tres piezas de Lee-Carter
fig, ejes = plt.subplots(1, 3, figsize=(ANCHO, 2.0))
mitad = np.append((xs[1:] + xs[:-1]) / 2, 102.5)[:-1]
for s, estilo, color, nombre in (("h", "-", NEGRO, "Hombres"), ("m", GUIONES, GRIS, "Mujeres")):
    r = LC[s]
    u, fin = np.log(mitad + 0.5), np.linspace(0.5, 97.5, 500)
    ejes[0].plot(fin, np.exp(PchipInterpolator(u, r["alfa"])(np.log(fin + 0.5))), ls=estilo, color=color, label=nombre)
    ejes[1].plot(fin, PchipInterpolator(u, r["beta"])(np.log(fin + 0.5)), ls=estilo, color=color)
    ejes[2].plot(ANIOS, r["kappa"], ls=estilo, color=color, marker="o", ms=3.2)
eje_log(ejes[0], [0.001, 0.003, 0.01, 0.03, 0.1, 0.3])
# En el título, exp(alfa) y no e elevado a alfa: el subíndice de segundo nivel quedaría por debajo de 7 pt.
ejes[0].set(title=r"Nivel medio, $\exp(\alpha_x)$", xlabel="Edad (años)"); ejes[1].set(title=r"Sensibilidad, $\beta_x$", xlabel="Edad (años)", ylim=(0, 0.13))
ejes[2].set(title=r"Índice del tiempo, $\kappa_t$", xlabel="Año")
ejes[0].legend(frameon=False, fontsize=8, loc="upper left", handlelength=2.0, borderaxespad=0.1, labelspacing=0.2)
for e in ejes:
    e.title.set_size(9); e.tick_params(labelsize=8)
for e in ejes[:2]:
    e.set_xticks([0, 25, 50, 75, 100])
ejes[2].set_xticks([1950, 1980, 2010])
fig.tight_layout(w_pad=0.7)
salvar(fig, "cap03-lee-carter")

# 4. Proyección de la esperanza a los 65 y serie anual de la ONU
fig, (a, b) = plt.subplots(1, 2, figsize=(ANCHO, 2.2), gridspec_kw=dict(width_ratios=[1.25, 1]))
futuro = [2010, 2020, 2030, 2040, 2050]
for s, estilo, color, nombre, y in (("h", "-", NEGRO, "Hombres", 13.1), ("m", GUIONES, NEGRO, "Mujeres", 20.4)):
    from cap03_modelos import esperanza_abreviada
    pasado = [esperanza_abreviada(xs, LC[s]["m"][:, j], 65) for j in range(7)]
    c, lo, hi = (np.array([pasado[-1]] + [LC[s][t][k] for t in futuro[1:]]) for k in range(3))
    f = np.linspace(2010, 2050, 200)
    a.fill_between(f, PchipInterpolator(futuro, lo)(f), PchipInterpolator(futuro, hi)(f), color=CLARO if s == "h" else "#bdbdbd", lw=0)
    a.plot(ANIOS, pasado, ls=estilo, color=color, marker="o", ms=2.8, lw=1.3); a.plot(futuro, c, ls=estilo, color=color, lw=1.3)
a.text(1994, 13.6, "Hombres", fontsize=8.5); a.text(1966, 17.6, "Mujeres", fontsize=8.5)
a.axvline(2010, color=GRIS, lw=0.75, ls=":"); a.text(2012, 10.4, "proyección", fontsize=8.5)
a.set(title="Tablas de la CEPAL y proyección", xlabel="Año", ylabel="Esperanza de vida\na los 65 (años)", xlim=(1948, 2051), ylim=(10, 28)); a.set_xticks([1950, 1980, 2010, 2050])
anios = [y for y in ONU if y >= 1990]
b.plot(anios, [ONU[y][1] for y in anios], color=NEGRO, lw=1.4)
b.plot(anios, [ONU[y][1] for y in anios], "o", ms=2.2, color=NEGRO)
b.annotate("2020", (2020, ONU[2020][1]), (2011.5, 14.7), fontsize=8.5, arrowprops=dict(arrowstyle="-", lw=0.75, color=GRIS))
b.set(title="Valores anuales de la ONU", xlabel="Año", xlim=(1989, 2024.5), ylim=(14, 20)); b.set_xticks([1990, 2000, 2010, 2020])
for e in (a, b):
    e.title.set_size(9)
fig.tight_layout(w_pad=1.0)
salvar(fig, "cap03-proyeccion")

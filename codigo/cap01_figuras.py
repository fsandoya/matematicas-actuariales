"""Figuras del capítulo 1 en PDF vectorial, legibles en blanco y negro."""
import math

import numpy as np
from scipy.stats import binom

import utilidad as U
from cap01_numeros import AC, AP, AW, C, G, N, PE, Q40, W, recargo_pct
from comun import ANCHO, CLARO, GRIS, GUIONES, NEGRO, eje_numeros, preparar_figuras, salvar

plt = preparar_figuras()
OSCURO, MEDIO = "#4a4a4a", "#8c8c8c"
linea = dict(arrowstyle="-", color=GRIS, lw=0.8)

# 1. Las tres actitudes ante el riesgo y el equivalente cierto de la agricultora
fig, (a1, a2) = plt.subplots(1, 2, figsize=(ANCHO, 2.45), gridspec_kw={"wspace": 0.30, "width_ratios": [1, 1.45]})
x = np.linspace(0, 1, 200)
a1.plot(x, np.sqrt(x), color=NEGRO); a1.plot(x, x, color=MEDIO); a1.plot(x, x**2, color=NEGRO, ls=GUIONES)
a1.text(0.04, 0.99, "cóncava:\naversión al riesgo", fontsize=8.5, ha="left", va="top")
a1.annotate("lineal", xy=(0.47, 0.47), xytext=(0.60, 0.34), fontsize=8.5, color=OSCURO, ha="center", va="center", arrowprops=linea)
a1.text(0.70, 0.10, "convexa:\npropensión", fontsize=8.5, ha="center", va="bottom")
a1.set_xlim(0, 1); a1.set_ylim(0, 1.04); a1.set_xticks([]); a1.set_yticks([]); a1.set_xlabel("Riqueza"); a1.set_ylabel("Utilidad"); a1.grid(visible=False)

bajo, alto, media, ec = AW - AC, AW, AW - AP * AC, N["ag-ec"]
u_esp = (1 - AP) * math.log(alto) + AP * math.log(bajo)
w = np.linspace(30_000, 108_000, 300)
a2.plot(w / 1000, np.log(w), color=NEGRO)
a2.plot([bajo / 1000, alto / 1000], [math.log(bajo), math.log(alto)], color=MEDIO, lw=1.1)
a2.plot([bajo / 1000, alto / 1000], [math.log(bajo), math.log(alto)], ls="none", marker="o", ms=3.6, color=NEGRO)
Y0 = 10.25
a2.plot([media / 1000] * 2, [Y0, math.log(media)], color=GRIS, lw=0.8, ls=(0, (2, 2)))
a2.plot([ec / 1000, media / 1000], [u_esp, u_esp], color=NEGRO, lw=0.9)
a2.plot([ec / 1000] * 2, [Y0, u_esp], color=GRIS, lw=0.8, ls=(0, (2, 2)))
a2.plot([media / 1000], [u_esp], marker="o", ms=3.6, color=NEGRO); a2.plot([ec / 1000], [u_esp], marker="o", ms=3.6, mfc="white", color=NEGRO)
a2.annotate("utilidad\nesperada", xy=(media / 1000, u_esp), xytext=(93.5, 10.86), fontsize=8.5, ha="center", va="center", arrowprops=linea)
a2.annotate("equivalente cierto:\n\\$79,527", xy=(ec / 1000, u_esp), xytext=(56.5, 11.47), fontsize=8.5, ha="center", va="center", arrowprops=linea)
a2.annotate("", xy=(ec / 1000, 10.40), xytext=(media / 1000, 10.40), arrowprops=dict(arrowstyle="<->", color=NEGRO, lw=0.8, mutation_scale=6, shrinkA=0, shrinkB=0))
a2.text(87.5, 10.40, "recargo máximo:\n\\$5,473", fontsize=8.5, ha="left", va="center")
a2.text(41.5, 10.555, "pierde la cosecha", fontsize=8.5, ha="left", va="center"); a2.text(98.2, 11.585, "no la pierde", fontsize=8.5, ha="right", va="bottom")
a2.set_xlim(30, 108); a2.set_ylim(Y0, 11.68); a2.set_xticks([40, 60, 85, 100]); a2.set_yticks([10.4, 10.8, 11.2, 11.6])
a2.set_xlabel("Riqueza (miles de $)"); a2.set_ylabel("Utilidad, $\\ln w$")
assert abs(media - ec - N["ag-recargo"]) < 0.01 and round(ec) == 79_527 and round(N["ag-recargo"]) == 5_473
salvar(fig, "cap01-utilidad")

# 2. Recargo máximo según la parte del patrimonio que se puede perder
fig, ax = plt.subplots(figsize=(ANCHO, 2.5))
fr = np.linspace(0.005, 0.9, 180)
logar = [recargo_pct(U.LOG, f_) for f_ in fr]
raiz = [recargo_pct(U.RAIZ2, f_) for f_ in fr]
pratt = [100 * U.recargo_aproximado(U.LOG, W, [0, f_ * W], [1 - Q40, Q40]) / (Q40 * f_ * W) for f_ in fr]
ax.plot(100 * fr, logar, color=NEGRO); ax.plot(100 * fr, raiz, color=MEDIO); ax.plot(100 * fr, pratt, color=NEGRO, ls=GUIONES, lw=1.1)
for f_ in (0.05, 0.80):
    ax.plot([100 * f_], [recargo_pct(U.LOG, f_)], marker="o", ms=4, color=NEGRO)
ax.annotate(f"el caso: {N['fig-80']:.1f} %", xy=(80, N["fig-80"]), xytext=(62, 128), fontsize=8.5, ha="center", arrowprops=linea)
ax.annotate(f"{N['fig-5']:.1f} %", xy=(5, N["fig-5"]), xytext=(9, 30), fontsize=8.5, ha="center", arrowprops=linea)
ax.text(90.8, logar[-1], "logarítmica", fontsize=8.5, va="center"); ax.text(90.8, raiz[-1] + 5, "raíz cuadrada", fontsize=8.5, va="center", color=OSCURO)
ax.text(90.8, pratt[-1] - 5, "fórmula del\nriesgo pequeño", fontsize=8.5, va="center")
ax.set_xlim(0, 112); ax.set_ylim(0, 165); ax.set_xticks(range(0, 91, 10)); ax.set_yticks(range(0, 161, 40))
ax.set_xlabel("Parte del patrimonio que se puede perder (%)"); ax.set_ylabel("Recargo máximo\n(% de la pérdida esperada)")
ax.spines["bottom"].set_bounds(0, 90)
salvar(fig, "cap01-recargo")

# 3. La parte de cada socio en un año bueno y en uno malo, según el número de socios
fig, ax = plt.subplots(figsize=(ANCHO, 2.45))
socios = np.unique(np.round(np.logspace(3, 6, 700)).astype(int))
malo = C * binom.ppf(0.99, socios, Q40) / socios
bueno = C * binom.ppf(0.01, socios, Q40) / socios
ax.fill_between(socios, bueno, malo, color=CLARO, lw=0)
ax.plot(socios, malo, color=OSCURO, lw=0.75); ax.plot(socios, bueno, color=OSCURO, lw=0.75)
ax.axhline(PE, color=NEGRO, lw=1.5); ax.axhline(G, color=NEGRO, lw=1.1, ls=GUIONES)
ax.text(1_150, PE - 9, f"pérdida esperada: ${PE:.2f}", fontsize=8.5, va="top")
ax.text(880_000, G + 7, f"prima del caso: ${G:.2f}", fontsize=8.5, va="bottom", ha="right")
ax.annotate("año malo: solo 1 de cada 100 es peor", xy=(3_000, C * binom.ppf(0.99, 3_000, Q40) / 3_000), xytext=(9_000, 395), fontsize=8.5, ha="left", va="center", arrowprops=linea)
ax.annotate("año bueno: solo 1 de cada 100 es mejor", xy=(30_000, C * binom.ppf(0.01, 30_000, Q40) / 30_000), xytext=(42_000, 42), fontsize=8.5, ha="left", va="center", arrowprops=linea)
ax.set_xscale("log"); ax.set_xlim(1_000, 1_000_000); ax.set_ylim(0, 440)
ax.set_xticks([1_000, 10_000, 100_000, 1_000_000]); ax.minorticks_off(); eje_numeros(ax.xaxis); eje_numeros(ax.yaxis, "$")
ax.set_xlabel("Número de socios"); ax.set_ylabel("Parte de cada socio en el año")
salvar(fig, "cap01-reparto")
print("figuras del capítulo 1 listas")

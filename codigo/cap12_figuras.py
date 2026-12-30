"""Figuras del capítulo 12 en PDF vectorial, legibles en blanco y negro."""
import numpy as np

from cap12_numeros import CANDIDATAS, P_RESTO, P_TRAMPA, PROB, S_TRAMPA, TEMPERATURAS, imp
from comun import ANCHO, CLARO, GRIS, GUIONES, NEGRO, eje_numeros, preparar_figuras, salvar
from lenguaje import cota_sin_errores, mayoria

plt = preparar_figuras()
OSCURO, MEDIO = "#4a4a4a", "#8c8c8c"
linea = dict(arrowstyle="-", color=GRIS, lw=0.8)

# 1. La probabilidad de cada continuación según la temperatura
fig, ejes = plt.subplots(1, 3, figsize=(ANCHO, 1.75), sharey=True, gridspec_kw={"wspace": 0.12})
nombres = [f"{v:.4f}" for _, v, _, _ in CANDIDATAS]
alturas = np.arange(len(CANDIDATAS))[::-1]
for ax, t in zip(ejes, TEMPERATURAS):
    ax.barh(alturas, PROB[t], height=0.62, color=[NEGRO] + [MEDIO] * (len(CANDIDATAS) - 1), lw=0)
    for y, p in zip(alturas, PROB[t]):
        ax.text(p + 0.025, y, f"{p:.3f}", ha="left", va="center", fontsize=8)
    ax.set_xlim(0, 1.18); ax.set_xticks([0, 0.5, 1]); ax.set_xticklabels(["0", "0.5", "1"]); ax.grid(axis="y", visible=False); ax.tick_params(axis="y", length=0)
    ax.set_title(rf"$\theta={t:g}$", fontsize=9)
ejes[0].set_yticks(alturas); ejes[0].set_yticklabels(nombres, fontsize=8.5)
ejes[0].get_yticklabels()[0].set_fontweight("bold")
ejes[1].set_xlabel("Probabilidad de cada número (en negro, el correcto)")
salvar(fig, "cap12-temperatura")

# 2. Lo que se sabe con una muestra: el margen de error y la cota cuando no aparece ningún error
fig, (a1, a2) = plt.subplots(1, 2, figsize=(ANCHO, 2.2), gridspec_kw={"wspace": 0.34})
n = np.arange(40, 1001)
margen = lambda m: 100 * 1.96 * np.sqrt(0.9 * 0.1 / m)
a1.plot(n, margen(n), color=NEGRO, lw=1.7)
for m, dx, dy in ((150, 215, 2.3), (385, 165, 2.6), (865, -50, 1.75)):
    a1.plot([m], [margen(m)], "o", color=NEGRO, ms=4.2)
    a1.annotate(f"{m} avisos:\n{margen(m):.1f} puntos", xy=(m, margen(m)), xytext=(m + dx, margen(m) + dy), fontsize=8.5, ha="center", va="center", linespacing=1.1,
                arrowprops=dict(**linea, shrinkB=3))
a1.set_xlim(0, 1000); a1.set_ylim(0, 10); a1.set_xticks([0, 250, 500, 750, 1000]); a1.set_yticks([0, 2, 4, 6, 8, 10]); eje_numeros(a1.xaxis)
a1.set_xlabel("Avisos revisados"); a1.set_ylabel("Margen de error (puntos)"); a1.set_title("Si se espera acertar el 90 %", fontsize=9)
m = np.arange(20, 301)
cota = lambda x: 100 * cota_sin_errores(int(x))
a2.plot(m, [cota(x) for x in m], color=NEGRO, lw=1.7)
for x, dx, dy in ((30, 95, 2.6), (100, 75, 4.05), (300, -72, 2.6)):
    a2.plot([x], [cota(x)], "o", color=NEGRO, ms=4.2)
    a2.annotate(f"{x} avisos:\nhasta el {cota(x):.2f} %", xy=(x, cota(x)), xytext=(x + dx, cota(x) + dy), fontsize=8.5, ha="center", va="center", linespacing=1.1,
                arrowprops=dict(**linea, shrinkB=3))
a2.set_xlim(0, 310); a2.set_ylim(0, 15); a2.set_xticks([0, 100, 200, 300]); a2.set_yticks([0, 5, 10, 15])
a2.set_xlabel("Avisos revisados sin ningún error"); a2.set_ylabel("Tasa de error posible (%)"); a2.set_title("Si no aparece ningún error", fontsize=9)
salvar(fig, "cap12-muestra")

# 3. Repetir la pregunta: lo que promete la independencia y lo que ocurre; dónde quedan los errores del voto
fig, (a1, a2) = plt.subplots(1, 2, figsize=(ANCHO, 2.2), gridspec_kw={"wspace": 0.42, "width_ratios": [1.0, 1.05]})
ks = [1, 3, 5, 7, 9]
indep = [100 * mayoria(0.9, k) for k in ks]
mezcla = [100 * ((1 - S_TRAMPA) * mayoria(P_RESTO, k) + S_TRAMPA * mayoria(P_TRAMPA, k)) for k in ks]
a1.plot(ks, indep, "-o", color=NEGRO, lw=1.7, ms=4.2)
a1.plot(ks, mezcla, "-s", color=MEDIO, lw=1.7, ms=4.0)
a1.annotate("errores\nindependientes", xy=(5, indep[2]), xytext=(6.6, 96.3), fontsize=8.5, ha="center", va="center", linespacing=1.1, arrowprops=dict(**linea, shrinkB=3))
a1.annotate("una décima parte\nde avisos difíciles", xy=(5, mezcla[2]), xytext=(5.6, 93.2), fontsize=8.5, ha="center", va="center", linespacing=1.1, arrowprops=dict(**linea, shrinkB=3))
a1.set_xlim(0.5, 9.5); a1.set_ylim(88, 100.6); a1.set_xticks(ks); a1.set_yticks([88, 90, 92, 94, 96, 98, 100])
a1.set_xlabel("Número de respuestas"); a1.set_ylabel("Exactitud del voto (%)"); a1.set_title("Lo que se gana al votar", fontsize=9); a1.grid(axis="x", visible=False)
grupos = [("con acuerdo", imp("unan"), imp("unan-mal")), ("sin acuerdo", imp("nounan"), imp("nounan-mal"))]
for y, (nombre, total, mal) in zip((1, 0), grupos):
    a2.barh([y], [total], height=0.5, color=CLARO, lw=0)
    a2.barh([y], [mal], height=0.5, color=NEGRO, lw=0)
    a2.text(total + 12, y, f"{total:.0f} avisos,\n{mal:.0f} errores", ha="left", va="center", fontsize=8.5, linespacing=1.1)
a2.set_xlim(0, 790); a2.set_ylim(-0.6, 1.6); a2.set_yticks([1, 0]); a2.set_yticklabels([g[0] for g in grupos], fontsize=8.5); a2.set_xticks([0, 200, 400, 600])
a2.set_xlabel("Avisos (en negro, los que el voto falla)"); a2.grid(axis="y", visible=False); a2.tick_params(axis="y", length=0)
a2.set_title("Dónde están los errores", fontsize=9)
salvar(fig, "cap12-votacion")
print("figuras del capítulo 12 escritas")

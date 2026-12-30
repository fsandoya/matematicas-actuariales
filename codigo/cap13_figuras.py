"""Figuras del capítulo 13 en PDF vectorial, legibles en blanco y negro."""
import math

import numpy as np
from scipy.stats import norm

import generales as G
from cap13_numeros import (ACUM, AÑOS, CONOCIDO, CUANTIAS, CUENTA, FD, MED, POL, PSI, R, SIG, SIM, VERDAD_F, cred, imp, medias)
from comun import ANCHO, CLARO, GRIS, GUIONES, NEGRO, eje_numeros, preparar_figuras, salvar

plt = preparar_figuras()
OSCURO, MEDIO = "#4a4a4a", "#8c8c8c"
linea = dict(arrowstyle="-", color=GRIS, lw=0.8)

# 1. Número de siniestros por póliza: lo observado y lo que esperan dos leyes
#    Desde los recortes del 25 de diciembre de 2026 el capítulo ya no incluye esta figura (el cuadro de la sección 13.2 da
#    las mismas cifras); se sigue generando.
fig, ax = plt.subplots(figsize=(ANCHO * 0.78, 2.15))
k = np.arange(5)
pois = [POL * G.poisson(int(j), PSI) for j in k]
bneg = [POL * G.binomial_negativa(int(j), PSI, R) for j in k]
ax.bar(k, CUENTA, width=0.5, color=CLARO, lw=0, bottom=0.2)
ax.plot(k, bneg, "-o", color=NEGRO, lw=1.3, ms=4.4)
ax.plot(k, pois, ls=GUIONES, marker="s", color=OSCURO, lw=1.1, ms=4.0, mfc="white", mew=1.0)
ax.set_yscale("log"); ax.set_ylim(0.2, 60_000); ax.set_yticks([1, 10, 100, 1_000, 10_000]); ax.minorticks_off(); eje_numeros(ax.yaxis)
ax.set_xticks(k); ax.set_xlim(-0.6, 4.6); ax.grid(axis="x", visible=False)
ax.set_xlabel("Siniestros en el año"); ax.set_ylabel("Pólizas")
ax.annotate("binomial negativa", xy=(3, bneg[3]), xytext=(3.6, 600), fontsize=8.5, ha="center", va="center", arrowprops=dict(**linea, shrinkB=4))
ax.annotate("Poisson", xy=(3.5, math.sqrt(pois[3] * pois[4])), xytext=(2.85, 1.1), fontsize=8.5, ha="center", va="center", arrowprops=dict(**linea, shrinkB=3))
ax.annotate("pólizas\nobservadas", xy=(2.0, 30), xytext=(1.5, 4.5), fontsize=8.5, ha="center", va="center", linespacing=1.1, arrowprops=dict(**linea, shrinkB=2))
salvar(fig, "cap13-frecuencia")

# 2. Las cuantías y sus logaritmos, con el modelo ajustado
fig, (a1, a2) = plt.subplots(1, 2, figsize=(ANCHO, 2.1), gridspec_kw={"wspace": 0.32})
ancho = 250
cortes = np.arange(0, 8_001, ancho)
alturas, _ = np.histogram(CUANTIAS, bins=cortes)
a1.bar(cortes[:-1] + ancho / 2, alturas, width=ancho * 0.92, color=MEDIO, lw=0)
x = np.linspace(20, 8_000, 500)
dens = norm.pdf(np.log(x / MED) / SIG) / (x * SIG)
a1.plot(x, len(CUANTIAS) * ancho * dens, color=NEGRO, lw=1.5)
a1.set_xlim(0, 8_000); a1.set_xticks([0, 2_000, 4_000, 6_000, 8_000]); eje_numeros(a1.xaxis, "$"); a1.set_ylim(0, 600); a1.set_yticks([0, 200, 400, 600])
a1.set_xlabel("Cuantía"); a1.set_ylabel("Siniestros"); a1.set_title("En dólares", fontsize=9); a1.grid(axis="x", visible=False)
a1.annotate("lognormal\najustada", xy=(2_600, len(CUANTIAS) * ancho * norm.pdf(math.log(2_600 / MED) / SIG) / (2_600 * SIG)), xytext=(4_500, 300), fontsize=8.5,
            ha="center", va="center", linespacing=1.1, arrowprops=dict(**linea, shrinkB=3))
logs = np.log(CUANTIAS)
paso = 0.25
cortes = np.arange(3.0, 10.76, paso)
alturas, _ = np.histogram(logs, bins=cortes)
a2.bar(cortes[:-1] + paso / 2, alturas, width=paso * 0.92, color=MEDIO, lw=0)
y = np.linspace(3, 10.75, 400)
a2.plot(y, len(CUANTIAS) * paso * norm.pdf((y - math.log(MED)) / SIG) / SIG, color=NEGRO, lw=1.5)
marcas = [100, 1_000, 10_000]
a2.set_xlim(3.2, 10.6); a2.set_xticks([math.log(m) for m in marcas]); a2.set_xticklabels([f"${m:,}" for m in marcas]); a2.set_ylim(0, 330); a2.set_yticks([0, 100, 200, 300])
a2.set_xlabel("Cuantía (escala logarítmica)"); a2.set_title("En logaritmos", fontsize=9); a2.grid(axis="x", visible=False)
a2.annotate("normal", xy=(8.0, len(CUANTIAS) * paso * norm.pdf((8.0 - math.log(MED)) / SIG) / SIG), xytext=(9.3, 250), fontsize=8.5, ha="center", va="center",
            arrowprops=dict(**linea, shrinkB=3))
salvar(fig, "cap13-severidad")

# 3. El costo total: simulación y aproximación normal, para la flota y para la cartera del caso
fig, (a1, a2) = plt.subplots(1, 2, figsize=(ANCHO, 2.15), gridspec_kw={"wspace": 0.14})
for ax, c, escala, limites, paso, titulo, marcas in ((a1, "flota", 1e3, (0, 80), 2, "Flota de 100 vehículos", [0, 20, 40, 60, 80]),
                                                     (a2, "caso", 1e6, (4.4, 5.4), 0.02, "Cartera de 20,000 vehículos", [4.4, 4.6, 4.8, 5.0, 5.2, 5.4])):
    total = SIM[c] / escala
    cortes = np.arange(limites[0], limites[1] + paso / 2, paso)
    alturas, _ = np.histogram(total, bins=cortes)
    dens = alturas / (len(total) * paso)
    ax.bar(cortes[:-1] + paso / 2, dens, width=paso, color=MEDIO, lw=0)
    m, s = imp(f"c-{c}-ez") / escala, imp(f"c-{c}-dz") / escala
    x = np.linspace(*limites, 400)
    ax.plot(x, norm.pdf((x - m) / s) / s, color=NEGRO, lw=1.4)
    tope = max(dens.max(), 1 / (s * math.sqrt(2 * math.pi)))
    ps, pn = imp(f"c-{c}-s995") / escala, imp(f"c-{c}-n995") / escala
    ax.plot([ps, ps], [0, 0.60 * tope], color=NEGRO, lw=1.1); ax.plot([pn, pn], [0, 0.38 * tope], color=NEGRO, lw=1.1, ls=GUIONES)
    if c == "flota":
        ax.text(ps, 0.635 * tope, "simulación", fontsize=8.5, ha="center", va="bottom"); ax.text(pn, 0.415 * tope, "normal", fontsize=8.5, ha="center", va="bottom")
    else:
        ax.text((ps + pn) / 2, 0.635 * tope, "casi\ncoinciden", fontsize=8.5, ha="center", va="bottom", linespacing=1.1)
    ax.set_xlim(*limites); ax.set_ylim(0, 1.12 * tope); ax.set_yticks([]); ax.set_xticks(marcas); ax.spines["left"].set_visible(False); ax.grid(visible=False)
    ax.set_title(titulo, fontsize=9)
a1.set_xlabel("Costo anual (miles de dólares)"); a2.set_xlabel("Costo anual (millones de dólares)")
salvar(fig, "cap13-total")

# 4. Tres siniestros y la fecha de cierre
fig, ax = plt.subplots(figsize=(ANCHO, 1.95))
CIERRE = 12.0                                          # meses desde el 1 de enero de 2026
casos = [(2.0, 3.2, [5.0], 5.0, "pagado y cerrado: sin reserva"),
         (6.0, 7.4, [10.0, 15.0, 19.5], 19.5, "avisado y pagado en parte:\nreserva de siniestros avisados"),
         (10.9, 13.8, [17.0], 17.0, "ocurrido y no avisado: IBNR")]
ax.axvspan(CIERRE, 24, ymax=0.80, color="#e5e5e5", lw=0)
ax.plot([CIERRE, CIERRE], [0.45, 3.62], color=NEGRO, lw=1.0)
ax.text(CIERRE + 0.4, 3.42, "después del 31 de diciembre de 2026", fontsize=8, ha="left", va="center", color=OSCURO)
for fila, (ocurre, aviso, pagos, cierre, texto) in zip((2.8, 1.9, 1.0), casos):
    ax.plot([ocurre, aviso], [fila, fila], color=NEGRO, lw=1.0, ls=GUIONES)
    ax.plot([aviso, cierre + 0.6], [fila, fila], color=NEGRO, lw=1.0)
    ax.plot([ocurre], [fila], "o", color=NEGRO, ms=5.2)
    ax.plot([aviso], [fila], "^", color=NEGRO, ms=5.6, mfc="white", mew=1.1)
    ax.plot(pagos, [fila] * len(pagos), "s", color=OSCURO, ms=4.6)
    ax.plot([cierre + 0.6], [fila], marker="|", color=NEGRO, ms=9, mew=1.4)
    ax.text(24.6, fila, texto, fontsize=8.5, ha="left", va="center", linespacing=1.1)
clave = [("o", dict(color=NEGRO, ms=5.2), "ocurre"), ("^", dict(color=NEGRO, ms=5.6, mfc="white", mew=1.1), "se avisa"), ("s", dict(color=OSCURO, ms=4.6), "se paga"),
         ("|", dict(color=NEGRO, ms=9, mew=1.4), "se cierra")]
for x0, (marca, estilo, texto) in zip((0.5, 6.6, 13.9, 21.0), clave):
    ax.plot([x0], [4.12], marker=marca, ls="", **estilo, clip_on=False)
    ax.text(x0 + 0.8, 4.12, texto, fontsize=8.5, ha="left", va="center")
ax.set_xlim(0, 37); ax.set_ylim(0.45, 4.4); ax.set_yticks([]); ax.grid(visible=False)
ax.spines["left"].set_visible(False)
ax.spines["bottom"].set_bounds(0, 24)
ax.set_xticks([0, 6, 12, 18, 24]); ax.set_xticklabels(["ene. 2026", "jul. 2026", "ene. 2027", "jul. 2027", "ene. 2028"])
salvar(fig, "cap13-tiempo")

# 5. El triángulo, completado con los factores de desarrollo
fig, ax = plt.subplots(figsize=(ANCHO * 0.86, 2.45))
T = len(AÑOS)
x = np.arange(1, T + 1)
posicion = {2021: (6.0, 2_274 + 190, "center"), 2022: (5.0, 2_413 + 210, "center"), 2023: (4.02, 2_207 + 250, "center"), 2024: (3.12, 1_736 - 260, "left"),
            2025: (1.88, 1_806 + 170, "right"), 2026: (1.0, 587 - 330, "center")}
for i, a in enumerate(AÑOS):
    n = int(CONOCIDO[i].sum())
    proy = list(ACUM[i, :n])
    for j in range(n, T):
        proy.append(proy[-1] * FD[j - 1])
    ax.plot(x[n - 1:], proy[n - 1:], color=OSCURO, lw=1.0, ls=GUIONES)
    ax.plot(x[:n], proy[:n], "-o", color=NEGRO, lw=1.3, ms=3.6)
    px, py, lado = posicion[a]
    ax.text(px, py, str(a), fontsize=8.5, ha=lado, va="center")
ax.set_xlim(0.6, 6.4); ax.set_ylim(0, 4_400); ax.set_xticks(x); ax.set_yticks([0, 1_000, 2_000, 3_000, 4_000]); eje_numeros(ax.yaxis)
ax.set_xlabel("Año de desarrollo"); ax.set_ylabel("Pagos acumulados (miles de dólares)"); ax.grid(axis="x", visible=False)
salvar(fig, "cap13-desarrollo")

# 6. Las flotas: media propia, prima de credibilidad y costo verdadero
fig, ax = plt.subplots(figsize=(ANCHO * 0.9, 2.5))
K = len(medias)
filas_ = np.arange(K, 0, -1)
ax.axvline(imp("fl-total"), color=GRIS, lw=0.9, ls=GUIONES)
for y, m, c, v in zip(filas_, medias, cred, VERDAD_F):
    ax.plot([m, c], [y, y], color=NEGRO, lw=1.0, zorder=2)
    ax.plot([v, v], [y - 0.3, y + 0.3], color=NEGRO, lw=1.6, zorder=3)
    ax.plot([m], [y], "o", color=NEGRO, mfc="white", ms=5.4, mew=1.1, zorder=4)
    ax.plot([c], [y], "o", color=NEGRO, ms=5.0, zorder=5)
ax.set_yticks(filas_); ax.set_yticklabels([str(i) for i in range(1, K + 1)]); ax.set_ylabel("Flota"); ax.set_ylim(0.3, K + 1.4)
ax.set_xlim(100, 520); ax.set_xticks([100, 200, 300, 400, 500]); eje_numeros(ax.xaxis, "$"); ax.set_xlabel("Costo por vehículo y año"); ax.grid(axis="y", visible=False)
ax.text(imp("fl-total") + 6, K + 0.95, "media de las ocho flotas", fontsize=8.5, ha="left", va="center")
for y, texto, dibuja in ((3.25, "media de cinco años", lambda y: ax.plot([116], [y], "o", color=NEGRO, mfc="white", ms=5.4, mew=1.1)),
                         (2.5, "prima de credibilidad", lambda y: ax.plot([116], [y], "o", color=NEGRO, ms=5.0)),
                         (1.75, "costo esperado verdadero", lambda y: ax.plot([116, 116], [y - 0.26, y + 0.26], color=NEGRO, lw=1.6))):
    dibuja(y)
    ax.text(127, y, texto, fontsize=8.5, ha="left", va="center")
salvar(fig, "cap13-credibilidad")
print("figuras del capítulo 13 escritas")

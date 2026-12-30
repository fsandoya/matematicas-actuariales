"""Figuras del capítulo 10 en PDF vectorial, legibles en blanco y negro."""
import math

import numpy as np
from scipy.interpolate import PchipInterpolator

from cap10_numeros import AÑOS, CAP, CARTERA, CONTRATOS, FZ, I, J, JF, NPL, PRIMA, RETIRO, SALDO, SIGMA, T_INT, T_MOR, X, Ev, imp, p20
from comun import ANCHO, CLARO, GRIS, GUIONES, NEGRO, eje_numeros, preparar_figuras, salvar
from simulacion import duracion, valor

plt = preparar_figuras()
OSCURO, MEDIO = "#4a4a4a", "#8c8c8c"

# 1. La duración como centro de gravedad y el valor según la tasa
fig, (a1, a2) = plt.subplots(1, 2, figsize=(ANCHO, 2.2), gridspec_kw={"wspace": 0.36})
hoy, dif = CONTRATOS["ren"], CONTRATOS["dif"]
t = np.arange(len(dif))
a1.bar(np.arange(len(hoy)), hoy * 1.04 ** -np.arange(len(hoy)), width=0.82, color=MEDIO, lw=0)
a1.step(np.concatenate([[19.5], t[20:] + 0.5]), np.concatenate([[0.0], (dif * 1.04**-t)[20:]]), where="pre", color=NEGRO, lw=1.1)
for pagos in (hoy, dif):
    a1.plot([duracion(pagos, I)], [-190], marker="^", ms=6.5, color=NEGRO, clip_on=False, zorder=5)
a1.text(7.5, 3900, "renta desde hoy", ha="left", va="center", fontsize=8.5)
a1.text(31, 1750, "renta diferida", ha="left", va="center", fontsize=8.5)
a1.plot([44], [3150], marker="^", ms=6.5, color=NEGRO); a1.text(46.5, 3150, "duración", ha="left", va="center", fontsize=8.5)
a1.set_xlim(-1, 62); a1.set_ylim(0, 4400); a1.set_xticks([0, 20, 40, 60]); a1.tick_params(axis="x", pad=9)
a1.set_xlabel("Años desde hoy"); a1.set_ylabel("Valor presente del pago"); eje_numeros(a1.yaxis, "$"); a1.grid(axis="x", visible=False)
a1.set_title("Pagos esperados y duración", fontsize=9)
tasas = np.linspace(0.02, 0.06, 81)
for pagos, ancho in ((dif, 2.0), (hoy, 1.3)):
    base, D = valor(pagos, I), duracion(pagos, I)
    a2.plot(100 * tasas, [100 * valor(pagos, i) / base for i in tasas], color=NEGRO, lw=ancho)
    a2.plot(100 * tasas, 100 * (1 - (tasas - I) * D / (1 + I)), color=OSCURO, lw=0.9, ls=GUIONES)
a2.set_xlim(2, 6); a2.set_ylim(40, 190); a2.set_xticks([2, 3, 4, 5, 6]); a2.set_yticks([50, 100, 150])
a2.set_xlabel("Tasa de interés (%)"); a2.set_ylabel("Valor (al 4 % = 100)")
a2.text(2.75, 166, "renta diferida", fontsize=8.5, ha="left", va="center"); a2.text(4.2, 109, "renta desde hoy", fontsize=8.5, ha="left", va="center")
a2.annotate("regla de la\nduración", xy=(5.62, 100 * (1 - 0.0162 * duracion(dif, I) / 1.04)), xytext=(3.0, 62), fontsize=8.5, ha="center", va="center", linespacing=1.1,
            arrowprops=dict(arrowstyle="-", color=NEGRO, lw=0.75, shrinkA=1, shrinkB=1))
a2.set_title("Valor según la tasa", fontsize=9)
salvar(fig, "cap10-sensibilidad")

# 2. Caminos de $1 invertido y el riesgo que no se reparte
fig, (a1, a2) = plt.subplots(1, 2, figsize=(ANCHO, 2.15), gridspec_kw={"wspace": 0.42})
años = np.arange(NPL + 1)
fino = np.linspace(0, NPL, 201)
acumulado = np.hstack([np.ones((len(FZ), 1)), np.exp(np.cumsum(FZ[:, :NPL], axis=1))])
for camino in acumulado[:25]:
    a1.plot(años, camino, color="#b0b0b0", lw=0.75)
a1.plot(fino, 1.04**fino, color=NEGRO, lw=2.0)
for p, estilo in ((5, GUIONES), (95, GUIONES)):
    a1.plot(fino, PchipInterpolator(años, np.percentile(acumulado, p, axis=0))(fino), color=NEGRO, lw=1.0, ls=estilo)
fondo = dict(facecolor="white", edgecolor="none", pad=1.0)      # opaco: la imprenta pide archivos sin transparencias
a1.text(16.2, 1.04**16.2 - 0.02, "media", fontsize=8.5, ha="center", va="center", bbox=fondo)
a1.text(12.2, 2.62, "95 %", fontsize=8.5, ha="center", va="center", bbox=fondo); a1.text(15.5, 1.12, "5 %", fontsize=8.5, ha="center", va="center", bbox=fondo)
a1.set_xlim(0, 20); a1.set_ylim(0.8, 3.6); a1.set_xticks([0, 5, 10, 15, 20]); a1.set_xlabel("Años"); a1.set_ylabel("Valor acumulado de \\$1")
a1.set_title("Veinticinco caminos posibles", fontsize=9)
n = np.logspace(0, 4, 161)
a2.plot(n, CAP * Ev(NPL) * np.sqrt(p20 * (1 - p20) / n), color=OSCURO, lw=1.3, ls=GUIONES)
a2.plot(n, np.sqrt(T_MOR / n + T_INT), color=NEGRO, lw=2.0)
a2.set_xscale("log"); a2.set_yscale("log"); a2.set_xlim(1, 10_000); a2.set_ylim(10, 3000)
a2.set_xticks([1, 10, 100, 1000, 10_000]); a2.set_yticks([10, 30, 100, 300, 1000, 3000]); a2.minorticks_off()
eje_numeros(a2.xaxis); eje_numeros(a2.yaxis, "$")
a2.text(120, 1350, "interés aleatorio", fontsize=8.5, ha="center", va="center"); a2.text(40, 105, "interés fijo", fontsize=8.5, ha="center", va="center", rotation=-33)
a2.set_xlabel("Número de pólizas"); a2.set_ylabel("Desviación estándar por póliza"); a2.set_title("Lo que reparte la cartera", fontsize=9)
salvar(fig, "cap10-reparto")

# 3. La pensionista que retira por su cuenta
fig, (a1, a2) = plt.subplots(1, 2, figsize=(ANCHO, 2.2), gridspec_kw={"wspace": 0.36})
k = np.arange(0, 36)
edades = X + k
fino = np.linspace(X, X + 35, 351)
curva = lambda p: np.maximum(PchipInterpolator(edades, np.percentile(SALDO[:, :36], p, axis=0))(fino), 0)
a1.fill_between(fino, curva(5), curva(95), color=CLARO, lw=0); a1.fill_between(fino, curva(25), curva(75), color="#a8a8a8", lw=0)
a1.plot(fino, curva(50), color=NEGRO, lw=1.8)
fijo = [float(PRIMA)]
for _ in k[1:]:
    fijo.append(max(fijo[-1] - RETIRO, 0) * (1 + I))
a1.plot(edades, fijo, color=NEGRO, lw=1.0, ls=GUIONES)
a1.set_xlim(65, 100); a1.set_ylim(0, 80_000); a1.set_xticks([65, 75, 85, 95]); eje_numeros(a1.yaxis, "$"); a1.set_yticks([0, 20_000, 40_000, 60_000, 80_000])
a1.set_xlabel("Edad"); a1.set_ylabel("Saldo del fondo"); a1.set_title("El fondo en 10,000 escenarios", fontsize=9)
a1.annotate("nueve de cada diez", xy=(88, float(curva(95)[230]) * 0.82), xytext=(88.5, 62_000), fontsize=8.5, ha="center", va="center",
            arrowprops=dict(arrowstyle="-", color=NEGRO, lw=0.75, shrinkA=1, shrinkB=1))
a1.annotate("la mitad", xy=(72, float(np.interp(72, fino, curva(30)))), xytext=(69.3, 13_000), fontsize=8.5, ha="center", va="center",
            arrowprops=dict(arrowstyle="-", color=NEGRO, lw=0.75, shrinkA=1, shrinkB=1))
cuenta = np.bincount(J, minlength=AÑOS + 2)[: AÑOS + 1] / len(J) * 100
a2.bar(X + np.arange(AÑOS + 1), cuenta, width=0.8, color=[NEGRO if j == JF else MEDIO for j in range(AÑOS + 1)], lw=0)
a2.set_xlim(75, 100.6); a2.set_xticks([75, 80, 85, 90, 95, 100]); a2.set_ylim(0, 13); a2.set_yticks([0, 4, 8, 12])
a2.annotate("con el 4 % fijo", xy=(X + JF + 0.3, cuenta[JF] + 0.15), xytext=(92.5, 11.3), fontsize=8.5, ha="center", va="center",
            arrowprops=dict(arrowstyle="-", color=NEGRO, lw=0.75, shrinkA=1, shrinkB=1))
a2.set_xlabel("Edad en que se acaba el fondo"); a2.set_ylabel("Escenarios (%)"); a2.grid(axis="x", visible=False)
a2.set_title("Cuándo se acaba el dinero", fontsize=9)
salvar(fig, "cap10-pensionista")

# 4. El costo por póliza de la cartera: sin riesgo de interés y con él
fig, (a1, a2) = plt.subplots(1, 2, figsize=(ANCHO, 1.9), gridspec_kw={"wspace": 0.12}, sharex=True)
cortes = np.arange(40_000, 110_001, 1_000)
for ax, s, titulo in ((a1, 0.0, "Solo el azar de los fallecimientos"), (a2, SIGMA, "Con rendimientos aleatorios")):
    costo = CARTERA[s]
    alturas, _ = np.histogram(costo, bins=cortes)
    ax.bar(cortes[:-1] + 500, alturas / alturas.max(), width=1000, color=MEDIO, lw=0)
    p = imp(f"car-{round(100 * s)}-p")
    ax.axvline(PRIMA, color=NEGRO, lw=0.9); ax.axvline(p, color=NEGRO, lw=1.1, ls=GUIONES)
    ax.text(PRIMA - 1200, 1.03, "prima", fontsize=8.5, ha="right", va="center")
    ax.text(p + 1500, 0.78, f"percentil 99.5 %:\n\\${p:,.0f}", fontsize=8.5, ha="left", va="center", linespacing=1.15)
    ax.set_xlim(40_000, 110_000); ax.set_ylim(0, 1.12); ax.set_yticks([]); ax.set_xticks([40_000, 60_000, 80_000, 100_000]); eje_numeros(ax.xaxis, "$")
    ax.spines["left"].set_visible(False); ax.grid(visible=False); ax.set_title(titulo, fontsize=9); ax.set_xlabel("Costo por póliza")
salvar(fig, "cap10-cartera")
print("figuras del capítulo 10 escritas")

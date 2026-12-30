"""Figuras del capítulo 7 en PDF vectorial, legibles en blanco y negro."""
import numpy as np

from cap07_numeros import AH_M, AH_T, C, PB0, PB1, PB2, PLAZO, P_M, P_T, RI_M, RI_T, T0, V_20, V_M, V_T, V_V, X
from comun import ANCHO, CLARO, GRIS, GUIONES, NEGRO, eje_numeros, preparar_figuras, salvar

plt = preparar_figuras()
OSCURO, MEDIO = "#4a4a4a", "#8c8c8c"

# 1. Dos maneras de mirar una póliza que lleva diez años en vigor
fig, ax = plt.subplots(figsize=(ANCHO, 2.0))
ax.axis("off"); ax.set_xlim(-1.6, 20.9); ax.set_ylim(-2.75, 1.75)
ax.plot([0, 20], [0, 0], color=NEGRO, lw=1.0)
for k in range(21):
    ax.plot([k, k], [-0.07, 0.07], color=NEGRO, lw=0.8)
    if k % 5 == 0:
        ax.text(k, -0.2, f"{X + k}", ha="center", va="top", fontsize=8.5)
for k in range(PLAZO):
    pasada = k < T0
    ax.annotate("", xy=(k, 0.12), xytext=(k, 0.8), arrowprops=dict(arrowstyle="-|>", color=MEDIO if pasada else NEGRO, lw=0.75 if pasada else 1.0, mutation_scale=7))
ax.plot([T0, T0], [-2.7, 1.7], color=NEGRO, lw=0.8, ls=(0, (2, 2)))
ax.text(T0 - 0.3, 1.5, "hoy", ha="right", va="center", fontsize=8.5, style="italic")
ax.text(4.5, 1.08, "diez primas cobradas", ha="center", fontsize=8.5, color=OSCURO); ax.text(15, 1.08, "primas por cobrar", ha="center", fontsize=8.5)
ax.annotate("", xy=(0.2, -0.95), xytext=(T0 - 0.35, -0.95), arrowprops=dict(arrowstyle="-|>", color=MEDIO, lw=1.2, mutation_scale=9))
ax.annotate("", xy=(19.8, -0.95), xytext=(T0 + 0.35, -0.95), arrowprops=dict(arrowstyle="-|>", color=NEGRO, lw=1.2, mutation_scale=9))
ax.text(T0 / 2, -1.2, "hacia atrás:\nlo cobrado menos lo pagado,\ncon sus intereses", ha="center", va="top", fontsize=8.5, color=OSCURO, linespacing=1.15)
ax.text(T0 + (PLAZO - T0) / 2, -1.2, "hacia adelante:\nlo que falta por pagar\nmenos lo que falta por cobrar", ha="center", va="top", fontsize=8.5, linespacing=1.15)
ax.text(-0.5, 0.0, "Edad", ha="right", va="center", fontsize=8.5)
salvar(fig, "cap07-miradas")

# 2. La reserva a lo largo de la vida de tres seguros
fig, (a1, a2) = plt.subplots(1, 2, figsize=(ANCHO, 2.3), gridspec_kw={"wspace": 0.34})
t = np.arange(PLAZO + 1)
a1.bar(t, V_T, width=0.72, color=CLARO, lw=0); a1.bar([T0], [V_T[T0]], width=0.72, color=OSCURO, lw=0)
a1.annotate(f"a los 10 años:\n${V_T[T0]:,.0f}", xy=(T0, V_T[T0] * 0.62), xytext=(4.3, 1150), fontsize=8.5, ha="center", linespacing=1.1, arrowprops=dict(arrowstyle="-", color=GRIS, lw=0.8))
a1.annotate(f"máximo: ${V_T.max():,.0f}", xy=(V_T.argmax(), V_T.max()), xytext=(15.2, 1420), fontsize=8.5, ha="center", arrowprops=dict(arrowstyle="-", color=GRIS, lw=0.8))
a1.set_title("Temporal a 20 años", fontsize=9); a1.set_xlabel("Años desde la emisión"); a1.set_ylabel("Reserva"); a1.set_xticks([0, 5, 10, 15, 20]); a1.set_xlim(-0.7, 20.7); a1.set_ylim(0, 1550)
a1.grid(axis="x", visible=False); eje_numeros(a1.yaxis, "$")
edad = X + np.arange(len(V_V) - 1)                   # hasta los 104 años: el último año termina con el pago del capital
a2.plot(edad, V_V[:-1] / 1e3, color=NEGRO); a2.plot(edad, V_20[:-1] / 1e3, color=NEGRO, ls=GUIONES, lw=1.2); a2.plot(X + t, V_M / 1e3, color=MEDIO, lw=2.0)
a2.text(48.5, 70, "mixto a\n20 años", fontsize=8.5, ha="center", va="center", color=OSCURO, linespacing=1.1)
a2.annotate("vida entera,\n20 primas", xy=(69, V_20[29] / 1e3), xytext=(80, 72), fontsize=8.5, ha="center", va="center", linespacing=1.1, arrowprops=dict(arrowstyle="-", color=GRIS, lw=0.8))
a2.annotate("vida entera", xy=(76, V_V[36] / 1e3), xytext=(89, 22), fontsize=8.5, ha="center", arrowprops=dict(arrowstyle="-", color=GRIS, lw=0.8))
a2.set_title("Mixto y vida entera", fontsize=9); a2.set_xlabel("Edad"); a2.set_ylabel("Reserva (miles de $)"); a2.set_xlim(40, 105); a2.set_ylim(0, 84); a2.set_xticks([40, 60, 80, 100]); a2.set_yticks([0, 20, 40, 60, 80])
salvar(fig, "cap07-reservas")

# 3. La prima nivelada, separada en ahorro y riesgo
fig, (a1, a2) = plt.subplots(1, 2, figsize=(ANCHO, 2.3), gridspec_kw={"wspace": 0.36})
anio = np.arange(1, PLAZO + 1)
for ax, ah, ri, P, titulo in ((a1, AH_T, RI_T, P_T, "Temporal"), (a2, AH_M, RI_M, P_M, "Mixto")):
    ax.bar(anio, ri, width=0.72, color=OSCURO, lw=0)
    ax.bar(anio, np.maximum(ah, 0), bottom=ri, width=0.72, color=CLARO, lw=0)
    ax.bar(anio, np.minimum(ah, 0), width=0.72, color=CLARO, lw=0, hatch="////", edgecolor=MEDIO)
    ax.axhline(0, color=NEGRO, lw=0.8); ax.plot([0.4, 20.6], [P, P], color=NEGRO, lw=1.2, ls=(0, (2, 2)))
    ax.set_title(titulo, fontsize=9); ax.set_xlabel("Año de la póliza"); ax.set_xticks([1, 5, 10, 15, 20]); ax.set_xlim(0.2, 20.8); ax.grid(axis="x", visible=False); eje_numeros(ax.yaxis, "$")
a1.set_ylabel("Partes de la prima anual"); a1.set_ylim(-420, 700)
a1.annotate("riesgo", xy=(16, RI_T[15] * 0.55), xytext=(11.3, 520), fontsize=8.5, ha="center", arrowprops=dict(arrowstyle="-", color=GRIS, lw=0.8))
a1.annotate("ahorro", xy=(3, RI_T[2] + AH_T[2] * 0.5), xytext=(4.2, 420), fontsize=8.5, ha="center", arrowprops=dict(arrowstyle="-", color=GRIS, lw=0.8))
a1.annotate("ahorro negativo:\nse gasta la reserva", xy=(17, AH_T[16] * 0.6), xytext=(8.0, -300), fontsize=8.5, ha="center", va="center", linespacing=1.1, arrowprops=dict(arrowstyle="-", color=GRIS, lw=0.8))
a1.text(1.0, P_T + 16, f"prima: ${P_T:,.0f}", fontsize=8.5, ha="left", va="bottom")
a2.set_ylim(0, 3200)
a2.text(10.5, 1400, "ahorro", fontsize=8.5, ha="center"); a2.annotate("riesgo", xy=(15, RI_M[14] * 0.6), xytext=(15, 640), fontsize=8.5, ha="center", arrowprops=dict(arrowstyle="-", color=GRIS, lw=0.8))
a2.text(1.0, P_M + 60, f"prima: ${P_M:,.0f}", fontsize=8.5, ha="left", va="bottom")
salvar(fig, "cap07-partes")

# 4. La prueba de beneficio con tres reservas distintas: cambia cuándo aparece el resultado, no su valor
fig, ejes = plt.subplots(1, 3, figsize=(ANCHO, 2.15), sharey=True, gridspec_kw={"wspace": 0.12})
for ax, pb, titulo in zip(ejes, (PB0, PB1, PB2), ("Sin reservas", "Con la reserva\nde prima pura", "Con la reserva\nde prima bruta")):
    ax.bar(anio, pb["firma"], width=0.72, color=[OSCURO if f >= 0 else MEDIO for f in pb["firma"]], lw=0); ax.axhline(0, color=NEGRO, lw=0.8)
    ax.set_title(titulo, fontsize=9); ax.set_xlabel("Año de la póliza"); ax.set_xticks([1, 5, 10, 15, 20]); ax.set_xlim(0.2, 20.8); ax.set_ylim(-320, 220); ax.grid(axis="x", visible=False)
ejes[0].set_ylabel("Resultado esperado"); eje_numeros(ejes[0].yaxis, "$")
salvar(fig, "cap07-beneficio")
print("figuras del capítulo 7 listas")

"""Figuras del capítulo 6 en PDF vectorial, legibles en blanco y negro."""
import numpy as np

from cap06_numeros import C, FONDO, L_t, L_v, NAT, PB, PLAZO, P_T, X, k_eq
from comun import ANCHO, CLARO, GRIS, GUIONES, NEGRO, eje_numeros, preparar_figuras, salvar

plt = preparar_figuras()
OSCURO, MEDIO = "#4a4a4a", "#8c8c8c"

# 1. Línea de tiempo: primas mientras vive, capital al final del año del fallecimiento
fig, ax = plt.subplots(figsize=(ANCHO, 1.6))
ax.axis("off"); ax.set_xlim(-1.6, 20.9); ax.set_ylim(-1.75, 1.6)
ax.plot([0, 20], [0, 0], color=NEGRO, lw=1.0)
FALLECE = 8                                            # ejemplo: el fallecimiento ocurre en el año 8
for k in range(21):
    ax.plot([k, k], [-0.07, 0.07], color=NEGRO, lw=0.8)
    if k % 5 == 0:
        ax.text(k, -0.2, f"{X + k}", ha="center", va="top", fontsize=8.5)
for k in range(PLAZO):
    paga = k < FALLECE
    ax.annotate("", xy=(k, 0.12), xytext=(k, 0.95), arrowprops=dict(arrowstyle="-|>", color=NEGRO if paga else MEDIO, lw=1.0 if paga else 0.75, ls="-" if paga else (0, (2, 2)), mutation_scale=7))
ax.text(3.5, 1.2, "ocho primas pagadas", ha="center", fontsize=8.5); ax.text(13.5, 1.2, "primas que ya no se pagan", ha="center", fontsize=8.5, color=OSCURO)
ax.plot([FALLECE - 0.5], [0], marker="x", ms=6, mew=1.6, color=NEGRO)
ax.text(FALLECE - 0.28, -0.62, "fallecimiento", ha="right", va="top", fontsize=8.5, style="italic")
ax.annotate("", xy=(FALLECE, -1.55), xytext=(FALLECE, -0.72), arrowprops=dict(arrowstyle="-|>", color=NEGRO, lw=1.6, mutation_scale=9))
ax.plot([FALLECE, FALLECE], [-0.72, -0.08], color=NEGRO, lw=1.6)
ax.text(FALLECE + 0.4, -1.2, "capital, al final del año del fallecimiento", ha="left", va="center", fontsize=8.5)
ax.text(-0.5, 0.0, "Edad", ha="right", va="center", fontsize=8.5)
salvar(fig, "cap06-tiempo")

# 2. Prima natural y prima nivelada del temporal del caso
fig, ax = plt.subplots(figsize=(ANCHO, 2.15))
edad = X + np.arange(PLAZO)
ax.bar(edad, NAT, width=0.72, color=CLARO, lw=0)
ax.bar(edad, np.minimum(NAT, P_T), width=0.72, color=MEDIO, lw=0)
ax.plot([X - 0.6, X + PLAZO - 0.4], [P_T, P_T], color=NEGRO, lw=1.5)
ax.text(X + 4.6, P_T + 14, f"prima nivelada: ${P_T:.0f}", ha="center", va="bottom", fontsize=8.5)
ax.annotate("prima natural: el costo\ndel riesgo de cada año", xy=(X + 14, NAT[14] * 0.99), xytext=(X + 9.0, 500), fontsize=8.5, ha="center", arrowprops=dict(arrowstyle="-", color=GRIS, lw=0.8))
ax.annotate("aquí se paga\nde más", xy=(X + 1, (NAT[1] + P_T) / 2), xytext=(X + 1.2, 400), fontsize=8.5, ha="center", arrowprops=dict(arrowstyle="-", color=GRIS, lw=0.8))
ax.annotate("aquí, de menos", xy=(X + 18, (NAT[18] + P_T) / 2), xytext=(X + 15.3, 615), fontsize=8.5, ha="center", arrowprops=dict(arrowstyle="-", color=GRIS, lw=0.8))
ax.set_xlim(X - 0.7, X + PLAZO - 0.3); ax.set_ylim(0, 660); ax.set_xticks(range(X, X + PLAZO, 2)); ax.set_xlabel("Edad al principio del año"); ax.set_ylabel("Prima del año"); ax.grid(axis="x", visible=False)
eje_numeros(ax.yaxis, "$")
salvar(fig, "cap06-natural")

# 3. Pérdida del asegurador según el año del fallecimiento
fig, (a1, a2) = plt.subplots(1, 2, figsize=(ANCHO, 2.35), gridspec_kw={"wspace": 0.34})
edad = X + np.arange(len(L_v) - 1)
a1.fill_between(edad, L_v[:-1] / 1000, 0, where=L_v[:-1] > 0, step="post", color=MEDIO, lw=0)
a1.fill_between(edad, L_v[:-1] / 1000, 0, where=L_v[:-1] <= 0, step="post", color=CLARO, lw=0)
a1.step(edad, L_v[:-1] / 1000, where="post", color=NEGRO, lw=1.2); a1.axhline(0, color=NEGRO, lw=0.8)
a1.text(47, 30, "pierde", fontsize=8.5, color="white", ha="center"); a1.text(98, -6.3, "gana", fontsize=8.5, ha="center", va="center")
a1.annotate(f"desde los {X + k_eq} años\nno hay pérdida", xy=(X + k_eq, 0), xytext=(84, 42), fontsize=8.5, ha="center", arrowprops=dict(arrowstyle="-", color=GRIS, lw=0.8))
a1.set_title("Vida entera", fontsize=9); a1.set_xlim(40, 105); a1.set_ylim(-25, 80); a1.set_xticks([40, 60, 80, 100]); a1.set_xlabel("Edad al fallecer"); a1.set_ylabel("Pérdida (miles de $)")
edad = X + np.arange(PLAZO)
a2.fill_between(np.append(edad, X + PLAZO), np.append(L_t[:-1], L_t[-2]) / 1000, 0, step="post", color=MEDIO, lw=0)
a2.step(np.append(edad, X + PLAZO), np.append(L_t[:-1], L_t[-2]) / 1000, where="post", color=NEGRO, lw=1.2)
a2.fill_between([X + PLAZO, 80], [L_t[-1] / 1000] * 2, 0, color=CLARO, lw=0); a2.plot([X + PLAZO, 80], [L_t[-1] / 1000] * 2, color=NEGRO, lw=1.2); a2.axhline(0, color=NEGRO, lw=0.8)
a2.text(49.5, 22, "pierde", fontsize=8.5, color="white", ha="center")
a2.annotate(f"si llega vivo a los 60\ngana ${-L_t[-1]:,.0f}", xy=(70, L_t[-1] / 1000), xytext=(69.5, 34), fontsize=8.5, ha="center", arrowprops=dict(arrowstyle="-", color=GRIS, lw=0.8))
a2.set_title("Temporal a 20 años", fontsize=9); a2.set_xlim(40, 80); a2.set_ylim(-25, 80); a2.set_xticks([40, 50, 60, 70, 80]); a2.set_xlabel("Edad al fallecer")
salvar(fig, "cap06-perdida")

# 4. Prueba de beneficio: flujo esperado de cada año y fondo acumulado, por póliza emitida
fig, (a1, a2) = plt.subplots(1, 2, figsize=(ANCHO, 2.25), gridspec_kw={"wspace": 0.36})
anio = np.arange(1, PLAZO + 1)
a1.bar(anio, PB["firma"], width=0.72, color=[OSCURO if f >= 0 else MEDIO for f in PB["firma"]], lw=0); a1.axhline(0, color=NEGRO, lw=0.8)
a1.set_title("Flujo esperado de cada año", fontsize=9); a1.set_xlabel("Año de la póliza"); a1.set_ylabel("Por póliza emitida"); a1.set_xticks([1, 5, 10, 15, 20]); a1.set_xlim(0.2, 20.8); a1.set_ylim(-320, 220); a1.grid(axis="x", visible=False)
eje_numeros(a1.yaxis, "$")
a2.plot(np.append(0, anio), np.append(0, FONDO), color=NEGRO, marker="o", ms=2.6); a2.axhline(0, color=NEGRO, lw=0.8)
a2.annotate(f"máximo: ${FONDO.max():,.0f}", xy=(FONDO.argmax() + 1, FONDO.max()), xytext=(8.3, 1790), fontsize=8.5, ha="center", arrowprops=dict(arrowstyle="-", color=GRIS, lw=0.8))
a2.annotate(f"queda al final: ${FONDO[-1]:,.0f}", xy=(20, FONDO[-1]), xytext=(13.2, 330), fontsize=8.5, ha="center", arrowprops=dict(arrowstyle="-", color=GRIS, lw=0.8))
a2.set_title("Fondo acumulado, al 5 %", fontsize=9); a2.set_xlabel("Año de la póliza"); a2.set_xticks([0, 5, 10, 15, 20]); a2.set_xlim(0, 20.6); a2.set_ylim(-320, 2000)
eje_numeros(a2.yaxis, "$")
salvar(fig, "cap06-beneficio")
print("figuras del capítulo 6 listas")

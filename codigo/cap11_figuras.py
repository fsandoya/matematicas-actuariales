"""Figuras del capítulo 11 en PDF vectorial, legibles en blanco y negro."""
import numpy as np

from cap07_numeros import PB1, V_T
from cap11_numeros import MED, PLAZO, imp, vig
from comun import ANCHO, CLARO, GRIS, GUIONES, NEGRO, eje_numeros, preparar_figuras, salvar

plt = preparar_figuras()
OSCURO, MEDIO = "#4a4a4a", "#8c8c8c"
t = np.arange(PLAZO + 1)
anio = np.arange(1, PLAZO + 1)

# 1. El pasivo de la póliza según la norma y el año en que aparece el beneficio
fig, (a1, a2) = plt.subplots(1, 2, figsize=(ANCHO, 2.3), gridspec_kw={"wspace": 0.36})
a1.axhline(0, color=NEGRO, lw=0.8)
a1.plot(t, vig * V_T, color=MEDIO, lw=2.4)
a1.plot(t, MED.ME, color=NEGRO, lw=0.9, ls=GUIONES)
a1.plot(t, MED.pasivo, color=NEGRO, lw=1.7)
a1.annotate("reserva de\nprima pura", xy=(8, (vig * V_T)[8]), xytext=(5.6, 1490), fontsize=8.5, ha="center", va="center", linespacing=1.1, arrowprops=dict(arrowstyle="-", color=GRIS, lw=0.8))
a1.annotate("pasivo de\nla NIIF 17", xy=(15.5, MED.pasivo[15] - 25), xytext=(17.3, 1520), fontsize=8.5, ha="center", va="center", linespacing=1.1, arrowprops=dict(arrowstyle="-", color=GRIS, lw=0.8))
a1.annotate("mejor\nestimación", xy=(9, MED.ME[9]), xytext=(12.6, -260), fontsize=8.5, ha="center", va="center", linespacing=1.1, arrowprops=dict(arrowstyle="-", color=GRIS, lw=0.8))
a1.set_xlim(0, 20); a1.set_ylim(-650, 1750); a1.set_xticks([0, 5, 10, 15, 20]); a1.set_yticks([-500, 0, 500, 1000, 1500])
a1.set_xlabel("Años desde la emisión"); a1.set_ylabel("Por póliza emitida"); eje_numeros(a1.yaxis, "$"); a1.grid(axis="x", visible=False)
a1.set_title("Lo que debe la póliza", fontsize=9)
a2.bar(anio - 0.2, PB1["firma"], width=0.4, color=CLARO, lw=0)
a2.bar(anio + 0.2, MED.resultado[1:], width=0.4, color=OSCURO, lw=0)
a2.axhline(0, color=NEGRO, lw=0.8)
a2.annotate("con la reserva\nde prima pura", xy=(0.8, -150), xytext=(7.6, -150), fontsize=8.5, ha="center", va="center", linespacing=1.1, arrowprops=dict(arrowstyle="-", color=GRIS, lw=0.8))
a2.annotate("con la\nNIIF 17", xy=(13.2, MED.resultado[13] * 0.5), xytext=(13.2, -75), fontsize=8.5, ha="center", va="center", linespacing=1.1, arrowprops=dict(arrowstyle="-", color=GRIS, lw=0.8))
a2.set_xlim(0.2, 20.8); a2.set_ylim(-270, 110); a2.set_xticks([1, 5, 10, 15, 20]); a2.set_yticks([-200, -100, 0, 100])
a2.set_xlabel("Año de la póliza"); a2.set_ylabel("Resultado esperado"); eje_numeros(a2.yaxis, "$"); a2.grid(axis="x", visible=False)
a2.set_title("Cuándo aparece el beneficio", fontsize=9)
salvar(fig, "cap11-medicion")

# 2. El balance a valores actuales y el capital por riesgos
fig, (a1, a2) = plt.subplots(1, 2, figsize=(ANCHO, 2.25), gridspec_kw={"wspace": 0.62, "width_ratios": [1.22, 1.0]})
activos, me, mr, fp, cs = imp("activos"), imp("me-total"), imp("mr"), imp("fp"), imp("cs")
a1.bar([0], [activos], width=0.7, color=CLARO, lw=0)
X2 = 1.55
a1.bar([X2], [me], width=0.7, color=MEDIO, lw=0)
a1.bar([X2], [mr], bottom=[me], width=0.7, color=NEGRO, lw=0)
a1.bar([X2], [fp], bottom=[me + mr], width=0.7, color="white", edgecolor=NEGRO, lw=0.9)
a1.bar([X2], [cs], bottom=[me + mr], width=0.7, color="white", edgecolor=NEGRO, lw=0.9, hatch="/////")
a1.text(0, activos + 1.5, f"{activos:.2f}", ha="center", va="bottom", fontsize=8.5)
linea = dict(arrowstyle="-", color=GRIS, lw=0.8, shrinkA=2, shrinkB=0)
a1.text(X2 + 0.52, me / 2, f"mejor estimación:\n{me:.2f}", ha="left", va="center", fontsize=8.5, linespacing=1.15)
a1.annotate(f"margen de riesgo:\n{mr:.2f}", xy=(X2 + 0.35, me + mr / 2), xytext=(X2 + 0.52, me - 7), ha="left", va="center", fontsize=8.5, linespacing=1.15, arrowprops=linea)
a1.annotate(f"fondos propios:\n{fp:.2f}", xy=(X2 + 0.35, me + mr + fp - 1.2), xytext=(X2 + 0.52, activos + 7), ha="left", va="center", fontsize=8.5, linespacing=1.15, arrowprops=linea)
a1.set_xlim(-0.6, 4.25); a1.set_ylim(0, 76); a1.set_xticks([0, X2]); a1.set_xticklabels(["activos", "obligaciones\ny capital"], fontsize=8.5, linespacing=1.1)
a1.set_yticks([0, 20, 40, 60]); a1.set_ylabel("Millones de dólares"); a1.grid(axis="x", visible=False); a1.tick_params(axis="x", length=0)
a1.set_title("El balance a valores actuales", fontsize=9)
riesgos = [("mortalidad", imp("cs-mort"), MEDIO), ("longevidad", imp("cs-long"), MEDIO), ("tasa de\ninterés", imp("cs-int"), MEDIO), ("los tres\njuntos", cs, NEGRO)]
alturas = (3.2, 2.2, 1.2, -0.15)
for y, (nombre, valor_, color) in zip(alturas, riesgos):
    a2.barh([y], [valor_], height=0.62, color=color, lw=0)
    a2.text(valor_ + 0.2, y, f"{valor_:.2f}", ha="left", va="center", fontsize=8.5)
a2.plot([0, imp("cs-suma")], [0.53, 0.53], color=NEGRO, lw=0.8, ls=GUIONES)
a2.text(imp("cs-suma"), 0.62, f"suma: {imp('cs-suma'):.2f}", ha="right", va="bottom", fontsize=8.5)
a2.set_xlim(0, 10.4); a2.set_ylim(-0.7, 3.75); a2.set_yticks(alturas); a2.set_yticklabels([r[0] for r in riesgos], fontsize=8.5, linespacing=1.1)
a2.set_xticks([0, 2, 4, 6, 8, 10]); a2.set_xlabel("Millones de dólares"); a2.grid(axis="y", visible=False); a2.tick_params(axis="y", length=0)
a2.set_title("El capital, riesgo por riesgo", fontsize=9)
salvar(fig, "cap11-capital")
print("figuras del capítulo 11 escritas")

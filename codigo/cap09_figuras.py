"""Figuras del capítulo 9 en PDF vectorial, legibles en blanco y negro."""
import numpy as np
from matplotlib.patches import FancyBboxPatch
from scipy.interpolate import PchipInterpolator

from cap09_numeros import DH, EULER, H, MU, exacta
from comun import ANCHO, CLARO, GRIS, GUIONES, NEGRO, eje_log, eje_numeros, preparar_figuras, salvar
from estados import tasa_invalidez, tasa_rotacion

plt = preparar_figuras()
plt.rcParams["mathtext.cal"] = "TeX Gyre Pagella:italic"       # sin esta línea matplotlib busca una letra caligráfica que no usamos
OSCURO, MEDIO = "#4a4a4a", "#8c8c8c"
linea = dict(arrowstyle="-", color=GRIS, lw=0.8)

# 1. Las tasas de las tres causas y lo que ha sido del grupo de trabajadores
fig, (a1, a2) = plt.subplots(1, 2, figsize=(ANCHO, 2.15), gridspec_kw={"wspace": 0.32})
edades = np.arange(27, 65)
fino = np.linspace(27, 64, 371)
suave = lambda y: np.exp(PchipInterpolator(edades, np.log(y))(fino))
fal, inv, rot = (1000 * np.array([float(f(int(x))) for x in edades]) for f in (H.q, tasa_invalidez, tasa_rotacion))
a1.plot(fino, suave(rot), color=NEGRO, lw=2.0); a1.plot(fino, suave(fal), color=OSCURO, lw=1.2); a1.plot(fino, suave(inv), color=MEDIO, lw=1.8, ls=GUIONES)
a1.text(41, 44, "rotación", fontsize=8.5, ha="left", va="center"); a1.text(46.5, 5.4, "fallecimiento", fontsize=8.5, ha="center", va="center", rotation=22)
a1.text(52, 1.55, "invalidez", fontsize=8.5, ha="center", va="center", rotation=31)
eje_log(a1, [0.5, 1, 2, 5, 10, 20, 50, 100]); a1.set_ylim(0.3, 110); a1.set_xlim(27, 64); a1.set_xticks([30, 40, 50, 60])
a1.set_title("Tasa anual de cada causa", fontsize=9); a1.set_xlabel("Edad"); a1.set_ylabel("Por mil (escala logarítmica)")
x = np.arange(27, 66)
f2 = np.linspace(27, 65, 381)
acum = lambda j: np.concatenate([[0.0], np.cumsum([DH.d(j, int(y)) for y in x[:-1]])]) / 1000      # en porcentaje del grupo inicial
capas = (("siguen", np.array([DH.l(int(y)) for y in x]) / 1000, OSCURO), ("rot", acum("rot"), CLARO), ("inv", acum("inv"), MEDIO), ("fal", acum("fal"), "#bdbdbd"))
base = np.zeros_like(f2)
centro = {}
for nombre, capa, color in capas:
    s = PchipInterpolator(x, capa)(f2)
    a2.fill_between(f2, base, base + s, color=color, lw=0); a2.plot(f2, base + s, color="white", lw=0.8)
    centro[nombre] = lambda edad, b=base.copy(), s=s: float(np.interp(edad, f2, b + s / 2))
    base = base + s
a2.text(36, 26, "siguen en\nla empresa", fontsize=8.5, ha="center", va="center", color="white", linespacing=1.1)
a2.text(53, 52, "se fueron", fontsize=8.5, ha="center", va="center")
hilo = dict(arrowstyle="-", color=NEGRO, lw=0.75, shrinkA=1, shrinkB=0)
a2.annotate("fallecieron", xy=(63.3, centro["fal"](63.3)), xytext=(48, 89), fontsize=8.5, ha="right", va="center", arrowprops=hilo)
a2.annotate("quedaron inválidos", xy=(63.3, centro["inv"](63.3)), xytext=(57, 75), fontsize=8.5, ha="right", va="center", arrowprops=hilo)
a2.set_xlabel("Edad"); a2.set_ylabel("Porcentaje del grupo"); a2.set_xlim(27, 65); a2.set_ylim(0, 100); a2.set_xticks([30, 40, 50, 60]); a2.grid(visible=False)
a2.set_title("Qué ha sido del grupo", fontsize=9)
salvar(fig, "cap09-causas")

# 2. Dos modelos de varios estados: invalidez permanente y enfermedad con recuperación
fig, ejes = plt.subplots(1, 2, figsize=(ANCHO, 1.7), gridspec_kw={"wspace": 0.12})
AN, AL = 2.75, 0.8
flecha = dict(arrowstyle="-|>", color=NEGRO, lw=1.0, mutation_scale=9, shrinkA=0, shrinkB=0)
X0, X1 = 1.45, 5.75                                  # centros de las dos cajas de arriba
for ax, (uno, dos, vuelve) in zip(ejes, (("Activo", "Inválido", False), ("Sano", "Enfermo", True))):
    ax.axis("off"); ax.set_xlim(0, 7.2); ax.set_ylim(0, 3.5)
    cajas = {0: (X0, 2.8, uno, CLARO), 1: (X1, 2.8, dos, "white"), 2: (3.6, 0.6, "Fallecido", "white")}
    for n, (cx, cy, nombre, fondo) in cajas.items():
        ax.add_patch(FancyBboxPatch((cx - AN / 2, cy - AL / 2), AN, AL, boxstyle="round,pad=0.02,rounding_size=0.12", fc=fondo, ec=NEGRO, lw=0.9))
        ax.text(cx, cy, f"{n}  {nombre}", ha="center", va="center", fontsize=9)
    sube = 0.16 if vuelve else 0.0
    ax.annotate("", xy=(X1 - AN / 2 - 0.06, 2.8 + sube), xytext=(X0 + AN / 2 + 0.06, 2.8 + sube), arrowprops=flecha)
    ax.text(3.6, 2.8 + sube + 0.25, r"$\mu^{01}_x$", ha="center", va="center", fontsize=9)
    if vuelve:
        ax.annotate("", xy=(X0 + AN / 2 + 0.06, 2.8 - sube), xytext=(X1 - AN / 2 - 0.06, 2.8 - sube), arrowprops=flecha)
        ax.text(3.6, 2.8 - sube - 0.27, r"$\mu^{10}_x$", ha="center", va="center", fontsize=9)
    ax.annotate("", xy=(3.6 - 0.55, 0.6 + AL / 2 + 0.06), xytext=(X0, 2.8 - AL / 2 - 0.06), arrowprops=flecha)
    ax.annotate("", xy=(3.6 + 0.55, 0.6 + AL / 2 + 0.06), xytext=(X1, 2.8 - AL / 2 - 0.06), arrowprops=flecha)
    ax.text(1.75, 1.55, r"$\mu^{02}_x$", ha="center", va="center", fontsize=9); ax.text(5.45, 1.55, r"$\mu^{12}_x$", ha="center", va="center", fontsize=9)
salvar(fig, "cap09-estados")

# 3. La probabilidad de estar enfermo: solución exacta y soluciones por pasos
fig, ax = plt.subplots(figsize=(ANCHO * 0.74, 1.95))
T = 3
t = np.linspace(0, T, 301)
ax.plot(t, [100 * exacta(MU, s)[0, 1] for s in t], color=NEGRO, lw=1.6)
ax.plot(np.arange(0, T * 12 + 1) / 12, 100 * EULER[12][: T * 12 + 1, 1], color=MEDIO, lw=1.2, ls=GUIONES)
ax.plot(np.arange(0, T * 2 + 1) / 2, 100 * EULER[2][: T * 2 + 1, 1], color=OSCURO, lw=0.9, marker="o", ms=4.5, mfc="white", mew=1.0)
ax.annotate("pasos de medio año", xy=(0.5, 100 * EULER[2][1, 1]), xytext=(1.05, 3.1), fontsize=8.5, ha="left", va="center", arrowprops=linea)
ax.annotate("pasos de un mes", xy=(0.42, 100 * EULER[12][5, 1]), xytext=(1.05, 2.3), fontsize=8.5, ha="left", va="center", arrowprops=linea)
ax.annotate("solución exacta", xy=(0.3, 100 * exacta(MU, 0.3)[0, 1]), xytext=(1.05, 1.5), fontsize=8.5, ha="left", va="center", arrowprops=linea)
ax.set_xlabel("Años desde hoy"); ax.set_ylabel("Probabilidad (%)"); ax.set_xlim(0, T); ax.set_ylim(0, 5.5); ax.set_xticks([0, 1, 2, 3])
salvar(fig, "cap09-euler")
print("figuras del capítulo 9 escritas")

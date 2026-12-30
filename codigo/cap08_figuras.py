"""Figuras del capítulo 8 en PDF vectorial, legibles en blanco y negro."""
import numpy as np
from matplotlib.patches import FancyBboxPatch
from scipy.interpolate import PchipInterpolator

from cap08_numeros import B_REV, B_SOLA, B_ULT, C, ESTADOS, H, I, M, PEN, REV, XE, YE, pension
from comun import ANCHO, CLARO, GRIS, GUIONES, NEGRO, eje_numeros, preparar_figuras, salvar
from dosvidas import Pareja

plt = preparar_figuras()
OSCURO, MEDIO = "#4a4a4a", "#8c8c8c"

# 1. Los cuatro estados de una pareja y los pasos posibles entre ellos
fig, ax = plt.subplots(figsize=(ANCHO, 1.75))
ax.axis("off"); ax.set_xlim(0, 10.4); ax.set_ylim(0, 3.5)
dos, ella, el, nadie = (100 * p for p in ESTADOS(PEN, 20))
CAJAS = {"dos": (1.45, 1.75, "Viven los dos", dos, CLARO), "ella": (5.2, 2.8, "Solo vive ella", ella, "white"), "el": (5.2, 0.7, "Solo vive él", el, "white"),
         "nadie": (8.95, 1.75, "No vive ninguno", nadie, "white")}
AN, AL = 2.75, 0.95
for x, y, nombre, p, fondo in CAJAS.values():
    ax.add_patch(FancyBboxPatch((x - AN / 2, y - AL / 2), AN, AL, boxstyle="round,pad=0.02,rounding_size=0.12", fc=fondo, ec=NEGRO, lw=0.9))
    ax.text(x, y + 0.17, nombre, ha="center", va="center", fontsize=9)
    ax.text(x, y - 0.22, f"{p:.1f} %", ha="center", va="center", fontsize=8.5, color=OSCURO)
flecha = dict(arrowstyle="-|>", color=NEGRO, lw=1.0, mutation_scale=9, shrinkA=0, shrinkB=0)
for (a, b, texto, sale, llega, dx, dy, ha) in (("dos", "ella", "fallece él", 0.22, 0.0, -0.2, 0.2, "right"), ("dos", "el", "fallece ella", -0.22, 0.0, -0.2, -0.2, "right"),
                                               ("ella", "nadie", "fallece ella", 0.0, 0.22, 0.2, 0.2, "left"), ("el", "nadie", "fallece él", 0.0, -0.22, 0.2, -0.2, "left")):
    (x0, y0), (x1, y1) = CAJAS[a][:2], CAJAS[b][:2]
    ax.annotate("", xy=(x1 - AN / 2 - 0.06, y1 + llega), xytext=(x0 + AN / 2 + 0.06, y0 + sale), arrowprops=flecha)
    ax.text((x0 + x1) / 2 + dx, (y0 + sale + y1 + llega) / 2 + dy, texto, ha=ha, va="center", fontsize=8.5, style="italic")
salvar(fig, "cap08-estados")

# 2. Supervivencia de cada uno, de los dos y de alguno; y reparto de los cuatro estados en el tiempo
fig, (a1, a2) = plt.subplots(1, 2, figsize=(ANCHO, 2.35), gridspec_kw={"wspace": 0.3})
t = np.arange(0, 41)
fino = np.linspace(0, 40, 401)
suave = lambda estado: PchipInterpolator(t, [100 * PEN.prob(estado, int(k)) for k in t])(fino)
a1.plot(fino, suave("u"), color=NEGRO, lw=2.0); a1.plot(fino, suave("x"), color=OSCURO, lw=1.1); a1.plot(fino, suave("y"), color=OSCURO, lw=1.1, ls=GUIONES); a1.plot(fino, suave("xy"), color=MEDIO, lw=2.0)
sobre = dict(fontsize=8.5, ha="center", va="center", bbox=dict(boxstyle="square,pad=0.12", fc="white", ec="none"))
for estado, texto, donde in (("x", "ella", 17), ("y", "él", 19.5)):
    a1.text(donde, float(PchipInterpolator(t, [100 * PEN.prob(estado, int(k)) for k in t])(donde)), texto, **sobre)
a1.annotate("alguno", xy=(26, 100 * PEN.prob("u", 26)), xytext=(33, 74), fontsize=8.5, ha="center", va="center", arrowprops=dict(arrowstyle="-", color=GRIS, lw=0.8))
a1.annotate("los dos", xy=(13, 100 * PEN.prob("xy", 13)), xytext=(7, 22), fontsize=8.5, ha="center", va="center", arrowprops=dict(arrowstyle="-", color=GRIS, lw=0.8))
a1.set_title("Probabilidad de seguir con vida", fontsize=9); a1.set_xlabel("Años desde hoy"); a1.set_ylabel("Probabilidad (%)"); a1.set_xlim(0, 40); a1.set_ylim(0, 102); a1.set_xticks([0, 10, 20, 30, 40])
base = np.zeros_like(fino)
for capa, color in zip((suave("xy"), suave("y|x"), suave("x|y")), (OSCURO, "#a6a6a6", CLARO)):
    a2.fill_between(fino, base, base + capa, color=color, lw=0); a2.plot(fino, base + capa, color="white", lw=0.8)
    base = base + capa
medio = lambda abajo, banda, k: 100 * (sum(PEN.prob(e, k) for e in abajo) + PEN.prob(banda, k) / 2)       # centro de una banda en el año k
linea = dict(arrowstyle="-", color=NEGRO, lw=0.75)
a2.text(5.5, 38, "viven\nlos dos", fontsize=8.5, ha="center", va="center", color="white", linespacing=1.1)
a2.annotate("solo ella", xy=(24, medio(("xy",), "y|x", 24)), xytext=(34.2, 36), fontsize=8.5, ha="center", va="center", arrowprops=linea)
a2.annotate("solo él", xy=(17, medio(("xy", "y|x"), "x|y", 17)), xytext=(27, 91), fontsize=8.5, ha="center", va="center", arrowprops=linea)
a2.text(33.5, 63, "ninguno", fontsize=8.5, ha="center", va="center")
a2.set_title("Estado de la pareja", fontsize=9); a2.set_xlabel("Años desde hoy"); a2.set_xlim(0, 40); a2.set_ylim(0, 102); a2.set_xticks([0, 10, 20, 30, 40]); a2.grid(visible=False)
salvar(fig, "cap08-curvas")

# 3. La pensión según la edad del esposo
fig, ax = plt.subplots(figsize=(ANCHO * 0.74, 2.3))
edades = np.arange(45, 91)
ult = [pension(Pareja(M, XE, H, int(y), I).am("u")) for y in edades]
rev = [pension(Pareja(M, XE, H, int(y), I).am("x") + REV * Pareja(M, XE, H, int(y), I).a("x|y")) for y in edades]
f = np.linspace(45, 90, 451)
ax.axhline(B_SOLA, color=NEGRO, lw=1.0, ls=(0, (2, 2)))
ax.plot(f, PchipInterpolator(edades, rev)(f), color=MEDIO, lw=2.0); ax.plot(f, PchipInterpolator(edades, ult)(f), color=NEGRO)
ax.plot([YE, YE], [B_ULT, B_REV], ls="none", marker="o", ms=4.5, color=NEGRO, mfc="white", mew=1.0)
ax.text(46, B_SOLA + 3, f"solo mientras viva ella: ${B_SOLA:,.0f}", fontsize=8.5, ha="left", va="bottom")
ax.annotate("mientras viva\nalguno", xy=(58, pension(Pareja(M, XE, H, 58, I).am("u"))), xytext=(66, 277), fontsize=8.5, ha="center", va="center", linespacing=1.1, arrowprops=dict(arrowstyle="-", color=GRIS, lw=0.8))
ax.annotate("con reversión\ndel 60 %", xy=(58, rev[13]), xytext=(53.5, 343), fontsize=8.5, ha="center", va="center", linespacing=1.1, color=OSCURO, arrowprops=dict(arrowstyle="-", color=GRIS, lw=0.8))
ax.annotate(f"68 años:\n\\${B_ULT:,.0f} y \\${B_REV:,.0f}", xy=(YE + 0.4, (B_ULT + B_REV) / 2 - 1), xytext=(78.5, 296), fontsize=8.5, ha="center", va="center", linespacing=1.1, arrowprops=dict(arrowstyle="-", color=GRIS, lw=0.8))
ax.set_xlabel("Edad del esposo"); ax.set_ylabel("Pensión mensual"); ax.set_xlim(45, 90); ax.set_ylim(250, 380); ax.set_xticks([45, 55, 65, 75, 85]); eje_numeros(ax.yaxis, "$")
salvar(fig, "cap08-edad")
print("figuras del capítulo 8 escritas")

"""Figuras del capítulo 4 en PDF vectorial, legibles en blanco y negro."""
import numpy as np

from cap04_numeros import B, C, CASO, H, I, M, PL, X, v
from comun import ANCHO, CLARO, GRIS, GUIONES, NEGRO, eje_numeros, preparar_figuras, salvar
from seguros import Valores

plt = preparar_figuras()

# 1. Cinco promesas y un seguro decreciente: valor presente según el año del fallecimiento
k = np.arange(1, 61)
unos = np.ones(60)
paneles = [("Vida entera", unos, 0), ("Temporal a 20 años", np.where(k <= 20, 1.0, 0), 0), ("Diferido 20 años", np.where(k > 20, 1.0, 0), 0),
           ("Capital diferido", 0 * unos, 1), ("Mixto a 20 años", np.where(k <= 20, 1.0, 0), 1), ("Decreciente", np.maximum(0, 1 - (k - 1) / 20), 0)]
fig, ejes = plt.subplots(2, 3, figsize=(ANCHO, 2.8), sharex=True, sharey=True, gridspec_kw={"hspace": 0.42, "wspace": 0.12})
for ax, (nombre, b, c) in zip(ejes.flat, paneles):
    z = np.where((k > 20) & (c > 0), c * v**20, b * v**k)
    ax.fill_between(np.append(k - 1, 60), np.append(z, z[-1]), step="post", color=CLARO, lw=0)
    ax.step(np.append(k - 1, 60), np.append(z, z[-1]), where="post", color=NEGRO, lw=1.2)
    ax.set_title(nombre, fontsize=9, pad=3); ax.set_xlim(0, 60); ax.set_ylim(0, 1.05); ax.set_xticks([0, 20, 40, 60]); ax.set_yticks([0, 0.5, 1])
ejes[1, 1].set_xlabel("Años hasta el fallecimiento")       # un solo rótulo: los tres ejes son el mismo
fig.supylabel("Valor presente de lo que se cobra, por $1", fontsize=9, x=0.0)
eje_numeros(ejes[0, 0].yaxis, "$")
salvar(fig, "cap04-promesas")

# 2. A_x según la edad y la tasa de interés
fig, (a1, a2) = plt.subplots(1, 2, figsize=(ANCHO, 2.35), sharey=True, gridspec_kw={"wspace": 0.1})
ed = np.arange(20, 101)
for tasa, est, color, lugar in ((0.02, "-", GRIS, (44, 0.52)), (0.04, "-", NEGRO, (55, 0.42)), (0.06, GUIONES, GRIS, (61, 0.27))):
    W = Valores(H, tasa); y = [W.A(int(x)) for x in ed]
    a1.plot(ed, y, ls=est, color=color); a1.text(*lugar, f"{100 * tasa:.0f} %", ha="right" if tasa < 0.05 else "left", fontsize=8.5)
for t, est, color in ((H, "-", NEGRO), (M, GUIONES, GRIS)):
    W = Valores(t, I); a2.plot(ed, [W.A(int(x)) for x in ed], ls=est, color=color)
a2.text(56, 0.43, "Hombres", ha="right"); a2.text(66, 0.40, "Mujeres", ha="left")
a1.set_title("Hombres, tres tasas de interés", fontsize=9); a2.set_title("Hombres y mujeres, 4 %", fontsize=9)
for a in (a1, a2):
    a.set_xlim(20, 100); a.set_ylim(0, 1); a.set_xlabel("Edad (años)"); a.set_xticks([20, 40, 60, 80, 100])
a1.set_ylabel(r"Valor de \$1, $A_x$")
salvar(fig, "cap04-valor-edad")

# 3. Desgravamen: saldo y costo esperado por año
costo = np.array([B[j] * v ** (j + 1) * H.d(X + j) / H.l(X) for j in range(PL)])
riesgo = np.array([1000 * H.q(X + j) for j in range(PL)])
fig, ejes = plt.subplots(1, 3, figsize=(ANCHO, 1.95), gridspec_kw={"wspace": 0.62})
an = np.arange(1, PL + 1)
for ax, y, tit, pre in zip(ejes, (B / 1000, riesgo, costo), ("Saldo (miles de $)", "Fallecimientos por mil", "Costo esperado hoy ($)"), ("", "", "")):
    ax.bar(an, y, width=0.78, color="#8c8c8c" if ax is not ejes[2] else "#3a3a3a", lw=0); ax.set_title(tit, fontsize=9, pad=4); ax.set_xlabel("Año del crédito")
    ax.set_xticks([1, 10, 20]); ax.set_xlim(0.2, 20.8); ax.grid(axis="x", visible=False); eje_numeros(ax.yaxis, pre)
salvar(fig, "cap04-desgravamen")

# 4. Distribución del valor presente del pago
fig, ejes = plt.subplots(1, 3, figsize=(ANCHO, 2.15), sharey=True, gridspec_kw={"wspace": 0.14})
clases = np.arange(0, 80.1, 5)
prob = np.array([H.d(X + j) for j in range(H.omega - X)]) / H.l(X)
z = C / 1000 * v ** (np.arange(H.omega - X) + 1.0)
casos = [("Temporal", np.append(z[:PL], 0), np.append(prob[:PL], H.tpx(PL, X)), "temp"), ("Mixto", np.append(z[:PL], C / 1000 * v**PL), np.append(prob[:PL], H.tpx(PL, X)), "mix"),
         ("Vida entera", z, prob, "vida")]
for ax, (nombre, zz, pp, clave) in zip(ejes, casos):
    h, _ = np.histogram(zz, clases, weights=pp)
    ax.bar(clases[:-1] + 2.5, np.minimum(h, 0.3), width=4.4, color="#8c8c8c", lw=0)
    m = C / 1000 * CASO["h"][clave][0]
    ax.axvline(m, color=NEGRO, lw=1.2, ls=GUIONES); ax.set_title(nombre, fontsize=9, pad=4); ax.set_xlim(0, 80); ax.set_ylim(0, 0.3); ax.set_xticks([0, 20, 40, 60, 80])
    ax.grid(axis="x", visible=False); ax.set_xlabel("Miles de $")
    if h.max() > 0.3:
        j = int(h.argmax()); ax.text(clases[j] + (6 if clave == "temp" else 7 if clave == "mix" else 9.5), 0.262, f"{h.max():.3f}", ha="left", fontsize=8.5)
ejes[0].text(7.5, 0.16, "media", fontsize=8.5); ejes[0].set_ylabel("Probabilidad"); ejes[0].set_yticks([0, 0.1, 0.2, 0.3])
salvar(fig, "cap04-distribucion")

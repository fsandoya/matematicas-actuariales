"""Simula el fondo de pensiones del capítulo 3: la mortalidad verdadera es el 90 % de la IESS-2020 de hombres."""
import numpy as np

from mortalidad import DATOS, iess2020

H = iess2020("h")
edad = np.arange(60, 96)
fuerza = 0.9 * np.array([-np.log(1 - H.q(x)) for x in edad])
# Muchos jubilados recientes y pocos muy mayores, como en un fondo que ha ido creciendo
peso = np.array([H.l(x) / H.l(60) for x in edad]) * np.exp(-0.035 * (edad - 60)) * np.minimum(1, (edad - 57) / 9)
expuestos = 5 * np.round(38_000 * peso / peso.sum() / 5)
fallecimientos = np.random.default_rng(2037).poisson(expuestos * fuerza)
with open(DATOS / "fondo_simulado.csv", "w", encoding="utf-8") as f:
    f.write("edad,expuestos,fallecimientos\n" + "".join(f"{x},{e:.0f},{d}\n" for x, e, d in zip(edad, expuestos, fallecimientos)))
print(int(expuestos.sum()), "años-persona y", fallecimientos.sum(), "fallecimientos")

"""Comprueba que la hoja de cálculo (recalculada con LibreOffice) coincide con Python."""
from cap02_ajuste import ajustar
from cap02_numeros import N
from comun import recalcular
from mortalidad import iess2020

wb = recalcular("cap02_supervivencia")
H, M = iess2020("h"), iess2020("m")
t = wb["Tabla"]
for i, x in enumerate(range(15, 106)):
    for tab, cols in ((H, "CDF"), (M, "HIK")):
        for c, v in zip(cols, (tab.l(x), tab.d(x), tab.e0(x))):
            assert abs(t[f"{c}{6+i}"].value - v) < 1e-6 * max(1, abs(v)), (c, x)
k = wb["Calculadora"]
for celda, v in (("B15", H.tpx(30, 35)), ("B17", H.diferida(30, 5, 35)), ("B18", H.tqx(5, 65)), ("B19", H.e0(35)), ("B20", H.e0(65)), ("B21", H.temporal(35, 30))):
    assert abs(k[celda].value - v) < 1e-9, celda
for c, (tab, mk) in zip("BCD", ((H, False), (H, True), (M, False))):
    assert abs(wb["Leyes"][f"{c}9"].value - ajustar(tab, 35, 90, mk)[3]) < 1e-3, c
g = wb["Grupo"]
for celda, clave in (("D13", "caso-media-h"), ("H13", "caso-media-m"), ("D15", "caso-media"), ("D16", "caso-de"), ("D17", "caso-inf"), ("D18", "caso-sup")):
    assert abs(g[celda].value - N[clave]) <= (0.5 if clave in ("caso-inf", "caso-sup") else 0.051), celda
a = wb["Actualizacion"]
for celda, clave in (("B12", "ae-esp"), ("B13", "ae-r"), ("B14", "ae-lo"), ("B15", "ae-hi")):
    assert abs(a[celda].value - N[clave]) < 0.051, celda
f = wb["Fracciones"]
for celda, clave in (("B8", "ej5-udd"), ("C8", "ej5-fc")):
    assert abs(f[celda].value - N[clave]) < 6e-6, celda
print("Empresas:", [round(wb["Empresas"][f"{c}12"].value, 3) for c in "BCDE"], [round(wb["Empresas"][f"{c}14"].value) for c in "BCDE"])
print("Hoja y Python coinciden.")

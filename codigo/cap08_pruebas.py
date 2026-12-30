"""Comprueba por una segunda vía los resultados del capítulo 8. La pareja se sigue aquí año por año como una cadena de
cuatro estados (viven los dos, solo x, solo y, ninguno); las rentas y los seguros se obtienen por recursión hacia atrás
desde q(x), y los ejemplos y los ejercicios se repiten con los datos impresos. No usa dosvidas.py ni seguros.py."""
import math
import re

import numpy as np

from cap02_numeros import GRUPO
from cap08_numeros import N
from mortalidad import iess2020

H, M = iess2020("h"), iess2020("m")
num = N.__getitem__
dato = num                                             # el número tal como está impreso
I = 0.04
v, d, c12 = 1 / 1.04, 0.04 / 1.04, 11 / 24
vistas = set()


def decimales(clave):
    texto = N.V[clave].replace("{,}", "")
    return len(texto.split(".")[1]) if "." in texto else 0


def igual(clave, valor, tol=None):
    """Compara con el número impreso; sin tolerancia solo se admite su redondeo."""
    tol = tol or 0.5 * 10 ** -decimales(clave) + 1e-9
    assert abs(num(clave) - valor) <= tol, (clave, num(clave), valor)
    vistas.add(clave)
    print(f"{clave:16s} libro {num(clave):>12}   segunda vía {valor:.5f}")


def impresa(clave, valor):
    """Una cuenta hecha con los datos impresos debe dar, redondeada, el resultado impreso."""
    assert abs(num(clave) - valor) <= 0.5 * 10 ** -decimales(clave) + 1e-9, ("con los datos impresos", clave, num(clave), valor)
    vistas.add(clave)


def cuadro(nombre):
    """Celdas de un cuadro generado para el libro."""
    limpia = lambda c: c.replace("$", "").replace("{,}", "").replace(r"\,\%", "").strip()
    return [[limpia(c) for c in r.rstrip(" \\").split(" & ")] for r in open(f"../numeros/{nombre}.tex", encoding="utf-8").read().strip().split("\n")]


def celda(texto, valor, tol=None):
    dec = len(texto.split(".")[1]) if "." in texto else 0
    assert abs(float(texto) - valor) <= (tol or 0.5 * 10 ** -dec + 1e-9), (texto, valor)


# ---------------------------------------------------------------- piezas
def q(t, y):
    return 1 - t.l(y + 1) / t.l(y) if y < 105 else 1.0                       # desde la columna de supervivientes


def cadena(tx, x, ty, y, n=None, eta=0.0):
    """Probabilidad de cada estado al cabo de 0, 1... n años: viven los dos, solo (x), solo (y), ninguno."""
    n = 106 - min(x, y) if n is None else n
    dos, sx, sy = 1.0, 0.0, 0.0
    filas_ = [(dos, sx, sy, 0.0)]
    for k in range(n):
        px, py = 1 - q(tx, x + k), 1 - q(ty, y + k)
        junto = px * py * math.exp(eta)                                         # con el choque, sobreviven juntos algo más
        dos, sx, sy = dos * junto, sx * px + dos * (px - junto), sy * py + dos * (py - junto)
        filas_.append((dos, sx, sy, 1 - dos - sx - sy))
    return np.array(filas_)


def renta(pasos, i=I, m=1):
    """Renta anticipada de 1 al año en m pagos sobre un estado que sobrevive cada año con las probabilidades dadas."""
    a, w = 0.0, 1 / (1 + i)
    for p in reversed(pasos):
        a = sum(1 - (j / m) * (1 - w * p) for j in range(m)) / m + w * p * a   # dentro del año, valores en línea recta
    return a


def pasos_vida(t, x, n=None):
    return [1 - q(t, x + k) for k in range(106 - x if n is None else n)]


def pasos_conj(tx, x, ty, y, n=None, eta=0.0):
    return [(1 - q(tx, x + k)) * (1 - q(ty, y + k)) * math.exp(eta) for k in range(106 - min(x, y) if n is None else n)]


def seguro(pasos, i=I):
    """Seguro de 1 al final del año en que termina un estado, por recursión hacia atrás."""
    A, w = 0.0, 1 / (1 + i)
    for p in reversed(pasos):
        A = w * ((1 - p) + p * A)
    return A


def seguro_ultimo(tx, x, ty, y, i=I):
    """Seguro de 1 al final del año del segundo fallecimiento: recursión sobre los estados de la pareja."""
    w, n = 1 / (1 + i), 106 - min(x, y)
    Ax = [0.0] * (n + 2); Ay = [0.0] * (n + 2); Ad = [0.0] * (n + 2)
    for k in range(n, -1, -1):
        qx, qy = q(tx, x + k), q(ty, y + k)
        Ax[k] = w * (qx + (1 - qx) * Ax[k + 1]); Ay[k] = w * (qy + (1 - qy) * Ay[k + 1])
        Ad[k] = w * (qx * qy + (1 - qx) * qy * Ax[k + 1] + qx * (1 - qy) * Ay[k + 1] + (1 - qx) * (1 - qy) * Ad[k + 1])
    return Ad[0]


def primero(ta, a, tb, b, n=None, i=0.0):
    """Valor de 1 al final del año en que (a) fallece antes que (b); con interés cero es la probabilidad de ese orden."""
    A, w = 0.0, 1 / (1 + i)
    for k in range((106 - min(a, b) if n is None else n) - 1, -1, -1):
        qa, qb = q(ta, a + k), q(tb, b + k)
        A = w * (qa * (1 - qb / 2) + (1 - qa) * (1 - qb) * A)
    return A


def viudedad(tx, x, ty, y, n, i=I):
    """Renta de 1 al año a (y) si (x) fallece en los próximos n años: (y) vive y (x) falleció antes del menor de k y n."""
    return sum((1 + i) ** -k * ty.l(y + k) / ty.l(y) * (1 - tx.l(x + min(k, n)) / tx.l(x)) for k in range(106 - y))


def valor_estados(c, i=I):
    """Rentas anticipadas de 1 al año sobre cada columna de la cadena: los dos, solo (x), solo (y)."""
    w = (1 + i) ** -np.arange(len(c))
    return (w * c[:, 0]).sum(), (w * c[:, 1]).sum(), (w * c[:, 2]).sum()


pen = lambda valor, capital=60_000: capital / (12 * valor)

# ---------------------------------------------------------------- el caso y la sección 8.2
PEN = cadena(M, 65, H, 68)
ax, ay, axy = renta(pasos_vida(M, 65)), renta(pasos_vida(H, 68)), renta(pasos_conj(M, 65, H, 68))
v_dos, v_ella, v_el = valor_estados(PEN)
assert abs(v_dos - axy) < 1e-10 and abs(v_dos + v_ella - ax) < 1e-10 and abs(v_dos + v_el - ay) < 1e-10          # las dos vías dan lo mismo
au = v_dos + v_ella + v_el
igual("a-x", ax); igual("a-y", ay); igual("a-xy", axy); igual("a-u", au); impresa("a-u", dato("a-x") + dato("a-y") - dato("a-xy"))
impresa("a-rev", dato("a-y") - dato("a-xy")); igual("a-rev", v_el, 1.1e-4)                                         # definida con las cifras impresas
amx, amy, amxy = renta(pasos_vida(M, 65), m=12), renta(pasos_vida(H, 68), m=12), renta(pasos_conj(M, 65, H, 68), m=12)
amu = amx + amy - amxy
igual("am-x", amx); igual("am-xy", amxy); igual("am-u", amu); impresa("am-x", dato("a-x") - c12); impresa("am-u", dato("a-u") - c12); impresa("am-xy", dato("a-xy") - c12)
igual("am-rev", amx + 0.6 * v_el); impresa("am-rev", dato("am-x") + 0.60 * dato("a-rev"))
igual("am-baja", amxy + 0.6 * (v_ella + v_el)); impresa("am-baja", dato("am-xy") + 0.60 * (dato("a-u") - dato("a-xy")))
B_sola, B_ult, B_rev, B_baja = pen(amx), pen(amu), pen(amx + 0.6 * v_el), pen(amxy + 0.6 * (v_ella + v_el))
igual("pen-sola", B_sola); igual("pen-ult", B_ult); igual("pen-rev", B_rev); igual("pen-rev-el", 0.6 * B_rev); igual("pen-baja", B_baja); igual("pen-baja-uno", 0.6 * B_baja)
impresa("pen-sola", pen(dato("am-x"))); impresa("pen-ult", pen(dato("am-u"))); impresa("pen-rev", pen(dato("am-rev"))); impresa("pen-rev-el", 0.60 * dato("pen-rev")); impresa("pen-baja", pen(dato("am-baja")))
impresa("baja-ult", dato("pen-sola") - dato("pen-ult")); impresa("baja-rev", dato("pen-sola") - dato("pen-rev")); impresa("sube-baja", dato("pen-baja") - dato("pen-sola"))
igual("baja-ult-pct", 100 * (1 - B_ult / B_sola)); impresa("baja-ult-pct", 100 * dato("baja-ult") / dato("pen-sola"))
filas_ = cuadro("cap08_modalidades")
for fila, valor, pagos in zip(filas_, (amx, amu, amx + 0.6 * v_el, amxy + 0.6 * (v_ella + v_el)),
                              ((B_sola, B_sola, 0), (B_ult, B_ult, B_ult), (B_rev, B_rev, 0.6 * B_rev), (B_baja, 0.6 * B_baja, 0.6 * B_baja))):
    celda(fila[1], valor)
    for texto, pago in zip(fila[2:], pagos):
        celda(texto, pago)
    assert abs(pen(float(fila[1])) - float(fila[2])) <= 0.5                    # la pensión, con el valor impreso en su fila

# ---------------------------------------------------------------- 8.1 los cuatro estados
for fila in cuadro("cap08_estados"):
    t = int(fila[0]); dos, ella, el, nadie = 100 * PEN[t]
    for texto, valor in zip(fila[1:], (dos + ella, dos + el, dos, ella, el, nadie)):
        celda(texto, valor)
    celda(fila[1], 100 * M.l(65 + t) / M.l(65)); celda(fila[2], 100 * H.l(68 + t) / H.l(68))
    n_ = [float(c) for c in fila[1:]]
    assert abs(n_[2] + n_[3] + n_[4] + n_[5] - 100) < 0.051 and abs(n_[2] + n_[3] - n_[0]) < 0.051 and abs(n_[2] + n_[4] - n_[1]) < 0.051, fila   # el cuadro cuadra con sus propias cifras
for t in (10, 20):
    dos, ella, el, nadie = 100 * PEN[t]
    igual(f"p{t}-x", dos + ella); igual(f"p{t}-y", dos + el); igual(f"p{t}-xy", dos); igual(f"p{t}-ella", ella); igual(f"p{t}-el", el); igual(f"p{t}-nadie", nadie); igual(f"p{t}-u", 100 - nadie)
igual("p20-x-u", M.l(85) / M.l(65)); igual("p20-y-u", H.l(88) / H.l(68))
impresa("p20-xy", 100 * dato("p20-x-u") * dato("p20-y-u")); impresa("p20-u", dato("p20-x") + dato("p20-y") - dato("p20-xy"))
impresa("p20-ella", dato("p20-x") - dato("p20-xy")); impresa("p20-el", dato("p20-y") - dato("p20-xy"))
e15 = cuadro("cap08_estados")[2]
igual("p15-uno", 100 * (PEN[15][1] + PEN[15][2])); impresa("p15-uno", float(e15[1]) + float(e15[2]) - 2 * float(e15[3]))
ex, ey, exy = PEN[1:, 0].sum() + PEN[1:, 1].sum(), PEN[1:, 0].sum() + PEN[1:, 2].sum(), PEN[1:, 0].sum()
eu = (1 - PEN[1:, 3]).sum()
igual("e-x", ex); igual("e-y", ey); igual("e-xy", exy); igual("e-u", eu); igual("e-viuda", PEN[1:, 1].sum()); igual("e-viudo", PEN[1:, 2].sum()); igual("e-xy-0", exy)
assert abs(ex - sum(M.l(65 + k) for k in range(1, 41)) / M.l(65)) < 1e-9
impresa("e-u", dato("e-x") + dato("e-y") - dato("e-xy")); impresa("e-viuda", dato("e-x") - dato("e-xy")); impresa("e-viudo", dato("e-y") - dato("e-xy"))
# ejercicios de la sección
CRE = cadena(H, 40, M, 38)
igual("x11-px", H.l(60) / H.l(40)); igual("x11-py", M.l(58) / M.l(38)); igual("x11-xy", 100 * CRE[20][0]); igual("x11-alguna", 100 * (1 - CRE[20][0])); igual("x11-dos", 100 * CRE[20][3])
impresa("x11-xy", 100 * dato("x11-px") * dato("x11-py")); impresa("x11-alguna", 100 * (1 - dato("x11-px") * dato("x11-py"))); impresa("x11-dos", 100 * (1 - dato("x11-px")) * (1 - dato("x11-py")))
pa, pb, pc = (H.l(e + 10) / H.l(e) for e in (50, 55, 60))
igual("x13-pa", pa); igual("x13-pb", pb); igual("x13-pc", pc); igual("x13-tres", 100 * pa * pb * pc); igual("x13-alguno", 100 * (1 - (1 - pa) * (1 - pb) * (1 - pc)))
igual("x13-dos", 100 * (pa * pb + pa * pc + pb * pc - 3 * pa * pb * pc))                                             # las tres parejas menos tres veces el trío
da, db, dc = dato("x13-pa"), dato("x13-pb"), dato("x13-pc")
impresa("x13-tres", 100 * da * db * dc); impresa("x13-alguno", 100 * (1 - (1 - da) * (1 - db) * (1 - dc))); impresa("x13-dos", 100 * (da * db * (1 - dc) + da * (1 - db) * dc + (1 - da) * db * dc))

# lo que el texto dice del cuadro: quién es más probable que quede a cada plazo
est = {int(f[0]): [float(c) for c in f[3:]] for f in cuadro("cap08_estados")}                                       # los dos, solo ella, solo él, ninguno
assert all(max(est[t]) == est[t][0] for t in (5, 10, 15)) and max(est[20][:3]) == est[20][1] and est[30][0] + est[30][2] < 5 and 19 < est[30][1] < 21
# cifras que vienen de capítulos anteriores
otros = lambda cap, clave: float(re.search(r"\\defvalor\{%s\}\{([^}]*(?:\{,\}[^}]*)*)\}" % clave, open(f"../numeros/{cap}.tex", encoding="utf-8").read()).group(1).replace("{,}", ""))
assert otros("cap05", "am-m") == dato("am-x") and otros("cap05", "pen-m") == dato("pen-sola") and otros("cap06", "caso-P2") == dato("cr-Px")

# ---------------------------------------------------------------- ejercicios de 8.2
for pct in (50, 75):
    b = pen(amx + pct / 100 * v_el)
    igual(f"x21-{pct}", b); igual(f"x21-{pct}-el", pct / 100 * b)
    impresa(f"x21-{pct}", pen(dato("am-x") + pct / 100 * dato("a-rev"))); impresa(f"x21-{pct}-el", pct / 100 * pen(dato("am-x") + pct / 100 * dato("a-rev")))
OTRA = cadena(H, 65, M, 60)
ot_dos, ot_el, ot_ella = valor_estados(OTRA)
igual("x22-ax", renta(pasos_vida(H, 65))); igual("x22-ay", renta(pasos_vida(M, 60))); igual("x22-axy", renta(pasos_conj(H, 65, M, 60)))
igual("x22-sola", pen(ot_dos + ot_el - c12, 100_000)); igual("x22-ult", pen(ot_dos + ot_el + ot_ella - c12, 100_000)); igual("x22-rev", pen(ot_dos + ot_el - c12 + 0.5 * ot_ella, 100_000))
impresa("x22-sola", pen(dato("x22-ax") - c12, 100_000)); impresa("x22-ult", pen(dato("x22-ax") + dato("x22-ay") - dato("x22-axy") - c12, 100_000))
impresa("x22-rev", pen(dato("x22-ax") - c12 + 0.5 * (dato("x22-ay") - dato("x22-axy")), 100_000))
a10, E10 = renta(pasos_conj(M, 65, H, 68, 10)), 1.04**-10 * PEN[10][0]
igual("x23-a", a10); igual("x23-E", E10); igual("x23-am", renta(pasos_conj(M, 65, H, 68, 10), m=12)); igual("x23-valor", 2_400 * renta(pasos_conj(M, 65, H, 68, 10), m=12))
impresa("x23-am", dato("x23-a") - c12 * (1 - dato("x23-E"))); impresa("x23-valor", 2_400 * dato("x23-am"))

# ---------------------------------------------------------------- 8.3 seguros
A_cr, a_cr = seguro(pasos_conj(H, 40, M, 38, 20)), renta(pasos_conj(H, 40, M, 38, 20))
E_cr = 1.04**-20 * CRE[20][0]
assert abs(A_cr + d * a_cr + E_cr - 1) < 1e-12
P_el = 80_000 * seguro(pasos_vida(H, 40, 20)) / renta(pasos_vida(H, 40, 20)); P_ella = 80_000 * seguro(pasos_vida(M, 38, 20)) / renta(pasos_vida(M, 38, 20))
igual("cr-A", A_cr); igual("cr-a", a_cr); igual("cr-E", E_cr); igual("cr-P", 80_000 * A_cr / a_cr); igual("cr-P0", 80_000 * A_cr / a_cr); igual("cr-Px", P_el); igual("cr-Py", P_ella); igual("cr-suma", P_el + P_ella)
impresa("cr-P", 80_000 * dato("cr-A") / dato("cr-a")); impresa("cr-suma", dato("cr-Px") + dato("cr-Py")); impresa("cr-dif", dato("cr-suma") - dato("cr-P")); igual("cr-dif", P_el + P_ella - 80_000 * A_cr / a_cr)
igual("cr-alguna", 100 * (1 - CRE[20][0])); igual("cr-dos", 100 * CRE[20][3])
Ax, Ay, Axy, Au = seguro(pasos_vida(M, 65)), seguro(pasos_vida(H, 68)), seguro(pasos_conj(M, 65, H, 68)), seguro_ultimo(M, 65, H, 68)
assert abs(Au - (Ax + Ay - Axy)) < 1e-12 and abs(Axy - (1 - d * axy)) < 1e-12 and abs(Au - (1 - d * au)) < 1e-12
for s, A in (("x", Ax), ("y", Ay), ("xy", Axy), ("u", Au)):
    igual(f"A-{s}", A); igual(f"seg-{s}", 10_000 * A)
impresa("A-xy", 1 - 0.04 * dato("a-xy") / 1.04); impresa("seg-suma", dato("seg-x") + dato("seg-y")); impresa("seg-suma", dato("seg-xy") + dato("seg-u")); igual("seg-suma", 10_000 * (Ax + Ay))
a_cre = renta(pasos_conj(H, 40, M, 38))
igual("x31-a", a_cre); impresa("x31-P", 50_000 * (1 / dato("x31-a") - d)); igual("x31-P", 50_000 * seguro(pasos_conj(H, 40, M, 38)) / a_cre, 0.02)      # definida con la renta impresa
igual("x32-valor", 30_000 * (Axy + Au)); impresa("x32-valor", 30_000 * (dato("A-x") + dato("A-y"))); impresa("x32-suma", dato("A-x") + dato("A-y"))

# ---------------------------------------------------------------- 8.4 viudedad y orfandad
TRA = cadena(H, 45, M, 42)
t_dos, t_el, t_ella = valor_estados(TRA)                                     # solo (y) es aquí la esposa
rev65 = valor_estados(cadena(H, 65, M, 62))[2]
igual("vi-ay", renta(pasos_vida(M, 42))); igual("vi-axy", renta(pasos_conj(H, 45, M, 42))); igual("vi-rev", t_ella); igual("vi-E", 1.04**-20 * TRA[20][0]); igual("vi-rev65", rev65)
igual("vi-unidad", viudedad(H, 45, M, 42, 20)); igual("vi-valor", 2_400 * viudedad(H, 45, M, 42, 20)); igual("vi-todo", 2_400 * t_ella)
assert abs(viudedad(H, 45, M, 42, 20) - (t_ella - 1.04**-20 * TRA[20][0] * rev65)) < 1e-10                           # la suma directa y la fórmula del texto
impresa("vi-rev", dato("vi-ay") - dato("vi-axy")); impresa("vi-unidad", dato("vi-rev") - dato("vi-E") * dato("vi-rev65")); impresa("vi-valor", 2_400 * dato("vi-unidad")); impresa("vi-todo", 2_400 * dato("vi-rev"))
assert dato("vi-todo") - dato("vi-valor") > dato("vi-todo") / 2                                                      # "más de la mitad del valor está después de los 65"
cierta = lambda n: renta([1.0] * n, m=12)
igual("or-cierta", cierta(10)); igual("or-temp", renta(pasos_vida(H, 45, 10), m=12)); igual("or-dif", cierta(10) - renta(pasos_vida(H, 45, 10), m=12)); igual("or-valor", 1_800 * (cierta(10) - renta(pasos_vida(H, 45, 10), m=12)))
assert abs(cierta(10) - (1 - 1.04**-10) * (1 / d - c12)) < 1e-12
impresa("or-dif", dato("or-cierta") - dato("or-temp")); impresa("or-valor", 1_800 * dato("or-dif"))
TRB = cadena(M, 36, H, 40)
b_rev = valor_estados(TRB)[2]; b_rev65 = valor_estados(cadena(M, 65, H, 69))[2]
igual("x41-rev", b_rev); igual("x41-E", 1.04**-29 * TRB[29][0]); igual("x41-rev65", b_rev65); igual("x41-unidad", viudedad(M, 36, H, 40, 29)); igual("x41-valor", 2_400 * viudedad(M, 36, H, 40, 29))
impresa("x41-unidad", dato("x41-rev") - dato("x41-E") * dato("x41-rev65")); impresa("x41-valor", 2_400 * dato("x41-unidad"))
tot = 0.0
for hijo in (4, 9):
    n = 18 - hijo; valor = 1_800 * (cierta(n) - renta(pasos_vida(M, 36, n), m=12)); tot += valor
    igual(f"x42-c{hijo}", cierta(n)); igual(f"x42-t{hijo}", renta(pasos_vida(M, 36, n), m=12)); igual(f"x42-v{hijo}", valor); impresa(f"x42-v{hijo}", 1_800 * (dato(f"x42-c{hijo}") - dato(f"x42-t{hijo}")))
igual("x42-total", tot); impresa("x42-total", dato("x42-v4") + dato("x42-v9"))

# ---------------------------------------------------------------- 8.5 el orden de los fallecimientos
o_el, o_ella = primero(H, 68, M, 65), primero(M, 65, H, 68)
assert abs(o_el + o_ella - 1) < 1e-9
igual("ord-el", o_el); igual("ord-ella", o_ella); igual("viuda-anios", PEN[1:, 1].sum() / o_el); igual("viudo-anios", PEN[1:, 2].sum() / o_ella)
impresa("viuda-anios", dato("e-viuda") / dato("ord-el")); impresa("viudo-anios", dato("e-viudo") / dato("ord-ella"))
A1_el, A1_ella = primero(H, 68, M, 65, i=I), primero(M, 65, H, 68, i=I)
assert abs(A1_el + A1_ella - Axy) < 1e-12
igual("co-A", A1_el); igual("co-valor", 20_000 * A1_el); igual("co-entera", 20_000 * Ay); igual("co-ahorro", 100 * (1 - A1_el / Ay))
impresa("co-valor", 20_000 * dato("co-A")); impresa("co-entera", 20_000 * dato("A-y")); impresa("co-ahorro", 100 * (1 - dato("co-valor") / dato("co-entera")))
igual("x51-p", 100 * primero(H, 40, M, 38)); igual("x51-p20-el", 100 * primero(H, 40, M, 38, 20)); igual("x51-p20-ella", 100 * primero(M, 38, H, 40, 20)); igual("x51-nadie", 100 * CRE[20][0])
impresa("x51-nadie", 100 - dato("x51-p20-el") - dato("x51-p20-ella"))
igual("x52-A", Ay - A1_el); igual("x52-valor", 20_000 * (Ay - A1_el)); impresa("x52-valor", dato("co-entera") - dato("co-valor"))

# ---------------------------------------------------------------- 8.6 choque común
ETA = dato("eta")
DEP = cadena(M, 65, H, 68, eta=ETA)
assert np.allclose(DEP[:, 0] + DEP[:, 1], PEN[:, 0] + PEN[:, 1]) and np.allclose(DEP[:, 0] + DEP[:, 2], PEN[:, 0] + PEN[:, 2])     # cada vida conserva su tabla
assert all(abs(DEP[t][0] - PEN[t][0] * math.exp(ETA * t)) < 1e-12 for t in range(41)) and DEP.min() > -1e-12
axy_d = renta(pasos_conj(M, 65, H, 68, eta=ETA)); au_d = ax + ay - axy_d
igual("eta", 0.002); igual("eta-axy", axy_d); igual("eta-au", au_d); igual("eta-amu", au_d - c12); igual("eta-pen", pen(au_d - c12)); igual("eta-seg", 10_000 * seguro(pasos_conj(M, 65, H, 68, eta=ETA)))
igual("eta-p20", 100 * DEP[20][0]); assert abs(valor_estados(DEP)[0] - axy_d) < 1e-10
impresa("eta-au", dato("a-x") + dato("a-y") - dato("eta-axy")); impresa("eta-amu", dato("eta-au") - c12); impresa("eta-pen", pen(dato("eta-amu")))
impresa("eta-pct", 100 * (dato("eta-pen") / dato("pen-ult") - 1)); igual("eta-pct", 100 * (pen(au_d - c12) / B_ult - 1), 0.11)                     # con las pensiones impresas
E5 = dato("x61-eta")
axy_5 = renta(pasos_conj(M, 65, H, 68, eta=E5))
igual("x61-eta", 0.005); igual("x61-axy", axy_5); igual("x61-ult", pen(ax + ay - axy_5 - c12)); igual("x61-rev", pen(amx + 0.6 * (ay - axy_5)))
impresa("x61-ult", pen(dato("a-x") + dato("a-y") - dato("x61-axy") - c12)); impresa("x61-rev", pen(dato("am-x") + 0.60 * (dato("a-y") - dato("x61-axy"))))
assert min(q(M, y) for y in range(65, 105)) > E5 and min(q(H, y) for y in range(68, 105)) > E5

# ================================================================ problemas resueltos
# Las claves r1, r2, ... son nombres internos y no cambian; se indica el número con el que el libro imprime cada problema.
# R8.1, claves r1: la edad del cónyuge
for fila in cuadro("cap08_edades"):
    y = int(fila[0]); c = cadena(M, 65, H, y); dos_, ella_, el_ = valor_estados(c)
    celda(fila[1], renta(pasos_vida(H, y))); celda(fila[2], renta(pasos_conj(M, 65, H, y))); celda(fila[3], dos_ + ella_ + el_, 1.6e-4)
    assert abs(float(fila[3]) - (dato("a-x") + float(fila[1]) - float(fila[2]))) < 5.1e-5                           # la suma, con las cifras de la fila
    celda(fila[4], pen(float(fila[3]) - c12)); celda(fila[4], pen(dos_ + ella_ + el_ - c12)); celda(fila[5], 100 * (1 - float(fila[4]) / dato("pen-sola")))
    igual(f"r1-pen-{y}", pen(dos_ + ella_ + el_ - c12))
e58 = cuadro("cap08_edades")[0]
igual("r1-ay-58", float(e58[1])); igual("r1-axy-58", float(e58[2])); igual("r1-au-58", float(e58[3])); impresa("r1-amu-58", dato("r1-au-58") - c12); impresa("r1-pen-58", pen(dato("r1-amu-58")))
igual("r1-pct-58", float(e58[5])); igual("r1-pct-78", float(cuadro("cap08_edades")[4][5])); impresa("r1-dif", dato("r1-pen-78") - dato("r1-pen-58"))
V100 = valor_estados(cadena(M, 65, H, 100))
igual("r1-au-100", sum(V100)); igual("r1-pen-100", pen(sum(V100) - c12))

# fuera del libro, claves r2: un cálculo a mano, solo con las seis probabilidades impresas
qx, qy = [dato(f"r2-qx{k}") for k in range(3)], [dato(f"r2-qy{k}") for k in range(3)]
for k in range(3):
    igual(f"r2-qx{k}", q(M, 80 + k)); igual(f"r2-qy{k}", q(H, 85 + k))
p1 = (1 - qx[0]) * (1 - qy[0]); p2 = p1 * (1 - qx[1]) * (1 - qy[1]); p3 = p2 * (1 - qx[2]) * (1 - qy[2])
igual("r2-p1", p1); igual("r2-p2", p2, 1.1e-5); igual("r2-p3", p3, 1.1e-5)                                      # cada eslabón se define con el anterior impreso
impresa("r2-p2", dato("r2-p1") * (1 - qx[1]) * (1 - qy[1])); impresa("r2-p3", dato("r2-p2") * (1 - qx[2]) * (1 - qy[2]))
d1, d2, d3 = dato("r2-p1"), dato("r2-p2"), dato("r2-p3")
impresa("r2-a", 1 + v * d1 + v**2 * d2); impresa("r2-A", v * (1 - d1) + v**2 * (d1 - d2) + v**3 * (d2 - d3)); impresa("r2-E", v**3 * d3); impresa("r2-da", d * dato("r2-a"))
impresa("r2-renta", 1_000 * dato("r2-a")); impresa("r2-seguro", 10_000 * dato("r2-A")); assert abs(dato("r2-A") + dato("r2-da") + dato("r2-E") - 1) < 1e-9
impresa("r2-alguna", 100 * (1 - d3)); impresa("r2-ella3", 100 * (1 - (1 - qx[0]) * (1 - qx[1]) * (1 - qx[2]))); impresa("r2-el3", 100 * (1 - (1 - qy[0]) * (1 - qy[1]) * (1 - qy[2])))
assert abs(seguro(pasos_conj(M, 80, H, 85, 3)) - dato("r2-A")) < 2e-5 and abs(renta(pasos_conj(M, 80, H, 85, 3)) - dato("r2-a")) < 1e-4       # con la tabla sin redondear, casi lo mismo

# R8.2, claves r3: un seguro para dejar herencia
impresa("r3-unica", 40_000 * dato("A-u")); impresa("r3-anual", 40_000 * dato("A-u") / dato("a-u")); impresa("r3-primera", 40_000 * dato("A-u") / dato("a-xy")); impresa("r3-una", 40_000 * dato("A-x"))
impresa("r3-comprueba", dato("r3-anual") * dato("a-u"))
igual("r3-unica", 40_000 * Au); igual("r3-anual", 40_000 * Au / au, 0.02); igual("r3-primera", 40_000 * Au / axy, 0.02); igual("r3-una", 40_000 * Ax)

# R8.3, claves r4: la viudedad en la empresa
total = tot_h = tot_m = 0.0
for fila, (x, nh, nm) in zip(cuadro("cap08_viudedad"), GRUPO):
    vh, vm = 2_400 * viudedad(H, x, M, x - 3, 65 - x), 2_400 * viudedad(M, x, H, x + 3, 65 - x)
    assert (int(fila[0]), int(fila[1]), int(fila[3])) == (x, nh, nm)
    celda(fila[2], vh); celda(fila[4], vm)
    celda(fila[5], 0.70 * (nh * float(fila[2]) + nm * float(fila[4])) / 1e3)                                           # con los valores impresos en la fila
    total += float(fila[5]); tot_h += 0.70 * nh * float(fila[2]) / 1e3; tot_m += 0.70 * nm * float(fila[4]) / 1e3
impresa("r4-total", total); impresa("r4-h", tot_h); impresa("r4-m", tot_m); igual("r4-casados", 70); igual("r4-personas", 0.70 * 400)
impresa("r4-por-persona", 1e3 * dato("r4-total") / 400); impresa("r4-80", dato("r4-total") * 80 / 70); impresa("r4-h-pct", 100 * dato("r4-h") / dato("r4-total"))
igual("r4-h-56", 2_400 * viudedad(H, 56, M, 53, 9)); igual("r4-m-56", 2_400 * viudedad(M, 56, H, 59, 9))
assert cuadro("cap08_viudedad")[2][2] == N.V["vi-valor"].replace("{,}", "")                                           # la fila de 45 años repite el ejemplo
for col in (2, 4):                                                                                                   # hombres y mujeres
    valores = [float(f[col]) for f in cuadro("cap08_viudedad")]
    assert valores[0] < valores[1] < valores[2] > valores[3]                                                     # sube hasta los 45 y baja a los 56

# R8.4, claves r5: comprar una pensión para la viuda
impresa("r5-valor", 3_600 * dato("vi-rev")); assert dato("r5-valor") == dato("r5-comprueba"); impresa("r5-P", 3_600 * dato("vi-rev") / dato("vi-axy")); impresa("r5-P20", 3_600 * dato("vi-rev") / dato("r5-a20")); impresa("r5-comprueba", dato("r5-P") * dato("vi-axy"))
igual("r5-a20", renta(pasos_conj(H, 45, M, 42, 20))); igual("r5-P", 3_600 * t_ella / t_dos, 0.02); igual("r5-P20", 3_600 * t_ella / renta(pasos_conj(H, 45, M, 42, 20)), 0.02)
igual("r5-el", 100 * primero(H, 45, M, 42)); igual("r5-ella", 100 * primero(M, 42, H, 45))

# R8.5, claves r6: el seguro de dos socios
A_s, a_s = seguro(pasos_conj(M, 45, H, 52, 15)), renta(pasos_conj(M, 45, H, 52, 15))
A_s_el, A_s_ella = primero(H, 52, M, 45, 15, I), primero(M, 45, H, 52, 15, I)
assert abs(A_s_el + A_s_ella - A_s) < 1e-12
igual("r6-A", A_s); igual("r6-a", a_s); igual("r6-P", 100_000 * A_s / a_s); igual("r6-A-el", A_s_el); igual("r6-A-ella", A_s_ella); igual("r6-P-ella", 100_000 * A_s_el / a_s); igual("r6-P-el", 100_000 * A_s_ella / a_s)
impresa("r6-P", 100_000 * dato("r6-A") / dato("r6-a")); impresa("r6-P-ella", 100_000 * dato("r6-A-el") / dato("r6-a")); impresa("r6-P-el", 100_000 * dato("r6-A-ella") / dato("r6-a"))
assert dato("r6-P-ella") + dato("r6-P-el") == dato("r6-P") and abs(dato("r6-A-el") + dato("r6-A-ella") - dato("r6-A")) < 1e-9
igual("r6-parte-ella", 100 * A_s_el / A_s); impresa("r6-parte-ella", 100 * dato("r6-P-ella") / dato("r6-P")); igual("r6-p-el", 100 * primero(H, 52, M, 45, 15)); igual("r6-p-ella", 100 * primero(M, 45, H, 52, 15))
impresa("r6-mitad", dato("r6-P") / 2); igual("r6-mitad", 100_000 * A_s / a_s / 2, 0.51)                                 # la mitad de la prima impresa

# R8.6, claves r7: diez años después
igual("r7-B", B_rev); impresa("r7-anual", 12 * dato("r7-B"))
am75, am78 = renta(pasos_vida(M, 75), m=12), renta(pasos_vida(H, 78), m=12)
rev75 = valor_estados(cadena(M, 75, H, 78))[2]
igual("r7-am-x", am75); igual("r7-am-y", am78); igual("r7-rev", rev75); igual("r7-u-dos", am75 + 0.6 * rev75, 6e-4); igual("r7-u-el", 0.6 * am78, 6e-4)
impresa("r7-u-dos", dato("r7-am-x") + 0.60 * dato("r7-rev")); impresa("r7-u-el", 0.60 * dato("r7-am-y"))
impresa("r7-V-dos", dato("r7-anual") * dato("r7-u-dos")); impresa("r7-V-ella", dato("r7-anual") * dato("r7-am-x")); impresa("r7-V-el", dato("r7-anual") * dato("r7-u-el")); impresa("r7-libera", dato("r7-V-dos") - dato("r7-V-ella"))
igual("p10-xy-u", PEN[10][0]); igual("p10-ella-u", PEN[10][1]); igual("p10-el-u", PEN[10][2])
impresa("r7-media", dato("p10-xy-u") * dato("r7-V-dos") + dato("p10-ella-u") * dato("r7-V-ella") + dato("p10-el-u") * dato("r7-V-el"))
w10 = 1.04 ** -np.arange(11)
u_pag = sum(w10[k] * ((1 - c12) * (PEN[k][0] + PEN[k][1] + 0.6 * PEN[k][2]) + c12 * 1.04**-1 * (PEN[k + 1][0] + PEN[k + 1][1] + 0.6 * PEN[k + 1][2])) for k in range(10))
igual("r7-u-pagado", u_pag); igual("r7-v10", 1.04**-10); impresa("r7-pagado", dato("r7-anual") * dato("r7-u-pagado")); impresa("r7-media-hoy", dato("r7-media") * dato("r7-v10"))
impresa("r7-suma", dato("r7-pagado") + dato("r7-media-hoy")); assert abs(dato("r7-suma") - 60_000) <= 5
exacto = 12 * B_rev * (u_pag + 1.04**-10 * (PEN[10][0] * (am75 + 0.6 * rev75) + PEN[10][1] * am75 + PEN[10][2] * 0.6 * am78))
assert abs(exacto - 60_000) < 1e-6                                                                                    # con todos los decimales, la suma es el capital
assert dato("r7-V-el") < dato("r7-V-dos") / 2                                                                         # "baja a menos de la mitad"
for fila, p_, u_, V_ in zip(cuadro("cap08_tresestados"), PEN[10], (dato("r7-u-dos"), dato("r7-am-x"), dato("r7-u-el"), 0), (dato("r7-V-dos"), dato("r7-V-ella"), dato("r7-V-el"), 0)):
    celda(fila[1], p_); celda(fila[2], u_); celda(fila[3], V_)

# fuera del libro, claves r8: el choque común y el crédito
E8 = dato("r8-eta")
CRD = cadena(H, 40, M, 38, eta=E8)
A_d, a_d = seguro(pasos_conj(H, 40, M, 38, 20, E8)), renta(pasos_conj(H, 40, M, 38, 20, E8))
igual("r8-eta", 0.0005); igual("r8-A", A_d); igual("r8-a", a_d); impresa("r8-P", 80_000 * dato("r8-A") / dato("r8-a")); igual("r8-P", 80_000 * A_d / a_d, 0.02)
impresa("r8-baja", 100 * (1 - dato("r8-P") / dato("cr-P"))); igual("r8-alguna", 100 * (1 - CRD[20][0])); igual("r8-p20", 100 * CRD[20][0]); igual("r8-p20-ind", 100 * CRE[20][0])
igual("r8-exp", E8 * 20); impresa("r8-p20", dato("r8-p20-ind") * math.exp(dato("r8-exp")))
assert min(q(M, y) for y in range(38, 105)) > E8 and min(q(H, y) for y in range(40, 105)) > E8 and CRD.min() > -1e-12

# ================================================================ ejercicios del final
impresa("f1-dif", dato("a-u") - dato("a-xy")); impresa("f1-valor", 12 * (400 * dato("am-xy") + 250 * dato("f1-dif"))); igual("f1-valor", 12 * (400 * amxy + 250 * (v_ella + v_el)), 3)
A50, a50 = seguro(pasos_conj(H, 50, M, 48, 10)), renta(pasos_conj(H, 50, M, 48, 10))
igual("f2-A", A50); igual("f2-a", a50); igual("f2-V", 80_000 * A50 - 80_000 * A_cr / a_cr * a50); impresa("f2-V", 80_000 * dato("f2-A") - dato("cr-P") * dato("f2-a"))
impresa("f3-cov", dato("e-viuda") * dato("e-viudo"))
kx = np.array([M.l(65 + k) - M.l(65 + k + 1) for k in range(41)]) / M.l(65); ky = np.array([H.l(68 + k) - H.l(68 + k + 1) for k in range(41)]) / H.l(68)   # años enteros que vive cada uno
K = np.arange(41)
conj = kx[:, None] * ky[None, :]
mn, mx = np.minimum.outer(K, K), np.maximum.outer(K, K)
cov = (conj * mn * mx).sum() - (conj * mn).sum() * (conj * mx).sum()
igual("f3-cov", cov, 0.06)                                                                                            # con las esperanzas impresas
igual("f4-axy", 1 / 0.09); igual("f4-au", 1 / 0.06 + 1 / 0.07 - 1 / 0.09); igual("f4-orden", 100 * 0.02 / 0.05)
t_ = np.linspace(0, 400, 400_001)                                                                                     # las mismas integrales, hechas con números
f_xy = np.exp(-0.09 * t_); f_u = np.exp(-0.04 * t_) * (np.exp(-0.02 * t_) + np.exp(-0.03 * t_) - np.exp(-0.05 * t_))
trap = lambda y_: float(((y_[1:] + y_[:-1]) / 2).sum() * (t_[1] - t_[0]))
assert abs(trap(f_xy) - 1 / 0.09) < 1e-5 and abs(trap(f_u) - dato("f4-au")) < 6e-3 and abs(trap(0.02 * np.exp(-0.05 * t_)) - 0.4) < 1e-6
sola = np.maximum.outer(K, K) - K[None, :]                                                                            # años que ella sobrevive a él: max(Kx - Ky, 0)
m1, m2 = (conj * sola).sum(), (conj * sola**2).sum()
assert abs(m1 - PEN[1:, 1].sum()) < 1e-9
igual("f5-n", 10_000); igual("f5-se-p", 100 * math.sqrt(o_el * (1 - o_el) / 10_000)); igual("f5-se-w", math.sqrt((m2 - m1**2) / 10_000))
rng = np.random.default_rng(8)
sx_, sy_ = rng.choice(41, 10_000, p=kx), rng.choice(41, 10_000, p=ky)
el_primero = (sy_ < sx_) | ((sy_ == sx_) & (rng.random(10_000) < 0.5))
assert abs(el_primero.mean() - o_el) < 4 * math.sqrt(o_el * (1 - o_el) / 10_000) and abs(np.maximum(sx_ - sy_, 0).mean() - m1) < 4 * math.sqrt((m2 - m1**2) / 10_000)
print(f"simulación de 10,000 parejas: él fallece primero en el {100 * el_primero.mean():.1f} %; ella pasa sola {np.maximum(sx_ - sy_, 0).mean():.2f} años")
edad = next(y for y in range(30, 100) if pen(sum(valor_estados(cadena(M, 65, H, y))) - c12) >= 300)
igual("f6-edad", edad); igual("f6-pen", pen(sum(valor_estados(cadena(M, 65, H, edad))) - c12)); igual("f6-antes", pen(sum(valor_estados(cadena(M, 65, H, edad - 1))) - c12))

# ================================================================ cifras de apoyo (respuestas y cuaderno del docente)
impresa("a-rev-x", dato("a-x") - dato("a-xy")); igual("a-rev-x", v_ella, 1.1e-4); igual("am-y", amy); impresa("am-y", dato("a-y") - c12)
igual("baja-rev-pct", 100 * (1 - B_rev / B_sola)); igual("co-ella", 20_000 * A1_ella); igual("co-primera", 20_000 * Axy)
igual("e-u-0", eu); igual("e-viuda-0", PEN[1:, 1].sum()); igual("e-viudo-0", PEN[1:, 2].sum())
igual("eta-f20", math.exp(20 * ETA)); igual("eta-i", 100 * (1.04 * math.exp(-ETA) - 1)); igual("eta-mil", 1_000 * ETA)
assert abs(renta(pasos_conj(M, 65, H, 68), i=1.04 * math.exp(-ETA) - 1) - axy_d) < 1e-10                             # el choque equivale a descontar a una tasa algo menor
impresa("eta-seg-baja", dato("seg-xy") - dato("eta-seg")); impresa("eta-sube", dato("eta-pen") - dato("pen-ult"))
igual("f4-exy", 1 / 0.05); igual("f5-dt", math.sqrt(m2 - m1**2)); igual("ord-el-pct", 100 * o_el); igual("ord-ella-pct", 100 * o_ella)
impresa("r8-dif", dato("cr-suma") - dato("r8-P")); igual("r8-f20", math.exp(20 * E8)); igual("r8-juntos", 100 * (1 - math.exp(-20 * E8)))
impresa("vi-resto", dato("vi-todo") - dato("vi-valor")); igual("vi-resto", 2_400 * (t_ella - viudedad(H, 45, M, 42, 20)), 1.01); igual("x22-rev-ella", 0.5 * pen(ot_dos + ot_el - c12 + 0.5 * ot_ella, 100_000))

# pasos intermedios de las soluciones del cuaderno
for clave, valor in zip(("x", "y", "xy", "ella", "el"), (PEN[15][0] + PEN[15][1], PEN[15][0] + PEN[15][2], PEN[15][0], PEN[15][1], PEN[15][2])):
    igual(f"p15-{clave}", 100 * valor)
assert [N.V[f"p15-{c}"] for c in ("x", "y", "xy", "ella", "el")] == e15[1:6]                                           # son las celdas del cuadro
impresa("p15-uno", dato("p15-ella") + dato("p15-el"))
for pct in (50, 75):
    impresa(f"x21-{pct}-am", dato("am-x") + pct / 100 * dato("a-rev")); impresa(f"x21-{pct}", pen(dato(f"x21-{pct}-am"))); igual(f"x21-{pct}-am", amx + pct / 100 * v_el, 6e-4)
impresa("x22-am", dato("x22-ax") - c12); impresa("x22-au", dato("x22-ax") + dato("x22-ay") - dato("x22-axy")); impresa("x22-amu", dato("x22-au") - c12)
impresa("x22-arev", dato("x22-ay") - dato("x22-axy")); impresa("x22-amrev", dato("x22-am") + 0.5 * dato("x22-arev"))
impresa("x22-sola", pen(dato("x22-am"), 100_000)); impresa("x22-ult", pen(dato("x22-amu"), 100_000)); impresa("x22-rev", pen(dato("x22-amrev"), 100_000))
igual("x22-am", ot_dos + ot_el - c12); igual("x22-au", ot_dos + ot_el + ot_ella, 1.1e-4); igual("x22-amu", ot_dos + ot_el + ot_ella - c12, 6e-4); igual("x22-arev", ot_ella, 1.1e-4); igual("x22-amrev", ot_dos + ot_el - c12 + 0.5 * ot_ella, 1.1e-3)
impresa("x22-baja-pct", 100 * (1 - dato("x22-ult") / dato("x22-sola")))
for hijo in (4, 9):
    impresa(f"x42-d{hijo}", dato(f"x42-c{hijo}") - dato(f"x42-t{hijo}")); impresa(f"x42-v{hijo}", 1_800 * dato(f"x42-d{hijo}"))
    igual(f"x42-d{hijo}", cierta(18 - hijo) - renta(pasos_vida(M, 36, 18 - hijo), m=12), 1.1e-4)
impresa("x61-au", dato("a-x") + dato("a-y") - dato("x61-axy")); impresa("x61-amu", dato("x61-au") - c12); impresa("x61-ult", pen(dato("x61-amu")))
impresa("x61-arev", dato("a-y") - dato("x61-axy")); impresa("x61-amrev", dato("am-x") + 0.60 * dato("x61-arev")); impresa("x61-rev", pen(dato("x61-amrev")))
igual("x61-au", ax + ay - axy_5, 1.1e-4); igual("x61-amu", ax + ay - axy_5 - c12, 6e-4); igual("x61-arev", ay - axy_5, 1.1e-4); igual("x61-amrev", amx + 0.6 * (ay - axy_5), 1.1e-3)
impresa("x61-sube-ult", dato("x61-ult") - dato("pen-ult")); impresa("x61-sube-rev", dato("x61-rev") - dato("pen-rev"))
igual("eta-axy-3", axy_d); igual("eta-au-3", au_d)
igual("x41-q-ella", 100 * (1 - M.l(65) / M.l(36))); igual("x41-q-el", 100 * (1 - H.l(65) / H.l(45))); igual("x51-mismo", 100 * primero(H, 40, H, 38))
impresa("x62-parte", 100 * 0.60 * dato("a-rev") / dato("am-rev")); igual("x62-parte", 100 * 0.6 * v_el / (amx + 0.6 * v_el))
assert round(dato("x11-alguna") / dato("x11-dos")) == 40 and dato("x41-valor") < dato("vi-valor") / 2                # dos frases del cuaderno

faltan = sorted(set(N.V) - vistas)
print(len(vistas), "de", len(N.V), "comprobadas. Sin segunda vía:", ", ".join(faltan) or "ninguna")

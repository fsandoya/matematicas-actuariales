"""Comprueba por una segunda vía los resultados del capítulo 9. Las probabilidades de salida de cada año se obtienen aquí
integrando numéricamente las fuerzas, sin la fórmula del teorema; los valores y las rentas, por recursión hacia atrás desde
la última edad; la cadena de estados, con bucles sobre las probabilidades de un año; y las ecuaciones de Kolmogorov, con un
integrador de paso variable. Los ejemplos y los ejercicios se repiten con los datos impresos. No usa estados.py ni seguros.py."""
import math

from scipy.integrate import solve_ivp
from scipy.optimize import fsolve

from cap02_numeros import GRUPO
from cap06_numeros import N as N6
from cap09_numeros import N
from mortalidad import iess2020

H, M = iess2020("h"), iess2020("m")
num = N.__getitem__
dato = num                                             # el número tal como está impreso
I = 0.04
v, c12, SUP = 1 / 1.04, 11 / 24, 0.97
vistas = set()


def decimales(clave):
    texto = N.V[clave].replace("{,}", "")
    return len(texto.split(".")[1]) if "." in texto else 0


def igual(clave, valor, tol=None):
    """Compara con el número impreso; sin tolerancia solo se admite su redondeo."""
    tol = tol or 0.5 * 10 ** -decimales(clave) + 1e-9
    assert abs(num(clave) - valor) <= tol, (clave, num(clave), valor)
    vistas.add(clave)
    print(f"{clave:16s} libro {num(clave):>12}   segunda vía {valor:.6f}")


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


def vive(t, x, n):
    """Probabilidad de vivir n años más según la tabla, año por año."""
    return math.prod(1 - q(t, y) for y in range(x, x + n))


t_inv = lambda y: 0.0005 * 1.08 ** (y - 30)                                 # las hipótesis de (9.5)
t_rot = lambda y: 0.02 + 0.10 * 0.9 ** (y - 20)


def simpson(f, n=200):
    h = 1 / n
    return h / 3 * (f(0.0) + f(1.0) + 4 * sum(f((2 * k + 1) * h) for k in range(n // 2)) + 2 * sum(f(2 * k * h) for k in range(1, n // 2)))


def salidas(tasas):
    """Probabilidad de salir en el año por cada causa y de seguir. La de salir se integra: seguir hasta s y salir entonces."""
    mus = [-math.log(1 - x) for x in tasas]
    total = sum(mus)
    tiempo = simpson(lambda s: math.exp(-total * s))                        # integral de la probabilidad de seguir hasta s
    return [m * tiempo for m in mus], math.prod(1 - x for x in tasas)


def tabla_de(tasas):
    """Una fila por año con (seguir, salir por fallecimiento, por invalidez, por la tercera causa)."""
    return [(p, *sal) for sal, p in (salidas(list(ts)) for ts in tasas)]


def tabla(t, x0, x1=65, rot=True, inv=1.0):
    return tabla_de([(q(t, y), inv * t_inv(y), t_rot(y) if rot else 0.0) for y in range(x0, x1)])


def sigue(tab, k):
    return math.prod(f[0] for f in tab[:k])


def sale(tab, causa, desde=0, hasta=None):
    """Probabilidad de salir por la causa (1 fallecimiento, 2 invalidez, 3 la tercera) entre los años desde y hasta."""
    return sum(sigue(tab, k) * tab[k][causa] for k in range(desde, len(tab) if hasta is None else hasta))


def valor(tab, pago, final=0.0):
    """Hacia atrás: pago(k) es lo que se cobra al final del año k+1 según la causa; final, el valor de seguir al terminar."""
    val = final
    for k in reversed(range(len(tab))):
        p, *sal = tab[k]
        val = v * (sum(s * b for s, b in zip(sal, pago(k))) + p * val)
    return val


def renta_grupo(tab):
    a = 0.0
    for f in reversed(tab):
        a = 1 + v * f[0] * a
    return a


def vitalicia(t, y, sup=1.0, hasta=106):
    """Renta anticipada de 1 al año, hacia atrás; sup multiplica la supervivencia de cada año (inválidos)."""
    a = 0.0
    for z in reversed(range(y, hasta)):
        a = 1 + v * sup * (1 - q(t, z)) * a
    return a


def temporal(t, y, n):
    A = 0.0
    for z in reversed(range(y, y + n)):
        A = v * (q(t, z) + (1 - q(t, z)) * A)
    return A


def paso(t, y, rot=False, x1=65):
    """Probabilidades de un año: del activo (seguir, invalidez, fallecimiento, rotación) y del inválido (seguir)."""
    if y < x1:
        sal, p = salidas([q(t, y), t_inv(y), t_rot(y) if rot else 0.0])
        activo = (p, sal[1], sal[0], sal[2])
    else:
        activo = (1 - q(t, y), 0.0, q(t, y), 0.0)
    return activo, SUP * (1 - q(t, y))


def camino(t, x, n, rot=False):
    """Probabilidad de estar activo, inválido o fallecido al cabo de 0, 1... n años para quien hoy está activo."""
    act, inv, fal = 1.0, 0.0, 0.0
    lista = [(act, inv, fal)]
    for k in range(n):
        (p00, p01, p02, _), p11 = paso(t, x + k, rot)
        act, inv, fal = act * p00, act * p01 + inv * p11, fal + act * p02 + inv * (1 - p11)
        lista.append((act, inv, fal))
    return lista


def rentas_estado(t, x, n):
    """Rentas anticipadas de n pagos como máximo, hacia atrás: activo que sigue activo, activo que está inválido, inválido."""
    a00 = a01 = a11 = 0.0
    for k in reversed(range(n)):
        (p00, p01, _, _), p11 = paso(t, x + k)
        a00, a01, a11 = 1 + v * p00 * a00, v * (p00 * a01 + p01 * a11), 1 + v * p11 * a11
    return a00, a01, a11


def seguros_estado(t, x, n):
    """Valor de 1 al final del año del fallecimiento en n años: de un activo por cualquier camino, de un activo que fallece activo y de un inválido."""
    b0 = c0 = b1 = 0.0
    for k in reversed(range(n)):
        (p00, p01, p02, _), p11 = paso(t, x + k)
        b0, c0, b1 = v * (p02 + p00 * b0 + p01 * b1), v * (p02 + p00 * c0), v * (1 - p11 + p11 * b1)
    return b0, c0, b1


def euler(mu, pasos, total):
    """Método de Euler con bucles sobre los estados: total pasos de 1/pasos de año, desde el estado 0."""
    n, h = len(mu), 1 / pasos
    p = [1.0] + [0.0] * (n - 1)
    lista = [p]
    for _ in range(total):
        p = [p[j] + h * sum(p[k] * mu[k][j] - p[j] * mu[j][k] for k in range(n) if k != j) for j in range(n)]
        lista.append(p)
    return lista


def integra(mu, t):
    """Las ecuaciones de Kolmogorov con un integrador de paso variable y tolerancia muy pequeña."""
    n = len(mu)
    f = lambda s, p: [sum(p[k] * mu[k][j] - p[j] * mu[j][k] for k in range(n) if k != j) for j in range(n)]
    return solve_ivp(f, (0, t), [1.0] + [0.0] * (n - 1), rtol=1e-11, atol=1e-13, method="DOP853").y[:, -1]


def empresa(rot=True, inv=1.0):
    """Por grupo de edad: personas que se jubilan, fallecen, quedan inválidas y se van, en valor esperado."""
    grupos = []
    for edad, hombres, mujeres in GRUPO:
        suma = [0.0] * 4
        for t, n in ((H, hombres), (M, mujeres)):
            tab = tabla(t, edad, rot=rot, inv=inv)
            for j, x in enumerate((sigue(tab, len(tab)), sale(tab, 1), sale(tab, 2), sale(tab, 3))):
                suma[j] += n * x
        grupos.append(suma)
    return grupos


def promesas(t, x, rot=True, inv=1.0, pen_jub=3600, jub=65):
    """Valor de la jubilación, la invalidez y el fallecimiento en servicio, y renta de los aportes, por recursión hacia atrás."""
    tab = tabla(t, x, jub, rot, inv)
    v_jub = valor(tab, lambda k: (0, 0, 0), final=pen_jub * (vitalicia(t, jub) - c12))
    v_inv = valor(tab, lambda k: (0, 3600 * (vitalicia(t, x + k + 1, SUP) - c12), 0))
    v_fal = valor(tab, lambda k: (20_000, 0, 0))
    return (v_jub, v_inv, v_fal), renta_grupo(tab)


def plan(rot=True, pen_jub=3600):
    grupos, rentas = [], 0.0
    for edad, hombres, mujeres in GRUPO:
        suma = [0.0, 0.0, 0.0]
        for t, n in ((H, hombres), (M, mujeres)):
            vals, a = promesas(t, edad, rot, pen_jub=pen_jub)
            suma = [s + n * x for s, x in zip(suma, vals)]
            rentas += n * a
        grupos.append(suma)
    return grupos, rentas


total = lambda grupos: sum(map(sum, grupos))

# ---------------------------------------------------------------- hipótesis
impresa("h-inv-a", 0.0005); impresa("h-inv-b", 1.08); impresa("h-rot-a", 0.02); impresa("h-rot-b", 0.10); impresa("h-rot-c", 0.9); impresa("h-sup", 100 * SUP); impresa("h-sup-u", SUP)
assert abs(dato("h-inv-a") * dato("h-inv-b") ** 15 - t_inv(45)) < 1e-15 and abs(dato("h-rot-a") + dato("h-rot-b") * dato("h-rot-c") ** 25 - t_rot(45)) < 1e-15
assert abs(t_inv(30) - 1 / 2000) < 1e-15 and abs(t_inv(31) / t_inv(30) - 1.08) < 1e-12 and abs(t_rot(20) - 0.12) < 1e-15 and 0.02 < t_rot(64) < 0.0215      # frases del texto

# ---------------------------------------------------------------- 9.1 la tabla y la empresa
T27 = tabla(H, 27)
l = lambda x: 100_000 * sigue(T27, x - 27)
d = lambda causa, x: l(x) * T27[x - 27][causa]
C1 = cuadro("cap09_tabla")
for fila, x in zip(C1, (27, 36, 40, 45, 50, 56, 64)):
    assert int(fila[0]) == x
    celda(fila[1], l(x)); celda(fila[2], d(1, x)); celda(fila[3], d(2, x)); celda(fila[4], d(3, x)); celda(fila[5], 1000 * (1 - T27[x - 27][0]))
assert C1[-1][0] == "65" and len(C1) == 8
celda(C1[-1][1], l(65))
igual("e1-l45", l(45)); igual("e1-l65", l(65))
for clave, causa in (("dm", 1), ("di", 2), ("dr", 3)):
    igual(f"e1-{clave}", sum(d(causa, y) for y in range(45, 65)))
assert dato("e1-l45") - dato("e1-l65") == dato("e1-dm") + dato("e1-di") + dato("e1-dr") and C1[3][1] == N.V["e1-l45"].replace("{,}", "") and C1[-1][1] == N.V["e1-l65"].replace("{,}", "")
T45 = tabla(H, 45)
impresa("e1-jub", dato("e1-l65") / dato("e1-l45")); igual("e1-jub", sigue(T45, 20))
impresa("e1-pj", 100 * dato("e1-l65") / dato("e1-l45")); igual("e1-pj", 100 * sigue(T45, 20))
for clave, causa, suma in (("pm", 1, "dm"), ("pi", 2, "di"), ("pr", 3, "dr")):
    impresa(f"e1-{clave}", 100 * dato(f"e1-{suma}") / dato("e1-l45")); igual(f"e1-{clave}", 100 * sale(T45, causa))
assert abs(sum(dato(f"e1-{c}") for c in ("pj", "pm", "pi", "pr")) - 100) < 1e-9
igual("e1-vivo", math.prod(1 - H.q(y) for y in range(45, 65)))
E = empresa()
C2 = cuadro("cap09_empresa")
for fila, g, ex in zip(C2, GRUPO, E):
    assert int(fila[0]) == g[0] and int(fila[1]) == g[1] + g[2] and abs(sum(float(c) for c in fila[2:]) - (g[1] + g[2])) < 1e-9
    for texto, x in zip(fila[2:], ex):
        celda(texto, x, 0.1)                                                 # las filas se redondean para que sumen las personas del grupo
for j, clave in enumerate(("jub", "fal", "inv", "rot")):
    impresa(f"caso-{clave}1", sum(float(f[2 + j]) for f in C2)); igual(f"caso-{clave}1", sum(e[j] for e in E), 0.1)
    impresa(f"caso-{clave}", dato(f"caso-{clave}1")); igual(f"caso-{clave}", sum(e[j] for e in E))
assert sum(dato(f"caso-{c}") for c in ("jub", "fal", "inv", "rot")) == 400 and abs(sum(dato(f"caso-{c}1") for c in ("jub", "fal", "inv", "rot")) - 400) < 1e-9
igual("caso-vivos", sum(n * math.prod(1 - t.q(y) for y in range(g[0], 65)) for g in GRUPO for t, n in ((H, g[1]), (M, g[2]))))
assert float(C2[0][2]) / float(C2[0][1]) < 0.25                                                                        # "menos de la cuarta parte"
f56 = C1[5]
for clave, col, causa in (("fal", 2, 1), ("inv", 3, 2), ("rot", 4, 3)):
    impresa(f"r11-{clave}", float(f56[col]) / float(f56[1])); igual(f"r11-{clave}", T27[56 - 27][causa], 2e-5)
impresa("r11-p", 1 - sum(dato(f"r11-{c}") for c in ("fal", "inv", "rot"))); igual("r11-p", T27[56 - 27][0], 2e-5)
for clave, col in (("l", 1), ("dm", 2), ("di", 3), ("dr", 4)):
    impresa(f"x11-{clave}", float(f56[col]))
d13 = sum(d(3, y) for y in range(45, 56))
igual("x13-l36", l(36)); igual("x13-d", d13)
impresa("r13-a", dato("x13-d") / dato("x13-l36")); impresa("r13-b", dato("x13-d") / dato("e1-l45"))
igual("r13-a", sale(tabla(H, 36), 3, 9, 20)); igual("r13-b", sale(T45, 3, 0, 11))
assert dato("r13-b") > dato("r13-a")

# ---------------------------------------------------------------- 9.2 tasas independientes y probabilidades
t45 = [q(H, 45), t_inv(45), t_rot(45)]
for c, x in zip("mir", t45):
    igual(f"e2-q{c}", x)
qs = [dato(f"e2-q{c}") for c in "mir"]
impresa("e2-p", math.prod(1 - x for x in qs)); impresa("e2-qt", 1 - dato("e2-p"))
for c, x in zip("mir", qs):
    impresa(f"e2-mu{c}", -math.log(1 - x))
impresa("e2-mut", sum(dato(f"e2-mu{c}") for c in "mir"))
sal45, p45 = salidas(t45)
igual("e2-p", p45); igual("e2-qt", 1 - p45); igual("e2-mut", -math.log(p45), 1.1e-6)
for c, s, x in zip("mir", sal45, qs):
    impresa(f"e2-d{c}", dato(f"e2-mu{c}") / dato("e2-mut") * dato("e2-qt")); igual(f"e2-d{c}", s)
    assert dato(f"e2-d{c}") < x                                                                                         # "algo menores que sus tasas"
impresa("e2-qm-cien", 1e5 * dato("e2-qm")); impresa("e2-dm-cien", 1e5 * dato("e2-dm"))
S = empresa(rot=False)
igual("sr-fal", sum(e[1] for e in S)); igual("sr-inv", sum(e[2] for e in S))
assert dato("sr-fal") > dato("caso-fal1") and dato("sr-inv") > dato("caso-inv1") and all(e[3] == 0 for e in S)
for c, x in zip("mir", (q(H, 60), t_inv(60), t_rot(60))):
    igual(f"x21-q{c}", x)
sal60, p60 = salidas([dato(f"x21-q{c}") for c in "mir"])                    # con las tasas del enunciado
impresa("r21-p", p60); impresa("r21-qt", 1 - dato("r21-p")); impresa("r21-suma", sum(dato(f"x21-q{c}") for c in "mir"))
for c, s in zip("mir", sal60):
    impresa(f"r21-mu{c}", -math.log(1 - dato(f"x21-q{c}")))
impresa("r21-mut", sum(dato(f"r21-mu{c}") for c in "mir"))
for c, s in zip("mir", sal60):
    impresa(f"r21-d{c}", s); impresa(f"r21-d{c}", dato(f"r21-mu{c}") / dato("r21-mut") * dato("r21-qt"))
assert dato("r21-suma") > dato("r21-qt") and abs(sum(dato(f"r21-d{c}") for c in "mir") - dato("r21-qt")) < 1.5e-5
CAUSAS = ("fal", "inv", "rot")
obs = [2 / 2000, 3 / 2000, 240 / 2000]
ind = fsolve(lambda z: [a - b for a, b in zip(salidas(list(z))[0], obs)], obs, xtol=1e-12)      # tasas que devuelven las salidas observadas
for c, x, y in zip(CAUSAS, obs, ind):
    impresa(f"r22-q-{c}", x); impresa(f"r22-i-{c}", 1 - (1 - sum(obs)) ** (x / sum(obs))); igual(f"r22-i-{c}", y)
igual("r22-sube-fal", 100 * (ind[0] / obs[0] - 1)); igual("r22-sube-rot", 100 * (ind[2] / obs[2] - 1))
impresa("r22-tot", sum(obs)); impresa("r22-p", 1 - dato("r22-tot"))
assert round(100 * (ind[1] / obs[1] - 1), 1) == dato("r22-sube-fal")       # la invalidez sube lo mismo que el fallecimiento

# ---------------------------------------------------------------- 9.3 el crédito con cobertura de invalidez
TC = tabla(H, 40, 60, rot=False)
Am, Ai, aC = valor(TC, lambda k: (1, 0, 0)), valor(TC, lambda k: (0, 1, 0)), renta_grupo(TC)
A0, a0 = temporal(H, 40, 20), vitalicia(H, 40, hasta=60)
P0 = 80_000 * A0 / a0                                                       # el seguro del capítulo 6, que solo cubre el fallecimiento
assert round(P0) == N6["caso-P"] and round(80_000 * A0) == N6["caso-unica"]
igual("cr-Am", Am); igual("cr-Ai", Ai); impresa("cr-A", dato("cr-Am") + dato("cr-Ai")); igual("cr-A", Am + Ai, 1.1e-5)
impresa("cr-unica", 80_000 * dato("cr-A")); igual("cr-unica", 80_000 * (Am + Ai), 1.0)
igual("cr-a", aC); impresa("cr-P", dato("cr-unica") / dato("cr-a")); igual("cr-P", 80_000 * (Am + Ai) / aC)
impresa("cr-fal", 80_000 * dato("cr-Am")); impresa("cr-mas", dato("cr-P") - N6["caso-P"])
assert abs(Am + Ai + 0.04 * v * aC + v ** 20 * sigue(TC, 20) - 1) < 1e-12                                                # cobrar, o pagar primas hasta el final
assert 0.60 < dato("cr-P") / N6["caso-P"] - 1 < 2 / 3 and dato("cr-fal") < N6["caso-unica"]                             # "casi dos tercios más"
impresa("x31-qa", 0.00015); impresa("x31-qo", 0.00035)
impresa("r31", v * (100_000 * dato("x31-qa") + 50_000 * dato("x31-qo")))
impresa("r32-unica", 80_000 * (dato("cr-Am") + 0.5 * dato("cr-Ai"))); impresa("r32-P", dato("r32-unica") / dato("cr-a"))
igual("r32-unica", 80_000 * (Am + Ai / 2), 1.0); igual("r32-P", 80_000 * (Am + Ai / 2) / aC, 1.0)
TM36 = tabla(M, 36)
A36, a36 = valor(TM36, lambda k: (1, 0, 0)), renta_grupo(TM36)
igual("x33-A", A36); igual("x33-a", a36); igual("x33-A-sin", valor(tabla(M, 36, rot=False), lambda k: (1, 0, 0)))
impresa("r33-valor", 20_000 * dato("x33-A")); impresa("r33-aporte", dato("r33-valor") / dato("x33-a"))
igual("r33-valor", 20_000 * A36, 1.0); igual("r33-aporte", 20_000 * A36 / a36, 0.05)
assert dato("x33-A-sin") > dato("x33-A")

# ---------------------------------------------------------------- 9.4 la cadena activo, inválido, fallecido
(p00, p01, p02, _), _ = paso(H, 40)
(r00, r01, _, _), r11 = paso(H, 41)
igual("m40-00", p00); igual("m40-01", p01); igual("m40-02", p02); igual("m41-00", r00); igual("m41-01", r01); igual("m41-11", r11)
assert abs(dato("m40-00") + dato("m40-01") + dato("m40-02") - 1) < 1e-9
impresa("c2-00", dato("m40-00") * dato("m41-00")); impresa("c2-01", dato("m40-00") * dato("m41-01") + dato("m40-01") * dato("m41-11"))
impresa("c2-02", 1 - dato("c2-00") - dato("c2-01"))
K40 = camino(H, 40, 25)
igual("c2-00", K40[2][0]); igual("c2-01", K40[2][1]); igual("c2-02", K40[2][2])
C3 = cuadro("cap09_estados")
for fila, k in zip(C3, (5, 10, 15, 20, 25)):
    assert int(fila[0]) == k and int(fila[1]) == 40 + k and abs(sum(float(c) for c in fila[2:5]) - 100) < 1e-9
    for texto, x in zip(fila[2:5], K40[k]):
        celda(texto, 100 * x, 0.01)
    celda(fila[5], 100 * math.prod(1 - H.q(y) for y in range(40, 40 + k)))
    assert float(fila[5]) > float(fila[2]) + float(fila[3])                                                             # los inválidos fallecen más
a00, a01, _ = rentas_estado(H, 40, 25)
assert abs(sum(v ** k * K40[k][1] for k in range(25)) - a01) < 1e-12 and abs(sum(v ** k * K40[k][0] for k in range(25)) - a00) < 1e-12
PRIMA = 6000 * a01 / a00
igual("ri-a01", a01); igual("ri-a00", a00); impresa("ri-P", 6000 * dato("ri-a01") / dato("ri-a00")); igual("ri-P", PRIMA)
(m00, m01, _, _), _ = paso(M, 50)
(n00, n01, _, _), n11 = paso(M, 51)
igual("x41-a00", m00); igual("x41-a01", m01); igual("x41-b00", n00); igual("x41-b01", n01); igual("x41-b11", n11)
impresa("r41-00", dato("x41-a00") * dato("x41-b00")); impresa("r41-01", dato("x41-a00") * dato("x41-b01") + dato("x41-a01") * dato("x41-b11"))
impresa("r41-02", 1 - dato("r41-00") - dato("r41-01"))
KM = camino(M, 50, 2)
igual("r41-00", KM[2][0]); igual("r41-01", KM[2][1]); igual("r41-02", KM[2][2], 1.1e-5)
p12 = 1 - math.prod(SUP * (1 - H.q(y)) for y in range(50, 60))
igual("x42-p01", K40[10][1]); igual("x42-p12", p12); impresa("r42", 100 * dato("x42-p01") * dato("x42-p12")); igual("r42", 100 * K40[10][1] * p12, 0.006)
c00, c01, _ = rentas_estado(M, 40, 20)
igual("x43-a01", c01); igual("x43-a00", c00); impresa("r43", 9000 * dato("x43-a01") / dato("x43-a00")); igual("r43", 9000 * c01 / c00)

# ---------------------------------------------------------------- 9.5 la enfermedad con recuperación
MU = [[0, 0.08, 0.002], [1.5, 0, 0.03], [0, 0, 0]]
impresa("mu-01", MU[0][1]); impresa("mu-10", MU[1][0]); impresa("mu-02", MU[0][2]); impresa("mu-12", MU[1][2])
impresa("mu-cada", 1 / dato("mu-01")); impresa("mu-dura", 12 / (dato("mu-10") + dato("mu-12")))
h = 1 / 12
impresa("eu1-01", h * dato("mu-01")); impresa("eu1-00", 1 - h * (dato("mu-01") + dato("mu-02")))
impresa("eu2-01", dato("eu1-01") + h * (dato("eu1-00") * dato("mu-01") - dato("eu1-01") * (dato("mu-10") + dato("mu-12"))))
MES = euler(MU, 12, 120)
igual("eu1-01", MES[1][1]); igual("eu1-00", MES[1][0]); igual("eu2-01", MES[2][1]); igual("eu-m-01", MES[12][1])
EX1, EX10 = integra(MU, 1), integra(MU, 10)
MEDIO, DIA = euler(MU, 2, 20), euler(MU, 360, 3600)
igual("ex1-01", EX1[1]); igual("eu-s-01", MEDIO[2][1]); igual("eu-d-01", DIA[360][1])
assert dato("eu-s-01") > dato("eu-m-01") > dato("ex1-01") == dato("eu-d-01")                                            # el paso largo se adelanta
for j, c in enumerate(("00", "01", "02")):
    igual(f"eu10-{c}", 100 * EX10[j], 0.01)
    assert all(abs(100 * camino_[-1][j] - dato(f"eu10-{c}")) <= 0.01 for camino_ in (MEDIO, MES, DIA))                  # "todas las soluciones coinciden"
assert abs(sum(dato(f"eu10-{c}") for c in ("00", "01", "02")) - 100) < 1e-9
w = 1.04 ** (-1 / 12)                                                       # la renta y las primas, hacia atrás mes por mes
un_mes = lambda u: [sum((h * MU[i][j] if i != j else 1 - h * sum(MU[i])) * u[j] for j in range(3)) for i in range(3)]
cobra, paga = [0.0, 1000.0, 0.0], [0.0, 0.0, 0.0]
for n in reversed(range(120)):
    cobra = [w * x + (1000.0 if n >= 1 and i == 1 else 0.0) for i, x in enumerate(un_mes(cobra))]
    paga = [w * x + (1.0 if i == 0 else 0.0) for i, x in enumerate(un_mes(paga))]
igual("en-valor", cobra[0]); igual("en-a00", paga[0]); impresa("en-P", dato("en-valor") / dato("en-a00")); igual("en-P", cobra[0] / paga[0])
assert abs(cobra[0] - 1000 * sum(1.04 ** (-n / 12) * MES[n][1] for n in range(1, 121))) < 1e-8
impresa("r51-a-01", 0.25 * 0.08); impresa("r51-a-00", 1 - 0.25 * 0.082); impresa("r51-a-02", 0.25 * 0.002)
impresa("r51-b-01", 0.02 + 0.25 * (0.9795 * 0.08 - 0.02 * 1.53)); impresa("r51-b-00", 0.9795 + 0.25 * (0.02 * 1.5 - 0.9795 * 0.082)); impresa("r51-b-02", 0.0005 + 0.25 * (0.9795 * 0.002 + 0.02 * 0.03))
TRIM = euler(MU, 4, 2)
for j, c in enumerate(("00", "01", "02")):
    igual(f"r51-a-{c}", TRIM[1][j]); igual(f"r51-b-{c}", TRIM[2][j])
impresa("r52-eq", 100 * dato("mu-01") / (dato("mu-01") + dato("mu-10"))); impresa("r52-diez", 100 * dato("eu10-01") / (dato("eu10-00") + dato("eu10-01")))
igual("r52-diez", 100 * EX10[1] / (EX10[0] + EX10[1]))
assert dato("r52-diez") < dato("r52-eq")

# ---------------------------------------------------------------- 9.6 el plan de pensiones
(j45, i45, m45), a45 = promesas(H, 45)
a65 = vitalicia(H, 65) - c12
igual("pl-p", sigue(T45, 20)); igual("pl-v20", v ** 20); igual("pl-a65", a65)
impresa("pl-jub", 3600 * dato("pl-v20") * dato("pl-p") * dato("pl-a65")); igual("pl-jub", j45); igual("pl-inv", i45); igual("pl-fal", m45)
assert abs(i45 - 3600 * sum(v ** (k + 1) * sigue(T45, k) * T45[k][2] * (vitalicia(H, 46 + k, SUP) - c12) for k in range(20))) < 1e-9      # la suma (9.13), hacia delante
impresa("pl-total", dato("pl-jub") + dato("pl-inv") + dato("pl-fal")); igual("pl-total", j45 + i45 + m45)
igual("pl-a", a45); impresa("pl-aporte", dato("pl-total") / dato("pl-a")); igual("pl-aporte", (j45 + i45 + m45) / a45)
PL, RENTAS = plan()
C4 = cuadro("cap09_plan")
for fila, g, ex in zip(C4, GRUPO, PL):
    assert int(fila[0]) == g[0] and int(fila[1]) == g[1] + g[2] and float(fila[5]) == sum(float(c) for c in fila[2:5])
    for texto, x in zip(fila[2:5], ex):
        celda(texto, x)
    celda(fila[6], float(fila[5]) / (g[1] + g[2]))
for j, clave in enumerate(("jub", "inv", "fal")):
    impresa(f"plan-{clave}", sum(float(f[2 + j]) for f in C4)); igual(f"plan-{clave}", sum(e[j] for e in PL), 2.0)
impresa("plan-total", dato("plan-jub") + dato("plan-inv") + dato("plan-fal")); igual("plan-total", total(PL), 3.0)
impresa("plan-media", dato("plan-total") / 400); impresa("plan-jub-pct", 100 * dato("plan-jub") / dato("plan-total")); impresa("plan-56-pct", 100 * float(C4[3][5]) / dato("plan-total"))
igual("plan-aporte", total(PL) / RENTAS); impresa("plan-primer", 400 * dato("plan-aporte"))
PS, _ = plan(rot=False)
igual("plan-sin", total(PS)); igual("plan-sube", 100 * (total(PS) / total(PL) - 1)); impresa("plan-sube", 100 * (dato("plan-sin") / dato("plan-total") - 1))
assert abs(51 / 400 - 1 / 8) < 0.003                                                                                    # "la octava parte de la plantilla"
(j36, i36, m36), _ = promesas(M, 36)
igual("x61-p", sigue(TM36, 29)); igual("x61-v", v ** 29); igual("x61-a65", vitalicia(M, 65) - c12); igual("x61-inv", i36); igual("x61-fal", m36)
impresa("r61-jub", 3600 * dato("x61-v") * dato("x61-p") * dato("x61-a65")); igual("r61-jub", j36)
impresa("r61-total", dato("r61-jub") + dato("x61-inv") + dato("x61-fal")); igual("r61-total", j36 + i36 + m36)      # es lo que muestra la hoja
impresa("r61-aporte", dato("r61-total") / dato("x33-a")); igual("r61-aporte", (j36 + i36 + m36) / a36)
assert dato("r61-aporte") < dato("pl-aporte")
assert dato("x61-fal") == dato("r33-valor")
impresa("r62-total", dato("plan-total") + dato("plan-jub") / 3); impresa("r62-sube", 100 * dato("plan-jub") / 3 / dato("plan-total"))
igual("r62-total", total(plan(pen_jub=4800)[0]), 3.0)                        # el plan entero con una pensión de $400
T36S = tabla(M, 36, rot=False)
igual("r63-pj", 100 * sigue(T36S, 29)); igual("r63-pm", 100 * sale(T36S, 1)); igual("r63-pi", 100 * sale(T36S, 2)); igual("r63-total", sum(promesas(M, 36, rot=False)[0]))
igual("r63-pj-con", 100 * sigue(TM36, 29)); igual("r63-pm-con", 100 * sale(TM36, 1)); igual("r63-pi-con", 100 * sale(TM36, 2)); igual("r63-pr-con", 100 * sale(TM36, 3))

# ---------------------------------------------------------------- problemas resueltos
R1M, R1R = (0.004, 0.005, 0.006), (0.10, 0.08, 0.06)
impresa("r1-mum", -math.log(0.996)); impresa("r1-mur", -math.log(0.90)); impresa("r1-mut", dato("r1-mum") + dato("r1-mur"))
impresa("r1-p", 0.996 * 0.90); impresa("r1-qt", 1 - dato("r1-p")); impresa("r1-qm", dato("r1-mum") / dato("r1-mut") * dato("r1-qt"))
TR1 = tabla_de([(m, 0.0, r_) for m, r_ in zip(R1M, R1R)])
C5 = cuadro("cap09_r1")
for k, fila in enumerate(C5):
    p, sm, _, sr = TR1[k]
    assert int(fila[0]) == k + 1 and float(fila[1]) == R1M[k] and float(fila[3]) == R1R[k]
    celda(fila[5], p); celda(fila[2], sm); celda(fila[4], sr); celda(fila[6], sigue(TR1, k), 1.1e-5); celda(fila[7], sigue(TR1, k) * sm, 1.1e-5)
    assert abs(float(fila[7]) - float(fila[6]) * float(fila[2])) <= 0.5e-6 + 1e-12                                       # la última columna, con las cifras del cuadro
    assert k == 0 or abs(float(fila[6]) - float(C5[k - 1][6]) * float(C5[k - 1][5])) <= 0.5e-5 + 1e-12
    impresa(f"r1-m{k + 1}", float(fila[7])); impresa(f"r1-p{k + 1}", float(fila[5]))
assert float(C5[0][2]) == dato("r1-qm")
impresa("r1-pm", sum(float(f[7]) for f in C5)); igual("r1-pm", sale(TR1, 1))
impresa("r1-unica", 10_000 * sum(v ** (k + 1) * float(f[7]) for k, f in enumerate(C5))); igual("r1-unica", 10_000 * valor(TR1, lambda k: (1, 0, 0)))
impresa("r1-sigue", dato("r1-p1") * dato("r1-p2") * dato("r1-p3")); igual("r1-sigue", sigue(TR1, 3))
assert abs(sum(float(f[6]) * (float(f[2]) + float(f[4])) for f in C5) + dato("r1-sigue") - 1) < 1e-4                    # todas las salidas y seguir suman 1
impresa("r1-sola", 0.004 + 0.996 * 0.005 + 0.996 * 0.995 * 0.006); igual("r1-sola", sale(tabla_de([(m, 0.0, 0.0) for m in R1M]), 1))
impresa("r1-unica-sola", 10_000 * (v * 0.004 + v ** 2 * 0.996 * 0.005 + v ** 3 * 0.996 * 0.995 * 0.006))
TCAN = tabla_de([(q(H, y), 0.0, 0.06) for y in range(40, 60)])
Ac, ac = valor(TCAN, lambda k: (1, 0, 0)), renta_grupo(TCAN)
impresa("r2-can", 6); igual("r2-A", Ac); igual("r2-a", ac); impresa("r2-P", 80_000 * dato("r2-A") / dato("r2-a")); igual("r2-P", 80_000 * Ac / ac)
impresa("r2-baja", N6["caso-P"] - dato("r2-P")); igual("r2-prob", 100 * sale(TCAN, 3)); igual("r2-A0", A0); igual("r2-a0", a0)
assert round(80_000 * dato("r2-A0") / dato("r2-a0")) == N6["caso-P"]
res = [0.0]                                                                 # reserva del seguro del capítulo 6, año por año, hacia delante
for k in range(20):
    res.append(((res[-1] + P0) * 1.04 - 80_000 * q(H, 40 + k)) / (1 - q(H, 40 + k)))
assert abs(res[20]) < 1e-6 and max(res) > 0
igual("r2-P-res", valor(TCAN, lambda k: (80_000, 0, res[k + 1])) / ac)
assert dato("r2-P") < dato("r2-P-res") < N6["caso-P"] and N6["caso-P"] - dato("r2-P-res") < 10                         # "casi la original"
T45P = tabla(H, 45, inv=0.5)
for clave, x in zip(("pj", "pm", "pi", "pr"), [100 * sigue(T45P, 20)] + [100 * sale(T45P, c) for c in (1, 2, 3)]):
    igual(f"r3-{clave}", x, 0.1)
assert abs(sum(dato(f"r3-{c}") for c in ("pj", "pm", "pi", "pr")) - 100) < 1e-9
igual("r3-qi", 0.5 * t_inv(45)); impresa("r3-qi", dato("e2-qi") / 2); igual("r3-baja", 100 * (1 - sale(T45P, 2) / sale(T45, 2)))
EP = empresa(inv=0.5)
igual("r3-emp-inv", sum(e[2] for e in EP)); igual("r3-emp-jub", sum(e[0] for e in EP))
assert dato("r3-baja") < 50 and dato("r3-emp-jub") > dato("caso-jub1") and dato("r3-pj") > dato("e1-pj")
b0, c0, _ = seguros_estado(H, 40, 20)
e00, e01, _ = rentas_estado(H, 40, 20)
igual("r4-A0", c0); igual("r4-A1", b0 - c0); impresa("r4-A", dato("r4-A0") + dato("r4-A1")); igual("r4-A", b0)
igual("r4-a00", e00); igual("r4-a01", e01); impresa("r4-suma", dato("r4-a00") + dato("r4-a01"))
impresa("r4-P", 80_000 * dato("r4-A") / dato("r4-a00")); igual("r4-P", 80_000 * b0 / e00)
impresa("r4-P-sin", 80_000 * dato("r4-A") / dato("r4-suma")); igual("r4-P-sin", 80_000 * b0 / (e00 + e01))
impresa("r4-dif", dato("r4-P") - dato("r4-P-sin"))
assert dato("r4-A0") == dato("cr-Am") and dato("r4-a00") == dato("cr-a") and dato("r4-P-sin") > N6["caso-P"]
RV, V0, V1 = {}, 0.0, 0.0                                                   # las dos reservas de la renta de invalidez, hacia atrás desde los 65
for y in reversed(range(40, 65)):
    (s00, s01, _, _), s11 = paso(H, y)
    V0, V1 = v * (s00 * V0 + s01 * V1) - PRIMA, 6000 + v * s11 * V1
    RV[y] = (V0, V1)
assert abs(RV[40][0]) < 1e-9                                                # al contratar, la reserva del activo es cero
g00, g01, g11 = rentas_estado(H, 50, 15)
igual("r5-P", PRIMA); igual("r5-a01", g01); igual("r5-a00", g00); igual("r5-a11", g11)
impresa("r5-V0", 6000 * dato("r5-a01") - dato("r5-P") * dato("r5-a00")); igual("r5-V0", RV[50][0]); impresa("r5-V1", 6000 * dato("r5-a11")); igual("r5-V1", RV[50][1])
igual("r5-V0c", RV[50][0]); igual("r5-W0", RV[51][0]); igual("r5-W1", RV[51][1])
(s00, s01, _, _), _ = paso(H, 50)
igual("r5-p00", s00); igual("r5-p01", s01)
impresa("r5-izq", (dato("r5-V0c") + dato("r5-P")) * 1.04); impresa("r5-der", dato("r5-p00") * dato("r5-W0") + dato("r5-p01") * dato("r5-W1"))
assert abs(dato("r5-izq") - dato("r5-der")) < 0.05 and dato("r5-V1") / dato("r5-V0") > 500                               # "más de quinientas veces"
igual("r5-neg", min(y for y in range(41, 65) if RV[y][0] < 0))
assert all(RV[y][0] > 0 for y in range(41, 55)) and all(RV[y][0] < 0 for y in range(55, 65))
K01, K02, K12 = 0.01, 0.005, 0.04
impresa("r6-mu01", K01); impresa("r6-mu02", K02); impresa("r6-mu12", K12); impresa("r6-suma", K01 + K02); impresa("r6-coef", K01 / (K12 - K01 - K02))
impresa("r6-ea", math.exp(-0.15)); impresa("r6-eb", math.exp(-0.4))
impresa("r6-p00", dato("r6-ea")); impresa("r6-p01", dato("r6-coef") * (dato("r6-ea") - dato("r6-eb"))); impresa("r6-p02", 1 - dato("r6-p00") - dato("r6-p01"))
MU6 = [[0, K01, K02], [0, 0, K12], [0, 0, 0]]
E6, F6 = integra(MU6, 10), euler(MU6, 12, 120)[-1]
igual("r6-p00", E6[0]); igual("r6-p01", E6[1]); igual("r6-p02", E6[2]); igual("r6-eu-00", F6[0]); igual("r6-eu-01", F6[1])
llega = sum(sigue(T45, k) * T45[k][3] * vive(H, 46 + k, 19 - k) for k in range(10, 20))
igual("r7-prob", llega); igual("r7-se-va", 100 * sale(T45, 3, 10, 20))
impresa("r7-valor", 1800 * dato("pl-v20") * dato("pl-a65") * dato("r7-prob"))
igual("r7-valor", valor(T45, lambda k: (0, 0, 1800 * v ** (19 - k) * vive(H, 46 + k, 19 - k) * a65 if k >= 10 else 0)))  # la pensión diferida, hacia atrás
impresa("r7-total", dato("pl-total") + dato("r7-valor")); impresa("r7-sube", 100 * dato("r7-valor") / dato("pl-total"))
assert dato("r7-prob") < dato("r7-se-va") / 100 and dato("r7-prob") / (dato("r7-se-va") / 100) > 0.9                     # "casi siempre llega vivo"
igual("r8-e00", sum(K40[k][0] for k in range(1, 26))); igual("r8-e01", sum(K40[k][1] for k in range(1, 26))); impresa("r8-suma", dato("r8-e00") + dato("r8-e01"))
igual("r8-tabla", sum(vive(H, 40, k) for k in range(1, 26)))
e_inv = e_tab = 0.0                                                         # esperanzas en años enteros, hacia atrás
for y in reversed(range(50, 106)):
    e_inv, e_tab = SUP * (1 - q(H, y)) * (1 + e_inv), (1 - q(H, y)) * (1 + e_tab)
igual("r8-inv50", e_inv); igual("r8-e50", e_tab); impresa("r8-menos", dato("r8-e50") - dato("r8-inv50"))
assert 12 * dato("r8-e01") < 7 and dato("r8-suma") < dato("r8-tabla")                                                    # "menos de siete meses"

# ---------------------------------------------------------------- problemas propuestos del final
TCM = tabla(M, 35, 50, rot=False)
Bm, Bi, bC = valor(TCM, lambda k: (1, 0, 0)), valor(TCM, lambda k: (0, 1, 0)), renta_grupo(TCM)
igual("x71-Am", Bm); igual("x71-Ai", Bi); igual("x71-a", bC)
impresa("r71-unica", 50_000 * (dato("x71-Am") + dato("x71-Ai"))); impresa("r71-P", dato("r71-unica") / dato("x71-a"))
igual("r71-unica", 50_000 * (Bm + Bi), 1.0); igual("r71-P", 50_000 * (Bm + Bi) / bC, 0.1)
igual("x72-p", sigue(T45, 15)); igual("x72-v", v ** 15); igual("x72-a", vitalicia(H, 60) - c12)
impresa("r72-jub", 3600 * dato("x72-p") * dato("x72-v") * dato("x72-a")); igual("r72-jub", promesas(H, 45, jub=60)[0][0], 1.0)
impresa("r72-veces", dato("r72-jub") / dato("pl-jub"))
h00, h01, h11 = rentas_estado(H, 55, 10)
igual("x73-a01", h01); igual("x73-a00", h00); igual("x73-a11", h11)
impresa("r73-V0-abs", dato("r5-P") * dato("x73-a00") - 6000 * dato("x73-a01")); impresa("r73-V1", 6000 * dato("x73-a11"))
igual("r73-V0-abs", -RV[55][0], 1.0); igual("r73-V1", RV[55][1], 1.0)
(j2, i2, m2), a2 = promesas(H, 45, inv=2.0)
T45D = tabla(H, 45, inv=2.0)
igual("r75-jub", j2); igual("r75-inv", i2); igual("r75-fal", m2); igual("r75-total", j2 + i2 + m2); igual("r75-aporte", (j2 + i2 + m2) / a2)
igual("r75-pi", 100 * sale(T45D, 2)); igual("r75-pi-antes", 100 * sale(T45, 2))
K4 = camino(H, 45, 15, rot=True)
igual("r76-act", 100 * K4[15][0]); igual("r76-inv", 100 * K4[15][1]); igual("r76-fal", 100 * K4[15][2]); igual("r76-fuera", 100 * (1 - sum(K4[15])))
igual("r76-queda", 100 * sale(T45, 2, 0, 15))
assert dato("r76-inv") < dato("r76-queda") and all(q(M, y) < t_inv(y) for y in range(35, 50))                          # dos frases del cuaderno
assert abs(K4[15][0] - sigue(T45, 15)) < 1e-12

faltan = sorted(set(N.V) - vistas)
print(len(vistas), "de", len(N.V), "comprobadas. Sin segunda vía:", ", ".join(faltan) or "ninguna")

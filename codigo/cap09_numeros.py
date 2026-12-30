"""Calcula todos los números que imprime el capítulo 9 y los guarda como \\valor{clave}."""
import numpy as np

from cap02_numeros import GRUPO
from comun import Numeros, filas
from estados import (SUPERVIVENCIA_INVALIDO, Cadena, Decrementos, dependientes, exacta, independientes, invalidez_permanente, kolmogorov,
                     tasa_invalidez, tasa_rotacion)
from mortalidad import iess2020
from seguros import Valores

N = Numeros("cap09")
guardar = N.guardar
H, M = iess2020("h"), iess2020("m")
I = 0.04
v = 1 / (1 + I)
VH, VM = Valores(H, I), Valores(M, I)
c12 = 11 / 24
r = round
JUB = 65                                               # edad de jubilación
PEN, CAP = 3600, 20_000                                # pensión anual ($300 al mes) y capital por fallecimiento en servicio
SEXOS = (("h", H, VH, 1), ("m", M, VM, 2))             # la última cifra es la columna de GRUPO


def tabla(t, x, rotacion=True, invalidez=1.0, x1=JUB):
    """Tabla de decrementos de una persona de edad x: fallecimiento, invalidez y, si se pide, rotación."""
    tasas = {"fal": t.q, "inv": lambda y: invalidez * tasa_invalidez(y)}
    if rotacion:
        tasas["rot"] = tasa_rotacion
    return Decrementos(tasas, x, x1)


def renta_invalido(t, y, i=I, n=None):
    """Renta anticipada de 1 al año mientras viva un inválido de edad y (n pagos como máximo)."""
    n = t.omega - y if n is None else n
    total, p = 0.0, 1.0
    for k in range(n):
        total += (1 + i) ** -k * p
        p *= SUPERVIVENCIA_INVALIDO * (1 - t.q(y + k)) if y + k < t.omega else 0.0
    return total


# ------------------------------------------------------------------ hipótesis
guardar("h-inv-a", 0.0005, 4); guardar("h-inv-b", 1.08, 2); guardar("h-rot-a", 0.02, 2); guardar("h-rot-b", 0.10, 2); guardar("h-rot-c", 0.9, 1)
guardar("h-sup", 100 * SUPERVIVENCIA_INVALIDO, 0); guardar("h-sup-u", SUPERVIVENCIA_INVALIDO, 2)
assert abs(tasa_invalidez(30) - 1 / 2000) < 1e-15 and abs(tasa_rotacion(20) - 0.12) < 1e-15 and tasa_rotacion(64) < 0.0215

# ------------------------------------------------------------------ 9.1 la tabla de decrementos y la empresa
DH = tabla(H, 27)
EDADES = (27, 36, 40, 45, 50, 56, 64)
filas("cap09_tabla", [[(x, 0), (DH.l(x), 0), (DH.d("fal", x), 0), (DH.d("inv", x), 0), (DH.d("rot", x), 0), (1000 * DH.qt(x), 2)] for x in EDADES]
      + [["$65$", (DH.l(65), 0), "", "", "", ""]])
l45, l65, l36 = r(DH.l(45)), r(DH.l(65)), r(DH.l(36))
dm, di, dr = (r(sum(DH.d(j, y) for y in range(45, 65))) for j in ("fal", "inv", "rot"))
assert l45 - l65 == dm + di + dr                       # las salidas impresas cuadran con los que siguen
guardar("e1-l45", l45, 0); guardar("e1-l65", l65, 0); guardar("e1-dm", dm, 0); guardar("e1-di", di, 0); guardar("e1-dr", dr, 0)
D45 = tabla(H, 45)
assert abs(D45.tp(20, 45) - DH.l(65) / DH.l(45)) < 1e-12 and r(l65 / l45, 4) == r(D45.tp(20, 45), 4)
guardar("e1-jub", D45.tp(20, 45), 4)
pcts = [100 * l65 / l45] + [100 * s / l45 for s in (dm, di, dr)]
assert all(r(a, 1) == r(b, 1) for a, b in zip(pcts, [100 * D45.tp(20, 45)] + [100 * D45.sale(j, 45) for j in ("fal", "inv", "rot")]))
assert abs(sum(r(p, 1) for p in pcts) - 100) < 1e-9
guardar("e1-pj", pcts[0], 1); guardar("e1-pm", pcts[1], 1); guardar("e1-pi", pcts[2], 1); guardar("e1-pr", pcts[3], 1)
guardar("e1-vivo", H.tpx(20, 45), 4)


def empresa(rotacion=True, invalidez=1.0):
    """Salidas esperadas de las 400 personas: por grupo, [se jubilan, fallecen, quedan inválidas, se van]."""
    grupos = []
    for g in GRUPO:
        suma = np.zeros(4)
        for _, t, _, col in SEXOS:
            D = tabla(t, g[0], rotacion, invalidez)
            suma += g[col] * np.array([D.tp(JUB - g[0], g[0]), D.sale("fal", g[0]), D.sale("inv", g[0]), D.sale("rot", g[0]) if rotacion else 0.0])
        grupos.append(suma)
    return np.array(grupos)


def cuadrar(fila, dec=1):
    """Redondea una fila de modo que sus cifras impresas sumen lo mismo que la fila exacta (método del resto mayor)."""
    u = 10 ** dec
    bajo = np.floor(np.asarray(fila) * u + 1e-9)
    faltan = int(round(np.sum(fila) * u - bajo.sum()))
    for j in np.argsort(-(np.asarray(fila) * u - bajo))[:faltan]:
        bajo[j] += 1
    return bajo / u


EMP = empresa()
assert np.allclose(EMP.sum(axis=1), [g[1] + g[2] for g in GRUPO])
EMP_IMP = np.array([cuadrar(fila) for fila in EMP])    # como se imprimen: cada fila suma las personas del grupo
assert np.allclose(EMP_IMP.sum(axis=1), [g[1] + g[2] for g in GRUPO]) and np.abs(EMP_IMP - EMP).max() < 0.1
filas("cap09_empresa", [[(g[0], 0), (g[1] + g[2], 0)] + [(c, 1) for c in fila] for g, fila in zip(GRUPO, EMP_IMP)])
TOT = EMP_IMP.sum(axis=0)                              # los totales impresos son la suma de las filas impresas
assert abs(TOT.sum() - 400) < 1e-9 and np.abs(TOT - EMP.sum(axis=0)).max() < 0.1
for clave, total in zip(("jub", "fal", "inv", "rot"), TOT):
    guardar(f"caso-{clave}1", total, 1); guardar(f"caso-{clave}", total, 0)
assert sum(r(t) for t in TOT) == 400 and all(r(a) == r(b) for a, b in zip(TOT, EMP.sum(axis=0)))
vivos = sum(g[col] * t.tpx(JUB - g[0], g[0]) for g in GRUPO for _, t, _, col in SEXOS)
guardar("caso-vivos", vivos, 0)
assert all(tabla(t, 27).tp(38, 27) < 0.25 for t in (H, M))          # de quienes tienen 27 años se jubila menos de la cuarta parte
# ejercicios de 9.1
x11 = {j: r(DH.d(j, 56)) / r(DH.l(56)) for j in ("fal", "inv", "rot")}
for j, q in x11.items():
    assert r(q, 5) == r(float(DH.q(j, 56)), 5) or abs(q - DH.q(j, 56)) < 2e-5
    guardar(f"r11-{j}", q, 5)
guardar("r11-p", 1 - sum(r(q, 5) for q in x11.values()), 5)
guardar("x11-l", DH.l(56), 0); guardar("x11-dm", DH.d("fal", 56), 0); guardar("x11-di", DH.d("inv", 56), 0); guardar("x11-dr", DH.d("rot", 56), 0)
DM36 = tabla(M, 36)
d13 = r(sum(DH.d("rot", y) for y in range(45, 56)))
guardar("x13-l36", l36, 0); guardar("x13-d", d13, 0); guardar("r13-a", d13 / l36, 4); guardar("r13-b", d13 / l45, 4)
assert r(d13 / l36, 4) == r(tabla(H, 36).sale("rot", 36, 11, 9), 4) and r(d13 / l45, 4) == r(D45.sale("rot", 45, 11), 4)

# ------------------------------------------------------------------ 9.2 tasas independientes y probabilidades (hombre de 45 años)
def a_mano(qs, dec=5):
    """El teorema con las tasas tal como se imprimen: devuelve p, las fuerzas, su suma y las probabilidades."""
    qs = [r(float(q), dec) for q in qs]
    p = r(float(np.prod([1 - q for q in qs])), dec)
    mus = [r(-np.log(1 - q), dec) for q in qs]
    mut = r(sum(mus), dec)
    return qs, p, mus, mut, [m / mut * r(1 - p, dec) for m in mus]


qs, p45, mus, mut, deps = a_mano((H.q(45), tasa_invalidez(45), tasa_rotacion(45)), 6)     # con seis decimales para que la cuenta a mano dé las cifras exactas
exactas, sigue = dependientes({"fal": H.q(45), "inv": tasa_invalidez(45), "rot": tasa_rotacion(45)})
assert r(p45, 6) == r(float(sigue), 6) and all(r(a, 5) == r(float(b), 5) for a, b in zip(deps, exactas.values())), (deps, exactas)
for clave, q, mu, dep in zip("mir", qs, mus, deps):
    guardar(f"e2-q{clave}", q, 6); guardar(f"e2-mu{clave}", mu, 6); guardar(f"e2-d{clave}", dep, 5)
guardar("e2-p", p45, 6); guardar("e2-qt", 1 - p45, 6); guardar("e2-mut", mut, 6)
guardar("e2-qm-cien", 1e5 * qs[0], 0); guardar("e2-dm-cien", 1e5 * r(deps[0], 5), 0)
assert r(1e5 * r(deps[0], 5)) < r(1e5 * qs[0]) and all(d < q for d, q in zip(deps, qs))
SIN = empresa(rotacion=False).sum(axis=0)
guardar("sr-fal", SIN[1], 1); guardar("sr-inv", SIN[2], 1)
assert SIN[1] > TOT[1] and SIN[2] > TOT[2] and SIN[3] == 0
# ejercicios de 9.2
qs60 = [r(float(q), 5) for q in (H.q(60), tasa_invalidez(60), tasa_rotacion(60))]          # las tasas del enunciado
dep60, sigue60 = dependientes(dict(zip("mir", qs60)))
mus60 = [r(float(-np.log(1 - q)), 6) for q in qs60]
mut60, qt60 = r(sum(mus60), 6), r(1 - r(float(sigue60), 5), 5)
assert all(r(m / mut60 * qt60, 5) == r(float(d), 5) for m, d in zip(mus60, dep60.values()))        # la cuenta del cuaderno, con las cifras impresas
for clave, q, mu, dep in zip("mir", qs60, mus60, dep60.values()):
    guardar(f"x21-q{clave}", q, 5); guardar(f"r21-mu{clave}", mu, 6); guardar(f"r21-d{clave}", float(dep), 5)
guardar("r21-p", float(sigue60), 5); guardar("r21-qt", qt60, 5); guardar("r21-mut", mut60, 6); guardar("r21-suma", sum(qs60), 5)
obs = {"fal": 2 / 2000, "inv": 3 / 2000, "rot": 240 / 2000}
ind = independientes(obs)
vuelta, _ = dependientes(ind)
assert all(abs(vuelta[j] - obs[j]) < 1e-12 for j in obs)
for j in obs:
    guardar(f"r22-q-{j}", obs[j], 4); guardar(f"r22-i-{j}", float(ind[j]), 5)
guardar("r22-sube-fal", 100 * (float(ind["fal"]) / obs["fal"] - 1), 1); guardar("r22-sube-rot", 100 * (float(ind["rot"]) / obs["rot"] - 1), 1)
guardar("r22-tot", sum(obs.values()), 4); guardar("r22-p", 1 - sum(obs.values()), 4)

# ------------------------------------------------------------------ 9.3 el crédito de $80,000 con cobertura de invalidez
CRED, XC, NC = 80_000, 40, 20
DC = tabla(H, XC, rotacion=False, x1=XC + NC)
Am, Ai = DC.valor(XC, I, {"fal": 1}), DC.valor(XC, I, {"inv": 1})
aC = DC.renta(XC, I, NC)
A5 = r(Am, 5) + r(Ai, 5)
unica = CRED * A5                                      # con las cifras impresas
assert abs(unica - CRED * (Am + Ai)) < 1 and abs(Am + Ai - (1 - (I / (1 + I)) * aC - v ** NC * DC.tp(NC, XC))) < 1e-12
guardar("cr-Am", Am, 5); guardar("cr-Ai", Ai, 5); guardar("cr-A", A5, 5); guardar("cr-unica", unica, 0); guardar("cr-a", aC, 4)
P_cred = r(unica) / r(aC, 4)
assert r(P_cred) == r(CRED * (Am + Ai) / aC)
guardar("cr-P", P_cred, 0); guardar("cr-fal", CRED * r(Am, 5), 0)
P0, U0 = CRED * VH.A(XC, NC) / VH.a(XC, NC), CRED * VH.A(XC, NC)       # las del capítulo 6
guardar("cr-mas", r(P_cred) - r(P0), 0)
assert r(P_cred) - r(P0) == r(CRED * (Am + Ai) / aC - P0) and 0.60 < r(P_cred) / r(P0) - 1 < 2 / 3 and r(CRED * r(Am, 5)) < r(U0)
# ejercicios de 9.3
QA, QO = 0.00015, 0.00035
guardar("x31-qa", QA, 5); guardar("x31-qo", QO, 5); guardar("r31", v * (100_000 * QA + 50_000 * QO), 2)
u32 = CRED * (r(Am, 5) + 0.5 * r(Ai, 5))
guardar("r32-unica", u32, 0); guardar("r32-P", r(u32) / r(aC, 4), 0)
A36, a36, A36s = DM36.valor(36, I, {"fal": 1}), DM36.renta(36, I), tabla(M, 36, rotacion=False).valor(36, I, {"fal": 1})
guardar("x33-A", A36, 5); guardar("x33-a", a36, 4); guardar("x33-A-sin", A36s, 5)
guardar("r33-valor", CAP * r(A36, 5), 0); guardar("r33-aporte", r(CAP * r(A36, 5)) / r(a36, 4), 2)

# ------------------------------------------------------------------ 9.4 la cadena activo, inválido, fallecido (hombre de 40 años)
MAT_H, _ = invalidez_permanente(H, 15, JUB)            # las probabilidades de un año no dependen de la edad de partida
MAT_M, _ = invalidez_permanente(M, 15, JUB)
C40 = Cadena(MAT_H, 40, 25)
P40, P41 = np.round(MAT_H(40), 6), np.round(MAT_H(41), 6)                 # seis decimales para que la cuenta a mano dé las cifras exactas
guardar("m40-00", P40[0, 0], 6); guardar("m40-01", P40[0, 1], 6); guardar("m40-02", P40[0, 2], 6)
guardar("m41-00", P41[0, 0], 6); guardar("m41-01", P41[0, 1], 6); guardar("m41-11", P41[1, 1], 6)
assert abs(P40[0].sum() - 1) < 1e-9
c00, c01 = P40[0, 0] * P41[0, 0], P40[0, 0] * P41[0, 1] + P40[0, 1] * P41[1, 1]
assert r(c00, 6) == r(C40.prob(0, 0, 2), 6) and r(c01, 6) == r(C40.prob(0, 1, 2), 6)
guardar("c2-00", c00, 6); guardar("c2-01", c01, 6); guardar("c2-02", 1 - r(c00, 6) - r(c01, 6), 4)
assert r(1 - r(c00, 6) - r(c01, 6), 4) == r(C40.prob(0, 2, 2), 4)
MARCAS = (5, 10, 15, 20, 25)
OCUP = {k: cuadrar([100 * C40.prob(0, j, k) for j in range(3)], 2) for k in MARCAS}      # cada fila impresa suma 100
for k in MARCAS:
    assert abs(OCUP[k].sum() - 100) < 1e-9 and H.tpx(k, 40) > C40.prob(0, 0, k) + C40.prob(0, 1, k)
filas("cap09_estados", [[(k, 0), (40 + k, 0)] + [(c, 2) for c in OCUP[k]] + [(100 * H.tpx(k, 40), 2)] for k in MARCAS])
RENTA = 6000
a01, a00 = C40.renta(0, 1, I, 25), C40.renta(0, 0, I, 25)
P_inv = RENTA * a01 / a00
assert r(RENTA * r(a01, 4) / r(a00, 3)) == r(P_inv)
guardar("ri-a01", a01, 4); guardar("ri-a00", a00, 3); guardar("ri-P", P_inv, 0)
# ejercicios de 9.4
A50, A51 = np.round(MAT_M(50), 6), np.round(MAT_M(51), 6)
guardar("x41-a00", A50[0, 0], 6); guardar("x41-a01", A50[0, 1], 6); guardar("x41-b00", A51[0, 0], 6); guardar("x41-b01", A51[0, 1], 6); guardar("x41-b11", A51[1, 1], 6)
x00, x01 = A50[0, 0] * A51[0, 0], A50[0, 0] * A51[0, 1] + A50[0, 1] * A51[1, 1]
CM50 = Cadena(MAT_M, 50, 2)
assert r(x00, 5) == r(CM50.prob(0, 0, 2), 5) and r(x01, 5) == r(CM50.prob(0, 1, 2), 5) and abs(1 - r(x00, 5) - r(x01, 5) - CM50.prob(0, 2, 2)) < 1.1e-5
guardar("r41-00", x00, 5); guardar("r41-01", x01, 5); guardar("r41-02", 1 - r(x00, 5) - r(x01, 5), 5)
p01_10, p12_10 = C40.prob(0, 1, 10), Cadena(MAT_H, 50, 10).prob(1, 2, 10)
guardar("x42-p01", p01_10, 5); guardar("x42-p12", p12_10, 4); guardar("r42", 100 * r(p01_10, 5) * r(p12_10, 4), 2)
CM40 = Cadena(MAT_M, 40, 20)
b01, b00 = CM40.renta(0, 1, I, 20), CM40.renta(0, 0, I, 20)
assert r(9000 * r(b01, 4) / r(b00, 3)) == r(9000 * b01 / b00)
guardar("x43-a01", b01, 4); guardar("x43-a00", b00, 3); guardar("r43", 9000 * b01 / b00, 0)

# ------------------------------------------------------------------ 9.5 la enfermedad con recuperación, en tiempo continuo
MU = np.array([[0, 0.08, 0.002], [1.5, 0, 0.03], [0, 0, 0]])       # intensidades hipotéticas: sano, enfermo, fallecido
mu = lambda t: MU
guardar("mu-01", MU[0, 1], 2); guardar("mu-10", MU[1, 0], 1); guardar("mu-02", MU[0, 2], 3); guardar("mu-12", MU[1, 2], 2)
guardar("mu-cada", 1 / MU[0, 1], 1); guardar("mu-dura", 12 / (MU[1, 0] + MU[1, 2]), 0)
h = 1 / 12
e1_01, e1_00 = r(h * MU[0, 1], 5), r(1 - h * (MU[0, 1] + MU[0, 2]), 5)
e2_01 = e1_01 + h * (e1_00 * MU[0, 1] - e1_01 * (MU[1, 0] + MU[1, 2]))
MES = kolmogorov(mu, [1, 0, 0], 10, 12)
assert r(e1_01, 5) == r(MES[1, 1], 5) and r(e1_00, 5) == r(MES[1, 0], 5) and r(e2_01, 5) == r(MES[2, 1], 5)
guardar("eu1-01", e1_01, 5); guardar("eu1-00", e1_00, 5); guardar("eu2-01", e2_01, 5); guardar("eu-m-01", MES[12, 1], 4)
PASOS = (("Medio año", 2), ("Un mes", 12), ("Un día", 360))          # el día es 1/360 de año, para que medio año sea un número entero de pasos
EULER = {pasos: kolmogorov(mu, [1, 0, 0], 10, pasos) for _, pasos in PASOS}
EXM, EX1, EX10 = exacta(MU, 0.5)[0], exacta(MU, 1)[0], exacta(MU, 10)[0]
assert np.allclose(EULER[360][360], EX1, atol=5e-5) and np.allclose(EULER[360][180], EXM, atol=5e-5)
assert EULER[2][1, 1] > EXM[1] and EULER[2][2, 1] > EX1[1] and EULER[12][12, 1] > EX1[1]      # el paso largo se adelanta
ex10 = cuadrar(100 * EX10, 2)                          # a los diez años las cuatro soluciones coinciden en las cifras impresas
assert all(np.allclose(cuadrar(100 * EULER[pasos][-1], 2), ex10) for _, pasos in PASOS)
guardar("eu10-00", ex10[0], 2); guardar("eu10-01", ex10[1], 2); guardar("eu10-02", ex10[2], 2)
guardar("ex1-01", EX1[1], 4); guardar("eu-s-01", EULER[2][2, 1], 4); guardar("eu-d-01", EULER[360][360, 1], 4)
meses = np.arange(121)
desc = (1 + I) ** -(meses / 12)
BEN = 1000
valor_enf, a_sano = BEN * (desc[1:] * MES[1:, 1]).sum(), (desc[:120] * MES[:120, 0]).sum()
assert r(r(valor_enf, 2) / r(a_sano, 3), 2) == r(valor_enf / a_sano, 2)
guardar("en-valor", valor_enf, 2); guardar("en-a00", a_sano, 3); guardar("en-P", valor_enf / a_sano, 2)
# ejercicios de 9.5
cuarto = kolmogorov(mu, [1, 0, 0], 1, 4)
for j, estado in enumerate(("00", "01", "02")):
    guardar(f"r51-a-{estado}", cuarto[1, j], 5); guardar(f"r51-b-{estado}", cuarto[2, j], 5)
assert abs(sum(r(c, 5) for c in cuarto[2]) - 1) < 1e-9
equilibrio = MU[0, 1] / (MU[0, 1] + MU[1, 0])
vivos10 = ex10[1] / (ex10[0] + ex10[1])               # con las cifras impresas
assert r(100 * vivos10, 2) == r(100 * EX10[1] / (EX10[0] + EX10[1]), 2)
guardar("r52-eq", 100 * equilibrio, 2); guardar("r52-diez", 100 * vivos10, 2)

# ------------------------------------------------------------------ 9.6 el plan de pensiones
def promesas(t, V, x, rotacion=True, pen_jub=PEN):
    """Valor de las tres promesas para una persona de edad x: jubilación, invalidez, fallecimiento; y la renta de los aportes."""
    D = tabla(t, x, rotacion)
    n = JUB - x
    jub = pen_jub * v ** n * D.tp(n, x) * V.af(JUB)
    inv = PEN * D.valor(x, I, {"inv": [renta_invalido(t, x + k + 1) - c12 for k in range(n)]})
    fal = CAP * D.valor(x, I, {"fal": 1})
    return np.array([jub, inv, fal]), D.renta(x, I)


def plan(rotacion=True, pen_jub=PEN):
    """Valor por grupo de edad (jubilación, invalidez, fallecimiento) y suma de las rentas de aportes de las 400 personas."""
    grupos, rentas = [], 0.0
    for g in GRUPO:
        suma = np.zeros(3)
        for _, t, V, col in SEXOS:
            valores, a = promesas(t, V, g[0], rotacion, pen_jub)
            suma += g[col] * valores; rentas += g[col] * a
        grupos.append(suma)
    return np.array(grupos), rentas


(j45, i45, m45), a45 = promesas(H, VH, 45)
v20, af65 = v ** 20, VH.af(65)
assert abs(af65 - (VH.a(65) - c12)) < 1e-12
jub_imp = PEN * r(v20, 5) * r(D45.tp(20, 45), 5) * r(af65, 4)        # con las cifras impresas
assert r(jub_imp) == r(j45)
guardar("pl-p", D45.tp(20, 45), 5); guardar("pl-v20", v20, 5); guardar("pl-a65", af65, 4)
guardar("pl-jub", jub_imp, 0); guardar("pl-inv", i45, 0); guardar("pl-fal", m45, 0)
tot45 = r(jub_imp) + r(i45) + r(m45)
assert tot45 == r(j45 + i45 + m45) and r(tot45 / r(a45, 3)) == r((j45 + i45 + m45) / a45)
guardar("pl-total", tot45, 0); guardar("pl-a", a45, 3); guardar("pl-aporte", tot45 / r(a45, 3), 0)
PLAN, RENTAS = plan()
celdas = np.round(PLAN)
filas("cap09_plan", [[(g[0], 0), (g[1] + g[2], 0)] + [(c, 0) for c in fila] + [(fila.sum(), 0), (fila.sum() / (g[1] + g[2]), 0)] for g, fila in zip(GRUPO, celdas)])
T_JUB, T_INV, T_FAL = celdas.sum(axis=0)
T_PLAN = T_JUB + T_INV + T_FAL
assert abs(T_PLAN - PLAN.sum()) < 3
guardar("plan-jub", T_JUB, 0); guardar("plan-inv", T_INV, 0); guardar("plan-fal", T_FAL, 0); guardar("plan-total", T_PLAN, 0); guardar("plan-media", T_PLAN / 400, 0)
guardar("plan-jub-pct", 100 * T_JUB / T_PLAN, 0); guardar("plan-56-pct", 100 * celdas[3].sum() / T_PLAN, 0)
APORTE = PLAN.sum() / RENTAS
guardar("plan-aporte", APORTE, 0); guardar("plan-primer", 400 * r(APORTE), 0)
SINROT, _ = plan(rotacion=False)
guardar("plan-sin", SINROT.sum(), 0); guardar("plan-sube", 100 * (SINROT.sum() / PLAN.sum() - 1), 0)
# ejercicios de 9.6
(j36, i36, m36), _ = promesas(M, VM, 36)
p36_5, v29, af65m = r(DM36.tp(29, 36), 5), r(v ** 29, 5), r(VM.af(65), 3)
jub36 = PEN * v29 * p36_5 * af65m
guardar("x61-p", p36_5, 5); guardar("x61-v", v29, 5); guardar("x61-a65", af65m, 3); guardar("x61-inv", i36, 0); guardar("x61-fal", m36, 0)
guardar("r61-jub", jub36, 0); guardar("r61-total", r(jub36) + r(i36) + r(m36), 0); guardar("r61-aporte", (r(jub36) + r(i36) + r(m36)) / r(a36, 4), 0)
assert r(jub36) == r(j36)
guardar("r62-total", T_PLAN + T_JUB / 3, 0); guardar("r62-sube", 100 * T_JUB / 3 / T_PLAN, 1)
DM36S = tabla(M, 36, rotacion=False)                   # ejercicio con la hoja: la trabajadora de 36 años, sin rotación
guardar("r63-pj", 100 * DM36S.tp(29, 36), 2); guardar("r63-pm", 100 * DM36S.sale("fal", 36), 2); guardar("r63-pi", 100 * DM36S.sale("inv", 36), 2)
guardar("r63-total", promesas(M, VM, 36, rotacion=False)[0].sum(), 0); guardar("r63-pj-con", 100 * DM36.tp(29, 36), 2)
guardar("r63-pm-con", 100 * DM36.sale("fal", 36), 2); guardar("r63-pi-con", 100 * DM36.sale("inv", 36), 2); guardar("r63-pr-con", 100 * DM36.sale("rot", 36), 2)
assert abs(plan(pen_jub=4800)[0].sum() - (PLAN.sum() + PLAN[:, 0].sum() / 3)) < 1e-6

# ------------------------------------------------------------------ problemas resueltos
# R1 una tabla de tres años, a mano: fallecimiento y rotación, para una persona
R1_M, R1_R, R1_C = (0.004, 0.005, 0.006), (0.10, 0.08, 0.06), 10_000
sigue1, renglones, pagos = 1.0, [], []
for k, (qm, qr) in enumerate(zip(R1_M, R1_R)):
    _, p1, mus1, mut1, (dmk, drk) = a_mano((qm, qr), 6)      # fuerzas con seis decimales
    dmk, drk = r(dmk, 5), r(drk, 5)
    exm, _ = dependientes({"m": qm, "r": qr})
    assert r(float(exm["m"]), 5) == dmk and r(float(exm["r"]), 5) == drk and abs(p1 + dmk + drk - 1) < 1.5e-5
    if k == 0:
        guardar("r1-mum", mus1[0], 6); guardar("r1-mur", mus1[1], 6); guardar("r1-mut", mut1, 6); guardar("r1-p", p1, 4); guardar("r1-qt", 1 - p1, 4)
        guardar("r1-qm", dmk, 5)
    pagos.append(r(sigue1 * dmk, 6))
    renglones.append([(k + 1, 0), (qm, 3), (dmk, 5), (qr, 2), (drk, 5), (p1, 5), (sigue1, 5), (pagos[-1], 6)])       # cada causa: su tasa y lo que sale por ella
    sigue1 = r(sigue1 * p1, 5)
filas("cap09_r1", renglones)
D1 = Decrementos({"fal": lambda x: R1_M[x], "rot": lambda x: R1_R[x]}, 0, 3)
unica1 = R1_C * sum(v ** (k + 1) * d for k, d in enumerate(pagos))
assert r(sum(pagos), 4) == r(float(D1.sale("fal", 0)), 4) and r(unica1) == r(R1_C * D1.valor(0, I, {"fal": 1})) and r(sigue1, 4) == r(float(D1.tp(3, 0)), 4)
guardar("r1-pm", sum(pagos), 4); guardar("r1-sigue", sigue1, 4); guardar("r1-unica", unica1, 0)
for k, (pago, fila) in enumerate(zip(pagos, renglones), 1):
    guardar(f"r1-m{k}", pago, 6); guardar(f"r1-p{k}", fila[5][0], 5)
sola = sum(np.prod([1 - q for q in R1_M[:k]]) * R1_M[k] for k in range(3))        # sin rotación: fallecer en los tres años
guardar("r1-sola", sola, 4); guardar("r1-unica-sola", R1_C * sum(v ** (k + 1) * np.prod([1 - q for q in R1_M[:k]]) * R1_M[k] for k in range(3)), 0)

# R2 las cancelaciones del seguro del crédito
CAN = 0.06
DCAN = Decrementos({"fal": H.q, "can": lambda x: CAN}, XC, XC + NC)
A_can, a_can = DCAN.valor(XC, I, {"fal": 1}), DCAN.renta(XC, I, NC)
P_can = CRED * r(A_can, 5) / r(a_can, 4)
assert r(P_can) == r(CRED * A_can / a_can)
guardar("r2-can", 100 * CAN, 0); guardar("r2-A", A_can, 5); guardar("r2-a", a_can, 4); guardar("r2-P", P_can, 0); guardar("r2-baja", r(P0) - r(P_can), 0)
guardar("r2-prob", 100 * DCAN.sale("can", XC), 0); guardar("r2-A0", VH.A(XC, NC), 5); guardar("r2-a0", VH.a(XC, NC), 4)
assert r(CRED * r(VH.A(XC, NC), 5) / r(VH.a(XC, NC), 4)) == r(P0)
RES = [CRED * VH.A(XC + k + 1, NC - k - 1) - P0 * VH.a(XC + k + 1, NC - k - 1) if k < NC - 1 else 0.0 for k in range(NC)]     # reserva al final de cada año
P_res = DCAN.valor(XC, I, {"fal": CRED, "can": RES}) / a_can
guardar("r2-P-res", P_res, 0)

# R3 un programa de prevención: la invalidez baja a la mitad
D45P = tabla(H, 45, invalidez=0.5)
prev = [100 * D45P.tp(20, 45)] + [100 * D45P.sale(j, 45) for j in ("fal", "inv", "rot")]
prev_imp = cuadrar(prev, 1)
for clave, valor in zip(("pj", "pm", "pi", "pr"), prev_imp):
    guardar(f"r3-{clave}", valor, 1)
assert np.abs(prev_imp - prev).max() < 0.1 and abs(prev_imp.sum() - 100) < 1e-9
guardar("r3-qi", 0.5 * tasa_invalidez(45), 6); guardar("r3-baja", 100 * (1 - prev[2] / (100 * D45.sale("inv", 45))), 0)
EMP_P = empresa(invalidez=0.5).sum(axis=0)
guardar("r3-emp-inv", EMP_P[2], 1); guardar("r3-emp-jub", EMP_P[0], 1)

# R4 exoneración de primas por invalidez en el seguro del crédito
C20 = Cadena(MAT_H, XC, NC)
A_exo = C20.seguro(0, 0, 2, I) + C20.seguro(0, 1, 2, I)
e00, e01 = C20.renta(0, 0, I, NC), C20.renta(0, 1, I, NC)
assert abs(e00 - aC) < 1e-12
P_exo, P_sin = CRED * r(A_exo, 5) / r(e00, 4), CRED * r(A_exo, 5) / (r(e00, 4) + r(e01, 4))
assert r(P_exo) == r(CRED * A_exo / e00) and r(P_sin) == r(CRED * A_exo / (e00 + e01))
guardar("r4-A", A_exo, 5); guardar("r4-a00", e00, 4); guardar("r4-a01", e01, 4); guardar("r4-P", P_exo, 0); guardar("r4-P-sin", P_sin, 0)
guardar("r4-dif", r(P_exo) - r(P_sin), 0); guardar("r4-suma", r(e00, 4) + r(e01, 4), 4)
guardar("r4-A0", C20.seguro(0, 0, 2, I), 5); guardar("r4-A1", C20.seguro(0, 1, 2, I), 5)
assert abs(r(C20.seguro(0, 0, 2, I), 5) + r(C20.seguro(0, 1, 2, I), 5) - r(A_exo, 5)) < 1e-9 and abs(C20.seguro(0, 0, 2, I) - Am) < 1e-12

# R5 la reserva de la renta de invalidez depende del estado
def reservas(t, P):
    """Reservas a los t años de la renta de invalidez del hombre de 40: si está activo y si está inválido."""
    C = Cadena(MAT_H, 40 + t, 25 - t)
    return RENTA * C.renta(0, 1, I, 25 - t) - P * C.renta(0, 0, I, 25 - t), RENTA * C.renta(1, 1, I, 25 - t), C


V0, V1, C50 = reservas(10, P_inv)
g01, g00, g11 = C50.renta(0, 1, I, 15), C50.renta(0, 0, I, 15), C50.renta(1, 1, I, 15)
P2 = r(P_inv, 2)
V0_imp, V1_imp = RENTA * r(g01, 4) - P2 * r(g00, 3), RENTA * r(g11, 4)
assert r(V0_imp) == r(V0) and r(V1_imp) == r(V1)
guardar("r5-P", P2, 2); guardar("r5-a01", g01, 4); guardar("r5-a00", g00, 3); guardar("r5-a11", g11, 4); guardar("r5-V0", V0_imp, 0); guardar("r5-V1", V1_imp, 0)
W0, W1, _ = reservas(11, P_inv)
p50 = np.round(MAT_H(50), 6)
izq, der = (r(V0, 2) + P2) * (1 + I), p50[0, 0] * r(W0, 2) + p50[0, 1] * r(W1, 2)
assert abs((V0 + P_inv) * (1 + I) - (MAT_H(50)[0][0] * W0 + MAT_H(50)[0][1] * W1)) < 1e-9 and abs(izq - der) < 0.05
guardar("r5-V0c", V0, 2)
guardar("r5-W0", W0, 2); guardar("r5-W1", W1, 2); guardar("r5-p00", p50[0, 0], 6); guardar("r5-p01", p50[0, 1], 6); guardar("r5-izq", izq, 2); guardar("r5-der", der, 2)
negativa = min(t for t in range(1, 25) if reservas(t, P_inv)[0] < 0)
guardar("r5-neg", 40 + negativa, 0)

# R6 intensidades constantes en el modelo de invalidez permanente: fórmulas exactas
K01, K02, K12, T6 = 0.01, 0.005, 0.04, 10
e_a, e_b = np.exp(-(K01 + K02) * T6), np.exp(-K12 * T6)
f01 = K01 / (K12 - K01 - K02) * (r(e_a, 6) - r(e_b, 6))
MU6 = [[0, K01, K02], [0, 0, K12], [0, 0, 0]]
ex6 = exacta(MU6, T6)[0]
assert abs(e_a - ex6[0]) < 1e-12 and abs(f01 - ex6[1]) < 1e-6
guardar("r6-mu01", K01, 2); guardar("r6-mu02", K02, 3); guardar("r6-mu12", K12, 2); guardar("r6-suma", K01 + K02, 3)
guardar("r6-coef", K01 / (K12 - K01 - K02), 1)
guardar("r6-ea", e_a, 6); guardar("r6-eb", e_b, 6); guardar("r6-p00", e_a, 4); guardar("r6-p01", f01, 4); guardar("r6-p02", 1 - r(e_a, 4) - r(f01, 4), 4)
assert r(1 - r(e_a, 4) - r(f01, 4), 4) == r(ex6[2], 4)
eu6 = kolmogorov(lambda t: MU6, [1, 0, 0], T6, 12)[-1]
guardar("r6-eu-00", eu6[0], 4); guardar("r6-eu-01", eu6[1], 4)

# R7 derechos adquiridos: quien se va después de los 55 conserva media pensión
DESDE, PARTE = 55, 0.5
llega = sum(D45.tp(k, 45) * D45.q("rot", 45 + k) * H.tpx(JUB - (46 + k), 46 + k) for k in range(DESDE - 45, JUB - 45))
adq = PARTE * PEN * r(v20, 5) * r(af65, 4) * r(llega, 5)
assert r(adq) == r(PARTE * PEN * v20 * af65 * llega)
guardar("r7-prob", llega, 5); guardar("r7-se-va", 100 * D45.sale("rot", 45, JUB - DESDE, DESDE - 45), 1); guardar("r7-valor", adq, 0)
guardar("r7-total", tot45 + r(adq), 0); guardar("r7-sube", 100 * r(adq) / tot45, 0)

# R8 años esperados en cada estado
años00, años01 = sum(C40.prob(0, 0, k) for k in range(1, 26)), sum(C40.prob(0, 1, k) for k in range(1, 26))
años_tabla = sum(H.tpx(k, 40) for k in range(1, 26))
guardar("r8-e00", años00, 2); guardar("r8-e01", años01, 2); guardar("r8-suma", r(años00, 2) + r(años01, 2), 2); guardar("r8-tabla", años_tabla, 2)
C50L = Cadena(MAT_H, 50, H.omega - 50)
vida_inv = sum(C50L.prob(1, 1, k) for k in range(1, H.omega - 50 + 1))
vida_tabla = sum(H.tpx(k, 50) for k in range(1, H.omega - 50 + 1))
guardar("r8-inv50", vida_inv, 1); guardar("r8-e50", vida_tabla, 1); guardar("r8-menos", r(vida_tabla, 1) - r(vida_inv, 1), 1)

# ------------------------------------------------------------------ problemas propuestos del final
DCM = tabla(M, 35, rotacion=False, x1=50)             # mujer de 35 años, crédito de $50,000 a 15 años
Bm, Bi, bC = DCM.valor(35, I, {"fal": 1}), DCM.valor(35, I, {"inv": 1}), DCM.renta(35, I, 15)
u71 = 50_000 * (r(Bm, 5) + r(Bi, 5))
guardar("x71-Am", Bm, 5); guardar("x71-Ai", Bi, 5); guardar("x71-a", bC, 4); guardar("r71-unica", u71, 0); guardar("r71-P", r(u71) / r(bC, 4), 2)
D60 = tabla(H, 45, x1=60)                              # jubilación a los 60 años
p60j, v15, af60 = r(D60.tp(15, 45), 5), r(v ** 15, 5), r(VH.af(60), 4)
guardar("x72-p", p60j, 5); guardar("x72-v", v15, 5); guardar("x72-a", af60, 4); guardar("r72-jub", PEN * p60j * v15 * af60, 0)
guardar("r72-veces", PEN * p60j * v15 * af60 / r(jub_imp), 1)
C55 = Cadena(MAT_H, 55, 10)
h01, h00, h11 = r(C55.renta(0, 1, I, 10), 4), r(C55.renta(0, 0, I, 10), 3), r(C55.renta(1, 1, I, 10), 4)
guardar("x73-a01", h01, 4); guardar("x73-a00", h00, 3); guardar("x73-a11", h11, 4); guardar("r73-V0-abs", -(RENTA * h01 - P2 * h00), 0); guardar("r73-V1", RENTA * h11, 0)
assert abs(RENTA * h01 - P2 * h00 - reservas(15, P_inv)[0]) < 1.0
DOBLE = tabla(H, 45, invalidez=2.0)                    # con la hoja: la invalidez se duplica (0.0005 pasa a 0.001)
n45 = JUB - 45
j2 = PEN * v ** n45 * DOBLE.tp(n45, 45) * VH.af(JUB)
i2 = PEN * DOBLE.valor(45, I, {"inv": [renta_invalido(H, 45 + k + 1) - c12 for k in range(n45)]})
m2 = CAP * DOBLE.valor(45, I, {"fal": 1})
guardar("r75-jub", j2, 0); guardar("r75-inv", i2, 0); guardar("r75-total", j2 + i2 + m2, 0); guardar("r75-aporte", (j2 + i2 + m2) / DOBLE.renta(45, I), 0)
guardar("r75-pi", 100 * DOBLE.sale("inv", 45), 2); guardar("r75-fal", m2, 0); guardar("r75-pi-antes", 100 * D45.sale("inv", 45), 2)
C4, _ = invalidez_permanente(H, 45, JUB, con_rotacion=True)          # cuatro estados: activo, inválido, fallecido y fuera de la empresa
CR = Cadena(C4, 45, 15)
guardar("r76-inv", 100 * CR.prob(0, 1, 15), 2); guardar("r76-act", 100 * CR.prob(0, 0, 15), 1)
guardar("r76-fal", 100 * CR.prob(0, 2, 15), 1); guardar("r76-fuera", 100 * CR.prob(0, 3, 15), 1); guardar("r76-queda", 100 * D45.sale("inv", 45, 15), 2)
assert abs(CR.prob(0, 0, 15) - D45.tp(15, 45)) < 1e-12


if __name__ == "__main__":
    N.escribir()
    print(f"{len(N.V)} números escritos en numeros/cap09.tex")

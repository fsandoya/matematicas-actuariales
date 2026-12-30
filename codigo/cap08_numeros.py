"""Calcula todos los números que imprime el capítulo 8 y los guarda como \\valor{clave}."""
import numpy as np

from cap02_numeros import GRUPO
from comun import Numeros, filas
from dosvidas import Pareja
from mortalidad import iess2020
from seguros import Valores

N = Numeros("cap08")
guardar = N.guardar
H, M = iess2020("h"), iess2020("m")
I = 0.04
v, d = 1 / (1 + I), I / (1 + I)
VH, VM = Valores(H, I), Valores(M, I)
c12 = 11 / 24
r = round

# ------------------------------------------------------------------ el caso: la mujer de 65 años con $60,000 y su esposo de 68
XE, YE, C, REV = 65, 68, 60_000, 0.60                 # ella es (x) y él es (y); al viudo le queda el 60 %
PEN = Pareja(M, XE, H, YE, I)
ax, ay, axy, au = (PEN.a(s) for s in ("x", "y", "xy", "u"))
assert abs(ax - VM.a(XE)) < 1e-10 and abs(ay - VH.a(YE)) < 1e-10 and abs(au - (ax + ay - axy)) < 1e-12
guardar("a-x", ax, 4); guardar("a-y", ay, 4); guardar("a-xy", axy, 4); guardar("a-u", au, 4)
guardar("a-rev", r(ay, 4) - r(axy, 4), 4)             # con las cifras impresas
guardar("a-rev-x", r(ax, 4) - r(axy, 4), 4)           # la que cobraría ella tras el fallecimiento de él
amx, amy, amxy, amu = (PEN.am(s) for s in ("x", "y", "xy", "u"))
assert abs(amx - VM.af(XE)) < 1e-10 and abs(amu - (au - c12)) < 1e-10 and abs(PEN.am("x|y") - PEN.a("x|y")) < 1e-10
guardar("am-x", amx, 3); guardar("am-y", amy, 3); guardar("am-xy", amxy, 3); guardar("am-u", amu, 3)
V_REV, V_BAJA = amx + REV * PEN.a("x|y"), amxy + REV * (au - axy)
guardar("am-rev", V_REV, 3); guardar("am-baja", V_BAJA, 3)
pension = lambda valor, capital=C: capital / (12 * valor)
B_SOLA, B_ULT, B_REV, B_BAJA = pension(amx), pension(amu), pension(V_REV), pension(V_BAJA)
guardar("pen-sola", B_SOLA, 0); guardar("pen-ult", B_ULT, 0); guardar("pen-rev", B_REV, 0); guardar("pen-rev-el", REV * B_REV, 0); guardar("pen-baja", B_BAJA, 0); guardar("pen-baja-uno", REV * B_BAJA, 0)
guardar("baja-ult", r(B_SOLA) - r(B_ULT), 0); guardar("baja-rev", r(B_SOLA) - r(B_REV), 0); guardar("baja-ult-pct", 100 * (1 - B_ULT / B_SOLA), 0); guardar("baja-rev-pct", 100 * (1 - B_REV / B_SOLA), 0)
guardar("sube-baja", r(B_BAJA) - r(B_SOLA), 0)
filas("cap08_modalidades", [
    ["Solo mientras viva ella", (amx, 3), (B_SOLA, 0), (B_SOLA, 0), "$0$"],
    ["Mientras viva alguno de los dos", (amu, 3), (B_ULT, 0), (B_ULT, 0), (B_ULT, 0)],
    [r"Con reversión del 60\,\% al esposo", (V_REV, 3), (B_REV, 0), (B_REV, 0), (REV * B_REV, 0)],
    [r"Baja al 60\,\% al primer fallecimiento", (V_BAJA, 3), (B_BAJA, 0), (REV * B_BAJA, 0), (REV * B_BAJA, 0)]])

# 8.1 probabilidades de los cuatro estados
ESTADOS = lambda par, t: (par.prob("xy", t), par.prob("y|x", t), par.prob("x|y", t), 1 - par.prob("u", t))   # los dos, solo (x), solo (y), ninguno
MARCAS = (5, 10, 15, 20, 25, 30)
filas("cap08_estados", [[(t, 0), (100 * PEN.prob("x", t), 1), (100 * PEN.prob("y", t), 1)] + [(100 * p, 1) for p in ESTADOS(PEN, t)] for t in MARCAS])
for t in (10, 20):
    dos, ella, el, nadie = ESTADOS(PEN, t)
    assert abs(dos + ella + el + nadie - 1) < 1e-12
    guardar(f"p{t}-x", 100 * PEN.prob("x", t), 1); guardar(f"p{t}-y", 100 * PEN.prob("y", t), 1); guardar(f"p{t}-xy", 100 * dos, 1); guardar(f"p{t}-ella", 100 * ella, 1)
    guardar(f"p{t}-el", 100 * el, 1); guardar(f"p{t}-nadie", 100 * nadie, 1); guardar(f"p{t}-u", 100 * PEN.prob("u", t), 1)
guardar("p20-x-u", PEN.prob("x", 20), 3); guardar("p20-y-u", PEN.prob("y", 20), 3)
guardar("p15-uno", 100 * (PEN.prob("u", 15) - PEN.prob("xy", 15)), 1)
ex, ey, exy, eu = (PEN.e(s) for s in ("x", "y", "xy", "u"))
guardar("e-x", ex, 2); guardar("e-y", ey, 2); guardar("e-xy", exy, 2); guardar("e-u", eu, 2); guardar("e-viuda", ex - exy, 2); guardar("e-viudo", ey - exy, 2)
guardar("e-xy-0", exy, 0); guardar("e-u-0", eu, 0); guardar("e-viuda-0", ex - exy, 0); guardar("e-viudo-0", ey - exy, 0)
# ejercicios de 8.1
CRE = Pareja(H, 40, M, 38, I)                          # la pareja del crédito: él es (x) y ella es (y)
guardar("x11-px", CRE.prob("x", 20), 5); guardar("x11-py", CRE.prob("y", 20), 5); guardar("x11-xy", 100 * CRE.prob("xy", 20), 1)
guardar("x11-alguna", 100 * (1 - CRE.prob("xy", 20)), 1); guardar("x11-dos", 100 * (1 - CRE.prob("x", 20)) * (1 - CRE.prob("y", 20)), 2)
P3 = [H.tpx(10, x) for x in (50, 55, 60)]              # tres hermanos
for n, p in zip("abc", P3):
    guardar(f"x13-p{n}", p, 4)
guardar("x13-tres", 100 * np.prod(P3), 1); guardar("x13-alguno", 100 * (1 - np.prod([1 - p for p in P3])), 2)
guardar("x13-dos", 100 * sum(np.prod([1 - p if j == k else p for j, p in enumerate(P3)]) for k in range(3)), 1)

# 8.2 ejercicios
for pct in (50, 75):
    guardar(f"x21-{pct}", pension(amx + pct / 100 * PEN.a("x|y")), 0); guardar(f"x21-{pct}-el", pct / 100 * pension(amx + pct / 100 * PEN.a("x|y")), 0)
OTRA, C2 = Pareja(H, 65, M, 60, I), 100_000            # él es el titular
guardar("x22-ax", OTRA.a("x"), 4); guardar("x22-ay", OTRA.a("y"), 4); guardar("x22-axy", OTRA.a("xy"), 4)
guardar("x22-sola", pension(OTRA.am("x"), C2), 0); guardar("x22-ult", pension(OTRA.am("u"), C2), 0); guardar("x22-rev", pension(OTRA.am("x") + 0.5 * OTRA.a("x|y"), C2), 0)
guardar("x22-rev-ella", 0.5 * pension(OTRA.am("x") + 0.5 * OTRA.a("x|y"), C2), 0)
guardar("x23-a", PEN.a("xy", 10), 4); guardar("x23-E", PEN.E("xy", 10), 5); guardar("x23-am", PEN.am("xy", 10), 3); guardar("x23-valor", 2_400 * PEN.am("xy", 10), 0)
assert abs(PEN.am("xy", 10) - (PEN.a("xy", 10) - c12 * (1 - PEN.E("xy", 10)))) < 1e-12

# 8.3 seguros: el crédito de la pareja y los seguros de vida entera de la otra pareja
CAP, PLAZO = 80_000, 20
A_cr, a_cr, E_cr = CRE.A("xy", PLAZO), CRE.a("xy", PLAZO), CRE.E("xy", PLAZO)
assert abs(A_cr - (1 - d * a_cr - E_cr)) < 1e-12
P_cr, P_el, P_ella = CAP * A_cr / a_cr, CAP * CRE.A("x", PLAZO) / CRE.a("x", PLAZO), CAP * CRE.A("y", PLAZO) / CRE.a("y", PLAZO)
assert abs(P_el - CAP * VH.A(40, PLAZO) / VH.a(40, PLAZO)) < 1e-9 and abs(P_ella - CAP * VM.A(38, PLAZO) / VM.a(38, PLAZO)) < 1e-9
guardar("cr-A", A_cr, 6); guardar("cr-a", a_cr, 4); guardar("cr-E", E_cr, 5); guardar("cr-P", P_cr, 2); guardar("cr-P0", P_cr, 0); guardar("cr-Px", P_el, 2); guardar("cr-Py", P_ella, 2)
guardar("cr-suma", P_el + P_ella, 2); guardar("cr-dif", r(P_el + P_ella, 2) - r(P_cr, 2), 2); guardar("cr-alguna", 100 * (1 - CRE.prob("xy", PLAZO)), 1)
guardar("cr-dos", 100 * (1 - CRE.prob("x", PLAZO)) * (1 - CRE.prob("y", PLAZO)), 2)
SEG = 10_000
for s in ("x", "y", "xy", "u"):
    guardar(f"A-{s}", PEN.A(s), 5); guardar(f"seg-{s}", SEG * PEN.A(s), 0)
    assert abs(PEN.A(s) - (1 - d * PEN.a(s))) < 1e-12
guardar("seg-suma", SEG * (PEN.A("x") + PEN.A("y")), 0)
# ejercicios de 8.3
guardar("x31-a", CRE.a("xy"), 4); guardar("x31-P", 50_000 * (1 / r(CRE.a("xy"), 4) - d), 2)      # con la renta del enunciado
assert abs(50_000 * CRE.A("xy") / CRE.a("xy") - 50_000 * (1 / r(CRE.a("xy"), 4) - d)) < 0.02
guardar("x32-valor", 30_000 * (PEN.A("x") + PEN.A("y")), 0); guardar("x32-suma", r(PEN.A("x"), 5) + r(PEN.A("y"), 5), 5)

# 8.4 viudedad y orfandad
VIU, ORF, JUB, MAYOR = 200, 150, 65, 18               # pensiones mensuales, edad de jubilación y edad en que termina la orfandad
TRA = Pareja(H, 45, M, 42, I)                         # trabajador de 45 años y esposa de 42
n_tra = JUB - 45
guardar("vi-ay", TRA.a("y"), 4); guardar("vi-axy", TRA.a("xy"), 4); guardar("vi-rev", TRA.a("x|y"), 4); guardar("vi-E", TRA.E("xy", n_tra), 5); guardar("vi-rev65", TRA.despues(n_tra).a("x|y"), 4)
guardar("vi-unidad", TRA.viudedad(n_tra), 4); guardar("vi-valor", 12 * VIU * TRA.viudedad(n_tra), 0); guardar("vi-todo", 12 * VIU * TRA.a("x|y"), 0)
guardar("vi-resto", r(12 * VIU * TRA.a("x|y")) - r(12 * VIU * TRA.viudedad(n_tra)), 0)     # la resta, con los dos valores impresos
n_orf = MAYOR - 8
orf = lambda val, x, n: val.cierta(n, 12) - val.af(x, n)                # renta mensual de 1 al año para el hijo, si el padre o la madre ya no vive
guardar("or-cierta", VH.cierta(n_orf, 12), 4); guardar("or-temp", VH.af(45, n_orf), 4); guardar("or-dif", orf(VH, 45, n_orf), 4); guardar("or-valor", 12 * ORF * orf(VH, 45, n_orf), 0)
# ejercicios de 8.4
TRB = Pareja(M, 36, H, 40, I); n_trb = JUB - 36       # trabajadora de 36 años y esposo de 40
guardar("x41-rev", TRB.a("x|y"), 4); guardar("x41-E", TRB.E("xy", n_trb), 5); guardar("x41-rev65", TRB.despues(n_trb).a("x|y"), 4); guardar("x41-unidad", TRB.viudedad(n_trb), 4)
guardar("x41-valor", 12 * VIU * TRB.viudedad(n_trb), 0)
for hijo in (4, 9):
    n = MAYOR - hijo
    guardar(f"x42-c{hijo}", VM.cierta(n, 12), 4); guardar(f"x42-t{hijo}", VM.af(36, n), 4); guardar(f"x42-v{hijo}", 12 * ORF * orf(VM, 36, n), 0)
guardar("x42-total", 12 * ORF * (orf(VM, 36, MAYOR - 4) + orf(VM, 36, MAYOR - 9)), 0)

# 8.5 el orden de los fallecimientos
o_el, o_ella = PEN.primero("y"), PEN.primero("x")
assert abs(o_el + o_ella - 1) < 1e-9
guardar("ord-el", o_el, 3); guardar("ord-ella", o_ella, 3); guardar("ord-el-pct", 100 * o_el, 0); guardar("ord-ella-pct", 100 * o_ella, 0)
guardar("viuda-anios", (ex - exy) / o_el, 1); guardar("viudo-anios", (ey - exy) / o_ella, 1)
CON = 20_000
A1_el, A1_ella = PEN.Aprimero("y"), PEN.Aprimero("x")
assert abs(A1_el + A1_ella - PEN.A("xy")) < 1e-12
guardar("co-A", A1_el, 5); guardar("co-valor", CON * A1_el, 0); guardar("co-entera", CON * PEN.A("y"), 0); guardar("co-ella", CON * A1_ella, 0); guardar("co-primera", CON * PEN.A("xy"), 0)
guardar("co-ahorro", 100 * (1 - A1_el / PEN.A("y")), 0)
# ejercicios de 8.5
guardar("x51-p", 100 * CRE.primero("x"), 1); guardar("x51-p20-el", 100 * CRE.primero("x", PLAZO), 1); guardar("x51-p20-ella", 100 * CRE.primero("y", PLAZO), 1)
guardar("x51-nadie", 100 * CRE.prob("xy", PLAZO), 1)
guardar("x52-A", PEN.A("y") - A1_el, 5); guardar("x52-valor", CON * (PEN.A("y") - A1_el), 0)

# 8.6 dependencia: choque común
ETA = 0.002
DEP = Pareja(M, XE, H, YE, I, ETA)
assert abs(DEP.a("x") - ax) < 1e-12 and abs(DEP.a("y") - ay) < 1e-12              # cada vida conserva su tabla
assert abs(DEP.a("xy") - sum((v * np.exp(ETA)) ** k * PEN.prob("xy", k) for k in range(PEN.n + 1))) < 1e-10
guardar("eta", ETA, 3); guardar("eta-mil", 1_000 * ETA, 0); guardar("eta-i", 100 * ((1 + I) * np.exp(-ETA) - 1), 2)
guardar("eta-axy", DEP.a("xy"), 4); guardar("eta-au", DEP.a("u"), 4); guardar("eta-amu", DEP.am("u"), 3); guardar("eta-pen", pension(DEP.am("u")), 0)
guardar("eta-sube", r(pension(DEP.am("u"))) - r(B_ULT), 0); guardar("eta-pct", 100 * (r(pension(DEP.am("u"))) / r(B_ULT) - 1), 1); guardar("eta-seg", SEG * DEP.A("xy"), 0)     # el porcentaje, con las pensiones impresas
guardar("eta-seg-baja", r(SEG * PEN.A("xy")) - r(SEG * DEP.A("xy")), 0)
guardar("eta-p20", 100 * DEP.prob("xy", 20), 1); guardar("eta-f20", np.exp(20 * ETA), 4)
assert min(M.q(x) for x in range(XE, 105)) > ETA and min(H.q(x) for x in range(YE, 105)) > ETA     # el choque no puede superar la mortalidad de la tabla
# ejercicios de 8.6
ETA4 = 0.005
DEP4 = Pareja(M, XE, H, YE, I, ETA4)
guardar("x61-eta", ETA4, 3)
guardar("x61-axy", DEP4.a("xy"), 4); guardar("x61-ult", pension(DEP4.am("u")), 0); guardar("x61-rev", pension(DEP4.am("x") + REV * DEP4.a("x|y")), 0)

# ================================================================== problemas resueltos
# Las claves r1, r2, ... son nombres internos y no cambian; se indica el número con el que el libro imprime cada problema.
# R8.1, claves r1: la edad del cónyuge (la renta del último superviviente y la pensión, con las cifras impresas de cada fila)
EDADES = (58, 63, 68, 73, 78)
ren = []
for y in EDADES:
    par = Pareja(M, XE, H, y, I)
    u_imp = r(r(ax, 4) + r(par.a("y"), 4) - r(par.a("xy"), 4), 4)
    b = pension(u_imp - c12)
    assert abs(u_imp - par.a("u")) < 1.6e-4 and r(b) == r(pension(par.am("u"))), y
    ren.append([(y, 0), (par.a("y"), 4), (par.a("xy"), 4), (u_imp, 4), (b, 0), (100 * (1 - r(b) / r(B_SOLA)), 0)])
    guardar(f"r1-pen-{y}", b, 0)
filas("cap08_edades", ren)
guardar("r1-dif", r(pension(Pareja(M, XE, H, 78, I).am("u"))) - r(pension(Pareja(M, XE, H, 58, I).am("u"))), 0)
guardar("r1-ay-58", Pareja(M, XE, H, 58, I).a("y"), 4); guardar("r1-axy-58", Pareja(M, XE, H, 58, I).a("xy"), 4); guardar("r1-au-58", ren[0][3][0], 4); guardar("r1-amu-58", ren[0][3][0] - c12, 3)
guardar("r1-pct-58", ren[0][5][0], 0); guardar("r1-pct-78", ren[4][5][0], 0)
VIEJO = Pareja(M, XE, H, 100, I)
guardar("r1-pen-100", pension(VIEJO.am("u")), 0); guardar("r1-au-100", VIEJO.a("u"), 4)

# fuera del libro, claves r2: un cálculo a mano: ella tiene 80 años y él 85; todo sale de las seis probabilidades del enunciado
QM = [r(float(M.q(80 + k)), 5) for k in range(3)]; QH = [r(float(H.q(85 + k)), 5) for k in range(3)]
for k in range(3):
    guardar(f"r2-qx{k}", QM[k], 5); guardar(f"r2-qy{k}", QH[k], 5)
p_mano = []                                                                      # viven los dos al cabo de 1, 2 y 3 años
for k in range(3):                                                               # cada eslabón, con el anterior tal como se imprime
    p_mano.append(r((p_mano[-1] if p_mano else 1.0) * (1 - QM[k]) * (1 - QH[k]), 5))
    guardar(f"r2-p{k + 1}", p_mano[k], 5)
a_mano = 1 + v * p_mano[0] + v**2 * p_mano[1]
A_mano = v * (1 - p_mano[0]) + v**2 * (p_mano[0] - p_mano[1]) + v**3 * (p_mano[1] - p_mano[2])
E_mano = v**3 * p_mano[2]
assert abs(A_mano + d * a_mano + E_mano - 1) < 1e-12
guardar("r2-a", a_mano, 4); guardar("r2-A", A_mano, 5); guardar("r2-E", E_mano, 5); guardar("r2-renta", 1_000 * a_mano, 0); guardar("r2-seguro", 10_000 * A_mano, 0)
guardar("r2-da", d * a_mano, 5); guardar("r2-alguna", 100 * (1 - p_mano[2]), 1)
guardar("r2-ella3", 100 * (1 - np.prod([1 - q for q in QM])), 1); guardar("r2-el3", 100 * (1 - np.prod([1 - q for q in QH])), 1)

# R8.2, claves r3: un seguro para dejar herencia: $40,000 cuando fallezca el último (cada cifra, con las impresas)
HER = 40_000
Au_imp, au_imp, axy_imp = r(PEN.A("u"), 5), r(au, 4), r(axy, 4)
guardar("r3-unica", HER * Au_imp, 0); guardar("r3-anual", HER * Au_imp / au_imp, 2); guardar("r3-primera", HER * Au_imp / axy_imp, 2)
guardar("r3-una", HER * r(PEN.A("x"), 5), 0); guardar("r3-comprueba", r(HER * Au_imp / au_imp, 2) * au_imp, 0)
assert abs(HER * PEN.A("u") / au - HER * Au_imp / au_imp) < 0.02 and abs(HER * PEN.A("u") / axy - HER * Au_imp / axy_imp) < 0.02

# R8.3, claves r4: la viudedad en la empresa: el 70 % está casado; la esposa tiene 3 años menos y el esposo 3 años más
CASADOS, DIF_EDAD = 0.70, 3


def viudedad_grupo(pension_mes=VIU):
    ren, total = [], 0.0
    for x, nh, nm in GRUPO:
        vh = 12 * pension_mes * Pareja(H, x, M, x - DIF_EDAD, I).viudedad(JUB - x)
        vm = 12 * pension_mes * Pareja(M, x, H, x + DIF_EDAD, I).viudedad(JUB - x)
        sub = CASADOS * (nh * r(vh) + nm * r(vm))                                # con los valores por persona del cuadro
        total += sub
        ren.append([(x, 0), (nh, 0), (vh, 0), (nm, 0), (vm, 0), (sub / 1e3, 1)])
    return ren, total


ren, TOT_VIU = viudedad_grupo()
filas("cap08_viudedad", ren)
guardar("r4-total", sum(r(c[5][0], 1) for c in ren), 1); guardar("r4-casados", 100 * CASADOS, 0); guardar("r4-personas", CASADOS * sum(g[1] + g[2] for g in GRUPO), 0)
guardar("r4-h", sum(CASADOS * g[1] * r(c[2][0]) for g, c in zip(GRUPO, ren)) / 1e3, 1); guardar("r4-m", sum(CASADOS * g[2] * r(c[4][0]) for g, c in zip(GRUPO, ren)) / 1e3, 1)
guardar("r4-h-56", ren[3][2][0], 0); guardar("r4-m-56", ren[3][4][0], 0); guardar("r4-por-persona", TOT_VIU / sum(g[1] + g[2] for g in GRUPO), 0)
guardar("r4-80", sum(r(c[5][0], 1) for c in ren) * 80 / 70, 1); guardar("r4-h-pct", 100 * N["r4-h"] / N["r4-total"], 0)

# R8.4, claves r5: comprar una pensión para la viuda con primas anuales (con las cifras impresas del ejemplo)
PV = 300
rev_imp, axy_tra, a20_tra = r(TRA.a("x|y"), 4), r(TRA.a("xy"), 4), r(TRA.a("xy", n_tra), 4)
guardar("r5-valor", 12 * PV * rev_imp, 0); guardar("r5-P", 12 * PV * rev_imp / axy_tra, 2); guardar("r5-a20", a20_tra, 4)
guardar("r5-P20", 12 * PV * rev_imp / a20_tra, 2); guardar("r5-ella", 100 * TRA.primero("y"), 0); guardar("r5-el", 100 * TRA.primero("x"), 0)
guardar("r5-comprueba", r(12 * PV * rev_imp / axy_tra, 2) * axy_tra, 0)
assert abs(12 * PV * TRA.a("x|y") / TRA.a("xy") - 12 * PV * rev_imp / axy_tra) < 0.02 and abs(12 * PV * TRA.a("x|y") / TRA.a("xy", n_tra) - 12 * PV * rev_imp / a20_tra) < 0.02

# R8.5, claves r6: el seguro de dos socios: ella tiene 45 años y él 52; $100,000 al que sobreviva, durante 15 años
SOC, CS, NS = Pareja(M, 45, H, 52, I), 100_000, 15
A_s, a_s = SOC.A("xy", NS), SOC.a("xy", NS)
A_s_el, A_s_ella = SOC.Aprimero("y", NS), SOC.Aprimero("x", NS)               # fallece primero él; fallece primero ella
assert abs(A_s_el + A_s_ella - A_s) < 1e-12
P_s = CS * A_s / a_s
guardar("r6-A", A_s, 5); guardar("r6-a", a_s, 4); guardar("r6-P", P_s, 0); guardar("r6-A-el", A_s_el, 5); guardar("r6-A-ella", A_s_ella, 5)
guardar("r6-parte-ella", 100 * A_s_el / A_s, 0); guardar("r6-P-ella", CS * A_s_el / a_s, 0); guardar("r6-P-el", CS * A_s_ella / a_s, 0)
guardar("r6-p-el", 100 * SOC.primero("y", NS), 1); guardar("r6-p-ella", 100 * SOC.primero("x", NS), 1); guardar("r6-mitad", r(P_s) / 2, 2)      # la mitad de la prima impresa
assert r(CS * A_s_el / a_s) + r(CS * A_s_ella / a_s) == r(P_s)

# R8.6, claves r7: diez años después: la reserva de la pensión con reversión en cada estado (cada paso, con las cifras impresas del anterior)
T7 = 10
FUT = PEN.despues(T7)
ANUAL7 = r(12 * r(B_REV, 2))                                                     # $339.58 al mes son unos $4,075 al año
guardar("r7-B", B_REV, 2); guardar("r7-anual", ANUAL7, 0)
u_ella, u_rev, u_y = r(FUT.am("x"), 3), r(FUT.a("x|y"), 4), r(FUT.am("y"), 3)
u_dos, u_el = r(u_ella + REV * u_rev, 3), r(REV * u_y, 3)
assert abs(u_dos - (FUT.am("x") + REV * FUT.a("x|y"))) < 6e-4 and abs(u_el - REV * FUT.am("y")) < 6e-4
guardar("r7-am-x", u_ella, 3); guardar("r7-am-y", u_y, 3); guardar("r7-rev", u_rev, 4); guardar("r7-u-dos", u_dos, 3); guardar("r7-u-el", u_el, 3)
V_dos, V_ella, V_el = r(ANUAL7 * u_dos), r(ANUAL7 * u_ella), r(ANUAL7 * u_el)
guardar("r7-V-dos", V_dos, 0); guardar("r7-V-ella", V_ella, 0); guardar("r7-V-el", V_el, 0)
p_dos, p_ella, p_el, p_nadie = (r(p, 4) for p in ESTADOS(PEN, T7))
assert abs(p_dos + p_ella + p_el + p_nadie - 1) < 1e-9
V_media = r(p_dos * V_dos + p_ella * V_ella + p_el * V_el)
u_pagado = r(PEN.am("x", T7) + REV * PEN.am("x|y", T7), 4)
pagado, v10 = r(ANUAL7 * u_pagado), r(v**T7, 5)
guardar("r7-libera", V_dos - V_ella, 0); guardar("r7-media", V_media, 0); guardar("r7-u-pagado", u_pagado, 4); guardar("r7-pagado", pagado, 0); guardar("r7-v10", v10, 5); guardar("r7-media-hoy", r(v10 * V_media), 0)
guardar("r7-suma", pagado + r(v10 * V_media), 0)
exacto = 12 * B_REV * (PEN.am("x", T7) + REV * PEN.am("x|y", T7)) + v**T7 * 12 * B_REV * sum(
    p * u for p, u in zip(ESTADOS(PEN, T7), (FUT.am("x") + REV * FUT.a("x|y"), FUT.am("x"), REV * FUT.am("y"))))
assert abs(exacto - C) < 1e-6 and abs(pagado + r(v10 * V_media) - C) < 6                # con todos los decimales, la suma es el capital
guardar("p10-xy-u", p_dos, 4); guardar("p10-ella-u", p_ella, 4); guardar("p10-el-u", p_el, 4)
filas("cap08_tresestados", [["Viven los dos", (p_dos, 4), (u_dos, 3), (V_dos, 0)], ["Solo vive ella", (p_ella, 4), (u_ella, 3), (V_ella, 0)],
                            ["Solo vive él", (p_el, 4), (u_el, 3), (V_el, 0)], ["No vive ninguno", (p_nadie, 4), "$0$", "$0$"]])

# fuera del libro, claves r8: el choque común y el crédito de la pareja
ETA8 = 0.0005
CRD = Pareja(H, 40, M, 38, I, ETA8)
P_dep = CAP * r(CRD.A("xy", PLAZO), 6) / r(CRD.a("xy", PLAZO), 4)             # con las cifras impresas
assert abs(P_dep - CAP * CRD.A("xy", PLAZO) / CRD.a("xy", PLAZO)) < 0.02
assert min(M.q(x) for x in range(38, 105)) > ETA8 and min(H.q(x) for x in range(40, 105)) > ETA8
guardar("r8-eta", ETA8, 4); guardar("r8-A", CRD.A("xy", PLAZO), 6); guardar("r8-a", CRD.a("xy", PLAZO), 4); guardar("r8-P", P_dep, 2); guardar("r8-baja", 100 * (1 - P_dep / P_cr), 0)
guardar("r8-alguna", 100 * (1 - CRD.prob("xy", PLAZO)), 1); guardar("r8-dif", r(P_el + P_ella, 2) - r(P_dep, 2), 2); guardar("r8-juntos", 100 * (1 - np.exp(-ETA8 * PLAZO)), 1)
guardar("r8-p20", 100 * CRD.prob("xy", PLAZO), 1); guardar("r8-p20-ind", 100 * CRE.prob("xy", PLAZO), 1); guardar("r8-f20", np.exp(ETA8 * PLAZO), 5); guardar("r8-exp", ETA8 * PLAZO, 2)

# ================================================================== ejercicios del final
guardar("f1-valor", 12 * (400 * r(amxy, 3) + 250 * (r(au, 4) - r(axy, 4))), 0); guardar("f1-dif", r(au, 4) - r(axy, 4), 4)       # con las cifras impresas
assert abs(12 * (400 * amxy + 250 * (au - axy)) - 12 * (400 * r(amxy, 3) + 250 * (r(au, 4) - r(axy, 4)))) < 3
FUT_CR = CRE.despues(10)
guardar("f2-A", FUT_CR.A("xy", 10), 6); guardar("f2-a", FUT_CR.a("xy", 10), 4); guardar("f2-V", CAP * FUT_CR.A("xy", 10) - P_cr * FUT_CR.a("xy", 10), 0)
guardar("f3-cov", r(ex - exy, 2) * r(ey - exy, 2), 1)
MUX, MUY, DELTA = 0.02, 0.03, 0.04
guardar("f4-axy", 1 / (DELTA + MUX + MUY), 2); guardar("f4-au", 1 / (DELTA + MUX) + 1 / (DELTA + MUY) - 1 / (DELTA + MUX + MUY), 2); guardar("f4-orden", 100 * MUX / (MUX + MUY), 0)
guardar("f4-exy", 1 / (MUX + MUY), 0)
kx, ky = np.arange(PEN.n + 1), np.arange(PEN.n + 1)
fx, fy = PEN.p["x"][:-1] - PEN.p["x"][1:], PEN.p["y"][:-1] - PEN.p["y"][1:]           # años enteros que vive cada uno
sola = np.maximum(kx[:, None] - ky[None, :], 0)
m1, m2 = (fx[:, None] * fy[None, :] * sola).sum(), (fx[:, None] * fy[None, :] * sola**2).sum()
assert abs(m1 - (ex - exy)) < 1e-9
NSIM = 10_000
guardar("f5-n", NSIM, 0); guardar("f5-se-p", 100 * np.sqrt(o_el * (1 - o_el) / NSIM), 1); guardar("f5-se-w", np.sqrt((m2 - m1**2) / NSIM), 1); guardar("f5-dt", np.sqrt(m2 - m1**2), 1)
edad300 = next(y for y in range(30, 100) if pension(Pareja(M, XE, H, y, I).am("u")) >= 300)
guardar("f6-edad", edad300, 0); guardar("f6-pen", pension(Pareja(M, XE, H, edad300, I).am("u")), 0); guardar("f6-antes", pension(Pareja(M, XE, H, edad300 - 1, I).am("u")), 0)

# ================================================================== pasos intermedios para el cuaderno del docente (cada uno, con las cifras impresas)
for clave, p in zip(("x", "y", "xy", "ella", "el"), (PEN.prob("x", 15), PEN.prob("y", 15)) + ESTADOS(PEN, 15)[:3]):
    guardar(f"p15-{clave}", 100 * p, 1)
rev_i = r(ay, 4) - r(axy, 4)
for pct in (50, 75):
    paso = r(r(amx, 3) + pct / 100 * rev_i, 3)
    assert r(pension(paso)) == r(pension(amx + pct / 100 * PEN.a("x|y")))
    guardar(f"x21-{pct}-am", paso, 3)
o_am = r(r(OTRA.a("x"), 4) - c12, 3); o_au = r(r(OTRA.a("x"), 4) + r(OTRA.a("y"), 4) - r(OTRA.a("xy"), 4), 4); o_amu = r(o_au - c12, 3)
o_rev = r(r(OTRA.a("y"), 4) - r(OTRA.a("xy"), 4), 4); o_amrev = r(o_am + 0.5 * o_rev, 3)
assert (r(pension(o_am, C2)), r(pension(o_amu, C2)), r(pension(o_amrev, C2))) == (r(pension(OTRA.am("x"), C2)), r(pension(OTRA.am("u"), C2)), r(pension(OTRA.am("x") + 0.5 * OTRA.a("x|y"), C2)))
guardar("x22-am", o_am, 3); guardar("x22-au", o_au, 4); guardar("x22-amu", o_amu, 3); guardar("x22-arev", o_rev, 4); guardar("x22-amrev", o_amrev, 3)
guardar("x22-baja-pct", 100 * (1 - r(pension(OTRA.am("u"), C2)) / r(pension(OTRA.am("x"), C2))), 0)
for hijo in (4, 9):
    dif = r(r(VM.cierta(MAYOR - hijo, 12), 4) - r(VM.af(36, MAYOR - hijo), 4), 4)
    assert r(12 * ORF * dif) == r(12 * ORF * orf(VM, 36, MAYOR - hijo))
    guardar(f"x42-d{hijo}", dif, 4)
x61_au = r(r(ax, 4) + r(ay, 4) - r(DEP4.a("xy"), 4), 4); x61_amu = r(x61_au - c12, 3)
x61_rev = r(r(ay, 4) - r(DEP4.a("xy"), 4), 4); x61_amrev = r(r(amx, 3) + REV * x61_rev, 3)
assert r(pension(x61_amu)) == r(pension(DEP4.am("u"))) and r(pension(x61_amrev)) == r(pension(DEP4.am("x") + REV * DEP4.a("x|y")))
guardar("x61-au", x61_au, 4); guardar("x61-amu", x61_amu, 3); guardar("x61-arev", x61_rev, 4); guardar("x61-amrev", x61_amrev, 3)
guardar("x61-sube-ult", r(pension(DEP4.am("u"))) - r(B_ULT), 0); guardar("x61-sube-rev", r(pension(DEP4.am("x") + REV * DEP4.a("x|y"))) - r(B_REV), 0)
guardar("eta-axy-3", DEP.a("xy"), 3); guardar("eta-au-3", DEP.a("u"), 3)       # como las muestra la hoja de Excel
guardar("x41-q-ella", 100 * (1 - M.tpx(JUB - 36, 36)), 1); guardar("x41-q-el", 100 * (1 - H.tpx(JUB - 45, 45)), 1)     # fallecen antes de jubilarse
guardar("x51-mismo", 100 * Pareja(H, 40, H, 38, I).primero("x"), 1)            # el mismo orden entre dos hombres de 40 y 38 años
assert all(H.q(x) > M.q(x) for x in range(15, 105)) and 1.9 < H.q(40) / M.q(40) < 2.1
guardar("x62-parte", 100 * REV * rev_i / r(V_REV, 3), 0)                       # parte de la reversión en el valor de la pensión

if __name__ == "__main__":
    N.escribir()
    print(f"{len(N.V)} números escritos en numeros/cap08.tex")

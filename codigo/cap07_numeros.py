"""Calcula todos los números que imprime el capítulo 7 y los guarda como \\valor{clave}."""
import numpy as np

from cap02_numeros import GRUPO
from cap06_numeros import C, C7, DIF, G0, GANA, G_M, G_T, G_V, H, I, M, MIXTO, MORT, P7, PLAZO, P_M, P_T, P_V, TEMP, V7, VH, VIDA, VIDA20, VM, X, n7, q7, viv7
from comun import Numeros, filas
from primas import Gastos, Poliza, mixto, prueba_beneficio, temporal, valor_presente, vida_entera
from seguros import Valores

N = Numeros("cap07")
guardar = N.guardar
v, d = 1 / (1 + I), I / (1 + I)
T0 = 10                                               # años transcurridos en el caso
XT = X + T0                                           # edad actual del asegurado

# ------------------------------------------------------------------ reservas de las pólizas del caso
V_T, V_V, V_M, V_20 = TEMP.reservas(), VIDA.reservas(), MIXTO.reservas(), VIDA20.reservas()
VG_T, VG_V, VG_M = TEMP.reservas(g=G0, G=G_T), VIDA.reservas(g=G0, G=G_V), MIXTO.reservas(g=G0, G=G_M)
for nombre, V_ in (("temporal", V_T), ("vida", V_V), ("mixto", V_M), ("vida20", V_20)):
    assert abs(V_[0]) < 1e-7, nombre                                          # con la prima pura, la reserva al emitir es cero
for nombre, V_ in (("temporal", VG_T), ("vida", VG_V), ("mixto", VG_M)):
    assert abs(V_[0]) < 1e-7, nombre

# el caso: diez años después
guardar("caso-pagado-t", T0 * G_T, 0); guardar("caso-pagado-m", T0 * G_M, 0); guardar("caso-G-m", G_M, 0)
guardar("v10-t", V_T[T0], 0); guardar("v10-t2", V_T[T0], 2); guardar("v10-m", V_M[T0], 0); guardar("v10-v", V_V[T0], 0); guardar("v10-v2", V_V[T0], 2); guardar("v10-20", V_20[T0], 0)
guardar("P-t", P_T, 2); guardar("P-v", P_V, 2); guardar("P-m", P_M, 2); guardar("P-20", VIDA20.pura(), 2)

# 7.1 método prospectivo: prestaciones futuras menos primas futuras
A1, a1 = VH.A(XT, PLAZO - T0), VH.a(XT, PLAZO - T0)
guardar("e1-A", A1, 5); guardar("e1-a", a1, 4); guardar("e1-prest", C * A1, 0); guardar("e1-primas", P_T * a1, 0)
assert abs(C * A1 - P_T * a1 - V_T[T0]) < 1e-8
MARCAS = (1, 2, 5, 10, 15, 19, 20)
filas("cap07_reservas", [[(t, 0), (V_T[t], 0), (V_V[t], 0), (V_20[t], 0), (V_M[t], 0)] for t in MARCAS])
guardar("vt-max", V_T.max(), 0); guardar("vt-max-anio", int(V_T.argmax()), 0); guardar("vt-19", V_T[19], 0); guardar("vm-1", V_M[1], 0); guardar("vt-1", V_T[1], 0)
guardar("vv-20", V_V[20], 0); guardar("v20-20", V_20[20], 0); guardar("vv-65", V_V[65 - X], 0); guardar("vv-mitad-edad", X + int(np.argmax(V_V >= C / 2)), 0)
# otras formas de la reserva de una vida entera o de un mixto con primas durante todo el plazo
a40, a50, A40, A50 = VH.a(X), VH.a(XT), VH.A(X), VH.A(XT)
guardar("a40", a40, 4); guardar("a50", a50, 4); guardar("A40", A40, 5); guardar("A50", A50, 5); guardar("v10-v-u", 1 - a50 / a40, 4)
P40, P50 = A40 / a40, A50 / a50
guardar("Px40", P40, 5); guardar("Px50", P50, 5); guardar("Px50-C", C * P50, 2); guardar("Px-dif", C * (P50 - P40), 2)
for forma in (1 - a50 / a40, (A50 - A40) / (1 - A40), (P50 - P40) * a50, (P50 - P40) / (P50 + d)):
    assert abs(C * forma - V_V[T0]) < 1e-7
assert abs(C * (1 - VH.a(XT, PLAZO - T0) / VH.a(X, PLAZO)) - V_M[T0]) < 1e-7
guardar("am40", VH.a(X, PLAZO), 4); guardar("v10-m-u", 1 - a1 / VH.a(X, PLAZO), 4)

# 7.2 método retrospectivo: lo cobrado menos lo pagado, con intereses, por cada póliza que sigue en vigor
A2, a2, E2 = VH.A(X, T0), VH.a(X, T0), VH.E(T0, X)
guardar("e2-A", A2, 6); guardar("e2-a", a2, 4); guardar("e2-E", E2, 5); guardar("e2-cobrado", P_T * a2, 0); guardar("e2-pagado", C * A2, 0); guardar("e2-queda", P_T * a2 - C * A2, 0)
assert abs((P_T * a2 - C * A2) / E2 - V_T[T0]) < 1e-8
NPOL = 1_000                                          # pólizas del ejemplo del fondo
vivos = NPOL * TEMP.vivo
fondo, ren, FONDO = 0.0, [], [0.0]
for k in range(PLAZO):
    primas = vivos[k] * P_T; inte = (fondo + primas) * I; sin = (vivos[k] - vivos[k + 1]) * C
    fondo = fondo + primas + inte - sin; FONDO.append(fondo)
    assert abs(fondo / vivos[k + 1] - V_T[k + 1]) < 1e-6                     # el fondo por póliza en vigor es la reserva
    if k + 1 in (1, 2, 3, 10, 13, 20):
        ren.append([(k + 1, 0), (vivos[k], 1), (primas / 1e3, 1), (inte / 1e3, 1), (sin / 1e3, 1), (abs(fondo) / 1e3, 1), (vivos[k + 1], 1), (abs(fondo / vivos[k + 1]), 0)])
filas("cap07_fondo", ren)
FONDO = np.array(FONDO)
guardar("fondo-1", FONDO[1] / 1e3, 1); guardar("fondo-max", FONDO.max() / 1e6, 2); guardar("fondo-max-anio", int(FONDO.argmax()), 0); guardar("fondo-vivos1", vivos[1], 1)
guardar("fondo-primas1", vivos[0] * P_T / 1e3, 1); guardar("fondo-int1", vivos[0] * P_T * I / 1e3, 1); guardar("fondo-sin1", (vivos[0] - vivos[1]) * C / 1e3, 1)
guardar("fondo-fallecimientos", NPOL - vivos[PLAZO], 0); guardar("fondo-pagado", (NPOL - vivos[PLAZO]) * C / 1e6, 2)

# 7.3 la recursión, el capital en riesgo y las dos partes de la prima
q50 = TEMP.q[T0]
guardar("q50", q50, 5); guardar("q50-8", q50, 8); guardar("p50", 1 - q50, 5); guardar("e3-fondo", (V_T[T0] + P_T) * (1 + I), 2); guardar("e3-sin", C * q50, 2); guardar("e3-V11", V_T[T0 + 1], 2); guardar("v11-t", V_T[T0 + 1], 0)
assert abs(((V_T[T0] + P_T) * (1 + I) - C * q50) / (1 - q50) - V_T[T0 + 1]) < 1e-8


def partes(pol, V_, P):
    """Prima de ahorro, prima de riesgo y capital en riesgo de cada año."""
    ahorro = v * V_[1:] - V_[:-1]; riesgo = v * pol.q * (pol.b - V_[1:])
    assert np.allclose(ahorro + riesgo, P)
    return ahorro, riesgo, pol.b - V_[1:]


AH_T, RI_T, CR_T = partes(TEMP, V_T, P_T); AH_M, RI_M, CR_M = partes(MIXTO, V_M, P_M); AH_V, RI_V, CR_V = partes(VIDA, V_V, P_V)
filas("cap07_ahorro", [[(k, 0), (V_T[k - 1], 0), (AH_T[k - 1], 0), (RI_T[k - 1], 0), (CR_T[k - 1], 0), (V_M[k - 1], 0), (AH_M[k - 1], 0), (RI_M[k - 1], 0), (CR_M[k - 1], 0)] for k in (1, 5, 10, 15, 20)])
guardar("ah-t-1", AH_T[0], 0); guardar("ri-t-1", RI_T[0], 0); guardar("ah-m-1", AH_M[0], 0); guardar("ri-m-1", RI_M[0], 0); guardar("ri-m-pct", 100 * RI_M[0] / P_M, 0)
guardar("ah-t-neg", int(np.argmax(AH_T < 0)) + 1, 0); guardar("ah-t-20", -AH_T[19], 0); guardar("ri-t-20", RI_T[19], 0); guardar("cr-m-10", CR_M[9], 0); guardar("cr-t-10", CR_T[9], 0)
guardar("ri-m-max", RI_M.max(), 0); guardar("ri-m-max-anio", int(RI_M.argmax()) + 1, 0)
# reserva en una fecha intermedia: interpolación entre el principio y el final del año
guardar("e3-inicio", V_T[T0] + P_T, 2); guardar("e3-media", 0.5 * (V_T[T0] + P_T) + 0.5 * V_T[T0 + 1], 0)

# 7.4 reservas con gastos
e1 = G0.inicial + G0.anual + (G0.inicial_pct + G0.anual_pct) * G_T            # gastos al emitir, con la comisión del primer año
e2 = G0.anual + G0.anual_pct * G_T                                            # gastos de cada año siguiente
q40 = TEMP.q[0]
guardar("G-t", G_T, 2); guardar("G-m", G_M, 2); guardar("e4-gastos1", e1, 2); guardar("e4-gastos", e2, 2); guardar("q40", q40, 5); guardar("p40", 1 - q40, 5); guardar("e4-cap", C + G0.liquidacion, 0)
guardar("vg-t-1", VG_T[1], 0); guardar("vg-t-1-abs", -VG_T[1], 0); guardar("vg-t-2", VG_T[2], 0); guardar("vg-m-1", VG_M[1], 0); guardar("vg-t-10", VG_T[T0], 0); guardar("vg-t-10-2", VG_T[T0], 2)
guardar("vg-t-11", VG_T[T0 + 1], 0); guardar("vg-t-11-2", VG_T[T0 + 1], 2); guardar("vg-m-10", VG_M[T0], 0); guardar("vg-v-1", VG_V[1], 0)
assert abs(((G_T - e1) * (1 + I) - q40 * (C + G0.liquidacion)) / (1 - q40) - VG_T[1]) < 1e-8
filas("cap07_bruta", [[(t, 0), (V_T[t], 0), (VG_T[t], 0), (V_T[t] - VG_T[t], 0), (V_M[t], 0), (VG_M[t], 0), (V_M[t] - VG_M[t], 0)] for t in (1, 2, 5, 10, 15, 19)])
INI = G0.inicial + G0.inicial_pct * G_T               # gastos del primer año que no se repiten
ALFA = INI / TEMP.renta()
guardar("ini", INI, 2); guardar("ini-0", INI, 0); guardar("alfa", ALFA, 2); guardar("dif-1", V_T[1] - VG_T[1], 0); guardar("dif-10", V_T[T0] - VG_T[T0], 0); guardar("dif-m-1", V_M[1] - VG_M[1], 0)
guardar("ini-m", G0.inicial + G0.inicial_pct * G_M, 0)
for t in range(1, PLAZO):                              # la diferencia es el gasto inicial aún no recuperado, menos la reserva para liquidaciones
    assert abs(VG_T[t] - (V_T[t] * (1 + G0.liquidacion / C) - ALFA * VH.a(X + t, PLAZO - t))) < 1e-7
guardar("vg-neg-hasta", int(np.argmax(VG_T[1:] > 0)), 0)

# 7.5 el resultado de un año y sus fuentes: cartera de 1,000 temporales en su año 11
NF, FALLECIMIENTOS, I_REAL, MANT_REAL = 1_000, 3, 0.052, 34.0


def fuentes(pol, VG, G, k, n_pol, fallecimientos, i_real, mant_real):
    """Resultado del año k+1 de una cartera (k > 0), separado en interés, mortalidad y gastos."""
    e = G0.anual + G0.anual_pct * G
    base = VG[k] + G - e; riesgo = C + G0.liquidacion - VG[k + 1]
    interes = n_pol * (i_real - I) * base
    mortalidad = (n_pol * pol.q[k] - fallecimientos) * riesgo
    gastos = n_pol * (G0.anual - mant_real) * (1 + i_real)
    directo = n_pol * (VG[k] + G - mant_real - G0.anual_pct * G) * (1 + i_real) - fallecimientos * (C + G0.liquidacion) - (n_pol - fallecimientos) * VG[k + 1]
    assert abs(interes + mortalidad + gastos - directo) < 1e-6
    return {"base": base, "riesgo": riesgo, "esperados": n_pol * pol.q[k], "interes": interes, "mortalidad": mortalidad, "gastos": gastos, "total": directo}


F = fuentes(TEMP, VG_T, G_T, T0, NF, FALLECIMIENTOS, I_REAL, MANT_REAL)
guardar("f-base", F["base"], 2); guardar("f-riesgo", F["riesgo"], 0); guardar("f-esp", F["esperados"], 3); guardar("f-esp1", F["esperados"], 1); guardar("f-int", F["interes"] / 1e3, 1)
guardar("f-mort", F["mortalidad"] / 1e3, 1); guardar("f-gas", F["gastos"] / 1e3, 1); guardar("f-gas-abs", -F["gastos"] / 1e3, 1); guardar("f-total", F["total"] / 1e3, 1)
guardar("f-primas", NF * G_T / 1e3, 0); guardar("f-riesgo-mil", F["riesgo"] / 1e3, 0)
F5 = fuentes(TEMP, VG_T, G_T, T0, NF, 5, I_REAL, MANT_REAL)
guardar("f5-mort", -F5["mortalidad"] / 1e3, 1); guardar("f5-total", -F5["total"] / 1e3, 1)
FM = fuentes(MIXTO, VG_M, G_M, T0, 1, 0.9 * MIXTO.q[T0], I + 0.01, G0.anual)   # una póliza: un punto más de interés y un 10 % menos de fallecimientos
FT = fuentes(TEMP, VG_T, G_T, T0, 1, 0.9 * TEMP.q[T0], I + 0.01, G0.anual)
guardar("f-m-int", FM["interes"], 0); guardar("f-m-mort", FM["mortalidad"], 0); guardar("f-t-int", FT["interes"], 0); guardar("f-t-mort", FT["mortalidad"], 0)

# la prueba de beneficio del capítulo 6, ahora con reservas
PB0 = prueba_beneficio(TEMP, G_T, G0, MORT, GANA)
PB1 = prueba_beneficio(TEMP, G_T, G0, MORT, GANA, V_T)
PB2 = prueba_beneficio(TEMP, G_T, G0, MORT, GANA, VG_T)
vp = [valor_presente(p["firma"], GANA) for p in (PB0, PB1, PB2)]
assert max(vp) - min(vp) < 1e-8                                                # la reserva no cambia el valor si gana lo mismo que la tasa de descuento
filas("cap07_beneficio", [[(k, 0), (PB0["firma"][k - 1], 0), (PB1["firma"][k - 1], 0), (PB2["firma"][k - 1], 0)] for k in (1, 2, 5, 10, 15, 20)])
guardar("pb-vp", vp[0], 0); guardar("pb-sin-1", -PB0["firma"][0], 0); guardar("pb-pura-1", -PB1["firma"][0], 0); guardar("pb-bruta-1", PB2["firma"][0], 0); guardar("pb-bruta-20", PB2["firma"][19], 0)
guardar("pb-pura-2", PB1["firma"][1], 0); guardar("pb-pura-20", PB1["firma"][19], 0); guardar("pb-sin-20", -PB0["firma"][19], 0)
TASA_ACC = 0.10                                        # rendimiento que piden los accionistas (hipotético)
guardar("pb-vp10-sin", valor_presente(PB0["firma"], TASA_ACC), 0); guardar("pb-vp10-pura", valor_presente(PB1["firma"], TASA_ACC), 0); guardar("pb-vp10-bruta", valor_presente(PB2["firma"], TASA_ACC), 0)
guardar("pb-reserva1", (1 - MORT * q40) * V_T[1], 0); guardar("pb-sin-cambia", int(np.argmax(PB0["firma"][1:] < 0)) + 1, 0)   # último año con resultado positivo, sin reservas
for k in range(PLAZO):                                 # con la reserva de prima bruta, el resultado de cada año es la suma de sus fuentes
    base_k = VG_T[k] + G_T - (e1 if k == 0 else e2)
    assert abs((GANA - I) * base_k + (1 - MORT) * TEMP.q[k] * (C + G0.liquidacion - VG_T[k + 1]) - PB2["flujo"][k]) < 1e-7
guardar("pb-int-11", (GANA - I) * F["base"], 2); guardar("pb-mort-11", (1 - MORT) * q50 * F["riesgo"], 2); guardar("pb-flujo-11", PB2["flujo"][T0], 2)

# 7.6 dejar de pagar: rescate, seguro saldado y seguro prorrogado (mixto del caso, a los diez años)
RESCATE = 0.95                                         # parte de la reserva que paga la póliza (hipotético)
Am, Em = VH.mixto(XT, PLAZO - T0), VH.E(PLAZO - T0, XT)
guardar("s-rescate", RESCATE * V_M[T0], 0); guardar("s-A", Am, 5); guardar("s-saldado", V_M[T0] / Am, 0); guardar("s-temp", C * A1, 0); guardar("s-resto", V_M[T0] - C * A1, 0)
guardar("s-E", Em, 5); guardar("s-dif", (V_M[T0] - C * A1) / Em, 0); guardar("s-penal", (1 - RESCATE) * V_M[T0], 0)
costo = [C * VH.A(XT, s) for s in range(1, PLAZO - T0 + 1)]                   # costo de seguir asegurado s años más
anios = max(s for s in range(1, PLAZO - T0 + 1) if costo[s - 1] <= V_T[T0])
guardar("s-t-anios", anios, 0); guardar("s-t-costo", costo[anios - 1], 0); guardar("s-t-costo1", costo[anios], 0); guardar("s-t-saldado", V_T[T0] / A1, 0)
guardar("s-v-saldado", V_V[T0] / A50, 0)

# ------------------------------------------------------------------ problemas resueltos
# r1: vida entera pagada en 20 años: antes y después de terminar los pagos, y la reserva para gastos de mantenimiento
P20 = VIDA20.pura()
a65, A65 = VH.a(65), VH.A(65)
guardar("r1-P", P20, 2); guardar("r1-prest10", C * A50, 0); guardar("r1-primas10", P20 * a1, 0); guardar("r1-V10", V_20[T0], 0); guardar("r1-V25", V_20[25], 0); guardar("r1-A65", A65, 5); guardar("r1-a65", a65, 4)
assert abs(C * A50 - P20 * a1 - V_20[T0]) < 1e-7 and abs(C * A65 - V_20[25]) < 1e-7
guardar("r1-mas", V_20[T0] - V_V[T0], 0); guardar("r1-V25-vida", V_V[25], 0); guardar("r1-V10-2", V_20[T0], 2); guardar("r1-V25-2", V_20[25], 2)
MANT = G0.anual
rec20 = MANT * a40 / VH.a(X, PLAZO)                   # recargo anual que paga el mantenimiento de toda la vida en 20 primas
guardar("r1-rec", rec20, 2); guardar("r1-gas10", MANT * a50 - rec20 * a1, 0); guardar("r1-gas25", MANT * a65, 0); guardar("r1-rec-mas", rec20 - MANT, 2)
Vg20 = VIDA20.reservas(P20 + rec20, Gastos(0, 0, 0, MANT, 0))
assert abs(Vg20[T0] - V_20[T0] - (MANT * a50 - rec20 * a1)) < 1e-7 and abs(Vg20[25] - V_20[25] - MANT * a65) < 1e-7 and abs(Vg20[0]) < 1e-7

# r2: dos reservas dan una tercera (problema 6.3 de la edición de 2007; ya no está en el libro)
va, vb = 0.1, 0.2
guardar("r2-razon", (1 - va) * (1 - vb), 2); guardar("r2-V", 1 - (1 - va) * (1 - vb), 2)
assert abs((1 - V_V[T0] / C) * (1 - vida_entera(H, XT, I, C).reservas()[10] / C) - (1 - V_V[20] / C)) < 1e-9
guardar("r2-caso-10", V_V[T0] / C, 4); guardar("r2-caso-50", vida_entera(H, XT, I, 1).reservas()[10], 4); guardar("r2-caso-20", V_V[20] / C, 4)

# r3: una probabilidad escondida en dos reservas (problemas 6.5 y 6.7 de la edición de 2007; ya no está en el libro)
Va, Vb = 0.585, 0.600
p38 = (1 - Va * (1 + I)) / (1 - Vb)
guardar("r3-acum", Va * (1 + I), 4); guardar("r3-p", p38, 3); guardar("r3-q", 1 - p38, 3)
assert abs(v * ((1 - p38) + p38 * Vb) - Va) < 1e-12

# r4: la reserva de una pensión comprada a plazos (problema R6.3: mujer de 45 años, $500 al mes desde los 65)
x4, n4, PENS = 45, 20, 6_000
P4 = PENS * VM.af(x4, None, n4) / VM.af(x4, n4)       # prima de un año, pagada en doce cuotas
guardar("r4-P", P4, 2); guardar("r4-mes", P4 / 12, 2)


def reserva4(t):
    return PENS * VM.af(x4 + t, None, n4 - t) - P4 * VM.af(x4 + t, n4 - t) if t < n4 else PENS * VM.af(x4 + t)


assert abs(reserva4(0)) < 1e-7
filas("cap07_pension", [[(t, 0), (x4 + t, 0), (reserva4(t), 0), (100 * M.tpx(t, x4), 1)] for t in (5, 10, 15, 20, 25, 30, 40)])
ahorro4 = P4 / 12 * sum((1 + I) ** ((12 * n4 - j) / 12) for j in range(12 * n4))    # las mismas cuotas en una cuenta al 4 %, sin mortalidad
guardar("r4-V10", reserva4(10), 0); guardar("r4-V20", reserva4(20), 0); guardar("r4-V30", reserva4(30), 0); guardar("r4-ahorro", ahorro4, 0); guardar("r4-herencia", round(reserva4(20)) - round(ahorro4), 0)   # con las cifras impresas
guardar("r4-herencia-pct", 100 * (reserva4(20) / ahorro4 - 1), 0); guardar("r4-a65", VM.af(65), 3); guardar("r4-fallecen", 100 * M.tqx(n4, x4), 1)
guardar("r4-E10", VM.E(10, 55), 5); guardar("r4-a55", VM.af(55, 10), 3)
assert abs(PENS * VM.E(10, 55) * VM.af(65) - P4 * VM.af(55, 10) - reserva4(10)) < 1e-7

# r5: una reserva negativa: el seguro de crédito de la empresa del problema R6.7
filas("cap07_credito", [[(t, 0), (V7[t], 0)] for t in range(1, n7)])
for t in range(1, n7):
    guardar(f"r5-V{t}", -V7[t], 0)
guardar("r5-P", P7, 0); guardar("r5-min-anio", int(np.argmin(V7)), 0); guardar("r5-min", -V7.min(), 0)
# con primas durante cuatro años nada más, la reserva deja de ser negativa
A7 = sum(v ** (k + 1) * (viv7[k] - viv7[k + 1]) for k in range(n7))
PAGOS7 = 4
P7c = C7 * A7 / sum(v**k * viv7[k] for k in range(PAGOS7))
V7c = np.zeros(n7 + 1)
for k in range(n7 - 1, -1, -1):
    V7c[k] = v * (q7[k] * C7 + (1 - q7[k]) * V7c[k + 1]) - (P7c if k < PAGOS7 else 0.0)
assert abs(V7c[0]) < 1e-7
assert V7c[1:n7].min() > 0
guardar("r5-Pc", P7c, 0); guardar("r5-Vc1", V7c[1], 0); guardar("r5-Vc4", V7c[4], 0); guardar("r5-pagos", PAGOS7, 0)

# r6: el resultado de una cartera de mixtos en su año 11
N6, M6, I6 = 500, 1, 0.034
F6 = fuentes(MIXTO, VG_M, G_M, T0, N6, M6, I6, G0.anual)
guardar("r6-base", F6["base"], 2); guardar("r6-riesgo", F6["riesgo"], 0); guardar("r6-esp", F6["esperados"], 3); guardar("r6-int", -F6["interes"] / 1e3, 1); guardar("r6-mort", F6["mortalidad"] / 1e3, 1)
guardar("r6-total", -F6["total"] / 1e3, 1); guardar("r6-V10", VG_M[T0], 2); guardar("r6-V11", VG_M[T0 + 1], 2); guardar("r6-e", G0.anual + G0.anual_pct * G_M, 2)
guardar("r6-activos", N6 * F6["base"] / 1e6, 1); guardar("r6-punto", N6 * 0.01 * F6["base"] / 1e3, 0); guardar("r6-fallecimiento", F6["riesgo"] / 1e3, 0)

# r7: bajar la tasa técnica del 4 % al 3 % con las primas ya pactadas
I7 = 0.03
W3 = Valores(H, I7)
nuevas = {"t": C * W3.A(XT, PLAZO - T0) - P_T * W3.a(XT, PLAZO - T0), "v": C * W3.A(XT) - P_V * W3.a(XT), "m": C * W3.mixto(XT, PLAZO - T0) - P_M * W3.a(XT, PLAZO - T0)}
ren = []
for nombre, clave, vieja in (("Temporal", "t", V_T[T0]), ("Vida entera", "v", V_V[T0]), ("Mixto", "m", V_M[T0])):
    nueva = nuevas[clave]
    ren.append([nombre, (vieja, 0), (nueva, 0), (nueva - vieja, 0), rf"{100 * (nueva / vieja - 1):.0f}\,\%"])
    guardar(f"r7-{clave}", nueva, 0); guardar(f"r7-{clave}-mas", nueva - vieja, 0); guardar(f"r7-{clave}-pct", 100 * (nueva / vieja - 1), 0)
filas("cap07_tasa", ren)
guardar("r7-a3", W3.a(XT), 4); guardar("r7-A3", W3.A(XT), 6); guardar("r7-prest3", C * W3.A(XT), 0); guardar("r7-primas3", P_V * W3.a(XT), 0)

# r8: el fondo de pensiones de la empresa, cinco años después (problema R6.6)
PENSION, T8, I8 = 4_800, 5, 0.06
ren, tot8, esp8, sin8, fondo6, vivas8, n8, fondo_sin = [], 0.0, 0.0, 0.0, 0.0, 0.0, 0, 0.0
for x, _, m in GRUPO:
    n_ = 65 - x
    ap = PENSION * VM.af(x, None, n_) / VM.a(x, n_)                            # aporte anual por trabajadora
    V5 = PENSION * VM.af(x + T8, None, n_ - T8) - ap * VM.a(x + T8, n_ - T8)   # reserva por cada una que sigue viva
    p5 = M.tpx(T8, x)
    retro = ap * VM.a(x, T8) / VM.E(T8, x)                                     # los aportes con intereses, por cada una que sigue viva
    assert abs(retro - V5) < 1e-6
    ren.append([(x + T8, 0), (m, 0), (m * p5, 1), (ap, 0), (V5, 0), (m * p5 * V5 / 1e3, 1)])
    esp8 += m * p5 * V5; sin8 += m * V5; vivas8 += m * p5; n8 += m
    fondo6 += m * ap * sum(M.tpx(k, x) * (1 + I8) ** (T8 - k) for k in range(T8))
    fondo_sin += m * ap * sum((1 + I) ** (T8 - k) for k in range(T8))             # si ninguna hubiera fallecido y el fondo ganara el 4 %
filas("cap07_empresa", ren)
guardar("r8-reserva", esp8 / 1e3, 1); guardar("r8-vivas", vivas8, 1); guardar("r8-fallecimientos", n8 - vivas8, 1); guardar("r8-sin", sin8 / 1e3, 1); guardar("r8-sin-mas", (sin8 - esp8) / 1e3, 1)
guardar("r8-fondo-sin", fondo_sin / 1e3, 1); guardar("r8-falta-sin", (sin8 - fondo_sin) / 1e3, 1); guardar("r8-n", n8, 0)
guardar("r8-fondo6", fondo6 / 1e3, 1); guardar("r8-V61", ren[-1][4][0], 0)
guardar("r8-sobra", round(fondo6 / 1e3, 1) - round(esp8 / 1e3, 1), 1)                    # con las cifras impresas

# ------------------------------------------------------------------ ejercicios propuestos
# 7.1 método prospectivo
p1 = mixto(M, 45, 15, I, 30_000); V1 = p1.reservas()
guardar("p1-a45", VM.a(45, 15), 4); guardar("p1-a50", VM.a(50, 10), 4); guardar("p1-A50", VM.mixto(50, 10), 5); guardar("p1-P", p1.pura(), 2); guardar("p1-V", V1[5], 0)
assert abs(30_000 * (1 - VM.a(50, 10) / VM.a(45, 15)) - V1[5]) < 1e-7 and abs(30_000 * VM.mixto(50, 10) - p1.pura() * VM.a(50, 10) - V1[5]) < 1e-7
C2 = 50_000
guardar("p2-P", C2 * (1 / a40 - d), 2); guardar("p2-V", C2 * (1 - a65 / a40), 0); guardar("p2-pct", 100 * (1 - a65 / a40), 1)
assert abs(vida_entera(H, X, I, C2).reservas()[25] - C2 * (1 - a65 / a40)) < 1e-7
P_D = DIF.pura(); V_D = DIF.reservas()
s10 = ((1 + I) ** T0 - 1) / d                         # diez pagos anticipados de $1 con sus intereses
guardar("p3-P", P_D, 2); guardar("p3-V", V_D[T0], 0); guardar("p3-s", s10, 4); guardar("p3-banco", P_D * s10, 0); guardar("p3-mas", round(V_D[T0]) - round(P_D * s10), 0); guardar("p3-V2", round(V_M[T0], 2) - round(V_T[T0], 2), 2); guardar("v10-m2", V_M[T0], 2)
assert abs(C * Em - P_D * a1 - V_D[T0]) < 1e-7 and abs(V_M[T0] - V_T[T0] - V_D[T0]) < 1e-7

# 7.2 método retrospectivo
A5, a5, E5 = VH.A(X, 5), VH.a(X, 5), VH.E(5, X)
guardar("p4-A", A5, 5); guardar("p4-a", a5, 4); guardar("p4-E", E5, 5); guardar("p4-V", V_T[5], 0)
assert abs((P_T * a5 - C * A5) / E5 - V_T[5]) < 1e-7
N5, C5, x5 = 2_000, 20_000, 30
p5 = vida_entera(M, x5, I, C5); P5 = p5.pura(); V5 = p5.reservas(); q30, q31 = M.q(30), M.q(31)
f1 = N5 * P5 * (1 + I) - N5 * q30 * C5; vivas1 = N5 * (1 - q30)
f2 = (f1 + vivas1 * P5) * (1 + I) - vivas1 * q31 * C5; vivas2 = vivas1 * (1 - q31)
guardar("p5-P", P5, 2); guardar("p5-q30", q30, 6); guardar("p5-q31", q31, 6); guardar("p5-f1", f1 / 1e3, 1); guardar("p5-V1", V5[1], 2); guardar("p5-f2", f2 / 1e3, 1); guardar("p5-V2", V5[2], 2)
guardar("p5-vivas1", vivas1, 1); guardar("p5-vivas2", vivas2, 1)
assert abs(f1 / vivas1 - V5[1]) < 1e-7 and abs(f2 / vivas2 - V5[2]) < 1e-7
# las filas del cuadro que pide el ejercicio, con los datos del enunciado
P5r, q30r, q31r = round(P5, 2), round(q30, 6), round(q31, 6)
n1r = N5 * (1 - q30r); g1r = N5 * P5r * (1 + I) - N5 * q30r * C5
guardar("p5-primas1", N5 * P5r / 1e3, 1); guardar("p5-int1", N5 * P5r * I / 1e3, 1); guardar("p5-sin1", N5 * q30r * C5 / 1e3, 1)
guardar("p5-primas2", n1r * P5r / 1e3, 1); guardar("p5-int2", (g1r + n1r * P5r) * I / 1e3, 1); guardar("p5-sin2", n1r * q31r * C5 / 1e3, 1)
REC6 = 0.10
retro6 = ((1 + REC6) * P_T * a2 - C * A2) / E2; prosp6 = C * A1 - (1 + REC6) * P_T * a1
guardar("p6-retro", retro6, 0); guardar("p6-prosp", prosp6, 0); guardar("p6-dif", retro6 - prosp6, 0); guardar("p6-P", (1 + REC6) * P_T, 2)
guardar("p6-ya", round(retro6) - round(V_T[T0]), 0); guardar("p6-futuro", round(V_T[T0]) - round(prosp6), 0)    # recargos ya cobrados y recargos por cobrar
assert abs(retro6 - prosp6 - REC6 * P_T * TEMP.renta() / E2) < 1e-7

# 7.3 recursión
guardar("p7-V11", V_V[T0 + 1], 0); guardar("p7-riesgo", RI_V[T0], 2); guardar("p7-ahorro", AH_V[T0], 2); guardar("p7-cr", CR_V[T0], 0)
C8, q8 = 10_000, (0.010, 0.012)
P8 = C8 * (v * q8[0] + v**2 * (1 - q8[0]) * q8[1]) / (1 + v * (1 - q8[0]))
V8 = (P8 * (1 + I) - q8[0] * C8) / (1 - q8[0])
guardar("p8-P", P8, 2); guardar("p8-V1", V8, 2); guardar("p8-nat2", v * q8[1] * C8, 2); guardar("p8-num", q8[0] * C8 + (1 - q8[0]) * round(v * q8[1] * C8, 2), 2); guardar("p8-den", 1 + I + 1 - q8[0], 2)
assert abs((V8 + P8) * (1 + I) - q8[1] * C8) < 1e-9 and abs(v * q8[1] * C8 - P8 - V8) < 1e-9
guardar("p9-V11", V_M[T0 + 1], 0); guardar("p9-error", 0.5 * P_M, 0); guardar("p9-media", 0.5 * (round(V_M[T0]) + round(P_M, 2)) + 0.5 * round(V_M[T0 + 1]), 0)   # con los datos del enunciado
hatt = np.sqrt((v ** (2 * np.arange(1, PLAZO + 1)) * TEMP.vivo[:-1] * (1 - TEMP.q) * TEMP.q * (C - V_T[1:]) ** 2).sum())
assert abs(hatt - TEMP.momentos(P_T)[1]) < 1e-6
guardar("p10-de", hatt, 0)
term10 = v ** (2 * np.arange(1, PLAZO + 1)) * TEMP.vivo[:-1] * (1 - TEMP.q) * TEMP.q * (C - V_T[1:]) ** 2             # lo que aporta cada año a la varianza
guardar("p10-max-pct", 100 * term10.max() / term10.sum(), 1); guardar("p10-min-pct", 100 * term10.min() / term10.sum(), 1)
guardar("p10-max-anio", int(term10.argmax()) + 1, 0); guardar("p10-min-anio", int(term10.argmin()) + 1, 0)

# 7.4 reservas con gastos
e1m = G0.inicial + G0.anual + (G0.inicial_pct + G0.anual_pct) * G_M
guardar("p11-gastos", e1m, 2); guardar("p11-V", VG_M[1], 0); guardar("p11-dif", V_M[1] - VG_M[1], 0)
assert abs(((G_M - e1m) * (1 + I) - q40 * (C + G0.liquidacion)) / (1 - q40) - VG_M[1]) < 1e-7
guardar("p12-V", VG_T[T0], 2); guardar("p12-factor", 1 + G0.liquidacion / C, 4)
guardar("p12-c", round(1 + G0.liquidacion / C, 4) * round(V_T[T0], 2) - round(ALFA, 2) * round(a1, 4), 2)   # con los datos del enunciado
G13 = Gastos(inicial_pct=0.75); G_13 = TEMP.bruta(G13); VG13 = TEMP.reservas(g=G13, G=G_13)
guardar("p13-G", G_13, 2); guardar("p13-V1", -VG13[1], 0); guardar("p13-anio", int(np.argmax(VG13[1:] > 0)) + 1, 0); guardar("p13-ini", G13.inicial + G13.inicial_pct * G_13, 0); guardar("p13-V2", -VG13[2], 0); guardar("p13-V3", VG13[3], 0)

# 7.5 resultado por fuentes
V14, G14, e14, q14, C14, i14, q14r = 5_000, 1_200, 80, 0.004, 50_000, 0.055, 0.003
V14f = ((V14 + G14 - e14) * (1 + I) - q14 * C14) / (1 - q14)
int14 = (i14 - I) * (V14 + G14 - e14); mor14 = (q14 - q14r) * (C14 - V14f)
assert abs((V14 + G14 - e14) * (1 + i14) - q14r * C14 - (1 - q14r) * V14f - int14 - mor14) < 1e-9
guardar("p14-V", V14f, 2); guardar("p14-int", int14, 2); guardar("p14-mort", mor14, 2); guardar("p14-total", int14 + mor14, 2)
F15 = fuentes(TEMP, VG_T, G_T, T0, NF, 5, 0.035, G0.anual)
guardar("p15-int", -F15["interes"] / 1e3, 1); guardar("p15-mort", -F15["mortalidad"] / 1e3, 1); guardar("p15-total", -F15["total"] / 1e3, 1); guardar("p15-pct", 100 * F15["mortalidad"] / F15["total"], 0); guardar("p15-mas", 5 - F15["esperados"], 1)

# 7.6 dejar de pagar
guardar("p17-rescate", 0.90 * V_V[T0], 0)
costo18 = [C * VH.A(55, s) for s in range(1, 6)]
guardar("p18-V", V_T[15], 0); guardar("p18-V2", V_T[15], 2); guardar("p18-anios", max(s for s in range(1, 6) if costo18[s - 1] <= V_T[15]), 0); guardar("p18-c2", costo18[1], 0); guardar("p18-c3", costo18[2], 0); guardar("p18-c1", C * v * round(H.q(55), 5), 0); guardar("p18-sobra", V_T[15] - costo18[1], 0)
for j in range(3):
    guardar(f"p18-q{55 + j}", H.q(55 + j), 5)
A19, T19, E19 = VH.mixto(45, 15), VH.A(45, 15), VH.E(15, 45)
guardar("p19-V", V_M[5], 0); guardar("p19-A", A19, 5); guardar("p19-T", T19, 5); guardar("p19-E", E19, 5); guardar("p19-saldado", V_M[5] / A19, 0); guardar("p19-temp", C * T19, 0); guardar("p19-resto", round(V_M[5]) - C * round(T19, 5), 0)
guardar("p19-dif", (round(V_M[5]) - C * round(T19, 5)) / round(E19, 5), 0)                 # con los datos del enunciado

# problemas finales
b21, q21 = np.array([50_000, 40_000, 30_000, 20_000, 10_000.0]), np.array([0.004, 0.005, 0.006, 0.007, 0.008])


def decreciente(pagos):
    viv = np.concatenate([[1.0], np.cumprod(1 - q21)])
    P = sum(v ** (k + 1) * viv[k] * q21[k] * b21[k] for k in range(5)) / sum(v**k * viv[k] for k in range(pagos))
    W = np.zeros(6)
    for k in range(4, -1, -1):
        W[k] = v * (q21[k] * b21[k] + (1 - q21[k]) * W[k + 1]) - (P if k < pagos else 0.0)
    assert abs(W[0]) < 1e-9
    return P, W


P21, W21 = decreciente(5); P21c, W21c = decreciente(3)
viv21 = np.concatenate([[1.0], np.cumprod(1 - q21)])
guardar("p21-num", sum(v ** (k + 1) * viv21[k] * q21[k] * b21[k] for k in range(5)), 2); guardar("p21-den", sum(v**k * viv21[k] for k in range(5)), 4); guardar("p21-den3", sum(v**k * viv21[k] for k in range(3)), 4)
guardar("p21-P", P21, 2); guardar("p21-Pc", P21c, 2)
for t in range(1, 5):
    guardar(f"p21-V{t}", W21[t], 2); guardar(f"p21-Vc{t}", W21c[t], 2)
pm = temporal(M, X, PLAZO, I, C); Vm_ = pm.reservas()
guardar("p22-P", pm.pura(), 2); guardar("p22-V10", Vm_[T0], 0); guardar("p22-max", Vm_.max(), 0); guardar("p22-max-anio", int(Vm_.argmax()), 0)
# la empresa, diez años después: unas trabajadoras ya se han jubilado
T23 = 10
tot23, jub23 = 0.0, 0.0
for x, _, m in GRUPO:
    n_ = 65 - x
    ap = PENSION * VM.af(x, None, n_) / VM.a(x, n_)
    if T23 < n_:
        W = PENSION * VM.af(x + T23, None, n_ - T23) - ap * VM.a(x + T23, n_ - T23)
    else:
        W = PENSION * VM.af(x + T23); jub23 += m * M.tpx(T23, x) * W
    tot23 += m * M.tpx(T23, x) * W
# el enunciado da las cifras redondeadas, y la respuesta se calcula con ellas
vivas23 = round(GRUPO[-1][2] * M.tpx(T23, GRUPO[-1][0]), 1); a66 = round(VM.af(66), 3)
jub23p = round(vivas23 * PENSION * a66 / 1e6, 2); resto23 = round((tot23 - jub23) / 1e6, 2)
assert abs(jub23p - jub23 / 1e6) < 0.006
guardar("p23-vivas", vivas23, 1); guardar("p23-a66", a66, 3); guardar("p23-persona", PENSION * a66, 0); guardar("p23-jub", jub23p, 2); guardar("p23-resto", resto23, 2)
guardar("p23-total", jub23p + resto23, 2); guardar("p23-jub-pct", 100 * jub23p / (jub23p + resto23), 0)

# simulación del fondo de 1,000 temporales durante diez años
rng = np.random.default_rng(2027)
SIMS = 20_000
vivos_s = np.full(SIMS, NPOL); fondo_s = np.zeros(SIMS)
for k in range(T0):
    fallecimientos = rng.binomial(vivos_s, TEMP.q[k])
    fondo_s = (fondo_s + vivos_s * P_T) * (1 + I) - fallecimientos * C
    vivos_s = vivos_s - fallecimientos
guardar("p24-media", fondo_s.mean() / 1e6, 2); guardar("p24-de", fondo_s.std() / 1e6, 2); guardar("p24-neg", 100 * (fondo_s < 0).mean(), 1)
guardar("p24-falta", 100 * (fondo_s < vivos_s * V_T[T0]).mean(), 0); guardar("p24-esperado", NPOL * TEMP.vivo[T0] * V_T[T0] / 1e6, 2)
# desviación exacta: cada póliza aporta al fondo sus primas con intereses menos, si falleció, el capital con intereses
acum = lambda j: ((1 + I) ** j - 1) / d                # j pagos anticipados de $1 con intereses hasta el final del año j
x_fallece = np.array([P_T * acum(j) * (1 + I) ** (T0 - j) - C * (1 + I) ** (T0 - j) for j in range(1, T0 + 1)])
pr = np.append(TEMP.fallece[:T0], TEMP.vivo[T0]); xs = np.append(x_fallece, P_T * acum(T0))
media1 = (pr * xs).sum(); de1 = np.sqrt((pr * xs**2).sum() - media1**2)
assert abs(NPOL * media1 - NPOL * TEMP.vivo[T0] * V_T[T0]) < 1e-5
guardar("p24-de-exacta", np.sqrt(NPOL) * de1 / 1e6, 2)
assert abs(fondo_s.mean() - NPOL * media1) < 4 * np.sqrt(NPOL) * de1 / np.sqrt(SIMS) and abs(fondo_s.std() / (np.sqrt(NPOL) * de1) - 1) < 0.03

N.escribir()

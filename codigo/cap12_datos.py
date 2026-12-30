"""Fabrica los datos sintéticos del capítulo 12: 600 avisos de accidentes de trabajo y las respuestas de un extractor.

Todo es ficticio. Cada aviso nace de unos datos verdaderos (zona del cuerpo, cirugía, días de baja, costo) y de ellos
se redacta el texto, como lo escribiría una oficina de siniestros. Las respuestas del extractor NO salen de ningún modelo
de lenguaje: las fabrica este programa a partir de los datos verdaderos, con errores sembrados según las probabilidades
de ERRORES, para que todos los lectores obtengan las mismas cifras. Quien disponga de un modelo de lenguaje puede leer
con él la columna "texto" y validar sus respuestas con el mismo programa (lenguaje.py).

Solo usa random.random(), cuyo resultado Python garantiza igual en todas las versiones.
"""
import csv
import math
import random

from mortalidad import DATOS

SEMILLA, N_AVISOS, MUESTRA = 2027, 600, 150
CATEGORIAS = ["mano", "brazo", "espalda", "pierna", "pie", "cabeza"]

# (categoría según el manual de la aseguradora, sitio de la lesión tal como lo escribe el aviso, lesión, causas posibles,
#  probabilidad de cirugía, probabilidad de cirugía pendiente, días de baja habituales sin cirugía y con ella)
LESIONES = [
    ("mano", "mano derecha", "herida cortante", ["corte con una amoladora", "corte con un cuchillo", "corte con una lámina de metal"], 0.06, 0.04, 10, 35),
    ("mano", "dedo índice de la mano izquierda", "fractura de falange", ["atrapamiento en una prensa", "golpe con un martillo", "atrapamiento con una puerta"], 0.20, 0.10, 28, 50),
    ("mano", "muñeca derecha", "fractura", ["caída desde una escalera", "caída al resbalar en piso mojado"], 0.30, 0.14, 42, 75),
    ("mano", "muñeca izquierda", "esguince", ["caída al tropezar con un cable", "caída al resbalar en piso mojado"], 0.00, 0.03, 12, 12),
    ("brazo", "antebrazo derecho", "fractura", ["caída desde un andamio", "caída desde una escalera"], 0.40, 0.14, 45, 80),
    ("brazo", "hombro derecho", "luxación", ["caída al tropezar con un cable", "tirón al sujetar una carga"], 0.18, 0.16, 25, 70),
    ("brazo", "hombro izquierdo", "tendinitis", ["sobreesfuerzo al levantar cajas", "sobreesfuerzo al apilar bultos"], 0.04, 0.12, 14, 60),
    ("brazo", "codo izquierdo", "contusión", ["golpe contra una estantería", "golpe con una carretilla"], 0.00, 0.00, 6, 6),
    ("espalda", "zona lumbar", "lumbalgia aguda", ["sobreesfuerzo al levantar sacos", "sobreesfuerzo al mover una máquina"], 0.00, 0.03, 10, 10),
    ("espalda", "columna lumbar", "hernia discal", ["sobreesfuerzo al levantar sacos", "sobreesfuerzo al cargar un cilindro"], 0.22, 0.30, 35, 95),
    ("espalda", "cuello", "esguince cervical", ["choque del vehículo de reparto", "frenazo del autobús de la empresa"], 0.00, 0.04, 15, 15),
    ("pierna", "rodilla derecha", "rotura de menisco", ["giro brusco al bajar de un camión", "caída al resbalar en piso mojado"], 0.48, 0.24, 30, 65),
    ("pierna", "rodilla izquierda", "esguince", ["caída al tropezar con un cable", "giro brusco al bajar de un camión"], 0.03, 0.08, 16, 60),
    ("pierna", "pierna izquierda", "fractura de tibia", ["caída desde un andamio", "choque del vehículo de reparto"], 0.72, 0.10, 70, 120),
    ("pierna", "muslo derecho", "contusión", ["golpe con una carretilla", "golpe con un tablón"], 0.00, 0.00, 7, 7),
    ("pie", "tobillo derecho", "esguince", ["torcedura al bajar un escalón", "torcedura en terreno irregular"], 0.00, 0.05, 14, 14),
    ("pie", "tobillo izquierdo", "fractura", ["caída desde una escalera", "torcedura al bajar un escalón"], 0.52, 0.16, 50, 90),
    ("pie", "pie derecho", "fractura de un dedo", ["caída de una caja sobre el pie", "golpe con una carretilla"], 0.05, 0.03, 21, 45),
    ("cabeza", "cabeza", "traumatismo craneal leve", ["golpe con una viga", "caída al resbalar en piso mojado"], 0.00, 0.00, 5, 5),
    ("cabeza", "frente", "herida", ["golpe con una puerta", "golpe con una viga"], 0.00, 0.00, 4, 4),
    ("cabeza", "ojo izquierdo", "cuerpo extraño", ["golpe de una partícula al esmerilar", "salpicadura de un producto de limpieza"], 0.05, 0.03, 4, 15),
]
PESOS = [6, 4, 7, 4, 6, 5, 4, 3, 8, 6, 4, 6, 4, 5, 3, 7, 6, 4, 4, 3, 3]          # frecuencia relativa de cada lesión
OCUPACIONES = {"h": ["bodeguero", "albañil", "soldador", "chofer", "electricista", "mecánico", "operario de planta", "guardia"],
               "m": ["bodeguera", "cocinera", "enfermera", "vendedora", "operaria de planta", "auxiliar de limpieza", "empacadora", "supervisora"]}
# Oficios en los que no hay andamios, prensas ni amoladoras: la causa se cambia por otra parecida, sin sortear nada más
SERVICIOS = {"cocinera", "enfermera", "vendedora", "auxiliar de limpieza", "supervisora", "guardia", "chofer"}
OTRA_CAUSA = {"caída desde un andamio": "caída por unas escaleras", "corte con una amoladora": "corte con un vidrio roto",
              "corte con una lámina de metal": "corte con una lata", "atrapamiento en una prensa": "atrapamiento con un cajón",
              "golpe con un martillo": "golpe contra una mesa", "golpe con una viga": "golpe con una repisa", "golpe con un tablón": "golpe contra un mueble",
              "golpe de una partícula al esmerilar": "golpe de una astilla al abrir una caja", "sobreesfuerzo al cargar un cilindro": "sobreesfuerzo al cargar un bulto",
              "sobreesfuerzo al mover una máquina": "sobreesfuerzo al mover un mueble"}
ABREVIA = {"derecha": "der.", "derecho": "der.", "izquierda": "izq.", "izquierdo": "izq.", "fractura": "Fx", "herida": "Hda."}

# Articulaciones que el extractor confunde cuando la instrucción no incluye el manual de codificación: articulación -> zona errónea
CONFUSION = {"muñeca": ("brazo", 0.35), "hombro": ("espalda", 0.25), "cuello": ("cabeza", 0.30), "tobillo": ("pierna", 0.30)}
# Errores sembrados. "pendiente": contesta que hubo cirugía cuando solo se menciona como posible. "desliz": error al azar
# en cirugía o en zona del cuerpo, según la oficina que redactó. "inventa": da días de baja que el aviso no trae.
# "convierte": da el número de semanas o de meses en lugar de los días.
ERRORES = {1: {"pendiente": 0.80, "confusion": 1.0, "inventa": 0.25, "convierte": 0.06},
           2: {"pendiente": 0.08, "confusion": 0.10, "inventa": 0.03, "convierte": 0.06}}
DESLIZ = {"A": {"cirugia": 0.015, "zona": 0.010}, "B": {"cirugia": 0.050, "zona": 0.070}}
VECINAS = {"mano": ["brazo"], "brazo": ["mano", "espalda"], "espalda": ["brazo", "pierna"], "pierna": ["pie", "espalda"], "pie": ["pierna"], "cabeza": ["espalda"]}
RESPUESTAS = [("e1", 1), ("e2", 1), ("e3", 1), ("v2", 2)]       # tres ejecuciones con la primera instrucción y una con la revisada


class Azar:
    """Sorteos hechos solo con random.random(), para que el archivo sea el mismo con cualquier versión de Python."""

    def __init__(self, semilla):
        self.r = random.Random(semilla)

    def u(self):
        return self.r.random()

    def pasa(self, p):
        return self.u() < p

    def uno(self, lista, pesos=None):
        if pesos is None:
            return lista[int(self.u() * len(lista))]
        x, suma = self.u() * sum(pesos), 0.0
        for elemento, w in zip(lista, pesos):
            suma += w
            if x < suma:
                return elemento
        return lista[-1]

    def normal(self):
        return math.sqrt(-2 * math.log(1 - self.u())) * math.cos(2 * math.pi * self.u())

    def lognormal(self, media, cv):
        s2 = math.log(1 + cv * cv)
        return math.exp(math.log(media) - s2 / 2 + math.sqrt(s2) * self.normal())


def texto_dias(z, dias):
    """Los días de baja como los escribe el aviso: en días, en semanas o en meses. Devuelve (texto, forma)."""
    if dias % 30 == 0 and z.pasa(0.6):
        m = dias // 30
        return ("un mes" if m == 1 else f"{['dos', 'tres', 'cuatro'][m - 2]} meses"), "meses"
    if dias % 7 == 0 and dias <= 56 and z.pasa(0.6):
        s = dias // 7
        return f"{['una semana', 'dos semanas', 'tres semanas', 'cuatro semanas', 'cinco semanas', 'seis semanas', 'siete semanas', 'ocho semanas'][s - 1]}", "semanas"
    return f"{dias} días", "dias"


def redactar(z, p):
    """Texto del aviso. La oficina A escribe frases completas; la B, notas breves con abreviaturas."""
    a = p["oficina"] == "A"
    h = p["sexo"] == "h"
    lesion, sitio = p["lesion"], p["sitio"]
    masc = sitio.split()[0] in ("dedo", "antebrazo", "hombro", "codo", "muslo", "tobillo", "pie", "cuello", "ojo")
    if lesion in ("herida cortante", "herida", "cuerpo extraño"):
        dx = f"{lesion} en {'el' if masc else 'la'} {sitio}"
    elif lesion in ("contusión", "esguince", "fractura", "luxación", "tendinitis"):
        dx = f"{lesion} {'del' if masc else 'de la'} {sitio}"
    elif lesion in ("lumbalgia aguda", "hernia discal", "esguince cervical", "traumatismo craneal leve"):
        dx = lesion
    else:                                              # fractura de falange, de tibia, de un dedo, rotura de menisco
        dx = f"{lesion} ({sitio})"
    causa = artic(p["causa"])
    if a:
        frases = [f"{'Trabajador' if h else 'Trabajadora'} de {p['edad']} años, {p['ocupacion']}.",
                  z.uno([f"Sufrió {causa}.", f"El accidente fue {causa}.", f"Refiere {causa} durante su turno."]),
                  z.uno([f"Diagnóstico: {dx}.", f"El médico diagnostica {dx}.", f"Se confirma {dx}."])]
    else:
        corto = " ".join(ABREVIA.get(w, w) for w in dx.split())
        frases = [f"{'Masc.' if h else 'Fem.'} {p['edad']} a., {p['ocupacion']}.", f"{p['causa'][0].upper() + p['causa'][1:]}.", f"Dx: {corto.rstrip('.')}."]
    if p["cirugia"]:
        frases.append(z.uno(["Fue intervenido quirúrgicamente." if h else "Fue intervenida quirúrgicamente.", "Se realizó cirugía al día siguiente.",
                             "Pasó a quirófano y evoluciona bien."]) if a else z.uno(["Qx realizada.", "Operado sin complicaciones." if h else "Operada sin complicaciones."]))
    elif p["pendiente"]:
        frases.append(z.uno(["Queda pendiente la valoración de traumatología para decidir si se opera.", "Si no mejora en cuatro semanas se evaluará una cirugía.",
                             "El médico sugiere cirugía; aún no hay decisión."]) if a else z.uno(["Pend. valoración Qx.", "Posible Qx, por definir."]))
    elif p["niega"]:
        frases.append(z.uno(["No requirió cirugía.", "Tratamiento conservador, sin cirugía.", "Se descartó la intervención quirúrgica."]) if a
                      else z.uno(["No Qx.", "Tto. conservador."]))
    if p["dias"] is not None:
        d = p["dias_texto"]
        frases.append(z.uno([f"Reposo de {d}.", f"Baja médica por {d}.", f"Incapacidad temporal de {d}."]) if a else f"Reposo {d}.")
    return " ".join(frases)


def artic(causa):
    """'una caída…' o 'un golpe…', para la frase 'El accidente fue …'."""
    femenino = causa.split()[0] in ("caída", "torcedura", "salpicadura")
    return f"{'una' if femenino else 'un'} {causa}"


def responder(z, p, instruccion):
    """Respuesta del extractor simulado a un aviso: (zona del cuerpo, cirugía, días de baja).

    Sortea siempre cinco números, se usen o no: así, cambiar una probabilidad no altera las demás respuestas.
    """
    e, d = ERRORES[instruccion], DESLIZ[p["oficina"]]
    u = [z.u() for _ in range(5)]
    # cirugía
    cirugia = (u[0] < e["pendiente"]) if p["pendiente"] else (p["cirugia"] != (u[0] < d["cirugia"]))
    # zona del cuerpo
    zona = p["zona"]
    clave = next((k for k in CONFUSION if k in p["sitio"]), None)
    if clave and u[1] < CONFUSION[clave][1] * e["confusion"]:
        zona = CONFUSION[clave][0]
    elif u[2] < d["zona"]:
        zona = VECINAS[p["zona"]][int(u[3] * len(VECINAS[p["zona"]]))]
    # días de baja
    dias = p["dias"]
    if dias is None:
        if u[4] < e["inventa"]:
            dias = p["habitual"]
    elif p["forma"] != "dias" and u[4] < e["convierte"]:
        dias = dias // (7 if p["forma"] == "semanas" else 30)
    return zona, cirugia, dias


def generar():
    z = Azar(SEMILLA)
    avisos = []
    for k in range(1, N_AVISOS + 1):
        cat, sitio, lesion, causas, p_cir, p_pend, d_sin, d_con = z.uno(LESIONES, PESOS)
        sexo = "h" if z.pasa(0.62) else "m"
        p = {"id": k, "oficina": "A" if z.pasa(0.60) else "B", "sexo": sexo, "edad": 19 + int(z.u() * 44), "ocupacion": z.uno(OCUPACIONES[sexo]),
             "zona": cat, "sitio": sitio, "lesion": lesion, "causa": z.uno(causas)}
        if p["ocupacion"] in SERVICIOS:
            p["causa"] = OTRA_CAUSA.get(p["causa"], p["causa"])
        x = z.u()
        p["cirugia"], p["pendiente"] = x < p_cir, p_cir <= x < p_cir + p_pend
        p["niega"] = (not p["cirugia"]) and (not p["pendiente"]) and z.pasa(0.45)
        p["habitual"] = d_con if p["cirugia"] else d_sin
        dias = max(2, round(p["habitual"] * z.lognormal(1.0, 0.25)))
        if dias >= 25 and z.pasa(0.55):
            dias = 30 * max(1, min(4, round(dias / 30)))            # los avisos largos suelen redondear a meses
        elif dias >= 6 and z.pasa(0.45):
            dias = 7 * max(1, min(8, round(dias / 7)))              # o a semanas
        p["dias"] = None if z.pasa(0.15) else dias
        p["dias_texto"], p["forma"] = texto_dias(z, dias) if p["dias"] is not None else ("", "")
        medico = z.lognormal(6200, 0.45) if p["cirugia"] else z.lognormal(1500, 0.55) if p["pendiente"] else z.lognormal(420, 0.60)
        p["costo"] = round(medico + 24 * dias)                      # gasto médico más subsidio de $24 por día de baja
        p["texto"] = redactar(z, p)
        avisos.append(p)
    z3 = Azar(SEMILLA + 2)                                           # dos muestras de 150 avisos, sin repetir, para revisar a mano
    orden = sorted(range(N_AVISOS), key=lambda _: z3.u())
    for lugar, k in enumerate(orden):
        avisos[k]["muestra"] = 1 if lugar < MUESTRA else 2 if lugar < 2 * MUESTRA else None
    z2 = Azar(SEMILLA + 1)                                           # las respuestas no alteran los avisos
    for nombre, instruccion in RESPUESTAS:
        for p in avisos:
            p[f"{nombre}_zona"], p[f"{nombre}_cirugia"], p[f"{nombre}_dias"] = responder(z2, p, instruccion)
    return avisos


COLUMNAS = ["id", "muestra", "oficina", "sexo", "edad", "ocupacion", "texto", "zona", "cirugia", "pendiente", "dias", "costo"] + \
           [f"{n}_{c}" for n, _ in RESPUESTAS for c in ("zona", "cirugia", "dias")]


def celda(v):
    return "" if v is None else ("si" if v else "no") if isinstance(v, bool) else v


def escribir(avisos):
    with open(DATOS / "avisos_sinteticos.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(COLUMNAS)
        for p in avisos:
            w.writerow([celda(p[c]) for c in COLUMNAS])


def leer():
    """Los avisos tal como están en el archivo publicado, con los tipos de Python."""
    si_no = lambda t: t == "si"
    entero = lambda t: int(t) if t else None
    with open(DATOS / "avisos_sinteticos.csv", encoding="utf-8") as f:
        filas = list(csv.DictReader(f))
    for r in filas:
        r["id"], r["edad"], r["costo"], r["dias"], r["muestra"] = int(r["id"]), int(r["edad"]), int(r["costo"]), entero(r["dias"]), entero(r["muestra"])
        r["cirugia"], r["pendiente"] = si_no(r["cirugia"]), si_no(r["pendiente"])
        for n, _ in RESPUESTAS:
            r[f"{n}_cirugia"], r[f"{n}_dias"] = si_no(r[f"{n}_cirugia"]), entero(r[f"{n}_dias"])
    return filas


if __name__ == "__main__":
    P = generar()
    escribir(P)
    print(len(P), "avisos;", sum(p["cirugia"] for p in P), "con cirugía;", sum(p["pendiente"] for p in P), "con cirugía pendiente;",
          sum(p["dias"] is None for p in P), "sin días de baja;", sum(p["oficina"] == "B" for p in P), "de la oficina B")

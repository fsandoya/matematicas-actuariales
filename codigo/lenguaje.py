"""Cuentas para controlar el trabajo de un modelo de lenguaje: validar una extracción con una muestra,
corregir una proporción, repetir y votar, y recuperar el texto más parecido a una pregunta."""
import math
import re
import unicodedata

from scipy.stats import beta, binom, norm


# ------------------------------------------------------------------ validar una variable de sí o no
def matriz(verdad, respuesta):
    """Aciertos y errores de una variable de sí o no: (verdaderos positivos, falsos positivos, falsos negativos, verdaderos negativos)."""
    pares = list(zip(verdad, respuesta))
    return (sum(v and r for v, r in pares), sum((not v) and r for v, r in pares),
            sum(v and (not r) for v, r in pares), sum((not v) and (not r) for v, r in pares))


def tasas(vp, fp, fn, vn):
    """Exactitud, sensibilidad, especificidad y precisión."""
    return {"exactitud": (vp + vn) / (vp + fp + fn + vn), "sensibilidad": vp / (vp + fn), "especificidad": vn / (vn + fp), "precision": vp / (vp + fp)}


def acuerdo(a, b):
    """Índice kappa de dos listas de respuestas: acuerdo observado, acuerdo esperado por azar y kappa."""
    n, valores = len(a), sorted(set(a) | set(b), key=str)
    obs = sum(x == y for x, y in zip(a, b)) / n
    azar = sum((sum(x == v for x in a) / n) * (sum(y == v for y in b) / n) for v in valores)
    return obs, azar, (obs - azar) / (1 - azar)


# ------------------------------------------------------------------ cuánto se sabe con una muestra
def intervalo(k, n, confianza=0.95):
    """Intervalo aproximado (normal) para una proporción de la que se observan k casos en n."""
    p, z = k / n, norm.ppf(0.5 + confianza / 2)
    e = z * math.sqrt(p * (1 - p) / n)
    return p - e, p + e


def intervalo_exacto(k, n, confianza=0.95):
    """Intervalo exacto de Clopper y Pearson."""
    a = (1 - confianza) / 2
    return (0.0 if k == 0 else beta.ppf(a, k, n - k + 1)), (1.0 if k == n else beta.ppf(1 - a, k + 1, n - k))


def cota_sin_errores(n, confianza=0.95):
    """Mayor tasa de error compatible con no haber hallado ninguno en n casos."""
    return 1 - (1 - confianza) ** (1 / n)


def muestra_necesaria(p, margen, confianza=0.95):
    """Casos que hay que revisar para estimar una proporción cercana a p con el margen indicado."""
    z = norm.ppf(0.5 + confianza / 2)
    return math.ceil(z * z * p * (1 - p) / margen**2)


def corregida(observada, sensibilidad, especificidad):
    """Proporción verdadera que corresponde a la que observa un clasificador imperfecto."""
    return (observada + especificidad - 1) / (sensibilidad + especificidad - 1)


def dos_proporciones(k1, n1, k2, n2):
    """Estadístico z para comparar dos proporciones y su valor p de dos colas."""
    p1, p2, p = k1 / n1, k2 / n2, (k1 + k2) / (n1 + n2)
    z = (p1 - p2) / math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2))
    return z, 2 * norm.sf(abs(z))


# ------------------------------------------------------------------ repetir y votar
def mayoria(p, k):
    """Probabilidad de que acierte la mayoría de k respuestas independientes (k impar), si cada una acierta con probabilidad p."""
    assert k % 2 == 1
    return float(binom.sf(k // 2, k, p))


def unanimes(p, k):
    """Probabilidad de que k respuestas independientes de sí o no coincidan."""
    return p**k + (1 - p) ** k


def voto(respuestas):
    """Respuesta más repetida; en caso de empate, la primera."""
    return max(respuestas, key=lambda r: (respuestas.count(r), -respuestas.index(r)))


# ------------------------------------------------------------------ elegir la palabra siguiente
def probabilidades(puntos, temperatura):
    """Probabilidad de cada continuación a partir de sus puntuaciones (softmax con temperatura)."""
    m = max(puntos)
    e = [math.exp((z - m) / temperatura) for z in puntos]
    return [x / sum(e) for x in e]


# ------------------------------------------------------------------ recuperar el texto más parecido
VACIAS = set("a al algo ante bajo cada como con contra cual cuando de del desde donde durante el ella ellas ellos en entre era es esa ese eso esta este esto "
             "ha han hasta hay la las le les lo los mas me mi no nos o para pero por que se sea ser si sin sobre son su sus tambien un una uno unos unas y ya "
             "cuanto cuanta cuantos cuantas cuales quien quienes cuyo fue tiene tendra debe".split())


def palabras(texto):
    """Palabras de un texto en minúsculas y sin tildes (la ñ se conserva), sin las palabras vacías."""
    t = unicodedata.normalize("NFC", texto.lower()).replace("ñ", "\x00")
    sin = "".join(c for c in unicodedata.normalize("NFD", t) if unicodedata.category(c) != "Mn").replace("\x00", "ñ")
    return [w for w in re.findall(r"[a-zñ0-9]+", sin) if w not in VACIAS]


class Indice:
    """Índice de unos textos por frecuencia de palabras (TF-IDF) y similitud del coseno."""

    def __init__(self, textos):
        self.docs = [palabras(t) for t in textos]
        self.vocabulario = sorted(set(w for d in self.docs for w in d))
        n = len(textos)
        self.rareza = {w: math.log(n / sum(w in d for d in self.docs)) for w in self.vocabulario}
        self.pesos = [self.vector(d) for d in self.docs]

    def vector(self, lista):
        """Peso de cada palabra del vocabulario: veces que aparece por su rareza. Las palabras ajenas al vocabulario no cuentan."""
        return {w: lista.count(w) * self.rareza[w] for w in set(lista) if w in self.rareza and self.rareza[w] > 0}

    @staticmethod
    def coseno(a, b):
        norma = lambda v: math.sqrt(sum(x * x for x in v.values()))
        if not a or not b:
            return 0.0
        return sum(a[w] * b.get(w, 0.0) for w in a) / (norma(a) * norma(b))

    def similitudes(self, pregunta):
        q = self.vector(palabras(pregunta))
        return [self.coseno(q, d) for d in self.pesos]

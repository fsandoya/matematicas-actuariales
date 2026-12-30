"""Utilidades comunes a todos los capítulos: números impresos, figuras y hojas de cálculo.

En todo el libro el punto separa los decimales, la coma separa los miles y los
importes llevan el signo $.
"""
import re
import subprocess
import tempfile
from pathlib import Path

from mortalidad import RAIZ

for _carpeta in ("numeros", "figuras", "hojas"):       # donde escriben los programas; se crean si faltan
    (RAIZ / _carpeta).mkdir(exist_ok=True)

# ----------------------------------------------------------------- números


def f(v, dec):
    """Número con punto decimal y coma de miles, listo para LaTeX."""
    return f"{v:,.{dec}f}".replace(",", "{,}")


def num(texto):
    """Operación inversa de f: del texto impreso al número."""
    return float(texto.replace("{,}", ""))


class Numeros:
    """Resultados de un capítulo. El texto los imprime con \\valor{clave}."""

    def __init__(self, capitulo):
        self.capitulo, self.V = capitulo, {}

    def guardar(self, clave, numero, dec=4):
        """Registra un resultado con el número de decimales indicado."""
        assert clave not in self.V, clave
        self.V[clave] = ("-" if round(numero, dec) < 0 else "") + f(abs(numero), dec)

    def cientifica(self, clave, numero, dec=3):
        assert clave not in self.V, clave
        m, e = f"{numero:.{dec}e}".split("e")
        self.V[clave] = m + r"\times 10^{" + str(int(e)) + "}"

    def __getitem__(self, clave):
        return num(self.V[clave])

    def escribir(self):
        lineas = [f"% Generado por codigo/{self.capitulo}_numeros.py. No editar a mano.", rf"\ambito{{{self.capitulo}}}"]
        lineas += [rf"\defvalor{{{k}}}{{{v}}}" for k, v in self.V.items()]
        (RAIZ / f"numeros/{self.capitulo}.tex").write_text("\n".join(lineas) + "\n", encoding="utf-8")


def filas(archivo, renglones):
    """Escribe las filas de un cuadro. Cada celda es un texto o un par (valor, decimales)."""
    celda = lambda c: c if isinstance(c, str) else f"${'-' if round(c[0], c[1]) < 0 else ''}{f(abs(c[0]), c[1])}$"
    texto = "\n".join(" & ".join(celda(c) for c in r) + r" \\" for r in renglones)
    (RAIZ / f"numeros/{archivo}.tex").write_text(texto, encoding="utf-8")


# ----------------------------------------------------------------- figuras
NEGRO, GRIS, CLARO = "#111111", "#6b6b6b", "#d9d9d9"
ANCHO = 5.15                                        # pulgadas: ancho de la caja de texto
GUIONES = (0, (4, 2))


def preparar_figuras():
    """Estilo único de las figuras, legible en blanco y negro. Devuelve pyplot."""
    import matplotlib

    matplotlib.use("pdf")
    import matplotlib._mathtext
    import matplotlib.pyplot as plt

    matplotlib._mathtext.SHRINK_FACTOR = 0.8       # subíndices de 7 puntos o más
    plt.rcParams.update({
        "font.family": "serif", "font.serif": ["TeX Gyre Pagella", "Palatino", "P052", "DejaVu Serif"],
        "mathtext.fontset": "custom", "mathtext.it": "TeX Gyre Pagella:italic", "mathtext.rm": "TeX Gyre Pagella",
        "font.size": 9, "axes.labelsize": 9, "xtick.labelsize": 8.5, "ytick.labelsize": 8.5,
        "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 0.8,
        "axes.edgecolor": "#444444", "axes.grid": True, "grid.color": CLARO, "grid.linewidth": 0.75,
        "axes.axisbelow": True, "lines.linewidth": 1.5, "xtick.major.width": 0.8, "ytick.major.width": 0.8,
        "pdf.fonttype": 42, "axes.unicode_minus": True,
    })
    return plt


def salvar(fig, nombre):
    import matplotlib.pyplot as plt

    fig.savefig(RAIZ / f"figuras/{nombre}.pdf", bbox_inches="tight", pad_inches=0.03)
    plt.close(fig)


def eje_numeros(eje, prefijo=""):
    """Marcas con punto decimal y coma de miles; prefijo '$' para importes."""
    from matplotlib.ticker import FuncFormatter

    def texto(v, _):
        s = f"{abs(v):,.0f}" if abs(v) >= 1000 else f"{abs(v):g}"
        return ("−" if v < 0 else "") + prefijo + s

    eje.set_major_formatter(FuncFormatter(texto))


def eje_log(ax, marcas):
    from matplotlib.ticker import FixedLocator, NullLocator

    ax.set_yscale("log")
    ax.yaxis.set_major_locator(FixedLocator(marcas)); ax.yaxis.set_minor_locator(NullLocator())
    eje_numeros(ax.yaxis)


# --------------------------------------------------------- hojas de cálculo
AVISO_FORMATO = ("Los números usan punto decimal y coma de miles. Si su Excel los muestra de otra manera: Archivo > Opciones > Avanzadas, "
                 "desmarque \"Usar separadores del sistema\" y escriba . en \"Separador decimal\" y , en \"Separador de miles\".")


class Libro:
    """Hoja de cálculo con el aspecto común: datos en amarillo y azul, fórmulas sin color."""

    def __init__(self, titulo, notas):
        from openpyxl import Workbook
        from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

        self.wb = Workbook()
        self.fuente = lambda **k: Font(name="Calibri", **k)
        self.centro = Alignment(horizontal="center", vertical="center", wrap_text=True)
        self.derecha = Alignment(horizontal="right")
        self.amarillo, self.gris = PatternFill("solid", fgColor="FFF2CC"), PatternFill("solid", fgColor="D9D9D9")
        self.linea, self.linea_arriba = Border(bottom=Side(style="thin", color="808080")), Border(top=Side(style="thin", color="808080"))
        ws = self.wb.active
        ws.title = "Leame"
        ws.sheet_view.showGridLines = False
        ws.column_dimensions["A"].width = 100
        textos = ["Matemáticas Actuariales y Operaciones de Seguros, 3.ª edición", titulo, "",
                  "Las celdas amarillas con número azul son datos que puede cambiar. Todo lo demás son fórmulas.", AVISO_FORMATO, "", *notas]
        for i, t in enumerate(textos, 1):
            ws.cell(i, 1, t).alignment = Alignment(wrap_text=True, vertical="top")
        ws["A1"].font, ws["A2"].font = self.fuente(bold=True, size=14), self.fuente(bold=True)

    def hoja(self, nombre, titulo, nota, anchos):
        from openpyxl.utils import get_column_letter

        ws = self.wb.create_sheet(nombre)
        ws["A1"], ws["A2"] = titulo, nota
        ws["A1"].font, ws["A2"].font = self.fuente(bold=True, size=14), self.fuente(italic=True, color="595959")
        ws.sheet_view.showGridLines = False
        for i, a in enumerate(anchos, 1):
            ws.column_dimensions[get_column_letter(i)].width = a
        return ws

    def cabecera(self, ws, fila, textos, col=1):
        for i, t in enumerate(textos):
            c = ws.cell(fila, col + i, t)
            c.font, c.fill, c.border, c.alignment = self.fuente(bold=True), self.gris, self.linea, self.centro

    def entrada(self, ws, celda, valor, formato=None):
        c = ws[celda]
        c.value, c.fill, c.font = valor, self.amarillo, self.fuente(color="0000FF")
        if formato:
            c.number_format = formato

    def formula(self, ws, celda, valor, formato=None):
        c = ws[celda]
        c.value = valor
        if formato:
            c.number_format = formato

    def lista(self, ws, celda, opciones):
        """Lista desplegable para una celda de datos."""
        from openpyxl.worksheet.datavalidation import DataValidation

        dv = DataValidation(type="list", formula1=f'"{",".join(opciones)}"', allow_blank=False)
        ws.add_data_validation(dv); dv.add(celda); ws[celda].alignment = self.derecha

    def entero(self, ws, celdas, desde, hasta):
        """Limita unas celdas a números enteros entre dos valores."""
        from openpyxl.worksheet.datavalidation import DataValidation

        dv = DataValidation(type="whole", operator="between", formula1=str(desde), formula2=str(hasta))
        ws.add_data_validation(dv); dv.add(celdas)

    def guardar(self, nombre):
        for ws in self.wb:
            ws.page_setup.orientation, ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = "landscape", 1, 0
            ws.sheet_properties.pageSetUpPr.fitToPage = True
        self.wb.save(RAIZ / f"hojas/{nombre}.xlsx")


def recalcular(nombre):
    """Recalcula la hoja con LibreOffice, comprueba que no tenga errores y devuelve sus valores."""
    from openpyxl import load_workbook

    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["soffice", f"-env:UserInstallation=file://{tmp}/perfil", "--headless", "--convert-to", "xlsx", "--outdir", tmp,
                        str(RAIZ / f"hojas/{nombre}.xlsx")], check=True, capture_output=True, timeout=110)
        wb = load_workbook(f"{tmp}/{nombre}.xlsx", data_only=True)
    errores = [f"{ws.title}!{c.coordinate}" for ws in wb for r in ws.iter_rows() for c in r if isinstance(c.value, str) and c.value.startswith("#")]
    assert not errores, errores
    return wb


# Nombres en español de las funciones de Excel, para mostrar las fórmulas como las ve el lector
FUNCIONES = {"SUM": "SUMA", "SUMPRODUCT": "SUMAPRODUCTO", "INDEX": "INDICE", "IF": "SI", "SQRT": "RAIZ", "OR": "O", "AND": "Y",
             "NORMSINV": "DISTR.NORM.ESTAND.INV", "MIN": "MIN", "MAX": "MAX", "LN": "LN", "EXP": "EXP", "POISSON": "POISSON",
             "NPER": "NPER", "LOG": "LOG", "ABS": "ABS", "ROUND": "REDONDEAR", "COUNTIF": "CONTAR.SI", "AVERAGE": "PROMEDIO", "STDEV": "DESVEST",
             "PERCENTILE": "PERCENTIL", "COUNT": "CONTAR",
             "COUNTIFS": "CONTAR.SI.CONJUNTO", "ROUNDUP": "REDONDEAR.MAS", "BINOMDIST": "DISTR.BINOM", "MATCH": "COINCIDIR",
             "NORMSDIST": "DISTR.NORM.ESTAND", "VAR": "VAR", "SUMIF": "SUMAR.SI", "PRODUCT": "PRODUCTO", "MEDIAN": "MEDIANA", "INT": "ENTERO"}


def formula_es(texto):
    """Fórmula con los nombres de función de Excel en español. Falla si aparece una función sin traducir."""
    return re.sub(r"[A-Z][A-Z.]*(?=\()", lambda m: FUNCIONES[m.group(0)], texto)


def cuadro_formulas(archivo, libro, renglones):
    """Filas de un cuadro de fórmulas. Cada fórmula se lee de la propia hoja: (hoja, celda, qué calcula)."""
    from openpyxl import load_workbook

    wb = load_workbook(RAIZ / f"hojas/{libro}.xlsx")
    escapes = {"$": r"\$", "^": r"\textasciicircum{}", "_": r"\_", "%": r"\%", "&": r"\&", "#": r"\#"}
    escapes.update({c: c + r"\allowbreak{}" for c in ",+*/"})  # una fórmula larga se parte tras una coma o un operador
    lineas = []
    for hoja, celda, que in renglones:
        fx = "".join(escapes.get(c, c) for c in formula_es(wb[hoja][celda].value))
        lineas.append(rf"\emph{{{hoja}}}, {celda} & \texttt{{{fx}}} & {que} \\")
    (RAIZ / f"numeros/{archivo}.tex").write_text("\n".join(lineas), encoding="utf-8")


def texto_celda(v, formato):
    """Texto que muestra Excel para un valor con uno de los formatos de número que usan las hojas."""
    from decimal import ROUND_HALF_UP, Decimal

    if v is None:
        return ""
    if isinstance(v, str):
        return v
    m = re.fullmatch(r"(\$?)(#,##)?0(?:\.(0+))?(%|E\+00)?", formato)
    if not m:
        assert formato == "General", formato
        return str(int(v)) if float(v).is_integer() else f"{v:.9g}"
    signo, miles, dec, cola = m.groups()
    d = len(dec or "")
    if cola == "E+00":
        return f"{v:.{d}E}"
    x = (Decimal(repr(float(v))) * (100 if cola else 1)).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)
    return ("-" if x < 0 else "") + signo + format(abs(x), f",.{d}f" if miles else f".{d}f") + (cola or "")


def figura_excel(libro, hoja, area, nombre, activa, marcas=(), anchos=None, valores=None, cuerpo=8.5):
    """Dibuja una zona de la hoja como se ve en Excel, en grises y al tamaño de impresión.

    Lleva la barra de fórmulas con la fórmula de la celda activa, los encabezados de filas y columnas,
    las celdas de datos sombreadas y las pestañas del libro. Cada marca es un par (número, filas),
    por ejemplo (2, "5:10"), y se dibuja a la derecha para señalar los pasos que explica el texto.
    """
    import matplotlib

    matplotlib.use("pdf")
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    from matplotlib.font_manager import FontProperties
    from matplotlib.patches import Circle, Rectangle
    from matplotlib.textpath import TextPath
    from openpyxl import load_workbook
    from openpyxl.utils import coordinate_to_tuple, get_column_letter, range_boundaries

    for archivo in Path("/usr/share/fonts/truetype/crosextra").glob("Carlito-*.ttf"):
        font_manager.fontManager.addfont(str(archivo))          # Carlito tiene las medidas de Calibri
    letra = ["Carlito", "Liberation Sans", "DejaVu Sans"]
    plt.rcParams.update({"pdf.fonttype": 42, "font.family": letra})
    TINTA, TENUE, RAYA, MARCO = "#111111", "#555555", "#a6a6a6", "#7a7a7a"
    BANDA, BANDA_ACTIVA, DATO, CABECERA = "#e5e5e5", "#cfcfcf", "#e5e5e5", "#c9c9c9"      # ningún gris de relleno por debajo del 10 % de negro

    def ancho_texto(t, negrita=False, cursiva=False, cuerpo=cuerpo):
        if not t:
            return 0.0
        prop = FontProperties(family=letra, weight="bold" if negrita else "normal", style="italic" if cursiva else "normal")
        return TextPath((0, 0), t.replace("$", "S"), size=cuerpo, prop=prop).get_extents().width

    def partir(t, ancho, cortes, **estilo):
        """Reparte un texto en líneas que quepan en el ancho, cortando solo después de los signos indicados."""
        trozos, lineas = re.split(f"(?<=[{cortes}])", t), [""]
        for trozo in trozos:
            if lineas[-1] and ancho_texto((lineas[-1] + trozo).rstrip(), **estilo) > ancho:
                lineas.append("")
            lineas[-1] += trozo
        return [l.strip() for l in lineas]

    wb = load_workbook(RAIZ / f"hojas/{libro}.xlsx")
    ws, val = wb[hoja], (valores or recalcular(libro))[hoja]
    c0, f0, c1, f1 = range_boundaries(area)
    fa, ca = coordinate_to_tuple(activa)
    u, margen, interlinea = cuerpo * 5.25 / 11, 2.8, cuerpo * 1.16
    letras = [get_column_letter(c) for c in range(c0, c1 + 1)]
    ancho = [((anchos or {}).get(l) or ws.column_dimensions[l].width or 8.43) * u for l in letras]

    # Contenido y aspecto de cada celda
    celdas = {}
    for f_ in range(f0, f1 + 1):
        for j, c in enumerate(range(c0, c1 + 1)):
            o, v = ws.cell(f_, c), val.cell(f_, c).value
            t = texto_celda(v, o.number_format)
            color = o.fill.fgColor.rgb if o.fill.fill_type else ""
            estilo = dict(negrita=bool(o.font.b), cursiva=bool(o.font.i))
            lineas = partir(t, ancho[j] - 2 * margen, " ", **estilo) if o.alignment.wrap_text and t else [t]
            lado = o.alignment.horizontal if o.alignment.horizontal in ("left", "center", "right") else ("left" if isinstance(v, str) else "right")
            fondo = DATO if str(color).endswith("FFF2CC") else CABECERA if str(color).endswith("D9D9D9") else None
            celdas[f_, c] = (lineas, lado, fondo, estilo)
    alto = [max(len(celdas[f_, c][0]) for c in range(c0, c1 + 1)) * interlinea + cuerpo * 0.2 for f_ in range(f0, f1 + 1)]

    # Medidas de la ventana, en puntos
    w_fila, h_col, h_pest, hueco = ancho_texto(str(f1)) + 9, cuerpo + 4, cuerpo + 6.5, 3.0
    w_red = w_fila + sum(ancho)
    w_nombre = max(ancho_texto("AA00") + 10, w_fila + 8)
    x_formula = w_nombre + 19
    fx = ws[activa].value
    fx = formula_es(fx) if isinstance(fx, str) and fx.startswith("=") else texto_celda(fx, ws[activa].number_format)
    lineas_fx = partir(fx, w_red - x_formula - 8, ",")
    if max(ancho_texto(l) for l in lineas_fx) > w_red - x_formula - 8:      # sin comas: se parte tras un operador
        lineas_fx = partir(fx, w_red - x_formula - 8, ",+*/")
    h_barra = len(lineas_fx) * interlinea + 5.5
    y_col = h_barra + hueco
    y_fila = [y_col + h_col]
    for a in alto:
        y_fila.append(y_fila[-1] + a)
    x_col = [w_fila]
    for a in ancho:
        x_col.append(x_col[-1] + a)
    y_pest = y_fila[-1]
    borde, w_marca = 0.8, 20.0 if marcas else 0.0
    W, H = w_red + w_marca + 2 * borde, y_pest + h_pest + 2 * borde
    assert W <= ANCHO * 72 + 1, f"{nombre}: {W:.0f} puntos de ancho, más que la caja de texto"

    fig = plt.figure(figsize=(W / 72, H / 72))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(-borde, W - borde); ax.set_ylim(H - borde, -borde); ax.axis("off")
    caja = lambda x, y, w, h, **k: ax.add_patch(Rectangle((x, y), w, h, **{"linewidth": 0, **k}))
    raya = lambda xs, ys, **k: ax.plot(xs, ys, **{"color": RAYA, "linewidth": 0.75, "solid_capstyle": "butt", **k})

    def texto(x, y, t, lado="left", negrita=False, cursiva=False, color=TINTA, cuerpo=cuerpo, recorte=None):
        """Escribe una o varias líneas centradas en la altura y. La línea base no depende de las letras."""
        lineas = t if isinstance(t, list) else [t]
        for n, linea in enumerate(lineas):
            base = y + (n - (len(lineas) - 1) / 2) * interlinea + 0.33 * cuerpo
            o = ax.text(x, base, linea, ha=lado, va="baseline", fontsize=cuerpo, color=color, parse_math=False,
                        fontweight="bold" if negrita else "normal", fontstyle="italic" if cursiva else "normal")
            if recorte is not None:
                o.set_clip_path(recorte)

    # Barra de fórmulas
    caja(0, 0, w_nombre, h_barra, facecolor="white", edgecolor=MARCO, linewidth=0.75)
    texto(w_nombre / 2, h_barra / 2, activa, "center")
    texto(w_nombre + 9.5, h_barra / 2, "fx", "center", cursiva=True, color=TENUE)
    caja(x_formula, 0, w_red - x_formula, h_barra, facecolor="white", edgecolor=MARCO, linewidth=0.75)
    texto(x_formula + 4, h_barra / 2, lineas_fx)

    # Encabezados de columnas y filas
    caja(0, y_col, w_red, h_col, facecolor=BANDA)
    caja(0, y_col, w_fila, y_pest - y_col, facecolor=BANDA)
    for j, c in enumerate(range(c0, c1 + 1)):
        if c == ca:
            caja(x_col[j], y_col, ancho[j], h_col, facecolor=BANDA_ACTIVA)
        texto((x_col[j] + x_col[j + 1]) / 2, y_col + h_col / 2, letras[j], "center", negrita=c == ca, color=TINTA if c == ca else TENUE)
    for i, f_ in enumerate(range(f0, f1 + 1)):
        if f_ == fa:
            caja(0, y_fila[i], w_fila, alto[i], facecolor=BANDA_ACTIVA)
        texto(w_fila / 2, (y_fila[i] + y_fila[i + 1]) / 2, str(f_), "center", negrita=f_ == fa, color=TINTA if f_ == fa else TENUE)

    # Celdas
    red = Rectangle((w_fila, y_fila[0]), w_red - w_fila, y_pest - y_fila[0], transform=ax.transData)
    for i, f_ in enumerate(range(f0, f1 + 1)):
        for j, c in enumerate(range(c0, c1 + 1)):
            lineas, lado, fondo, estilo = celdas[f_, c]
            if fondo:
                caja(x_col[j], y_fila[i], ancho[j], alto[i], facecolor=fondo)
    for x in x_col:
        raya([x, x], [y_col, y_pest])
    for y in [y_col, *y_fila]:
        raya([0, w_red], [y, y])
    for i, f_ in enumerate(range(f0, f1 + 1)):
        for j, c in enumerate(range(c0, c1 + 1)):
            lineas, lado, fondo, estilo = celdas[f_, c]
            if any(lineas):
                x = {"left": x_col[j] + margen, "center": (x_col[j] + x_col[j + 1]) / 2, "right": x_col[j + 1] - margen}[lado]
                texto(x, (y_fila[i] + y_fila[i + 1]) / 2, lineas, lado, recorte=red, **estilo)
    caja(0, y_col, w_red, y_pest - y_col, fill=False, edgecolor=MARCO, linewidth=0.9)

    # Celda activa
    i, j = fa - f0, ca - c0
    caja(x_col[j], y_fila[i], ancho[j], alto[i], fill=False, edgecolor="black", linewidth=1.7)
    caja(x_col[j + 1] - 2.4, y_fila[i + 1] - 2.4, 3.8, 3.8, facecolor="black", edgecolor="white", linewidth=0.6)

    # Pestañas del libro
    caja(0, y_pest, w_red, h_pest, facecolor=BANDA, edgecolor=MARCO, linewidth=0.9)
    nombres = wb.sheetnames
    anchos_p = [ancho_texto(n, negrita=n == hoja) + 13 for n in nombres]
    k = nombres.index(hoja)
    primera = next(s for s in range(k + 1) if w_fila + (12 if s else 0) + sum(anchos_p[s:k + 1]) <= w_red - 12)
    x = w_fila
    if primera:
        texto(x + 6, y_pest + h_pest / 2, "…", "center", color=TENUE); x += 12
    for n, a in list(zip(nombres, anchos_p))[primera:]:
        if x + a > w_red - (0 if n == nombres[-1] else 12):
            texto(x + 6, y_pest + h_pest / 2, "…", "center", color=TENUE)
            break
        if n == hoja:
            caja(x, y_pest, a, h_pest, facecolor="white", edgecolor=MARCO, linewidth=0.75)
            raya([x + 3, x + a - 3], [y_pest + h_pest - 2.2] * 2, color="black", linewidth=1.5)
        texto(x + a / 2, y_pest + h_pest / 2 - (0.8 if n == hoja else 0), n, "center", negrita=n == hoja, color=TINTA if n == hoja else TENUE)
        x += a

    # Marcas numeradas, a la derecha de las filas que señalan
    for numero, filas_ in marcas:
        a, b = (int(t) for t in (filas_.split(":") * 2)[:2])
        ya, yb = y_fila[a - f0] + 1.6, y_fila[b - f0 + 1] - 1.6
        x = w_red + 6.0
        raya([x - 2.6, x, x, x - 2.6], [ya, ya, yb, yb], color="black", linewidth=0.8)
        ax.add_patch(Circle((x + 7.6, (ya + yb) / 2), 5.3, facecolor="black", linewidth=0))
        texto(x + 7.6, (ya + yb) / 2, str(numero), "center", negrita=True, color="white", cuerpo=8)

    fig.savefig(RAIZ / f"figuras/{nombre}.pdf")
    plt.close(fig)
    print(nombre, f"listo: {W / 72 * 2.54:.1f} x {H / 72 * 2.54:.1f} cm")

# Matemáticas Actuariales y Operaciones de Seguros, 3.ª edición: programas y hojas de cálculo

Material de acompañamiento del libro de Fernando Sandoya (Grupo Editorial JB, 2027). Aquí están los programas en Python que calculan todos los números, cuadros y figuras del libro, las hojas de Excel de cada capítulo, los datos que se pueden difundir y una guía de uso por capítulo.

El texto del libro no está en este repositorio. Estará a la venta en Amazon desde el 1 de marzo de 2027.

## Qué contiene

| Carpeta | Contenido |
|---|---|
| `codigo/` | Los programas de cada capítulo (`capNN_*.py`) y los módulos comunes. |
| `hojas/` | Una hoja de cálculo por capítulo, sin macros. El capítulo 3 no tiene. |
| `datos/` | La tabla de mortalidad IESS-2020 y los demás datos que leen los programas. [`datos/LEAME.md`](datos/LEAME.md) da la fuente y las condiciones de cada archivo. |
| `guias/` | Una guía por capítulo, con un ejemplo que se puede ejecutar. |

## Para empezar

Hace falta Python 3 con las bibliotecas de `requirements.txt`:

    pip install -r requirements.txt

Para probar que todo funciona, ejecute los ejemplos de las guías:

    python3 guias/probar_guias.py

Para rehacer todas las cuentas de un capítulo, o de todos:

    ./regenerar.sh 04        # solo el capítulo 4
    ./regenerar.sh           # los trece

`regenerar.sh` es un guion de Bash. En Windows funciona con Git Bash o con WSL; también puede ejecutar cada programa por separado, dentro de `codigo/`, con `python cap04_numeros.py`.

Algunos pasos necesitan más cosas:

- Los pasos `figuras_excel` y `comprobar` recalculan las hojas con LibreOffice, que debe estar instalado y responder a la orden `soffice`. Sin LibreOffice se pueden ejecutar los demás pasos, uno por uno, y las hojas de `hojas/` se abren igual con Excel.
- Las figuras usan las fuentes TeX Gyre Pagella y Carlito. Si no están instaladas, se dibujan con otra letra.
- El capítulo 3 y dos resultados del capítulo 2 usan tablas de la CEPAL que no se pueden redistribuir. [`datos/LEAME.md`](datos/LEAME.md) explica cómo conseguirlas. Sin ellas, `regenerar.sh` se salta el capítulo 3 y hace todo lo demás.

## Qué hace cada programa

Cada capítulo `NN` tiene hasta seis programas, que `regenerar.sh` ejecuta en este orden:

1. `capNN_numeros.py` calcula todo lo que imprime el texto y lo guarda en `numeros/capNN.tex`, una línea por número, con su clave.
2. `capNN_figuras.py` dibuja las figuras en `figuras/`.
3. `capNN_excel.py` construye la hoja de cálculo del capítulo.
4. `capNN_figuras_excel.py` dibuja la hoja como se ve en Excel y lee sus fórmulas.
5. `capNN_comprobar.py` recalcula la hoja y la compara con los resultados de Python.
6. `capNN_pruebas.py` repite los ejemplos y los problemas por una segunda vía: otra fórmula, una suma directa, una simulación o una cuenta con los datos impresos en el enunciado.

Ningún número del libro está escrito a mano: todos salen del primer programa y pasan por el último.

Los módulos comunes son `mortalidad.py` (tabla de mortalidad), `utilidad.py` (capítulo 1), `seguros.py` (capítulos 4 y 5), `primas.py` (6 y 7), `dosvidas.py` (8), `estados.py` (9), `simulacion.py` (10), `valoracion.py` (11), `lenguaje.py` (12), `generales.py` (13) y `comun.py` (formato de los números, figuras y hojas).

## Guías por capítulo

1. [Seguros, riesgo y utilidad](guias/capitulo-01.md)
2. [Modelos de supervivencia y tablas de mortalidad](guias/capitulo-02.md)
3. [Estimación y proyección de la mortalidad](guias/capitulo-03.md)
4. [Seguros de vida](guias/capitulo-04.md)
5. [Rentas de supervivencia](guias/capitulo-05.md)
6. [Primas](guias/capitulo-06.md)
7. [Reservas matemáticas](guias/capitulo-07.md)
8. [Varias vidas](guias/capitulo-08.md)
9. [Decrementos múltiples y modelos de varios estados](guias/capitulo-09.md)
10. [Interés aleatorio y simulación](guias/capitulo-10.md)
11. [Práctica y regulación](guias/capitulo-11.md)
12. [Modelos de lenguaje en el trabajo actuarial](guias/capitulo-12.md)
13. [Introducción a los seguros generales](guias/capitulo-13.md)

## Las hojas de Excel

- No tienen macros. Las celdas amarillas con número azul son los datos que se pueden cambiar; todo lo demás son fórmulas.
- La primera pestaña, *Leame*, dice qué hace cada una de las otras y a qué sección del libro corresponde.
- Los números usan punto decimal y coma de miles. Si su Excel los muestra de otra manera, la pestaña *Leame* dice cómo cambiarlo.
- Cada hoja da los mismos resultados que los programas: `capNN_comprobar.py` la recalcula y compara sus resultados con los de Python.

## Convenciones

- El punto separa los decimales, la coma separa los miles y los importes están en dólares.
- La tabla de mortalidad es la IESS-2020 de afiliados activos, de hombres o de mujeres según el ejemplo, y la tasa técnica es el 4 % anual, salvo que se diga otra cosa.
- Los gastos, las hipótesis de invalidez y de rotación, los rendimientos y las carteras de los ejemplos son hipotéticos, y el libro lo dice en cada caso.
- Los sorteos usan semillas fijas: cada ejecución da los mismos resultados.
- Los programas calculan también algunas cifras que la tercera edición no imprime, de ejemplos y problemas que se retiraron al revisar el texto. Sus comprobaciones siguen pasando.

## Licencia

Los programas y las hojas de cálculo se distribuyen con la licencia MIT (archivo [`LICENSE`](LICENSE)): se pueden usar, copiar, modificar y distribuir, siempre que se conserve el aviso de autoría y de licencia.

La licencia no cubre el libro. Su texto, sus figuras impresas y sus archivos conservan todos los derechos y no forman parte de este repositorio. Los datos de terceros conservan las condiciones de su fuente, que están en [`datos/LEAME.md`](datos/LEAME.md).

## Cómo citar

Sandoya, F. (2027). *Matemáticas Actuariales y Operaciones de Seguros* (3.ª ed.). Grupo Editorial JB.

## Erratas y sugerencias

Si encuentra un error en un programa, en una hoja o en el libro, abra una incidencia (*issue*) en este repositorio.

En la preparación de esta edición se utilizó un asistente de inteligencia artificial, como explica el prólogo del libro.

# Capítulo 6. Primas

## Qué hay para este capítulo

Programas, en `codigo/`:

- `cap06_numeros.py`: calcula todos los números y cuadros que imprime el capítulo.
- `cap06_figuras.py`: dibuja las figuras.
- `cap06_excel.py`: construye la hoja de cálculo.
- `cap06_figuras_excel.py`: dibuja la hoja como se ve en Excel y lee sus fórmulas.
- `cap06_comprobar.py`: recalcula la hoja con LibreOffice y la compara con Python.
- `cap06_pruebas.py`: repite los ejemplos y los problemas por una segunda vía.

Módulos que usan:

- `primas.py`: la clase `Poliza`: prima pura y bruta, pérdida del asegurador, margen de seguridad y prueba de beneficio.
- `seguros.py`: seguros y rentas.

Datos, en `datos/`: `iess2020_activos.csv`.

Hoja de cálculo: `hojas/cap06_primas.xlsx`.

## Rehacer las cuentas del capítulo

    ./regenerar.sh 06

Los números quedan en `numeros/cap06.tex`, uno por línea con su clave, y las figuras en `figuras/`. Cada paso también se puede ejecutar solo, dentro de `codigo/`: por ejemplo, `python3 cap06_numeros.py` rehace ese archivo.

## Un ejemplo para empezar

Las primas del temporal de $80,000 a 20 años del hombre de 40:

```python
from mortalidad import iess2020
from primas import Gastos, temporal

poliza = temporal(iess2020("h"), 40, 20, 0.04, 80_000)
print(f"{poliza.pura():.2f}")                      # → 262.58
print(f"{poliza.bruta(Gastos()):.2f}")             # → 329.07
```

`Gastos()` lleva los gastos hipotéticos del capítulo; cámbielos al crearlo, por ejemplo `Gastos(anual=40)`.

Ejecútelo dentro de la carpeta `codigo/`. Los valores que siguen a cada flecha son los que debe imprimir, y coinciden con los del libro.

## La hoja de Excel

Las celdas amarillas con número azul son los datos que se pueden cambiar; todo lo demás son fórmulas. La pestaña *Leame* lo repite y da las fuentes.

- *Tabla*: tablas IESS-2020 de afiliados activos.
- *Prima*: prima pura y prima bruta de un seguro, con pagos anuales o fraccionados (secciones 6.1, 6.3 y 6.4).
- *Calculo*: el detalle año por año que usa la hoja Prima.
- *Perdida*: la pérdida del asegurador y la prima con margen de seguridad (sección 6.2).
- *Beneficio*: la prueba de beneficio (sección 6.5 y problema R6.8).

## Para tener en cuenta

- Los gastos son hipotéticos: comisión del 50 % de la primera prima y del 5 % de las siguientes, $120 al emitir, $30 al año y $200 por siniestro. La base realista de la prueba de beneficio también lo es: mortalidad del 90 % de la tabla e interés del 5 %.

# Capítulo 1. Seguros, riesgo y utilidad

## Qué hay para este capítulo

Programas, en `codigo/`:

- `cap01_numeros.py`: calcula todos los números y cuadros que imprime el capítulo.
- `cap01_figuras.py`: dibuja las figuras.
- `cap01_excel.py`: construye la hoja de cálculo.
- `cap01_figuras_excel.py`: dibuja la hoja como se ve en Excel y lee sus fórmulas.
- `cap01_comprobar.py`: recalcula la hoja con LibreOffice y la compara con Python.
- `cap01_pruebas.py`: repite los ejemplos y los problemas por una segunda vía.

Módulos que usan:

- `utilidad.py`: utilidad esperada, equivalente cierto, primas máxima y mínima, reparto de un riesgo entre varias personas y cuánto conviene asegurar.

Datos, en `datos/`: Ninguno. Las cifras de mercado de la sección 1.6 están escritas, con su fuente, al principio de `cap01_numeros.py`.

Hoja de cálculo: `hojas/cap01_utilidad.xlsx`.

## Rehacer las cuentas del capítulo

    ./regenerar.sh 01

Los números quedan en `numeros/cap01.tex`, uno por línea con su clave, y las figuras en `figuras/`. Cada paso también se puede ejecutar solo, dentro de `codigo/`: por ejemplo, `python3 cap01_numeros.py` rehace ese archivo.

## Un ejemplo para empezar

El crédito de $80,000 del trabajador de 40 años, visto por quien tiene $100,000 de patrimonio y utilidad logarítmica:

```python
from mortalidad import iess2020
from utilidad import Utilidad, momentos, prima_maxima

q = iess2020("h").q(40)                            # probabilidad de fallecer entre los 40 y los 41 años
perdidas, probs = [0, 80_000], [1 - q, q]
media, varianza = momentos(perdidas, probs)
maxima = prima_maxima(Utilidad("log"), 100_000, perdidas, probs)
print(f"{media:.2f}")                              # → 142.58
print(f"{maxima:.2f}")                             # → 286.42
```

La primera cifra es la pérdida esperada y la segunda, la prima máxima que esa persona pagaría. La diferencia, 286.42 − 142.58 = $143.84, es el recargo máximo del capítulo.

Ejecútelo dentro de la carpeta `codigo/`. Los valores que siguen a cada flecha son los que debe imprimir, y coinciden con los del libro.

## La hoja de Excel

Las celdas amarillas con número azul son los datos que se pueden cambiar; todo lo demás son fórmulas. La pestaña *Leame* lo repite y da las fuentes.

- *Utilidad*: el riesgo de una persona, la prima que pide el asegurador y la prima máxima que pagaría el asegurado con tres utilidades (secciones 1.2, 1.3 y 1.5).
- *Reparto*: el mismo riesgo repartido entre N socios independientes, y el aporte fijo que necesita un fondo común (sección 1.4).
- *Cobertura*: cuánto conviene asegurar cuando la prima lleva recargos (sección 1.5 y problema R1.5).
- *Mercado*: penetración y densidad del seguro en un país (sección 1.6).

## Para tener en cuenta

- Las cuentas que el texto muestra se encadenan con las cifras impresas, para que puedan repetirse con una calculadora. Los equivalentes ciertos se calculan de una vez, porque la exponencial amplifica el redondeo de un logaritmo.
- Los recargos, los gastos y la utilidad de la prima del caso son hipotéticos.

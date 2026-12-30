# Capítulo 13. Introducción a los seguros generales

## Qué hay para este capítulo

Programas, en `codigo/`:

- `cap13_datos.py`: fabrica los datos ficticios del capítulo (ya están en `datos/`; no hace falta ejecutarlo).
- `cap13_numeros.py`: calcula todos los números y cuadros que imprime el capítulo.
- `cap13_figuras.py`: dibuja las figuras.
- `cap13_excel.py`: construye la hoja de cálculo.
- `cap13_figuras_excel.py`: dibuja la hoja como se ve en Excel y lee sus fórmulas.
- `cap13_comprobar.py`: recalcula la hoja con LibreOffice y la compara con Python.
- `cap13_pruebas.py`: repite los ejemplos y los problemas por una segunda vía.

Módulos que usan:

- `generales.py`: Poisson y binomial negativa, lognormal con deducible y límite, costo total con simulación, *chain ladder*, Bornhuetter–Ferguson y credibilidad.

Datos, en `datos/`: `vehiculos_polizas.csv`, `vehiculos_siniestros.csv`, `triangulo_rc.csv` y `flotas.csv`, todos ficticios.

Hoja de cálculo: `hojas/cap13_generales.xlsx`.

## Rehacer las cuentas del capítulo

    ./regenerar.sh 13

Los números quedan en `numeros/cap13.tex`, uno por línea con su clave, y las figuras en `figuras/`. Cada paso también se puede ejecutar solo, dentro de `codigo/`: por ejemplo, `python3 cap13_numeros.py` rehace ese archivo.

## Un ejemplo para empezar

Tres cuentas del capítulo: un límite de $500 con la ley lognormal, los factores de desarrollo del triángulo y los siniestros que dan credibilidad total:

```python
import generales as G
from cap13_datos import leer_triangulo

print(f"{G.logn_limitada(500, 964.93, 1.0101):.2f}")         # → 448.94
años, primas, pagos, conocido = leer_triangulo()
acumulados = pagos.cumsum(axis=1)
print(" ".join(f"{f:.4f}" for f in G.factores_desarrollo(acumulados, conocido)))   # → 2.4210 1.5079 1.2361 1.1181 1.0808
print(f"{G.chain_ladder(acumulados, conocido)[3][-1]:.0f}")  # → 2614
print(f"{G.siniestros_credibilidad_total(0.05, 0.90):.0f}")  # → 1082
```

La tercera cifra es la reserva de 2026 por *chain ladder*, en miles de dólares.

Ejecútelo dentro de la carpeta `codigo/`. Los valores que siguen a cada flecha son los que debe imprimir, y coinciden con los del libro.

## La hoja de Excel

Las celdas amarillas con número azul son los datos que se pueden cambiar; todo lo demás son fórmulas. La pestaña *Leame* lo repite y da las fuentes.

- *Polizas*: los 20,000 vehículos del caso, con sus siniestros de 2025 y de 2026.  Siniestros: la cuantía de los 3,037 siniestros de 2026.
- *Tarifa*: frecuencia, severidad, prima pura y prima bruta (sección 13.1).
- *Frecuencia*: leyes de Poisson y binomial negativa ajustadas al número de siniestros por póliza (sección 13.2).
- *Severidad*: ley lognormal ajustada a las cuantías; deducible y límite, con los datos y con el modelo (sección 13.3).
- *Cartera*: media, desviación estándar y percentiles del costo total de un año, con y sin reaseguro (sección 13.4).
- *Sorteos y Simulacion*: 1,000 años simulados de una flota (sección 13.4). Son los primeros 1,000 escenarios de los 20,000 del libro.
- *Triangulo*: reserva de siniestros por chain ladder y por Bornhuetter-Ferguson (sección 13.5).
- *Credibilidad*: prima de credibilidad de ocho flotas y de un conductor (sección 13.6).

## Para tener en cuenta

- Los datos se fabrican con modelos de parámetros conocidos, que el capítulo estima y compara al final con la verdad.
- Las cuentas que el texto muestra se encadenan con las cifras impresas, y la hoja redondea en los mismos puntos. Por eso un total calculado de una vez puede diferir en una unidad del impreso.
- Los programas siguen calculando algunas cifras y un cuadro que la tercera edición ya no imprime, como explica el comienzo de `cap13_numeros.py`, y dibujan dos figuras que tampoco se imprimen (`cap13-frecuencia.pdf` y `cap13-excel-triangulo.pdf`).

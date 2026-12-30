# Capítulo 10. Interés aleatorio y simulación

## Qué hay para este capítulo

Programas, en `codigo/`:

- `cap10_numeros.py`: calcula todos los números y cuadros que imprime el capítulo.
- `cap10_figuras.py`: dibuja las figuras.
- `cap10_excel.py`: construye la hoja de cálculo.
- `cap10_figuras_excel.py`: dibuja la hoja como se ve en Excel y lee sus fórmulas.
- `cap10_comprobar.py`: recalcula la hoja con LibreOffice y la compara con Python.
- `cap10_pruebas.py`: repite los ejemplos y los problemas por una segunda vía.

Módulos que usan:

- `simulacion.py`: duración, rendimientos lognormales, escenarios con semilla y carteras.

Datos, en `datos/`: `iess2020_activos.csv`. Los escenarios se sortean con la semilla 2027.

Hoja de cálculo: `hojas/cap10_interes.xlsx`.

## Rehacer las cuentas del capítulo

    ./regenerar.sh 10

Los números quedan en `numeros/cap10.tex`, uno por línea con su clave, y las figuras en `figuras/`. Cada paso también se puede ejecutar solo, dentro de `codigo/`: por ejemplo, `python3 cap10_numeros.py` rehace ese archivo.

## Un ejemplo para empezar

El valor y la duración de la renta de la mujer de 65 años que compró con $60,000:

```python
from mortalidad import iess2020
from simulacion import duracion, pagos_renta, valor

pagos = pagos_renta(iess2020("m"), 65)             # pagos esperados de $1 al año
pension = 60_000 / valor(pagos, 0.04)
print(f"{duracion(pagos, 0.04):.2f}")              # → 9.75
print(f"{pension * valor(pagos, 0.03):.0f} {pension * valor(pagos, 0.05):.0f}")   # → 66116 54804
```

La duración es de 9.75 años; si la tasa baja al 3 % la renta pasa a tener un valor de $66,116, y si sube al 5 %, de $54,804.

Ejecútelo dentro de la carpeta `codigo/`. Los valores que siguen a cada flecha son los que debe imprimir, y coinciden con los del libro.

## La hoja de Excel

Las celdas amarillas con número azul son los datos que se pueden cambiar; todo lo demás son fórmulas. La pestaña *Leame* lo repite y da las fuentes.

- *Tabla*: tablas IESS-2020 de afiliados activos.
- *Hipotesis*: rendimiento medio y desviación estándar del fondo, y la persona. Los dos primeros son hipotéticos: cámbielos para ver cuánto pesan.
- *Sensibilidad*: valor y duración de una renta, y lo que cambia el valor cuando cambia la tasa (sección 10.1).
- *Normales*: 1,000 escenarios de 40 números normales estándar, uno por año. Son los primeros 1,000 de los 10,000 del libro (semilla 2027).
- *Retiro*: la persona que retira cada año una cantidad fija de su fondo (sección 10.4).
- *Cartera*: lo que cuesta una pensión en cada escenario cuando la cartera es grande (sección 10.5).

## Para tener en cuenta

- El programa sortea 10,000 escenarios con la semilla 2027; la hoja lleva los primeros 1,000.

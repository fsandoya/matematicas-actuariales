# Capítulo 7. Reservas matemáticas

## Qué hay para este capítulo

Programas, en `codigo/`:

- `cap07_numeros.py`: calcula todos los números y cuadros que imprime el capítulo.
- `cap07_figuras.py`: dibuja las figuras.
- `cap07_excel.py`: construye la hoja de cálculo.
- `cap07_figuras_excel.py`: dibuja la hoja como se ve en Excel y lee sus fórmulas.
- `cap07_comprobar.py`: recalcula la hoja con LibreOffice y la compara con Python.
- `cap07_pruebas.py`: repite los ejemplos y los problemas por una segunda vía.

Módulos que usan:

- `primas.py`: la clase `Poliza`: reservas hacia adelante y hacia atrás, resultado por fuentes y prueba de beneficio con reservas.

Datos, en `datos/`: `iess2020_activos.csv`.

Hoja de cálculo: `hojas/cap07_reservas.xlsx`.

## Rehacer las cuentas del capítulo

    ./regenerar.sh 07

Los números quedan en `numeros/cap07.tex`, uno por línea con su clave, y las figuras en `figuras/`. Cada paso también se puede ejecutar solo, dentro de `codigo/`: por ejemplo, `python3 cap07_numeros.py` rehace ese archivo.

## Un ejemplo para empezar

La reserva de prima pura del mismo temporal al final de los años 10 y 11:

```python
from mortalidad import iess2020
from primas import temporal

poliza = temporal(iess2020("h"), 40, 20, 0.04, 80_000)
reservas = poliza.reservas()                       # una por año, del 0 al 20
print(f"{reservas[10]:.2f} {reservas[11]:.2f}")    # → 1128.21 1181.70
```

Ejecútelo dentro de la carpeta `codigo/`. Los valores que siguen a cada flecha son los que debe imprimir, y coinciden con los del libro.

## La hoja de Excel

Las celdas amarillas con número azul son los datos que se pueden cambiar; todo lo demás son fórmulas. La pestaña *Leame* lo repite y da las fuentes.

- *Tabla*: tablas IESS-2020 de afiliados activos.
- *Poliza*: datos del seguro, sus primas y sus reservas al cabo de los años que se indiquen (secciones 7.1, 7.2, 7.4 y 7.6).
- *Calculo*: el detalle año por año, con la reserva vista hacia adelante y hacia atrás y las dos partes de la prima (sección 7.3).
- *Resultado*: lo que gana o pierde una cartera en un año, separado por fuentes (sección 7.5).
- *Beneficio*: la prueba de beneficio con reservas (sección 7.5).

## Para tener en cuenta

- Las primas se pagan al principio de cada año y la reserva se calcula al final, antes de cobrar la prima siguiente.

# Capítulo 8. Varias vidas

## Qué hay para este capítulo

Programas, en `codigo/`:

- `cap08_numeros.py`: calcula todos los números y cuadros que imprime el capítulo.
- `cap08_figuras.py`: dibuja las figuras.
- `cap08_excel.py`: construye la hoja de cálculo.
- `cap08_figuras_excel.py`: dibuja la hoja como se ve en Excel y lee sus fórmulas.
- `cap08_comprobar.py`: recalcula la hoja con LibreOffice y la compara con Python.
- `cap08_pruebas.py`: repite los ejemplos y los problemas por una segunda vía.

Módulos que usan:

- `dosvidas.py`: la clase `Pareja`: probabilidades, rentas y seguros sobre el estado conjunto y el último superviviente, reversión y choque común.

Datos, en `datos/`: `iess2020_activos.csv`.

Hoja de cálculo: `hojas/cap08_dos_vidas.xlsx`.

## Rehacer las cuentas del capítulo

    ./regenerar.sh 08

Los números quedan en `numeros/cap08.tex`, uno por línea con su clave, y las figuras en `figuras/`. Cada paso también se puede ejecutar solo, dentro de `codigo/`: por ejemplo, `python3 cap08_numeros.py` rehace ese archivo.

## Un ejemplo para empezar

La pareja del capítulo, ella de 65 años y él de 68, con $60,000:

```python
from dosvidas import Pareja
from mortalidad import iess2020

pareja = Pareja(iess2020("m"), 65, iess2020("h"), 68, 0.04)
print(f"{pareja.a('xy'):.3f} {pareja.a('u'):.3f}")           # → 10.277 15.790
print(f"{60_000 / (12 * pareja.am('u')):.2f}")               # → 326.12
```

Son la renta mientras vivan los dos, la renta mientras viva alguno y la pensión mensual que se paga mientras viva alguno de los dos.

Ejecútelo dentro de la carpeta `codigo/`. Los valores que siguen a cada flecha son los que debe imprimir, y coinciden con los del libro.

## La hoja de Excel

Las celdas amarillas con número azul son los datos que se pueden cambiar; todo lo demás son fórmulas. La pestaña *Leame* lo repite y da las fuentes.

- *Tabla*: tablas IESS-2020 de afiliados activos.
- *Pareja*: datos de las dos personas y resultados: rentas, pensiones, seguros, probabilidades y orden de los fallecimientos (secciones 8.1 a 8.6).
- *Calculo*: el detalle año por año, con la probabilidad de que viva cada una, las dos o alguna.

## Para tener en cuenta

- Con `eta=0` las dos vidas son independientes. Un valor mayor añade un choque común: `Pareja(..., eta=0.0005)`.

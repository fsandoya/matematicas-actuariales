# Capítulo 11. Práctica y regulación

## Qué hay para este capítulo

Programas, en `codigo/`:

- `cap11_numeros.py`: calcula todos los números y cuadros que imprime el capítulo.
- `cap11_figuras.py`: dibuja las figuras.
- `cap11_excel.py`: construye la hoja de cálculo.
- `cap11_figuras_excel.py`: dibuja la hoja como se ve en Excel y lee sus fórmulas.
- `cap11_comprobar.py`: recalcula la hoja con LibreOffice y la compara con Python.
- `cap11_pruebas.py`: repite los ejemplos y los problemas por una segunda vía.

Módulos que usan:

- `valoracion.py`: mejor estimación, ajuste del riesgo, margen de servicio contractual, capital de solvencia y margen de riesgo.
- `primas.py`: la póliza que se mide.

Datos, en `datos/`: `iess2020_activos.csv`. Las hipótesis, los choques y las correlaciones son hipotéticos y están al principio de `cap11_numeros.py`.

Hoja de cálculo: `hojas/cap11_practica.xlsx`.

## Rehacer las cuentas del capítulo

    ./regenerar.sh 11

Los números quedan en `numeros/cap11.tex`, uno por línea con su clave, y las figuras en `figuras/`. Cada paso también se puede ejecutar solo, dentro de `codigo/`: por ejemplo, `python3 cap11_numeros.py` rehace ese archivo.

## Un ejemplo para empezar

El temporal del caso medido con hipótesis actuales: mortalidad del 90 % de la tabla, ajuste del riesgo con un 10 % más de mortalidad y descuento al 5 %:

```python
from mortalidad import iess2020
from primas import Gastos, temporal
from valoracion import Medicion

poliza, gastos = temporal(iess2020("h"), 40, 20, 0.04, 80_000), Gastos()
medicion = Medicion(poliza, poliza.bruta(gastos), gastos, 0.90, 0.10, 0.05)
print(f"{-medicion.ME[0]:.0f} {medicion.AR[0]:.0f} {medicion.MSC[0]:.2f}")   # → 423 292 130.87
```

Por póliza emitida, la aseguradora espera ganar $423, de los que $292 son el ajuste del riesgo y $130.87 el margen de servicio contractual.

Ejecútelo dentro de la carpeta `codigo/`. Los valores que siguen a cada flecha son los que debe imprimir, y coinciden con los del libro.

## La hoja de Excel

Las celdas amarillas con número azul son los datos que se pueden cambiar; todo lo demás son fórmulas. La pestaña *Leame* lo repite y da las fuentes.

- *Tabla*: tablas IESS-2020 de afiliados activos.
- *Contrato*: un seguro temporal medido con hipótesis actuales: mejor estimación, ajuste del riesgo y margen de servicio contractual (secciones 11.2 y 11.3).
- *Medicion*: el detalle año por año de la hoja Contrato. No escriba aquí.
- *Capital*: una aseguradora con esos temporales y una cartera de rentas: capital de solvencia, margen de riesgo y ratio (sección 11.4).
- *Proyeccion*: el detalle año por año de la hoja Capital. No escriba aquí.
- *Experiencia*: fallecimientos ocurridos frente a esperados y la hipótesis que resulta (sección 11.5).

## Para tener en cuenta

- Los datos son hipotéticos y sirven para aprender el método: no son los de ninguna norma ni los de ninguna aseguradora.

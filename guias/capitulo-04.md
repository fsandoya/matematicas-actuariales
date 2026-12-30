# Capítulo 4. Seguros de vida

## Qué hay para este capítulo

Programas, en `codigo/`:

- `cap04_numeros.py`: calcula todos los números y cuadros que imprime el capítulo.
- `cap04_figuras.py`: dibuja las figuras.
- `cap04_excel.py`: construye la hoja de cálculo.
- `cap04_figuras_excel.py`: dibuja la hoja como se ve en Excel y lee sus fórmulas.
- `cap04_comprobar.py`: recalcula la hoja con LibreOffice y la compara con Python.
- `cap04_pruebas.py`: repite los ejemplos y los problemas por una segunda vía.

Módulos que usan:

- `seguros.py`: la clase `Valores`: seguros y rentas de $1 con una tabla y una tasa.
- `mortalidad.py`: tabla de mortalidad.

Datos, en `datos/`: `iess2020_activos.csv`.

Hoja de cálculo: `hojas/cap04_seguros.xlsx`.

## Rehacer las cuentas del capítulo

    ./regenerar.sh 04

Los números quedan en `numeros/cap04.tex`, uno por línea con su clave, y las figuras en `figuras/`. Cada paso también se puede ejecutar solo, dentro de `codigo/`: por ejemplo, `python3 cap04_numeros.py` rehace ese archivo.

## Un ejemplo para empezar

Las primas únicas de un capital de $80,000 para un hombre de 40 años, al 4 %:

```python
from mortalidad import iess2020
from seguros import Valores

V = Valores(iess2020("h"), 0.04)
print(f"{80_000 * V.A(40, 20):.0f}")               # → 3632
print(f"{80_000 * V.mixto(40, 20):.0f}")           # → 37439
print(f"{80_000 * V.A(40):.0f}")                   # → 18587
print(f"{V.E(20, 40):.5f}")                        # → 0.42258
```

Son el temporal a 20 años, el mixto a 20 años, la vida entera y el capital diferido de $1.

Ejecútelo dentro de la carpeta `codigo/`. Los valores que siguen a cada flecha son los que debe imprimir, y coinciden con los del libro.

## La hoja de Excel

Las celdas amarillas con número azul son los datos que se pueden cambiar; todo lo demás son fórmulas. La pestaña *Leame* lo repite y da las fuentes.

- *Tabla*: tablas IESS-2020 de afiliados activos.
- *Seguro*: prima única de cualquier seguro del capítulo y fondo de una cartera (secciones 4.2 y 4.6).
- *Calculo*: el detalle año por año que usa la hoja Seguro.
- *Valores*: valor de $1 para todas las edades, por recursión (sección 4.3).
- *Desgravamen*: saldo de un crédito, prima única y tasa anual equivalente (sección 4.5).
- *Grupo*: seguro de vida de un año para el personal de una empresa (problema R4.6).

## Para tener en cuenta

- La tasa técnica del 4 % es una hipótesis de trabajo; la sección 4.1 explica de dónde sale.

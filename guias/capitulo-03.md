# Capítulo 3. Estimación y proyección de la mortalidad

## Qué hay para este capítulo

Programas, en `codigo/`:

- `cap03_datos.py`: fabrica los datos ficticios del capítulo (ya están en `datos/`; no hace falta ejecutarlo).
- `cap03_modelos.py`: funciones del capítulo: años-persona, Kaplan–Meier, alisado de Whittaker y Lee–Carter.
- `cap03_numeros.py`: calcula todos los números y cuadros que imprime el capítulo.
- `cap03_figuras.py`: dibuja las figuras.
- `cap03_pruebas.py`: repite los ejemplos y los problemas por una segunda vía.

Módulos que usan:

- `mortalidad.py`: tabla de mortalidad.

Datos, en `datos/`: `fondo_simulado.csv`, `iess2020_activos.csv` y `onu_ecuador_e0_e65.csv`. Además, `cepal_ecuador_1950_2010.csv`, que no se incluye (véase `datos/LEAME.md`). Sin ese archivo `cap03_numeros.py` no puede ejecutarse, y `regenerar.sh` se salta el capítulo; las funciones de `cap03_modelos.py` sí se pueden usar, como en el ejemplo de abajo.

## Rehacer las cuentas del capítulo

    ./regenerar.sh 03

Los números quedan en `numeros/cap03.tex`, uno por línea con su clave, y las figuras en `figuras/`. Cada paso también se puede ejecutar solo, dentro de `codigo/`: por ejemplo, `python3 cap03_numeros.py` rehace ese archivo.

## Un ejemplo para empezar

El alisado de las tasas del fondo de pensiones con λ = 3,000:

```python
import numpy as np
from cap03_modelos import alisar, fondo

edad, expuestos, fallecimientos = fondo()
curva, parametros = alisar(fallecimientos, expuestos, 3_000)
print(f"{parametros:.1f}")                         # → 5.1
print(f"{1 - np.exp(-np.exp(curva[95 - 60])):.4f}")   # → 0.2056
```

La curva alisada usa unos cinco parámetros efectivos y da a los 95 años una probabilidad anual de 0.2056. Este ejemplo no necesita las tablas de la CEPAL.

Ejecútelo dentro de la carpeta `codigo/`. Los valores que siguen a cada flecha son los que debe imprimir, y coinciden con los del libro.

## Para tener en cuenta

- El fondo de pensiones es simulado: su mortalidad verdadera es el 90 % de la tabla IESS-2020 de hombres, y por eso el capítulo puede comparar cada estimación con la verdad.
- El capítulo no tiene hoja de Excel.

# Capítulo 9. Decrementos múltiples y modelos de varios estados

## Qué hay para este capítulo

Programas, en `codigo/`:

- `cap09_numeros.py`: calcula todos los números y cuadros que imprime el capítulo.
- `cap09_figuras.py`: dibuja las figuras.
- `cap09_excel.py`: construye la hoja de cálculo.
- `cap09_figuras_excel.py`: dibuja la hoja como se ve en Excel y lee sus fórmulas.
- `cap09_comprobar.py`: recalcula la hoja con LibreOffice y la compara con Python.
- `cap09_pruebas.py`: repite los ejemplos y los problemas por una segunda vía.

Módulos que usan:

- `estados.py`: tabla de decrementos múltiples, cadena de estados año por año y ecuaciones de Kolmogorov.

Datos, en `datos/`: `iess2020_activos.csv`. Las tasas de invalidez y de rotación son hipótesis del libro y están en `estados.py`.

Hoja de cálculo: `hojas/cap09_decrementos.xlsx`.

## Rehacer las cuentas del capítulo

    ./regenerar.sh 09

Los números quedan en `numeros/cap09.tex`, uno por línea con su clave, y las figuras en `figuras/`. Cada paso también se puede ejecutar solo, dentro de `codigo/`: por ejemplo, `python3 cap09_numeros.py` rehace ese archivo.

## Un ejemplo para empezar

Cómo saldrá de la empresa un trabajador de 45 años:

```python
from estados import Decrementos, tasa_invalidez, tasa_rotacion
from mortalidad import iess2020

causas = {"fal": iess2020("h").q, "inv": tasa_invalidez, "rot": tasa_rotacion}
tabla = Decrementos(causas, 45, 65)
print(f"{100 * tabla.tp(20, 45):.2f}")                       # → 51.44
print(" ".join(f"{100 * tabla.sale(j, 45):.2f}" for j in causas))   # → 8.28 4.98 35.30
```

Se jubila en la empresa con probabilidad del 51.44 %; las otras tres cifras son las probabilidades de salir por fallecimiento, por invalidez y por rotación.

Ejecútelo dentro de la carpeta `codigo/`. Los valores que siguen a cada flecha son los que debe imprimir, y coinciden con los del libro.

## La hoja de Excel

Las celdas amarillas con número azul son los datos que se pueden cambiar; todo lo demás son fórmulas. La pestaña *Leame* lo repite y da las fuentes.

- *Tabla*: tablas IESS-2020 de afiliados activos.
- *Hipotesis*: tasa técnica y tasas de invalidez y de rotación. Son hipótesis del libro, no tablas publicadas: cámbielas para ver cuánto pesan.
- *Trabajador*: salidas de la empresa y valor de las promesas del plan para una persona (secciones 9.1, 9.2 y 9.6).
- *Calculo*: la tabla de decrementos de esa persona, año por año.
- *Rentas*: renta vitalicia de una persona de la tabla y de una persona inválida, a cada edad, por recursión.
- *Estados*: el modelo activo, inválido, fallecido y la renta de invalidez (sección 9.4).
- *Continuo*: la enfermedad con recuperación, resuelta con pasos de un mes (sección 9.5).

## Para tener en cuenta

- Dentro de cada año las fuerzas de salida son constantes. Las pensiones mensuales usan la regla corta.

# Capítulo 12. Modelos de lenguaje en el trabajo actuarial

## Qué hay para este capítulo

Programas, en `codigo/`:

- `cap12_datos.py`: fabrica los datos ficticios del capítulo (ya están en `datos/`; no hace falta ejecutarlo).
- `cap12_numeros.py`: calcula todos los números y cuadros que imprime el capítulo.
- `cap12_figuras.py`: dibuja las figuras.
- `cap12_excel.py`: construye la hoja de cálculo.
- `cap12_figuras_excel.py`: dibuja la hoja como se ve en Excel y lee sus fórmulas.
- `cap12_comprobar.py`: recalcula la hoja con LibreOffice y la compara con Python.
- `cap12_pruebas.py`: repite los ejemplos y los problemas por una segunda vía.

Módulos que usan:

- `lenguaje.py`: matriz de confusión, márgenes de error, tamaño de muestra, proporción corregida, votación, índice kappa y similitud de textos.

Datos, en `datos/`: `avisos_sinteticos.csv`, ficticio.

Hoja de cálculo: `hojas/cap12_lenguaje.xlsx`.

## Rehacer las cuentas del capítulo

    ./regenerar.sh 12

Los números quedan en `numeros/cap12.tex`, uno por línea con su clave, y las figuras en `figuras/`. Cada paso también se puede ejecutar solo, dentro de `codigo/`: por ejemplo, `python3 cap12_numeros.py` rehace ese archivo.

## Un ejemplo para empezar

Cuántos avisos hay que revisar y cuánto ayuda repetir la pregunta:

```python
from lenguaje import mayoria, muestra_necesaria

print(muestra_necesaria(0.90, 0.03))               # → 385
print(f"{100 * mayoria(0.9, 3):.1f} {100 * mayoria(0.9, 5):.1f}")   # → 97.2 99.1
```

Con una exactitud cercana al 90 % y un margen de 3 puntos hay que revisar 385 avisos. Si cada respuesta acierta con probabilidad 0.9 y las respuestas son independientes, la mayoría de tres acierta el 97.2 % de las veces y la de cinco, el 99.1 %.

Ejecútelo dentro de la carpeta `codigo/`. Los valores que siguen a cada flecha son los que debe imprimir, y coinciden con los del libro.

## La hoja de Excel

Las celdas amarillas con número azul son los datos que se pueden cambiar; todo lo demás son fórmulas. La pestaña *Leame* lo repite y da las fuentes.

- *Avisos*: 600 avisos sintéticos de accidentes de trabajo, con la referencia (lo que anotaría una persona) y las respuestas de un extractor.
- *Validacion*: matriz de confusión, tasas, margen de error y proporción corregida (secciones 12.2 y 12.3).
- *Muestra*: cuántos avisos hay que revisar y qué se sabe cuando no aparece ningún error (sección 12.3).
- *Votacion*: repetir la pregunta, votar y usar el desacuerdo como alarma; índice kappa (sección 12.4).
- *Temperatura*: de las puntuaciones de un modelo a las probabilidades de sus respuestas (sección 12.1).
- *RAG*: similitud entre una pregunta y las ocho cláusulas de una póliza, que es la búsqueda con la que empieza RAG (sección 12.5).

## Para tener en cuenta

- Ninguna cifra del capítulo sale de un modelo de lenguaje real. Para medir uno, entréguele la columna `texto` de `datos/avisos_sinteticos.csv`, guarde sus respuestas y valídelas con `lenguaje.py` o pegándolas en las columnas H a L de la hoja *Avisos*.

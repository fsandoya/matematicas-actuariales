# Capítulo 2. Modelos de supervivencia y tablas de mortalidad

## Qué hay para este capítulo

Programas, en `codigo/`:

- `cap02_ajuste.py`: ajuste de las leyes de Gompertz y Makeham por máxima verosimilitud.
- `cap02_numeros.py`: calcula todos los números y cuadros que imprime el capítulo.
- `cap02_figuras.py`: dibuja las figuras.
- `cap02_excel.py`: construye la hoja de cálculo.
- `cap02_figuras_excel.py`: dibuja la hoja como se ve en Excel y lee sus fórmulas.
- `cap02_comprobar.py`: recalcula la hoja con LibreOffice y la compara con Python.
- `cap02_pruebas.py`: repite los ejemplos y los problemas por una segunda vía.

Módulos que usan:

- `mortalidad.py`: la clase `Tabla` (supervivientes, probabilidades, esperanzas de vida) y la lectura de la tabla IESS-2020.

Datos, en `datos/`: `iess2020_activos.csv`. La figura de la fuerza de mortalidad de la población y un problema usan además `cepal2010_ecuador.csv`, que no se incluye (véase `datos/LEAME.md`): sin él, los programas omiten esas dos cosas y calculan todo lo demás.

Hoja de cálculo: `hojas/cap02_supervivencia.xlsx`.

## Rehacer las cuentas del capítulo

    ./regenerar.sh 02

Los números quedan en `numeros/cap02.tex`, uno por línea con su clave, y las figuras en `figuras/`. Cada paso también se puede ejecutar solo, dentro de `codigo/`: por ejemplo, `python3 cap02_numeros.py` rehace ese archivo.

## Un ejemplo para empezar

Probabilidades y esperanzas de vida con la tabla IESS-2020:

```python
from mortalidad import iess2020

H, M = iess2020("h"), iess2020("m")
print(H.q(40))                                     # → 0.00178221
print(f"{H.tpx(20, 40):.4f}")                      # → 0.9259
print(f"{H.e0(35):.2f} {M.e0(65):.2f}")            # → 44.71 21.49
print(f"{H.diferida(30, 5, 35):.4f}")              # → 0.0767
```

Son la probabilidad anual de fallecimiento de un hombre de 40 años, la de que llegue vivo a los 60, las esperanzas de vida completas de un hombre de 35 y de una mujer de 65, y la probabilidad de que un hombre de 35 fallezca entre los 65 y los 70.

Ejecútelo dentro de la carpeta `codigo/`. Los valores que siguen a cada flecha son los que debe imprimir, y coinciden con los del libro.

## La hoja de Excel

Las celdas amarillas con número azul son los datos que se pueden cambiar; todo lo demás son fórmulas. La pestaña *Leame* lo repite y da las fuentes.

- *Tabla*: tablas IESS-2020 de afiliados activos y columnas derivadas (secciones 2.3 a 2.5).
- *Calculadora*: probabilidades, esperanza de vida y número de supervivientes de un grupo.
- *Grupo*: jubilados esperados de una empresa con personal de varias edades (secciones 2.3 y 2.5).
- *Actualizacion*: comparación entre fallecimientos observados y esperados (sección 2.3).
- *Fracciones*: las dos hipótesis para edades no enteras (sección 2.6).
- *Leyes*: comparación de la tabla con las leyes de Gompertz y Makeham (sección 2.7).
- *Empresas*: ley de Lomax con parámetros hipotéticos (sección 2.8).

## Para tener en cuenta

- Toda la tabla sale de las probabilidades $q_x$ publicadas por el IESS; las demás columnas se calculan con fallecimientos uniformes en cada año de edad.
- El número de trabajadores de la empresa del caso (180 hombres y 220 mujeres, por edades) está en `cap02_numeros.py` con el nombre `GRUPO`, y lo usan los capítulos 4 a 9.

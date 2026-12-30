# Capítulo 5. Rentas de supervivencia

## Qué hay para este capítulo

Programas, en `codigo/`:

- `cap05_numeros.py`: calcula todos los números y cuadros que imprime el capítulo.
- `cap05_figuras.py`: dibuja las figuras.
- `cap05_excel.py`: construye la hoja de cálculo.
- `cap05_figuras_excel.py`: dibuja la hoja como se ve en Excel y lee sus fórmulas.
- `cap05_comprobar.py`: recalcula la hoja con LibreOffice y la compara con Python.
- `cap05_pruebas.py`: repite los ejemplos y los problemas por una segunda vía.

Módulos que usan:

- `seguros.py`: la clase `Valores`: rentas anuales y fraccionadas, regla corta, Woolhouse.
- `mortalidad.py`: tabla de mortalidad.

Datos, en `datos/`: `iess2020_activos.csv`.

Hoja de cálculo: `hojas/cap05_rentas.xlsx`.

## Rehacer las cuentas del capítulo

    ./regenerar.sh 05

Los números quedan en `numeros/cap05.tex`, uno por línea con su clave, y las figuras en `figuras/`. Cada paso también se puede ejecutar solo, dentro de `codigo/`: por ejemplo, `python3 cap05_numeros.py` rehace ese archivo.

## Un ejemplo para empezar

La pensión mensual que compra una mujer de 65 años con $60,000:

```python
from mortalidad import iess2020
from seguros import Valores

V = Valores(iess2020("m"), 0.04)
renta = V.af(65, veces=12)                         # $1 al año en doce pagos, con la regla corta
print(f"{renta:.4f}")                              # → 13.8121
print(f"{60_000 / renta / 12:.2f}")                # → 362.00
```

Ejecútelo dentro de la carpeta `codigo/`. Los valores que siguen a cada flecha son los que debe imprimir, y coinciden con los del libro.

## La hoja de Excel

Las celdas amarillas con número azul son los datos que se pueden cambiar; todo lo demás son fórmulas. La pestaña *Leame* lo repite y da las fuentes.

- *Tabla*: tablas IESS-2020 de afiliados activos.
- *Renta*: valor de cualquier renta del capítulo y pago que se compra con un capital (secciones 5.1 a 5.4).
- *Calculo*: el detalle año por año que usa la hoja Renta.
- *Valores*: renta vitalicia de $1 para todas las edades, por recursión, y crédito de mortalidad (sección 5.2).
- *Retiro*: cuánto dura un capital propio y retiro programado (sección 5.5 y problema R5.8).
- *Conmutacion*: los símbolos D, N, C y M (sección 5.6).
- *Empresa*: valor de las pensiones prometidas a un grupo, con mejora de la mortalidad (problema R5.7).

## Para tener en cuenta

- Los pagos de varias veces al año se valoran con la regla corta de la sección 5.3: restar 11/24 a la renta anual anticipada cuando los pagos son mensuales.

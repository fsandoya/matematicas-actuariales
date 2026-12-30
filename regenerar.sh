#!/bin/bash
# Rehace los números, cuadros, figuras y hojas de cálculo de los capítulos indicados (sin argumentos, todos)
# y repite sus comprobaciones. Se detiene en el primer error.
#   ./regenerar.sh          todos los capítulos
#   ./regenerar.sh 04 05    solo los capítulos 4 y 5
cd "$(dirname "$0")/codigo" || exit 1
for c in ${@:-01 02 03 04 05 06 07 08 09 10 11 12 13}; do
  if [ "$c" = "03" ] && [ ! -f ../datos/cepal_ecuador_1950_2010.csv ]; then
    echo "capítulo 03: se omite, porque faltan las tablas de la CEPAL (véase datos/LEAME.md)"
    continue
  fi
  for paso in numeros figuras excel figuras_excel comprobar pruebas; do
    if [ -f "cap${c}_$paso.py" ]; then
      python3 "cap${c}_$paso.py" > /dev/null && echo "capítulo $c: $paso, bien" || { echo "capítulo $c: $paso, ERROR"; exit 1; }
    fi
  done
done

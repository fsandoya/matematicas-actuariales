"""Ejecuta el ejemplo de cada guía y comprueba que imprime los valores anunciados tras cada flecha.

    python3 guias/probar_guias.py
"""
import re
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
fallos = 0
for guia in sorted((RAIZ / "guias").glob("capitulo-*.md")):
    for bloque in re.findall(r"```python\n(.*?)```", guia.read_text(encoding="utf-8"), re.S):
        esperado = [linea.split("# →")[1].strip() for linea in bloque.splitlines() if "# →" in linea]
        salida = subprocess.run([sys.executable, "-c", bloque], cwd=RAIZ / "codigo", capture_output=True, text=True)
        obtenido = salida.stdout.strip().splitlines()
        if salida.returncode or obtenido != esperado:
            fallos += 1
            print(f"{guia.name}: ERROR\n  esperado {esperado}\n  obtenido {obtenido}\n{salida.stderr[-400:]}")
        else:
            print(f"{guia.name}: bien ({len(esperado)} valores)")
sys.exit(1 if fallos else 0)

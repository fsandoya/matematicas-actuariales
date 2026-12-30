# Datos

Los programas leen estos archivos y no descargan nada de internet. Todos son CSV con coma como separador y punto decimal.

## Datos de fuentes públicas

| Archivo | Contenido | Fuente y condiciones |
|---|---|---|
| `iess2020_activos.csv` | Tablas de mortalidad IESS-2020 de afiliados activos, edades 15 a 105. Columnas: `x`, `qx_h` y `lx_h` (hombres), `qx_m` y `lx_m` (mujeres). | IESS, *Tablas de Mortalidad para el Instituto Ecuatoriano de Seguridad Social (IESS)*, Dirección Actuarial, de Investigación y Estadística; período de observación 2012 a 2020. Documento público del IESS; se reproduce citando la fuente. |
| `onu_ecuador_e0_e65.csv` | Ecuador, 1950 a 2023: esperanza de vida al nacer (`e0`) y edad a la que se espera que fallezca quien ha cumplido 65 años (`edad_65`). | Naciones Unidas, *World Population Prospects 2024*, a través de Our World in Data (“Life expectancy at different ages”). Licencia Creative Commons Atribución: CC BY 3.0 IGO la de Naciones Unidas y CC BY 4.0 la de Our World in Data. |

## Datos ficticios, fabricados por los programas del libro

Ninguno describe a personas, empresas ni carteras reales. Cada uno sale de un programa de `codigo/` con una semilla fija, de modo que siempre resulta el mismo archivo.

| Archivo | Contenido | Programa |
|---|---|---|
| `fondo_simulado.csv` | Fondo de pensiones del capítulo 3: años-persona y fallecimientos por edad, de 60 a 95 años. | `cap03_datos.py` |
| `avisos_sinteticos.csv` | Los 600 avisos de accidentes de trabajo del capítulo 12, con lo que anotaría una persona y cuatro series de respuestas de un extractor. Las respuestas no salen de ningún modelo de lenguaje: llevan errores sembrados a propósito. | `cap12_datos.py` |
| `vehiculos_polizas.csv`, `vehiculos_siniestros.csv` | Cartera de 20,000 pólizas de vehículos del capítulo 13: siniestros de cada póliza en 2025 y 2026 y cuantía de cada siniestro de 2026. | `cap13_datos.py` |
| `triangulo_rc.csv` | Pagos de seis años de un ramo de responsabilidad civil, en miles de dólares; los pagos futuros están marcados como no conocidos. | `cap13_datos.py` |
| `flotas.csv` | Costo por vehículo de ocho flotas durante cinco años. | `cap13_datos.py` |

Quien quiera medir un modelo de lenguaje real puede darle la columna `texto` de `avisos_sinteticos.csv` y validar sus respuestas con `lenguaje.py` o con la hoja `cap12_lenguaje.xlsx`.

## Datos que no están aquí: las tablas de la CEPAL

La figura 2.2 y el problema 2.21 del capítulo 2, y la proyección de la mortalidad del capítulo 3, usan las tablas abreviadas de mortalidad de Ecuador de la CEPAL:

> CEPAL (2017). *Observatorio Demográfico de América Latina y el Caribe 2017: Tablas de mortalidad* (LC/PUB.2017/20-P). Comisión Económica para América Latina y el Caribe. https://www.cepal.org/es/publicaciones/42361-observatorio-demografico-america-latina-caribe-2017-tablas-mortalidad

La CEPAL permite descargar sus publicaciones para uso personal, pero no redistribuirlas sin su autorización. Por eso los dos archivos siguientes no se incluyen. Sin ellos, los programas del capítulo 2 omiten esa figura y las cifras de ese problema y hacen todo lo demás; los del capítulo 3 (`cap03_numeros.py`, `cap03_figuras.py` y `cap03_pruebas.py`) se detienen y dicen qué archivo falta, y `regenerar.sh` se salta ese capítulo con un aviso. Los demás capítulos no los necesitan.

Para rehacer esas cuentas, copie de la publicación las tablas de Ecuador y guárdelas en esta carpeta con estos nombres y columnas:

- `cepal2010_ecuador.csv`: tabla de 2010. Columnas `x`, `lx_h`, `lx_m`: edad inicial de cada grupo (0, 1, 5, 10, …, 100) y supervivientes de hombres y de mujeres, con raíz 100,000. Son 22 filas.
- `cepal_ecuador_1950_2010.csv`: tablas de 1950, 1960, 1970, 1980, 1990, 2000 y 2010. Columnas `anio`, `sexo` (`h` o `m`), `x` (las mismas 22 edades), `m` (tasa central de mortalidad del grupo), `q` (probabilidad de fallecer en el grupo), `l` (supervivientes al empezar el grupo) y `e` (esperanza de vida a esa edad). Son 308 filas.

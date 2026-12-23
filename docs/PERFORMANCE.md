# Rendimiento · referencia de CPU26

[Captura resumida de los 11 bloques](reference/cpu26-mccarran.csv) · Pixel 7, Camp McCarran, sesión 1797925549. El barrido se hizo antes de añadir el botón táctil. Cada bloque medido agrupa diez ventanas. Estos datos sirven como referencia histórica.

| Bloque | Configuración | FPS | CPU ms/cuadro | p95 ms | Superficie °C | Batería °C | Potencia media W |
|---|---|---:|---:|---:|---:|---:|---:|
| 0 | W0 inicial | 29,99 | 44,66 | 38,27 | 35,98 | 31,59 | 3,67 |
| 1 | Descriptores | 29,95 | 45,01 | 38,52 | 36,71 | 32,00 | 3,79 |
| 8 | CPU + Vulkan | 29,98 | 52,29 | 38,55 | 40,16 | 35,00 | 3,85 |
| 9 | Todas | 29,99 | 54,17 | 38,26 | 40,54 | 35,34 | 3,96 |
| 10 | W0 final | 29,99 | 56,82 | 38,77 | 40,55 | 35,61 | 3,56 |

El mismo W0 consumió un 27,2 % más de tiempo de CPU por cuadro al final. El tope registrado pasó de 2850 a unos 2312 MHz. La escena y el estado térmico pueden influir. Este barrido no establece que el modo 87 cueste más a igualdad de condiciones ni que W0 sea el más eficiente energéticamente.

- **CPU** suma tiempo de hilos del proceso por cuadro. Puede superar 33,33 ms a 30 FPS porque los hilos trabajan en paralelo. Mantener separado el tiempo real de presentación.
- **p95** describe la cola de tiempos de cuadro. El promedio de percentiles por ventana no equivale al percentil global. Para combinar FPS, dividir los cuadros por la duración total.
- **Potencia** representa el consumo del dispositivo. Con corriente en µA y voltaje en µV, usar `abs(I × V) / 10¹²` en descarga. Para estimar julios por cuadro dividir vatios por FPS del mismo tramo. No mezclar potencia media del CSV histórico con la mediana de compare26.py.
- **Temperatura** distingue superficie, batería y sensores internos. Un dato de superficie no es temperatura del chip. Registrar cambios de límite junto con frecuencias observadas.
- **Perfilado** separar las ventanas con instrumentación. Los tiempos de funciones son inclusivos y se solapan. Evitar sumarlos o convertir las entradas PGO en milisegundos.

[Protocolo de la siguiente medición](BENCHMARK_PROTOCOL.md) · [Análisis anterior de 30 FPS](research/diagnostics/CPU_30FPS_PIXEL7.md).

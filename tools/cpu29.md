# Fase 3.2 · CPU29 A–E

Compilar con `python tools/build26-next.py --cpu29` sobre el árbol alpha1 y empaquetar con startup/package.ps1, -NativeBuild .work/alpha1/cpu29 -CacheExperiment -Phase5. Mantener los parches de CPU28 y W0, sin PGO. El selector guarda la elección por separado y empieza en A.

|Modo acumulativo|Cambio|Qué verificar|
|---|---|---|
|A|Control con contadores comunes|Llamadas con native a cero|
|B|416870 y 439EF0, asignar y restar vectores|Registros, pila de coma flotante y destino|
|C|A7F3F0, unir esferas|Resultado frente al original. Se conserva la raíz del motor|
|D|AA6DB0, buscar página libre desde AA6ACE|Primer índice válido, bloques NEON de ocho y cola escalar|
|E|A5DBE0, recorrer hijos en OnVisible|Releer tabla y entrada en muestras, conservar despacho A59E00 y retomar en el índice actual si se interrumpe|

Se comprueban rangos y alineación. Esto no garantiza la vida de cada objeto. Si una entrada queda fuera de las condiciones admitidas se conserva la ruta original. Una discrepancia deshabilita esa optimización durante el proceso. Se seleccionan las primeras 16 llamadas por hilo y después una de cada 1021 para comprobación. E evita repetir efectos y no comprueba toda la escena contra una segunda ejecución.

## Prueba en Camp McCarran

Usar el mismo guardado, cámara fija, 720p y límite de 30 FPS. Empezar a temperatura similar sin refrigeración externa. Relanzar por modo. Excluir menús y carga. Comparar CPU por fotograma, tiempos p95, frecuencias y temperatura en frío y a los 5 minutos. Repetir A al final tras enfriar. Detener el avance si hay discrepancias, gráficos incorrectos o cierres.

Extraer `/sdcard/New Vegas/port/cpu29.tsv` y ejecutar `python tools/report29.py cpu29.tsv --first 3 --last 8` ajustando las ventanas al tramo jugado. Cinco filas por ventana. Los contadores concurrentes pueden cruzar límites de ventana.

- calls cuenta entradas, native las completadas por la ruta nueva y fallback las activas sin completar fuera del muestreo de comprobación. No tienen por qué sumar el total.
- checks cuenta comparaciones, por hijo en E. mismatch y off indican divergencias y desactivación. partial indica continuación en el bucle original.
- work y groups cuentan posiciones examinadas y bloques NEON en D, visitas y despachos con hijo en E.
- samples y cpu_ns miden tiempo de CPU del hilo cada 509 entradas salvo comprobaciones. Incluyen lectura del reloj y llamadas anidadas. No sumar tiempos entre rutas.

Pruebas aisladas en Pixel 7 con tests/cpu29-check.py, 20 000 casos por función con raíz y despacho simulados, 4560 casos de primera coincidencia, límite de página, selección de modos y fallo inyectado. Pendiente validar el motor real.

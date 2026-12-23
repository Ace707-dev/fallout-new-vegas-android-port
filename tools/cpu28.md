# CPU28 · Comparación de estabilidad en Camp McCarran

El selector de CPU28 es independiente del de CPU27. Ambas opciones ejecutan W con máscara cero, perfil ligero y protecciones idénticas. Al iniciar el juego, SDL carga una sola biblioteca de motor en el proceso de juego.

| Configuración | Biblioteca | Perfil de LLVM | Registro |
|---|---|---|---|
| A · Sin PGO | libcontrol28.so | Ninguno | FNV28 variant=A-noPGO |
| B · Con PGO | libmain.so | Sesión de entrenamiento CPU27, 13 unidades | FNV28 variant=B-PGO |

La instrumentación de entrenamiento está desactivada. Los cambios en el flujo de las funciones protegidas pueden invalidar sus perfiles individuales. Los resultados describen el conjunto de la compilación.

## Diagnóstico

Los dos fallos de entrada a McCarran de CPU27 se originaron durante la destrucción del grafo de portales. En la cadena C5ACAB → 87D49A se registran los límites del arreglo durante RemoveAll. El destructor de NiPointer comprueba el valor final que iba a pasar a DecRefCount, únicamente en las posiciones de ese arreglo. El viaje rápido falló en 713EA2 → A59C60. Se validan objeto, tabla y destino antes de cada llamada virtual de esta ruta.

Consultar New Vegas/port/log.txt y log.previous.txt. Los informes de cierre se archivan al iniciar la sesión siguiente. Buscar FNV28 reject y FNV28 counters. Se registran los primeros ocho rechazos por tipo y después las potencias de dos. El volcado de cierre incluye el total por tipo.

| kind | Decisión |
|---|---|
| 0 | Base, tamaño o capacidad incoherentes. Se evita recorrer y liberar ese arreglo. |
| 1 | Referencia baja, desalineada, en código o desbordada. Se omite el decremento de ese elemento. |
| 2 | Objeto, tabla o destino de actualización del modelo de interfaz inválido. |
| 3 | Fallo equivalente en la actualización del objeto asociado. |

Los filtros no demuestran que un objeto alineado siga vivo. Saltarse un arreglo inválido puede retener memoria y omitir una actualización visual puede dejar un modelo desactualizado. Investigar el origen de los datos a partir de los registros antes de promover la variante.

## Reproducción

Usar el mismo guardado anterior a McCarran. Primero A, viaje rápido y entrada a pie, recargando desde el mismo punto para cada ruta. Después cerrar el juego, elegir B y repetir. Conservar el registro de cada sesión antes de iniciar dos sesiones más. Comparar por separado cada ruta y variante, incluso si no hubo cierres.

## Compilación

    python -B tools/build26-next.py --cpu28 --profile RUTA_AL_PERFIL.profdata

Usar startup/package.ps1 con las opciones habituales de CPU27 y -CacheExperiment -Phase5 -NativeBuild .work/alpha1/cpu28. El generador crea los dos binarios a partir de los mismos fuentes temporales antes de restaurarlos.

    python -B tests/package28-check.py RUTA_AL_DIRECTORIO_BIN_DEL_NDK
    python -B tests/guard28-check.py .work/alpha1/gen

La segunda orden emite el código C para la prueba aislada ARM64. Compilar con las rutas de inclusión del runtime, gen y tools. Usar el mismo NDK y las opciones de tests/phase012-check.c. Para analizar los informes locales ejecutar python -B tools/diagnose26.py CARPETA.

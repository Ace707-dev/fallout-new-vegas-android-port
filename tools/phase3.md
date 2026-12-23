# Fase 3 · NiTransform en ARM64 y perfil ligero

## APK experimental cpu20

La APK New Vegas CPU S-T mantiene A–S e incorpora T. La primera selección de esta variante es T con perfil ligero activo. Sus preferencias se guardan aparte de cpu19. La Alpha conserva su propio paquete. La variante T usa las rutas de S, incluida la configuración de núcleos, y añade el producto de dos transformaciones en ARM64.

## Prueba en Camp McCarran

1. Cargar la misma partida y fijar la cámara. Mantener la misma refrigeración, brillo y límite de FPS en cada sesión.
2. Registrar entre cinco y diez minutos con T. Salir al launcher, esperar a condiciones térmicas comparables y repetir con S en esta misma APK. Repetir en orden inverso si hay diferencias pequeñas.
3. Comparar las ventanas de control para FPS, P95 y CPU. Excluir cargas y menús. Cruzar por estado térmico y por frecuencias antes de atribuir el cambio a T.
4. Verificar que t_native y t_checks avanzan, que t_disabled sigue en 0 y que las animaciones, objetos y luces permanecen estables. Si se desactiva, conservar los registros y volver a S en el siguiente arranque.
5. Para jugar sin mediciones detalladas, apagar el perfilador. Los contadores del experimento en cache-experiment.log siguen activos.

## Implementación

El decomp en `src/gamebryo2.2/corelibs/nimain/console/nimatrix3.inl` identifica 0062C250 con confianza baja en el símbolo. La función recompilada en exe_11.c confirma la composición de matrices, la multiplicación de escalas y la rotación, escalado y suma de la traslación. El código nuevo conserva el orden de las operaciones con productos intermedios en doble precisión, sin contracción FMA, y conversiones a float en los puntos observados.

Los operandos se copian antes de escribir el destino para permitir entradas solapadas. Se mantienen los registros de salida y las dos posiciones temporales de x87. La ruta nativa omite los temporales de la pila del código original. Se delegan al original los casos de dirección inversa, rangos anómalos, solapamiento con la pila temporal, desalineación y valores no finitos. Estos controles no garantizan que una dirección esté mapeada.

En cada hilo se verifica el inicio de las primeras 16 operaciones elegibles y después una de cada 2048. Estas llamadas devuelven la salida original. Una diferencia de registros, x87 o los 52 bytes de resultado desactiva la optimización en todo el proceso. Los contadores de 300 cuadros se leen en cache-experiment.log. t_native cuenta ejecuciones nativas, t_checks las verificadas, t_fallback las delegadas por protección y t_disabled indica desactivación.

## Perfil ligero

Se mantienen las 32 direcciones de la primera configuración. En seis de cada 600 cuadros se cuentan las llamadas y se cronometra aproximadamente una de cada 128 mediante selección pseudoaleatoria por hilo. El tiempo es inclusivo. Las funciones hijas pueden estar contabilizadas en el tiempo del padre. No sumar las filas. El reloj de CPU por hilo se calibra al iniciar la sesión. Para funciones tan cortas como la multiplicación NEON puede dominar el coste del reloj. Se dejan sin estimación las diferencias no positivas. El resultado aislado y los FPS de control son necesarios para interpretar los cambios.

El fichero functions-v3.tsv usa W para la ventana, L para cada hilo y dirección con entradas, muestras cronometradas y nanosegundos inclusivos, y E para el cierre. El informe omite bloques incompletos. Las ventanas con pérdidas se excluyen de las estimaciones por función. Las métricas de CPU por hilo siguen en cpu-threads-T.tsv o cpu-threads-S.tsv.

## Reproducción desde la raíz del repositorio

    python -X utf8 -B tools/build-phase2.py --phase3
    ./startup/package.ps1 -Jdk $env:JAVA_HOME -Source .work/alpha1/Skyrim_Android -NativeBuild .work/alpha1/phase3-build -CacheExperiment -Phase3 -KeyStore ../new-vegas-local/apk-build/debug.keystore
    python -X utf8 -B tests/phase3-report-check.py

Para generar el informe crear una carpeta local y copiar ambos registros de la misma sesión.

    adb pull "/sdcard/New Vegas/port/functions-v3.tsv" ../new-vegas-local/functions-v3.tsv
    adb pull "/sdcard/New Vegas/port/cache-experiment.log" ../new-vegas-local/cache-experiment.log
    python -X utf8 -B tools/phase3-report.py ../new-vegas-local/functions-v3.tsv

Se admiten --session, --first, --last y --out. El análisis genera report.md, windows.csv e inclusive.csv. Para consultar los contadores con el perfil apagado utilizar tools/render-report.py con --mode T.

## Evidencia aislada en Pixel 7

- tests/transform-extract.py y tests/transform-test.h compararon 100.000 casos contra las funciones recompiladas, con 99.936 salidas nativas y 64 comprobaciones. Coincidieron los resultados y el estado CPU. También se comprobaron las protecciones de dirección inversa, solapamiento con pila y NaN.
- Cuatro bloques por modo, cada uno con 150.000 productos sobre operandos fijos. S registró 328,60, 334,49, 338,75 y 348,28 ns por llamada. T registró 36,33, 36,28, 38,11 y 38,05 ns. Las medianas fueron 336,62 y 37,19 ns.
- tests/phase3-check.c en compilaciones con y sin NV_FP_LIGHT registró 7,657 y 3,773 ms frente a 84,571 y 39,594 ms en 48.000 entradas del hilo principal. Se incluye el trabajo sintético. Este ensayo no representa una escena del juego.
- Pendiente medir FPS, consumo y estabilidad con partida real en Camp McCarran. El perfil anterior de cpu19 introducía tirones y no sirve para atribuir una mejora de FPS entre versiones.

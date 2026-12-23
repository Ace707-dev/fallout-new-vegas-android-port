# CPU22 · Visibilidad y esperas en T, U y V

New Vegas CPU T-V inicia en V y conserva la selección posterior en phase4LoopMode. U acelera WhichSide. V integra el bucle simple de seis planos de DoCulling, mantiene los filtros iniciales, el recorrido virtual y la restauración de la máscara. Los volúmenes compuestos conservan el flujo de U. No cambia la resolución.

Las primeras 32 visitas elegibles por hilo y una de cada 1.024 posteriores comparan la máscara y el estado CPU completo al salir del bucle antes de la llamada virtual. En esas visitas prevalece el original. Una discrepancia desactiva el bucle hasta reiniciar. Direcciones dudosas, datos no finitos, radio no positivo o cambios de puntero observados delegan al recorrido anterior. Las validaciones no garantizan que la memoria siga mapeada.

V añade seis columnas al final de cada fila de visibility-v4.tsv. Son bucles nativos, planos integrados, controles contra el original, retornos al recorrido anterior, discrepancias y desactivación. El contador de planos integrados ya está incluido en el total de planos nativos. No sumar ambos. Comparar V con U en una cámara fija a igual resolución y temperatura.

## Uso

Comparar U y V con la misma cámara, alimentación, refrigeración y límites de frecuencia. Registrar la ventana donde termina la carga. Los indicadores de U se escriben incluso con el perfil ligero apagado. Las ventanas son de 300 presentaciones. Para analizar desde la raíz del repositorio con una carpeta de captura existente

    adb pull "/sdcard/New Vegas/port/visibility-v4.tsv" ../new-vegas-local/phase4/
    adb pull "/sdcard/New Vegas/port/cache-experiment.log" ../new-vegas-local/phase4/
    adb pull "/sdcard/New Vegas/port/cpu-threads-V.tsv" ../new-vegas-local/phase4/
    python -X utf8 -B tools/phase4-report.py ../new-vegas-local/phase4/visibility-v4.tsv --first 3 --last 10
    python -X utf8 -B tools/thread-report.py ../new-vegas-local/phase4/cpu-threads-V.tsv --first 2 --last 10

El primer analizador usa la sesión más reciente o --session. Excluye ventanas ambiguas, que pueden aparecer con varias fuentes de presentación durante la carga. El segundo usa cortes acumulados. Usar el corte anterior al primer bloque. Guardar cpu-threads-V.tsv antes de reiniciar U porque se reinicia por sesión.

## Significado de los datos

- Cada línea V guarda sesión, ventana, modo, máscara decimal, cambios del principal, doce contadores de planos, ocho contadores de objetos, comprobaciones, retornos al original, desactivación y cuatro grupos de espera. El CSV conserva los totales de cada ventana. El resumen calcula valores por cuadro.
- Los planos se agrupan por retorno en simple, compuesto, multivolumen y otros. Cada ruta distingue intersección, dentro y fuera. En A694E0 se cuentan entradas, descartes y aceptaciones con o sin planos pendientes. Una entrada sin volumen o con radio cero no avanza al bucle. En C491A0 se registra el resultado booleano. Las cifras describen visitas, no objetos únicos ni dibujos efectivos.
- En U, las primeras 32 operaciones elegibles por hilo y después una de cada 1.024 ejecutan el original y comparan el estado CPU completo. Ante una diferencia se conserva la salida original y se desactiva la sustitución hasta reiniciar. Los controles validan rango, alineación, solapamiento de pila, estado de dirección, radio y valores finitos. Delegar al original no garantiza que una dirección esté mapeada. Los temporales de pila inactivos no se comparan.
- En log.txt, FNV-U worker identifica el destino virtual de AA64D0. FNV-U affinity indica cambios de máscara entre cortes de 300 presentaciones. FNV-U mask mide cambios del principal cada 30 presentaciones y muestra las máscaras en hexadecimal. La máscara permite núcleos, no acredita ejecución en ellos. Las transiciones más cortas pueden pasar inadvertidas. No se fuerza una nueva afinidad.
- Se mide tiempo de pared en el hilo principal para 8C7990, 8C7490 y 8C80D0. Manager incluye completion. No sumar ambos tiempos. Las esperas pthread_cond_wait y timedwait de wait_objects se atribuyen al contexto más interno o a other, con recuento, duración y pico. Incluyen la recuperación del mutex y posibles retrasos de planificación. No cubren todos los bloqueos del motor. last_pc es el último retorno observado por grupo.
- Los contadores son globales y se vacían por ventana. En los límites una operación simultánea puede atribuirse a la ventana adyacente. Usar varias ventanas. La estadística de espera del planificador procede por separado de schedstat.

## Compilación y pruebas

    python -X utf8 -B tools/build-phase2.py --phase4
    ./startup/package.ps1 -Jdk $env:JAVA_HOME -Source .work/alpha1/Skyrim_Android -NativeBuild .work/alpha1/phase4-build -CacheExperiment -Phase4 -KeyStore ../new-vegas-local/apk-build/debug.keystore

Con el árbol ya restaurado, generar el ensayo aislado mediante tests/cull-u-check.py .work/alpha1/gen. Compilar su salida con el Clang del NDK para aarch64-linux-android28, -O2, -fno-strict-aliasing, -fwrapv, -fsigned-char, -lm y rutas de inclusión de runtime, gen y tools. El ejecutable recibe una carpeta temporal con subcarpeta port. La inyección de discrepancias solo existe en el ensayo aislado.

Para verificar V ejecutar python -X utf8 -B tests/cull-v-check.py .work/alpha1/gen y compilar la salida con las mismas opciones del NDK. Ejecutar sin argumentos. El ensayo simula la llamada virtual y comprueba 100.000 casos antes de inyectar una diferencia y comprobar la desactivación.

# Fase 2 · Perfilador de CPU para New Vegas en Android

## Uso en el Pixel

Abrir New Vegas CPU Perfil, elegir el modo habitual y dejar activo el perfilador de funciones. Cargar una partida, esperar a que termine la carga y mantener la cámara fija durante al menos cinco minutos. Registrar la hora de entrada en la escena para separar el menú. Para evaluar rendimiento sostenido conviene llegar a diez minutos. Mantener la misma refrigeración y alimentación durante una comparación. El perfilador funciona sin cable, red ni ADB.

Cada 300 intervalos de presentación se añade una ventana a `New Vegas/port/functions-v2.tsv`. Una ventana activa mide seis cuadros elegidos en seis grupos de 50. La siguiente es de control. El interruptor del launcher se aplica al arrancar el proceso de juego. Desactivarlo evita medir y escribir este archivo. Los contadores previos de la experimental siguen funcionando.

La medición puede generar tirones en los cuadros muestreados. Para estimar los FPS de juego usar las ventanas de control y repetir la prueba con el interruptor apagado. El código instrumentado mantiene una comprobación de activación incluso cuando se apaga. Para jugar sin esta comprobación utilizar la Alpha.

## Informe

Desde la raíz del repositorio

    adb pull "/sdcard/New Vegas/port/functions-v2.tsv" ../new-vegas-local/functions-v2.tsv
    python -X utf8 -B tools/phase2-report.py ../new-vegas-local/functions-v2.tsv

El directorio predeterminado es `../new-vegas-local/phase2`. Se pueden seleccionar sesiones y excluir cargas con `--session`, `--first` y `--last`. Guardar cada análisis con `--out`. Al filtrar, el tiempo se cuenta desde la primera ventana seleccionada. Se suman las duraciones de las ventanas disponibles.

- **report.md** resume los periodos inicial, intermedio y sostenido. Compara los FPS de control según el estado térmico registrado al final de cada ventana. El periodo inicial puede incluir menús y cargas.
- **ranking.csv** ordena por tiempo propio estimado en el hilo que presenta la imagen. La dirección enlaza conceptualmente con la columna hex de la fase 1. El mismo cálculo se agrupa por periodo, sesión y estado térmico. Para comparar dos modos mantener iguales escena, límite y condiciones térmicas.
- **threads.csv** conserva conteos y tiempos de las funciones medidas por hilo. En P–S, `cpu-threads-<modo>.tsv` y `tools/thread-report.py` permiten contrastar con la carga total por hilo y la distribución entre grupos de núcleos. El TID puede reutilizarse.
- **windows.csv** incluye FPS, CPU del proceso, percentil 95 del intervalo, pérdidas, coste del reloj, estado térmico Android, temperatura de batería y frecuencias puntuales de las políticas 4 y 6 del Pixel 7. La batería y el estado térmico no dan la temperatura del chip. Los campos inaccesibles se dejan vacíos.
- **pairs.csv** calcula la diferencia perfil menos control entre ventanas consecutivas de la misma sesión. La diferencia incluye cambios de carga de la escena.

## Método y límites

El generador usa las primeras 24 funciones por recurrencia en el perfil histórico del hilo principal y añade las rutas de geometría, iluminación y texturas seleccionadas. El conjunto efectivo se guarda en `phase2-build/targets.json`. Para variar el lote usar `--limit` y `--add A7F3F0 A7FDD0` con direcciones hexadecimales. Máximo 96 objetivos por compilación. Un objetivo ausente de los registros no demuestra que nunca se ejecute.

Cada hilo mantiene una pila de hasta 128 niveles. CLOCK_THREAD_CPUTIME_ID mide CPU consumida por el hilo. El tiempo inclusivo suma invocaciones y puede contar dos veces la recursión. La columna outer excluye invocaciones recursivas internas. El tiempo propio descuenta solo las llamadas hijas instrumentadas y contiene el trabajo de funciones sin instrumentar. La estimación descuenta el coste medio de una lectura por invocación, con mínimo cero. Quedan gastos de entrada, salida y sincronización. Las diferencias pequeñas requieren una comprobación A/B. Los contadores solo cubren invocaciones completas durante los cuadros muestreados.

Las ventanas con pérdidas se conservan en el detalle y se excluyen de la clasificación. Las llamadas que cruzan el límite del cuadro pueden aumentar las pérdidas. Hay 128 plazas de hilo por proceso y no se reciclan. Un bloque W necesita su cierre E. Se descartan bloques truncados y se rechazan duplicados incompatibles. El TSV se añade por sesión y puede crecer con el uso. Cada ventana finalizada cierra el archivo para conservar los datos previos a un cierre inesperado.

## Compilación y pruebas

Partir del árbol experimental preparado en `.work/alpha1` sin instrumentación temporal y del catálogo de la fase 1. Ejecutar desde la raíz del repositorio sin otras compilaciones concurrentes en ese árbol.

    python -X utf8 -B tools/build-phase2.py
    ./startup/package.ps1 -Jdk $env:JAVA_HOME -Source .work/alpha1/Skyrim_Android -NativeBuild .work/alpha1/phase2-build -CacheExperiment -Phase2 -KeyStore ../new-vegas-local/apk-build/debug.keystore
    python -X utf8 -B tests/phase2-report-check.py

El generador comprueba la huella del código recompilado antes de modificarlo temporalmente y restaura el árbol en el bloque finally. La APK se guarda en `.work/new-vegas-cpu19-phase2.apk`. El empaquetador comprueba que la biblioteca contiene el registro del perfilador y evita combinarlo con la Alpha.

La prueba aislada `tests/phase2-check.c` se compila con Clang del NDK para aarch64-linux-android28 y -ldl. Ejecutarla en una carpeta de pruebas con subdirectorio port. Los tiempos de cuadro de esa prueba son simulados. Las mediciones válidas de juego proceden exclusivamente de una partida.

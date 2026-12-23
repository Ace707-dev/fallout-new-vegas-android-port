# CPU23 · Modo W

W parte de V, con el mismo límite de FPS y las preferencias gráficas guardadas. La selección «Solo para W» se aplica al iniciar el proceso del juego. Los modos anteriores ignoran esos ajustes. La versión Alpha queda separada.

| Valor | Prueba | Alcance |
|---|---|---|
| 0 | Control | Rutas originales de V en la compilación instrumentada |
| 1 | Descriptores Vulkan | 4096 posiciones por contexto, comparación exacta de datos y layout, invalidadas en cada grabación. Más de 64 enlaces o tipos no contemplados usan la asignación original |
| 2 | Registros | Se omiten EBX, ESI y EDI en 55 sitios de llamada directa a 416870. El generador comprueba el cuerpo de esa función |
| 4 | Despacho virtual | 9475 sitios de llamada indirecta. Una entrada primaria y tres adicionales por sitio. Los fallos conservan la resolución normal |
| 8 | Orden de memoria | TL y TS de 8, 16 y 32 bits usan acquire/release o copia con barrera si están desalineados |
| 16 | Matemáticas x87 | 542 secuencias de cálculo sin saltos, con una variable temporal y preservación del estado residual |
| 32 | Geometría | meshoptimizer 0.22. Triángulos opacos con profundidad LESS, búfer completo estático MANAGED de índices de 16 bits. Se usa una copia por búfer y se invalida al bloquear para escritura. No agrupa dibujos. Comprobar superficies coplanares |
| 64 | Matemáticas nativas | Suma de vectores 439E90 y NiBound::Update A7FDD0. Comprueba los primeros 32 casos por hilo y después uno de cada 1024. Un desacuerdo desactiva la función hasta reiniciar |
| 87 | CPU + Vulkan | Selección inicial. Combina 1, 2, 4, 16 y 64 |
| 127 | Todas | Incluye los siete experimentos |

Las pruebas 2, 4, 8 y 16 se aplican a exe_01, 30, 31, 34, 35, 39 y 40. El orden reforzado no cubre accesos directos M32, datos flotantes ni todos los hilos del motor. No demuestra que se hayan resuelto los cierres por concurrencia. El control con valor 0 mantiene el coste de consultar las opciones. Para comparar también contra el binario anterior, usar CPU22.

## Reproducción

Partir del árbol restaurado de fase 4 y del mismo catálogo de funciones. Desde la raíz del proyecto en Windows, con el SDK y el JDK configurados, ejecutar

    git clone --depth 1 --branch v0.22 https://github.com/zeux/meshoptimizer.git .work/meshoptimizer
    git -C .work/meshoptimizer rev-parse HEAD
    python -X utf8 -B tools/build-phase2.py --phase5
    ./startup/package.ps1 -Jdk $env:JAVA_HOME -Source .work/alpha1/Skyrim_Android -NativeBuild .work/alpha1/phase5-build -CacheExperiment -Phase5 -KeyStore ../new-vegas-local/apk-build/debug.keystore

Se usó meshoptimizer 4affad044571506a5724c9a6f15424f43e86f731. Su licencia se incluye en assets/licenses/meshoptimizer.txt. La compilación usa vcacheoptimizer.cpp. No requiere el árbol del otro port. Tras copiar las bibliotecas al directorio phase5-build el script restaura los archivos originales y recompila la base.

## Pruebas aisladas

En PowerShell 7 con el directorio bin del NDK 27 en PATH

    python -B tests/phase5-check.py .work/alpha1/gen | Set-Content -Encoding utf8NoBOM .work/alpha1/wtrial.c
    clang.exe --target=aarch64-linux-android28 -O2 -fno-strict-aliasing -fwrapv -fsigned-char -I .work/alpha1/Skyrim_Android/runtime -I .work/alpha1/gen -I tools .work/alpha1/wtrial.c -o .work/alpha1/wtrial -lm
    clang++.exe --target=aarch64-linux-android28 -O2 -std=c++17 -static-libstdc++ -I tools -I .work/meshoptimizer/src tests/phase5-gpu.cpp .work/meshoptimizer/src/vcacheoptimizer.cpp -o .work/alpha1/wgpu

Los dos ejecutables se prueban por separado en el dispositivo. wgpu valida el algoritmo con identificadores simulados, no envía trabajo Vulkan. wtrial compara 100000 casos por función con los cuerpos generados y prueba la desconexión ante una discrepancia deliberada. Los ensayos de memoria verifican lecturas y escrituras alineadas y desalineadas en un hilo.

## Medición en Camp McCarran

Mantener 1280 × 720, 30 FPS, la misma cámara y condiciones térmicas. Comparar 0, 87 y cada ajuste por separado. Revisar la carga de celdas y la geometría en movimiento antes de adoptar cambios. Recoger native-w.tsv, visibility-v4.tsv, functions-v3.tsv, cpu-threads-W.tsv y cache-experiment.log de New Vegas/port.

    python -B tools/phase5-report.py native-w.tsv --first 3 --last 8
    python -B tools/phase4-report.py visibility-v4.tsv --first 3 --last 8

Cada fila de native-w.tsv registra sesión, ventana, selección, aciertos y fallos de descriptores, búferes reordenados, triángulos dibujados con copia, errores de geometría, sumas y esferas nativas, controles, discrepancias, retornos al original, aciertos y fallos de las tres entradas secundarias. Los contadores se agrupan cada 300 cuadros. El porcentaje de aciertos secundarios excluye el primer destino. Los sitios transformados en la compilación no equivalen al número de llamadas ejecutadas. El perfil de las dos funciones nativas cuenta solo sus rutas originales. Registrar CPU total por cuadro, P95, GPU, temperaturas y frecuencias antes de interpretar diferencias.

## CPU25 · Navegación en combate y diagnóstico al arrancar

En CPU23, sesión W 1797722928 con selección 87, el cierre de las 17:29:58 se produjo en un trabajador de navegación. La pila pasa por PathingTaskData::Process, BuildCoveredMovePath, CombatState::FindBestAdvanceLocation, ComputeApproximatePathingDistance, BuildNodePath y ResolveNavMesh. NavMeshInfo_GetDisabled leyó el campo +8 de una referencia nula. La dirección registrada era exactamente la base de memoria invitada más ocho. No hay evidencia que vincule este acceso con la caché Vulkan. Se desconoce por qué la lista contenía esa entrada.

En las compilaciones de fase 5, el sitio que obtiene la entrada en BuildNodePath comprueba el puntero a la ranura. ResolveNavMesh rechaza referencias bajas, no alineadas o que desbordarían el último campo consultado, mediante su rama normal de malla deshabilitada. Se conserva la limpieza del temporal por el llamador. El registro FNV nav: skipped invalid NavMeshInfo cuenta rechazos con límite de frecuencia. Una dirección alineada dentro del rango aún puede no estar mapeada o apuntar a un objeto liberado.

A las 17:30:06 Android produjo SIGABRT en freopen64 por propiedad del descriptor 2. CPU25 abre el archivo primero, evita cerrar y reabrir ese descriptor y usa un archivo separado para el diagnóstico principal si ya tiene propietario. En ese caso pueden faltar mensajes de otras bibliotecas en log.txt. El launcher conserva la corrección de adaptador compartido de CPU24.

Prueba ARM64 en un proceso independiente del Pixel 7

    python -B tests/phase5-crash-check.py .work/alpha1/gen | Set-Content -Encoding utf8NoBOM .work/alpha1/crash25.c
    clang.exe --target=aarch64-linux-android28 -O2 -fno-strict-aliasing -fwrapv -fsigned-char -I .work/alpha1/Skyrim_Android/runtime -I .work/alpha1/gen -I tools .work/alpha1/crash25.c -o .work/alpha1/crash25 -lm

Ejecutar en un directorio temporal vacío con permiso de escritura. Compara referencias nulas, bajas, desalineadas, desbordadas, deshabilitadas y válidas con auxiliares simulados. Verifica pila y limpieza. Prueba el registro con el descriptor abierto, cerrado y con propietario simulado. Para validar en juego, repetir el recorrido con combate y revisar los rechazos y el nuevo informe de salida.

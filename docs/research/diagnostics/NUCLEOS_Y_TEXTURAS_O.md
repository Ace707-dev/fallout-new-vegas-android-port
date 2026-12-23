# Pixel 7 · afinidad y preparación de texturas después de O

## Qué se comprobó

El registro de inicio (`../pixel-bench/camp-O-1797643079-runtime.txt`) contiene “guest threads on the fast cores: 6 7” y “android-cpu: ready tid=15216 allowed=4-7”. En kernel32.c (`../../fallout-new-vegas-android-port/.work/alpha1/Skyrim_Android/runtime/kernel32.c#L348`), solo el hilo de juego registrado desde main.c amplía la máscara a 4–7 en la configuración predeterminada del Pixel 7. En esta ruta no interviene el controlador adaptativo. Los hilos del juego que pasan por rt_thread_init vuelven a solicitar 6–7. SetThreadAffinityMask y SetThreadPriority devuelven éxito sin cambiar la planificación. El motor recibe cuatro procesadores lógicos. Los hilos nativos de DXVK pueden heredar la máscara del creador. Hay que comprobar sus máscaras por separado.

El inicio registra 17 solicitudes CreateThread. Seis apuntan a B023F0 (`../../fnv_decomp/src/bssystem/console/bsconsolefilecache.cpp`), siete a AA64D0 (`../../fnv_decomp/src/bscore/console/bsthread_console.cpp`), una a B023B0, dos a C42DA0 y una a EC16B0. AA64D0 es un despacho genérico. B02460 (`../../fnv_decomp/src/bssystem/console/bsconsolefilecache_ob1_variant.cpp#L262`) espera en un semáforo y busca trabajo entre 64 colas bajo una sección crítica. Seis creaciones no implican seis hilos activos. El limitador de DXVK para Android ya usa sleep_until.

O, sesión 1797643079 (`../pixel-bench/camp-O-1797643079-end.log`), bloques 2–18, 5100 cuadros, 29,96 FPS y 51,352 ms CPU/cuadro equivalen a 1,54 núcleos ocupados de media en todo el proceso. 2334 comprobaciones de inversas y 2206 de NEON sin discrepancias. Sin residencia por hilo para esta sesión. La frecuencia de 600 MHz del grupo medio en la muestra inicial no mide ocupación.

En The Strip con calor, prueba 1 (`../pixel-bench/affinity-1797298738.summary.json`) y prueba 2 (`../pixel-bench/affinity-1797298896.summary.json`), secuencias X1 → A78 → X1 de 19,16 → 21,72 → 14,41 y 15,64 → 20,48 → 16,73 FPS. Límites térmicos variables. No extrapolar la ganancia a Camp McCarran. La captura con máscara 0–7 (`../pixel-bench/scheduler-1797301741.summary.json`) tuvo 52,37 % del tiempo del hilo en A78 y 47,63 % en X1. Es otra configuración.

## Experimento propuesto

1. Tomar dos lecturas por TID separadas 40 s en O, con cámara fija. Registrar al crear cada hilo su dirección de entrada y TID una sola vez. Leer Cpus_allowed_list, diferencias de time_in_state y schedstat si están disponibles. Separar ejecución y espera para obtener CPU. Para la espera del motor, medir aparte cuánto demora el hilo principal en recibir trabajo terminado. Excluir carga, hilos reciclados y muestras incompletas.
2. Solo si B023F0 consume tiempo apreciable en X1, probar P ampliando exclusivamente esas tareas a 4–7. Mantener principal 4–7, DXVK, audio y resto iguales. Verificar la máscara efectiva al arrancar y restaurar 6–7 si falla. No fijar núcleo, no variar prioridades ni reducir hilos inicialmente.
3. Alternar O/P y P/O con el mismo guardado, cámara, alimentación y refrigeración. Comparar por tramos térmicos y topes de frecuencia similares. Registrar FPS, p95, cuadros mayores de 50 ms, CPU por cuadro y tiempo hasta bajar de 29 FPS durante 30 s. Verificar también una transición de celda. A 28 FPS faltan 2,38 ms de tiempo real por cuadro para 30. No sumar tiempos de hilos simultáneos.

## Renderizador

SetupGeometryTextures (`../../fnv_decomp/src/staging/blk_00b60000_o2.cpp#L13857`) contiene en exe_40.c 18 sitios de llamada a B7C0A0 y 14 a B7C0E0 repartidos entre ramas. Son sitios estáticos. Ambos llegan a E7DE90 (`../../fnv_decomp/src/gamebryo2.2/corelibs/niconsolerenderer/nid3dpass.cpp`), que llama dos veces a E890C0 (`../../fnv_decomp/src/staging/blk_00e80000_o2.cpp`) para las claves 1 y 2, grupo B y bandera falsa. Confirmado en el código generado. Esta preparación ocurre antes de la caché de sampler del puente.

Medir por muestreo el tiempo inclusivo de E7DE90 y la proporción de pares con las dos entradas ya activas en B, valores iguales y banderas limpias. Si domina, probar una función ARM64 para ese caso dentro de E7DE90, conservando las escrituras previas de textura. Comprobar índices válidos y distintos, tabla y estado vigentes, contadores, banderas y estado de salida frente al original. Derivar al original ante cualquier transición o duda. No omitir la función por igualdad de textura. PrepareA completo ocupó 2,236 ms en G caliente, no todo ese coste corresponde al par. Validar transparencias, interiores, cambios de material y carga. Ensayar por separado del cambio de afinidad.

## P instalado en Pixel 7

Versión experimental 0.1.0-alpha.4-cpu14. Seleccionar P en Prueba de CPU. Mantiene O y solicita 4–7 solo para B023F0 cuando la política predeterminada de panther confirmó 4–7 en el hilo principal. Ante fallo intenta restablecer 6–7. Registro de verificación FNV-P task en log.txt. El control O sigue sin muestreo por hilo. Medir también el coste del muestreo al interpretar diferencias pequeñas.

Cada 300 cuadros y al inicio se toma una muestra asíncrona de los hilos vivos. Copiar port/cpu-threads-P.tsv antes de otra sesión P. Ejecutar python tools/thread-report.py ARCHIVO --first 2 --last 6 y cruzar con render-report.py --mode P en las ventanas 3–6 de la misma sesión. CPU en porcentaje de un núcleo, espera de planificación en ms cuando está disponible, distribución según los contadores time_in_state. El signo ? representa datos ausentes o sin actividad registrada. Comparar solo hilos persistentes. Los hilos cortos pueden quedar fuera.

Pasaron A–P y la prueba aislada tests/threads-p.c en Pixel, con 67 para el control y 4567 para la cola. Los 11 guardados coincidieron después de instalar. Pendiente prueba en Camp McCarran y verificar acceso desde la app.

## Camp McCarran · P inicial 1797643993

Cuadros (`../pixel-bench/camp-P-1797643993-cold.log`) y tiempos por hilo (`../pixel-bench/camp-P-1797643993-cold.tsv`). Excluir los dos registros de ventana 1 de la carga. Usar el último corte 1 y el corte 5, separados por 40,00 s, sin hilos perdidos. Bloques 2–5, 1200 cuadros. P 30,00 FPS, 49,662 ms CPU/cuadro, media de p95 por bloque 37,50 ms y máximo 57,23 ms. O (`../pixel-bench/camp-O-1797643079-cold.log`) 30,01, 50,875, 38,58 y 52,29 respectivamente. P tuvo 656 controles de inversas y 569 de NEON sin discrepancias.

Contadores time_in_state agregados de P por grupo, 72 / 1781 / 3890 para A55 / A78 / X1. Hilo principal 20284 al 75,57 % de un núcleo, 99,8 % del tiempo contabilizado en X1. TID 20322 al 39,52 %, 98,8 % en A78. Los seis B023F0 confirmaron 4–7 y sumaron 57,91 ms de CPU de schedstat en 40 s. Investigar qué trabajo ejecutan los TID 20394 y 20395 de AA64D0 (10,66 y 6,36 % de un núcleo). El primero acumuló 3,077 s de espera en cola del planificador. No atribuir esa espera directamente al cuadro.

Sensores P (`../pixel-bench/camp-P-initial-1218-193350.txt`), 36 frecuencias y 10 lecturas térmicas actuales, excluidos valores en caché. Medias 1605 / 646 / 2816 MHz, 75,6 / 73,9 / 84,3 °C. BIG máximo 90 y final 87, GPU media 63,1, superficie de 33,36 a 35,76. Android 0. La serie de P comenzó 40 s después del sello de sesión y la de O a los 56 s. Comparación térmica orientativa. El ahorro observado del 2,38 % de CPU entre partidas no se puede atribuir a B023F0 con estos datos.

## Q · versión experimental 0.1.0-alpha.4-cpu15

Instalada como actualización de local.fnv.runtime. Los 11 archivos de guardado conservan sus huellas. SHA-256 de la APK 23c74685e6fa82a52a466fd4d901294d5562ae61a5161211e2f4e93b12bd56ef. P sigue disponible para comparar. Último registro P (`../pixel-bench/camp-P-before-Q.log`) y captura de las oscilaciones (`../pixel-bench/camp-P-1797643993-seconds.txt`).

* Texturas. E7DE90 prepara el par de modos, con ruta corta si ambos índices son distintos y válidos y los dos estados ya están activos en el grupo B sin banderas. Se escriben los valores nuevos, sin conservar caché entre objetos. Otros casos usan E890C0 por la ruta original.
* Luz. En B70820 (`../../fnv_decomp/src/bsshader/bsshaderlightingproperty.cpp#L520`) se integran dos llamadas 4E20C0 con retorno B70953 y B70AE9 para las constantes de los índices 19–26 y 11–18. Se conserva el cálculo original, la disposición de los cuatro componentes y los resultados en registros. [Código Q](../../../tools/nv_q.h).
* CPU. AA64D0 despacha la función en +4 de la tabla virtual. Registrar el destino real al llegar a AA64E0. Si se trata de BSLinearTaskThread 8C7720 (`../../fnv_decomp/src/bscore/bslineartaskthread_h_unit.cpp`) y la política del Pixel está activa, verificar 4–7. Ante error se intenta volver a 6–7. No se presupone que los dos hilos más activos de P sean de esta clase. Comprobar FNV-Q en log.txt y relacionar los TID de esta partida con cpu-threads-Q.tsv.

Pruebas ARM64 aisladas en Pixel con tests/q-extract.py y tests/q-check.h, 50 000 casos por ruta. Texturas 14 507 directos, 15 controles y 35 478 originales. Iluminación 49 951 directos y 49 controles. Sin discrepancias. Pasaron los modos A–Q y tests/threads-p.c. En juego, render-report.py --mode Q mide q_tex y q_light por cuadro para el hilo que presenta. Se verifica la primera operación elegible y se repite cada 1024 operaciones por ruta y bloque. q_off bit 0 para texturas, bit 1 para luz, desactivación local por hilo. Los casos fuera de condiciones se cuentan como fallback. Las pruebas aisladas no miden el ahorro real ni garantizan la cobertura en Camp McCarran.

## Camp McCarran · Q en frío, sesión 1797645502

Cuadros (`../pixel-bench/camp-Q-1797645502-cold.log`), hilos (`../pixel-bench/camp-Q-1797645502-cold.tsv`), identificación (`../pixel-bench/camp-Q-1797645502-cold-runtime.txt`) y sensores (`../pixel-bench/camp-Q-initial-1218-195902.txt`). Bloques 3–6, cortes 2–6, 1200 cuadros en 39,99 s. Excluir la ventana 2 por carga de 12,31 s. Comparar con P 2–5. Q 30,00 FPS, CPU 55,226 ms/cuadro (+11,2 %), media de p95 por bloque 37,47 ms y máximo 42,42 ms. Hilo principal 74,08 % de un núcleo, 100 % del tiempo contabilizado en X1. A55 / A78 / X1 del proceso 1,10 / 44,72 / 54,18 %. Tres trabajadores 8C7720 con máscara verificada 4–7. TID 24255, 24256 y 24167 ocuparon 39,76 / 13,22 / 2,09 % de un núcleo, con 97,0 / 67,5 / 50,9 % en A78.

Q procesó 5 015 896 pares de estado de textura y 1 316 312 escrituras de constantes de luz por rutas directas. 4904 y 1288 controles, sin desactivación ni fallback registrado en el intervalo. Sin fallos de caché ni diferencias de matrices. Son operaciones internas, no dibujos eliminados. Para aislar el incremento de CPU conviene comparar Q con las mismas rutas nativas y la afinidad de P.

Sensores Q, 36 lecturas de frecuencia y 10 térmicas actuales. Medias 1638 / 743 / 2826 MHz y 69,2 / 68,1 / 79,7 °C. GPU 58,1 °C, superficie 31,77 a 34,05 °C frente a 33,36 a 35,76 en P. Estado térmico 0. El inicio más frío impide atribuir la diferencia de temperatura a Q.

## Q · seguimiento a 5 y 12 minutos

Registro Q (`../pixel-bench/camp-Q-1797645502-followup.log`), hilos Q (`../pixel-bench/camp-Q-1797645502-followup.tsv`), sensores Q (`../pixel-bench/camp-Q-1797645502-followup.txt`), registro P (`../pixel-bench/camp-P-before-Q.log`) e hilos P (`../pixel-bench/camp-P-before-Q.tsv`). Tiempos desde el primer corte. En los bloques 27–30 P dio 30,00 y Q 29,93 FPS. Q bajó hasta 167 452 pares directos en el bloque 28 con un intervalo de 122,27 ms. Se compara también 31–34, entre 5:23 y 6:03, ya con volumen de texturas estable. P 30,00 FPS y 55,853 ms CPU, Q 29,99 y 60,179. Ocupación principal de 87,25 a 81,07 %. Trabajo en A78 de 31,14 a 41,45 % del proceso.

Tramo de 2400 cuadros en caliente, P 61–68 y Q 62–69, alrededor de 10:30–12:00. P 27,81 FPS y 62,614 ms, Q 27,63 y 66,910. Últimos 1200 cuadros Q 67–70, 27,03 FPS y 68,104 ms. Hilo principal al 97,37 %, 56,95 % en A78. Total 0,97 / 52,52 / 46,51 % en A55 / A78 / X1. La serie térmica Q empezó a los 688 s, superficie media 40,73 °C, BIG media 65,6 °C y estado 1. Sin serie térmica P simultánea al mismo minuto. No atribuir la diferencia de CPU a una sola de las tres modificaciones.

## R y S · primeras funciones completas de estados de textura

La APK experimental A–S 0.1.0-alpha.4-cpu17 está instalada en el Pixel. Se verificó la firma y coincidieron los 11 guardados. SHA-256 de la APK 1f028c7844f70e8b5bd5dcac95202efa9215d31454e4173b69a08c7c066f9168.

* R mantiene la afinidad de P con las rutas de renderizado de Q. Los trabajadores lineales no reciben la ampliación de Q.
* S mantiene la afinidad de R y su ruta de luz. [Código ARM64](../../../tools/nv_s.h) para las funciones completas SetTextureMode E7DE90 (`../../fnv_decomp/src/gamebryo2.2/corelibs/niconsolerenderer/nid3dpass.cpp`) y SetSamplerState E890C0 (`../../fnv_decomp/src/staging/blk_00e80000_o2.cpp`). Incluye cambios de grupo, estados desactivados, índices repetidos o fuera de rango, banderas y contadores. No sustituye el dibujo ni el dispositivo DXVK.
* La primera llamada y después una de cada 1024 por función en cada bloque usan copia de estado y comparan los registros y el resultado de la función original. Solo el original escribe en vivo durante la verificación. Ante diferencia se desactivan las dos rutas S para el hilo. El registro de presentación incluye s_pairs y s_single (invocaciones, incluidas verificaciones), s_checks, s_off y s_transitions (activaciones de ranura). Las dos operaciones internas de un par no se vuelven a contar como individuales.

Prueba en Pixel (`../pixel-bench/camp-S-cpu17-micro.txt`) con [extractor](../../../tests/q-extract.py) --full y [prueba](../../../tests/s-check.h). 100 000 pares y 100 000 llamadas individuales con las funciones originales extraídas, sin diferencias en datos de estado ni registros. 102 416 activaciones y 196 verificaciones internas. Pasaron los 19 modos y las pruebas de afinidad y separación de archivos P/Q/R/S. Medianas de diez series alternadas de 300 000 llamadas en estado estable, tiempo de CPU del hilo en ns. 0 individual, R 5,88 y S 7,00. 1 par, R 11,11 y S 7,18. La prueba aislada no mide FPS. A 4180 pares por cuadro la diferencia hipotética es de 0,016 ms antes del coste de las individuales. Mantener como experimento de equivalencia, sin atribuirle el objetivo global de 3,7 ms.

Comparar R y S en el mismo guardado, sin mover la cámara, con condiciones térmicas equivalentes. Separar carga. Usar render-report.py con --mode R o --mode S y thread-report.py con cpu-threads-R.tsv o cpu-threads-S.tsv. Comprobar también materiales y transiciones interiores. Pendiente medir en partida.

## Primer intento de S en Camp McCarran · cierre durante la carga

Traza (`../pixel-bench/camp-S-1797658407-initial-runtime.txt`) y contadores (`../pixel-bench/camp-S-1797658407-initial.log`). Pixel, proceso 13034, Android registró señal 6 a las 23:34:44 del 18 de diciembre. No hay bloque estable de la escena. Las sesiones 1797658407 y 1797658408 se entrelazan y repiten números de ventana. No usar el bloque de 30 FPS del menú ni la serie térmica después del cierre como medición de partida. Sin s_off registrado antes del fallo.

PositionPlayerExterior → PositionPlayer → ProcessQueuedLights → UpdateQueuedObjectLightingStart → ShadowSceneLight::BoundWithinLightRadius (`../../fnv_decomp/src/bsshader/shadowscenenode.cpp`) B9DAE0. Retorno B9DAFB, destino virtual 0 al consultar GetRTTI. ESI y ECX 64642e6d, EAX eabf6bb7, EDX 0. El puntero de luz es sospechoso y no nulo. La función usa el parámetro o el miembro +F8 si el parámetro es nulo. Falta identificar la procedencia y la vida de la referencia. Sin evidencia directa para atribuir el fallo a los reemplazos de S. Repetir en R como control.

## Protección de iluminación · cpu18

Instalada en el Pixel como actualización de local.fnv.runtime, 0.1.0-alpha.4-cpu18. Los 11 guardados coinciden por SHA-256. APK A–S (`../../fallout-new-vegas-android-port/.work/new-vegas-cpu-abcdefghijklmnopqrs-light.apk`), SHA-256 7e09e628bed11ff65b8babcade6d72f212af3a8fdf2bedb8e1e085118f98b468. Se conserva el selector. Para repetir el cierre usar S. La protección es común a los modos experimentales de esta compilación. La Alpha independiente queda intacta.

[Implementación](../../../tools/nv_light_radius.h) de B9DAE0 a partir de ShadowSceneLight::BoundWithinLightRadius (`../../fnv_decomp/src/bsshader/shadowscenenode.cpp#L6320`). Usar el argumento explícito o el miembro +F8. Se cotejan rango, alineación, tabla y función de tipo del ejecutable antes de trabajar con la luz. Se evita despachar una función virtual desde la referencia. Pares de tabla y getter por dirección de invitado en hexadecimal.

| Tipo | Tabla | GetRTTI |
|---|---|---|
| NiLight | 109CE4C | A72000 |
| NiDirectionalLight | 109D7B4 | A75C70 |
| NiPointLight | 109DD0C | A7D790 |
| NiSpotLight | 10A01CC | A94D50 |
| NiAmbientLight | 10A12CC | A9B390 |

La luz direccional válida pasa directamente. En las demás se mantienen desplazamiento, redondeos y comparación estricta de radio. Una referencia inválida devuelve falso y se omite la contribución para esa comprobación. Las tablas desconocidas también se omiten. El control de rango por sí solo no prueba que un objeto siga vivo. Sigue pendiente determinar quién originó la referencia y comprobar visualmente las luces.

[Instrumentación reversible](../../../tools/profile-work.py) en exe_39 y exe_41. En port/log.txt buscar FNVLight reject y recent. Historial en memoria de 64 eventos, con detalles limitados de los primeros rechazos. Se conservan direcciones, sitio de llamada, hilo y motivo. En port/cache-experiment.log cada 300 presentaciones, l_add, l_update y l_remove cuentan intentos de insertar y l_pull_* cuenta entradas visitadas. l_batch cuenta pasadas, l_object objetos procesados, l_radius pruebas de distancia, l_sun direccionales y l_skip rechazos. Contadores globales intercambiados por la presentación. Si hay varios registros de sesión durante la carga, revisar ambos. No son cantidades de luces únicas.

Prueba aislada en Pixel (`../pixel-bench/cpu18-light-parity.txt`) con [extractor](../../../tests/light-extract.py) y [pruebas](../../../tests/light-check.h). 100 000 entradas válidas, entre ellas 20 000 direccionales. Coincidieron registros generales, estado x87 y resultado frente a las funciones recompiladas. Se restauró el argumento de luz entre ejecuciones porque la original usa su posición como temporal. Se rechazaron 11 entradas inválidas, incluidas 64642E6D explícita y por +F8 y una llamada virtual nula. La prueba en partida continúa pendiente.

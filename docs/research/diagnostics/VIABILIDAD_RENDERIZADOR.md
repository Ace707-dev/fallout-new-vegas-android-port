# Sustitución gradual de NiDX9Renderer

## Agrupación de geometría

**Resultado del Save 16, sesión 31560 (`../apk-build/batch-31560.log`).** El usuario confirmó la carga tras instalar batch-portal. No se registró FNVPortal, así que sigue pendiente reproducir la condición de fallo. En modo B, ocho ventanas completas de 120 cuadros (22:29:21.840 a 22:29:54.058) dieron 2 410 419 llamadas indexadas. Se contrastaron las tiras con FNVDrawMap. E749E8 registró 2 034 180 y E6D376 registró 226 389. Ambas rutas dieron cero continuaciones, cero discontinuidades y longitud máxima de grupo uno. El ahorro observado posible por unión dentro de estos bucles es cero. No incorporar el ensamblador de tiras a la versión pública. Para trabajo futuro medir instancias entre objetos opacos por pasada. Reproducir con `python -B new-vegas-local/recompiler-audit/batch-report.py new-vegas-local/apk-build/batch-31560.log 8`.

La captura B/C/B (`../apk-build/bcb-29321.log`) contiene 5 412 692 envíos indexados en las 17 ventanas de 120 cuadros seleccionadas. E749E8 aporta 4 257 077 tiras. E6D376 aporta 719 156 tiras y 132 299 listas. Las tiras representan el 91,94 % de los dibujos. No sabemos cuántas comparten malla a partir de esos totales.

RenderBatches (`../../fnv_decomp/src/bsshader/bsbatchrenderer.cpp#L3642`) recorre pasadas, pero DrawGeometryPass (`../../fnv_decomp/src/bsshader/bsbatchrenderer.cpp#L1490`) configura el shader según la transformación de cada objeto. DrawIndexedPrimitive en DXVK (`../../Skyrim_Android/android/app/jni/dxvk/src/d3d9/d3d9_device.cpp#L2398`) prepara y emite una orden por llamada válida. El envío directo de B y C conserva esa cantidad.

1. Empezar por E74840 (`../../fnv_decomp/src/gamebryo2.2/corelibs/niconsolerenderer/niconsolerenderer.cpp#L14249`) dentro de un único bucle de tiras consecutivas. No unir objetos diferentes. Mantener base de vértices, material, pasada, orden, transformaciones y visibilidad. Para E6D310 limitar cada grupo a una partición. El shader puede cambiar la paleta de huesos entre particiones.
2. Si hay suficientes candidatos, construir una sola vez un índice derivado por búfer inmutable. Insertar el último índice anterior y el primero siguiente, repitiendo el primero siguiente una vez más si la longitud acumulada era impar. Los triángulos de enlace degenerados conservan la orientación de los originales. Conservar el ancho de índices, validar los rangos y restaurar el búfer original. Invalidar al modificar, liberar o reiniciar el dispositivo. Evitar lecturas desde la GPU por cuadro. Volver al original antes del envío si la combinación es insegura.
3. Si predominan tiras únicas, investigar instancias de mallas opacas repetidas. Medir identidad y versión de VB/IB, rango, shaders, material, texturas, estado, luces, destino y pasada. Las matrices por objeto requerirían adaptar el shader y el flujo de instancias. Excluir transparencias ordenadas y geometría animada al principio. No unir listas solo por adyacencia, porque el incremento observado de índice es count+2 y una lista consume 3×count.

[Contador](../recompiler-audit/batch-probe.py) posterior a partition-ab.py. APK new-vegas-batch-probe-O2.apk instalada en B. FNVBatch informa por hilo cada 120 presentaciones. En ambos bucles el primer índice empieza en cero. Se estima una unión cuando el inicio sigue al anterior con igual ruta, dispositivo, base y número de vértices. No demuestra identidad de recursos. Sumar joins de ambas filas y dividir entre indexed contado una sola vez por ventana. Comprobar unmatched y contrastar calls con FNVDrawMap tipo 5.

[Ensayo reproducible](../recompiler-audit/batch-check.py) con clang del NDK como argumento. 10 000 conjuntos sintéticos conservaron la secuencia de triángulos no degenerados y su orientación. El contador ARM64 pasó 1 000 grupos simulados, discontinuidades y exclusión de listas. La APK aún no fusiona índices.

## B/C/B en The Strip, 15 de diciembre, sesión 29321

Dibujos (`../apk-build/bcb-29321.log`) y CPU y temperatura (`../apk-build/bcb-29321-cpu.txt`). APK ABC instalada. Hilo 29349. Se descartaron transiciones. Modo final B.

| Tramo | Cuadros | FPS | CPU proceso | Particiones/cuadro | Dibujos indexados/cuadro | µs por envío de partición muestreado |
|---|---:|---:|---:|---:|---:|---:|
| B inicial | 720 | 29,99 | 172,5 % | 381 | 2657 | 2,08 |
| C | 600 | 27,90 | 179,3 % | 517 | 2815 | 2,47 |
| B final | 720 | 30,01 | 174,0 % | 371 | 2514 | 2,20 |

C envió directamente 310 121 de 310 121 particiones y 1 597 090 de 1 689 090 dibujos indexados en total. Cero errores de envío directo. Batería 30,9 a 31,2 °C y estado térmico Android 0 en los extremos. CPU medida en intervalos de unos 24,5 s, FPS calculados en bloques completos de 120 cuadros. El temporizador de envío incluye DXVK y excluye la preparación de la llamada invitada.

C tuvo un 37,5 % más de particiones por cuadro que la media de B. Los rangos por bloque no se solapan. Mantener B para las pruebas y comparar bloques con cargas similares antes de atribuir el descenso a C.

## Modo C experimental para Do_DrawPartition

APK firmada (`../new-vegas-partition-ABC-O2.apk`), pendiente de instalación. [Generador incremental](../recompiler-audit/partition-ab.py) para aplicar después de triangle-strip.py. Las modificaciones viven en la compilación local, fuera del flujo público.

Los dos sitios de llamada directa encontrados en exe_40.c (retornos B992E8 y B9933E) pertenecen a BSBatchRenderer::RenderPassImmediately_Skinned (`../../fnv_decomp/src/bsshader/bsbatchrenderer.cpp#L2609`). La selección de particiones activas y la preparación del shader ocurren antes de E6D310 (`../../fnv_decomp/src/gamebryo2.2/corelibs/niconsolerenderer/niconsolerenderer.cpp#L4064`). La traza identifica geometría con skinning, sin distinguir personajes, equipo u otros objetos.

C conserva B y evita preparar la pila de argumentos y despachar el método virtual invitado para los segmentos compatibles de E6D310. Conserva topología, índice inicial, recuentos, validación COM y DXVK. Los destinos desconocidos, conteos fuera del filtro, trazas y bisección mantienen el envío original. Un error del dispositivo se contabiliza sin repetir la orden.

En la sesión 28101 las dos rutas juntas representaron el 94,67 % de las llamadas indexadas en ambos tramos. Es una estimación de cobertura potencial. No se han medido los FPS de C. [Prueba ARM64](../recompiler-audit/partition-check.py) con dispositivo simulado, 10 000 casos por ruta B y C. Se repitieron los 20 000 casos de triangle-check.py. Firma y alineación verificadas.

Probar con la misma APK y cámara fija. La propiedad debug.fnv.strip acepta 0 para A, 1 para B y 2 para C. Alternar B/C/B, descartar transiciones y agrupar por carga comparable de particiones. Verificar partDirect=0 en B y partDirect=partitions en C con partFailed=0. El contador eligible ahora incluye particiones en todos los modos. Comparar CPU por cuadro, FPS y aspecto de personajes y equipo en movimiento.

## Prueba B/A en The Strip del 15 de diciembre

Registro de la sesión 28101 (`../apk-build/strip-ba-28101.log`), hilo 28128, misma APK. Se excluyeron el cambio y el primer bloque de A. B de 22:12:47.579 a 22:13:11.634 y A de 22:13:19.687 a 22:13:43.943. Cada tramo incluye 720 cuadros. Quedó activo A.

| Medida | B | A |
|---|---:|---:|
| FPS | 29,93 | 29,68 |
| Dibujos indexados por cuadro | 2657 | 2873 |
| Primitivas por cuadro | 2 023 775 | 2 156 717 |
| Envíos directos | 1 536 504 | 0 |
| CPU del proceso | 178,9 % | 183,8 % |
| Batería °C | 28,3 a 28,5 | 28,5 a 28,9 |

CPU medida en ventanas próximas de 26,39 y 26,36 s con 4720 y 4844 ticks a 100 Hz. Estado térmico Android 0 en los extremos. B cubrió 80,32 % sin errores de envío directo. A tuvo 8,15 % más dibujos. E6D310 pasó de 274 416 a 401 871 y explica el 81,7 % del aumento. Ambos modos rozaron el límite de 30 FPS. La ventaja observada no demuestra un ahorro atribuible al parche. Repetir alternando el orden y emparejar por carga de particiones.

## Punto de reanudación tras añadir TRIANGLESTRIP

El 15 de diciembre de 2026 se instaló new-vegas-triangle-AB-O2.apk. Aplicar [triangle-strip.py](../recompiler-audit/triangle-strip.py) después de strip-ab.py y drawmap.py. Se conserva el bucle de segmentos y DXVK. [Prueba ARM64](../recompiler-audit/triangle-check.py) superada en 10 000 casos por modo.

Modo B, sesión 7039 (`../apk-build/triangle-7039.log`). En 840 cuadros y 30,24 s se enviaron 1 808 821 tiras directamente de 2 314 671 dibujos indexados (78,15 %), cero errores de envío, 27,78 FPS. CPU del proceso 193,7 %, batería a 31,7 °C. La comparación posterior quedó bloqueada antes de cambiar a A. No hay ganancia demostrada. Repetir B/A con cámara fija, carga gráfica y temperatura comparables, descartando la transición. Medir CPU por cuadro y FPS antes de extender a E6D310.

## Resultado en The Strip con el perfilador de orígenes

Pixel 7, 15 de diciembre de 2026. Registro (`../apk-build/drawmap-6288.log`) y cruce de símbolos (`drawmap-6288.txt`). Modo A, proceso 6288, hilo 6391, lotes 2 a 7. Son 720 presentaciones en 24,258 s (29,68 FPS), 1 788 468 dibujos indexados, 2 484 por cuadro y cero descartes del contador. Se excluyó la carga inicial.

| Función del decomp | Retorno invitado | Dibujos | Porcentaje |
|---|---|---:|---:|
| E74840 DrawGeometry (`../../fnv_decomp/src/gamebryo2.2/corelibs/niconsolerenderer/niconsolerenderer.cpp#L14206`) | E749E8 | 1 522 907 | 85,15 % |
| E6D310 Do_DrawPartition (`../../fnv_decomp/src/gamebryo2.2/corelibs/niconsolerenderer/niconsolerenderer.cpp#L4064`) | E6D376 | 167 652 | 9,37 % |
| E745A0 RenderTriShape2 (`../../fnv_decomp/src/gamebryo2.2/corelibs/niconsolerenderer/niconsolerenderer.cpp#L32814`) | E747E5 y E747A8 | 97 189 | 5,43 % |
| E70140 RenderParticles (`../../fnv_decomp/src/gamebryo2.2/corelibs/niconsolerenderer/niconsolerenderer.cpp#L34413`) | E706F5 | 720 | 0,04 % |

El filtro B anterior exigía tipo 4 y siempre emitía listas. Todos los E749E8 fueron tipo 5, tiras. Para el próximo prototipo conservar tipo 5, calcular cada longitud menos dos cuando exista tabla y avanzar el índice inicial en la longitud completa. Medir cuántas tiras tienen un solo segmento. Validar primero todas las órdenes contra la ruta original, incluyendo índice inicial, vértices y primitivas. Evitar repetir envíos si falla uno. El porcentaje de llamadas no mide el ahorro.

La muestra de CPU para E749E8 fue de 11 850 llamadas con media de 1,924 µs, unos 4,07 ms de CPU por cuadro dentro del puente incluyendo la llamada a DXVK. El temporizador excluye la preparación previa en E74840 y no mide la GPU. Una sustitución que mantenga DXVK conserva parte de ese coste.

[Instrumentación](../recompiler-audit/drawmap.py) aplicada tras strip-ab.py. [Analizador](../recompiler-audit/resolve-drawmap.py) con argumentos new-vegas-local/apk-build/drawmap-6288.log y 6 desde la raíz. Busca el retorno en las instrucciones de llamada generadas y cruza la dirección de entrada exacta con build/units.json. Para comparar futuras versiones mantener el mismo perfilador en ambas y contar también los envíos directos que eluden el puente.

15 de diciembre de 2026 · New Vegas 1.4.0.525

La primera pieza viable es un emisor ARM64 para geometría sencilla que mantenga el dispositivo D3D9 y DXVK. Así se pueden sustituir funciones recompiladas de una en una y conservar la representación de los objetos de 32 bits. Un backend Vulkan independiente exige resolver también las llamadas que eluden la clase.

## Recorrido comprobado

- NiDX9Renderer.h (`../../fnv_decomp/include/NiDX9Renderer.h`) describe parcialmente la clase, con dispositivo en +0x288 y campos sin identificar. Usar accesos explícitos a memoria de 32 bits. Compilar la clase tal cual en ARM64 cambiaría el tamaño de los punteros.
- DrawGeometry (`../../fnv_decomp/src/gamebryo2.2/corelibs/niconsolerenderer/niconsolerenderer.cpp#L14206`) corresponde a E74840 en el código recompilado (`../gen/exe_56.c`). La etiqueta de símbolos es ambigua. El cuerpo respalda tres sitios de retorno tras el dibujo. E7497D corresponde a particiones de skinning, E749E8 a geometría indexada ordinaria y E74A1A a geometría sin índices. Confirmar en el puente (`../../Skyrim_Android/runtime/d3d9_bridge_gen.cpp#L617`) con la dirección de retorno invitada al entrar, antes de alterar la pila.
- En el mismo archivo del decomp, E71FE0 prepara datos de geometría y E6FBB0 actualiza transformaciones y estado del motor. BSBatchRenderer (`../../fnv_decomp/src/bsshader/bsbatchrenderer.cpp`) ya agrupa por pasadas. Reordenar dibujos puede alterar transparencia y profundidad.
- Existen rutas directas para DrawPrimitiveUP (`../../fnv_decomp/src/staging/blk_00ec0000_od.cpp#L1997`), destinos de renderizado (`../../fnv_decomp/src/staging/blk_00ec0000_od_ob1_variant.cpp#L2189`) y constantes de shaders (`../../fnv_decomp/src/staging/blk_00b60000_o2.cpp#L7298`). Revisar estas reconstrucciones contra trazas del ejecutable. Cambiar la tabla virtual de la clase no cubre todo el dispositivo.

## Prueba reproducible

Desde la raíz, ejecutar `python -B new-vegas-local/recompiler-audit/draw-check.py <ruta-a-clang.exe-del-NDK>`. Se usó NDK 27.1.12297006 y Unicorn local.

[draw-check.py](../recompiler-audit/draw-check.py) extrae E74840, compila para ARM64 y contrasta los parámetros recibidos por un dispositivo simulado con los calculados usando las reglas del decomp. Pasaron 10 000 combinaciones deterministas con y sin índices, tiras de 0 a 8 segmentos con longitudes válidas, dispositivo perdido y cero vértices activos. Verifica argumentos, número de llamadas, pila y bits de actualización. La selección de particiones y las llamadas virtuales auxiliares están simuladas. Quedan fuera las particiones animadas, estados gráficos reales, imágenes, concurrencia y rendimiento.

## Experimento y criterios de decisión

Prototipo posterior al análisis, APK A/B (`../new-vegas-strip-AB-O2.apk`) y [parche para los fuentes generados](../recompiler-audit/strip-ab.py). Se compiló antes de medir cobertura. El interruptor es global, sin detección de celda. Usar `adb shell setprop debug.fnv.strip 0` para A y `adb shell setprop debug.fnv.strip 1` para B. Esperar el cambio de next en FNVStrip y descartar la ventana de transición. Se consulta cada 120 presentaciones. Medir A/B/A. Registrar direct/indexed y failed. El denominador incluye solo DrawIndexedPrimitive del hilo de presentación. Sin envíos directos no hay comparación. A incluye el coste del filtro común.

B reemplaza el envío de listas de triángulos indexadas de un segmento sin tabla de longitudes ni particiones, manteniendo com_host y DXVK. El test ARM64 repetido con sustituto simulado del envío directo pasó 2 970 casos por B y 7 030 por las demás rutas. No prueba la implementación C++ sobre el dispositivo. Pendiente observar imágenes, estabilidad y rendimiento real.

1. Muestrear cuadros completos en el puente, contar todas las variantes de Draw, incluidas UP, separar retornos desconocidos y registrar primitivas, segmentos y pasadas. Medir tiempo propio de E74840 descontando llamadas anidadas al puente y auxiliares. Evitar logs por objeto.
2. En modo de observación, comparar cada orden prevista con la real dentro de la misma invocación e hilo. Mantener el envío original una sola vez. Exigir cero diferencias de argumentos y orden en The Strip, interiores, cambios de celda y personajes animados.
3. Activar por interruptor solo el envío indexado de un segmento sin particiones y con datos válidos. La ausencia de particiones no garantiza que el objeto sea estático. Conservar validación COM, callbacks, límites espaciales, estado de dispositivo y limpieza de marcas. Decidir la ruta antes del primer envío para evitar duplicados. Conservar original ante incertidumbre.
4. Alternar A/B con la misma partida, cámara, refrigeración y temperatura inicial comparable. Comparar tiempo de cuadro mediano y p95, CPU por cuadro, GPU, consumo y capturas. Si el ahorro queda dentro de la variación entre repeticiones, detener esta vía y perfilar preparación de geometría, cambios de estado y coste por pasada.
5. Plantear Vulkan propio únicamente si se demuestra un coste importante en el backend. Inventariar shaders, formatos, buffers, texturas, sincronización, destinos, profundidad y presentación incluida la interfaz. Prototipar primero una escena aislada con recursos propios. Alternar DXVK y Vulkan por dibujo requiere compartir recursos y sincronizar su estado.

En la [medición anterior](ESCENA_Y_VISIBILIDAD.md), pasar de 23,81 a 30 FPS requiere bajar de unos 42,0 a 33,3 ms por cuadro. La diferencia de unas 2 764 a 367 solicitudes de dibujo al mirar al suelo da una pista sobre visibilidad. La prueba sintética conserva la cantidad de dibujos. Su resultado no permite atribuir esos 8,7 ms a E74840.

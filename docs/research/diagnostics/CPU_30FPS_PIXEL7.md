# CPU y 30 FPS sostenidos en el Pixel 7

## Objetivo y evidencia

Alpha.4 en el mismo punto, según el jugador, 17 de diciembre. Muestras breves de unos 23 s con juego en marcha. El punto de esta prueba no está identificado como The Strip. Los tiempos medios se calculan con los FPS de las presentaciones de SurfaceFlinger.

| Condición | FPS | ms/cuadro medio | p95 ms | CPU del proceso | GPU activa | Tope X1 |
|---|---:|---:|---:|---:|---:|---:|
| Caliente | 21,24 | 47,07 | 66,51 | 202,65 % | 45,05 % | 2,048 GHz |
| Refrigeración externa | 28,13 | 35,55 | 49,94 | 198,78 % | 54,65 % | 2,630 a 2,802 GHz |

Para 30 FPS hacen falta 33,33 ms. En caliente faltan 13,74 ms (29,2 % del intervalo). La mejora al enfriar es compatible con sensibilidad a la frecuencia. La CPU del proceso suma varios hilos. Los porcentajes de GPU y CPU no identifican por sí solos el cuello de botella. Separar espera de presentación, CPU del hilo principal y CPU de los hilos de DXVK. El tirón de 283 ms con refrigeración merece seguimiento aparte.

## Prioridad 1. Medir las dos cachés por separado

En la Alpha.4 local, runtime/d3d9_bridge_gen.cpp líneas 458–461 y 624–627 llama directamente al dispositivo. El prototipo del [puente](../../../tools/profile-work.py) instala [cachés](../../../tools/nv_sampler.h) y perfilado juntos. Extraer únicamente las cachés con sus barreras de invalidación, sin activar el muestreo pesado ni el renderer B/C.

Últimas cuatro ventanas completas de 300 presentaciones del perfil frontal histórico (`../apk-build/fnv-session.rjALRk/front.log`), modo 2. Los contadores se reinician cada 300 cuadros. No son mediciones de la Alpha.4.

| Solicitudes | Totales | Evitadas | Evitadas/cuadro | Verificaciones | Discrepancias |
|---|---:|---:|---:|---:|---:|
| Constantes VS | 10.025.294 | 3.097.523 | 2.581,3 | 3.027 | 0 |
| Sampler | 2.985.765 | 2.609.663 | 2.174,7 | 2.550 | 0 |

Las 4.756 omisiones por cuadro del perfil necesitarían ahorrar en promedio 2,89 microsegundos netos de ruta crítica cada una para recuperar ellas solas 13,74 ms en una escena con ese volumen. Es un umbral, no un ahorro observado. El bloqueo y las comparaciones también cuestan.

Primero VS. DXVK en d3d9_device.cpp, SetShaderConstants (6348), marca constantes sucias antes de UpdateStateConstants. En d3d9_state.h (240) copia vectores o normaliza NaN. Cotejar rangos completos por dispositivo, incluir solapamientos, reinicio, grabación y aplicación de bloques de estado. Conservar siempre escrituras parcialmente diferentes. Verificar paridad visual e invalidar ante cualquier discrepancia.

Después sampler. NiDX9RenderState (`../../fnv_decomp/src/gamebryo2.2/corelibs/niconsolerenderer/niconsolepersistentsrctexturerendererdata.cpp#L894`) ya filtra ciertos valores. DXVK también compara en SetStateSamplerState (3626). Aquí solo se evitaría una parte del paso por el dispositivo y sus bloqueos. No confundir llamadas evitadas con dibujos eliminados.

## Prioridad 2. Reducir trabajo antes del puente

UpdateLightShaderConstants (`../../fnv_decomp/src/staging/blk_00b60000_o2.cpp#L9777`) prepara el registro 25 y emite un vector por luz adicional. Confirmado en la Alpha.4, gen/exe_40.c, función f_B7C850, retornos B7C8AE y B7C9EB. La transformación llama a f_EE6DF8. Medir invocaciones, histograma de luces, destinos virtuales y valores que llegan al dispositivo por cuadro. Antes de agrupar comprobar que no haya dibujos, lecturas, efectos del gestor ni cambios de dispositivo intermedios. Probar primero en paralelo sin enviar el bloque, comparando bytes. Si hay N vectores contiguos compatibles, un bloque evita N−1 envíos. No sumar ahorros ya obtenidos por la caché. No reutilizar posiciones entre objetos con distinta matriz o escala.

PrepareGeometryPacket (`../../fnv_decomp/src/gamebryo2.2/corelibs/niconsolerenderer/niconsolerenderer.cpp#L18826`) ya contempla salida temprana bajo condiciones. Contar por separado reconstrucciones forzadas, cambios y aciertos antes de sustituir f_E71FE0. Respetar geometría animada. El [perfil de visibilidad](ESCENA_Y_VISIBILIDAD.md) favorece investigar primero las pasadas visibles. No hay prueba para reducir IA o frecuencia de actualización de NPC.

## Protocolo propuesto

1. Mantener Alpha.4 de control y usar el paquete de desarrollo para experimentar. Mismo motor parcheado, resolución, límite, guardado y cámara. Sin carga USB ni refrigeración. No alternar las dos aplicaciones simultáneamente.
2. Medir base, solo VS, solo sampler y ambas. Alternar orden y repetir tres veces con temperatura inicial comparable. En cada sesión de 20 minutos comparar los últimos cinco y registrar el tiempo hasta la primera reducción sostenida de frecuencia. Separar muestras por tope X1 y anotar si hay actividad de carga.
3. Registrar FPS presentados, p95, porcentaje de intervalos mayores de 50,5 ms, CPU por cuadro de cada hilo, frecuencia efectiva, actividad GPU, temperatura y energía por cuadro si hay contadores disponibles. Para decidir qué conservar, exigir ahorro repetible superior a la variación entre controles y cero discrepancias, cierres o defectos gráficos. Objetivo práctico de prueba a 30 FPS, media de al menos 29,5 y p95 por debajo de 40 ms en el tramo caliente.
4. Si falta margen, medir la ruta B7C850. Como alternativa configurable, probar menos distancia de dibujo de objetos pequeños por separado y comparar capturas. No cambiar calidad por defecto sin cuantificar la diferencia.

## Prueba instalada en Pixel 7

New Vegas CPU A-D, paquete local.fnv.runtime 0.1.0-alpha.4-cpu1, motor SHA-256 cdc86b120eb5dfe59bb033ca651c3bea76345ca8fd7ed2debbc3151b6a475624. Alpha independiente sin cambios. Selector en Prueba de CPU al iniciar una partida. A original, B constantes VS, C sampler y D ambas. Se conserva la selección al pulsar Jugar. Salir del juego entre cambios. El modo de caché no se escribe en el INI compartido.

El registro público New Vegas/port/cache-experiment.log acumula bloques de 300 intervalos entre Present por sesión. fps mide ritmo de presentación del motor, no el contador de pantalla de SurfaceFlinger. cpu_ms_frame suma todos los hilos del proceso. Los contadores de cachés desactivadas se muestran a cero. Anotar cuándo se acaba la carga, descartar menús, pausas y cargas para la comparación estática. Las temperaturas y frecuencias requieren medición independiente. Prueba sintética tests/cache-modes.cpp superada en los cuatro modos. Validación real pendiente.

Para reproducir desde el árbol nativo de la Alpha ya generado, ejecutar python -B tools/profile-work.py .work/alpha1/gen .work/alpha1/Skyrim_Android/runtime --cache-experiment, recompilar game/libmain.so y empaquetar con startup/package.ps1 -CacheExperiment y la clave de desarrollo. Guardar las bibliotecas experimentales por separado. Repetir el comando Python con --remove en lugar de --cache-experiment y recompilar para recuperar la base.

## Modo E preparado, pendiente de instalar

New Vegas CPU A-E, 0.1.0-alpha.4-cpu2. APK local .work/new-vegas-cpu-abcde.apk. El modo E conserva ambas cachés de D y compara por separado los rangos de constantes de píxeles hasta 16 vectores en los registros 0 a 223. Una discrepancia desactiva la caché afectada. La selección anterior se conserva, por lo que se debe elegir E explícitamente.

La instrumentación de f_B7C850 está activa en todos los modos de esta compilación. Comparar D y E en esta misma APK. Cada bloque registra ps, ps_skip, ps_checks, ps_mismatch y ps_failures. light_calls cuenta actualizaciones completas y light_writes cuenta solicitudes de constantes en B7C8AE y B7C9EB antes de las cachés. light_hist cuenta actualizaciones con 1, 2, 3, 4, 5, 6, 7 y 8 o más envíos. No equivale a luces únicas ni envíos efectivos a la GPU. No se agrupan luces todavía. Al comparar sesiones usar intervalos sin cargas y temperaturas similares.

El test tests/cache-modes.cpp se compiló para ARM64. Pendiente ejecutar los cinco casos en el dispositivo. La prueba E provoca una discrepancia deliberadamente para comprobar la desactivación aislada. No se espera ninguna discrepancia en el juego.

## Camp McCarran · experimental cpu3 instalada

el equipo confirmó que las dos últimas mediciones en modo D corresponden a Camp McCarran. Los registros cache-20261217-194045.log y cache-20261217-194733.log son capturas acumulativas de la misma sesión 1797557902. El segundo contiene las 12 líneas del primero. Las 39 ventanas adicionales (12 a 50) promedian 29,61 FPS y 59,83 ms de CPU por cuadro sumando todos los hilos. El cierre durante la búsqueda de puertas ocurrió en Camp McCarran. No se ha identificado al actor.

La cpu3 sustituye a la cpu2 preparada anteriormente. En el Pixel 7 pasaron los cinco modos sintéticos y los 65 casos de navegación. Instalación verificada, 11 archivos de guardado idénticos. Comparar E y D en cpu3 en el mismo punto de Camp McCarran y con temperatura similar. Mantener The Strip como escenario aparte.

### Camp McCarran · E cpu3, sesión 1797559299

Captura (`../pixel-bench/camp-E-1797559299.log`) y temperatura (`../pixel-bench/camp-E-1797559299-thermal.txt`). Ventanas 39–42, 1200 cuadros en 45,22 s, 26,53 FPS, CPU del proceso 68,87 ms/cuadro. 620 rutas, 5,24 ms de CPU/cuadro (7,60 %), sin consultas de puertas en ese tramo. Hasta la ventana 42, 85 473 consultas, cero descartes. La caché de constantes de píxeles omitió 83,1 % de envíos en la muestra y no registró discrepancias. light_calls siempre a cero, revisar cobertura. Estado térmico 1, superficie estimada 40,3 °C, límite BIG observado 1826 de 2850 MHz. Lectura adicional en vivo 43–44, FPS 26,40 a 24,75 mientras la CPU de rutas cayó de 1616 a 862 ms por 300 cuadros. No atribuir la caída solo a navegación ni comparar causalmente con D cpu1.

### Camp McCarran · E con refrigeración externa, sesión 1797559299

Registro (`../pixel-bench/camp-E-1797559299-cooled.log`) y sensores (`../pixel-bench/camp-E-1797559299-cooled-thermal.txt`). Comparación de 1200 cuadros por tramo, ventanas 39–42 frente a 59–62. FPS 26,53 → 30,00. CPU total 68,87 → 54,76 ms/cuadro. Temperatura superficial estimada 40,3 → 38,5 °C. Límite BIG observado 1826 MHz antes y 2401–2630 MHz con refrigeración. Estado térmico 1 al terminar. Rutas 620 → 673, CPU de navegación 5,24 → 1,27 ms/cuadro, 18 144 consultas de teletransporte sin descartes en el tramo refrigerado. La carga de navegación varió y no permite aislar el efecto térmico. No se usaron las ventanas posteriores 63–64, donde cambió el volumen de envíos gráficos.

### Experimental A–F cpu4 · Perfil de dibujo

Instalada en Pixel 7, versión 0.1.0-alpha.4-cpu4, paquete local.fnv.runtime. Firma verificada, motor instalado idéntico al compilado, 11 archivos de guardado intactos. A–F superaron pruebas aisladas en ARM64. Pendiente una medición real. F conserva las cachés y protecciones de E y ejecuta las mismas funciones de dibujo. No hay sustitución de DXVK ni reordenación de geometría.

Cada 300 cuadros F cuenta entradas y cronometra en promedio 1 de cada 64 con reloj de CPU del hilo. prep E71FE0, draw E74840, batch B994F0, standard B98E80, skinned B99110, transform E6FBB0. prep_reuse cuenta la salida rápida E7202D y prep_slow el paso por E72037, sin asumir reconstrucción completa. draw_skin, draw_indexed y draw_plain cuentan puntos de envío de E74840. No cubren otras rutas directas. batch incluye trabajo de funciones hijas. No sumar tiempos ni interpretarlos como ahorro garantizado. El coste de reloj se estima con pares de lecturas. Las funciones muy breves y las muestras escasas requieren cautela.

Probar F, E y F en Camp McCarran con cámara fija y temperatura comparable. Excluir la carga y comparar el coste adicional del diagnóstico. Para analizar la última sesión F ejecutar desde el repositorio python tools/render-report.py ruta/cache-experiment.log --first 5 --last 10 ajustando los bloques al tramo estable. Revisar coincidencia de carga de navegación y límites de frecuencia antes de atribuir diferencias al dibujo.

### Camp McCarran · F cpu4, sesión 1797572264

Medición (`../pixel-bench/camp-F-1797572264-5min.log`). Ventanas 4–7 y 33–36, 1200 cuadros cada una. De 29,95 a 30,00 FPS y de 51,59 a 54,77 ms de CPU total por cuadro. Superficie estimada de 30,2 a 38,7 °C y límite BIG de 2850 a 2507 MHz. Estado térmico 0, todavía sin reproducir la caída en caliente. BSBatchRenderer pasó de 13,18 a 14,87 ms inclusivos con 2347 y 2364 llamadas por cuadro. Standard 10,80 a 11,88 ms, skinned 1,53 a 1,81 ms, preparación 0,70 a 0,78 ms con más de 95 % de reutilización. Navegación 0,016 a 0,022 ms por cuadro. Desglosar Standard antes de decidir qué sustituir. Los tiempos de funciones incluyen llamadas internas y no equivalen a ahorro recuperable.

### Camp McCarran · F en caliente, sesión 1797572264

Perfil (`../pixel-bench/camp-F-1797572264-hot.log`) y lectura térmica (`../pixel-bench/camp-F-1797572264-hot-thermal.txt`). Ventanas 4–7, 33–36 y 89–92. En 1200 cuadros por tramo, 29,95 / 30,00 / 25,82 FPS y 51,59 / 54,77 / 66,86 ms CPU del proceso por cuadro. Última lectura a los 16 min 04 s de sesión, estado térmico 1, superficie estimada 41,0 °C, límite BIG 1826 MHz. El tramo final duró 46,47 s. Faltan 5,39 ms de tiempo de cuadro para 30 FPS.

Perfil en ms CPU por cuadro (inclusivos, no sumar), batch 13,178 / 14,874 / 22,741, standard 10,800 / 11,882 / 18,380, skinned 1,529 / 1,808 / 2,717, prep 0,703 / 0,783 / 1,515, transform 0,964 / 1,092 / 1,849, draw 1,912 / 2,108 / 3,386. Pasadas 2347 / 2364 / 2401, CPU por pasada de 5,61 a 9,47 microsegundos. Navegación 0,016 / 0,022 / 0,199 ms por cuadro. Priorizar el desglose de Standard y contrastar E/F a temperaturas comparables. El cambio del coste del reloj (515 / 585 / 754 ns) y la instrumentación limitan la precisión de las mediciones cortas.

### Experimental A–G cpu5 · detalle de Standard

Instalada en Pixel 7, local.fnv.runtime 0.1.0-alpha.4-cpu5. Las siete pruebas sintéticas ARM64 pasaron, incluida la separación de las muestras y el reinicio de contadores. Biblioteca instalada idéntica a la compilada y 11 archivos de guardado sin cambios. APK local .work/new-vegas-cpu-abcdefg.apk, SHA-256 2763451b1da45efd089ec0434515003a0774b7e7c1cb3920f31f9f635bfccb31. Seleccionar G manualmente. Pendiente validación en partida.

G conserva F y DXVK. En B98E80 se cotejaron los 23 puntos de llamada con DrawGeometryPass en fnv_decomp/src/bsshader/bsbatchrenderer.cpp. En promedio una pasada de cada 128 mide las llamadas directas en 12 grupos. Collector corresponde a E88DC0, setup a las cuatro preparaciones especiales, prepare_a y prepare_b a la preparación por defecto, update_a y update_b a los métodos virtuales 80h y 84h. También se miden alpha, reset, shadow_test, submit, geo_end y shader_end. Los nombres de los métodos virtuales son inferidos del decomp. No se trata de una medición de GPU.

Una muestra independiente de aproximadamente una pasada de cada 128 mide 15 entradas D3D9 en seis grupos. Constantes flotantes de vértices y píxeles, estados, asignación de texturas y shaders, buffers y formato de vértices, y DrawPrimitive/DrawIndexedPrimitive. Incluye aciertos de caché. Es otra vista de las mismas pasadas. No sumar ambas vistas ni suponer que toda preparación de material se concentra en setup. Tampoco atribuir el tiempo de submit exclusivamente a la GPU.

Usar python tools/render-report.py ruta/cache-experiment.log --mode G --first 4 --last 7 desde el repositorio, adaptando las ventanas tras la carga. g_stages y g_bridge indican pasadas muestreadas de cada tipo. Cada par g_* contiene llamadas observadas y nanosegundos de CPU acumulados. El informe descuenta el coste de reloj estimado y normaliza por el número de pasadas de cada muestra. Revisar repeticiones y contrastar con F en esta misma compilación antes de estimar ahorro. Los cambios en frecuencias, NPC y carga del perfilador pueden sesgar la comparación.

### Camp McCarran · G en frío, sesión 1797574025

Perfil (`../pixel-bench/camp-G-1797574025-cold.log`). Bloques 3–6, 1200 cuadros tras excluir cargas. 30,00 FPS, 52,10 ms CPU total/cuadro, superficie 32,9 a 34,9 °C y tope BIG de 2850 a 2802 MHz. En F frío fueron 29,95 FPS y 51,59 ms, con menos temperatura inicial. Sin discrepancias ni descartes en la muestra. 17 rutas, 0,014 ms CPU/cuadro.

BSBatchRenderer 13,975 ms y Standard 11,328 ms. En 20 917 pasadas muestreadas, PrepareB (virtual +0x7C, retorno B98FE3) 3,309 ms/cuadro, estable entre 3,29 y 3,33 en los cuatro bloques. Setup especial 2,168, envío 2,125, fin de geometría 2,087 y PrepareA 1,577 ms. En 20 685 pasadas independientes, buffers 1,552, dibujo D3D9 1,518 y constantes VS 1,146 ms. No sumar vistas. Las estimaciones de etapas acumulan unos 11,92 ms frente a 11,33 del total independiente. Perfilar en caliente y resolver destinos reales de PrepareB antes de sustituir funciones.

### Camp McCarran · G a los 8 min 44 s, sesión 1797574025

Perfil (`../pixel-bench/camp-G-1797574025-followup.log`) y sensores (`../pixel-bench/camp-G-1797574025-followup-1797574549.txt`). Bloques 46–49 frente a 3–6, 1200 cuadros por tramo. 27,41 frente a 30,00 FPS. 64,76 frente a 52,10 ms de CPU total por cuadro. Estado térmico 1, superficie 40,74 °C, tope BIG 1826 MHz. BSBatchRenderer 21,09 ms y Standard 17,07 ms. PrepareB 5,11 frente a 3,31 ms con 1263 frente a 1250 llamadas estimadas por cuadro. Setup 3,25, submit 3,04, geo_end 3,02 y PrepareA 2,24 ms. D3D9 en muestra independiente, dibujo 2,21 y buffers 2,10 ms. Navegación 0,156 ms/cuadro. Cero discrepancias y descartes en la muestra. Faltan unos 3,15 ms de tiempo de cuadro para 30 FPS. No asumir que el tiempo de CPU inclusivo de PrepareB es recuperable.

[Investigación de PrepareB y pruebas ARM64 aisladas en el Pixel 7](PREPAREB.md). Primer candidato C4C2D0 sin skin. Falta medir cobertura en partida.
Instalada cpu6 A–H con ambas funciones nativas. [Condiciones y lectura del modo H](PREPAREB.md).

### Camp McCarran · H inicial, sesión 1797575473

Registro (`../pixel-bench/camp-H-1797575473-cold.log`). Bloques 4–7 tras la carga. 1200 cuadros en 40,05 s, 29,96 FPS, CPU de proceso 53,18 ms/cuadro. Lecturas térmicas durante los bloques 6–7 de 37,8 a 38,2 °C, límite BIG de 2507 a 2401 MHz y estado 0. La referencia inicial G era más fría. PrepareB de 3,309 en G a 2,909 ms en H, Standard de 11,328 a 11,300 ms, BSBatchRenderer de 13,975 a 13,946 ms. Aún sin evidencia de ahorro global. ShadowLight y Lighting30 representan el 87,9 % de destinos de PrepareB. La inversa directa se usó 1 317 044 veces y la conversión 2 671 550. 15 684 comprobaciones sin discrepancias, ninguna ruta desactivada. Las llamadas a la inversa incluyen rutas ajenas al despacho estándar. Pendiente comparar al llegar al límite BIG de 1826 MHz.

### Camp McCarran · H en caliente, sesión 1797575473

H 38–41 (`../pixel-bench/camp-H-1797575473-hot.log`) frente a G 46–49. Límite BIG leído al final 1826 MHz en ambos, superficie 40,55 y 40,74 °C. H 26,41 frente a G 27,41 FPS. CPU total 65,05 frente a 64,76 ms/cuadro. PrepareB 4,357 frente a 5,110 ms, 1198 frente a 1263 llamadas estimadas por cuadro. El bloque 40 de H bajó a 1858 pasadas. H 48–51 (`../pixel-bench/camp-H-1797575473-hot2.log`) con 1262 llamadas de PrepareB, 4,654 ms, 25,79 FPS, límite final 2048 MHz. Ninguna discrepancia de matrices en los tramos. La conversión directa tardó 72 y 85 ns más por comprobación en las muestras emparejadas. Probar inversa sola y medir sin perfilado detallado antes de conservar la conversión.

### Modo I · cpu7 en Pixel 7

Experimental A–I instalada, versión 0.1.0-alpha.4-cpu7. SHA256 de la APK 6b9c25a5f10b531fef58e968f0d337d7691673c0651acf0e939e793e2dd1ab10. 11 archivos de guardado intactos y Alpha sin cambios. Pasaron los nueve modos sintéticos y la prueba diferencial de I (200 000 inversas y 100 000 conversiones originales). Los fallos inyectados en los ensayos son deliberados.

I mantiene las cachés de E y acelera únicamente la inversa compatible de ShadowLight y Lighting30. Conserva la conversión B71A40 original. Tras 128 comprobaciones correctas por ruta comprueba aproximadamente 1/4096 y mantiene el resultado original en comprobaciones y discrepancias. Desactiva el perfil de dibujo, los tiempos por llamada y el histograma de luces. Protecciones de navegación activas. Cada 300 cuadros i_shadow e i_lighting30 indican ejecuciones directas, retornos al original, comprobaciones, discrepancias y desactivación.

Analizar con python tools/render-report.py ruta/cache-experiment.log --mode I --first 4 --last 7 ajustando las ventanas tras la carga. Comparar H e I en Camp McCarran con condiciones térmicas similares. Cambian tanto la instrumentación como la conversión, por lo que esa comparación no aísla por sí sola el efecto de la inversa. Pendiente medir en partida.

### Camp McCarran · I inicial, sesión 1797576528

Perfil (`../pixel-bench/camp-I-1797576528-cold.log`). Bloques 2–5 tras la carga, 1200 cuadros en 40 s. 30,00 FPS, CPU 51,645 ms/cuadro, peor intervalo 43,02 ms. G 3–6 dio 30,00 FPS y 52,104 ms, H 4–7 dio 29,96 FPS y 53,175 ms. Diferencia de CPU de I frente a G −0,88 % y frente a H −2,88 %. I registró 33,05 °C al final del bloque 2 y 35,22 °C al final del 6, tope BIG 2850 MHz y estado térmico 0. H empezó más caliente. 1 320 876 inversas directas, 144 000 retornos originales y 324 verificaciones sin discrepancias. No aislar el ahorro de la inversa de los cambios de instrumentación. Pendiente comparación en caliente.

[ShadowLightShader y constantes](SHADOWLIGHT.md). Se verificaron cuatro llamadas adicionales a la inversa sin skin y el flujo de datos de c25 en ARM64. Pendiente comparación en partida.

### G · repetición en caliente, sesión 1797577289

Registro (`../pixel-bench/live-G-1797577289.log`). Bloques 24–27, 1200 cuadros en 48,77 s, 24,60 FPS, CPU 69,67 ms/cuadro. Al final, superficie estimada 41,03 °C y límite BIG 1826 MHz. Batch 24,37 ms, Standard 19,49, PrepareB 5,90 ms y setup especial 3,37 ms para unas 1000 llamadas por cuadro. Navegación 0,063 ms. La zona y la cámara no se reconfirmaron. No atribuir a I la diferencia entre sesiones sin repetir el control.

### Modo J en Pixel 7

Instalada New Vegas CPU A-J, 0.1.0-alpha.4-cpu8. APK SHA256 fc519c3173800f24463d7e7ac3c8efb5f7fa716f511abf3e2f837c34ec597b91. Alpha conserva su biblioteca original y los 11 archivos de guardado coinciden por SHA256.

J extiende I con la inversa ARM64 en cuatro rutas de iluminación sin skinning. ADT (B7DE82), ADT4 (B7DF75), pass209 (B7E089) y Px (B7E242). Por cada 300 cuadros, j_adt, j_adt4, j_pass209 y j_px registran llamadas directas, retornos al original, verificaciones, discrepancias y estado de desactivación. Cada ruta se desactiva por separado si falla la comparación.

Pruebas sintéticas en el Pixel aprobadas para A-J y 700 000 matrices por modo en H, I y J. Se inyectó una discrepancia en la ruta 0 para probar el aislamiento. Ninguna discrepancia en las cuatro rutas nuevas. Los FPS de esas pruebas no representan al juego.

Pendiente comparar J con I en Camp McCarran con el mismo guardado, cámara fija, temperatura inicial similar y sin refrigeración externa. Registrar FPS, CPU por cuadro, frecuencias y contadores en frío y tras 5 y 10 minutos. Comprobar iluminación y sombras.

### Camp McCarran · J inicial, sesión 1797614848

Perfil (`../pixel-bench/camp-J-1797614848-cold.log`) y frecuencias (`j-cold-live.txt`). Bloques 2–5 sin carga, 1200 cuadros en 40 s. 30,00 FPS, CPU de proceso 51,0445 ms/cuadro, peor intervalo 44,51 ms. I 2–5 registró 51,64525 ms y G 3–6 registró 52,104 ms a 30 FPS. Diferencia observada de −1,16 % frente a I y −2,03 % frente a G. J tuvo p95 por bloque de 37,67 a 38,38 ms, frente a 36,80 a 37,86 en I. Superficie actual de 32,59 a 33,84 °C durante las lecturas hasta el bloque 6, estado térmico 0. BIG promedio de 2841 MHz en 31 lecturas. J algo más frío, sin aislar el efecto del cambio.

ADT ejecutó 1 164 910 inversas directas y 290 verificaciones sin discrepancias ni desactivaciones. Las otras tres rutas nuevas no tuvieron llamadas en esta vista. Pendiente comparar en caliente.

[Análisis posterior a L, mapas, luces, búferes y microprueba COM](OPTIMIZACIONES_POST_L.md).

[Revisión de afinidad, cola de tareas y texturas después de O](NUCLEOS_Y_TEXTURAS_O.md)

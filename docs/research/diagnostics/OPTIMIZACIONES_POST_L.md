# Camp McCarran · prioridades después de L

## Qué se midió

Perfil L a los 5 min 53 s (`../pixel-bench/camp-L-1797617014-353s.log`), sesión 1797617014, bloques 30–33. 1200 cuadros, 30,00 FPS y 54,291 ms de CPU de proceso por cuadro. Al final, superficie 38,65 °C, estado 0 y límite de los X1 de 2507 MHz. La prueba aislada de bloqueos se ejecutó después de extraer la muestra. NEON dio 1975,50 ejecuciones directas por cuadro y 598 verificaciones sin discrepancias. Todavía no se alcanzaron las condiciones del G caliente de referencia.

| Etapa | L inicial 3–6 | L 30–33 | Llamadas/cuadro 30–33 |
|---|---:|---:|---:|
| Luces B78A90 | 0,816 | 0,955 | 1114 |
| Mapa +30 | 0,478 | 0,570 | 1114 |
| Mapa +34 | 0,375 | 0,450 | 1114 |
| Dirección ADT | 0,422 | 0,516 | 993 |
| TransformCoord de posición | 0,071 | 0,078 | 177 |
| TransformNormal | 0,081 | 0,109 | 962 |
| Normalize | 0,095 | 0,119 | 962 |

Estimaciones de ms de CPU por cuadro. Las tres últimas filas están dentro de luces. Los dos mapas y luces son llamadas separadas, suman 1,976 ms en 30–33. Es su coste total, no un ahorro disponible. La CPU agregada de varios hilos puede superar el tiempo de pared del cuadro. Las comparaciones térmicas necesitan frecuencia efectiva, cámara y carga similares.

## Mapas y luces

[Script de tablas y llamadas](../recompiler-audit/render-map.py) y [constructores de shaders](../recompiler-audit/prepareb-map.py). Las tablas son evidencia estática. Registrar destinos en partida para medir cobertura y posibles clases derivadas.

* B7DAB0 (`../../fnv_decomp/src/bsshader/shadowlightshader.cpp#L15889`) llama al slot +78 de los mapas del shader en +30 y +34. La tabla 010EF544 de NiD3DShaderConstantMap lleva a ConfigureShaderConstantMap E826D0 (`../../fnv_decomp/src/gamebryo2.2/corelibs/niconsolerenderer/nid3dshaderconstantmap.cpp#L311`). Primero actualiza el último programa, procesa entradas definidas y después las demás. Instrumentar E82767, E8280D (VS), E8283B (PS), E8285C, E828A3, E828BF, E828F2 y E8292F por mapa. Medir número de entradas activas, registros y aciertos de la caché actual en cada rama. Si dominan VS/PS directos, probar un recorrido nativo de entradas simples. Conservar orden, contadores, nombres, errores y rutas virtuales. No omitir el mapa por identidad del programa. No repetir una llamada ya enviada al retornar a la ruta original.
* UpdateLightPass (`../../fnv_decomp/src/bsshader/shadowlightshader.cpp#L12029`) modifica el número de registros según la pasada y recorre hasta diez luces. B78B65 llama a B70820 (`../../fnv_decomp/src/bsshader/bsshaderlightingproperty.cpp#L520`). La etiqueta UpdateWaterTint es engañosa. La función prepara dirección, color, atenuación, LOD y datos por índice, con límite propio de ocho. Las tres operaciones vectoriales medidas suman 0,306 ms de 0,955. Los 0,649 restantes incluyen bucle, propiedades y otras ramas. Medir B70820 aparte antes de atribuirle ese resto. Probar luego la aritmética de color y posición con salida paralela, preservando efectos globales y llamadas virtuales. Evitar una caché basada solo en la identidad de la luz, incluso con cámara fija.

## Otras rutas

Perfil G en caliente (`../pixel-bench/camp-G-1797574025-followup.log`), 46–49. Son dos vistas superpuestas del mismo trabajo, en otra sesión.

1. El sitio B99099, etiquetado submit, tiene como candidato +6C de ShadowLight y Lighting30 a E812F0 (`../../fnv_decomp/src/gamebryo2.2/corelibs/niconsolerenderer/nid3dshader.cpp#L2142`). Prepara la declaración, llama a E71FE0 en la ruta normal y vuelve a enlazar streams e índices en E813F6 y E81410. Submit completo dio 3,040 ms. La vista D3D9 estima 4702 llamadas de búferes y declaraciones por cuadro con 2,095 ms. No sumar. Medir repeticiones reales por dispositivo, stream, recurso, generación, offset y stride. DXVK ya evita reenlazar estados idénticos tras adquirir el bloqueo. Conservar grabación de estados, Reset, Draw*UP y manejo de recursos retirados.
2. En B990AA el nombre geo_end oculta el dibujo. NiTriStrips y NiTriShape pasan por A71D70 y A74600, luego NiDX9Renderer +1B8 y +1B4 conducen a E74840 y E745A0. Los 3,022 ms incluyen envío. No se pueden eliminar como limpieza ni sumar al dibujo de la vista D3D9.
3. PrepareA dio 2,236 ms en G. ShadowLight +78 lleva a B7D200 (`../../fnv_decomp/src/staging/blk_00b60000_o2.cpp#L13857`). Medir llamadas de texturas difusas B7C0A0, normales B7C0E0 y aplicación de estados por pasada. Una textura idéntica puede cambiar de etapa o parámetros. En G las cachés globales ya evitaban 83,4 % de constantes PS, 26,9 % de VS y 88,0 % de sampler. Falta atribuir aciertos por origen.

## Microprueba de consultas COM

[Generador](../recompiler-audit/pair-check.py) y resultados (`../recompiler-audit/pair-result.txt`). Extrae el código de validación de d3d9_bridge.cpp de Alpha, usa memoria sintética y desactiva la traza. En el Pixel se alternaron nueve pares de series de 400 000 consultas de dispositivo y recurso sin contención. Se comprobaron recursos nulos y cambios de tabla, ID, interfaz y generación. Medianas en ns por par.

| Núcleo | Dos bloqueos | Un bloqueo | Diferencia por par, mediana |
|---|---:|---:|---:|
| 6 | 73,83 | 38,36 | 34,34 |
| 4 | 72,75 | 36,07 | 36,67 |

Candidato para M. Tomar una sola vez g_lock, validar ambos objetos con host_locked y liberar antes de entrar a DXVK. Mantener traza original si está activa. No almacenar punteros entre llamadas. Validar concurrencia y vida útil por separado. A 4702 pares serían 0,161 ms de CPU por cuadro en el núcleo 6. Es un escenario optimista para el grupo de búferes porque SetFVF y recursos nulos no requieren dos consultas. Medir también texturas y shaders. No hay medición en partida de esta modificación.

Probar en M un cambio por vez frente a L con los mismos contadores. Medir pares efectivos, errores y tiempos por cuadro, más una ronda con perfil reducido. Probar carga, Pip-Boy e interiores antes de considerar Alpha.

## M instalado en Pixel 7 · cpu11

APK local .work/new-vegas-cpu-abcdefghijklm.apk, SHA256 34ac3686d70fbc07f9977fa196e5e678ae833385f694d813edfebc7f46886149. Actualización firmada con la misma clave que L. Los 11 archivos de guardado y la biblioteca Alpha coinciden.

[Implementación](../../../tools/nv_pairs.h) y [generador](../../../tools/profile-work.py). M mantiene NEON y el perfil de L. Agrupa las consultas COM del dispositivo y el recurso bajo un bloqueo, conservando las validaciones de cada uno. Lo suelta antes de invocar el controlador. Con traza D3D completa se conserva el camino original. No se omiten envíos de búferes.

Ejecutar python tools/render-report.py archivo.log --mode M --session NUMERO --first INICIO --last FIN. Cada 300 cuadros m_stream, m_indices, m_decl, m_fvf, m_tex, m_vs y m_ps indican llamadas, consultas agrupadas con dos direcciones no nulas, repeticiones, errores de envío o referencia y exclusiones del contador. FVF no necesita segundo objeto. Para texturas y shaders solo se miden las llamadas, pares y errores. El porcentaje se calcula sobre llamadas válidas observadas. Una repetición indica los mismos argumentos de configuración que el último envío observado para ese estado. No demuestra que se pueda eliminar sin efectos. Comparación por dispositivo, identidad y generación del recurso, stream, desplazamiento y stride. Declaración y FVF comparten estado. Se invalida el historial ante cambio de hilo, presentación, reset, bloques de estado, Draw*UP y cambios de frecuencia del stream, entre otros.

Pruebas en el Pixel con registro sintético y puente generado. Referencias obsoletas, ID reutilizado, recursos nulos, cambio de dispositivo, generación, offsets, stride, FVF, errores, cambios de hilo y estados. El controlador simulado recibió 2000 envíos y se contaron 1999 repeticiones. También pasaron A–M y matrices. Pendiente comparar en partida M/L, coste neto de la instrumentación incluido. Revisar que k_wvp siga activo, m_* no muestre errores y que la carga gráfica sea comparable antes de interpretar diferencias.

### M inicial · Camp McCarran, sesión 1797617847

Perfil M (`../pixel-bench/camp-M-1797617847-cold.log`) bloques 2–5 frente a L (`../pixel-bench/camp-L-1797617014-cold.log`) 3–6. 1200 cuadros por modo, 30,00 FPS en ambos. M 50,310 frente a L 51,370 ms CPU/cuadro (−2,06 % observado). M llegó más caliente, superficie 34,80 a 37,37 °C, X1 media de 2730 MHz en 31 lecturas y límite final 2252 MHz frente a 32,43 °C y límite 2850 en L. Sin aislar causalidad. M registró 2 339 433 productos NEON y 567 comprobaciones sin discrepancias.

8 126 218 pares con dos argumentos no nulos, equivalentes a 6771,85 adquisiciones menos del bloqueo COM por cuadro frente a consultas separadas, sin medir contención. 1 915 220 repeticiones sobre 5 827 468 configuraciones de streams e índices (32,87 %, unas 798 de cada tipo por cuadro). Con 135 699 declaraciones sin repeticiones y cero FVF resulta 32,12 %. Sin errores ni exclusiones. No se omitieron envíos. Priorizar la evaluación de streams e índices, descartar la caché de declaraciones en esta vista.

## Modo N · caché de búferes

Instalada la experimental A–N cpu12 en el Pixel 7 con certificado de M. SHA256 de la APK 2f7591c6e24e2b51e657c12dcd06999fdebe842d5639d8eebec8ed00562f13c7. Guardados (11 archivos) y biblioteca Alpha sin cambios. Último registro anterior (`../pixel-bench/before-N.log`).

N extiende M con omisión de SetStreamSource y SetIndices únicamente para recursos no nulos validados y ya vinculados al mismo dispositivo. La clave incluye la generación del dispositivo y del recurso, stream, offset y stride. Se conserva el envío al cambiar de estado, al grabar bloques, en llamadas concurrentes o reentrantes, durante presentaciones, reset, Draw*UP y con traza completa. El cambio de hilo y los errores invalidan el historial. La lectura de comprobación libera las referencias del controlador. Se comprueban los primeros 64 aciertos de cada tipo y después aproximadamente 1 de cada 1024. Una lectura fallida o distinta desactiva ese tipo y devuelve el control a DXVK. No se omiten dibujos.

En el Pixel la prueba de los métodos generados con controlador simulado dio 1929 omisiones de vértices y 1934 de índices en 4000 configuraciones repetitivas. M envió las 4000. Se probó una divergencia deliberada y la desactivación aislada. Los tests de modos A–N y de matrices pasaron. Pendiente comparar juego real con M, incluyendo coste de los controles, cambios de celda y Pip-Boy.

Usar python tools/render-report.py archivo.log --mode N --first INICIO --last FIN. Los campos n_stream y n_indices miden omisiones, verificaciones, discrepancias y desactivación. Las repeticiones m_stream y m_indices incluyen las verificaciones y los envíos omitidos. No sumar ambos contadores.

### N inicial · Camp McCarran, sesión 1797636663

Primeros 1200 cuadros (`../pixel-bench/camp-N-1797636663-cold.log`), bloques 3–6 tras la carga. 29,19 FPS, 58,261 ms CPU/cuadro frente a 30,00 y 50,310 en M. Superficie 36,95 a 38,53 °C. X1 media 2111 MHz en 34 lecturas frente a 2730 MHz en M. Bloque 4 con un intervalo de 248 ms y bloque 5 con menos actividad. 847 943 omisiones de vértices y 847 912 de índices, 32,85 % de las solicitudes, 1625 comprobaciones sin diferencias.

Tramo con volumen similar a M (`../pixel-bench/camp-N-1797636663-followup.log`) bloques 6–9, solapa un bloque con la primera muestra. 28,34 FPS y 68,655 ms CPU/cuadro, superficie final 39,32 °C y estado térmico 1. 1 915 790 omisiones en 1200 cuadros, 1596,49 por cuadro y 32,68 % del total. 1846 controles sin discrepancias ni desactivaciones. Repetir M/N con refrigeración y frecuencias similares antes de atribuir diferencias a la caché.

### N repetido en frío · sesión 1797642629

Perfil (`../pixel-bench/camp-N-1797642629-cold.log`), bloques 2–5, 1200 cuadros. Superficie de 29,79 a 32,62 °C, estado 0 y X1 (`../pixel-bench/N-1797642629-X1.txt`) a 2838,5 MHz de media. N 29,93 FPS frente a M 30,00, CPU 51,225 frente a 50,310 ms/cuadro (+1,82 %). Intervalo máximo 103,80 frente a 53,43 ms. Carga similar con 2432 frente a 2428 envíos solicitados de cada tipo por cuadro. N omitió 957 751 de vértices y 957 699 de índices, 32,81 % del total y 99,90 % de las repeticiones. 1846 comprobaciones sin discrepancias. No hay ahorro neto demostrado. M empezó a 34,80 °C y promedió 2730 MHz. Repetir M/N en condiciones equivalentes antes de atribuir causalidad.

## Modo O · M y NEON con perfil reducido

Instalada New Vegas CPU A-O, 0.1.0-alpha.4-cpu13, SHA256 aedd988b1a08650d431f65fc076b1484f25781765d85ad68bb095bbc7b9a0b3e. Certificado de N, 11 guardados idénticos, Alpha intacta. Registro previo (`../pixel-bench/before-O.log`).

O conserva las consultas agrupadas de M y los cálculos de matrices y proyección NEON. Envía todas las configuraciones de búferes. Omite seguimiento de estados por envío, contadores de pares, métricas por etapa de iluminación y conteos por ejecución directa de matrices. Conserva las verificaciones de resultados, protección por ruta, diagnósticos y las cachés VS, PS y sampler. No equivale a eliminar toda instrumentación.

Cada 300 cuadros se registran FPS, CPU de proceso por cuadro, percentil 95, máximo, fallos y verificaciones. Usar python tools/render-report.py archivo.log --mode O --session NUMERO --first INICIO --last FIN. o_inverse y o_neon cuentan muestras comparadas, no ejecuciones directas. o_bad indica discrepancias y o_off las rutas desactivadas (bits 0–6 matrices, 7 proyección). No inferir ahorro de CPU del tamaño del registro.

Pruebas en Pixel A–O, incluyendo 4000 envíos simulados en O con consultas agrupadas y sin seguimiento por búfer, 100 000 proyecciones y 700 000 matrices en O. La discrepancia deliberada quedó aislada en el ensayo. Pendiente comparar O con M en Camp McCarran usando el mismo guardado, cámara, refrigeración y frecuencias similares. Excluir bloques de carga.

## O inicial en Camp McCarran, sesión 1797643079

Registro (`../pixel-bench/camp-O-1797643079-cold.log`) bloques 2–5 tras carga, 1200 cuadros. O 30,01 FPS y CPU 50,875 ms/cuadro frente a M 30,00 y 50,310 (+1,12 %). Peor intervalo 52,29 frente a 53,43 ms. 647 controles de inversas y 619 de NEON, sin diferencias ni desactivaciones. Sin ahorro neto demostrado en frío.

Lectura inicial BIG 91 °C, superficie 33,71 °C. Serie posterior (`../pixel-bench/camp-O-1797643079-cold-sensors.txt`) de 36 lecturas de frecuencia y 10 de temperatura durante 40 s, parcialmente solapada con la muestra inicial. Medias A55 1633 MHz y 76,4 °C, A78 600 MHz y 74,8 °C, X1 2815 MHz y 86,2 °C. GPU media 64,2 °C. Superficie final 36,59 °C y batería 31 °C. Estado 0. Tope X1 final 2802 MHz. M promedió 2730 MHz y terminó con superficie a 37,37 °C. Sin históricos internos equivalentes para M.

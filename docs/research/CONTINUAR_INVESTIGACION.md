# Fallout: New Vegas en Android

Bitácora histórica hasta CPU29. Para ver el estado actual, consulta el [índice](../README.md) y la [fase 3.2](../../tools/cpu29.md). Las rutas de archivos privados corresponden al entorno de pruebas.

## Candidato 0.1.0-alpha.1

Instaladas en el Pixel 7 la actualización de desarrollo (Fallout: New Vegas, con los datos existentes) y New Vegas Alpha (instalación independiente sin datos). Los 11 archivos de guardado conservaron su SHA-256. Ambas APK usan el mismo launcher y las mismas bibliotecas. El modo de dibujo es el original, sin el experimento B/C. El equipo hará las pruebas de juego. [Resumen y pendientes](diagnostics/PRIMERA_VERSION.md). No se creó una publicación en GitHub.

[Agrupación de geometría](diagnostics/VIABILIDAD_RENDERIZADOR.md). En la compilación anterior new-vegas-batch-portal-O2, el Save 16 cargó en la sesión 31560. Cero tiras agrupables dentro de cada bucle en 960 cuadros.

### Cierre al reconectar portales, sesión 31027

Traza (`apk-build/batch-31027-crash.log`) y registro (`apk-build/batch-31027-all.log`). A las 22:26:02, durante EndLoadGame → ResetObstacles → ReconnectPortals (`../fnv_decomp/src/fallout_shared/pathfinding/navmeshobstaclemanager.cpp#L6486`) → f_558200 → f_44DDC0 se produjo SIGSEGV. La instrucción ARM64 de lectura en 0x23a2d04 usa x8 como base y w11=0x41. El contador de triángulos está en +0x38+8, compatible con un puntero de malla 1 en el segundo obstáculo (retorno 0x6C3DAF). No hay evidencia de que la causa sea el dibujo. No usar las ventanas de carga para evaluar agrupación.

[Protección local](recompiler-audit/portal-guard.py) en los dos sitios que consultan el contador. Omite ese portal cuando la referencia es baja o desbordaría la lectura, antes de modificar la pila. Registra FNVPortal una vez por sitio. [Ensayo de ramas ARM64](recompiler-audit/portal-check.py) superado. No identifica al escritor de la referencia ni repara la malla. Comprobar navegación de NPC y transiciones si se registra un descarte.

### Guardados compartidos entre Pixel y PC

**Windows → Android confirmado el 15 de diciembre de 2026.** el equipo cargó en el Pixel 7 el Save 169 de Windows (Courier, Mojave Wasteland, 25 h 23 min 57 s). Se copió el archivo `.fos` por ADB sin conversión desde `Documentos/My Games/FalloutNV/Saves` a `files/game/port/save/Documents/My Games/FalloutNV/Saves`. La copia y el original coincidieron en SHA-256 (`686f341de4196e7af5e6e66a9ae9860a8ca04363181eb20ccd8c2d258220624e`). Los 10 archivos previos del Pixel quedaron intactos.

**Pendiente Android → Windows.** Desde el Save 169, crear una partida manual nueva en el Pixel. Con el juego cerrado y ambas carpetas respaldadas, copiarla a Windows sin sobrescribir archivos y comprobar que New Vegas iniciado desde Steam carga el avance nuevo. Si funciona, evaluar botones de importación y exportación en el launcher.

La transferencia fue local. La sincronización con Steam Cloud queda sin probar. [Configuración de Auto-Cloud para 22380](https://steamdb.info/app/22380/ufs/) y [documentación de Valve](https://partner.steamgames.com/doc/features/cloud).

Versión experimental math A/B O2 (`new-vegas-math-AB-O2.apk`) instalada y probada. [Pruebas, controles y análisis](diagnostics/TEXTURAS_Y_RENDIMIENTO.md).

### BSBatchRenderer y NiCullingProcess, 15 de diciembre

[Investigación y prueba reproducible](diagnostics/ESCENA_Y_VISIBILIDAD.md). Siguiente medición recomendada, identificar las pasadas y geometrías que generan las llamadas de dibujo. El motor ya agrupa por pasada y descarta mediante seis planos. La prueba aislada de clasificación ARM64 coincidió en 65.536 casos. Sigue fuera del APK.

### Cámara en The Strip con el Pixel caliente, 15 de diciembre

PID 28565, nivel térmico 1 en todas las muestras. Frente (`apk-build/fnv-session.rjALRk/front.log`) y suelo (`apk-build/fnv-session.rjALRk/floor.log`). Reproducir con `python -B new-vegas-local/diagnostics/camera_ab.py front 143529` y `python -B new-vegas-local/diagnostics/camera_ab.py floor 143605`. Se excluyó el giro. Intervalos perf5 de 59,1 y 57,6 s. FPS 23,81 → 29,88. CPU del proceso 188,8 → 155,6 %, equivalente a 79,3 → 52,1 ms de CPU acumulada por cuadro. GPU 48,9 → 31,8 %. Superficie media 40,39 → 39,97 °C. El límite medio del grupo grande subió de 1,94 a 2,38 GHz. Una sola secuencia con tope de 30 FPS.

En 16 y 20 cuadros muestreados dentro de ventanas completas, llamadas por cuadro de dibujo 2764 → 367, constantes VS 8364 → 1284, texturas 2129 → 241, composición 4652 → 3043 y UpdateDownwardPass 1649 → 1651. Los tiempos por categoría tienen pocas muestras. Priorizar separar pasadas, luces y geometría visible antes de modificar IA. Cambiar la cámara también puede alterar el trabajo visual de NPC y no mide su IA por separado.

### Sampler MT y constantes VS, 15 de diciembre

APK instalado (`new-vegas-sampler-mt-vs-AB-O2.apk`), SHA-256 bfad2f6dbabfb904d304bf7634abbeacc56049466a17251bc3a7e077c3525720. Nueve archivos fos idénticos. Monitor de la siguiente sesión en `/data/local/tmp/fnv-session.rjALRk`. Modo B y perfil reducido habilitados. Falta medir en partida.

En el último registro anterior (`apk-build/light-live/final-before-mt.log`), 80 de 26.397.661 solicitudes de sampler omitidas al desactivarse por varios hilos. De 1.235.221 solicitudes de constantes de vértices muestreadas, 366.592 iguales completas (29,68 %) y 53.087 parciales. Son oportunidades estimadas.

[Cachés](../../tools/nv_sampler.h) con exclusión breve sobre metadatos, sin mantener el bloqueo mientras se llama al controlador. Las escrituras simultáneas al mismo estado impiden publicar resultados ambiguos. VS compara bytes de hasta 16 vectores contiguos, reenvía solicitudes parcialmente distintas e invalida ante solapamiento temporal. Comparar nv-sampler y nv-vcache mediante work_report.py. Revisar también cross_hits, overlaps, stale, mismatches y disabled. Propiedades debug.fnv.sampler y debug.fnv.vcache independientes, 0 apaga, check consulta cada coincidencia y 1 verifica periódicamente. Cambiar con el proceso cerrado.

[Pruebas](../../tools/light-check.py) en Pixel con controlador simulado. Pasaron cambios entre hilos, solapamientos durante lectura y escritura, rangos de constantes, discrepancias y 125 listas de luces. La presión del bloqueo, la corrección visual y la autonomía requieren validación real.

### Light Sampler A/B, 15 de diciembre

APK firmado (`new-vegas-light-sampler-AB-O2.apk`) sin instalar. SHA-256 `c312410f7be95c3b7d7b56e0666e31198c57d78ea93de03980390918fef3c46d`. Firma coincidente, alineación y biblioteca verificadas. Conserva las opciones matemáticas y NI Trace.

* [guard-runtime.py](../../tools/guard-runtime.py) protege diez lecturas de spLight en seis recorridos B70590–B707D0. Si falta el objeto interno se omite la entrada por la rama ya usada para una luz oculta. nv-light registra sitio, propietario, entrada, valor y llamador. No resuelve por qué se perdió el objeto. Si la luz debía estar activa, podría faltar en la imagen.
* [nv_sampler.h](../../tools/nv_sampler.h) y [profile-work.py](../../tools/profile-work.py) omiten solicitudes iguales de SetSamplerState en etapas 0–15 tras éxito. Se invalida al presentar (el overlay táctil cambia estados), crear o reiniciar dispositivo, grabar o aplicar bloques de estado y cambiar dispositivo. Si interviene otro hilo de envío se deja de omitir. El modo predeterminado verifica una coincidencia de cada 1024 mediante GetSamplerState y desactiva la caché ante discrepancia. Con el juego cerrado, `adb shell setprop debug.fnv.sampler 0` desactiva, `check` verifica cada coincidencia y `1` restaura el muestreo. Los modos internos registrados son 1 apagado, 2 muestreo y 3 verificación completa.
* El decomp (`../fnv_decomp/src/staging/blk_00b60000_o2.cpp`) muestra escrituras de uno y varios registros, incluidas secuencias desde el registro 25. El perfil anterior solo cotejaba la última petición de idéntico rango. nv-vs compara cada vector de cuatro componentes por dispositivo y fotograma, mide coincidencia total o parcial e identifica el registro inicial más solicitado. No altera shaders. Los bloques de estado pueden cambiar el valor real. Las coincidencias son candidatas para estudiar.
* Se redujo la frecuencia de medición de tiempo de 1/64 a 1/256 y la captura de cuadros de 62 a 26 en 1800 en el ensayo sintético (`recompiler-audit/work-light.log`). Diferencia de medianas de CPU con y sin perfil de 3173 ns por cuadro frente a 9303 ns antes. El ensayo no incluye DXVK ni el nuevo comparador de constantes.
* [Prueba ARM64](../../tools/light-check.py) con clang++ del NDK en Pixel 7. Pasaron 125 listas de tres luces para ambos tipos de contador e iterador, pruebas de caché con dispositivo simulado y cambios parciales y solapados de constantes. Pendiente validar en partida. Revisar nv-light, nv-sampler disabled, avoided, mismatches y nv-vs con [work_report.py](../../tools/work_report.py). Comparar con caché apagada manteniendo el mismo modo matemático, escena y temperatura. No atribuir reducción de energía sin medirla.

### Cierre de iluminación en Work Profile, 15 de diciembre 08:42:54

APK instalado, modo B. Juego (`apk-build/work-crash-20261215-084317/game.log`), Android (`apk-build/work-crash-20261215-084317/android.log`), perfil completo (`apk-build/work-crash-20261215-084317/work.txt`). PID 26958, SDLThread 26985, Build ID 03c1942379873714a712c8259bd8eb4eba4bd04d. SIGSEGV en f_B707D0+0x70, PC 0x4f762b0. BDF790 → B707D0, GetNumberofActiveNonShadowLights. El registro x12 identifica ShadowSceneLight 0x7167e8f0. L_B707F9 carga spLight en +0xF8, suma 0x30 y lee un byte. x17=0x30, base invitada 0x74aaee6000, fallo en 0x74aaee6030. El puntero interno era cero. Se desconoce si faltaba inicializarlo o ya se había retirado. Los 21 mensajes address-return impresos no mencionan ese contenedor. Sin avisos de cascada, decremento desde cero ni modelo inválido. Próximo experimento local, registrar propietario, contenedor y estado y seguir L_B7080F para omitir únicamente la luz sin objeto. Revisar otros recorridos de la lista antes de generalizar.

32 ventanas completas. Excluyendo los primeros 300 cuadros por el arranque, 310 cuadros muestreados de 9300. SetSamplerState recibe 2772 solicitudes por cuadro, con 86,87 % de coincidencias sobre todas las llamadas y 0,985 ms estimados por cuadro para la categoría completa. Verificar invalidaciones antes de omitir llamadas. CPU del hilo en cuadros muestreados 34,43 ms frente a 31,94 ms sin muestra. Diferencia observacional, sin atribución causal. La última lectura perf5 fue de 26,79 FPS.

### Perfil de D3D9 y escena, 15 de diciembre

APK work-profile A/B O2 (`new-vegas-work-profile-AB-O2.apk`) preparado sin instalar. SHA-256 `7c98e738b292d00bd89328d2eaae40c9fa09302ca584def61b08e9d380f3fd20`. Verificados firma, alineación, igualdad de libmain.so y presencia de las trazas anteriores. Mantiene NI Trace y el selector matemático. El perfil se activa por defecto. Para comparar, con el juego cerrado usar `adb shell setprop debug.fnv.work 0` o `adb shell setprop debug.fnv.work 1` antes del arranque. No cambia estados ni suprime trabajo de render.

Aplicar [profile-work.py](../../tools/profile-work.py) con argumentos `new-vegas-local/gen Skyrim_Android/runtime` después de generar el puente y aplicar los otros parches. Usar --remove antes de regenerar. Se verificó reversibilidad de los tres fuentes y aplicación repetida. Compilar main con Ninja. Procesar una sesión mediante `python -B fallout-new-vegas-android-port/tools/work_report.py game.log`.

El muestreo sigue al hilo que presenta, en pares de cuadros separados por 43–74 cuadros sin muestra. Cada 300–301 presentaciones registra una ventana. Compara solicitudes D3D9 por dispositivo y clave dentro del cuadro. Las constantes se limitan a 16 registros y al último rango por etapa. Compara direcciones invitadas de recursos, sin verificar su generación. Bloques de estado, cambios indirectos o reutilización pueden invalidar una aparente coincidencia. Composición 62C250 compara los dos operandos completos, sus direcciones y el sitio de llamada, incluso entre cuadros del mismo par. Las colisiones de tabla pierden coincidencias. El recuento de nodos A5DD70 incluye llamadas anidadas, el tiempo se estima sobre las exteriores.

Los tiempos se estiman con CLOCK_THREAD_CPUTIME_ID en aproximadamente 1 de 64 llamadas elegibles y una lectura adicional de calibración. No sumar categorías inclusivas. El asterisco marca estimaciones inferiores a 50 ns por llamada o al 20 % del coste del reloj. Es una advertencia heurística. Comparar CPU de cuadros con muestra y sin muestra y realizar otra sesión con el perfil apagado para medir el coste real.

Prueba sintética en Pixel (`recompiler-audit/work-check.log`) con [work-check.c](../../tools/work-check.c). Se observaron 62 cuadros muestreados en 1800, 4000 solicitudes de estado y 5000 composiciones por cuadro. La mediana de tres lotes de 600 cuadros por modalidad fue 18.982 ns sin perfil y 28.285 ns con perfil. Diferencia media por cuadro en el lote mediano de 0,0093 ms. No ejecuta DXVK ni el recorrido real. Falta probar The Strip, obtener el reparto real y contrastar temperatura y consumo bajo la misma carga.

### NiPointer y NiRefObject, 15 de diciembre

[Resultados de la prueba ARM64, límites y siguiente captura](diagnostics/NI_REFERENCIAS.md). Pasaron 100.000 pares de operaciones balanceadas. La liberación en cascada simulada permitió reproducir una retención tardía. En la ruta de interfaz el 2 ya estaba presente antes de las dos asignaciones a nulo. Priorizar el origen de Tile+0x2C y la identidad del propietario antes de cambiar el orden de todas las asignaciones.

### Parche experimental de interfaz, 15 de diciembre

APK tile A/B O2 (`new-vegas-tile-AB-O2.apk`) preparado, sin instalar. SHA-256 `6fd61e355f3040b8e7e4df27a8f39d39adaeec7b9ff42b55ca81f4defe21c290`. Firma y alineación verificadas. Mantiene el interruptor debug.fnv.math. Último modo de la prueba anterior, A.

[Generador](../../tools/guard-runtime.py). En A04694 se verifica el modelo antes del cambio de contexto de render y se sale por A06DA7 si es inválido. A08A20 protege su copia antes de SeverExtraData y sigue la salida de modelo ausente. Tras la llamada virtual A04705 se comprueba otra vez y se restaura el contexto por A06D43. Se admiten los nulos normales. Se rechazan valores no nulos inferiores a 65536 o que desbordan la lectura de cuatro bytes en +0x18. El campo queda intacto, así que una actualización puede quedar pendiente o el elemento dejar de verse. La protección no cubre direcciones altas liberadas. La segunda aplicación del generador tampoco debe duplicar guardas cuando nv_trace_node está intercalado.

[Prueba ARM64](recompiler-audit/tile-check.py) en Pixel 7. Pasaron 13 casos sintéticos de las funciones generadas, con auxiliares simulados. Comprueba pila, FS, propietario, contexto de render y equilibrio de bloqueo. Falta probar HUD, mapa, inventario, pausa, carga y The Strip. Revisar tile-model y el modo al inicio. Un matched=1 solo indica la misma dirección en la tabla por hilo. No identifica una generación ni al escritor.

#### Cómo encontrar la primera escritura incorrecta

1. Comparar owner, vtbl, flags, prior y prior_site. Si aparece en A04705 después de un cero, seguir el método virtual de esa clase. Si ya llega corrupto a A04694, seguir las asignaciones anteriores y la vida del propietario. Confirmar que el tipo real coincide con el esperado antes de interpretar +0x2c.
2. Contrastar los accesos del C++ con el C generado y ARM64. El decomp de 4019A0 lleva el nombre WaitForSingleObjectEx pero su cuerpo decrementa una referencia. Comprobar semántica y argumentos antes de sustituir funciones. Seguir 66B0D0, 401970 y 40F6E0 en la ruta del modelo. El runtime ya usa operaciones atómicas secuencialmente consistentes en InterlockedIncrement/Decrement. Estas operaciones por sí solas no garantizan la vida del propietario.
3. Próxima instrumentación selectiva en los escritores confirmados. Guardar dirección, generación de asignación, valor anterior y nuevo, sitio e hilo. Distinguir una escritura incorrecta de un propietario liberado y reutilizado. En texturas aplicar el mismo método a nodo+8 y a su almacén, manteniendo los historiales separados.
4. Solo si se demuestra intercambio entre hilos, ensayar orden de memoria en el punto concreto de publicación. Comparar con la misma carga y medir coste por cuadro. No hay prueba de una causa común para los valores 1 y 2, ni de que el error sea exclusivo de Android.

### Cierre en The Strip, modo A, 15 de diciembre

**Hallazgo posterior al cruzar el decomp y la traza.** En game.log líneas 12064–12065, justo antes de SIGSEGV aparece `load callback: ignored invalid descriptor 00000002`. La etiqueta corresponde al guarda existente en f_A01750 (Tile::SeverExtraData), que lee el mismo campo +0x2C y sale por L_A017AF. El llamador f_A08A20 conserva su propia copia y sigue buscando el padre en +0x18. Instrumentar la entrada de DeleteModel y tratar valores bajos mediante la salida existente L_A08B0A antes de llamar a SeverExtraData. Verificar también la ruta posterior HasModel en f_A04640. No borrar el campo sin conocer su dueño. El bit 2 de flags en +0x30 activa la ruta, pero no demuestra que se haya copiado al puntero.

Juego (`apk-build/fnv-session.63LmsP/game.log`), Android (`apk-build/fnv-session.63LmsP/android-crash.txt`) y sensores (`apk-build/fnv-session.63LmsP/sensors.csv`). PID 14738, hilo 14767, Build ID 7d504a9eef42a92a25d0a6acd4ba175c3307b8b9. SIGSEGV en f_A08A20+0x120, PC 0x488a2c0, Tile::DeleteModel durante Tile::UpdateTile. ARM64 carga desde base invitada + 0x1a (x14=2 más 0x18). El modelo procede de this+0x2c y se vuelve a leer desde ebp-0x14 después de f_A01750. Comprobar en la próxima traza el valor antes y después de esa llamada y registrar el propietario. Aún no sabemos cuándo apareció el 2. Sin eventos nv-node ni node-skip.

Ventana común de 60 a 880 segundos desde el inicio de cada monitor, usando deltas de frames y CPU del proceso ponderada por intervalo. A 24,20 FPS y 190,0 % de CPU. B (`apk-build/fnv-session.zGsFZz/game.log`) 25,85 FPS y 189,6 %. Primera muestra térmica positiva a los 233 s en A y 217 s en B. Una sesión por modo, sin atribución causal. El monitor de A terminó con el proceso.

## Resumen de optimizaciones y estabilidad

**Pixel 7 · 15 de diciembre · 03:23.** Instalado y verificado `new-vegas-pose-growth-O2.apk`. Se conservaron los diez guardados y el límite de 30 FPS. Próximo monitor en `/data/local/tmp/fnv-session.FuTQ5L`. Sigue pendiente leer pose-step durante la carga. Usa O2, HotFunctions y MainProfile a 720p con el hilo principal en núcleos 4–7. Falta aislar la ganancia de las optimizaciones D3D9. Mantener ThinLTO fuera de la referencia mientras sus cierres sigan sin explicación.

### Rendimiento medido sin USB

La sesión anterior (`apk-build/fnv-session.Yo32jV/game.log`) con pose-table duró unos 23 min 47 s. El promedio del intervalo registrado fue **25,05 FPS**. Las ventanas incluyen cambios de escena y carga. Las cifras de CPU usan 100 % por núcleo ocupado. El límite de los núcleos 6–7 es el máximo permitido medio, no su frecuencia instantánea.

| Intervalo | FPS del motor | CPU | GPU | Superficie | Límite 6–7 |
|---|---:|---:|---:|---:|---:|
| 0–5 min | 28,32 | 166 % | 47,9 % | 36,8 °C | 2,46 GHz |
| 5–10 min | 25,96 | 185 % | 52,2 % | 40,3 °C | 1,88 GHz |
| 10–15 min | 26,28 | 191 % | 51,8 % | 40,9 °C | 1,69 GHz |
| 15–20 min | 22,77 | 190 % | 47,7 % | 41,0 °C | 1,66 GHz |
| Desde 20 min | 21,22 | 188 % | 45,3 % | 41,0 °C | 1,53 GHz |
| Último minuto | 18,79 | 184 % | 43,0 % | 40,9 °C | 1,49 GHz |

Los sensores (`apk-build/fnv-session.Yo32jV/sensors.csv`) registraron 41,29 °C de superficie máxima, 1,89 GiB de RSS máximo y batería del 52 al 40 %. La caída coincide con límites térmicos más bajos. Para aislar el efecto del calor, repetir el mismo recorrido y cámara con y sin refrigeración, mismo APK y temperatura inicial similar.

**Sesión node-history, PID 6723.** Registro completo (`apk-build/fnv-session.DUhMD6/game.log`) de unos 11 min 25 s hasta el cierre manual. 28,01 FPS del motor en el intervalo medido y 27,88 en el último minuto. Los 134 registros de sensores (`apk-build/fnv-session.DUhMD6/sensors.csv`) muestran 40,81 °C de superficie máxima. La muestra independiente de SurfaceFlinger (`pixel-bench/before-pose-growth-6723.json`) dio 29,98 FPS durante 15,3 s. Sin cierre nativo.

### Estabilidad y prioridades

1. **Transformaciones.** En el corte parcial se registraron 462 altas y dos omisiones en C796E0. Para el propietario 623191b0, los índices 2 y 3 recibieron 67990b44 y 67990c38. La capacidad pasó de 4 a 8, 16 y 32 con cambios de dirección. Unos 3,8 ms después, el mismo hilo 6752 leyó ambos valores a cero en 67aec518 con longitud 22 y capacidad 32. Ambos índices estaban dentro de rango. Instrumentar f_761540 y f_42FC00 antes y después de cada ampliación, y al terminar el llenado. Falta distinguir una copia incompleta, un borrado posterior o una escritura concurrente. Verificar también animaciones.
2. **Lista B6DD00.** La sesión larga terminó al leer 0x11 desde un nodo con valor 1. El APK vigente protege la búsqueda, transferencia y limpieza. Las pruebas aisladas pasaron. En el corte parcial no se activó la protección. Verificar matched y last_input si reaparece.
3. **Diagnóstico.** Se confirmó en el Pixel el primer archivo real `crash-00.log` de 2 037 379 bytes. La rotación conserva hasta diez registros nativos de 10 MiB. El CSV de sensores sigue separado. Quedan pendientes agrupación de cierres e integración con las métricas.
4. **Rendimiento.** Medir el coste de consultas COM repetidas sin relajar identidad ni generación. Separar los tirones de carga de celdas del descenso térmico sostenido. Los fallos históricos de navmesh y otras rutas no reproducidas siguen abiertos.

## Estado al retomar

### Análisis de cierres con fnv_decomp

[Informe navegable](diagnostics/crashes.md) y datos completos (`diagnostics/crashes.json`). El analizador usa el manifiesto local de Steam 1.4.0.525 (fnv_decomp 091be58e). Desde la raíz skyrim se regenera con `python -B fallout-new-vegas-android-port/tools/crash_report.py --decomp fnv_decomp --generated new-vegas-local/gen --out new-vegas-local/diagnostics new-vegas-local`. No necesita ADB para analizar los registros ya descargados.

Se encontraron 54 informes distintos tras excluir 4 copias. En 43 se identificó la primera función del juego. Otros 2 se localizaron en D3DX9 según las tablas locales, 7 en libGLES_mali.so y 1 en libc.so. Uno sin identificar. Son pruebas de diversas compilaciones. El registro ARM64 #-1 es el PC y #-2 es LR. El primer marco recompilado puede ser un llamador.

La ruta C7B4F0 construye el esqueleto del controlador ragdoll. C79680 lee la pose local y C79A50 la escribe. Falta comprobar pose-step con el APK pose-growth. B6D5E0, B6DA10 y B6DD00 corresponden al préstamo, devolución y mantenimiento de texturas renderizadas. El fallo de 0x11 se produce al acceder al elemento de la lista de texturas libres. Investigar primero la transición desde la lista de texturas en uso y comprobar si el nodo fue reutilizado. Esta evidencia no identifica a DXVK como causa.

### 15 de diciembre — Recompilador y Skyrim 0.60.2

[APK oficial 0.60.2](https://github.com/ttom795/Skyrim_Android/releases/tag/0.60.2) descargado en `recompiler-audit/Skyrim-0.60.2.apk`. SHA-256 f5c8114f75fcebf58b61feffe3c9fa0fdd1bf789e9dfc3aa27c5488b4d657ee3 verificado contra GitHub. Firma coincidente con 0.50.1. Entre los APK cambiaron libmain, SDL2 y libc++_shared. La etiqueta 0.60.2 y HEAD apuntan a 70700b0, base del fork. Entre 54627d2 y 70700b0 solo cambió README.md. Los binarios publicados pueden incluir otros cambios. No se instaló Skyrim.

**Prueba diferencial local.** [Prueba](recompiler-audit/audit.py) y resultados (`recompiler-audit/results.json`). Se usó Unicorn 2.1.4 para ejecutar x86 y ARM64 generado con lift.py y Clang del NDK a O2. 116 codificaciones distintas seleccionadas en diez funciones de New Vegas, 16 entradas por codificación. Sin diferencias en las 1856 comparaciones de registros generales, XMM y memoria observada. Incluye MOVZX, CWDE, desplazamientos, SSE y REP MOVS. No se compararon banderas, x87, ejecución multihilo ni funciones completas. No sustituye una prueba física.

**Controles sintéticos.** Hubo 71 discrepancias entre 144 controles. PUSH inmediato con prefijo 66 modifica ESP en cuatro bytes en vez de dos. MOVSD de XMM hacia memoria se trata como copia de cadena. BTS/BTR/BTC de 16 bits en memoria usan ancho y máscara de 32 bits. Barrido de bloques identificados (`recompiler-audit/occurrences.json`) sin esas formas en el ejecutable principal. No atribuirles los cierres. Falta revisar DLL y contrastar las trazas pose-step del APK instalado. No se modificó el recompilador.

### 15 de diciembre — Investigación de la ampliación de transformaciones

El juego seguía activo (PID 6723) al verificar el Pixel. Se mantiene instalado node-history. Nueva captura de la sesión (`apk-build/partial-6723/pose-later.log`) con 462 altas, 21 secuencias de 22 y 20 direcciones de propietario diferentes. Solo se registraron dos omisiones. El registro suprime repeticiones.

Para 623191b0, los punteros de las posiciones 2 y 3 se escribieron en 716560b0. La tabla se trasladó a 72ba2dc0, 73f46c00 y por último 67aec518. Los ceros se observaron unos 3,3 ms después de la última inserción. Las altas y las lecturas observadas ocurrieron en el mismo hilo. Sigue siendo posible otra escritura entre ambas.

**Ruta verificada en el ejecutable.** Cuando tamaño y capacidad coinciden, f_761540 llama a f_42FC00, que usa el método +0xC de 0x1071AEC. Es f_84B630, que multiplica por cuatro y pasa por f_42F5D0 hasta f_AA4150. Esta última consulta f_AA44C0 y copia mediante f_EC44D0 el menor del tamaño informado y el solicitado. Si el tamaño informado es cero, sigue otra ruta por f_ECCF5D. f_42FB60 pertenece a la rama alternativa.

**Pruebas ARM64 aisladas.** Copia (`apk-build/replay.c`) y reasignación con asignador simulado (`apk-build/growth.c`) pasaron las 63 ampliaciones con tamaños correctos y las 462 altas registradas. Al simular 8 bytes cuando se esperaban 16 y usar un destino a cero, faltaron las posiciones 2 y 3. Esto reproduce el síntoma bajo condiciones impuestas. No prueba que ocurra en la partida.

**APK preparado, sin instalar.** `new-vegas-pose-growth-O2.apk`, Build ID 9034551b6cbffb8cdbe8f6578948a71ce7e79f61. Símbolos en `apk-build/pose-growth.so`. En MainProfile buscar `pose-step` por propietario e índices 4, 8 y 16. Para 22 elementos esperar respectivamente 16, 32 y 64 bytes útiles como mínimo. Comparar before, usable, copied, immediate y after. Un -1 indica ausencia de observación, y con copied menor que 16 el par immediate no se lee. Revisar también el paso 21 y pose-miss. Si el par sobrevive al paso 21, investigar las escrituras posteriores. No forzar una copia mayor sin verificar primero el tamaño real de la asignación.

### 15 de diciembre, 03:07 — APK vigente con historial

El PID 28971 cayó en B6DD00 al leer 0x11 del nodo 64a97df8 con payload 1 ya omitido tres veces por B6D73E. Registros en `apk-build/fnv-session.Yo32jV`. B6DC65 y B6DD12 ahora omiten cargas bajas. Buscar `node-skip B6DD12`. Solo interpretar last_input con matched=1. El registro de 4096 posiciones observa la transferencia B6DC99, puede haber colisiones y reutilización de direcciones. No prueba quién corrompió el nodo.

Verificado `new-vegas-node-history-O2.apk`, Build ID de2a4d7019bd2763f47f1af958b5a9a57f5a0e90, 10 guardados idénticos. Próximo monitor `/data/local/tmp/fnv-session.DUhMD6`. Historial en `files/game/port/diagnostics/crashes` al siguiente arranque, diez archivos de hasta 10 MiB. Pruebas aisladas de recorrido y rotación superadas. Falta validación en partida.

### 15 de diciembre, 02:37 — APK anterior con protección de ambas rutas

Instalado y verificado `new-vegas-pose-table-O2.apk` (Build ID f4465912c1a4bc923d80b8f31ec0d6b1ecacd6b4, símbolos en `apk-build/pose-table.so`). Diez guardados idénticos al respaldo, 30 FPS. Monitor de una partida en `/data/local/tmp/fnv-session.Yo32jV`.

C796E0 y C79AB9 validan longitud, capacidad, tabla e índices antes de leer. Si falta el destino en C79A50, se conserva el cálculo interno y se omite la escritura externa en C79CB4. En MainProfile comparar `pose-add` y `pose-miss` por propietario, tabla, índice, hilo y tiempo de arranque en ns. El primer tiempo de alta se toma al volver del reservador. El registro limita altas a 8192 y fallos a 2048 con supresión de duplicados. La ausencia de un evento no excluye una carrera. La publicación atómica del puntero no protege la vida de la tabla durante reasignaciones.

Prueba aislada ARM64 con ambas rutas, 16 combinaciones, tabla en límite de página protegida y punteros bajos superada. Pendiente carga real y comprobación visual. Se sustituyó el registro transform-skip.

### 15 de diciembre, 02:30 — Segundo acceso a la tabla de transformaciones

PID 27509, registros en `apk-build/fnv-session.8IAqNM`. En el APK transform-skip, C796E0 registró ocho omisiones (límite del log) en índices 2 y 3, con dos propietarios distintos y 22 iteraciones previstas. El fallo posterior es una escritura en 0x58 en f_C79A50+0x990 (hilo 27636). La instrucción en 0x57561f0 escribe con base cero. EBX=0x60, empieza en cero y avanza 0x30 por vuelta, por lo que corresponde al índice 2. No se registró el propietario en el segundo fallo.

En gen/exe_45.c, C796E0 y C79AB9 leen la tabla en propietario+0xA4 pero toman el número de iteraciones de [[propietario+0x2A4]+0xC]+0x1C. El tamaño lógico está en +0xA8 y la capacidad en +0xAC. f_C78090 sí comprueba el tamaño. f_C7B4F0 llama a f_761540 y escribe el objeto tras el retorno C7B5BD. f_761540 aumenta la longitud antes de que se escriba la entrada. Esto no demuestra una carrera.

Pendiente trazar por propietario el alta de cada entrada y la longitud al terminar la construcción y al consumirla. Distinguir índice fuera de rango, nulo dentro de rango y cambio posterior. En C79A50 comprobar el límite antes de leer la tabla y omitir la escritura en destino nulo sin saltar el procesamiento interno de la pose. Evaluar C79CB4 → C79D2A antes de apilar argumentos. Sin cambios al APK en esta investigación.

### 15 de diciembre, 02:26 — APK previo y cierre durante la carga

El PID 26739 cayó en f_A6DF40 al leer 0x34 durante la carga. Evidencia en `apk-build/fnv-session.SR0ta0`. En f_C79680 el punto C796E0 ahora omite entradas nulas antes de sumar 0x34 y avanza los índices sin escribir la transformación ni sus indicadores. Buscar `transform-skip C796E0`. Queda por identificar por qué falta el objeto y verificar la carga y las animaciones en juego.

Instalado `new-vegas-transform-skip-O2.apk`, Build ID ea84adb3523a962f2b1d62d88f2eec4c00a8332e. Símbolos en `apk-build/transform-skip.so`. Los 10 guardados coinciden con el respaldo. Prueba aislada ARM64 de los índices con 16 combinaciones de cuatro entradas superada. Monitor de la siguiente partida en `/data/local/tmp/fnv-session.8IAqNM`.

### 15 de diciembre, 02:21 — APK anterior y medición por sesión

El fallo de las 02:16 (PID 24603, registros en `apk-build/crash-24603`) fue una lectura de 1 en f_B6D5E0+0x6fc. En B6D73E el campo del nodo +8 contenía 1. Se salta al siguiente nodo vía B6D815 para valores inferiores a 0x10000 sin cambiar la lista. Buscar `node-skip B6D73E`. Aún se desconoce el origen. Prueba aislada en el Pixel con 0, 1, 0xFFFF y objeto válido aprobada. Falta repetir en juego.

Instalado `new-vegas-node-perf-O2.apk`, Build ID f2cc33c703c638b7d7349d845d4065fd27c6fd92, símbolos en `apk-build/node-perf.so`. Diez guardados verificados. Monitor de una partida armado en el teléfono en `/data/local/tmp/fnv-session.SR0ta0`. Revisar monitor.log, sensors.csv y game.log al cerrar. Durante el juego leer con run-as local.fnv.runtime cat files/game/port/log.txt. Cruzar perf5 boot con boot_s por tiempo, no por número de fila. Si la espera expiró, iniciar una sesión nueva en otro directorio.

### 15 de diciembre — Cierre de las 01:52 y APK anterior

El proceso 23437 cayó en SDLThread al incrementar el contador en 0x230 de la referencia 0x22C. Registros en `apk-build/crash-23437`. La ruta ADAD80 → 6E5CC0 → 40F6E0 llega a InterlockedIncrement. Sigue sin identificarse quién escribió el valor.

Instalado por Wi-Fi `new-vegas-record-ref-O2.apk` (Build ID 333b1c0fb75cda6496eec61f6cf90ddf6f441c1a). El parche de guard-runtime.py normaliza a cero mediante comparación atómica el campo alineado +0x10 si apunta a la región protegida de 64 KiB, antes de la copia y posterior liberación. Registra hasta ocho incidencias con `record-ref ADAD80`. Prueba ARM64 aislada con 0, 0x22C, 0xFFFF, 0x10000 y 0x40000 superada con contadores simulados. Diez guardados verificados. Pendiente repetir la partida.

Incluye MainProfile y los cambios COM con registro `com-profile` cada 300 presentaciones. Para comparar temperaturas con y sin cable, repetir ambas mediciones con este mismo APK.

### 15 de diciembre — Perfil del hilo principal

Instalado y verificado en el Pixel 7 `new-vegas-main-profile-O2.apk` con los diez guardados idénticos al respaldo y límite de 30 FPS. SHA-256 `ff0cf973b4e0093d49b9109fdf8e738f5de30fe8ce23a10feaa448482ab61cc1`. Build ID `05aba5632bc3208cb254b9632fac40aae1227956`. Símbolos en `apk-build/main-profile.so`.

`MainProfile` conserva HotFunctions y la política de núcleos. Muestrea cada 2 ms de CPU del hilo principal. En la prueba aislada se obtuvieron cero muestras con solo el trabajador activo y 42 de 42 en la función de prueba al activar el principal.

Pendiente jugar 2–3 minutos en The Strip con cámara fija y revisar los bloques `main-profile:` de `files/game/port/log.txt` cada 30 segundos. Los porcentajes excluyen esperas. Volver a HotFunctions para comparar FPS sin el coste del muestreo.

### 14 de diciembre · Medición en caliente del planificador de Android

Captura de 45.8 s (`pixel-bench/scheduler-1797301741.jsonl`), resumen (`pixel-bench/scheduler-1797301741.summary.json`) y log (`pixel-bench/scheduler-1797301741.log`). PID 18993, hilo 19022. Tras más de 10 minutos de juego, 23.00 FPS de media, p95 de 50.0 ms y peor intervalo de 66.7 ms. Cero intervalos de 80 ms o más. CPU del proceso 225.8 %, hilo principal 96.7 % de un núcleo, GPU activa 48.4 %, PSS de 1.825 a 1.831 GiB y superficie media de 41.31 °C.

El log inicial verificó 4–7 pero las 41 lecturas de Cpus_allowed_list mostraron 0–7. Los incrementos de time_in_state del hilo se repartieron entre 4–5 (52.37 %) y 6–7 (47.63 %), sin tiempo registrado en 0–3. Se desconoce cuándo y por qué se amplió la máscara. Observarla desde el arranque y al cambiar el estado de la app. No comparar directamente esta muestra caliente con los 25.61 FPS de toda la sesión listfix.

### 14 de diciembre, 20:16 · Planificador de Android en núcleos 4–7

Instalado APK scheduler O2 (`new-vegas-perf-scheduler-O2.apk`), Build ID `efc575519f0004ea7604eed7c487f8c3f43fb50e`, SHA-256 `8c5e7d6fba95eee7501ecfc17e2a92d9bdcba76d37a7a65a5368740067823813`. Tras una interrupción USB se completó un respaldo verificado (`apk-build/perf-scheduler-20261214-201626-saves.zip`). Se compararon los diez archivos de partida y dxvk.conf tras la instalación. Siguen los 30 FPS, las guardas de lista y la traza de terminación CRT. Solo cambió libmain.so frente a listfix.

El modo predeterminado de Pixel 7 permite 4–7 al hilo principal y deja a Android decidir dónde ejecutarlo. No registra ese hilo en el controlador que alterna pares. Los demás hilos del motor conservan su lógica de afinidad. `save/adaptive.txt` recupera el modo de pares y `save/noadaptive.txt` recupera 6–7 al reiniciar. Siguen vigentes los modos singlecore y allcores.

Pendiente de comprobar en partida. Buscar `android-cpu: ready tid=... allowed=4-7` y contrastar con Cpus_allowed_list del hilo en /proc. Usar los tiempos por frecuencia del hilo para medir la distribución real entre los dos grupos. Comparar con la captura listfix en la misma escena y temperatura. No ejecutar affinity-test.py con este APK.

### 14 de diciembre · The Strip con listfix y selección automática

Captura (`pixel-bench/listfix-1797300203.jsonl`), resumen (`pixel-bench/listfix-1797300203.summary.json`) y log (`pixel-bench/listfix-1797300203.log`). PID 4535, hilo 4568. Durante 557.7 s se observaron 14 281 presentaciones, 25.61 FPS medios, p95 de 49.9 ms y 41 intervalos de al menos 80 ms. La superficie pasó de 34.55 a 41.12 °C. Los primeros 30 s dieron 29.97 FPS. No hubo cierre ni marcas list-empty o list-pop. Sigue pendiente observar la protección con la anomalía presente.

| Segundos desde el inicio | Núcleos | FPS | Intervalos ≥80 ms | CPU del proceso en equivalentes de núcleo |
|---|---|---:|---:|---:|
| 441.1–466.5 | 6–7 | 20.08 | 14 | 1.65 |
| 467.7–491.8 | 4–5 | 21.95 | 1 | 1.88 |
| 492.9–517.4 | 6–7 | 22.32 | 1 | 1.54 |
| 518.6–556.6 | 4–5 | 20.53 | 3 | 1.87 |

El watchdog y las máscaras de Android coinciden en cuatro cambios. La última muestra a los 557.7 s confirmó el regreso a 6–7, sin ventana posterior para calcular FPS. El primer paso a 4–5 coincidió con menos tirones, pero el rendimiento no mejoró de forma consistente y la CPU total fue mayor en 4–5. Las frecuencias variaron durante la captura. Repetir con la misma escena y temperatura inicial con noadaptive.txt como control antes de modificar los umbrales. No se alteró la configuración durante esta prueba.

### 14 de diciembre, 20:01 · Corrección de la lista 0x011F3318

Instalado y verificado en el Pixel 7 APK listfix O2 (`new-vegas-perf-listfix-O2.apk`), Build ID `7f2c1ddb0d1523a424435ea170f2be99b4bc4e26`, SHA-256 `a95f6d172455ca641e42378bdf9b9ebc8fdd91f9e4ae34b0ea17fb99bc81c884`. Respaldo de los diez archivos de partida (`apk-build/perf-listfix-20261214-200143-saves.zip`) y verificación de hashes tras instalar. Persisten el límite de 30 FPS, la selección automática de núcleos y la traza de terminación CRT. Se dejó cerrado para la prueba del usuario.

El [generador de guardas](../../tools/guard-runtime.py) protege la consulta y la extracción en f_A07580 (`gen/exe_32.c#L45963`) bajo el bloqueo 0x011F3330. Si el contador es positivo y ambos extremos están vacíos, se pone a cero el contador y se usa la salida original que libera el bloqueo. Si queda una cola sin cabeza se conserva y f_A04200 (`gen/exe_32.c#L40051`) sale del bucle de extracción para evitar el reintento infinito. f_7B5390 (`gen/exe_19.c#L80044`) aborta la extracción en esa lista si la segunda lectura es nula o no coincide con la primera. Buscar `list-empty A07580` y `list-pop 7B5390` en el próximo log.

Pasaron diez [pruebas de escritorio](check-list.py) sobre las funciones de C generadas con memoria y bloqueo simulados, incluida una lectura cambiante, la consulta sin extraer y la extracción válida de uno o dos nodos. Se verificó que reaplicar las guardas no las duplica. Pendiente validación en The Strip. El fallo demostró una cabeza nula en la segunda lectura, pero no se conoce el valor de la cola en ese instante ni el origen de la inconsistencia.

### 14 de diciembre, 19:56 · Primer calentamiento con selección automática y cierre

Datos de 192.3 s (`pixel-bench/adaptive-1797299591.jsonl`) y resumen (`pixel-bench/adaptive-1797299591.summary.json`). PID 28998, hilo 29038. Se midieron 5 440 presentaciones a 28.29 FPS de media, p95 de 49.9 ms y 13 intervalos de al menos 80 ms. El primer tramo de 30.6 s dio 29.95 FPS y los últimos 31 s completos dieron 26.85 FPS. La superficie subió de 34.79 a 39.42 °C. El hilo principal utilizó el 93.8 % de un núcleo y la GPU estuvo activa para el juego el 57.8 % del tiempo. El hilo se mantuvo en 6–7 durante toda la medición, sin llegar a la transición automática. Falta validar la fase caliente y la recuperación.

Android (`pixel-bench/adaptive-1797299591.crash.txt`) confirmó SIGSEGV en SDLThread. En el registro (`pixel-bench/adaptive-1797299591.log#L3890`), f_A04200 → f_A07580 (`gen/exe_32.c#L45962`) → f_7B5390 (`gen/exe_19.c#L80044`). ARM64 en libmain.so+0x3a68fa0 lee [x13+x15] con x13 igual a la base del invitado y x15 igual a cero. Se intentó leer el siguiente nodo con cabecera nula en la lista de 0x011F3318. El llamador en 0xA075F6 ya comprueba si el retorno es cero. Verificar bloqueos y cómo se actualizan cabeza, cola y contador antes de elegir una corrección. No se ha establecido por qué la cabeza estaba vacía. No se modificó el APK tras la captura.

### 14 de diciembre, 19:45 · Selección automática instalada en el Pixel 7

Se instaló el APK adaptativo (`new-vegas-perf-adaptive-O2.apk`), Build ID `c659a6400a9d1959ce43df55b939e727af8d221c`, SHA-256 `081465f29f25c6839ac9b55e7c69033a44e64e58f3a10d5c23f0d860dab1e62c`. Respaldo de diez archivos de partida (`apk-build/perf-adaptive-20261214-194541-saves.zip`) y verificación posterior por hash. DXVK a 30 FPS. Se mantienen las optimizaciones C y la traza de terminación. Pendiente de prueba en partida por el usuario.

La política reemplaza la prueba manual de 70 segundos. Solo se activa en `panther` al iniciar con máscara 6–7. El watchdog lee cada cinco segundos los límites `scaling_max_freq` de los grupos del Tensor G2. Usa el hilo principal registrado en el arranque. Si el límite de 6–7 baja a 1.6 GHz o menos y el de 4–5 es al menos un 35 % mayor, selecciona 4–5. Regresa al llegar 6–7 a 1.826 GHz o si el margen de 4–5 baja al 20 % o menos. Son umbrales experimentales elegidos a partir de las mediciones, no valores óptimos demostrados.

Exige dos lecturas consecutivas y cuatro intervalos entre cambios normales. Si faltan lecturas o dejan de avanzar los cuadros, vuelve a 6–7 sin esperar. Verifica la máscara y registra `adaptive-cpu: ready`, `group` y `switch`. Para desactivarlo, crear `files/game/port/save/noadaptive.txt` y reiniciar. Se respetan `allcores.txt` y `singlecore.txt`.

La decisión pasó ocho pruebas aisladas de escritorio y seleccionó 4–5 al reproducir las dos trazas calientes. Para validarla, comparar FPS, p95 y afinidad real en The Strip mientras se calienta y después al enfriarse. Confirmar que no oscila entre grupos. El script affinity-test.py de la sección anterior requiere el APK manual anterior.

### 14 de diciembre · Segunda medición de afinidad en The Strip

Captura (`pixel-bench/affinity-1797298896.json`) y resumen (`pixel-bench/affinity-1797298896.summary.json`). Mismo proceso 23129 e hilo 23162. Se repitió el orden 6–7 → 4–5 → 6–7. En 20, 30 y 20 segundos se midieron 15.64, 20.48 y 16.73 FPS, con 44, 0 y 18 intervalos de al menos 80 ms respectivamente. Los límites medios del grupo en uso fueron 1.366, 2.244 y 1.321 GHz. La superficie promedió 41.44, 41.66 y 41.94 °C. El grupo 4–5 superó en 30.9 % al primer tramo y en 22.4 % al último. Se verificó la restauración a 6–7. Ambas pruebas favorecen al grupo intermedio en caliente. Queda por comparar en frío y en orden inverso.

### 14 de diciembre, 19:38 · Prueba de afinidad en The Strip

Instalado APK de prueba de afinidad (`new-vegas-perf-affinity-O2.apk`), Build ID `408efda666f26a71264e007cf50429e9b766aa01`, SHA-256 `251a972e771cbaedb97b879ab5933a7f4736143d9cd9eba2c276014e4b4d7d20`. Diez archivos de guardado respaldados (`apk-build/perf-affinity-20261214-193701-saves.zip`) y verificados. Se conserva la versión C con traza de terminación. Solo en la prueba se cambia la afinidad del hilo principal. En uso normal se mantiene la selección anterior del port.

Captura (`pixel-bench/affinity-1797298738.json`) y resultados (`pixel-bench/affinity-1797298738.summary.json`) del proceso 23129, hilo 23162. El watchdog (`pixel-bench/affinity-1797298738.log#L1420`) confirmó la máscara en cada etapa y restauró 6–7 (`pixel-bench/affinity-1797298738.log#L2097`). Verificación adicional por /proc. Cada muestra de SurfaceFlinger excluye medio segundo en ambos extremos para evitar el cambio de grupo.

| Núcleos | Tiempo | FPS | p95 ms | Intervalos ≥80 ms | Límite medio del grupo | Superficie media |
|---|---:|---:|---:|---:|---:|---:|
| 6–7 | 20 s | 19.16 | 66.56 | 9 | 1.525 GHz | 41.82 °C |
| 4–5 | 30 s | 21.72 | 66.53 | 2 | 2.229 GHz | 41.94 °C |
| 6–7 | 20 s | 14.41 | 83.30 | 59 | 1.089 GHz | 42.13 °C |

Los núcleos intermedios mejoraron un 13.4 % frente al inicio. El límite térmico varió durante la sesión, especialmente al final. Repetir en orden inverso con condiciones térmicas comparables y con el dispositivo frío antes de elegir una política automática. No se activó un cambio permanente.

Para repetir en este Pixel con el mismo APK y la partida activa, ejecutar [affinity-test.py](pixel-bench/affinity-test.py) y después [affinity-summary.py](pixel-bench/affinity-summary.py) con el JSON obtenido. El archivo privado `port/nv-affinity-<pid>.once` se consume una vez. La prueba dura 20 + 30 + 20 segundos y el controlador registra unos segundos adicionales.

### 14 de diciembre, 19:18 · Salida por parámetro inválido en C

El registro de la versión C (`pixel-bench/crash-perf-C-20261214-192013.log#L3186`) termina con `TerminateProcess(3221226519)`. Android (`pixel-bench/crash-perf-C-20261214-192013.exit.txt`) registró PID 19072, EXIT_SELF, estado 23 a las 19:18:49. El código completo es `0xC0000417` ([STATUS_INVALID_CRUNTIME_PARAMETER](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-erref/596a1078-e883-4972-9bbc-49e60bebca55)). El byte bajo 0x17 equivale a 23. El código generado (`gen/exe_58.c#L14477`) contiene esa terminación con retorno 0xEC7C23. Hay múltiples llamadores posibles. No hay pila que identifique al responsable en esta sesión ni evidencia suficiente para atribuirlo a audio, temperatura o a las optimizaciones. La cola de la sesión A no corresponde al PID 19072.

**Instalado a las 19:21** C con traza de terminación (`new-vegas-perf-C-crt-O2.apk`), Build ID `ef5c17eedffdec333fb55fb9fb6d2d43c0375985`, SHA-256 `41faf13179817b9919760d2c169fcb5222ce4e535fa3b177f9bb3e55703f5cdc`. Diez partidas respaldadas (`apk-build/perf-C-crt-20261214-192150-saves.zip`) y verificadas, 30 FPS. Se mantiene la terminación original. Solo ante 0xC0000417 se registra `NV CRT invalid parameter` y hasta 48 entradas de pila. Si se repite, conservar el log y localizar la primera llamada anterior al manejador de la biblioteca de C. Si es reproducible, comparar con B en las mismas condiciones. Pendiente prueba del usuario.

### 14 de diciembre, 19:14 · Prueba de CPU en Pixel 7

Instalado y verificado C optimizado (`new-vegas-perf-C-O2.apk`), SHA-256 `d02827b95eb63d0db2b97ef00a2264edb5a7b2e98a0f12cd794b1eaee1f1a46b`, Build ID `3b830f15fb6c7ba9bb697ef03d89dda39703f67a`. Respaldo de los 10 guardados (`apk-build/perf-C-20261214-191435-saves.zip`) y verificación por SHA-256 antes y después. Se cerró el proceso anterior con autorización y se dejó el nuevo APK sin abrir. Configuración idéntica, límite de 30 FPS. Se conservó el log anterior (`pixel-bench/perf-C-20261214-191435-before-log.txt`).

| APK | Diferencia | Build ID |
|---|---|---|
| A (`new-vegas-deferred-O2.apk`) | Diagnóstico previo con perfilador, cola y medición de celdas | `8a49486cc14e271e241ad2eb73d0e833ab1e8858` |
| B (`new-vegas-perf-B-O2.apk`) | Sin muestreo SIGPROF, informes de CPU, traza de cola ni tiempos de celdas y fotogramas | `84d123a126f1e02beb0c8d5fec612b64c0884061` |
| C (`new-vegas-perf-C-O2.apk`) | B más base de memoria local en 10 funciones y escritura de solo los registros modificados en f_559450 y f_6815C0 | `3b830f15fb6c7ba9bb697ef03d89dda39703f67a` |

Los tres conservan guardas, diagnóstico de cierres, DXVK y O2. Solo cambió libmain.so en los APK. En B y C medir FPS con SurfaceFlinger y CPU con /proc. Para reproducir B o C usar Build-Native.ps1 con `-Optimization O2 -CpuMode LowOverhead` o `-Optimization O2 -CpuMode HotFunctions`, respectivamente, sin los scripts opcionales de cola y celdas. El modo Default revierte los cambios de optimize-hot.py y restablece el muestreo. En el árbol local quedó activo C. Comprobar la versión del binario antes de interpretar los offsets.

El perfil de la sesión anterior incluye MemoryPool::Allocate y f_559450. El cambio conserva el orden de las lecturas y escrituras de memoria del código fuente y la sincronización del asignador. Las dos rutinas con retorno simplificado pasaron 10 000 comparaciones cada una en un ensayo aislado de escritorio con registros, memoria y alias de pila. Las diez funciones pasaron de 18 880 a 16 756 bytes de código ARM64 en conjunto. Esto no mide ganancia de FPS. Pendiente comprobar estabilidad y rendimiento en partida.

**Control térmico.** En la muestra caliente (`pixel-bench/cpu-freq-1797296192.json`) hubo 20.15 FPS y 41.62 °C medios de superficie estimada frente a 29.98 FPS y 39.96 °C con refrigeración (`pixel-bench/cpu-cool-1797296789.json`). Comparar B y C en el mismo guardado, cámara, recorrido y condiciones térmicas. Registrar CPU por cuadro, límites de frecuencia y tiempo de cuadro p95. No atribuir a C una mejora por enfriamiento.

### Pixel 7, diagnóstico instalado el 14 de diciembre a las 13:46

APK O2 (`new-vegas-deferred-O2.apk`) verificado con SHA-256 `d9bb16616cb56405a151c4aba5e89216a75f42ddff57d125e943f64508045268` y Build ID `8a49486cc14e271e241ad2eb73d0e833ab1e8858`. Respaldo de las ocho partidas (`apk-build/deferred-20261214-134558-saves.zip`) verificado antes y después de instalar. Límite de 30 FPS sin cambios. Pendiente la partida del usuario.

- Protección de f_C3D980 (`gen/exe_44.c#L36278`). Tras la segunda lectura, omitir la liberación si el puntero es inferior a 64 KiB o si el contador de cuatro bytes en +8 desborda la dirección de 32 bits. Sigue la rama normal de entrada nula. `array-release` registra valor, propietario, base, posición, índice y tamaño con frecuencia limitada. La condición compilada por separado pasó ocho casos, incluido 0x4C. No corrige el origen del dato ni detecta punteros obsoletos dentro del rango. No se tocó InterlockedDecrement.
- Se mantienen la cola y las marcas de celda, área y pausa. `cell-work` registra cada presentación hasta tres segundos después de un área de al menos 1 ms y también intervalos de al menos 80 ms tras iniciar la medición. `anchor_ns` marca el inicio de la primera área hasta que se registra un final y después el último final medido. Comparar con `end_ns` y `gap_ms`. La primera muestra de CPU usa -1 si no hay referencia anterior.
- `cpu_ms` mide CPU del hilo de presentación. Los demás tiempos miden duración de llamadas a Present, esperas de objetos con plazo distinto de cero, creación de texturas, decodificación BC, UpdateTexture/UpdateSurface y funciones de datos temporales y terreno. Los campos `bg_` agregan llamadas de otros hilos. Una llamada se contabiliza entera cuando termina. Las duraciones pueden solaparse, incluir tareas ajenas a la carga o superar un cuadro. No equivalen a tiempos internos de GPU ni identifican una celda como causa por sí solas.
- El parche de runtime incluye `cell_work.h`. Aplicar guard-runtime.py antes de los dos scripts de instrumentación de la sección de las 13:36. Tras empaquetar se retiraron las marcas opcionales del C generado. Se verificó que el binario contiene las llamadas de medición y que volver a aplicar las guardas no duplica la protección.

### Resultado del Pixel 7 del 14 de diciembre a las 13:38

PID 10336, Build ID verificado `9d546f443c5d2f9403b7109734408a7c5dd20cee`. Log completo (`pixel-bench/cell-20261214-133826.log`). Cero líneas `d3d com:`. Hubo 39 registros de celdas, 3 de área y 21 intervalos entre presentaciones de al menos 80 ms incluyendo el arranque. No se midieron todos los cuadros, así que no hay media fiable de FPS ni comparación controlada de rendimiento.

| Área | Celdas | Suma de celdas incluida | Mayor celda | Solapamiento con pausas |
|---|---:|---:|---:|---|
| 453.811 ms | 25 | 116.712 ms | 20.159 ms | 332.010 ms del cuadro 1114 de 395.423 ms |
| 16.275 ms | 5 | 1.085 ms | 0.378 ms | Ninguno |
| 38.605 ms | 9 | 4.598 ms | 0.833 ms | Ninguno |

La primera celda medida empezó 329.762 ms después del inicio del área y solo 2.248 ms antes de terminar el intervalo del cuadro 1114. La pausa mayor (590.373 ms, cuadro 1279) quedó fuera de los intervalos de área. Los cuadros 2141 a 2144 sumaron 553.707 ms y empezaron 952.184 ms después del final de la última área. El último evento de cola llegó 2.296 s después del cuadro 2144. Investigar preparación de área antes de la primera celda, tareas diferidas y tiempo de espera de Present por separado. La coincidencia temporal no prueba causalidad.

**Cierre nuevo.** Android (`pixel-bench/cell-20261214-133826.crash.txt`) y log del motor (`pixel-bench/cell-20261214-133826.log#L1252`) muestran SIGSEGV en SDLThread 10376. f_C3D980 (`gen/exe_44.c#L36265`) comprueba que la entrada del arreglo sea distinta de cero y vuelve a leerla para llamar a f_44DD60 (`gen/exe_01.c#L53209`). ECX era 0x4C. Al sumar 8 intentó decrementar en 0x54 mediante f_4019A0 (`gen/exe_00.c#L1191`) e InterlockedDecrement. No se conoce quién escribió 0x4C ni si cambió entre lecturas. La cola (`pixel-bench/cell-20261214-133826.bin`) contó 30 393 eventos, cero descartes y cero anomalías. Últimos 512 (`pixel-bench/cell-20261214-133826.csv`), hasta el cuadro 2213. Rastrear propietario, índice, tamaño y escrituras del arreglo de f_C3D980. Evitar cambiar el decremento global. No se ha demostrado relación causal entre el cierre y los tirones.

### Prueba de tiempos de celda del 14 de diciembre a las 13:36

Instalado y verificado en el Pixel 7 new-vegas-cell-times-O2.apk, Build ID `9d546f443c5d2f9403b7109734408a7c5dd20cee`, SHA-256 `dd3de92cc8f52a10819860a976500da8dcd66a49c53ec01001603a808fa7b8ec`. Se mantuvieron los 30 FPS, la traza de la cola y los ocho guardados verificados (`apk-build/cell-times-20261214-133554-saves.zip`). El usuario hará la prueba. Pendiente comprobar en partida la cobertura de las marcas y el efecto sobre los tirones.

- En nivel 1 se omiten las operaciones normales de superficies y texturas COM. Se mantienen rechazos, daños y fallos de GetDesc. Nivel 2 recupera el detalle. En el log anterior las 76 061 líneas de `d3d com` corresponden a operaciones que ahora se omiten. Es un recuento retrospectivo.
- `cell-time` mide la ruta exterior f_451A50 desde su entrada hasta el retorno cuando pasa por la identificación de celda. Recoge ID y coordenadas de los resultados del propio juego. `temp_ms` y `land_ms` están incluidos en `ms` y miden las llamadas a f_585B30 y f_535B90 dentro de esa ruta. Un cero puede significar que se omitió la llamada. No mide toda la espera asíncrona ni garantiza cobertura de interiores o cargas interrumpidas.
- `area-time` mide f_452580 desde 1 ms. Comparar los intervalos de carga desde `start_ns` hasta `start_ns + ms * 1000000` con los de `frame-gap` desde `end_ns - ms * 1000000` hasta `end_ns` (80 ms o más entre llamadas al hook de presentación). Usan CLOCK_MONOTONIC. Los intervalos pueden solaparse y no deben sumarse. Contrastar con SurfaceFlinger y repetir el recorrido de ida y vuelta.
- Para reproducir desde la raíz de trabajo, ejecutar `python -B fallout-new-vegas-android-port/tools/queue-trace/instrument.py new-vegas-local/gen` y `python -B fallout-new-vegas-android-port/tools/cell-trace/instrument.py new-vegas-local/gen` sobre el C con las guardas aplicadas antes de compilar main. Tras empaquetar se ejecutaron ambos con `--remove`. El APK conserva las dos trazas. El filtrado y las pausas están en el parche de runtime.

### Tirones y cierre del 14 de diciembre a las 13:28 en el Pixel 7

El APK de diagnóstico `ce894b0a37b9babafa6a335908bf8f8fd7d301ad` se cerró durante la prueba. Se recogieron 1,222 cuadros de SurfaceFlinger (`pixel-bench/cell-20261214-132733.json`) del PID 7846 antes de su salida. [Gráfica interactiva](pixel-bench/cell-20261214-132733.html) · Muestras de CPU, disco y escritura del log (`pixel-bench/cell-20261214-132733.csv`). Las marcas de presentación abarcan 41.14 s. Media de 29.68 FPS, mediana de 33.3 ms por cuadro y p95 de 49.93 ms. Los cinco intervalos superiores a 80 ms fueron de 166.46, 83.21, 83.22, 133.18 y 149.83 ms. La temperatura superficial estimada pasó de 35.28 a 35.96 °C en los primeros 30 s.

La doble pausa de 83 ms coincidió con 5.82 MB de lecturas de disco del proceso y unos 103 kB de log. Las pausas superiores a 130 ms coincidieron con 0 a 0.16 MB por muestra. No hay marcas de inicio y fin de carga de celda. No basta para atribuir cada pausa a la lectura de archivos, los shaders o la cola. En otra muestra de 0.67 s, 2,621 de 2,632 líneas fueron de D3D9. Comparar el mismo trayecto con y sin la traza gráfica detallada, manteniendo los avisos y el registro de la cola. Medir también la espera del hilo principal, la descompresión de texturas y los cambios de celda.

**La cola vigilada no registró nulos.** En la traza final (`pixel-bench/cell-20261214-132733.end.bin`) hubo 60,493 eventos acumulados desde el arranque, cero descartes reportados y cero anomalías de los tipos vigilados. Se conservaron los últimos 512 eventos (`pixel-bench/cell-20261214-132733.end.csv`) hasta el cuadro 6189. La cifra acumulada no equivale a 60,493 eventos guardados. La prueba no descarta errores de memoria en otros objetos.

**Dos señales 11 en el mismo proceso.** Android (`pixel-bench/cell-20261214-132733.crash.txt`) identifica el hilo 7921 a las 13:28:15.103. La pila del juego (`pixel-bench/cell-20261214-132733.log#L78676`) muestra que f_BE08C0 (`gen/exe_42.c#L42875`) pide el tipo 3 a f_A59D30 (`gen/exe_34.c#L23236`), recibe cero y lee su tabla virtual. En el hilo principal 7886, f_B63E90 (`gen/exe_39.c#L71908`) intenta leer el siguiente nodo desde `EDI=0x4D80`. El código comprueba cero, pero ese valor pasa el filtro. Las pilas quedaron intercaladas. Investigar el origen de ambos valores y el bloqueo `0x11C5F80` independientemente de la cola anterior. No se ha demostrado que uno de los fallos cause el otro o que los tirones causen el cierre. Estado de salida (`pixel-bench/cell-20261214-132733.exit.txt`).

**Prueba actual del Pixel 7.** Instalado y verificado el APK de diagnóstico (`new-vegas-queue-trace-O2.apk`) con SHA-256 `65467d3234245144d653b0f410653cacfd32cc1e84f99f0b71c6763dd24b4473` y Build ID `ce894b0a37b9babafa6a335908bf8f8fd7d301ad`. Solo cambió `libmain.so`. Se conservaron los 30 FPS, `-O2`, `LB_STRICT_ORDER=OFF`, `LB_THINLTO=OFF` y los ocho archivos de guardado antes (`pixel-bench/queue-trace-20261214-130830-before-saves.txt`) y después (`pixel-bench/queue-trace-20261214-130830-installed-saves.txt`). Respaldo comprobado (`apk-build/queue-trace-20261214-130830-saves.zip`). El usuario inicia y controla la partida.

**Al terminar la prueba.** Recuperar por ADB con `run-as local.fnv.runtime` los archivos `files/game/port/queue-trace.bin` y `files/game/port/log.txt` antes del siguiente inicio. Si ya reinició, recoger también `queue-trace.previous.bin` y `log.previous.txt`. Usar transferencia binaria con `adb exec-out` y [decode.py](../../tools/queue-trace/decode.py) con argumentos `archivo.bin -o archivo.csv`. Confirmar el PID y la línea `queue-trace: armed`. Si indica `memory-only`, solo quedan en log.txt los resúmenes de nulos.

**Qué mirar.** El [registro](../../tools/queue-trace/queue_trace.c) retiene los últimos 512 eventos y ventanas de hasta 512 eventos que terminan en el primer nulo de cada tipo. Hay una ventana adicional para repeticiones. Cruzar `stored` (inserción), `transfer` (lectura del origen), `head` (primera entrada), `pop` y `bulk` por hilo, cuadro, dirección de ranura y contador. En `reserved`, `value` es el índice. Observar las colas activa `0x11DE924` y pendiente `0x11DE898`, el propietario del bloqueo `0x11DE8E0` y su profundidad. Los eventos `wait/acquired/unlock/unlocked` se toman alrededor de las llamadas. Las lecturas de estado son muestras, no una transacción. Un nulo durante la transferencia puede ser descartado por el juego. El registro altera los tiempos y la ausencia de fallos no descarta una carrera.

**Verificación.** Dos ejecuciones (`pixel-bench/queue-trace-test.bin`) aisladas (`pixel-bench/queue-trace-test.previous.bin`) en el Pixel con [dos hilos y eventos sintéticos](../../tools/queue-trace/check.c) guardaron 6154 eventos por ejecución, cinco nulos de prueba y cero pérdidas reportadas. Se comprobaron la rotación, los contadores y las seis ventanas de 512 eventos decodificadas (`pixel-bench/queue-trace-test.csv`). Falta la partida real. Compilación (`build-queue-trace-O2.log`). La instrumentación es local. Para repetirla, ejecutar [instrument.py](../../tools/queue-trace/instrument.py) sobre `new-vegas-local/gen` después de los guards y antes de compilar. Quitarla con `--remove` antes de volver a generar el código.

**Versión previa del Pixel 7.** APK con selector de archivos y protección de la cola (`new-vegas-launcher-queue-O2.apk`). SHA-256 verificado en el dispositivo `7631d6460b72f6486f11b951fbc41f933cee431244e528ea606fd3c04c094db1`. Build ID `50fdea654159dee49f3385990245a9cec1cb8c51`. Se actualizó sin desinstalar. Los ocho archivos coinciden antes (`pixel-bench/launcher-queue-before-saves.txt`) y después (`pixel-bench/launcher-queue-installed-saves.txt`). Respaldo local verificado (`apk-build/launcher-queue-before-play-saves.zip`). Sigue activo el límite de 30 FPS.

**Cierre del 14 de diciembre a las 02:21:52.** Con el APK de audio, el PID 28912 (`pixel-bench/dsound-play-20261214-022254.exit.txt`) alcanzó el marcador 18000 y recibió SIGSEGV en el hilo 28941 (`pixel-bench/dsound-play-20261214-022254.game.log#L222804`). La pila de Android (`pixel-bench/dsound-play-20261214-022254.crash.txt`) identifica el Build ID anterior `05805853ead9727747a7aac79f43ac100fe4d400`. En `f_868850` el primer elemento de la cola `0x11DE924` valía cero. Tras sumarle `0x1C`, f_401970 (`gen/exe_00.c#L1151`) añadió otros cuatro bytes y InterlockedDecrement (`../Skyrim_Android/runtime/kernel32.c#L1239`) intentó acceder a la dirección invitada `0x20`. El fallo difiere del aborto de DirectSound de las 02:00.

**Cambio y prueba.** El [generador de protecciones](../../tools/guard-runtime.py) omite solo la liberación si la entrada es nula (`gen/exe_23.c#L62351`). Conserva la retirada de la cola en `0x868C95`. La prueba ARM64 (`pixel-bench/queue-check-arm64.log`) ejecutó el fragmento generado con llamadas simuladas, tres entradas, una liberación y tres retiradas, con la pila equilibrada. Falta averiguar por qué apareció la entrada nula. En la próxima partida buscar `queue 868C7D: skipped release of null entry` y comprobar si siguen llegando cuadros.

**Launcher.** [Elegir carpeta](../../startup/LauncherActivity.java) importa la raíz del juego o Data. [Elegir archivos](../../startup/GameImport.java) admite varias selecciones. El [control de archivos](../../startup/GameFiles.java) verifica el hash del ejecutable y copia cada archivo a una ubicación temporal antes de reemplazarlo. Pasaron la [prueba local](../../tests/GameFilesCheck.java) con el ejecutable real y una simulación del proveedor de documentos. Android resolvió ambas acciones en el Pixel. Quedan pendientes la selección en pantalla y el arranque de una instalación nueva.

**Versión anterior con la corrección de DirectSound.** Pasaron las pruebas aisladas en ARM64. La transición al edificio sigue pendiente en la partida real. Se dejó el juego cerrado para que el usuario lo pruebe.

El 14 de diciembre se instaló new-vegas-dsound-lifetime-O2.apk con la misma firma y se verificó el SHA-256 instalado `204feb763fb388f80dd46631c292e31f5c9c48b2e7137ca7e28b940ab6c5fe92`. Build ID de `libmain.so` `05805853ead9727747a7aac79f43ac100fe4d400`. Los siete archivos coinciden antes (`pixel-bench/dsound-before-saves.txt`) y después (`pixel-bench/dsound-installed-saves.txt`). Se verificó el respaldo de esta partida (`apk-build/dsound-before-play-saves.zip`) y el límite de 30 FPS.

**Con el APK anterior, el Pixel 7 cerró el juego al entrar en un edificio el 14 de diciembre a las 02:00:34.** La pila apunta a la liberación de un búfer de audio 3D. La protección de D3D9 rechazó dos liberaciones cruzadas y el juego continuó. Se conservaron los registros sin reiniciar la aplicación. [Diagnóstico y mediciones](#cierre-al-entrar-en-un-edificio)

El 14 de diciembre se instaló new-vegas-com-owner-O2.apk mediante `adb install -r`. SHA-256 instalado `3d564a36ac75819753053cb09e96d53cb37f721bde99faae91fe8c9cbbb15f94`. Build ID de `libmain.so` `edff7671554049b5015c0bf836d66bc742db8b17`. La firma coincide con la anterior. Solo cambió la biblioteca. Los siete archivos coinciden antes (`pixel-bench/com-owner-before-saves.txt`) y después (`pixel-bench/com-owner-installed-saves.txt`). Hay un respaldo local verificado (`apk-build/com-owner-before-play-saves.zip`) previo al inicio del juego. Sigue activo el límite de 30 FPS.

| Prioridad | Siguiente prueba | Qué comprobar |
| --- | --- | --- |
| 1. [Audio 3D](#cierre-al-entrar-en-un-edificio) | Entrar y salir del mismo edificio. | Comprobar que se reanuden los cuadros y el audio. Si falla, guardar el log antes de reiniciar y comparar la pila y los eventos `dsound: release-rejected`. |
| 2. [Superficies](#superficies-que-cambian-de-textura) | Reutilizar direcciones de texturas y niveles, alternando el orden de liberación. | Cada nivel conserva la identidad de su textura durante el uso y pierde la asociación al retirarse esa generación. |
| 3. [Navmesh](#hipótesis-de-los-tres-índices) | Seguir los seis bytes de cada candidato desde la inserción hasta el consumo. | Determinar si el valor erróneo nace en `+0x104` o cambia después de copiarse. |
| 4. [Escena](#referencias-durante-la-carga) | Repetir la carga con una traza por intento. | Identificar la primera referencia ausente y comprobar si se reanuda el renderizado en el mismo PID. |

- El 13 de diciembre se probó la compilación `-O2` sin ThinLTO con la instrumentación de escena y del registro COM de D3D9. ADB confirmó el SHA-256 `f3cfccf7df76b30b5fb7f542ca4a6791d81feeb77d1ffce5092b425d804acf0e`, el límite de 30 FPS y hashes iguales en los siete archivos de guardado y respaldo antes y después de instalarla. El Build ID de `libmain.so` es `aa7da57d70bf14ad776178ac613844e08bb6d63b`. La carga de prueba llegó al cuadro 4800 y cerró en `com_Release`. APK previo a la corrección (`new-vegas-com-surface-trace-O2.apk`) · Compilación (`build-com-surface-trace-O2.log`) · APK anterior (`new-vegas-scene-refs-O2.apk`)
- El log de los cierres recientes confirma resolución interna `1280×720` y `d3d9.maxFrameRate = 30`. El perfilador se dejó activado. El límite se configura en `files/game/dxvk.conf` dentro de la app.
- El 13 de diciembre se confirmaron dos fallos idénticos en `f_94AE40` durante una carga. El usuario informó después que **el mismo guardado cargó correctamente**. No instalamos otro APK entre esos eventos. La carga posterior fue reportada por el usuario y no se capturó su traza. Nipton aparece en el listado de guardados, pero los logs no identifican cuál se seleccionó.
- La primera carga con el guard de transformación llegó al juego y el PID `24220` siguió renderizando hasta el cuadro 4200 sin activar ese guard. En dos cargas posteriores con el APK que añade el guard de navmesh, sí se activó el guard de transformación y el juego cerró después en `f_453700`. El guard de liberación de navmesh sigue sin observarse en juego. Primera carga (`pixel-bench/scene-transform-live-runtime.log`) · Cierres posteriores (`pixel-bench/navmesh-release-play-20261213-210051-retry-logcat.log`)

## Cierre al entrar en un edificio

**14 de diciembre, PID 26535, hilo 26617, invitado 304.** El registro de Android (`pixel-bench/com-owner-entry-20261214-020126.pid.txt`) recoge a las 02:00:34.227 que Scudo encontró un bloque en estado inválido al liberar `0x200007667e04330`. Android registró la salida por señal 6 (`pixel-bench/com-owner-entry-20261214-020126.exit.txt`) a las 02:00:34.677. La pila del juego (`pixel-bench/com-owner-entry-20261214-020126.game.log#L156730`) confirma el mismo hilo. No hay evidencia de un cierre térmico.

La simbolización ARM64 (`pixel-bench/com-owner-entry-20261214-020126.symbols.txt`) usa el Build ID anterior `edff7671554049b5015c0bf836d66bc742db8b17`. El retorno `f_AEAFB0+0x1c0` corresponde al bucle de Release sobre el campo +0x1D4 (`gen/exe_37.c#L21001`), que repite la llamada hasta recibir cero. En ds3d_Release (`apk-build/dsound-before.c#L293`), el retorno `0x74177bc` sigue a la llamada a buf_destroy (`apk-build/dsound-before.c#L122`). El compilador convirtió `free(b)` en un salto final a `free`. Eso explica que la pila salte directamente a `ds3d_Release` y apunta al propio `DSBuf`. La liberación de los datos compartidos `free(b->d)` sí deja un retorno dentro de `buf_destroy`.

**Hipótesis por verificar.** Es compatible con una doble liberación o una referencia obsoleta. Falta identificar la primera operación inválida. El aviso de bloque invitado inactivo `23e70040` se intercaló durante el volcado y carece de hilo. No se puede asociar directamente a la dirección nativa de Scudo.

**Reproducción del 14 de diciembre.** La prueba ARM64 (`pixel-bench/dsound-lifetime-check.c`) repitió el bucle del juego en el Pixel. En el código anterior (`apk-build/dsound-before.c#L149`), la interfaz 3D agregaba una referencia visible al búfer. Dos llamadas a `Release` destruían el búfer y dejaban la interfaz 3D apuntando a memoria liberada. La prueba anterior (`pixel-bench/dsound-check-before-arm64.log`) se detuvo antes de acceder a la memoria inválida. El defecto es compatible con la pila. Falta confirmar la secuencia exacta en la partida.

DirectSound (`../Skyrim_Android/runtime/dsound.c#L114`) ahora mantiene por separado las referencias del búfer y la interfaz 3D. Destruye el objeto cuando ambas cuentas llegan a cero. El bloqueo del mezclador protege las validaciones de ranura, generación, dirección e interfaz y las referencias compartidas por duplicados. Se retienen hasta 4096 interfaces retiradas para demorar la reutilización de direcciones. Una referencia antigua podría coincidir si la dirección se reasigna después de esa ventana. Con las 512 ranuras ocupadas, la creación devuelve un error y revierte la asignación. El registro HCOM genérico no cambió.

Resultados (`pixel-bench/dsound-check-arm64.log`) · Parche sobre el código local anterior (`dsound-lifetime-only.patch`) · Compilación (`build-dsound-lifetime-O2.log`). Pasaron ambos órdenes de liberación, la recuperación del búfer desde la interfaz 3D, los duplicados, el listener, los rechazos de cabeceras inválidas, el registro lleno, 800 carreras de dos hilos con el mezclador activo y otros 8192 retiros. Se usaron las funciones de DirectSound y el asignador del port en un ejecutable separado.

**Resultado del parche D3D9.** El mismo PID rechazó dos llamadas desde `0x00e94f09` para los ID 11324 (`pixel-bench/com-owner-entry-20261214-020126.game.log#L57673`) y 14696 (`pixel-bench/com-owner-entry-20261214-020126.game.log#L84359`), ambos de generación 1. En los dos casos `guest` difería de `current`. Después quedaron registrados los cuadros 3300 y 6000, respectivamente, y finalmente el 16500.

### Temperatura y rendimiento de la partida

| Dato | Medición | Alcance |
| --- | --- | --- |
| Tiempo en primer plano (`pixel-bench/com-owner-entry-20261214-020126.session-battery.txt`) | 01:50:49.446 a 02:00:34.759, unos 9 min 45 s | Incluye menús, arranque y cargas. |
| Superficie estimada del Pixel (`pixel-bench/com-owner-entry-20261214-020126.skin.txt`) | 39.62 °C a las 01:59:50, 41.33 °C a las 02:00:25 y 41.25 °C a las 02:00:32.965 | `VIRTUAL-SKIN` mide una estimación de la superficie. La última muestra previa al error dista 1.26 s. |
| Batería (`pixel-bench/com-owner-entry-20261214-020126.session-battery.txt`) | 33.9 °C a las 01:51:27 y 34.6 °C a las 01:59:47 | Dos lecturas dentro de la sesión. |
| CPU del proceso (`pixel-bench/com-owner-entry-20261214-020126.performance.csv`) | Media de 183 % de un núcleo, intervalo de 110 a 243 % | 17 muestras del perfilador. Equivale a 1.83 núcleos ocupados de media. |
| Presentaciones del juego (`pixel-bench/com-owner-entry-20261214-020126.game.log#L154005`) | 1280 × 720, tope de 30 FPS, último marcador en 16500 | Aproximadamente 28.2 a 28.7 llamadas por segundo durante toda la sesión, suponiendo que el cierre ocurrió antes del siguiente marcador de 16800. |

El contador (`../Skyrim_Android/runtime/platform_sdl.c#L272`) avanza al pasar por el gancho de `Present` y escribe cada 300 cuadros. El watchdog (`../Skyrim_Android/runtime/dispatch.c#L135`) cuenta esperas nominales de cinco segundos. Dividir por ese reloj puede sobreestimar la tasa real. Para medir los FPS visibles, las pausas y el percentil 95 de tiempo por cuadro, capturar las marcas de presentación de SurfaceFlinger durante la próxima partida.

## Cierres del 13 de diciembre y guard de `f_94AE40`

A las **17:19:03** y **17:19:46**, el hilo `SDLThread` produjo `SIGSEGV / SEGV_ACCERR`. El proceso llevaba **42 s** y **28 s**, respectivamente. Las dos trazas coinciden en `f_94AE40+0x7984` (PC relativo ARM64 `0x43C4314`), llamado desde `f_95C730` y `f_8492B0`. Los registros muestran el mismo desplazamiento invitado `0x68` con dos bases de memoria ARM64 distintas. Justo antes aparece `load object: ignored invalid pointer 00000000`. Esa línea corresponde a otro guard y la proximidad temporal no demuestra que ese guard causara el fallo posterior. Android clasificó el cierre posterior del lanzador como retirada de tarea.

Evidencia: logcat de crashes (`pixel-bench/recent-dec13-crashes.log`), historial del sistema (`pixel-bench/recent-dec13-exits.log`), registro de las 17:19:03 (`pixel-bench/recent-dec13-previous.log`) y registro de las 17:19:46 (`pixel-bench/recent-dec13-runtime.log`).

### Ruta confirmada

- En exe_28.c (`gen/exe_28.c`), `f_94AE40` inicializa un resultado local en `ebp-0x34` antes del bloque opcional `L_94B187`. Dentro de ese bloque carga en `ecx` el valor de la variable global invitada `0x11E07D0`.
- exe_02.c (`gen/exe_02.c`), `f_461130`, devuelve `ecx + 0x68`. Con `ecx=0` devuelve `0x68`. La primera copia que sigue usa ese resultado como origen, copia nueve palabras de 32 bits a `ebp-0xA8` y falla en el `ldp q0, q1, [x15]` del binario ARM64. `0x68` es el desplazamiento de un campo; la clase exacta del objeto aún no está confirmada.
- `L_94B1E8` ya es un destino del flujo original cuando se omite la transformación opcional. Vuelve a consultar `0x11E07D0` y salta a `L_94B20D` cuando está en cero. El guard anterior que sigue a `f_950BB0` cubre otro punto de `f_94AE40`.
- La escritura en `f_94E1D0` asigna a `0x11E07D0` el resultado de la llamada virtual con retorno invitado `0x94E559`. `f_94EB40` lo pone en cero tras la llamada con retorno `0x94EC2F`. Falta observar cuál de estas rutas precede al fallo, si la llamada virtual devuelve cero o si la actualización entra antes de inicializar el objeto.

### Parche aplicado y validación pendiente

- El guard comprueba `0x11E07D0` antes de llamar a `f_461130` en `L_94B187`. Si vale cero, registra `scene transform: skipped null object in f_94AE40` una vez por proceso y salta a `L_94B1E8`, conservando el resultado calculado en `ebp-0x34`. La aplicación del script se verificó dos veces con el mismo hash de salida. Script de guardas (`startup/guard-startup-failures.py`)
- La compilación usó `-DLB_THINLTO=OFF -DLB_GEN_OPT=-O2`. El APK actualizado reemplazó `libmain.so` y se instaló con la misma firma. Los hashes de los guardados coincidieron antes y después de instalar. Log de compilación (`build-scene-transform-O2.log`)
- Para verificar la rama, repetir la carga y buscar el mensaje del guard seguido de cuadros nuevos en el mismo proceso. Para investigar por qué el puntero termina en cero, registrar las escrituras a `0x11E07D0` con el valor, hilo invitado y fase de carga, y correlacionarlas con la entrada a `L_94B187`.
- En los intentos del mismo guardado a las 21:00:39 y 21:01:24, los PID `25525` y `25636` registraron `scene transform: skipped null object in f_94AE40` después del último marcador de cuadros (`frame 300`). Ambos cerraron a los 24 s de iniciar el proceso con `SIGSEGV` al leer la dirección invitada `0xD0` en `f_453700+0x44`. El llamador fue `f_94AE40`, retorno invitado `0x94BCD8`: el valor devuelto por `f_8B70D0` se pasó a `f_453700`, que intentó leer el campo `+0xD0` desde base cero. No se observó renderizado después del mensaje ni se estableció por qué `f_8B70D0` devolvió cero. Primera traza (`pixel-bench/navmesh-release-play-20261213-210051-1.log`) · Segunda traza (`pixel-bench/navmesh-release-play-20261213-210051-4.log`) · Código del llamador (`gen/exe_28.c`)
- `f_94AE40` llama a `f_8B70D0` con el objeto que recibió al entrar. `f_8B70D0` devuelve cero explícitamente en `L_8B70FA` si el campo `this+0x68` está vacío. Si el campo contiene un objeto, llama a su método virtual `+0x1B8` y devuelve lo que produzca el método. Otro llamador, con retorno invitado `0x8A4200`, ya comprueba el cero. Los registros de ambos cierres capturaron el resultado, pero no la rama que lo produjo. Código de la consulta (`gen/exe_25.c`)
- El nuevo guard comprueba `eax` inmediatamente después de `f_8B70D0`. Si vale cero, retira los cuatro bytes del argumento ya preparado para `f_8D1B30` y salta a `L_94BE05`, que el juego ya usa para omitir ese bloque. El salto ocurre antes de apilar el retorno de `f_453700`, y antes de que esta función produzca un valor x87. En `0x94BCD1` la traza actual distingue `null-field` y `null-virtual-result`. Falta observar uno de esos resultados y comprobar si avanzan los cuadros. Script de guardas (`startup/guard-startup-failures.py`) · Salto aplicado (`gen/exe_28.c`)
- Se verificó que una segunda aplicación del script deja los mismos hashes de `exe_25.c` y `exe_28.c`. `libmain.so` compiló con `-O2` y `LB_THINLTO=OFF`. Log de compilación (`build-scene-object-O2.log`)
- Al buscar casos similares, priorizar firmas repetidas del mismo APK como una lectura de puntero seguida de un desplazamiento bajo. Revisar `f_A9B570` y `f_A01160` si reaparecen. Mantener `f_B98C80` asociado a la compilación ThinLTO hasta tener una traza de otra compilación. Cada candidato requiere verificar el origen del puntero y qué salida admite el flujo original.

### Revisión en bloque de retornos nulos

- Un barrido del C generado, deduplicado por dirección de retorno invitada, encontró 50 llamadas directas a `f_8B70D0`. Cinco comprueban `eax` inmediatamente, incluida la recién parcheada, y once lo pasan en `ecx` directamente a otra función. Los 34 sitios restantes requieren seguir el valor por más instrucciones. El conteo de once sirve para priorizar, porque puede haber comprobaciones anteriores o funciones receptoras que admitan cero.

| Retorno de `f_8B70D0` | Validación anterior al uso | Primer acceso del consumidor |
| --- | --- | --- |
| `0x60A42A`, `0x60A43D` | Se validó una consulta anterior en `0x60A41E`. Cada llamada vuelve a consultar. | `f_496940` lee `+0xD8` mediante `f_559450`. |
| `0x8A389A` | Comprueba `this+0x68`, que es el objeto de la llamada virtual. | `f_4301B0`, con argumento 4, lee 16 bits en `+0x54`. |
| `0x8A420E` | Se validó una consulta anterior en `0x8A4200`. La llamada vuelve a consultar. | `f_4301B0` lee `+0x54`. |
| `0x8AD4E6` | No se comprobó el resultado de esta consulta. | `f_4974A0` escribe el byte `+0x120`. |
| `0x8B0B8A` | Comprueba `this+0x68` antes de la consulta. | `f_499240` lee `+0xD8` antes de comprobar el valor del campo. |
| `0x9C76AD` | Usa el objeto de `0x11F21F0`; no se comprobó el resultado. | `f_497CA0` lee `+0x124` mediante `f_559450`. |
| `0x9C77E2` | Usa el objeto de `0x11F21F0`; no se comprobó el resultado. | `f_84E3A0` lee `+0xC`. |
| `0x9C801F` | La ruta descarta `-1` de `f_8A7570`, que consulta otra entrada de la tabla virtual del mismo objeto. | `f_4301B0` lee `+0x54`. |
| `0x9C8733`, `0x9CA431` | Comprueban el campo `+0x24` de otro objeto y consultan el de `0x11F21F0`. | `f_498910` lee `+0x124` antes de comprobar el valor del campo. |

En las once rutas, el primer acceso requiere que el resultado nuevo sea válido. Esta revisión localiza los accesos y las comprobaciones visibles. Aún falta comprobar cuáles reciben cero durante la carga y qué salidas son apropiadas en cada caso. Llamadores en `exe_10.c` (`gen/exe_10.c`) · Llamador en `exe_24.c` (`gen/exe_24.c`) · Llamadores en `exe_25.c` (`gen/exe_25.c`) · Llamadores en `exe_31.c` (`gen/exe_31.c`)

La instrumentación deja tres tipos de eventos en el log interno, todos con el ID del hilo invitado:

- `scene refs: global 011e07d0` registra el valor previo y el escrito en `0x94E559/assign` y `0x94EC2F/clear`. Son las dos escrituras directas localizadas en el C generado. La lectura del guard de transformación también registra el hilo cuando observa cero. Escrituras y lectura (`gen/exe_28.c`)
- `scene refs: link-write` registra la escritura a `owner+0x68` en `f_8AA4C0`. En esta ruta se reserva un bloque de `0xB4` bytes, se llama a `f_906DC0` si la reserva funciona y se guarda el resultado. Se registra la dirección del objeto y el valor antes y después. El sitio rastreado cubre esta asignación específica. Otras escrituras indirectas siguen siendo posibles. Asignación (`gen/exe_25.c`)
- `scene refs: lookup` registra `caller`, `owner`, el campo `link` en la primera comprobación y el resultado de `f_8B70D0`. `null-field` identifica un campo `+0x68` nulo; `null-virtual-result` identifica un retorno nulo del método; `resolved` identifica un resultado válido. Cubre las once llamadas de la tabla y `0x94BCD1`. Sustituye los dos mensajes específicos de `f_453700`. Cada combinación de sitio y resultado se registra una vez por proceso, y cada sitio de escritura tiene un límite de 32 registros. Instrumentación (`startup/guard-startup-failures.py`)

Para correlacionar una carga, buscar `scene refs:` y `scene transform:` entre los marcadores de cuadros. Comparar hilo, orden de los mensajes y dirección del objeto antes de atribuir una pérdida a una escritura. Los valores previos son lecturas de diagnóstico y el orden de mensajes de distintos hilos no demuestra causalidad. La relación con navmesh sigue sin confirmarse.

La instrumentación compiló a `-O2` sin ThinLTO. Una segunda aplicación del script dejó los mismos hashes en los dos archivos generados. El APK se instaló con la misma firma y el único cambio en su contenido fue `libmain.so`. Log de compilación (`build-scene-refs-O2.log`) · Hashes antes (`pixel-bench/scene-refs-before-saves.txt`) · Hashes después (`pixel-bench/scene-refs-installed-saves.txt`)

### Primera carga instrumentada en el Pixel

- En el PID `26232`, el hilo invitado `260` registró `0x11E07D0` de `0` a `0x6396D3A8` en `94E559/assign`. En la línea siguiente, `0x94BCD1` resolvió el objeto `0x6047D0A4`, con enlace `0x6048014C` y resultado `0x61F12EC8`. El resultado también aparece en `0x9C77E2`. Las cinco consultas registradas, incluida la del guard de escena, dieron `resolved`. No se registraron un `clear` ni resultados nulos de escena. El guard de alineación de navmesh (`pixel-bench/scene-refs-live-20261213-212044-2.log#L4128`) sí rechazó el objeto `0x537074EB` para la entrada `0x726F6D72`. La traza no vincula ese rechazo con el cierre posterior. El muestreo de esta sesión no observó cuándo se pierde la referencia. Log interno (`pixel-bench/scene-refs-live-20261213-212044-2.log`)
- El último marcador fue `frame 7800`. Android registró `SIGSEGV / SEGV_MAPERR` a las 21:17:08, tras 274 s de ejecución, en `B_IDirect3DSurface9_LockRect+0xA8` y con dirección nativa `0x60`. ADB encontró el lanzador en primer plano y ningún PID del juego. Registro de Android (`pixel-bench/scene-refs-live-20261213-212044-logcat.log`)
- La instrucción ARM64 `ldr x8, [x10, #0x60]` toma el método `GetDesc` de la tabla virtual de la superficie. En el fallo, el puntero nativo de la superficie en `x21` era distinto de cero y el puntero a su tabla virtual en `x10` era cero. El registro COM entrega el puntero nativo bajo el mutex y la llamada ocurre después de soltarlo. Falta confirmar si la superficie había sido liberada, si se reutilizó su entrada o si otra escritura invalidó el objeto. Registro COM y llamada a GetDesc (`../Skyrim_Android/runtime/d3d9_bridge.cpp`)

### Referencias durante la carga

En el PID `27021` se registraron cuatro consultas resueltas. En `0x94BCD1` el hilo `260` obtuvo `0x61FBB110` después de la asignación de `0x63607010` a `0x11E07D0`. Tampoco se registró un valor nulo en esta carga. El registro solo conserva la primera aparición de cada combinación de sitio y resultado por proceso. Asignación y consulta (`pixel-bench/com-surface-play-20261213-213122-2.log#L48956`)

En `f_8B70D0` (`gen/exe_25.c#L31497`) se lee `owner+0x68` tres veces en la ruta de llamada virtual. La primera lectura decide la rama, la segunda proporciona el objeto del que se toma la tabla virtual y la tercera proporciona `this`. La traza guarda solo la primera. Una diferencia entre las tres pasaría inadvertida si la llamada fallara antes del registro de salida.

**Prueba propuesta.** Identificar cada carga y registrar las tres lecturas existentes antes del despacho, junto con el hilo, el objeto y el destino `+0x1B8`. Conservar los últimos eventos en un búfer circular y volcarlo ante un cambio, un nulo o un cierre. Comparar con `94E559/assign` y `94EC2F/clear`. Si el objeto aún no existe, probar diferir el bloque opcional hasta la siguiente actualización válida. Si cambia entre lecturas, revisar quién lo reemplaza y cómo se mantiene vivo durante la llamada. Evitar modificar los once consumidores en bloque.

## D3D9 y registro COM

### Vida de la superficie D3D9 en `LockRect`

- El binario del cierre (`34f23895ad674d9f6057aa4bb06e6ffe81949219`) sitúa la llamada invitada en el retorno `0x082275F3` de `f_82271D9`, en D3DX9. La función lee el método `LockRect` de la tabla virtual invitada en `+0x34`. El puente alcanza el método y obtiene el puntero nativo `0x7708247830` del registro. El fallo ocurre cuando el puente lee el slot `+0x60` para llamar a `GetDesc`, antes de bloquear la superficie o copiar píxeles. Llamada en D3DX9 (`gen/d3dx9_14.c#L60683`) · Puente D3D9 (`apk-build/com-owner-before/d3d9_bridge.cpp#L743`) · Traza ARM64 (`pixel-bench/scene-refs-live-20261213-212044-logcat.log#L389`)
- D3DX9 llama a `GetDesc` sobre la superficie de entrada al principio de esta función. La superficie que después pasa a `LockRect` puede ser la de entrada, una guardada por D3DX9 o una temporal de `CreateRenderTarget`. En la ruta temporal, el `Release` local aparece si falla `StretchRect` o después de que retorna el helper que procesa la superficie. La traza no conserva cuál de esas superficies entró al puente. Entrada (`gen/d3dx9_14.c#L60159`) · Creación y liberación de la temporal (`gen/d3dx9_14.c#L60373`) · Selección de superficie (`gen/d3dx9_14.c#L60424`)
- **Posible liberación concurrente.** El puente lee la entrada bajo `g_lock` y devuelve un puntero sin adquirir una referencia COM adicional. `LockRect` llama a `GetDesc` después de que se suelta el mutex. En otro hilo, `com_Release` puede hacer el `Release` nativo final antes de llamar a `com_forget` para invalidar la entrada. También puede ocurrir la liberación después de que `LockRect` haya tomado el puntero. La entrada puede entregar un puntero no nulo cuyo objeto ya caducó. La traza es compatible con esa ventana, pero carece de eventos de `Release` para confirmarla. Registro y liberación (`apk-build/com-owner-before/d3d9_bridge.cpp#L57`) · Conteo de referencias de DXVK (`../Skyrim_Android/android/app/jni/dxvk/src/util/com/com_object.h#L43`)
- **Reutilización de entrada.** La función `com_forget` marca el wrapper como inválido, libera su bloque invitado y permite reutilizar el ID de inmediato. `com_host` acepta el ID del wrapper con una comprobación de rango y no valida su identidad ni el tipo del objeto actual. Un wrapper obsoleto cuyo `+4` aún conserve el ID podría resolver a otro objeto después de la reutilización. Un slot que todavía estuviera vacío habría devuelto un puntero nativo nulo y habría fallado en la lectura anterior, `ldr x10, [x21]`. Aquí `x21` era no nulo y esa lectura produjo cero. No se registraron el ID ni el tipo durante el cierre. Asignación y reciclaje de IDs (`apk-build/com-owner-before/d3d9_bridge.cpp#L89`)
- **Superficies de una textura.** El método `GetSurfaceLevel` adquiere una referencia y ese nivel delega `AddRef` y `Release` a su textura contenedora. Al destruir la textura, DXVK destruye sus niveles. La liberación en el puente invalida únicamente el wrapper que recibió `Release`. La limpieza de BC elimina sus asociaciones y deja las entradas COM de los niveles registradas. Esto deja una segunda vía para una entrada obsoleta si el `Release` final llega por el wrapper de la textura. No se ha identificado la superficie de la traza como un nivel de textura. Adquisición del nivel (`../Skyrim_Android/android/app/jni/dxvk/src/d3d9/d3d9_texture.cpp#L48`) · Referencias delegadas (`../Skyrim_Android/android/app/jni/dxvk/src/d3d9/d3d9_subresource.h#L38`) · Destrucción de niveles (`../Skyrim_Android/android/app/jni/dxvk/src/d3d9/d3d9_texture.h#L50`) · Limpieza BC (`../Skyrim_Android/runtime/d3d9_bcemu.cpp#L122`)

La compilación siguiente añadió una generación por ID y los eventos de referencia descritos abajo. La traza del PID `26232` es anterior a ese cambio.

### Traza COM desplegada en el Pixel

- Los eventos `d3d com:` de `wrap`, `reuse`, `replace-type` y `forget` registran el ID, su generación, el wrapper invitado, la interfaz y el puntero nativo. `release-begin` y `release-end` permiten ver si hubo un `Release` final (`value=00000000`). `lock-begin` captura la entrada resuelta; `lock-desc` registra el retorno de `GetDesc`. Un caso relevante es `lock-begin` sin `lock-desc` en el mismo hilo, seguido del cierre anterior. Comparar `guest` con `current` para ver si el wrapper que llegó al puente coincide con el de la entrada actual. Registro COM (`../Skyrim_Android/runtime/d3d9_bridge.cpp`)
- `level-owner` registra la relación entre superficies de nivel y sus texturas 2D o cúbicas, para correlacionar un `Release` de la textura con el puntero de la superficie. El diagnóstico conserva las operaciones de referencia y el flujo de `LockRect`; solo añade metadatos y trazas. Su volumen y posible efecto en los tiempos deben tenerse en cuenta al comparar sesiones. Relación con texturas (`../Skyrim_Android/runtime/d3d9_bcemu.cpp`)
- La compilación y la instalación están verificadas. Hashes antes de instalar (`pixel-bench/com-surface-trace-before-saves.txt`) · Hashes después de instalar (`pixel-bench/com-surface-trace-installed-saves.txt`)

### Resultado con el mismo guardado

- El PID `27021` llegó al marcador `frame 4800` y cerró a las 21:30:54, tras 178 s. ADB encontró el lanzador en primer plano y el proceso ya no estaba activo. La traza contiene 8 464 pares `lock-begin` y `lock-desc`, incluidos 8 238 en el retorno D3DX `0x082275F3`. Ningún `lock-begin` observado resolvió un wrapper distinto, un puntero nativo nulo o una generación con un `Release` final registrado. El cierre previo de `LockRect` sigue sin reproducirse con esta traza. Log interno (`pixel-bench/com-surface-play-20261213-213122-2.log`) · Logcat (`pixel-bench/com-surface-play-20261213-213122-logcat.log`)
- Las dos liberaciones cruzadas fueron de `IDirect3DVertexBuffer9` y llegaron al puente desde `f_E94EE0` (`gen/exe_57.c#L5787`), con retorno invitado `0x00E94F09` en el hilo `260`. La tabla siguiente muestra el orden de los eventos.
- Android registró el fallo (`pixel-bench/com-surface-play-20261213-213122-logcat.log#L437`) en `com_Release+0x238`. Allí `x20` contenía el wrapper, `x27` el ID y `x23` el puntero nativo nulo. Queda por aclarar por qué el wrapper discordante seguía accesible y si este mecanismo intervino también en el cierre anterior de la superficie.

### Prueba de liberación cruzada

**Fallo confirmado en el PID `27021`.** `lookup_com` (`apk-build/com-owner-before/d3d9_bridge.cpp#L57`) lee el ID en `guest+4` antes de tomar `g_lock`. Comprueba el límite superior del ID y devuelve `slot.host` sin exigir que `slot.guest` coincida con `guest`. `com_Release` (`apk-build/com-owner-before/d3d9_bridge.cpp#L145`) registra la discordancia y de todos modos ejecuta `u->Release()`. Cuando devuelve cero, `com_forget` (`apk-build/com-owner-before/d3d9_bridge.cpp#L124`) vuelve a leer el ID, vacía la entrada actual y libera el bloque del wrapper recibido.

| Línea de la traza | Wrapper recibido | Dueño registrado | ID y generación | Resultado |
| --- | --- | --- | --- | --- |
| 67 306 (`pixel-bench/com-surface-play-20261213-213122-2.log#L67306`) | `0x21136390` | `0x252827A0` | `9731`, gen. 2 | `Release` devolvió cero y se vació la entrada. |
| 70 003 (`pixel-bench/com-surface-play-20261213-213122-2.log#L70003`) | `0x211C0560` | `0x20B79220` | `9645`, gen. 2 | Se repitió la liberación cruzada. |
| 70 047–70 059 (`pixel-bench/com-surface-play-20261213-213122-2.log#L70047`) | `0x20B79220` | Entrada vacía | `0x25AD = 9645` | `x23=0` en `com_Release` y lectura nativa de cero. |

**Dato que falta.** Ambos wrappers discordantes aún tenían `vt=0x201937E0`. La ruta normal de retiro escribe `0xDEAD0000`. La traza del APK anterior (`apk-build/com-owner-before/d3d9_bridge.cpp#L42`) omite las altas y bajas ordinarias de los búferes de vértices. No permite saber si se reutilizó la memoria del wrapper, se sobrescribió el ID o se conservó una referencia vieja. En `f_E94EE0` (`gen/exe_57.c#L5772`) la referencia sale de `entrada+8` y se borra después de la llamada. Rastrear su escritura en `f_E94E30` (`gen/exe_57.c#L5740`) y la limpieza desde `f_E98750` (`gen/exe_57.c#L12812`) con dirección de entrada, índice, hilo, wrapper, ID, generación y puntero nativo.

**Corrección instalada el 14 de diciembre.** El puente actual (`../Skyrim_Android/runtime/d3d9_bridge.cpp#L64`) valida el dueño, el ID activo, la tabla virtual, la interfaz y la generación en `+12`. `com_Release` (`../Skyrim_Android/runtime/d3d9_bridge.cpp#L175`) mantiene el bloqueo hasta retirar la entrada validada. Un rechazo devuelve cero al invitado sin tocar el recurso nuevo. Se retienen hasta 4096 wrappers retirados de búferes de vértices e índices para retrasar la reutilización de su dirección. La protección es limitada si se vuelve a asignar la misma dirección después de esa ventana. El cambio también protege las llamadas de bloqueo y desbloqueo de superficies y búferes durante su ejecución. Queda pendiente el ciclo de vida compartido de texturas y niveles. Parche respecto al árbol local anterior (`com-owner-only.patch`) · Compilación (`build-com-owner-O2.log`)

La prueba ARM64 (`pixel-bench/com-owner-check.cpp`) usa el registro y el asignador reales con objetos COM simulados. En el Pixel pasaron la liberación tardía con ID reciclado, el doble `Release`, la comprobación de cabeceras alteradas, 8192 retiros y 100 carreras de dos hilos con una sola liberación nativa por caso. Resultados (`pixel-bench/com-owner-arm64-check.log`). En la partida se rechazaron dos liberaciones cruzadas antes del [cierre en audio](#cierre-al-entrar-en-un-edificio).

**Diseño y pruebas de referencia.** Los pasos siguientes incluyen alternativas todavía sin probar, como adquirir una referencia temporal en cada operación.

1. Validar la identidad completa bajo el mismo bloqueo antes de usar el puntero. Comprobar ID activo, dueño, interfaz compatible, generación y puntero nativo. Si falla la validación en `Release`, registrar el incidente y salir sin ejecutar `Release`, `forget` ni `gfree` sobre esa identidad.
2. Coordinar la adquisición y el retiro de la entrada. Conservar la identidad validada y volver a comprobarla al retirar el registro. Evitar que una llamada en curso use un puntero cuyo último dueño ya lo liberó. Probar una referencia temporal adquirida mientras la entrada sigue protegida, con su liberación equilibrada y coordinada con el registro. [Reglas de referencia COM](https://learn.microsoft.com/en-us/windows/win32/api/unknwn/nf-unknwn-iunknown-addref)
3. Simular un wrapper A retirado y otro B que recibe el mismo ID. Una liberación tardía de A debe dejar intactos el contador nativo de B, su entrada y la lista de IDs libres. Al liberar la única referencia de B, el ID debe volver una sola vez a la lista. Repetir con dos hilos y con una entrada ya vacía.
4. Probar aparte la reutilización de la misma dirección invitada. Guardar la generación en `guest+12`, hoy inicializado en cero, ayuda con un ID reciclado en otro bloque. Si se sobrescribe todo el bloque, un puntero antiguo también verá la generación nueva. Para aislarlo, retrasar la reutilización de esos bloques en una compilación de diagnóstico y conservar la generación esperada fuera del wrapper en el punto que guarda la referencia.

### Superficies que cambian de textura

La reconstrucción del registro del PID 27021 (`pixel-bench/com-surface-play-20261213-213122-2.log`) mostró **316 cambios de identidad de textura en 315 wrappers de superficie** sin cambio de generación de la superficie. En 270 cambió también la dirección nativa de la textura. En los otros 46, la dirección nativa coincidía, pero cambió el ID o la generación de la textura. Son cambios de asociación observados durante la reutilización de memoria. Por sí solos no demuestran un acceso a un objeto destruido.

Ejemplo reproducible en la traza. La superficie `1241`, generación 1 (`pixel-bench/com-surface-play-20261213-213122-2.log#L1154`), estaba asociada a la textura `1240`, generación 1. En las líneas 8145–8151 (`pixel-bench/com-surface-play-20261213-213122-2.log#L8145`), esa textura llega a cero y el ID `1240` pasa a generación 2 con otro puntero nativo. La superficie sigue siendo `1241`, generación 1, con el mismo wrapper `0x20317370`. El siguiente `GetDesc` devuelve éxito.

**Cómo repetir el conteo.** Leer una sola copia del log y buscar `d3d com:` en cualquier posición. En la línea 6698 (`pixel-bench/com-surface-play-20261213-213122-2.log#L6698`) hay otro mensaje antes de `lock-begin`. Mantener las entradas activas con `wrap`, `reuse` y `forget`. Para cada `level-owner`, resolver tanto la superficie como la textura por dirección invitada y nativa. Comparar la pareja `(ID, generación)` de la textura con la última de esa misma generación de superficie. Las 8 238 llamadas desde `0x082275F3` tenían una asociación previa de nivel. Los 8 464 eventos `lock-begin` tuvieron su correspondiente `lock-desc` con éxito. Esto verifica `GetDesc`, sin cubrir el resultado posterior de `LockRect`.

**Prueba propuesta.** Registrar la relación textura–nivel para todas las texturas 2D y cúbicas, incluidas las que no usan emulación BC. Al terminar la vida pública compartida, retirar las asociaciones de esa generación, sus copias auxiliares y los niveles correspondientes, sin liberar dos veces el objeto nativo. Probar con el último `Release` tanto por la textura como por un nivel. Verificar que las llamadas en curso mantienen vivo el recurso y que una textura nueva no hereda datos de la anterior. DXVK separa las referencias públicas y privadas (`../Skyrim_Android/android/app/jni/dxvk/src/util/com/com_object.h#L50`), por lo que un retorno público de cero no fecha necesariamente la destrucción nativa.

## Parches ya aplicados y verificados

| Cambio | Implementación | Evidencia y límites |
| --- | --- | --- |
| Guard de navmesh | `f_6D9480` descarta candidatos por debajo de `0x10000` antes de `f_69AD00` y vecinos bajos antes de `f_68F200`. Retira el argumento de la pila y reutiliza `L_6D975A` o `L_6D9755`. `f_69AD00` conserva su guard previo del objeto desalineado. | Aplicado mediante el script local (`startup/guard-startup-failures.py`). Cubre las referencias bajas observadas; queda pendiente su procedencia. |
| Espera del límite de FPS | En Android, util_fps_limiter.cpp (`../Skyrim_Android/android/app/jni/dxvk/src/util/util_fps_limiter.cpp`) usa `std::this_thread::sleep_until` en lugar de la espera activa de DXVK. El ajuste de 30 FPS con el código anterior hacía que el menú rondara 1 FPS. | El APK corregido dio 29.92 FPS en 45.2 s, p95 de 33.36 ms y 1.058 núcleos equivalentes. El uso de CPU fue aproximadamente 18 % menor que en la pasada anterior a 720p sin límite. La cámara cambió y el muestreo de cuadros de la referencia inicial perdió muestras, así que su promedio de FPS no debe usarse. No se demostró una reducción térmica sostenida. Datos del límite (`pixel-bench/cap-720-gameplay.json`) · Referencia inicial (`pixel-bench/base-720.json`) |
| Llamada virtual nula en `f_9F31C0` | Las dos llamadas de la tabla virtual, campo `+0x1F4`, validan el destino con `rt_is_callable` antes del despacho. Salidas `L_9F337C` y `L_9F3358`. | El fallo original registró `no recompiled code at 00000000 (return address 009f3300)`: el runtime abrió un diálogo fatal y abortó al cerrarlo. El cambio de foco fue una consecuencia del diálogo. La prueba ARM64 aislada pasó para los destinos nulo, inválido y válido. En el juego hubo cuatro regresos por Inicio, notificaciones y Ajustes con el mismo PID, cuadros nuevos y guardados intactos. El cero no reapareció durante esos regresos. Fallo original (`pixel-frame-pacing-runtime.log`) · Pruebas (`pixel-bench/candidate-resume-results.txt`) |

El APK base actual reúne estos cambios. El código bajo `gen/` se genera a partir del ejecutable Steam desempaquetado (`FalloutNV.exe.unpacked.exe`). Aplicar los cambios duraderos mediante el script de guardas. El repositorio de código de trabajo es `Skyrim_Android/`; `fallout-new-vegas-android-port/` contiene el flujo público separado. Hay cambios locales previos en el runtime y DXVK. Revisar `git status` antes de tocar cualquiera de los repositorios.

## ThinLTO y resultados de optimización

- **Compilación local del 14 de diciembre.** CMake (`build-android/CMakeCache.txt#L282`) conserva `-O2`, `LB_THINLTO=OFF` y `LB_STRICT_ORDER=OFF`. El SHA-256 de `build-android/game/libmain.so` coincide con el del APK de diagnóstico (`new-vegas-queue-trace-O2.apk`) en `lib/arm64-v8a/libmain.so` y es `d4d57e61cde1de7de372773705e37296178256cb3882d216320eba5cc67200c9`. Mantener separado el experimento ThinLTO.
- APK ThinLTO (`new-vegas-candidate-guard-O2-thinlto.apk`): SHA-256 `76acb17661b0d5fbb35e512d7b8e07af004d852c6bd0c6f528cda32efe928371`, Build ID `0d694ae7ca469136a8c4fc277f75b0c90005ca46`. El enlace final usó `-O2 -flto=thin`; se detuvo un primer enlace que había heredado `-O3`. El APK experimental reemplazó solo `libmain.so` en el contenido firmado. Registro del enlace final (`build-thinlto-O2.log`)
- En la pasada de referencia de 180.3 s, a 720p y límite de 30, el APK base dio **29.93 FPS**, **1.070 núcleos equivalentes**, p95 de **33.40 ms**, superficie estimada **33.9 → 35.7 °C** y batería **28.7 → 30.1 °C**. Ambos intentos ThinLTO cargaron la misma vista, pero terminaron con `SIGSEGV` en `f_B98C80+0x34C`, lectura invitada en `0x8`. No produjeron datos de CPU, FPS medios o temperatura comparables. El primer intento terminó aproximadamente 29 s después de iniciar el muestreo; el segundo terminó antes del primer punto de 15 s. Estos cierres reproducen un fallo con ese APK, sin aislar si ThinLTO lo introdujo o hizo visible un defecto previo. Se restauró el APK base y se verificaron su hash, el límite y los guardados. Referencia (`pixel-bench/thinlto-A2-current.json`) · Primer cierre (`pixel-bench/thinlto-B-runtime.log`) · Segundo cierre (`pixel-bench/thinlto-B2-runtime.log`)
- A 720p y 30 FPS, dos pasadas de ~50 s con y sin perfilador dieron 29.97/29.98 FPS y 1.050/1.042 núcleos equivalentes. Se restauró el perfilador. Bajar a 540p sin límite tampoco mostró menor carga de CPU en la pasada corta. Ninguna de esas pruebas demuestra una diferencia térmica sostenida. Perfilador activo (`pixel-bench/profiler-on-720.json`) · Perfilador desactivado (`pixel-bench/profiler-off-720-gameplay.json`) · Pasada a 540p (`pixel-bench/base-540.json`)

## Navmesh y otros cierres anteriores

### Cierre repetido en la limpieza de navmesh el 13 de diciembre

- A las 20:33 con el APK base y a las 20:54 con el APK parcheado, `SDLThread` leyó la dirección invitada `0x4` en `f_401970+0x138`, por la misma cadena `f_6D9480 → f_42FA40 → f_42FDA0 → f_401970`. La sesión parcheada llevaba 327 s y el último cuadro registrado fue el 9300. El guard de `f_94AE40` no emitió su mensaje. Log de Android (`pixel-bench/scene-transform-crash-20261213-205508-logcat.log`) · Log interno (`pixel-bench/scene-transform-crash-20261213-205508-runtime.log`)
- Justo antes del cierre parcheado, el guard de navmesh descartó el vecino `0xDC0`. `f_42FB00` inicializa a cero la referencia local `ebp-0x5C` y `f_69AD00` toma la referencia del campo `+0x54` de la entrada a través de `f_690890`. Al finalizar la iteración, `L_6D975A` libera la referencia local con retorno invitado `0x6D9766`. El vecino se obtiene por otra ruta, `f_5582F0`, que indexa un arreglo de entradas de 16 bytes. Limpieza de la referencia (`gen/exe_15.c`) · Adquisición (`gen/exe_14.c`)
- El desensamblado y los registros precisan el fallo: el subobjeto de liberación era `0x8B502468`. El decremento devolvió cero, y el código leyó una tabla virtual nula del subobjeto y después intentó leer su segundo slot en `0x4`. La referencia local puede seguir apuntando a un subobjeto cuyo encabezado ya es inválido. Queda pendiente determinar cuándo se pone a cero la tabla virtual y si ocurre por una referencia obsoleta o por otra escritura. Funciones de liberación (`gen/exe_00.c`)
- El guard nuevo conserva el decremento y omite la llamada virtual si la tabla es nula y los retornos invitados son `0x42FDBC → 0x42FA4F → 0x6D9766`. Reutiliza `L_401997` para restaurar la pila y emite una vez `outdoor navmesh: skipped final release with null vtable for ...`. La prueba en el Pixel debe buscar ese mensaje seguido de cuadros nuevos en el mismo proceso. Si se activa, el objeto no pasa por la llamada virtual de limpieza. Script de guardas (`startup/guard-startup-failures.py`)
- Las dos cargas de las 21:00 y 21:01 no registraron la activación del guard de liberación de navmesh. Los dos procesos terminaron en la ruta de `f_453700` antes descrita. Después del segundo cierre, ADB encontró el lanzador en primer plano y ningún PID de `local.fnv.runtime`. Log de ambos cierres (`pixel-bench/navmesh-release-play-20261213-210051-retry-logcat.log`)

El 10 de diciembre hubo un `SIGBUS` por acceso atómico desalineado en `shim_InterlockedIncrement` con dirección invitada `0xC7FC45AB`. La traza de las 18:19 pertenece a un APK anterior. En la build con el primer guard, Build ID `51d462fab58b106faa7c705822a5263bbff6b9c2`, aparecieron:

| Hora local | Falla |
| --- | --- |
| 18:27:21 | `f_68F200` desde `f_6D9480` intentó leer `0x736` con base `0x730`. |
| 18:55:45 | `f_A9B570` leyó un campo `+0x8` con base nula. Su cadena incluye `f_B65E80`, `f_B66520` y `f_B6C0D0`. |
| 18:56:44 | `f_A01160` desreferenció cero al comparar dos valores. Su cadena incluye `f_EC716D`, `f_A0CB90` y `f_A00F30`. |
| 19:01:54 | `f_68F320` desde `f_69AD00` y `f_6D9480` leyó `0x39` con base `0x31`. |

Traza SIGBUS (`scene-fix-postload-crash.log`) · Crashes de Android (`pixel-recent-crashes.log`) · Log interno de la última ejecución (`pixel-latest-runtime.log`). Las rutas de `f_A9B570` y `f_A01160` siguen abiertas. Comparar por traza y compilación antes de asociarlas a navmesh, a `f_94AE40` o a ThinLTO.

### Rastreo del origen en navmesh

- Los valores `0x006D006C` y `0x006F006E` caen en `.text` x86. Leer 32 bits en esas direcciones más `0x54` da respectivamente `0x000000A3` y `0x8BFFD49D`. El runtime llegó a interpretar bytes de código como datos. Que cada valor proceda de dos índices de 16 bits consecutivos sigue siendo una hipótesis.
- En exe_15.c (`gen/exe_15.c`), `f_6D9480` lee un índice de 16 bits de la entrada que obtiene con `f_5EEDA0`. `f_877A30` y `f_559450` obtienen el objeto de origen, y `f_68EFB0` lee su campo `+0x104`. `f_69A660` reúne referencia e índice en seis bytes significativos. `f_6DBA30` usa `f_69A690` para copiar esos seis bytes a un arreglo con paso de ocho. Luego `f_6D9480` consume el primer campo para `f_69AD00`; más adelante obtiene otra referencia con `f_5582F0` para `f_68F200`.
- Direcciones invitadas verificadas: las llamadas a `f_68EFB0`, `f_69A660` y `f_6DBA30` están en `0x6D95E1`, `0x6D95ED` y `0x6D95F6`. **`0x6D9659` lee la referencia y `0x6D965B` llama a `f_69AD00`.** En la otra ruta, **`0x6CD98F` llama a `f_6DBA30` y `0x6CD994` es su retorno**.
- En una sesión histórica, LLDB vio tres inserciones en las que coincidió la referencia original con la almacenada. No se reprodujeron los dos valores sospechosos. [navmesh_debug.py](navmesh_debug.py) y navmesh_debug_attach.lldb son prototipos. Su correlación por pila puede mezclar iteraciones, y los offsets ARM64 `0x34C3384`, `0x34C342C` y `0x34C3614` corresponden solo a la build de entonces. El servidor, el reenvío y `save/noprof.txt` se retiraron al cerrar esa sesión.
- Para retomar, confirmar el Build ID y recalcular offsets. Correlacionar por hilo, instancia/generación del arreglo, índice, dirección de entrada y bytes capturados tras `f_6DBA30` y antes de consumir. Registrar `objeto + 0x104` al salir de `f_68EFB0`. Si ese campo ya está mal, rastrear sus escrituras y la vida del objeto. Si la copia cambia después de insertarse, colocar un watchpoint sobre la dirección concreta. Si sigue intacta, perseguir por separado `f_5582F0`. Usar el retorno invitado para separar ambas llamadas a `f_6DBA30`.

### Hipótesis de los tres índices

**Comprobado en los registros.** En los cierres de las 20:33 (`pixel-bench/scene-transform-crash-20261213-205508-logcat.log#L151`) y 20:54 (`pixel-bench/scene-transform-crash-20261213-205508-logcat.log#L206`) se repiten `x12=0x8B502468` y `x24=0xDC0` con dos Build ID distintos. En la segunda ejecución el mensaje del guard (`pixel-bench/scene-transform-crash-20261213-205508-runtime.log#L1435`) confirma el vecino `0xDC0`. El log no conserva los seis bytes del candidato de esa iteración.

**Reconstrucción posible.** Los tres índices de 16 bits `200, 209, 220` se representan en orden little-endian como `C8 00 D1 00 DC 00`. Si esos bytes ocuparan una entrada de referencia e índice, explicarían ambos valores mediante dos operaciones independientes.

| Dato interpretado | Operación comprobada en el código o el binario | Resultado |
| --- | --- | --- |
| Primeros cuatro bytes como puntero | `0x00D100C8` cae en `.text`. La prueba de `+8` en `f_68F320` (`gen/exe_13.c#L83034`) deja pasar `(0x24448948 & 0x10) == 0`. `f_69AD00` (`gen/exe_14.c#L2320`) lee en `0x00D1011C` el valor alineado `0x8B50244C`. | `f_42FDA0` (`gen/exe_00.c#L114058`) le suma `0x1C` y obtiene **`0x8B502468`**, el subobjeto del cierre. |
| Últimos dos bytes como índice | `f_5582F0` (`gen/exe_07.c#L19460`) y `f_558DD0` (`gen/exe_07.c#L20522`) calculan `base + índice × 16`. Si el puntero al arreglo en `objeto+0x3C` vale cero, el cálculo es `0 + 220 × 16`. | **`0xDC0`**, el vecino descartado. El valor previo `0x730` también encaja con base cero e índice 115. |

En el ejecutable desempaquetado (`FalloutNV.exe.unpacked.exe`), al buscar `0x8B50244C` en `.text`, restar `0x54` a cada dirección y aplicar el filtro del bit `0x10` en `+8`, quedan 70 candidatos. Solo `0x00D100C8` tiene ambas mitades por debajo de 2048. El umbral de 2048 es solo un criterio exploratorio. Otra coincidencia comprobable es la entrada `0x0051004F` (`pixel-bench/scene-transform-crash-20261213-205508-runtime.log#L1226`). Leer `+0x54` en el ejecutable devuelve exactamente `0x6A00549F`, el valor rechazado en esa sesión.

**Contraste con los datos de Steam.** Se revisaron los archivos `.esm` locales en `C:\Program Files (x86)\Steam\steamapps\common\Fallout New Vegas\Data`. Se recorrieron 6 139 mallas y 149 265 listas de la cuadrícula `NVGD`. Para reproducirlo, leer el divisor `n` al inicio de `NVGD` y, desde el byte 36, procesar `n × n` listas con longitud de 16 bits seguida de índices de 16 bits. Comprobar que la última lista termina al final del subregistro y buscar la secuencia dentro de cada lista. [Formato NAVM de FNV](https://tes5edit.github.io/fopdoc/FalloutNV/Records/NAVM.html)

Los tres resultados están en `FalloutNV.esm`, SHA-256 `50991d36804b7d1e70df1afd7471b72f0e29d1b456ee2516a9717c002564e7c1`. Las posiciones empiezan en cero.

| FormID de NAVM | FormID de CELL | Coordenadas de la celda | Lista NVGD | Posición inicial de `200, 209, 220` |
| --- | --- | --- | --- | --- |
| `0x0010878C` | `0x000DDD72` | `(9, 29)` | 22 | 11 |
| `0x0016B859` | `0x000E1A46` | `(-9, -21)` | 37 | 12 |
| `0x00164EA1` | `0x000E194B` | `(-6, -21)` | 20 | 9 |

**Límite de la evidencia.** Estas coincidencias no identifican la celda cargada ni prueban que se haya copiado una lista `NVGD` sobre la entrada. La base cero y el candidato `0x00D100C8` se dedujeron del cálculo. Falta observarlos juntos en una iteración.

**Próxima prueba.** Capturar el FormID, la dirección y los límites de los arreglos de índices y candidatos, además de la referencia en `+0x104`. Comparar los seis bytes al salir de `f_6DBA30` (`gen/exe_15.c#L29923`) y al consumir la entrada (`gen/exe_15.c#L26724`). Si el valor ya viene mal, seguir el objeto de origen. Si cambia al crecer o liberar el arreglo, rastrear la reasignación y la primera escritura que lo modifica. Antes de adquirir una referencia, rechazar en esta ruta los candidatos que apuntan a la sección de código del ejecutable. Antes de calcular el vecino, comprobar la base y el índice contra el tamaño real del arreglo. Una base nula con índice 4096 produce `0x10000` y pasa el filtro bajo actual. Medir también rutas de NPC y transiciones de celda para detectar descartes indebidos.

## Comprobaciones adicionales del runtime

- **Liberaciones de memoria.** El contador `free of address outside the guest allocator` llegó al menos a 524 288 en las trazas de navmesh (`pixel-bench/scene-transform-crash-20261213-205508-runtime.log#L808`), escena (`pixel-bench/scene-refs-live-20261213-212044-2.log#L757`) y COM (`pixel-bench/com-surface-play-20261213-213122-2.log#L48663`). `gfree` (`../Skyrim_Android/runtime/heap.c#L115`) agrupa direcciones fuera de rango y desalineadas, registra potencias de dos y vuelve sin liberar. Las tres muestras de ese umbral caen en el rango de `VirtualAlloc` (`../Skyrim_Android/runtime/rt.h#L17`). El contador no indica cuántos bloques distintos hay ni cuántos bytes se perdieron. Registrar por muestreo la API, el retorno invitado y el asignador original antes de cambiar la liberación. Liberar toda una región por una dirección interior podría invalidar otros objetos vivos.
- **Concurrencia.** La última traza (`pixel-bench/com-surface-play-20261213-213122-2.log#L11`) usó los núcleos 6 y 7. Comparar varias cargas alternadas del mismo guardado y recorrido, con la configuración habitual y con `save/singlecore.txt` (`../Skyrim_Android/runtime/kernel32.c#L251`). Este ajuste cambia la afinidad. `guest_cpus()` (`../Skyrim_Android/runtime/kernel32.c#L446`) sigue anunciando hasta cuatro procesadores y puede haber varios hilos. Comparar fallos por intento, primer evento anómalo y cuadros posteriores. Una diferencia orientaría la búsqueda de problemas de sincronización, sin demostrar por sí sola una carrera. Restaurar la configuración inicial tras la prueba.

## Operación y evidencias

- Workspace: `<workspace>`. ADB: `C:\platform-tools\adb.exe`. Serial observado: `<ANDROID_SERIAL>`. Volver a comprobar conectividad, paquete, APK y Build ID antes de una prueba.
- Desde el workspace, aplicar las guardas y reconstruir `main` con las opciones explícitas de la base. Si se usa build-runtime.ps1 (`build-runtime.ps1#L5`), pasar `-Optimization O2`. El valor predeterminado es `O0` y la configuración del script (`build-runtime.ps1#L53`) hereda `LB_THINLTO` de la caché si ya existe.

    ```powershell
    python -B new-vegas-local/startup/guard-startup-failures.py new-vegas-local/FalloutNV.exe.unpacked.exe new-vegas-local/gen
    $cmake = (Select-String '^CMAKE_COMMAND:INTERNAL=' new-vegas-local/build-android/CMakeCache.txt).Line.Split('=')[1]
    & $cmake -S Skyrim_Android/android/app/jni -B new-vegas-local/build-android -DLB_THINLTO=OFF -DLB_GEN_OPT=-O2
    & $cmake --build new-vegas-local/build-android --target main --parallel 6
    ```

- Para comparar un cambio solo de `libmain.so`, el procedimiento usado fue reemplazar esa entrada en una copia del APK base, retirar firmas anteriores, realinear y firmar con el mismo almacén local. Verificar el certificado, el contenido y el SHA-256 instalado con `pm path` y `sha256sum`. La actualización se hace con `adb install -r`, conservando el APK anterior y verificando los guardados. El [empaquetador público](../../startup/package.ps1) usa su propio directorio de trabajo; no apunta automáticamente a esta build local.
- Capturar primero `adb logcat -b crash -d`, `adb shell dumpsys activity exit-info local.fnv.runtime` y, con `run-as local.fnv.runtime`, `files/game/port/log.txt` y `log.previous.txt`. Los logs internos pueden rotar cuando se vuelve a abrir el juego. Restar la base de memoria invitada al fallo del host y simbolizar usando la biblioteca del APK que produjo la traza.
- [measure.py](pixel-bench/measure.py) lee tiempos de presentación de SurfaceFlinger, CPU del proceso y temperatura HAL. En `cpu_core_pct`, 100 % equivale a un núcleo usado continuamente. Para repetir la prueba en la partida ya cargada, usar `python -B new-vegas-local/pixel-bench/measure.py bench --label <nombre> --seconds 180 --thermal-every 30`. Verificar con capturas que ambas muestras son del mismo guardado y cámara, y anotar USB/carga y temperatura inicial. El sensor `VIRTUAL-SKIN` estima la temperatura superficial.


### 17 dic 2026 · Cierre durante la actualización de la interfaz
Android registró SIGSEGV a las 13:19:11 en local.fnv.runtime (PID 19319, hilo 19347). Ambas instalaciones del Pixel comparten libmain.so SHA-256 170994cdc8875298c975aabc55082c85989622d3352a56c7dc695e567a10422f. Registro preservado (`alpha-backup/dec17-1319/log.txt#L3972`) y salidas Android (`alpha-backup/dec17-1319/local.fnv.runtime.txt`).

f_712450 (probable RecursiveFade según el decomp) llama a f_A59D30 para buscar la propiedad 3. En A59D5C EDI 71d3c0f0, tabla EAX 73e0fd00, destino EDX 0 en +0x8c. rt_call intenta inspeccionar arg0 fffffffe y el volcado falla en base de memoria invitada + 4 GiB. Revisar los límites del diagnóstico en dispatch.c y validar el destino antes de invocar. Investigar la vida de la propiedad. No se ha demostrado liberación prematura ni se ha identificado el elemento concreto de la interfaz. Pendiente de corrección y prueba.

**Alpha 0.1.0-alpha.4 instalada en dev.ace707.fnv.** Se omiten las propiedades con destino de llamada nulo o desconocido en f_A59D30 y se continúa en L_A59D6C. Buscar FNVProperty en port/log.txt. El diagnóstico de rt_call copia 20 bytes de pila mediante pipe con control de límites, sin seguir arg0. Prueba ARM64 aislada tests/property-check.py superada en Pixel 7 y 11 archivos de guardado idénticos. Falta validar los menús jugando y averiguar el origen de la propiedad dañada. La APK de desarrollo sigue en alpha.3.

### CPU en caliente, Alpha.4
[Mediciones, rutas verificadas con el decomp y protocolo de pruebas](diagnostics/CPU_30FPS_PIXEL7.md). Pendiente medir las cachés VS y sampler aisladas antes de agrupar constantes de luces.

### Modo D, 17 de diciembre, 19:47:19 · Búsqueda de rutas con jugador inmóvil

Traza (`pixel-bench/modeD-194719.log`). Hilo 31138, slot 1. La cola B02460 ejecuta PathingTaskData::Process (`../fnv_decomp/src/fallout_shared/pathfinding/pathmanager.cpp#L102`) → Pathing::BuildPath → PathBuilder::BuildTeleportDoorPath → búsqueda A* → GetNodeConnections (`../fnv_decomp/src/fallout_shared/pathfinding/teleportdoorsearch.cpp#L54`). Se omiten puertas deshabilitadas pero el C generado pasa el resultado de 568E50 (TESObjectREFR::GetTeleport según los símbolos) como ECX sin validarlo a 43A320 (`../fnv_decomp/src/fallout_shared/teleportdata.cpp#L26`). El motor A–D muestra BL en 0x3543c84 y LDR en 0x23d0f48 con X16 igual a la base y W15 cero. Falta el objeto de datos de teletransporte al leer su primer campo. La comprobación posterior de puerta enlazada no protege este acceso.

Compatible con ruta de un actor autónomo, sin identificación del solicitante. No demuestra que un NPC atravesara físicamente una puerta. Pendiente registrar petición, actor si existe, índice y FormID de puerta, celda, hilo y resultado de cada consulta. Omitir solo el candidato inválido por la rama de puerta deshabilitada, sin saltar limpiezas, y revisar también la ruta de celda 43A2B0. Distinguir datos ausentes de forma persistente frente a cambios durante la búsqueda. Sin parche aplicado.

### Experimental A–E cpu3 · Navegación

APK local `fallout-new-vegas-android-port/.work/new-vegas-cpu-abcde.apk`, paquete `local.fnv.runtime`, versión `0.1.0-alpha.4-cpu3`. SHA256 d11b298c11d04ab3858cb7594e62698d207367773dea1a42bc99cd58bc9e8c33. Compilación y firma v3 verificadas. La biblioteca normal de Alpha.4 recuperó su hash original después de retirar la instrumentación del directorio de compilación.

En los cinco modos, GetNodeConnections comprueba el elemento, la puerta y los 11 resultados de GetTeleport antes de usarlos. Rechaza valores bajos, desalineados o cercanos al desbordamiento. Ocho comprobaciones continúan en 6F3773 y cinco pasan primero por 6F3AD8 para destruir DoorAccessData. Esto evita la lectura nula observada. No valida toda dirección alineada ni explica por qué faltó el dato. Puede cambiar la ruta elegida si se descarta una puerta.

Cada 300 fotogramas, `port/cache-experiment.log` incluye paths, paths_s, path_cpu_ms, path_peak_ms, astar, astar_cpu_ms, tasks, task_cpu_ms, scans, doors, teleport_checks y door_skips. Los tiempos son de CPU por hilo, inclusivos y solapados. A* cubre la búsqueda de puertas. Los detalles FNVNav en el registro se limitan a los primeros ocho descartes y después a potencias de dos. actor_hint, src_hint y dst_hint son indicios inferidos del decomp. Comparar puerta, sitio, petición y celdas entre descartes antes de atribuirlos a un NPC.

Prueba local de las ramas generadas con avisos y limpieza simulados, 65/65 casos correctos. Pendiente comprobar en partida real en modo D con la cámara fija y después comparar E.
Corrección de ubicación confirmada por el equipo. Las dos últimas capturas de modo D y el cierre de las 19:47:19 corresponden a Camp McCarran. La cpu3 ya está instalada y pasó las pruebas aisladas en el Pixel. Ver [mediciones](diagnostics/CPU_30FPS_PIXEL7.md).

## CPU26 y CPU27 · Fases 0 a 2 tras CPU25

En el Pixel queda CPU26 con 10 guardados verificados. No se inició la prueba en juego. Para retomar, usar W con «Comparar W automáticamente» en Camp McCarran a 720p, sin cambiar la cámara ni la refrigeración durante unos 20 minutos. Guardar las mediciones por sesión antes de cambiar de APK.

Los cierres previos con máscara 87 apuntan a la consulta de una malla 0x2d y una llamada virtual a cero durante una patrulla. CPU26 filtra esos patrones. Queda por comprobar la estabilidad real y averiguar el origen de las referencias.

- [Protocolo, pruebas ARM64 y compilación](../../tools/phases012.md)
- [Pilas de CPU25 identificadas con el decomp](phases012/diagnosis.md)
- Mediciones históricas de CPU25 (`phases012/comparison.csv`)

CPU27 de entrenamiento se compiló aparte, sin instalarla. No usar las mediciones sintéticas ni el rendimiento de la APK instrumentada como referencia de ganancia.

## CPU27 optimizada · Tres cierres en McCarran, 22 de diciembre

Las tres sesiones registran W con máscara 0 (A). [Pilas completas](phases012/cpu27/mccarran-crashes/confirmed/diagnosis.md).

- 03:02:34. FastTravel abre LoadingMenu y actualiza modelos. f_A59C60 usa ECX 0101DCE4. EAX 004968E0 corresponde a código recompilado, pero se utiliza como tabla virtual. El destino leído en +A4 es 8BFC4D89, sin función válida. Retorno A59C76.
- 03:03:37 y 03:04:58. ClearAllCells libera celdas exteriores, ClearPortalGraph destruye BSPortalGraph, ReleaseElements y f_8228F0 llaman al destructor NiPointer f_45CEC0. NiRefObject::DecRefCount recibe ECX 86 y 02. InterlockedDecrement intenta restar en 8A y 06 y recibe SIGBUS. Esta ruta descarga el exterior anterior, sin identificar por sí sola una celda culpable.
- Prioridad de investigación. Registrar base, índice, tamaño y capacidad de los arreglos al destruir el grafo y comprobar la validez del elemento antes de la liberación. Revisar aparte el origen del modelo de interfaz. No se ha establecido si hay una escritura previa común o si influye PGO.
- En fuentes se corrigió la ubicación del volcado de contexto en el manejador Android y se añadió el cálculo de la dirección invitada para SIGBUS. Pendiente recompilar y comprobar en dispositivo. Sin parches de ejecución ni cambios en la APK instalada.

## CPU28 A/B · Pixel 7

Instalada la versión 0.1.0-alpha.4-cpu28-ab. Los diez archivos .fos coinciden antes y después. El registro del arranque inicial confirmó FNV28 variant=A-noPGO. [Protocolo y diagnósticos](../../tools/cpu28.md).

A usa libcontrol28.so sin PGO y B libmain.so con PGO de la ventana 30 de CPU27. Ambas usan W 0, guardas acotadas al grafo de portales y modelos de la pantalla de carga. Pruebas aisladas ARM64 y verificación del paquete superadas. Pendiente comparar las dos rutas en partida real y comprobar si aparecen rechazos aun cuando no haya cierre.

## Fase 3.1 · Clasificación de funciones ARM64

[Informe](fase31/FASE_3_1.md) · [Explorador](fase31/index.html) · [Top 100](fase31/top100.csv) · [Inventario](fase31/activas.csv)

CPU27, sesión 1797928568. Las 6.788 entradas activas tienen símbolo en el control CPU28. Se comprobaron 6.737 anclas del decomp. Entre las 100 candidatas hay 5 pilotos, 32 sustituciones completas adicionales, 51 posibles integraciones en llamadas directas y 12 rutas de riesgo alto que requieren investigación. El perfil contiene pausas y cubre 13 de 64 módulos. Para regenerar, ejecutar python -X utf8 -B tools/rank31.py desde el port.

Siguiente medición propuesta: coste propio y distribución de iteraciones de MemoryPool::GetFreePageIndex (00AA6DB0) dentro de Allocate. Su bucle tiene un contador de 7.087.631.686, que no equivale a llamadas ni ahorro. Ningún cambio de APK en la fase 3.1.

## Fase 3.2 · CPU29 A–E
Instalada en Pixel 7 como local.fnv.runtime 0.1.0-alpha.4-cpu29-ae. Firma v3, alineación 16 KiB y SHA256 instalado 4D2F5327D68BDA5A397BC5A72F6D11BDA2F17FFB0A5C0A6C48A188E6155CF59C verificados. Los 10 .fos coinciden (fase31/pre29.txt y post29.txt).
A control CPU28 sin PGO con contadores, B vectores, C unión de esferas, D búsqueda NEON, E recorrido de hijos. Acumulativos y manuales. Pruebas aisladas aprobadas, falta Camp McCarran. Consultar ../fallout-new-vegas-android-port/tools/cpu29.md y usar tools/report29.py con port/cpu29.tsv. Verificar mismatch y off antes de valorar rendimiento.

## Actualización posterior · CPU26 y CPU29 con controles ocultables

Las huellas anteriores corresponden a compilaciones históricas. Consultar [paquetes y huellas actualizadas](../../PROJECT_STATUS.md). CPU26 independiente usa local.fnv.cpu26 con W0 seleccionado en la última comprobación. CPU29 conserva local.fnv.runtime. Ambas permiten ocultar y restaurar el mando. Siguiente paso propuesto en el [protocolo de McCarran](../BENCHMARK_PROTOCOL.md). No hay comparación completa de CPU29 A–E.

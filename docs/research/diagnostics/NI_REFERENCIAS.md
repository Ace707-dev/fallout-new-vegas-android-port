# NiPointer y NiRefObject en el Pixel 7

## APK de diagnóstico del 15 de diciembre

NI Trace A/B O2 (`../new-vegas-ni-trace-AB-O2.apk`), SHA-256 `9e8fd308f11409b0fca6cf56c724c854ff2082eb9910daaab7e8b501531f2105`. Firma y alineación verificadas. Pendiente de instalación. Para reproducir, ejecutar `python -B fallout-new-vegas-android-port/tools/trace-ni.py new-vegas-local/gen` después de los guardas y las optimizaciones, antes de Ninja. Usar --remove antes de regenerar. Se comprobó la restauración por hash de los tres archivos C.

[Prueba de los registros](../recompiler-audit/ni-trace-check.py) pasada en el Pixel. Se verificaron 100.000 pares sin alertas y las señales de los controles adversos. El APK conserva el orden de asignación. La retención temporal se probó solo en la simulación.

Buscar `ni-ref` en el log. Underflow señala un decremento desde cero. Cascade indica que el destino llegó a cero en el mismo hilo durante la liberación del objeto anterior. Address-return relaciona una transición a cero con otra a uno en la misma dirección, incluso entre hilos. Puede ser reutilización normal. Tile y bad-write describen la última observación y las asignaciones por 66B0D0 en ranuras vigiladas. Los historiales por hilo tienen 256 ranuras y 64 transiciones a cero. La tabla compartida tiene 4096 posiciones. Hay colisiones, límites de registro y rutas inline sin cobertura. Un cero no confirma que se liberara la memoria. Falta medir el coste en partida.

## Qué hace el ejecutable

El NiPointer del decomp (`../../fnv_decomp/include/NiPointer.h`) ocupa cuatro bytes en el invitado x86. En la asignación desde un puntero, f_66B0D0 compara el valor actual con el nuevo. Si difieren, suelta el anterior, escribe el nuevo y retiene el contenido de la ranura si es distinto de cero. Los accesos a la ranura son separados. El orden coincide con el decomp.

En NiRefObject (`../../fnv_decomp/include/NiRefObject_inline.h`) el contador empieza a cero. La tabla virtual ocupa +0 y el contador de 32 bits está en +4. Se verificaron los destinos de importación en FalloutNV.exe.unpacked.exe.

| Operación | Funciones generadas | Resultado |
|---|---|---|
| Retener | 40F6E0 → 40B460 | FDF1C0, InterlockedIncrement |
| Soltar | 401970 → 4019A0 | FDF1C4, InterlockedDecrement |
| Resultado cero | 401970 → virtual +4 | DeleteThis, cuya implementación base (`../../fnv_decomp/src/gamebryo2.2/corelibs/nimain/nirefobject.cpp`) es CFCC20 |

El nombre reconstruido de 4019A0 resulta engañoso. La importación y el cuerpo confirman el decremento. kernel32.c (`../../Skyrim_Android/runtime/kernel32.c`) utiliza operaciones atómicas secuencialmente consistentes. Un contador atómico no garantiza que el objeto siga vivo entre la lectura de la ranura y el incremento. El código generado contiene 1.556 llamadas directas a 66B0D0 contando las apariciones en exe_??.c. Esto incluye posibles bloques duplicados y excluye operaciones inline. No mide frecuencia en partida.

## Prueba aislada

Desde la raíz ejecutar `python -B new-vegas-local/recompiler-audit/ni-check.py <ruta-a-clang.exe-del-NDK>`. El [script](../recompiler-audit/ni-check.py) extrae siete funciones del C generado con el parche tile y los dos shims reales de kernel32.c. Ejecutar ni-check en Android ARM64. En el Pixel 7 terminó con código cero. No se instaló otro APK.

| Caso | Resultado observado |
|---|---|
| Autoasignación, sustitución, limpiar dos veces | Contadores esperados, sin segunda liberación |
| 100.000 pares en un hilo, contador inicial 1 | Termina en 1 y sin destrucción |
| DeleteModel sin padre, una o dos referencias iniciales | Una retención, dos liberaciones. Solo destruye en el primer caso, con la ranura ya limpia |
| DeleteModel con modelo 2 | El parche sale antes de SeverExtraData y de los cambios de contador |
| Decremento deliberado desde cero | Pasa a 0xFFFFFFFF sin llamar a DeleteThis |
| A posee la última referencia a B y se sustituye A por B | El destructor simulado de A suelta B. Se observa un incremento posterior a su destrucción lógica |
| Misma cascada con una referencia temporal a B | B conserva una referencia y no se observa retención tardía |

Se simularon el despacho indirecto, SeverExtraData y el destructor final. La memoria se mantuvo reservada para distinguir destrucción lógica de reutilización real. Los dos controles adversos fueron provocados. No prueban una carrera, una liberación prematura real ni una diferencia con Windows.

## Relación con los cierres

En 54 incidentes anteriores (`crashes.json`), seis incluyen en la pila alguna de las seis funciones de la tabla o 66B0D0. Dos pasan por 40F6E0, dos por 401970, uno por 4019A0 y uno por CFCC20 durante un fallo COM. Ninguna pila etiquetada incluye 66B0D0. La presencia de un marco no establece causalidad. El cierre posterior de interfaz (`../apk-build/fnv-session.63LmsP/game.log`) se analiza aparte.

En A08A20 el acceso fallido al padre sucede antes de retener temporalmente el nodo en A08AA8 y de ambas asignaciones a cero en A08ACF y A08AD9. Incluso invertir la asignación general dejaría ese acceso expuesto. El valor 2 se observó como dirección de modelo, no como contador leído en objeto+4.

## Próxima captura

1. Usar las líneas tile-model del APK instalado para elegir propietario, tabla virtual y momento de la primera observación inválida. La tabla local por hilo no registra cada escritura.
2. En la clase identificada, comparar el campo antes y después de la llamada virtual en A04705. Rastrear escrituras directas y asignaciones por referencia a la ranura concreta. Registrar el valor anterior y nuevo, hilo, llamador y generación de la asignación del propietario.
3. En la misma captura correlacionar la transición de contador a cero, la destrucción y la reutilización. Registrar el resultado devuelto por la operación atómica, sin releer un objeto que pueda haberse destruido. Incluir los incrementos inline, como A08ABB.
4. Solo si se observa una cascada real, retener temporalmente en el llamador afectado mientras el propietario original sigue vivo. Si la dirección cambia de dueño antes del acceso, corregir el usuario de la referencia caducada. Evitar cambios globales de orden, saturar contadores u omitir todas las liberaciones.

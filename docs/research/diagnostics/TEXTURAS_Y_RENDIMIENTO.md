# Texturas y rendimiento con fnv_decomp · 15 de diciembre de 2026

## APK experimental math A/B

SHA-256 `74843365F7AA5CD4D88472563918A579EB20C7392EC2D99C3A6391C0B5339D95`. Firma coincidente con node-history, alineación verificada y libmain.so idéntica a la compilada. No instalado.

Con el proceso del juego cerrado, usar `adb shell setprop debug.fnv.math 0` para A o `adb shell setprop debug.fnv.math 1` para B y abrir el juego. El valor se lee una vez por proceso. Sin valor se selecciona A. Verificar en game.log la línea nv-math start. Restaurar 0 al terminar.

En el Pixel, compare.c (`../recompiler-audit/compare.c`) verificó el selector y 100.000 casos por función en cada modo, con la misma semilla. Comprobó bytes de salida, ocho registros y posición x87. Los estados internos de la pila x87, las escrituras temporales y la integración en partida siguen pendientes. A mantiene el cálculo generado. B sustituye 4B4500, 43F8D0 y 62C250 y conserva la ruta original con DF activo.

Ambos modos registran llamadas por hilo y duración del intervalo cada 65.536 entradas si han pasado al menos cinco segundos. En B la composición integra los productos internos, por lo que vec y mat pueden disminuir sin reducir el trabajo de la escena. Dividir cada contador por ms/1000. Los contadores miden llamadas, no tiempo de CPU.

nv-node conserva hasta cuatro eventos por grupo de direcciones y vuelca los primeros ocho incidentes de valor bajo o discrepancia. Ordenar por seq y comparar epoch, que indica la inserción observada en el gestor. Puede haber colisiones y reutilizaciones fuera del gestor. Es diagnóstico, no una corrección confirmada.

Para la comparación cargar el mismo guardado de The Strip, fijar cámara, brillo y refrigeración y comenzar a temperatura similar. Medir 15 minutos por modo y repetir en orden inverso. Comparar CPU por cuadro, FPS, p95 del tiempo de cuadro, frecuencia y temperatura durante los últimos diez minutos. Registrar cierres y probar transiciones de celda por separado.

Los cambios locales se aplican sobre gen con [apply_experiment.py](../recompiler-audit/apply_experiment.py) pasando new-vegas-local/gen desde la raíz tras los guardas y optimize-hot. Compilar main con Ninja antes de empaquetar (`../recompiler-audit/package-math.ps1`). Para repetir la validación ejecutar compare.ps1 (`../recompiler-audit/compare.ps1`) desde la raíz y ejecutar compare en Android con el valor esperado 0 o 1 como argumento.

## Medición en Pixel 7 de 4B4500

| Núcleo | Generada con 416870 | Nativa | Reducción del tiempo |
|---|---:|---:|---:|
| 4 | 60,256 ns | 7,6095 ns | 87,37 % |
| 6 | 51,184 ns | 5,784 ns | 88,70 % |

Mediana de 20 lotes de un millón de llamadas por variante y núcleo, tras calentamiento, alternando el orden. CLOCK_MONOTONIC, NDK 27.1, O2, sin contracción de operaciones flotantes. Incluye la preparación común. Afinidad solo del proceso de prueba. Datos en núcleo 4 (`../recompiler-audit/pixel4.txt`) y núcleo 6 (`../recompiler-audit/pixel6.txt`). Desde la raíz ejecutar `./new-vegas-local/recompiler-audit/build-matrix.ps1`. Copiar matrix-bench a /data/local/tmp con adb push, asignar permiso 700 y ejecutar pasando 4 o 6 como argumento.

Prototipo (`../recompiler-audit/matrix.c`) y código generado compilados en unidades separadas. La misma secuencia de 100.000 casos finitos pasó en ambos núcleos, con salida independiente o solapada con matriz o vector. Comparados los 12 bytes de salida, los ocho registros generales y la posición de la pila x87. Quedan por validar valores especiales, efectos sobre posiciones internas x87 y memoria temporal de pila. Los datos de tiempo reutilizan 512 entradas y salida independiente. No se ha integrado en el APK.

Si los porcentajes de 4B4500 se mantienen y el ahorro relativo se traslada al juego, 1,22–1,30 % multiplicado por 87,37–88,70 % equivale al 1,07–1,15 % del tiempo activo muestreado del hilo. Excluye el posible ahorro adicional en 416870 porque recibe llamadas de otras funciones. Para comprobarlo registrar llamadas por cuadro y comparar tiempos de CPU y percentiles de cuadro en el juego.

## Qué ocurrió antes del cierre

En `apk-build/fnv-session.Yo32jV/game.log`, líneas 17834–17837, el préstamo detectó tres veces el nodo `64a97df8` con valor `00000001` en el gestor `60002ac0`. Después falló `f_B6DD00+0xc8`. Los registros coinciden con la lista de disponibles en `60002b38`, el mismo nodo y el acceso a `1 + 0x10 = 0x11`. El valor ya era inválido al buscar una textura. Saltar el nodo permite que vuelva a aparecer en la siguiente visita.

Contrasté el decomp 091be58e con `gen/exe_40.c`. Para las texturas ordinarias, la secuencia es la siguiente.

1. `B6D5E0` busca una entrada compatible en disponibles (+0x78), la reutiliza o crea una y la pone en uso (+0x84). Véase BSTextureManager (`../../fnv_decomp/src/bsshader/bstexturemanager_o2_variant.cpp`).
2. `B6DA10` busca en uso y pasa la dirección de una variable de pila (ESP+0x34) a `B58570`. Este obtiene otro nodo mediante `43A010`, copia el contenido de la variable en nodo+8 y lo enlaza en disponibles. Luego `E7D7F0` retira el nodo anterior. Véase devolución (`../../fnv_decomp/src/fallout_shared/tes_o2_variant.cpp`).
3. `B6DD00` consulta la marca de uso en entrada+0x10 y las banderas para decidir qué conservar o liberar. Esa marca y el puntero en nodo+8 pertenecen a objetos distintos. Que la marca valga 1 no explica por sí solo el puntero observado.

## Prueba local y siguiente captura

[texture_nodes.py](../recompiler-audit/texture_nodes.py) extrae las funciones generadas 43A010, B58570 y B602D0, las compila con Clang del NDK 27.1 a ARM64 y las ejecuta en Unicorn. Desde la raíz, definir LLVM con el directorio bin del NDK y ejecutar `python -B new-vegas-local/recompiler-audit/texture_nodes.py`.

Pasaron 1.000 ciclos con dos nodos inicialmente contaminados con 1, 2.000 inserciones y 2.000 retiros de cabeza. Se comprobaron enlaces, contadores, valores y reciclaje. Al entregar 1 deliberadamente como dato de entrada, la inserción lo copió. Esto verifica el control de la prueba. La devolución normal busca una entrada válida antes de insertar. Falta determinar dónde apareció el 1 real. La prueba simula los bloqueos, usa un almacén preasignado y omite la devolución completa, E7D7F0 y la GPU.

La prioridad es registrar en memoria una secuencia por dirección **y generación**. Capturar el valor seleccionado en B6DC84, el valor que lee B58570, el escrito en nodo+8, la retirada y la siguiente asignación. Incluir gestor, hilo, cuadro y enlaces. Volcar al primer valor bajo en B6D73E, B6DC65 o B6DD12. Una dirección puede reutilizarse y la tabla actual de 4.096 posiciones puede perder eventos. En DUhMD6 no se repitió el fallo.

Si el valor fue correcto al insertar y luego cambia, buscar primero una devolución prematura al almacén compartido 0x11C5F58. Si se observa solapamiento entre hilos, probar por separado la publicación al soltar el bloqueo 0x11C5F80. En pose-table, B602D0 y 40FBA0 usan STR y el modo estricto está desactivado. Esto justifica medir el orden de memoria, sin atribuir todavía el fallo a ARM64 ni a DXVK.

## Rendimiento del hilo principal

Ejecutar `python -B new-vegas-local/diagnostics/profile_decomp.py` desde la raíz. Usa [crash_report.py](../../../tools/crash_report.py) para resolver direcciones. Yo32jV aporta 44 intervalos y 332.459 muestras. DUhMD6 aporta 21 y 141.182. Se ponderan los porcentajes redondeados de cada intervalo por sus muestras, con cero para funciones ausentes de las 30 primeras. Los recorridos y condiciones térmicas no están controlados.

| Función | pose-table | node-history |
|---|---:|---:|
| 43F8D0 matriz × matriz | 1,34 % | 1,25 % |
| 4B4500 matriz × vector | 1,30 % | 1,22 % |
| 62C250 composición de transformaciones | 1,10 % | 0,94 % |
| B64020 procesamiento de comandos | 1,18 % | 1,51 % |
| E71FE0 preparación de geometría | 1,16 % | 1,04 % |
| E6FBB0 transformación del modelo | 1,06 % | 1,02 % |

Las tres rutinas del gestor de texturas no aparecen entre las 30 primeras de ningún intervalo. Su prioridad es la estabilidad. Los contadores COM registraron 946.633.094 llamadas en 35.400 cuadros y 419.230.968 en 18.600, unas 26.741 y 22.539 por cuadro. El volumen merece medir el coste de búsqueda por separado antes de cambiar el manejo de referencias.

### Primer experimento recomendado

El C++ reconstruido (`../../fnv_decomp/src/fallout_shared/globalfunc.cpp`) permite reducir 4B4500 a tres productos escalares. Aparece en 43 de 44 y 19 de 21 intervalos. A diferencia de 43F8D0 y 62C250, queda fuera de la optimización de acceso a MEM de optimize-hot.py. Comparar primero esa optimización aislada y luego una implementación ARM64 que conserve la convención de llamada, el orden de lectura si se solapan entrada y salida, los redondeos y el estado observable del procesador invitado. Contrastar resultados bit a bit con la rutina generada antes de habilitarla.

Incluso reducir a la mitad el coste de las tres operaciones matemáticas ahorraría aproximadamente 1,7–1,9 % del tiempo muestreado del hilo principal si todo lo demás se mantuviera igual. El efecto sobre FPS depende del límite a 30, la GPU y la temperatura. Validar con la misma partida y cámara en The Strip, alternando versiones a temperatura inicial comparable. Medir tiempo de cuadro mediano, percentil 95, cuadros mayores de 33,3 ms y frecuencias tras 15 minutos. Medir los cambios de celda en un recorrido separado.

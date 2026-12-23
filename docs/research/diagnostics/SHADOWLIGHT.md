# ShadowLightShader en Camp McCarran

## Dónde intervenir primero

Extender la inversa sin skin a las cuatro rutas especiales antes de sustituir todo el shader. BSBatchRenderer (`../../fnv_decomp/src/bsshader/bsbatchrenderer.cpp#L1490`) separa estas rutas de PrepareA y PrepareB. El 78 % atribuido a ShadowLight en H era una proporción de los destinos de PrepareB, no de todas las pasadas ni del tiempo de CPU. El [generador de H e I](../../../tools/profile-work.py) intercepta la inversa en B7DB4D y BBF02E. Ninguno de esos sitios cubre las cuatro rutas de esta tabla.

| Pasada según el decomp | Función | Retorno de C4C2D0 | Luz |
|---|---|---|---|
| 252, 253 | B7DDE0 | B7DE82 | B7C7B0 |
| 258 | B7E150 | B7E242 | B7C7B0 |
| 202 | B7DED0 | B7DF75 | B7C850 |
| 209 | B7DFE0 | B7E089 | B7CB00 |

El [análisis reproducible](../recompiler-audit/shadow-profile.py) comprueba en exe_40.c la llamada con argumento skin cero, seguida de B7C750 y la preparación de luz. B7E089 tiene dos copias en el código generado. Contar ejecuciones y no copias estáticas. Mantener validación de entradas y resultados y desactivación independiente por sitio.

| Muestra de 1200 cuadros | Pasadas especiales estimadas/cuadro | CPU total de esas pasadas, ms/cuadro |
|---|---:|---:|
| G inicial 3–6 (`../pixel-bench/camp-G-1797574025-cold.log`) | 973 | 2,168 |
| G caliente 46–49 (`../pixel-bench/camp-G-1797574025-followup.log`) | 1039 | 3,250 |
| H inicial 4–7 (`../pixel-bench/camp-H-1797575473-cold.log`) | 975 | 2,245 |
| H caliente 38–41 (`../pixel-bench/camp-H-1797575473-hot.log`) | 907 | 3,047 |
| H caliente 48–51 (`../pixel-bench/camp-H-1797575473-hot2.log`) | 958 | 3,298 |

Estimación de frecuencia = llamadas Standard × g_setup.cantidad / g_stages / fotogramas. El coste incluye preparación de texturas, matrices, constantes y otros estados. Con los [382 ns de diferencia aislada](PREPAREB.md) por inversa en el núcleo 6, el escenario de cobertura completa equivale a 0,35–0,40 ms de CPU por cuadro antes de validaciones. La frecuencia, los hilos y el coste de instrumentación pueden cambiar el resultado. No extrapolar a FPS.

## Iluminación y constantes

1. **Dirección de luz.** B7C7B0 (`../../fnv_decomp/src/gamebryo2.2/corelibs/niconsolerenderer/nid3dpass.cpp#L2007`) transforma la normal, llama a Normalize con destino distinto y pasa el primer vector a c25. Prueba ARM64 (`../recompiler-audit/shadow-dir-check.c`) con el objeto exe_40.c.o y dobles de D3DX y del dispositivo. 10 000 casos (`../recompiler-audit/shadow-dir-result.txt`) confirmaron que c25.xyz apunta al vector anterior y c25.w coincide con los bits del retorno invitado en la pila. Preservar los 16 bytes enviados, no sustituir w por cero. Antes de omitir la normalización comprobar efectos laterales y frecuencia real con D3DX. No generalizar a B78A90, que sí consume la salida normalizada.
2. **Constantes contiguas.** B7C850 (`../../fnv_decomp/src/staging/blk_00b60000_o2.cpp#L9777`) y B7CB00 (`../../fnv_decomp/src/staging/blk_00b60000_o2.cpp#L10400`) envían c25 y después c25+i para i desde 1. light_calls de G/H solo instrumenta B7C850 y dio cero en los cinco tramos. Separar contadores para las cuatro ramas y medir cuántos registros consecutivos se envían por pasada. Para k escrituras de un registro, agrupar permitiría evitar hasta k−1 llamadas. Exigir mismo dispositivo, rango válido, sin lecturas ni dibujo, callbacks observables o bloques de estado intermedios. Mantener los cambios de color y dimmer y el orden de escrituras globales. No asumir que se gana si la caché VS ya evita envíos individuales.
3. **Coordenadas y dirección por luz.** B78A90 (`../../fnv_decomp/src/bsshader/shadowlightshader.cpp#L12029`) recorre hasta diez luces. Usa TransformCoord para posiciones y TransformNormal más Normalize para direcciones. Probar auxiliares ARM64 pequeños con la misma precisión, divisiones, signo y orden, con la ruta original para casos especiales. Conservar tintes, banderas de agua, siluetas, escala y recuentos. En B7BA70 (`../../fnv_decomp/src/staging/blk_00b60000_o2.cpp#L12828`) el color ambiental depende de material, opacidad y luces activas. No reutilizar resultados por identificador de objeto.
4. **Proyección y constantes c0–c3.** B7C750 (`../../fnv_decomp/src/gamebryo2.2/corelibs/niconsolerenderer/nid3dpass_od_variant_o2_nood_variant.cpp#L811`) llama a SetModelTransform y luego a MatrixMultiplyTranspose con los bloques del renderer +940 y +A00. El primero se modifica al establecer el modelo. Medir repeticiones exactas de ambas matrices antes de implementar una caché local. No deducir que hay acierto por tener la cámara inmóvil. Preservar el cambio de estado y dejar la omisión del envío a la caché VS existente.

## Validación propuesta

Usar I como control. Probar primero solo las cuatro inversas adicionales, registrar llamadas directas, retornos al original, discrepancias y volumen por rama. Después probar B7C7B0 por separado si aparece con frecuencia. Comparar I, variante e I a frecuencia y temperatura equivalentes. Evaluar CPU por cuadro, FPS, peores intervalos, integridad de c0–c3 y c25, luces en movimiento, interiores y exteriores. El ensayo aislado no demuestra ahorro en partida ni paridad visual.

## Modo K propuesto · matriz de proyección y constantes

Último J en caliente (`../pixel-bench/camp-J-1797614848-1797615562.log`), sesión 1797614848, bloques 65–68. 28,00 FPS, CPU 65,486 ms/cuadro. Al final 40,74 °C, límite X1 1826 MHz. La frecuencia instantánea osciló entre 500 y 1826 MHz. G a la misma temperatura y límite dio 27,41 FPS y 64,76 ms de CPU. El límite por sí solo no iguala la frecuencia efectiva.

### Primera sustitución

ShadowLightShader B7DAB0 (`../../fnv_decomp/src/bsshader/shadowlightshader.cpp#L15889`) llama B7C750 en B7DB60 solo sin skin. ADT lo llama en B7DE8E y luego prepara la luz en B7DE9A. B7C750 (`../../fnv_decomp/src/gamebryo2.2/corelibs/niconsolerenderer/nid3dpass_od_variant_o2_nood_variant.cpp`) invoca E6FBB0, que escribe la matriz de modelo en renderer+940. Incluso con cámara fija cambia por objeto. Lee esa matriz y renderer+A00 para MultiplyTranspose (retorno B7C785), y entrega 64 bytes a c0–c3 (B7C7A4). Mantener SetModelTransform y la caché VS existente. No reutilizar solo por cámara ni modificar la DLL globalmente. Lighting30 (`../../fnv_decomp/src/bsshader/lighting30shader.cpp#L5971`) sigue otra ruta.

Prueba aislada (`../recompiler-audit/k-wvp.c`) y resultados (`../recompiler-audit/k-wvp-result.txt`). NDK 27.1 clang ARM64 API 28 -O2 -ffp-contract=off -fno-strict-aliasing -Wl,--gc-sections contra el objeto d3dx9_10.c.o de Alpha. 100 000 pares de matrices finitas por núcleo, buffers separados. Coincidieron 64 bytes, registros generales y posición x87. Medianas de siete series de 300 000 operaciones en ns de CPU por llamada.

| Núcleo | Escalar 81827EF | ARM64 directa | Mediana de diferencias |
|---|---:|---:|---:|
| 6 | 151,91 | 15,93 | 135,72 |
| 4 | 168,59 | 25,36 | 143,16 |

J caliente dio 1 227 570 ADT directas / 1200 cuadros, unas 1023 por cuadro. Con otras ~980 Shadow sin skin serían ~2000 multiplicaciones, unos 0,27 ms CPU/cuadro hipotéticos antes de validaciones. La exportación 81827E4 despacha indirectamente por 837B058. Falta identificar el destino real en partida. En K registrar primero ese destino, comparar en paralelo contra la ejecución real y habilitar solo el destino validado, con retorno al original ante alias, entradas especiales, cambio de destino o diferencias. Conservar orden de operaciones y estado observable. Medir por separado B7DB60 y B7DE8E. Evitar sumar el tiempo de ADT a PrepareB.

### Iluminación que conviene medir en K

- B78A90 (`../../fnv_decomp/src/bsshader/shadowlightshader.cpp#L12031`) transforma posiciones en B78C47. B78EF0 (`../../fnv_decomp/src/bsshader/shadowlightshader.cpp#L769`) usa la misma TransformCoord en B7901E para el ojo si hay constantes activas y el tipo queda fuera de 244–24B hex. Hay dos copias generadas de B7901E. Contar ambas, separar luz y cámara. Conservar división homogénea, escala, radio y w del ojo.
- En B78D11 y B78D20 la dirección normalizada sí alimenta las constantes. En B7C80E y B7C81D ADT entrega a c25 el vector previo según la prueba con dobles. Medir ambos caminos y cotejar los 16 bytes de c25 contra D3DX real antes de tocar Normalize. Conservar colores, atenuación, efectos y actualizaciones globales.
- Muestrear el coste inclusivo de B78A90, B78EF0, B7C750 y las dos llamadas finales a mapas de constantes por separado, descontando coste del reloj. No sumar tiempos anidados. Comparar J/K/J con cámara fija, perfilado equivalente, frecuencia real y carga similares. Validar interiores, luces móviles y cambios de cámara. K aún no se ha integrado.

### K implementado · cpu9

APK experimental New Vegas CPU A-K instalada en Pixel 7 con el mismo certificado que J. SHA256 ed8c94d030f0a60e23b3c545da251b2dff52422133982bec8a3b452b9360dadf. Se comprobaron los 11 archivos de guardado y la biblioteca Alpha sin cambios. Pruebas A–K, 700 000 matrices de rutas anteriores por modo H–K y 100 000 proyecciones contra el objeto D3DX escalar en el Pixel aprobadas. Las discrepancias provocadas en los tests verifican la desactivación. Pendiente prueba de juego.

El modo K conserva J. [Implementación](../../../tools/nv_projection.h). Solo sustituye B7C785 con entrada 81827E4, destino 81827EF y entradas compatibles. Compara los primeros 128 casos válidos y después aproximadamente 1 de 4096, conservando el resultado original en cada verificación. Desactiva la sustitución en caso de discrepancia.

Usar python tools/render-report.py archivo.log --mode K --session NUMERO --first 2 --last 5 ajustando la ventana tras la carga. k_wvp registra directas, retornos, verificaciones, discrepancias y desactivación. k_entry y k_target muestran las últimas direcciones hexadecimales observadas. k_unknown cuenta llamadas sin el destino admitido. Si todas vuelven al original, investigar el destino antes de valorar el rendimiento. No se omite Normalize.

Cada 300 cuadros, k_shadow y k_adt miden B7C750 desde las dos rutas principales. k_lights, k_eye y k_direction miden actualización de luces, cámara y dirección especial. k_vs0, k_vs25, k_map30 y k_map34 miden los envíos y mapas de constantes. k_position, k_normal, k_normalize y k_eye_coord detallan operaciones internas. Cada terna contiene llamadas, muestras y ns de CPU acumulados en la muestra. Muestreo aproximado de 1/512, calibración con k_clock. Estimaciones inclusivas, no sumar tiempos anidados. Comparar con J a temperatura y frecuencia similares considerando el coste adicional de medición.

### Camp McCarran · K en frío, sesión 1797616513

Perfil (`../pixel-bench/camp-K-1797616513-cold.log`), bloques 2–5 tras la carga. 1200 cuadros, 29,99 FPS, CPU 50,659 ms/cuadro, peor intervalo 42,72 ms. Superficie de 28,60 a 31,23 °C, estado 0, 16 lecturas X1 a 2850 MHz. J dio 51,045 ms a mayor temperatura. Sin evidencia de ahorro atribuible al nuevo producto.

D3DX 81827E4 eligió 83633E7 en los cuatro bloques. Las 2 340 000 llamadas siguieron la ruta original, cero productos directos o cotejados. Las inversas de I y J sí funcionaron con 613 comprobaciones sin diferencias. En d3dx9_23.c, f_83633E7 opera con XMM, productos float y sumas por pares. No ampliar simplemente la lista de destinos escalares. Comparar contra este objeto incluyendo registros XMM y redondeos antes de habilitar otro reemplazo.

Estimaciones inclusivas en ms CPU/cuadro. Luces 0,794, dirección ADT 0,369, mapas 30 y 34 de 0,458 y 0,372. Proyección completa Shadow 0,674 y ADT 0,584 incluyendo el envío c0–c3 de 0,459 entre ambas. TransformNormal 0,086 y Normalize 0,083 dentro de luces. No sumar tiempos anidados ni atribuir la proyección completa a la multiplicación.

### Modo L · proyección NEON para el destino utilizado por K

La variante experimental L conserva los 13 contadores de K y sustituye exclusivamente 83633E7 en B7C785. K queda como control para ese destino. [Implementación](../../../tools/nv_projection.h). Filas 0 y 3 con sumas por pares, 1 y 2 de izquierda a derecha en float, sin contracción FMA. Reproduce la transposición, los ocho XMM, EDX apuntando a la salida y el guardado de EBP. Conserva la ruta original para entradas no admitidas, otros destinos y discrepancias. Las primeras 128 comparaciones y controles posteriores usan la salida original.

[Prueba](../../../tests/projection-mode.cpp) con los objetos d3dx9_10 y d3dx9_23 de la compilación, 100 000 casos en cada núcleo probado con L y otros 100 000 con K. Resultados en el Pixel (`../recompiler-audit/l-wvp-result.txt`). Medianas del tiempo por operación en siete series de 300 000. Núcleo 6, 30,54 ns para la función SSE recompilada llamada directamente y 29,74 ns para L con verificaciones. Núcleo 4, 39,49 y 40,06 ns. Sin ventaja clara de la aritmética aislada. La comparación excluye el despacho de D3DX del lado original. No extrapolar el ahorro frente a la antigua referencia escalar.

Para confirmar activación en juego usar tools/render-report.py con --mode L. Comprobar k_target=83633e7, k_unknown=0, k_wvp con ejecuciones directas y comprobaciones crecientes, cero discrepancias y cero desactivaciones. En la misma vista de K se esperan alrededor de 1950 productos por cuadro. Comparar bloques equivalentes de K y L y revisar c0–c3 con la cámara en movimiento.
Instalada New Vegas CPU A-L, 0.1.0-alpha.4-cpu10, con el certificado de K. SHA256 de la APK cef021adb03785233b687ea60cf7a2d1b13d1f0c8f63d966f0070b562dba3569. Los 11 archivos de guardado y la biblioteca de Alpha coinciden. Pruebas sintéticas A–L completadas. Pendiente medir en Camp McCarran.

### Camp McCarran · L en frío, sesión 1797617014

Perfil L (`../pixel-bench/camp-L-1797617014-cold.log`), bloques 3–6. El bloque 2 incluye una pausa de 11,99 s de carga. Frente a K 2–5, ambos de 1200 cuadros, L dio 30,00 frente a 29,99 FPS, CPU 51,370 frente a 50,659 ms/cuadro (+1,40 %), intervalo máximo 70,95 frente a 42,72 ms. Estado térmico 0, superficie final 32,43 frente a 31,23 °C, límite 2850 MHz. En las últimas 20 lecturas de L los X1 promediaron 2826 MHz.

Destino 83633E7. De 2 340 000 productos, 2 339 438 directos NEON y 562 comparaciones sin diferencias, sin rutas incompatibles ni desactivación. La proyección Shadow + ADT pasó de 1,258 a 1,179 ms CPU/cuadro estimados (−6,3 %), con el mismo volumen. Las luces pasaron de 0,794 a 0,816 y los mapas 30 y 34 juntos de 0,829 a 0,854. La proyección incluye c0–c3. La muestra confirma activación, sin mejora global demostrada.

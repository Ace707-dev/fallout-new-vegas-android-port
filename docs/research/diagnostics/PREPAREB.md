# PrepareB en Camp McCarran

El [perfil G](CPU_30FPS_PIXEL7.md) estima 1263 llamadas y 5,11 ms de CPU por cuadro en caliente para la segunda preparación de la ruta por defecto. Es un total inclusivo para distintos shaders. En frío fueron 1250 llamadas y 3,31 ms. La diferencia para sostener 30 FPS a 27,41 FPS es de 3,15 ms de tiempo de cuadro.

## Identificación

En DrawGeometryPass (`../../fnv_decomp/src/bsshader/bsbatchrenderer.cpp#L1538`) y en exe_40.c, B98E80 lee el shader en geometry+0xC0. Tras PrepareA recarga la tabla virtual. La llamada con retorno B98FE3 recibe el destino de la posición +0x7C, índice 31. El bloque especializado pasa por otras funciones. [prepareb-map.py](../recompiler-audit/prepareb-map.py) cruza las escrituras de tablas de constructores que llaman a BE2200 con el ejecutable local. Es una lista parcial de destinos posibles, no una identificación de los que predominaron en la partida.

| Shader | Tabla | Destino +0x7C |
|---|---|---|
| ShadowLightShader (`../../fnv_decomp/src/bsshader/shadowlightshader.cpp#L15888`) | 010AF2F8 | B7DAB0 |
| Lighting30Shader (`../../fnv_decomp/src/bsshader/lighting30shader.cpp#L5970`) | 010BA0F8 | BBEF90 |
| WaterShader | 010AF9E0 | B864D0 |
| SkyShader | 010AFE18 | B89D80 |
| TallGrassShader | 010B8980 | BAC9C0 |

Las primeras dos implementaciones llaman a GetInverseWorldMatrix (`../../fnv_decomp/src/fallout_shared/settings/xgamesetting_ob1_variant.cpp#L158`), C4C2D0. El nombre del símbolo de ShadowLightShader tiene confianza baja en el decomp, pero las llamadas a C4C2D0 se verificaron en el código generado de ambas. En el caso sin skin, 4B4880 transpone la rotación, invierte la escala y transforma la traslación negada. C4C2D0 empaqueta la matriz 4×4. Se pueden eliminar temporales, llamadas auxiliares y operaciones de pila x87 con una rutina directa que conserve los redondeos intermedios.

El segundo candidato, B71A40, convierte rotación, traslación y escala al formato D3D y resta el origen global. SetModelTransform (`../../fnv_decomp/src/gamebryo2.2/corelibs/niconsolerenderer/niconsolerenderer.cpp#L22805`) también cambia el estado interno y puede enviar la transformación al dispositivo. Mantener esos efectos. No omitir PrepareB por coincidencia de geometría, dado que luces, cámara, materiales y estado de la pasada pueden cambiar.

## Prueba aislada en Pixel 7

Prototipos (`../recompiler-audit/inverse-probe.c`). Comparación con objetos ARM64 de la compilación local de Alpha.4, enlazados con eliminación de secciones sin uso. El despacho auxiliar de 6815C0 usa una entrada de caché simulada. La ruta con skin está excluida. Nueve pares alternados de 200 000 iteraciones por núcleo, reloj de CPU del hilo, tiempo en ns por llamada. La mediana del ahorro se calcula sobre diferencias emparejadas. No se fijó la frecuencia.

| Rutina | Núcleo | Port | Directa | Ahorro |
|---|---:|---:|---:|---:|
| Inversa (`../recompiler-audit/inverse-object-pixel.txt`) | 6 | 391,15 | 8,99 | 382,21 |
| Inversa | 4 | 435,76 | 11,13 | 424,66 |
| Conversión (`../recompiler-audit/forward-object-pixel.txt`) | 6 | 45,92 | 9,23 | 36,83 |
| Conversión | 4 | 49,40 | 11,44 | 38,12 |

100 000 casos deterministas por rutina y núcleo coincidieron en los 64 bytes de salida, registros generales y posición de la pila x87. La prueba usa datos finitos, escala no nula, buffers separados y memoria válida. No verifica flags especiales, excepciones, datos no finitos, concurrencia, aliasing, imagen o FPS. El código directo aún carece de validaciones para el juego. Para repetir, enlazar el archivo C con los objetos exe_00, 01, 02, 03, 04, 13 y 44 de lbgen con NDK 27.1, ARM64 API 28, -O2 -mtune=cortex-a73 -D_GNU_SOURCE -DGAME_NEW_VEGAS -ffunction-sections -fdata-sections -Wl,--gc-sections. Añadir exe_40 y -DFORWARD para la conversión. Pasar 6 o 4 como primer argumento.

## Decisión para el próximo experimento

Si las 1263 llamadas pasaran una vez por la inversa sin skin y el coste fuese el medido en el núcleo 6, serían 0,48 ms de CPU por cuadro antes de validaciones. Con 50 % de cobertura serían 0,24 ms. La conversión daría 0,085 ms si se usara una vez por cada una de las 2313 transformaciones. Son escenarios, no un ahorro medido en el juego. No sumarlos como tiempo de cuadro.

Registrar el destino ya resuelto en B98FE3, llamadas y tiempo por destino, y cruces con C4C2D0 sin skin por hilo. Probar primero una comparación en paralelo con salida separada y conservar la ruta original para skin, valores especiales, escala nula, direcciones no aptas y discrepancias. Solo activar la sustitución si la cobertura, la equivalencia y el ahorro neto se confirman. Seguir investigando la preparación de luces y el envío de constantes por destino.

## Modo H · cpu6 en Pixel 7

APK experimental local .work/new-vegas-cpu-abcdefgh.apk, versión 0.1.0-alpha.4-cpu6, SHA256 9503f18be098b61efca668582e9a279857f3e1fd34241202143bcaa120360dd9. Instalada con 11 guardados idénticos. Alpha independiente sin cambios. Las pruebas A–H y tests/matrix-mode.cpp pasaron en el Pixel contra los objetos de Alpha.4. Se probaron 100 000 casos por cada una de las tres rutas, retornos a la función original, desactivación aislada ante una discrepancia provocada y reinicio de estadísticas. Pendiente validar imagen y rendimiento real.

H añade a G dos funciones de tools/nv_matrix.h. La inversa sin skin se aplica en B7DB4D y BBF02E. La conversión usa el punto E6FBD4 sin omitir los demás efectos de SetModelTransform. Conserva la ruta original para entradas incompatibles. Por cada ruta, primero compara 128 resultados válidos y después aproximadamente uno de cada 256. En cada comprobación conserva el resultado original y coteja los 64 bytes, registros de propósito general y posición de la pila x87. Una discrepancia desactiva esa ruta hasta reiniciar el proceso. No se comprueban todos los cuadros.

Usar python tools/render-report.py ruta/cache-experiment.log --mode H --first 3 --last 6 ajustando el tramo a la sesión. h_shaders cuenta los destinos reales de B98FE3 en orden ShadowLight, Lighting30, Water, Sky, Grass, NoLighting y otros. Los campos h_shadow, h_lighting30 y h_forward contienen ejecuciones directas, retornos al original, comprobaciones, discrepancias, desactivación, ns originales y ns del cálculo directo. Los tiempos están muestreados y el directo excluye la escritura final y parte del control. No convertirlos en FPS ganados. Comparar G y H de cpu6 con igual cámara, refrigeración y límite de frecuencia, verificando representación gráfica, discrepancias y coste total por cuadro.

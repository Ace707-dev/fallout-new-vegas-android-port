# Fase 4 · Visibilidad, dibujo y reparto de CPU en el Pixel 7

## Decisión propuesta

Medir la cadena de visibilidad y dibujo antes de modificar la afinidad de los trabajadores. El primer reemplazo aislable es NiBound::WhichSide, pero su volumen en la partida todavía es desconocido. La optimización de mayor alcance se decidirá con el tiempo propio de las etapas de preparación de dibujo.

Se usaron la sesión T 1797712146 de cpu20 y los cortes de S 1797710096 de cpu19. El prototipo funciona separado del juego. No se modificó el APK del Pixel.

## Cambio de carga dentro de T

| Ventana | FPS | CPU de proceso ms/cuadro | Hilo principal | NiAVObject visible | NiNode visible | UpdateDownwardPass | DrawGeometryPass |
|---|---:|---:|---:|---:|---:|---:|---:|
| 81 | 30,00 | 59,50 | 67,25 % | 3.169 | 568 | 970 | 418 |
| 83 | 26,07 | 83,68 | 97,29 % | 5.791 | 2.333 | 962 | 2.183 |
| 85 | 30,00 | 60,30 | 68,22 % | 3.086 | 545 | 978 | 378 |

Cada ventana cubre 300 cuadros. Los conteos por cuadro proceden de seis cuadros muestreados por ventana. Las tres registraron estado térmico 1 y ninguna pérdida de perfilado. El tiempo de CPU de proceso suma hilos. El hilo principal pasó de aproximadamente 22,4 a 37,3 y luego 22,7 ms de CPU por cuadro. Las frecuencias variaron. No hay marcas de orientación de cámara, interior, menú ni acción del jugador.

Las pasadas bajaron un 82,7 % de 83 a 85. Las actualizaciones descendentes se mantuvieron cerca de 970 por cuadro. La función 00559450 superó incluso las 21.000 llamadas por cuadro en ambos tramos ligeros. La frecuencia absoluta de una rutina no permite asignarle la caída. Los datos favorecen examinar primero la parte que varía con la escena. No separan el coste de GPU del trabajo del motor ni permiten excluir a los NPC.

Conteos (`end/segments.txt`) · Hilo 81 (`end/thread-81.txt`) · Hilo 83 (`end/thread-83.txt`) · Hilo 85 (`end/thread-85.txt`) · Datos del perfilador (`end/functions-v3.tsv`) · Contadores del motor (`end/cache-experiment.log`)

## Afinidad de CPU

En T, al pasar del corte 66 al 67, el hilo principal pasó de 4–7 a 0–7 y los trabajadores 28666 y 28667 de 6–7 a 0–7. En S, el principal pasó de 4–7 a 0–5 en el corte 35 y a 0–7 en el 36. La comparación previa entre S caliente y T caliente mezcló afinidades distintas. Los cortes muestran los núcleos permitidos, no quién cambió esa política. No hay pruebas suficientes para atribuirlo al control térmico.

| Tramos T | 59–66 | 71–78 |
|---|---:|---:|
| Duración | 98,91 s | 102,58 s |
| FPS de control | 24,09 | 23,43 |
| CPU del principal | 98,12 % | 97,45 % |
| Espera del principal listo para correr | 309 ms | 438 ms |
| Espera del trabajador 28666 | 5.183 ms | 480 ms |
| CPU del trabajador 28666 | 21,38 % | 36,66 % |
| DrawGeometryPass por cuadro | 2.288 | 2.317 |
| CPU del proceso por cuadro, todas las ventanas | 73,21 ms | 93,35 ms |

Los cortes rodean 2.400 cuadros por tramo. La espera del trabajador cayó un 90,7 % sin que se recuperaran los FPS. La espera en cola del principal fue de aproximadamente 0,13 y 0,18 ms por cuadro. No incluye el tiempo bloqueado en semáforos. Ni la mejora ni la pérdida se pueden atribuir solo al cambio de núcleos. No forzar máscaras periódicamente.

Tramo previo (`threads-58-66.txt`) · Tramo posterior (`threads-70-78.txt`) · Registros T (`end/cpu-threads-T.tsv`) · Registros S (`../phase2/camp-S-1797710096/cpu-threads-S.tsv`)

AA64D0 (`../../fnv_decomp/src/bscore/console/bsthread_console.cpp#L69`) despacha un método virtual. El registro de [nv_threads.h](../../../tools/nv_threads.h#L27) solo distingue el destino en Q. En T falta confirmar si esos TID entran en 8C7720 (`../../fnv_decomp/src/bscore/bslineartaskthread_h_unit.cpp#L4`). Instrumentar el destino en todos los modos y medir la espera directa del principal en 8C7990 y 8C7490. 8C80D0 puede ser la IA esperando al render, en sentido contrario. Separar el hilo llamador y la dirección de retorno.

## Qué reemplazar

- A59E00 (`../../fnv_decomp/src/gamebryo2.2/corelibs/nimain/niavobject.cpp#L387`) comprueba un indicador y despacha el método virtual del culler. A5DBE0 (`../../fnv_decomp/src/gamebryo2.2/corelibs/nimain/ninode.cpp#L421`) recorre hijos. Sus tiempos inclusivos se solapan por recursión.
- C4EE90 (`../../fnv_decomp/src/fallout_shared/bgsdecalmanager_ob1_variant.cpp#L58`) puede saltarse planos, pasar por A694E0 (`../../fnv_decomp/src/gamebryo2.2/corelibs/nimain/nicullingprocess.cpp#L59`) o usar C491A0. El primero recorre hasta seis planos y restaura la máscara tras procesar el objeto. El segundo usa C4A6E0 y C4A790. Ambos caminos alcanzan 4B6100 (`../../fnv_decomp/src/fallout_shared/globalfunc.cpp#L1019`). No multiplicar objetos por seis para estimar llamadas reales.
- B994F0 (`../../fnv_decomp/src/bsshader/bsbatchrenderer.cpp#L1188`) decide el cambio de pasada, estado alfa y ruta de geometría animada. B98E80 (`../../fnv_decomp/src/bsshader/bsbatchrenderer.cpp#L1486`) prepara geometría y despacha shaders. Separar cambios de pasada, ProcessCollector, preparación de constantes y envío de dibujo, con resultados por tipo de pasada. Evitar suprimir dibujos o cambiar el orden visual en esta prueba.

## Ensayo aislado ARM64

El [generador de prueba](../../../tests/phase4-cull.py) extrae 4B6100, 4B6160 y 4B6190 del código generado. La alternativa integra el producto escalar y la distancia al plano, mantiene el redondeo intermedio y las comparaciones inclusivas. Se verificaron 100.000 casos con datos finitos, radio cero, tangencias y valores vecinos. Coincidió la estructura CPU completa. No se compara la memoria temporal de la pila. Se requieren validaciones de rangos, alias y datos excepcionales antes de integrarla.

Resultados del Pixel (`cull-result.txt`). Mediana de cuatro bloques de 300.000 pruebas con entradas sintéticas repetidas. Original 60,615 ns, prototipo 7,935 ns, ahorro 52,68 ns por prueba. La diferencia equivale a unos 0,53 ms por cada 10.000 pruebas, sin gastos de protección. Para estimar 1 ms harían falta unas 18.983 llamadas por cuadro bajo esas mismas condiciones. La mejora en partida y el número real están pendientes.

## Siguiente experimento U

1. Mantener T como control en el mismo APK. Contar 4B6100 por ruta, planos activos, salidas tempranas y decisiones 0/1/2. Verificar un subconjunto contra el original y desactivar la ruta al primer desacuerdo. Separar ese interruptor de la afinidad.
2. Registrar el instante del cambio de máscara, límites de frecuencia por grupo y tiempo del principal esperando al finalizar trabajos. No deducir esperas de la mera ocupación del trabajador.
3. Repetir carga alta, carga baja y carga alta en el mismo punto de Camp McCarran con orientación conocida, igual configuración y refrigeración. Comparar T y U alternando el orden, separando ventanas por frecuencia máxima y afinidad real. Usar FPS y p95 de control, CPU por hilo y anomalías visuales.
4. Si 4B6100 tiene poca cobertura o no mejora las ventanas de control, priorizar la preparación de dibujo B994F0/B98E80. No sumar tiempos inclusivos del perfilador v3.

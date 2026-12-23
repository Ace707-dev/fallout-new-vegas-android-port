# Visibilidad y pasadas en The Strip

## Decisión

Priorizar el coste por pasada y por geometría visible. El cambio de cámara separa parte del trabajo de renderizado, pero no identifica qué modelo ni qué pasada resulta más costosa. Mantener las reglas de visibilidad y la frecuencia de actualización de los NPC durante la siguiente prueba.

## Evidencia en el Pixel 7

Misma sesión 28565. Frente (`../apk-build/fnv-session.rjALRk/front.log`) y suelo (`../apk-build/fnv-session.rjALRk/floor.log`), sin incluir el giro. Se descartó la primera ventana gráfica de cada intervalo para excluir cuadros anteriores a cada posición. Las cantidades son solicitudes del puente por cuadro muestreado, incluidas las que las cachés pueden resolver.

| Indicador | Frente | Suelo |
|---|---:|---:|
| Cuadros muestreados | 16 | 20 |
| DrawPrimitive y DrawIndexedPrimitive | 2764,3 | 367,3 |
| SetVertexShader | 161 | 46 |
| SetPixelShader | 160 | 42 |
| SetRenderState | 1206,6 | 388,6 |
| SetTexture | 2129,3 | 240,9 |
| SetVertexShaderConstantF | 8364,4 | 1284,5 |
| SetPixelShaderConstantF | 3065,9 | 530,6 |

Al frente hay unas 17 llamadas de dibujo por solicitud de vertex shader y 3,03 envíos de constantes VS por dibujo. Son cocientes agregados. No demuestran que los dibujos sean compatibles entre sí. El coste de CPU del proceso bajó de 79,3 a 52,1 ms acumulados por fotograma. Estos tiempos suman varios hilos y no equivalen al tiempo que tarda el cuadro en pantalla. La frecuencia máxima permitida del grupo grande aumentó en la segunda vista. El límite de 30 FPS también afecta la comparación.

Los perfiles de CPU son listas parciales de 30 símbolos en intervalos aproximados de 30 s. B9A120 rondó el 0,9–1,0 % cerca de la vista frontal. A694E0 y 4B6100 aparecieron cerca del 0,7 % cada una en informes que incluyen la vista baja. Una función fuera de la lista no tiene coste cero. No se puede atribuir toda la diferencia al descarte ni a los NPC.

## Recorrido verificado

1. NiCullingProcess::ProcessObject (`../../fnv_decomp/src/gamebryo2.2/corelibs/nimain/nicullingprocess.cpp#L247`) decide con las banderas del objeto si invoca OnVisible directamente, omite el objeto o prueba la esfera. DoCulling (A694E0) usa la esfera en objeto+0x20 y hasta seis planos. Si el objeto queda enteramente dentro de un plano, desactiva su bit para los descendientes y restaura la máscara al regresar. Borrar esta optimización o forzar más pruebas puede aumentar el coste.
2. NiBound::WhichSide (`../../fnv_decomp/src/fallout_shared/globalfunc.cpp#L1019`) clasifica la distancia respecto a ±radio. El C generado pasa por 43D450, 4B6100, 4B6160 y 4B6190 por plano activo. Se podría simplificar el cálculo conservando las dos conversiones intermedias a float y las comparaciones inclusivas.
3. BSBatchRenderer (`../../fnv_decomp/src/bsshader/bsbatchrenderer.cpp#L3639`) recorre las pasadas activas. RenderNextRenderPass (B9A120) elige colas con distintas reglas de caras y prueba alfa, recorre las entradas y llama a RenderPassImmediately. El despacho B994F0 (`../../fnv_decomp/src/bsshader/bsbatchrenderer.cpp#L1193`) reutiliza la configuración si coinciden shader y pasada, salvo 0x2F6. Distingue geometría con skinning, rutas virtuales y dibujo normal. Reordenar las transparencias o fusionar objetos con distintas constantes, índices, matrices o luces puede alterar la imagen.

## Prueba aislada de ARM64

Desde la raíz ejecutar `python -B new-vegas-local/recompiler-audit/culling-check.py <ruta-a-clang.exe-del-NDK>`. El [prototipo](../recompiler-audit/culling-check.py) extrae la rutina generada y sus auxiliares y sustituye solo el cálculo por plano en una copia temporal. Compila con O2 y contracción flotante desactivada, y ejecuta en Unicorn. OnVisible es simulado. Pasaron 65.536 casos con 64 máscaras, esferas ausentes, radio cero, tangencias y entradas finitas pseudoaleatorias. Se contrastó la decisión, la máscara recibida por el callback, su restauración, ESP, EBP y la posición x87.

| Caso | Instrucciones originales | Prototipo | Reducción |
|---|---:|---:|---:|
| Seis planos activos, esfera intersecta todos | 2550 | 577 | 77,4 % |
| Rechazo en el primer plano | 627 | 315 | 49,8 % |
| Máscara vacía, control directo | 384 | 343 | 10,7 % |

Se cuentan instrucciones de bloques ejecutados, incluida la preparación del ensayo. La máscara vacía suele evitar DoCulling en el llamador. No se midieron ciclos, FPS ni batería. Quedan sin contrastar todos los registros temporales y de estado x87, los callbacks reales, objetos dinámicos y precisión en una partida. No integrar todavía.

## Siguiente experimento

En ventanas cortas, asociar a cada dibujo el identificador de pasada de B994F0, geometría, rama de skinning, opacidad y número de primitivas. Mantener contexto por hilo con restauración al retornar para no atribuir dibujos ajenos a la última pasada. Contar por separado los dibujos sin contexto. Registrar también cuántos objetos se descartan y en qué plano, cuántos reciben OnVisible y cuántos planos se evalúan por prueba. Comparar frente, suelo y frente de nuevo. Elegir un cambio local solo cuando esté claro si predominan las pasadas adicionales, la cantidad de piezas o el coste de preparación por pieza.

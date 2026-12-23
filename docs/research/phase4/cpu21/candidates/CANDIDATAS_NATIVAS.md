# Siguientes reemplazos ARM64 · Camp McCarran

Modo U, sesión 1797719634, ventanas 3–20. Media de 29,96 FPS con estado térmico 0 al cierre de las 18 ventanas. Visibilidad cubre 5.400 cuadros. El perfil de funciones muestrea 54 cuadros y registra tiempos inclusivos, que incluyen trabajo de funciones hijas. No sumar tiempos ni interpretar frecuencia como coste. Ver 32 funciones ordenadas por llamadas (`candidatas.csv`), ventanas (`windows.csv`) y contadores (`visibility-1797719634-3-20.csv`). Los estados del catálogo son orientativos.

## Mayor oportunidad para V

En 0xA694E0, NiCullingProcess::DoCulling, concentrar en una rutina el bucle de planos simples. Ver gen/exe_34.c y fnv_decomp/src/gamebryo2.2/corelibs/nimain/nicullingprocess.cpp. De 10.627,2 pruebas por cuadro, 10.619,2 pasan por aquí. U ya ejecuta WhichSide en ARM64 y registró 56.042 verificaciones sin fallback. Queda el trabajo de llamar a GetWorldBound (43D450) y WhichSide (4B6100) por plano desde el código recompilado. Se podrían integrar unas 21.238 llamadas internas por cuadro sin eliminar pruebas geométricas. No equivalen a llamadas de dibujo.

Hay 2.218 entradas por cuadro y 2.113 con esfera válida. De estas se rechazan 424, quedan completamente dentro 1.449 y cruzan algún plano 240. Mantener filtros y retorno temprano, orden de planos, redondeos, tangencia y máscara +0x8C. Restaurarla tras la llamada virtual +0xD4. Verificar el resultado antes de ejecutar esa llamada una sola vez. Conservar lecturas por plano salvo que se pruebe estabilidad del objeto. Mantener rutas compuestas originales y acumular contadores localmente.

## Funciones completas por orden de prueba

1. 0x439E90, suma de dos vectores 3D, 3.119 por cuadro. El nombre del catálogo sugiere proyectiles pero exe_01.c muestra tres sumas y una llamada a 0x416870 para escribir XYZ. Integrar esa escritura, leer antes de escribir y preservar destino devuelto y pila. No contar aparte esas 3.119 llamadas a 0x416870.
2. 0xA7FDD0, NiBound::Update, 1.234 por cuadro. Transformar centro y radio, sin llamadas auxiliares. Respetar el redondeo intermedio y el destino igual al origen.
3. 0xA7F3F0, NiBound::Merge, 2.482 por cuadro. Validar contención, centros casi coincidentes, tolerancias y raíz cuadrada antes de migrar. Pendiente de prueba diferencial.

## Después

Medir salidas tempranas de IsHardwareSkinned (E72C20, 4.713 por cuadro) antes de especializar las rutas sin despacho virtual. En SetModelTransform (E6FBB0, 2.299), separar matemáticas posteriores a las operaciones de estado. Evitar sustituir de golpe OnVisible y DrawGeometryPass por recursión y efectos de estado. 559450 ya tiene una ruta corta de lectura pese a sus 20.878 llamadas por cuadro.

## Evidencia y límites

Desde fallout-new-vegas-android-port ejecutar python -B tests/visibility-research.py con el árbol .work/alpha1 y NDK 27.1.12297006 en Windows. Se compararon 100.000 casos sintéticos por rutina contra los cuerpos recompilados en PC. Coincidencia en los bits de salida de Update y suma, y en visita, máscara y restauración del bucle con llamada virtual simulada. Incluye las 64 máscaras, tangencias y valores vecinos. Se usaron datos finitos, memoria válida y esfera estable. No valida el contrato completo de registros, concurrencia, rendimiento ARM64 ni la escena real.

Probar cada cambio aislado contra U. En entradas dudosas usar la ruta original. Desactivar al primer desacuerdo. Comparar CPU por cuadro, P95, temperatura y frecuencia de X1 con cámara fija y condiciones térmicas equivalentes, al inicio y a los 10 minutos. Revisar objetos al borde de la pantalla al girar tras la prueba fija.

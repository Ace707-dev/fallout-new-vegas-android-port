# New Vegas Android · Fases 0 a 2 tras CPU25

## Fase 0 · Estabilidad

En CPU25 con W 87, dos cierres tienen pilas de navegación diferentes.

- NavMesh::GetNavMeshInfo en f_68EFB0 intentó leer la dirección invitada 0x131. El desplazamiento 0x104 corresponde a una base 0x2d. La pila pasa por ComputeApproximatePathingDistance y BuildCoveredMovePath. Se comprueba el elemento y la malla antes de consultarla y se evita liberar una referencia inválida en f_42FDA0.
- TESObjectREFR::GetWorldSpace intentó llamar al destino cero, con retorno 00575DA1. La pila incluye PathingLocation y ProcessPatrolTravelingToNextRef. Se validan las referencias antes de construir los dos objetos locales y se comprueba el destino virtual.

Los filtros cubren patrones concretos. Una dirección alineada dentro del rango puede corresponder a memoria reciclada. Queda por reproducir en patrullas, combate, carga y cambios de celda. La pila por sí sola no atribuye el daño a Vulkan ni descarta un problema de concurrencia.

CPU26 imprime FNVContext con la última ventana, FNVRecent con hasta ocho marcas del hilo y FNVGuard con los últimos valores y recuentos por tipo. Los tipos 0–4 identifican elemento, malla, liberación, patrulla y llamada virtual. 5–7 son eventos de contexto, no errores. La última celda observada puede diferir de la actual.

Copiar log.txt, log.previous.txt y los informes crash-*.log de cada prueba a una carpeta local separada. Ejecutar desde la raíz del port.

    python -B tools/diagnose26.py CARPETA

El resultado diagnosis.md usa el mapa de funciones de la misma versión Steam. Las líneas del decomp identifican la función, no la instrucción exacta del fallo.

## Fase 1 · Comparación controlada en CPU26

Usar W y «Comparar W automáticamente» en Camp McCarran a 720p, cámara fija, sin refrigeración externa. Mantener brillo, conexión y carga iguales. Preferir ADB inalámbrico sin cable para estimar consumo.

1. Esperar tres ventanas consecutivas con al menos 300.000 comprobaciones de visibilidad cada una. La detección es heurística, no identifica el escenario.
2. La secuencia es 0, 1, 2, 4, 8, 16, 32, 64, 87, 127 y 0. Consultar [la tabla de W](phase5.md). Cada bloque requiere diez ventanas de 300 fotogramas, se descarta la primera. Un descenso bajo el umbral reinicia el paso del bloque. A 30 FPS son unos 19 minutos sin interrupciones.
3. Verificar el último bloque 10 paso 10 en sweep26.tsv o FNVSweep complete en el registro. El juego vuelve al control. Ante discrepancias detectadas el barrido se detiene. Revisar también los bloques incompletos.

Copiar sweep26.tsv, native-w.tsv, functions-v3.tsv y visibility-v4.tsv desde la carpeta pública New Vegas/port. Opcionalmente ejecutar tools/pixel26.sh en el teléfono durante la prueba y guardar su salida en sensors.csv junto a los TSV.

    python -B tools/compare26.py CARPETA

comparison.csv separa sesiones, bloques y niveles térmicos. CPU en ms por fotograma suma hilos. p95_ms es la media de percentiles por ventana. El consumo es la mediana del producto de corriente y voltaje de la batería en descarga, pasos 2 a 9, para todo el teléfono. Las muestras tienen el identificador de la ventana recién cerrada. Sin datos válidos el consumo queda vacío. Comparar controles de inicio y fin para detectar deriva térmica. Repetir los finalistas individualmente a igual temperatura y carga visual antes de promover cambios.

## Fase 2 · Recompilador y PGO

Desde el árbol original restaurado, ejecutar una compilación cada vez. El piloto utiliza 13 módulos de 64. Las 16.126 llamadas directas, 127.670 transferencias de registros candidatas, 14.269 sitios virtuales y 268 pares x87 son recuentos estáticos. Los controles de W permiten desactivar las rutas. La compilación instrumentada tiene sobrecoste y no sirve para medir la ganancia final.

    python -B tools/build-phase2.py --phase5
    python -B tools/build26-next.py --train

Empaquetar con startup/package.ps1, los argumentos habituales de JDK, SDK, Source y KeyStore y los siguientes parámetros según la variante.

Para conservar CPU29 instalada, añade `-Cpu26Side` a los argumentos de CPU26. Esto genera `.work/new-vegas-cpu26-side-toggle.apk` con el paquete independiente `local.fnv.cpu26`. En esta variante, «−» junto al teclado oculta los controles y «+» los recupera. Ambas aplicaciones comparten la preferencia en `port/save/touch.cfg` y los guardados. Ejecuta solo una a la vez.

| Variante | Argumentos adicionales |
|---|---|
| CPU26 | -CacheExperiment -Phase5 -NativeBuild .work/alpha1/phase5-build |
| CPU27 entrenamiento | -CacheExperiment -Phase5 -Train27 -NativeBuild .work/alpha1/pgo-train |
| CPU27 piloto sin instrumentación | -CacheExperiment -Phase5 -NativeBuild .work/alpha1/pilot27 |
| CPU27 optimizada | -CacheExperiment -Phase5 -NativeBuild .work/alpha1/pgo-use |

Estas APK comparten local.fnv.runtime. Terminar y archivar la prueba CPU26 antes de instalar CPU27. En CPU27 de entrenamiento jugar con W y una selección fija, incluyendo recorridos, combate y transiciones. Esperar FNV PGO en la ventana 4 y después cada 30. Cada archivo privado nv-SESION.profraw se reemplaza de forma acumulativa. Extraer solo ese archivo con run-as y adb exec-out usando una salida binaria sin conversión de texto. Nunca combinar varias copias de una misma sesión.

    llvm-profdata merge nv-SESION.profraw -o partida.profdata
    llvm-profdata show --counts --all-functions partida.profdata
    python -B tools/build26-next.py
    python -B tools/build26-next.py --profile partida.profdata

Usar idénticos fuentes, NDK y módulos para entrenamiento y uso. Comparar piloto y optimizada con las mismas opciones. El filtro de perfil rechaza datos sin actividad de funciones del juego, pero no demuestra compatibilidad entre versiones.

## Validación aislada en Pixel 7

- tests/phase012-check.c cubre los valores anómalos, destino válido e inválido, secuencia de 11 bloques, pausa, parada y diagnóstico.
- tests/recompiler26-check.py genera C a partir de tres funciones reales. Pasaron 100.000 comparaciones de registros y 100.000 de pares x87 con entradas finitas. Falta validar el resto de funciones en juego.
- tests/profile26-check.c verificó los puntos de control 4 y 30, 1.001 llamadas leídas con LLVM y consumo del perfil en una compilación de prueba. Estos datos sintéticos se excluyen del entrenamiento real.


## CPU27 optimizada · Comparación A/B

Para la variante pgo-use, el launcher presenta una sola selección independiente de las preferencias históricas de CPU26 y CPU27 de entrenamiento. Arranca en A la primera vez y recuerda la última selección al iniciar el juego. No cambia de modo en mitad de la partida.

| Configuración | Modo interno | Máscara | Implementación |
|---|---|---|---|
| A · Base V | W | 0 | Base de V con las rutas adicionales de W apagadas |
| B · CPU + Vulkan | W | 87 | Descriptores Vulkan, registros, llamadas virtuales, pares x87 y matemáticas nativas |

Ambas comparten PGO y la medición ligera de CPU26. Ninguna utiliza instrumentación de entrenamiento de LLVM. La sesión de entrenamiento incluyó tiempo en el menú de pausa. Comprobar el paquete tras compilar y empaquetar con los argumentos de pgo-use.

    python -B tests/package27-check.py

Para medir, cargar el mismo guardado en Camp McCarran, cámara fija a 720p, límite de 30 FPS, sin refrigeración, con brillo y carga similares. Medir A primero y repetir en B desde una temperatura comparable. Confirmar las máscaras en native-w.tsv por sesión. Comparar CPU por fotograma, tiempos p95, límites de frecuencia y consumo. Una comparación A/B mide el efecto del conjunto adicional de CPU y Vulkan con PGO activo en ambos casos. Para aislar la contribución de PGO se requiere la misma variante sin perfil, con la misma máscara.

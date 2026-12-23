# Guía para retomar New Vegas en Android

El objetivo es sostener 30 FPS en un Pixel 7 sin refrigeración externa y sin perder estabilidad al cargar celdas. La prueba principal es Camp McCarran a 720p. El usuario juega y avisa cuándo medir. Comunica resultados en español y distingue entre observaciones, hipótesis y trabajo pendiente.

## Primeros cinco minutos

1. Lee [estado](PROJECT_STATUS.md) y [siguiente prueba](docs/BENCHMARK_PROTOCOL.md). Comprueba `git status -sb` y `git log -3 --oneline`. Conserva modificaciones locales.
2. Identifica qué hay disponible con [la guía de compilación](docs/BUILD_FROM_SCRATCH.md). Desde GitHub se pueden revisar código, cambios y datos publicados. Para ejecutar el motor se necesitan entradas externas.
3. Para una medición, usa `adb devices -l` y selecciona el teléfono por modelo y serie. Comprueba paquete, versión, modo y sesión actuales. El teléfono puede haber cambiado desde la última prueba. No arranques una partida ni cambies la cámara durante una medición.
4. Si hay un cierre, guarda primero los registros y sigue [diagnóstico](docs/KNOWN_CRASHES.md). Para optimizar, sigue [el plan](ROADMAP.md) y [las reglas de sustitución](docs/NATIVE_REPLACEMENTS.md).
5. Al terminar, documenta compilación, prueba, resultado, incertidumbres y siguiente acción en [estado](PROJECT_STATUS.md). Conserva datos brutos fuera de Git y añade solo resúmenes anonimizados.

## Dónde modificar

- [Arquitectura](docs/ARCHITECTURE.md) identifica las fuentes. El parche contra Skyrim es versionado. Cambiar únicamente el árbol en `.work` pierde el arreglo al regenerar.
- [Historial de desarrollo](docs/DEVELOPMENT_HISTORY.md) distingue los modos históricos de los actuales. Los informes antiguos describen su propia revisión. Verifica cualquier comando con el script actual.
- No publiques ejecutables del juego, C generado, DLL, APK, claves, credenciales, partidas ni registros brutos. Conserva el material privado y respalda los guardados antes de cambiar instalaciones.
- CPU26 independiente y CPU29 comparten archivos. No ejecutes ambas a la vez. Evita desinstalar para resolver una firma incompatible. Comprueba primero el certificado y el nombre del paquete.
- El directorio de pruebas se modifica temporalmente durante la compilación. Espera al final de la restauración antes de iniciar otro build en el mismo árbol.

## Comprobaciones rápidas desde GitHub

Desde la raíz, con Python instalado, ejecuta estas pruebas sin teléfono ni archivos comerciales.

```powershell
python -X utf8 -B tests/test_crash_report.py
python -X utf8 -B tests/function-map-check.py
python -X utf8 -B tests/phase3-report-check.py
```

Para una evaluación en el dispositivo, usa el [protocolo](docs/BENCHMARK_PROTOCOL.md). Las pruebas aisladas no certifican estabilidad ni ganancia de FPS.

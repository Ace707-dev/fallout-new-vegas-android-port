# New Vegas en Android · Investigación y pruebas

## Continuar el desarrollo

1. [Guía para agentes](../AGENTS.md) · [Estado actual](../PROJECT_STATUS.md) · [Plan de trabajo](../ROADMAP.md) · [Cambios](../CHANGELOG.md)
2. [Arquitectura](ARCHITECTURE.md) · [Compilación](BUILD_FROM_SCRATCH.md) · [Recuperación de archivos privados](ARCHIVE.md)
3. [Protocolo de medición](BENCHMARK_PROTOCOL.md) · [Datos de CPU26](PERFORMANCE.md) · [Diagnóstico de cierres](KNOWN_CRASHES.md)
4. [Sustituciones ARM64](NATIVE_REPLACEMENTS.md) · [Renderizador](RENDERER_ROADMAP.md) · [Historia de las versiones](DEVELOPMENT_HISTORY.md)

La candidata Alpha y las compilaciones experimentales se prueban por separado. [Alpha](../ALPHA.md) describe la instalación y las comprobaciones pendientes. [CPU29 A–E](../tools/cpu29.md) describe la prueba más reciente. Queda por medir su rendimiento sostenido en Camp McCarran.

## Por dónde empezar

- [Bitácora de investigación](research/CONTINUAR_INVESTIGACION.md) y [hoja de ruta ARM64](research/function-map/NATIVE_REPLACEMENT_ROADMAP.md).
- [Clasificación de funciones](research/fase31/FASE_3_1.md), [100 candidatas](research/fase31/top100.csv) y [6.788 funciones activas](research/fase31/activas.csv). Descarga el [explorador](research/fase31/index.html) y ábrelo localmente. Las frecuencias PGO no miden tiempo de CPU.
- [Mapa de funciones](research/function-map/functions.csv), [entradas sin correspondencia](research/function-map/unmatched.csv) y [generación del índice local](../tools/function-map.md).
- [Medición de carga de celdas](research/pixel-bench/cell-20261214-132733.html) y [análisis de cierres](research/diagnostics/crashes.md).
- [Prueba de Steam Cloud](research/cloud-test-20261216/INTEGRACION_STEAM_CLOUD.md) y [lector experimental](../experimental/steam-reader/). El lector es una aplicación separada de solo lectura.

Los informes conservan las conclusiones de cada versión. Para comparar resultados revisa la escena, la temperatura y el tiempo de sesión. Las fases históricas de visibilidad y las fases posteriores a CPU25 tienen numeraciones independientes.

## Guías de implementación

- [cpu28](../tools/cpu28.md)
- [cpu29](../tools/cpu29.md)
- [function-map](../tools/function-map.md)
- [phase2](../tools/phase2.md)
- [phase3](../tools/phase3.md)
- [phase4](../tools/phase4.md)
- [phase5](../tools/phase5.md)
- [phases012](../tools/phases012.md)

## Archivo de pruebas

Los scripts de investigación se conservan como referencia y algunos requieren el entorno de trabajo original. Para compilar utiliza las [instrucciones vigentes](../README.md). Los registros completos, perfiles sin procesar, datos del juego y rutas locales citadas como texto no se distribuyen. Las herramientas antiguas de medición que seleccionan un dispositivo requieren la variable ANDROID_SERIAL.


### alpha-0.1.0

- [alpha-0.1.0/BORRADOR_GITHUB.md](research/alpha-0.1.0/BORRADOR_GITHUB.md)

### cloud-test-20261216

- [cloud-test-20261216/INTEGRACION_STEAM_CLOUD.md](research/cloud-test-20261216/INTEGRACION_STEAM_CLOUD.md)

### General

- [CONTINUAR_INVESTIGACION.md](research/CONTINUAR_INVESTIGACION.md)

### diagnostics

- [diagnostics/CPU_30FPS_PIXEL7.md](research/diagnostics/CPU_30FPS_PIXEL7.md)
- [diagnostics/crashes.md](research/diagnostics/crashes.md)
- [diagnostics/ESCENA_Y_VISIBILIDAD.md](research/diagnostics/ESCENA_Y_VISIBILIDAD.md)
- [diagnostics/NI_REFERENCIAS.md](research/diagnostics/NI_REFERENCIAS.md)
- [diagnostics/NUCLEOS_Y_TEXTURAS_O.md](research/diagnostics/NUCLEOS_Y_TEXTURAS_O.md)
- [diagnostics/OPTIMIZACIONES_POST_L.md](research/diagnostics/OPTIMIZACIONES_POST_L.md)
- [diagnostics/PREPAREB.md](research/diagnostics/PREPAREB.md)
- [diagnostics/PRIMERA_VERSION.md](research/diagnostics/PRIMERA_VERSION.md)
- [diagnostics/SHADOWLIGHT.md](research/diagnostics/SHADOWLIGHT.md)
- [diagnostics/TEXTURAS_Y_RENDIMIENTO.md](research/diagnostics/TEXTURAS_Y_RENDIMIENTO.md)
- [diagnostics/VIABILIDAD_RENDERIZADOR.md](research/diagnostics/VIABILIDAD_RENDERIZADOR.md)

### fase31

- [fase31/FASE_3_1.md](research/fase31/FASE_3_1.md)

### function-map

- [function-map/NATIVE_REPLACEMENT_ROADMAP.md](research/function-map/NATIVE_REPLACEMENT_ROADMAP.md)

### phase2

- [phase2/camp-S-1797710096/hot/report.md](research/phase2/camp-S-1797710096/hot/report.md)
- [phase2/camp-S-1797710096/report.md](research/phase2/camp-S-1797710096/report.md)

### phase3

- [phase3/camp-T-1797712146/hot/report.md](research/phase3/camp-T-1797712146/hot/report.md)
- [phase3/camp-T-1797712146/report.md](research/phase3/camp-T-1797712146/report.md)

### phase4

- [phase4/cpu21/candidates/CANDIDATAS_NATIVAS.md](research/phase4/cpu21/candidates/CANDIDATAS_NATIVAS.md)
- [phase4/cpu21/candidates/report.md](research/phase4/cpu21/candidates/report.md)
- [phase4/cpu21/hot/report.md](research/phase4/cpu21/hot/report.md)
- [phase4/cpu21/hot/T/report.md](research/phase4/cpu21/hot/T/report.md)
- [phase4/cpu21/hot15/match/report.md](research/phase4/cpu21/hot15/match/report.md)
- [phase4/cpu21/hot15/report.md](research/phase4/cpu21/hot15/report.md)
- [phase4/cpu21/hot15/T/report.md](research/phase4/cpu21/hot15/T/report.md)
- [phase4/cpu21/hot15/Tend/report.md](research/phase4/cpu21/hot15/Tend/report.md)
- [phase4/cpu22/cold/report.md](research/phase4/cpu22/cold/report.md)
- [phase4/FASE_4.md](research/phase4/FASE_4.md)

### phases012

- [phases012/cpu27/mccarran-crashes/confirmed/diagnosis.md](research/phases012/cpu27/mccarran-crashes/confirmed/diagnosis.md)
- [phases012/cpu27/mccarran-crashes/diagnosis.md](research/phases012/cpu27/mccarran-crashes/diagnosis.md)
- [phases012/diagnosis.md](research/phases012/diagnosis.md)

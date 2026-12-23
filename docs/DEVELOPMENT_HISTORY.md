# Cómo leer las versiones

Las letras identifican opciones dentro de una compilación. Un mismo nombre de modo tiene distintos significados según la APK. Para reproducir una sesión registra también su paquete y huella.

| Etapa | Cambio principal | Documento |
|---|---|---|
| Port inicial | Recompilación, DXVK, entrada, guardados y diagnóstico en Pixel 7 | [Bitácora](research/CONTINUAR_INVESTIGACION.md) |
| The Strip | Medición de dibujos y estudio de agrupación | [Renderizador](RENDERER_ROADMAP.md) |
| Alpha | Launcher, carpeta pública, instalación independiente y verificación de archivos | [Aceptación](../ALPHA.md) |
| Experimentos A–P | Cachés, iluminación, matrices, consultas COM y afinidad | [Después de L](research/diagnostics/OPTIMIZACIONES_POST_L.md) y [núcleos](research/diagnostics/NUCLEOS_Y_TEXTURAS_O.md) |
| Q–S | Texturas, iluminación y perfilado | [Fase 2 histórica](../tools/phase2.md) |
| T–V | Transformaciones, planos y descarte de objetos | [Fase 3 histórica](../tools/phase3.md) y [fase 4](../tools/phase4.md) |
| W y CPU26 | Opciones de CPU y Vulkan, correcciones de navegación y barrido automático | [W](../tools/phase5.md) y [nuevo ciclo de fases 0–2](../tools/phases012.md) |
| CPU27–28 | Entrenamiento PGO y comparación protegida con y sin perfil | [CPU28](../tools/cpu28.md) |
| Fase 3.1 | Cruzar contadores PGO, C generado, decomp y perfiles históricos | [Clasificación](research/fase31/FASE_3_1.md) |
| Fase 3.2 | Sustituciones ARM64 acumulativas CPU29 A–E | [Prueba pendiente](../tools/cpu29.md) |

La bitácora incluye números de versión y rutas válidas en su momento. Para conocer el último paquete instalado en cada rama de pruebas usa [estado](../PROJECT_STATUS.md).

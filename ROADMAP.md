# Plan de trabajo

Prioridades propuestas a partir del [estado](PROJECT_STATUS.md). Las fases 3.1 y 3.2 pertenecen al ciclo posterior a CPU25. Para interpretar los números antiguos, consulta el [historial](docs/DEVELOPMENT_HISTORY.md).

| Orden | Trabajo | Criterio para avanzar |
|---|---|---|
| 1 · Fase 3.2 | [Medir CPU29 A–E](docs/BENCHMARK_PROTOCOL.md) y repetir A | Ventanas comparables, temperaturas y frecuencias anotadas. Registrar fallos, carga y p95 además de FPS |
| 2 · Estabilidad | Viaje rápido, entrada a McCarran, navegación con cámara fija, combate y VATS | Reproducir cualquier cierre y distinguir sus pilas. Revisar errores de visibilidad y controles. Si hay regresión, volver al último modo válido |
| 3 · Selección | [Evaluar reemplazos](docs/NATIVE_REPLACEMENTS.md) uno por uno | Confirmar ahorro repetible frente al modo anterior a temperatura equivalente. Si el coste no mejora, conservar la ruta original |
| 4 · Energía | Separar afinidad, límite de FPS y carga térmica | Comparar potencia en descarga y energía por cuadro en corridas largas a igual escena y brillo |
| 5 · Renderizado | [Contar oportunidades reales de agrupación](docs/RENDERER_ROADMAP.md) | Demostrar reducción de envíos y tiempo de CPU sin pérdida visual antes de ampliar |
| 6 · Entrega | Repetir la compilación en un entorno nuevo, validar migración, partidas y [lista Alpha](ALPHA.md) | Documentar versiones, permisos, licencias y pruebas en dispositivos. Publicar binarios requiere una decisión aparte |

El [lector de Steam](experimental/steam-reader/) es independiente. Mantenerlo en lectura hasta validar autenticación, conflictos y restauración. La compatibilidad manual de partidas no prueba que la nube sincronice automáticamente.

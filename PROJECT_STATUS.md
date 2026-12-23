# Estado del proyecto · entrega CPU26 y CPU29

**Siguiente acción** — Comparar CPU29 A–E en Camp McCarran con el [protocolo](docs/BENCHMARK_PROTOCOL.md). No hay un ganador verificado. Si solo quieres jugar con la referencia histórica, abre New Vegas CPU26, selecciona W y después «Control sin cambios de W». Desactiva la comparación automática usando esa opción fija.

| Variante | Paquete Android | Estado en la última comprobación |
|---|---|---|
| CPU26 independiente | `local.fnv.cpu26` | Instalada con W0 seleccionado y permiso de archivos activo |
| CPU29 A–E | `local.fnv.runtime` | Instalada, control A por defecto en primera ejecución. Verifica la selección guardada |
| Alpha 0.1.0-alpha.4 | `dev.ace707.fnv` | Candidata privada, [aceptación pendiente](ALPHA.md) |
| Steam Reader | `dev.ace707.fnv.cloudreader` | Experimento de lectura separado. Sin sincronización automática en el juego |

Las dos experimentales usan el [botón táctil](README.md#functionality) junto al teclado. «−» oculta el mando y «+» lo restaura. Comparten `/sdcard/New Vegas/port/save/touch.cfg`. La prueba aislada en Pixel pasó para tres proporciones, multitáctil, teclado, persistencia y geometría. Falta confirmar la interacción visual en juego. Los diez guardados coincidieron antes y después de la actualización. El recuento puede cambiar.

## Identificación de las últimas APK locales

Comparar con `Get-FileHash` antes de atribuir una sesión a estos binarios. Los nombres de versión se reutilizaron al añadir el botón. Una nueva compilación o firma puede producir otra huella.

| Archivo en .work | SHA-256 |
|---|---|
| new-vegas-cpu26-side-toggle.apk | `00123be6f83d0a521721895e57af9183c36c2d50f2d24e7a95bfb5ad3f0e40f0` |
| new-vegas-cpu29-ae.apk | `8f4c7f1a7d64aab27199e5ae124cc6630d2ebb26483d495f07091695513bd72a` |

La CPU26 instalada conserva el DEX de la anterior CPU26 independiente. Se sustituyó la biblioteca principal y se volvió a firmar. El empaquetado desde fuentes recompila también el launcher.

## Límites y pendientes

- [CPU26 W0](docs/PERFORMANCE.md) obtuvo 29,99 FPS tanto al principio como al final. El coste de CPU cambió con el estado térmico. No se ha aislado el efecto de cada modo.
- CPU29 conserva protecciones de CPU28, con PGO desactivado. Falta comprobar los contadores de discrepancias y el resultado en transiciones y en combate.
- [Pruebas de estabilidad](docs/KNOWN_CRASHES.md) pendientes en viaje rápido y entrada a McCarran. No se ha establecido que PGO o los NPC causen por sí solos los cierres.
- El parche se comprobó frente a la revisión de Skyrim fijada. **No se ha certificado una compilación completa desde un clon limpio.** La [guía](docs/BUILD_FROM_SCRATCH.md) separa la ruta estándar de la experimental y enumera las dependencias externas.
- La limpieza profunda sigue pendiente. No hay que borrar la carpeta de trabajo para continuar. [Inventario y recuperación](docs/ARCHIVE.md).

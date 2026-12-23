# Cambios relevantes para retomar el proyecto

## Entrega de continuidad · CPU26 y CPU29

- Botón «− / +» para ocultar o restaurar controles táctiles, liberación de entradas y persistencia compartida. Prueba aislada en [tests/touch-toggle.py](tests/touch-toggle.py).
- Opción `-Cpu26Side` en el empaquetador para que CPU26 coexista con CPU29.
- Guías de continuidad, protocolo y [mediciones de referencia](docs/PERFORMANCE.md). Falta validar CPU29 A–E en juego.

## e89ffa2 · Alpha y experimentos hasta CPU29

Se incorporaron el launcher, los parches de estabilidad, las herramientas de análisis, las sustituciones ARM64, el lector de Steam separado y el archivo histórico de investigación. [Etapas y diferencias](docs/DEVELOPMENT_HISTORY.md).

## cedf859 · Pixel 7

Ajustes de planificación de CPU y protección de limpieza de listas. Consultar el historial Git para cambios anteriores.

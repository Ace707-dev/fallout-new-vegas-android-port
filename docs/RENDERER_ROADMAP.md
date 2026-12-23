# Cómo evaluar un renderizador propio

La ruta actual traduce D3D9 a Vulkan mediante DXVK. Los modos de CPU29 aceleran trabajo previo al envío. Sigue pendiente decidir si conviene reemplazar más partes de NiDX9Renderer.

## Evidencia disponible

En [The Strip, Save 16](research/diagnostics/VIABILIDAD_RENDERIZADOR.md), la sesión 31560 registró 2.410.419 llamadas indexadas en ocho ventanas de 120 cuadros. Las dos rutas estudiadas tuvieron longitud máxima de grupo uno. Unir tiras dentro de esos bucles no reducía envíos en esa captura. Evitar generalizar el resultado a otras pasadas o escenas. Los modos B y C de esos experimentos gráficos son distintos de B y C en CPU29.

## Próximo experimento propuesto

1. Contar por pasada objetos opacos que repitan malla, índices, shaders, texturas y estado. Registrar también transformaciones y constantes que obligan a separar envíos.
2. Calcular cuántos dibujos habría evitado cada grupo sin modificar la imagen. Separar tiempo en preparación de CPU, puente, controlador y presentación.
3. Si hay grupos repetidos, implementar una sola pasada experimental con retorno al camino original. Comparar capturas, profundidad, orden, transparencias, iluminación, pérdidas de dispositivo y cambios de celda.
4. Repetir a resolución fija en The Strip y McCarran. Medir envíos, CPU por cuadro, p95, consumo y estabilidad. Si disminuyen las llamadas sin ahorrar CPU o aparecen defectos, detener la ampliación.

Referencias para orientarse en el decomp y el puente gráfico: [PrepareB](research/diagnostics/PREPAREB.md), [ShadowLightShader](research/diagnostics/SHADOWLIGHT.md), [texturas](research/diagnostics/TEXTURAS_Y_RENDIMIENTO.md), [visibilidad](research/diagnostics/ESCENA_Y_VISIBILIDAD.md) y [modo W](../tools/phase5.md).

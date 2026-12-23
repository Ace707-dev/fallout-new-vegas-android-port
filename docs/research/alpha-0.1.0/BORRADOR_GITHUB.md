# New Vegas Android v0.1.0-alpha.1

Primera versión de prueba del port comunitario de Fallout New Vegas para Android ARM64. Los resultados disponibles proceden de versiones de desarrollo en un Pixel 7. Pueden producirse cierres al cargar partidas o cambiar de zona. Conserva una copia de tus guardados.

## Requisitos

- Android 9 o posterior, CPU ARM64 y Vulkan 1.1. La compatibilidad de otros dispositivos está por confirmar.
- Copia propia de la versión Steam para Windows 1.4.0.525 con los archivos y el ejecutable compatibles descritos en el README.
- Espacio para la carpeta original y la copia privada del juego. Para compilar, consulta las instrucciones de Windows en el repositorio.

## Novedades

- Launcher en español con importación por carpeta o por archivo y verificación del ejecutable y las cabeceras de datos.
- Controles táctiles, ajustes de resolución y calidad, y límite de 24, 30, 45 o 60 FPS. Empieza por 30 FPS.
- Importación y exportación de partidas individuales en formato .fos. Utiliza los mismos DLC que en la partida original.
- Exportación de diagnósticos desde el launcher. Los informes pueden contener rutas y nombres de archivos. Revísalos antes de compartirlos.
- Comprobaciones adicionales en el manejo de recursos de vídeo, audio y mallas de navegación.

## Cómo probar

1. Selecciona la carpeta que contiene Data y los archivos requeridos.
2. Pulsa **Verificar archivos base**. La comprobación de cabeceras no detecta todos los posibles daños en archivos grandes.
3. Elige una resolución y abre una partida. Si migras desde una versión de desarrollo, exporta la partida en la aplicación anterior y después impórtala en **New Vegas Alpha**. Las dos aplicaciones conservan directorios separados.
4. Si hay un cierre, indica modelo, GPU, versión de Android, zona, pasos para reproducirlo y ajustes gráficos. Evita publicar datos personales y archivos del juego.

No incluye sincronización con Steam Cloud. El soporte de mods y las combinaciones de DLC siguen en evaluación.

Proyecto independiente de Ace707-dev basado en el trabajo de Toby Tomkinson, SDL2 y DXVK Native. Sin afiliación con Bethesda ni Obsidian.

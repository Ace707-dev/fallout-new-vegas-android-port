# Arquitectura y fuentes de verdad

| Capa | Dónde trabajar | Qué comprobar |
|---|---|---|
| Launcher | [LauncherActivity](../startup/LauncherActivity.java), [StartupActivity](../startup/StartupActivity.java) | Preferencias, modo elegido, variables de entorno y bibliotecas cargadas |
| Datos y sesiones | [PublicGame](../startup/PublicGame.java), [GameSession](../startup/GameSession.java), [PortableFiles](../startup/PortableFiles.java) | Carpeta pública, importación y reserva compartida por socket local para evitar dos juegos activos |
| Construcción | [Build-Native](../tools/Build-Native.ps1), [package](../startup/package.ps1) | Huellas de los módulos, compilación ARM64, DEX, manifiesto y firma |
| Runtime | [Parche contra Skyrim](../patches/new-vegas-runtime.patch) | SDL, entrada, audio, puentes Win32, D3D9 y DXVK. El parche contiene runtime/touch.cpp |
| Traducción | [Guardas](../tools/guard-runtime.py), [HotFunctions](../tools/optimize-hot.py) | Ejecutable x86 y DLL → C generado → biblioteca ARM64. Las direcciones invitadas son de 32 bits |
| Experimentos | [CPU26](../tools/build-phase2.py), [CPU27–29](../tools/build26-next.py), [CPU29](../tools/cpu29.py) | Inyección temporal por versión, contadores, recuperación de fuentes y biblioteca específica |
| Análisis | [Catálogo](../tools/function-map.py), [ranking](../tools/rank31.py) | Dirección x86, archivo generado, símbolo y confianza. Verificar con el decomp |

## Flujo de ejecución

El launcher configura la sesión y abre StartupActivity. SDL carga las bibliotecas nativas y el runtime prepara la memoria invitada. El código recompilado llama a los puentes de plataforma. La ruta gráfica conserva el motor de New Vegas, NiDX9Renderer, el puente D3D9 y DXVK sobre Vulkan. La fase 3.2 sustituye funciones puntuales. El renderizador completo sigue bajo investigación.

El botón de visibilidad se dibuja dentro del área de juego y corrige las coordenadas si hay franjas laterales. Al ocultar, suelta las entradas virtuales y cierra el teclado activo. El contador de rendimiento es independiente. Prueba con [touch-toggle.py](../tests/touch-toggle.py), que genera una prueba C++ a partir del touch.cpp parcheado. Ejecútala en una carpeta temporal vacía, porque escribe touch.cfg.

## Cómo introducir un cambio

Modifica la fuente versionada apropiada. Para cambios del runtime conserva el parche completo aplicable al upstream fijado y comprueba que el árbol de compilación refleja el mismo cambio. Para cambiar una inyección modifica el generador y añade una prueba. No edites una unidad generada como única copia del arreglo. Mantén explícitas las diferencias con el control y comprueba que el APK contiene la biblioteca que acabas de construir.

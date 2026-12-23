# Propuesta para v0.1.0-alpha.1

Estado del 16 de diciembre. Candidato privado instalado en Pixel 7. Sin publicación ni etiqueta creada.

## Entrega local

- Actualización de desarrollo (`../alpha-0.1.0/new-vegas-0.1.0-alpha.1-pixel-upgrade.apk`) para local.fnv.runtime y candidato independiente (`../alpha-0.1.0/new-vegas-0.1.0-alpha.1-arm64.apk`) para dev.ace707.fnv. Código de versión 1. El segundo requiere importar los archivos del juego. Ambos instalados sin iniciar el juego. Se verificaron las firmas, la igualdad de las bibliotecas y classes.dex y la ausencia de depuración en el candidato.
- Huellas SHA-256 (`../alpha-0.1.0/SHA256SUMS.txt`), archivo de fuentes (`../alpha-0.1.0/new-vegas-0.1.0-alpha.1-source.zip`), [borrador](../alpha-0.1.0/BORRADOR_GITHUB.md) e [instrucciones](../../../ALPHA.md). Conservar fuera del repositorio la carpeta alpha-signing, que usa DPAPI de la cuenta de Windows. Preparar respaldo independiente antes de distribuir.
- Respaldo previo del Pixel (`../alpha-backup/pixel7-4bf7ffeb06d7.tar`). Los 11 archivos mantuvieron sus huellas tras las dos instalaciones. En Windows pasaron 52 copias de partidas, comprobaciones del importador, exportación de diagnóstico y análisis de cierres. Los tests nativos se compilaron sin ejecutarlos en el dispositivo.
- Base 70700b0 con el parche del repositorio y compilación O2 HotFunctions sin ThinLTO ni MainProfile. Se regeneró el código del ejecutable con el mapa de funciones local y se reutilizaron las traducciones locales de las cuatro DLL. No se verificó el flujo completo desde los cinco binarios originales en una máquina limpia.

## Distribución

- [ ] Revisar permisos de redistribución y avisos para cada componente. El CMake local (`../../Skyrim_Android/android/app/jni/game/CMakeLists.txt#L40`) enlaza objetos generados a partir del ejecutable dentro de libmain.so. Pedir archivos de juego en el launcher no retira ese código. Si no se confirma autorización para el binario, distribuir las herramientas y cambios propios revisados para compilar localmente con la copia del usuario.
- [ ] Portar los cambios elegidos al [repositorio público](../../../README.md), revisar su diff y reproducir la compilación desde un clon limpio. Verificar que no dependan del árbol privado gen ni de rutas de el equipo. Excluir claves, datos de juego, registros y guardados.
- [x] Definir identificador, versión y firma propios del candidato. Verificar el manifiesto instalado sin depuración.
- [ ] Respaldar la clave de distribución de forma independiente y probar la migración de partidas y datos sin run-as.
- [ ] Desactivar perfiles FNVBatch, FNVDrawMap, trazas detalladas y experimentos por defecto. Probar la ruta original como referencia. Conservar símbolos de la compilación para diagnosticar cierres y permitir exportar registros sin ADB.

## Pruebas propuestas para el candidato final

- [ ] Instalar en limpio sin borrar la instalación de pruebas. Importar archivos en el launcher, probar archivos ausentes y cancelar y reanudar la importación.
- [ ] Probar partida nueva, guardar, salir, volver a abrir, cargar, exportar e importar un guardado. Comprobar actualización entre APK firmadas con la misma clave sin pérdida de datos.
- [ ] Diez cargas en frío del Save 16 y diez del Save 169. Registrar cierres y activaciones de FNVPortal. Revisar navegación de NPC y puertas tras la carga. La sesión 31560 por sí sola no valida la corrección.
- [ ] Dos sesiones de 30 minutos con exteriores, The Strip, interiores y transiciones, pausa, segundo plano y reanudación. Registrar FPS sostenidos, tiempos de cuadro y temperatura. Bloquear la publicación del candidato ante corrupción, pérdida de progreso o cierre reproducible en el recorrido.
- [ ] Publicar como versión preliminar con dispositivo y versión de juego probados, requisitos, limitaciones, instrucciones de respaldo, reporte de errores y SHA-256 de los artefactos publicados. Mantener otros dispositivos como no verificados.

# Inventario privado y recuperación

GitHub conserva fuentes, parches, pruebas y resúmenes. No es una copia completa de la máquina de desarrollo. Las rutas se expresan desde la raíz del repositorio.

| Material | Ubicación histórica | Si falta |
|---|---|---|
| Claves Android | `../new-vegas-local/apk-build/debug.keystore`, `.work/apk-build/debug.keystore`, `../new-vegas-local/alpha-signing/alpha.p12` | Comparar certificados por variante. Para actualizar la instalación se necesita su firma. Conservar también la contraseña de Alpha por separado |
| Juego y DLL | Copia legítima, ejecutable verificado en `../new-vegas-local/FalloutNV.exe.unpacked.exe` | Volver a proporcionar los archivos compatibles. No están en Git |
| Partidas | `/sdcard/New Vegas/port/save/Documents/My Games/FalloutNV/Saves`, exportaciones y respaldos locales | Recuperar de copia verificada. La prueba de Steam no garantiza una copia de la sesión actual |
| Decomp y SQLite | `../fnv_decomp` y `../new-vegas-local/function-map/functions.sqlite` | [Recrear catálogo](BUILD_FROM_SCRATCH.md). Sin los registros originales la selección puede cambiar |
| Entrenamiento | `../new-vegas-local/phases012/cpu27` con profraw y profdata | Conservar el perfil y la compilación asociada para CPU27/28. CPU29 funciona sin PGO |
| Mediciones | `../new-vegas-local/phases012/1797925549`, `diagnostics` y `fase31` bajo new-vegas-local | Los CSV públicos no contienen todos los registros originales |
| Binarios | `.work`, árboles experimentales, librerías y símbolos por revisión | Guardar las [APK de referencia](../PROJECT_STATUS.md), Alpha, variantes PGO y lector. Sin binarios coincidentes se dificulta simbolizar fallos históricos |
| Cambios locales | Port, árbol de Skyrim y decomp | Revisar en cada raíz `git status --short`, diferencias y archivos sin seguimiento. Una copia de Git remoto no conserva cambios locales |

## Antes de archivar

1. Hacer un respaldo privado en otra ubicación, incluyendo archivos ignorados pertinentes. Proteger credenciales, certificados, partidas y registros. Verificar que se pueda leer la copia y comparar SHA-256 por archivo.
2. Guardar las revisiones de Git, herramientas, parámetros de compilación, perfiles y bibliotecas correspondientes. Confirmar que los cambios del runtime estén reflejados en el parche.
3. Probar [compilación](BUILD_FROM_SCRATCH.md) en un entorno separado, instalación compatible y carga de una partida de prueba antes de retirar árboles que funcionan.
4. Si se solicita limpieza, recalcular tamaños y duplicados en ese momento. Conservar los archivos únicos. No borrar directorios completos de empaquetado porque también contienen claves. En una revisión anterior quedó sin copia idéntica la biblioteca de `.work/alpha1/cpu-e-build/game/libmain.so`.

Al regresar, abre [AGENTS.md](../AGENTS.md), recupera el material privado y compara las huellas. La prueba más útil es reproducir el control antes de modificar otra función.

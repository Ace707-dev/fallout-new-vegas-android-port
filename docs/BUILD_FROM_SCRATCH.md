# Compilación y recuperación en Windows

Hay dos rutas. La estándar permite compilar sin el catálogo de funciones ni PGO. Las experimentales CPU26 y CPU29 utilizan un segundo árbol y un índice SQLite. Los comandos siguientes describen la preparación del entorno. La reconstrucción completa en un clon limpio queda pendiente de validación.

## 1. Preparar la base

Usa PowerShell 7, Git, Python 3.11+, JDK 21, Android SDK 34, Build-Tools 35.0.0, NDK 27.1.12297006, CMake 3.22.1, Ninja y Platform-Tools. Sigue [README, sección 1](../README.md#1-building-on-windows) para clonar el port y Skyrim, aplicar el parche una sola vez y definir `$game`, `$exe` y `$jdk`. Ejecuta desde la raíz del port. Comprueba el código de salida de cada programa y detente ante un fallo.

- Skyrim Android fijado en `70700b03ac6ec44130383bbc1bfb225788449f09`. Usa el final de línea original para las fuentes. Si falla `git apply --check` comprueba la revisión y si el parche ya estaba aplicado.
- Steam 1.4.0.525. Ejecutable desempaquetado con SHA-256 `19406942e48724d797300c4ea6be9ac69a32f670b8c35db09279a2258422739f`. El repositorio no lo proporciona. Usa binkw32.dll, libvorbis.dll, libvorbisfile.dll y d3dx9_38.dll de 32 bits. Para esta última existe `-D3dxDll`.
- El paquete estándar ocupa `local.fnv.runtime`, el mismo identificador de CPU29. No lo instales sobre CPU29 si deseas conservar ambas.

```powershell
$sdk = "$env:LOCALAPPDATA\Android\Sdk"
.\tools\Build-Native.ps1 -GameDir $game -UnpackedExe $exe -Sdk $sdk -Optimization O2 -CpuMode HotFunctions
.\startup\package.ps1 -Jdk $jdk -Sdk $sdk
```

Salida estándar en `.work/new-vegas-startup.apk`. Para una candidata firmada consulta [ALPHA.md](../ALPHA.md). El launcher Android necesita los [archivos de juego](../README.md#game-files-you-need) y acceso a la carpeta pública.

## 2. Preparar alpha1 para experimentos

Si ya existe un árbol funcional, comprueba sus rutas y pasa a la sección 3. Evita copiar build.ninja o CMakeCache.txt entre máquinas. El siguiente ejemplo parte de la base anterior y crea un árbol nuevo, separado de la compilación estándar. Conserva los originales en caso de error.

```powershell
if (Test-Path .work/alpha1) { throw 'Revisar el árbol existente antes de continuar' }
$tree = (New-Item -ItemType Directory .work/alpha1).FullName
Copy-Item .work/gen "$tree/gen" -Recurse
git clone https://github.com/ttom795/Skyrim_Android.git "$tree/Skyrim_Android"
git -C "$tree/Skyrim_Android" checkout --detach 70700b03ac6ec44130383bbc1bfb225788449f09
$patch = (Resolve-Path patches/new-vegas-runtime.patch).Path
git -C "$tree/Skyrim_Android" apply --check $patch
git -C "$tree/Skyrim_Android" apply $patch
$bin = "$sdk/cmake/3.22.1/bin"
& "$bin/cmake.exe" -S "$tree/Skyrim_Android/android/app/jni" -B "$tree/build" -G Ninja `
  "-DCMAKE_MAKE_PROGRAM=$bin/ninja.exe" "-DCMAKE_TOOLCHAIN_FILE=$sdk/ndk/27.1.12297006/build/cmake/android.toolchain.cmake" `
  -DANDROID_ABI=arm64-v8a -DANDROID_PLATFORM=android-28 -DANDROID_STL=c++_shared -DCMAKE_BUILD_TYPE=Release `
  "-DLB_NEW_VEGAS_GEN_DIR=$tree/gen" -DLB_GEN_OPT=-O2 -DLB_GEN_JOBS=2 -DLB_NV_LOW_OVERHEAD=ON -DLB_NV_MAIN_PROFILE=OFF
& "$bin/cmake.exe" --build "$tree/build" --target main --parallel 3
```

## 3. Dependencias experimentales

Reutiliza las dependencias que ya estén en estas revisiones. Para una máquina nueva, desde la raíz del port, ejecuta lo siguiente.

```powershell
git clone --depth 1 --branch v0.22 https://github.com/zeux/meshoptimizer.git .work/meshoptimizer
git -C .work/meshoptimizer rev-parse HEAD
git clone https://github.com/momusdigital/fnv_decomp.git ../fnv_decomp
git -C ../fnv_decomp checkout --detach 091be58e3187654bc499bb8827dd26da43e92f06
Get-FileHash ../fnv_decomp/build/units.json
```

Se usó meshoptimizer `4affad044571506a5724c9a6f15424f43e86f731` y units.json `c2a4cb73a34d2028b8509977111f1cb21981e846152425445c1397972156919d`. Verifica el SHA de los archivos antes de atribuir diferencias a un cambio de código.

Para repetir el perfilado histórico conserva `../new-vegas-local/function-map/functions.sqlite`. Si no existe, coloca el ejecutable verificado en `../new-vegas-local/FalloutNV.exe.unpacked.exe` y sigue [function-map.md](../tools/function-map.md). Generar el catálogo lee registros locales y reemplaza el índice de destino. Usa `--out` en una carpeta distinta y pasa `--db` al constructor si necesitas conservar otro índice.

```powershell
python -X utf8 -B tools/function-map.py
python -X utf8 -B tests/function-map-check.py ../new-vegas-local/function-map
```

El catálogo histórico escaneó 449 registros. El digest de exe_table.c y exe_00.c a exe_63.c en orden es `85f5cedb0b54ade7f4deec0de04ff5d3d9bfc65aa4fe2257544388274c277059`. El constructor compara ese conjunto con su SQLite. Si difiere, revisa entradas, HotFunctions, guardas, finales de línea y restauración. El CSV público no reemplaza SQLite. Sin muestras históricas pueden cambiar los objetivos del perfilador. Compara phase5-build/targets.json con [los 32 objetivos históricos](reference/cpu26-targets.json) antes de comparar cifras.

## 4. Compilar y empaquetar

Ejecuta una variante por vez. Cada constructor modifica temporalmente el árbol, guarda sus bibliotecas y recompila la base al salir. Espera al final y verifica el código de salida. Para SDK fuera de la ruta predeterminada, pasa `--ninja` a Python. No se necesita el perfil PGO para CPU26 ni CPU29.

```powershell
$key = (Resolve-Path ../new-vegas-local/apk-build/debug.keystore).Path
$common = @{ Jdk=$jdk; Sdk=$sdk; Source='.work/alpha1/Skyrim_Android'; CacheExperiment=$true; Phase5=$true; KeyStore=$key }

python -X utf8 -B tools/build-phase2.py --phase5
if ($LASTEXITCODE) { throw 'Falló CPU26' }
.\startup\package.ps1 @common -Cpu26Side -NativeBuild .work/alpha1/phase5-build

python -X utf8 -B tools/build26-next.py --cpu29
if ($LASTEXITCODE) { throw 'Falló CPU29' }
.\startup\package.ps1 @common -NativeBuild .work/alpha1/cpu29
```

Para una instalación nueva sin la clave histórica, omite la línea de `$key` y la entrada `KeyStore`. Haz una copia privada de la clave de desarrollo que genere el empaquetador. Android exige el certificado correspondiente para actualizar una instalación existente.

## 5. Verificar antes de instalar

```powershell
$apk = '.work/new-vegas-cpu26-side-toggle.apk'
$bt = "$sdk/build-tools/35.0.0"
& "$bt/aapt2.exe" dump badging $apk | Select-String '^package:|^application-label:'
& "$jdk/bin/java.exe" -jar "$bt/lib/apksigner.jar" verify --print-certs $apk
& "$bt/zipalign.exe" -c -P 16 4 $apk
Get-FileHash $apk
```

Compara el paquete con [estado](../PROJECT_STATUS.md). Para CPU29 usa `.work/new-vegas-cpu29-ae.apk`. Respalda partidas y verifica la serie del Pixel antes de `adb -s $serial install -r $apk`. La actualización cierra la app de destino. No borres datos para arreglar conflictos de firma. Confirma el permiso de todos los archivos por aplicación y el modo en el launcher.

Para certificar reproducibilidad registra el commit, las versiones de herramientas, huellas de entradas, resultados de pruebas y primer arranque en una carpeta nueva, sin reutilizar los binarios de la instalación original.

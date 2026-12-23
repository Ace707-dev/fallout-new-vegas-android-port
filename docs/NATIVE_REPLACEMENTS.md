# Sustituciones ARM64 · fase 3.2

[Ranking de fase 3.1](research/fase31/FASE_3_1.md) · [100 candidatas](research/fase31/top100.csv) · [Hoja de ruta original](research/function-map/NATIVE_REPLACEMENT_ROADMAP.md)

El índice contiene 92.770 funciones. El perfil PGO cubrió 13 de 64 módulos y detectó 6.788 funciones activas. De ellas 6.737 tienen un ancla verificada en el decomp, 34 tienen archivo y 17 carecen de símbolo. La dirección invitada es el identificador principal. Verifica cuerpo y llamadores incluso si el nombre parece preciso.

| Modo acumulativo | Entrada x86 | Prueba mínima |
|---|---|---|
| A | Control con guardas de CPU28, W0 sin PGO | Contadores activos, cero usos de las sustituciones CPU29 |
| B | 416870 y 439EF0 | Asignación y resta de vectores. Aliasing, NaN, infinito, pila y registros |
| C | A7F3F0 | Unión de esferas. Igualdad, contención y separación. Conservar la raíz del motor |
| D | AA6DB0 | Primer 0xFFFF en la tabla del asignador. Solo sitio con retorno AA6ACE bajo bloqueo. NEON de ocho valores y cola escalar |
| E | A5DBE0 | Bucle de hijos visibles. Releer la lista después de A59E00 y continuar desde el índice actual ante fallback |

La [inyección](../tools/cpu29.py) usa [vectores y muestreo](../tools/nv29.h), [esferas y memoria](../tools/nv29_math.h), [visibilidad](../tools/nv29_visible.h) y [salida](../tools/nv29_report.h). La frecuencia de un bloque no equivale a entradas a la función. En D, 7.087.631.686 ejecuciones del bloque frente a 4.753.592 entradas explican por qué se priorizó la búsqueda. No predicen el ahorro.

## Para añadir una candidata

1. Consultar la dirección en [functions.csv](research/function-map/functions.csv). Localizar el marcador en el decomp y la implementación en exe_NN.c. Revisar pila, registros, flags, x87, límites, escritura, concurrencia y efectos de callbacks.
2. Medir primero en la ruta original. Registrar llamadas por cuadro, coste propio si es posible y oportunidades reales de sustitución. Evitar doble conteo de llamadas anidadas.
3. Añadir una opción reversible. Probar casos límite y resultados contra el original. Con efectos externos, evitar ejecutar dos veces. Un rango plausible no garantiza que el objeto siga vivo.
4. Mantener la implementación anterior para entradas no válidas. Ante una discrepancia desactivar solo la ruta afectada. Probar esa condición deliberadamente.
5. Comparar el modo nuevo con el anterior bajo [condiciones constantes](BENCHMARK_PROTOCOL.md). Exigir corrección visual y estabilidad antes de activar por defecto.

## Pruebas aisladas

[Generador CPU29](../tests/cpu29-check.py) y [protocolo detallado](../tools/cpu29.md). El ensayo de referencia ejecutó 20.000 casos por función y 4.560 casos adicionales de búsqueda. La raíz y el despacho se simularon. Desde PowerShell 7 con el árbol restaurado y `$sdk` definido:

```powershell
$a = '.work/alpha1'
$bin = "$sdk/ndk/27.1.12297006/toolchains/llvm/prebuilt/windows-x86_64/bin"
python -B tests/cpu29-check.py "$a/gen" | Set-Content -Encoding utf8NoBOM "$a/test29.c"
& "$bin/clang.exe" --target=aarch64-linux-android28 -O2 -fno-strict-aliasing -fwrapv -fsigned-char -I "$a/Skyrim_Android/runtime" -I "$a/gen" -I tools "$a/test29.c" -o "$a/test29" -lm
python -B tests/touch-toggle.py "$a/Skyrim_Android/runtime/touch.cpp" | Set-Content -Encoding utf8NoBOM "$a/toggle.cpp"
& "$bin/clang++.exe" --target=aarch64-linux-android28 -static-libstdc++ -O2 -I "$a/Skyrim_Android/android/app/jni/SDL2/include" "$a/toggle.cpp" -o "$a/toggle-test"
```

Tras seleccionar el dispositivo, crea un directorio temporal vacío con `adb -s $serial shell mktemp -d /data/local/tmp/fnv.XXXXXX`. Copia los binarios con adb push, entra en esa carpeta, dales permiso de ejecución y ejecuta cada prueba. Comprueba salida PASS y estado cero. No uses la carpeta de guardados.

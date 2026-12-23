# Prueba reproducible · Camp McCarran

## Antes de empezar

Selecciona el Pixel correcto. Puede haber un reloj u otro teléfono conectado. Usa una terminal PowerShell desde la raíz. La aplicación independiente cambió de identificador. Los scripts históricos con `local.fnv.runtime` fijo atribuirían la actividad de CPU26 al proceso equivocado.

```powershell
adb devices -l
$serial = Read-Host 'Serie del Pixel en adb devices'
adb -s $serial shell getprop ro.product.model
$pkg = 'local.fnv.runtime'  # CPU29. Para CPU26 independiente usa local.fnv.cpu26
adb -s $serial shell dumpsys package $pkg | Select-String 'versionName|versionCode'
adb -s $serial shell cmd appops get $pkg MANAGE_EXTERNAL_STORAGE
adb -s $serial shell pidof $pkg
```

Un PID vacío indica que el proceso de juego seleccionado no está activo. El launcher corre en otro proceso. Respaldar partidas antes de instalar. Comprobar la APK con [estado](../PROJECT_STATUS.md) si se reutilizó un número de versión.

## Diseño propuesto

1. Pixel 7, mismo guardado y punto de Camp McCarran, misma dirección de cámara, 720p, límite de 30 FPS, brillo fijo, mismos ajustes y visibilidad de controles. Registrar batería, temperatura inicial, carga por cable y refrigeración. Preferir ADB inalámbrico sin carga y sin refrigerador. Separar The Strip y las pruebas mirando al suelo.
2. Para repetir CPU26 elegir W → «Control sin cambios de W» (0). Para el barrido histórico elegir «Comparar W automáticamente» (255), esperar tres ventanas activas y los once bloques. [Secuencia y criterios](../tools/nv_sweep.h).
3. En CPU29 empezar con A. Cargar la escena, anotar la hora tras estabilizarse y mantener la cámara fija. Tomar intervalos al inicio y a 5, 10 y 15 minutos si es posible. Salir al launcher, dejar enfriar y repetir con B, C, D y E. Repetir A al final. Usar otro orden en una segunda ronda para detectar sesgo térmico. Los modos de CPU29 se cambian manualmente.
4. Separar los recorridos y las transiciones de esta medición. Registrar la hora de pausas y cambios. Si hay un cierre, preservar la sesión antes del siguiente arranque.

## Recuperar registros

Los archivos de ambas apps se acumulan en la misma carpeta. Ejecutar este bloque por sesión. Comprobar la fecha y los identificadores internos antes de atribuir datos a una prueba. Los archivos opcionales dependen del modo y de la versión.

```powershell
$out = ".work/measurements/$pkg-$(Get-Date -Format yyyyMMdd-HHmmss)"
New-Item -ItemType Directory -Path $out -Force | Out-Null
$remote = '/sdcard/New Vegas/port'
adb -s $serial pull "$remote/log.txt" "$out/log.txt"
adb -s $serial pull "$remote/functions-v3.tsv" "$out/functions-v3.tsv"
adb -s $serial pull "$remote/cache-experiment.log" "$out/cache-experiment.log"
if ($pkg -eq 'local.fnv.runtime') {
    adb -s $serial pull "$remote/cpu29.tsv" "$out/cpu29.tsv"
    Get-Content "$out/cpu29.tsv" -Tail 5
}
adb -s $serial shell dumpsys battery | Set-Content "$out/battery.txt"
adb -s $serial shell dumpsys thermalservice | Set-Content "$out/thermal.txt"
adb -s $serial shell 'for p in /sys/devices/system/cpu/cpufreq/policy*; do echo $p; cat $p/scaling_cur_freq $p/scaling_max_freq; done' | Set-Content "$out/frequencies.txt"
Get-Content "$out/functions-v3.tsv" -Tail 12
```

Las temperaturas y frecuencias de estos comandos son instantáneas. Tomar otra muestra a cada intervalo y etiquetar el sensor. En el Pixel, policy4 agrupa los A78 y policy6 los X1. Distinguir frecuencia actual y tope. Si el teléfono deniega la lectura, marcar el dato como ausente.

## Procesar

Una ventana corresponde a 300 intervalos de presentación. Elegir los límites después de excluir menús, carga y pausas. Para el informe de rendimiento se requiere el SQLite del [catálogo](../tools/function-map.md).

```powershell
$sid = Read-Host 'Sesión del juego'
$first = Read-Host 'Primera ventana jugable'
$last = Read-Host 'Última ventana jugable'
python -X utf8 -B tools/phase3-report.py "$out/functions-v3.tsv" --session $sid --first $first --last $last --out "$out/report"
if ($pkg -eq 'local.fnv.runtime') {
    python -X utf8 -B tools/report29.py "$out/cpu29.tsv" --first $first --last $last
}
```

Para CPU29, functions-v3 puede mostrar W, la base común. Identifica A–E en cpu29.tsv usando la misma sesión y ventana. report29 agrupa todas las sesiones por separado y rechaza filas incompletas o duplicadas. Si el último bloque está a medio escribir, repite la copia. Guarda el original.

Para el barrido automático de CPU26, copia además `native-w.tsv`, `visibility-v4.tsv` y `sweep26.tsv` en `$out` mediante adb pull y ejecuta `python -X utf8 -B tools/compare26.py $out`. Genera comparison.csv. sensors.csv es opcional. Si usas [pixel26.sh](../tools/pixel26.sh), adapta las referencias al paquete en una copia local antes de medir la versión independiente. Ese script depende del barrido y no sirve para identificar sesiones CPU29.

## Resultado mínimo

| APK y modo | Escena y minutos | Sesión y ventanas | FPS | CPU ms/cuadro | p95 ms | A78/X1 MHz | Sensor y °C | W en descarga | Errores |
|---|---|---|---|---|---|---|---|---|---|
| — | — | — | — | — | — | — | — | — | — |

Comparar ventanas de control equivalentes en report/windows.csv. En CPU29 incluir native/calls, fallback, checks, mismatch, partial y off por ruta. Ante discrepancias o defectos visuales, investigar antes de promover el modo. [Interpretación y referencia](PERFORMANCE.md).

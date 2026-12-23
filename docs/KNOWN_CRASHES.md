# Cierres, protección y diagnóstico

## Antes de volver a abrir el juego

Copia los archivos a una carpeta local distinta por incidencia. Ambos paquetes escriben en el mismo directorio. Usa `$serial` y `$pkg` del [protocolo](BENCHMARK_PROTOCOL.md). Los logs podrían contener información personal.

```powershell
$dir = ".work/incidents/$pkg-$(Get-Date -Format yyyyMMdd-HHmmss)"
New-Item -ItemType Directory -Force $dir | Out-Null
$remote = '/sdcard/New Vegas/port'
adb -s $serial pull "$remote/log.txt" "$dir/log.txt"
adb -s $serial pull "$remote/log.previous.txt" "$dir/log.previous.txt"
adb -s $serial pull "$remote/diagnostics/crashes" "$dir/crashes"
adb -s $serial logcat -b crash -d | Set-Content "$dir/android-crash.txt"
adb -s $serial shell dumpsys activity exit-info $pkg | Set-Content "$dir/exit-info.txt"
python -X utf8 -B tools/crash_report.py --decomp ../fnv_decomp --out "$dir/report" $dir
```

Puede faltar el archivo anterior o el historial circular en el primer arranque. El runtime también puede archivar al siguiente inicio. Revisa la fecha y el paquete antes de atribuir un incidente. Añade `--generated` solo si tienes tablas compatibles con el binario. Para CPU26 en adelante revisa también [diagnose26.py](../tools/diagnose26.py) y la huella de la APK. Conserva símbolos y biblioteca exacta si necesitas resolver offsets ARM64.

## Qué diferenciar

| Contexto | Evidencia o protección | Reproducción |
|---|---|---|
| CPU25, navegación | Dirección 0x131 derivada de 0x2d y llamada virtual a cero en otra pila. [CPU26](../tools/phases012.md) filtra casos concretos | Dejar al personaje quieto y observar patrullas. Registrar actividad y repetición, sin asumir causalidad |
| CPU27, McCarran | Tres cierres con W0. [CPU28](../tools/cpu28.md) añade protecciones del grafo de portales y modelos de carga, también usadas por CPU29 | Viaje rápido y acceso a la zona por separado. Comparar A/B de CPU28 si se necesita aislar PGO |
| COM, superficies y referencias | [Historial](research/diagnostics/crashes.md) y [referencias](research/diagnostics/NI_REFERENCIAS.md). Una pila de liberación no identifica por sí sola al propietario que invalidó el objeto | Registrar creación, ID, propietario y última liberación antes de ampliar una guarda |
| CPU29 | Divergencias o ruta deshabilitada en cpu29.tsv | Retroceder un modo, repetir y aislar la función. Verificar que no se dupliquen llamadas a hijos |
| Salida sin marcador | Revisar exit-info, logcat y señales de memoria o terminación del sistema | Separar cierre nativo, salida manual, ANR y muerte del proceso por Android |

Registrar versión, modo, escena, acción, frecuencia de reproducción, hilo, primera función invitada, dirección de fallo y contexto previo. No sumar el desplazamiento de un binario ARM64 a una dirección x86. Las [pilas históricas](research/phases012/diagnosis.md) mezclan casos y no estiman la frecuencia actual.

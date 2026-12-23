# Mapa local de funciones de New Vegas

Desde la raíz del repositorio, con Python 3.10 o posterior, ejecutar

    python -X utf8 -B tools/function-map.py
    python -X utf8 -B tests/function-map-check.py ../new-vegas-local/function-map

El generador necesita el ejecutable Steam desempaquetado en `../new-vegas-local/FalloutNV.exe.unpacked.exe`, el código generado en `.work/alpha1/gen` y el decomp en `../fnv_decomp` con `build/units.json`. Las opciones `--local`, `--gen`, `--decomp` y `--out` aceptan otras rutas. Para actualizar solo las vistas a partir de SQLite usar `--export-only`. Repetir la generación completa al añadir registros.

Abrir `../new-vegas-local/function-map/index.html` sin servidor. Buscar por nombre, dirección virtual original, archivo fuente o archivo generado. Para llegar a una función directamente se puede agregar `#B9DAE0` a la URL. Los filtros afectan a la lista y los enlaces actualizan el detalle. Los resultados son locales e incluyen nombres de archivos de diagnóstico.

## Alcance y límites

- Cada fila de functions corresponde a una entrada de exe_table.c con definición. Quedan fuera DLL, funciones integradas por el compilador y entradas rechazadas. La tabla rejected conserva las razones disponibles.
- symbols conserva variantes y procedencia. La vista unmatched contiene direcciones del decomp sin entrada. Una coincidencia de dirección no garantiza el nombre. Los alias revisados y la confianza se indican por separado.
- dependencies conserva cada sitio de llamada. verified_e8 vale 1 si el destino coincide con la instrucción del ejecutable y NULL si no se verificó. Una discrepancia detiene la generación. Varias definiciones pueden compartir código. El visor agrupa por destino y omite del grafo los destinos desconocidos y externos.
- La complejidad alta incluye llamadas indirectas o más de 250 líneas, 25 ramas, 12 llamadas fijas o 32 escrituras TS. La media incluye las restantes con llamadas fijas o más de 50 líneas, 4 ramas o 6 escrituras TS. Las demás se clasifican como bajas. Estos umbrales sirven para revisión y no predicen tiempo ni seguridad.
- HOOKS inventaría manualmente las sustituciones y protecciones experimentales. Revisar esa lista al cambiar los modos. El estado recompilada indica ausencia de una marca conocida.
- Los logs de texto se buscan en la raíz de datos y en pixel-bench, apk-build, diagnostics y alpha-backup. Se agrupan bloques idénticos, ventanas por contenido y cierres por firma de crash_report cuando hay datos suficientes. copies conserva repeticiones y ventanas incompletas. La misma sesión y ventana puede aparecer con contenidos distintos.
- profiles distingue main de legacy. samples solo atribuye líneas con dirección f_ conocida. Las métricas de ventanas representan las etapas y rutas declaradas en RENDER, STAGES y ROUTES. Los tiempos de etapas son estimaciones inclusivas ajustadas por coste del reloj. No sumar tiempos ni confundir frecuencia con coste.
- El primer marco reconocido no determina la causa de un cierre. Para revisar una firma abrir el archivo relativo a la raíz de datos en la línea indicada.

## Consultas SQLite

Seguir los sitios de llamada hacia la prueba de radio de luz y localizar cierres relacionados por retorno

    SELECT caller_name, gen_line, printf('%08X', return_pc), verified_e8
    FROM dependencies WHERE callee = 0xB9DAE0;

    SELECT signal, log, line FROM crashes WHERE return_pc = 0xB9DAFB;

Seleccionar funciones con fuente, frecuentes en el hilo principal y sin llamadas indirectas

    SELECT hex, name, confidence, complexity, count(DISTINCT id) AS bloques
    FROM samples JOIN profiles USING(id) JOIN functions USING(addr)
    WHERE profiles.scope = 'main' AND status = 'recompilada'
      AND source IS NOT NULL AND indirect_sites = 0
    GROUP BY addr ORDER BY bloques DESC LIMIT 20;

Para decidir un reemplazo medir tiempo propio y llamadas por cuadro en la misma escena y a temperatura comparable. Validar los resultados numéricos y efectos sobre memoria antes de habilitar una ruta nativa.

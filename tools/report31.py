"""Readable recommendations for the phase 3.1 report."""
import html,json,csv
from pathlib import Path
from collections import Counter
notes={
'416870':('Asignar tres componentes','Especializar la escritura de tres float y el retorno de this. Validar x87, destinos solapados y pila. Ya hay ajustes en C.'),
'439EF0':('Resta de NiPoint3','Fusionar las tres restas con la escritura de salida. Comprobar alias entre operandos, retorno, redondeo y registros.'),
'A7F3F0':('NiBound::Merge','Probar primero contención y centros coincidentes. Comparar el radio y el centro finales, incluidos casos de tangencia.'),
'AA6DB0':('Buscar página libre','Buscar el primer uint16 igual a 0xFFFF, en orden y sin rebasar el final. Verificar índices, cola escalar, ausencia y bloqueo del llamador.'),
'A5DBE0':('NiNode::OnVisible','Recorrer hijos no nulos y conservar orden, umbral de visibilidad y llamadas a Cull. Separar coste propio del de los hijos.'),
'559450':('Leer la palabra apuntada','Integrar la lectura en llamadas directas verificadas. No asumir el tipo del objeto por el nombre del símbolo. Mantener el orden de memoria.'),
'44B8D0':('Iteración bajo bloqueo','Medir primero recorridos y esperas por separado. Mantener la sección crítica y el orden de reintentos.'),
'A59E00':('NiAVObject::OnVisible','Probar únicamente el filtro de visibilidad y mantener la llamada virtual. El tiempo inclusivo puede contar el subárbol varias veces.'),
'A1E380':('Buscar en BSMapBase','Aislar la búsqueda en una cadena de colisiones. Respetar hash, igualdad virtual y salida en caso de fallo.'),
'44DEC0':('Leer sin el bit inferior','Integrar la lectura y la máscara en los llamadores. No cambiar el protocolo de punteros marcados.'),
'44E550':('Iterar LockFreeMap','Medir las lecturas de la tabla y comprobar reintentos bajo contención. No elidir operaciones atómicas ni liberaciones.'),
'43F8D0':('Producto NiMatrix3','Comparar escalar y NEON conservando el orden de cada producto y suma. Verificar alias y posición del búfer de retorno.'),
'40FE80':('Consultar bit de tipo extra','Resolver índice y máscara en una sola ruta. Probar el último índice válido y el primer valor fuera de rango.'),
'B9A120':('Avanzar pase de renderizado','Cronometrar la selección de pase separada de los dibujos. Preservar orden de la cola y cambios de estado.'),
'40EB10':('Comparación FloatEQ','Conservar tolerancia y comparación estricta. Probar valores a ambos lados del umbral, ceros y NaN.'),
'A86530':('NiScreenLODData::UpdateScreenBound','Validar el límite proyectado y las transiciones de nivel de detalle antes de sustituir los cálculos.'),
'A5DD70':('NiNode::UpdateDownwardPass','Aislar bucle de hijos y distinguir tiempo exclusivo de recursión. Mantener actualizaciones de controladores y límites.'),
'44EE20':('Dirección de elemento','Integrar base e índice por cuatro en un llamador verificado. Conservar aritmética de 32 bits.'),
'AA6AA0':('MemoryPool::Allocate','Medir primero la búsqueda en AA6DB0 dentro del bloqueo. No alterar la lista libre ni la vida útil de las páginas.'),
'AA1360':('NiStricmp','Comparar byte a byte hasta el terminador. Validar conversión de mayúsculas, bytes altos y límites de página.'),
'425FD0':('TESObjectCELL::IsCellInterior','Integrar la lectura del indicador de interior, sin conservar su valor entre cargas de celdas.'),
'B994F0':('BSBatchRenderer::RenderPassImmediately','Medir preparación de estado por separado. Conservar orden de dibujo y restauración del estado al salir.'),
'A68BF0':('NiAVObject::UpdateWorldLoc','Validar transformaciones con y sin padre. Comparar posición final y estado de actualización de la escena.'),
'457990':('Magnitud de NiPoint3','Probar suma de cuadrados y raíz respetando precisión, ceros y valores no finitos.'),
'439F50':('Columna de NiMatrix3','Comprobar índice de columna y alias. No leer una cuarta componente fuera de la matriz.'),
'452DC0':('Construir NiPoint2','Copiar las dos componentes en orden y comprobar el puntero devuelto y el avance de la pila.'),
'414430':('Construir NiColorA','Verificar orden de canales, alfa, representación float y retorno del constructor.'),
'44D5C0':('Interfaz local por hilo','Conservar la inicialización por hilo. No compartir un resultado entre trabajadores.'),
'44DDC0':('Lectura de miembro','Integrar en llamadores directos solo si se verifica el desplazamiento. El nombre reconstruido es ambiguo.'),
'436AA0':('Dirección de subobjeto','Integrar la suma del desplazamiento, sin desreferenciar ni asumir el tipo de los demás llamadores.'),
'905330':('Eliminar nodo coincidente','Verificar lista vacía y eliminación del primer y último nodo. Conservar la secuencia de liberaciones.')}
def annotate(r):
    key=r['hex'][2:]
    label,note=notes.get(key,(r['nombre'],''))
    if len(label)>58:label=label[:55]+'…'
    if not note:
        if r['riesgo']=='alto':note='Separar el trabajo local de llamadas externas. Comparar orden de efectos y destinos antes de sustituir.'
        elif r['bucle']>1.2:note='Medir iteraciones por entrada. Conservar la condición de salida, límites y orden del recorrido.'
        elif r['directas']:note='Medir el trabajo local sin sumar el de sus dependencias. Verificar registros, pila y valor de retorno.'
        elif r['ramas']:note='Comparar cada rama con la ruta original y verificar flags, límites y valor de retorno.'
        else:note='Integrar en sitios directos comprobados. Comparar registros de salida, memoria afectada y puntero de pila.'
    kind='Integrar' if r['lineas']<=21 and not r['indirectas'] else 'Función'
    if r['riesgo']=='alto':kind='Investigar'
    if key in ('A5DBE0','A7F3F0','AA6DB0','439EF0','416870'):kind='Piloto'
    r.update(etiqueta=label,accion=kind,prueba=note)


def emit(top,rows,out,frames,nh):
    fmt=lambda v:f'{v:,}'.replace(',','.')
    total=sum(r['llamadas'] for r in rows)
    selected=sum(r['llamadas'] for r in top)
    eligible=sum(r['rango'] is not None for r in rows)
    verified=sum(bool(r['linea']) for r in rows)
    missing=sum(not r['fuente'] for r in rows)
    summary=json.loads((out/'summary.json').read_text())
    assert len(top)==len({r['hex'] for r in top})==100 and all(r['linea'] and r['prueba'] for r in top)
    lines=[f"""# Fase 3.1 · Prioridades ARM64 para Fallout New Vegas

[Explorador interactivo](index.html) · [100 candidatas](top100.csv) · [6.788 funciones activas](activas.csv)

## Decisión propuesta

Medir primero **MemoryPool::GetFreePageIndex** (0x00AA6DB0, puesto 6). En la captura tiene 4.753.592 entradas y un bloque con 7.087.631.686 ejecuciones. Son unas 1.491 ejecuciones de ese bloque por entrada, no 1.491 llamadas a la función. La implementación busca el primer 0xFFFF en palabras de 16 bits. El C recompilado lee la base en +0x48 y el límite en +0x4C. El único llamador directo identificado es MemoryPool::Allocate (0x00AA6AA0, retorno 0x00AA6ACE). Este último aparece en 230 de 231 perfiles históricos del hilo principal. La búsqueda en sí no aparece entre las funciones destacadas de esos perfiles. No atribuirle el tiempo del asignador.

1. Medir en la versión de control iteraciones, llamadas y nanosegundos propios por hilo. Separar carga, pausa, juego fijo y transición de celdas.
2. Comparar una búsqueda escalar nativa y una NEON de ocho palabras con cola escalar. Mantener el bloqueo del llamador. Validar índice inicial, último índice, coincidencias múltiples, ausencia, longitud cero y fin de página. No leer más allá del límite. Comprobar que la memoria permanece estable antes de ampliar el ancho de lectura.
3. Validar contra el original en entradas idénticas, comparar registros y devolver 0xFFFFFFFF cuando no hay coincidencia. Si los datos cambian durante la consulta, descartar la comparación. Conservar la ruta original ante discrepancias.
4. Siguiente lote recomendado por facilidad de prueba: 00416870, 00439EF0 y 00A7F3F0. Medir SetComponents y la resta por separado y en conjunto para no duplicar el ahorro de llamadas anidadas. Reservar NiNode::OnVisible para una prueba que mida el recorrido sin imputarle todo el trabajo de los hijos.

## Alcance

Se cruzaron {fmt(len(rows))} funciones activas de 12.792 entradas f_ en 13 de 64 módulos del juego Steam 1.4.0.525. {fmt(verified)} tienen ancla @fnv comprobada en el código, {len(rows)-verified-missing} solo archivo sin una línea inequívoca y {missing} no tienen símbolo. Se encontraron los 6.788 símbolos en la biblioteca ARM64 de control. Los nombres de la comunidad pueden describir solo uno de varios usos de una misma dirección. Primero verificar el cuerpo y la convención de llamada.

La captura suma {fmt(total)} entradas. El top 100 reúne {fmt(selected)} ({100*selected/total:.1f} % de las entradas). Esta proporción no es tiempo de CPU ni ahorro previsto. LLVM registró también auxiliares del recompilador. El máximo de 23.126.953.770 corresponde a par8 en exe_35.c, fuera del universo f_.

Se tomó el perfil acumulado de la ventana 30 de CPU27. La columna posteriores resta la instantánea de juego de la ventana 4, sin mezclar las capturas. Incluye recorrido, combate, VATS y tiempo de pausa. No permite atribución por escena ni por hilo. Comparar pico_bloque con llamadas para identificar bucles. pico_posterior es el máximo de las diferencias de contadores homólogos. No sumar contadores de bloques como si fueran llamadas.

## Criterio de prioridad

Quedaron {fmt(eligible)} elegibles. Se apartaron las entradas sin ancla, protecciones y reemplazos existentes, rutas sensibles de sincronización, cuerpos triviales sin actividad significativa y funciones que conviene descomponer antes. activas.csv registra la primera causa de exclusión o el puesto entre todas las elegibles. No se excluyen por defecto los ajustes de C que todavía no sustituyen toda la función. El control ya ejecuta ARM64 generado. Aquí se evalúan implementaciones nativas directas que eviten parte de la emulación x86.

La puntuación es una heurística de ingeniería, sin unidades. Usa N entradas, D entradas posteriores, B máximo de bloque, S bytes del símbolo de CPU28 sin PGO, H perfiles históricos en los que aparece y C llamadores directos distintos. La escala logarítmica y los límites evitan que domine una sola función o un cuerpo enorme.

    trabajo = N × sqrt(min(S,1024)/64) + max(0,B−N)
    puntos = 5,5 × log10(1+trabajo) + 20 × ln(1+H)/ln(232)
           + 8 × D/N + min(9,3 × log2(max(1,B/N))) + 8 × min(1,C/10)
           − penalizaciones

indice_trabajo es el valor redondeado de trabajo, un indicador de carga relativa basado en actividad y tamaño estático. No representa ciclos, tiempo ni instrucciones dinámicas.

Se restan 6 puntos por riesgo medio y 16 por alto, 7 por más de 350 líneas, 3 por ajustes previos, 5 por símbolos menores de 80 bytes y 3 por identificación media. Riesgo alto incluye llamadas indirectas, sincronización, ciclo de vida o complejidad alta. Riesgo medio incluye llamadas directas, escrituras TS, múltiples ramas o historial en pilas. Hay excepciones por dirección tras revisar el decomp. El riesgo bajo aún requiere pruebas. La complejidad del mapa se calcula sobre el C generado. El contador de escrituras solo recoge TS8, TS16 y TS32. No es una prueba de pureza.

Los {nh} perfiles históricos del hilo principal proceden de varias sesiones del índice local. pct_si_aparece es la media porcentual solo cuando aparece. Para {sum(r['ms_inclusivos_cpu26'] is not None for r in top)} candidatas también hay una estimación inclusiva en el hilo de presentación de CPU26, control W=0 en Camp McCarran, ventanas 12–20 y 112–120, {frames} cuadros muestreados sin pérdidas declaradas. Se resta la calibración del reloj, se exigen al menos 20 muestras cronometradas y se extrapola por llamadas/cuadro. Las funciones anidadas y recursivas se solapan y pueden superar el tiempo de cuadro. No sumar ni usar como coste propio. Cuando falta una medición, la celda queda vacía. El tamaño del símbolo tampoco mide instrucciones ejecutadas.

## Clasificación completa

| Puesto | Dirección x86 | Función u operación | Llamadas | Complejidad | Riesgo | Estrategia | Puntos |
|---:|---|---|---:|---|---|---|---:|"""]
    for r in top:
        short=r['etiqueta'].replace('|','/').replace('<','&lt;')
        lines.append(f"| {r['rango']} | 0x{r['hex']} | {short} | {fmt(r['llamadas'])} | {r['complejidad']} | {r['riesgo']} | {r['accion']} | {r['puntos']:.2f} |")
    lines+=['','## Reproducción','','Desde la raíz del port ejecutar python -X utf8 -B tools/rank31.py con el árbol generado restaurado. El script lee el decomp, el índice SQLite, los perfiles de CPU27, la biblioteca de control CPU28 y los registros de CPU26. No altera el port ni el teléfono.','',f"Perfil SHA-256 \u0060{summary['hash']}\u0060",f"Control SHA-256 \u0060{summary['lib']}\u0060"]
    (out/'FASE_3_1.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
    render(top,out)


def render(top,out):
    def option(key):
        return ''.join('<option>'+s+'</option>' for s in sorted({r[key] for r in top}))
    body=[]
    for r in top:
        esc=html.escape
        addr=r['hex']
        name=esc(r['etiqueta'])
        num=lambda v:f'{v:,}'.replace(',','.')
        time=str(r['ms_inclusivos_cpu26']) if r['ms_inclusivos_cpu26'] else 'sin dato'
        path=esc(r['fuente'])
        label=esc(r['nombre'])
        body.append(f"""<tbody data-risk="{r['riesgo']}" data-action="{r['accion']}" data-pos="{r['rango']}" data-calls="{r['llamadas']}" data-loop="{r['bucle']}" data-hits="{r['perfiles_main']}">
<tr><td>{r['rango']:02}</td><td><button aria-expanded="false" aria-controls="d{addr}">{name}</button><small>0x{addr} · {r['accion']}</small></td><td>{num(r['llamadas'])}</td><td>{r['bucle']:.2f}×</td><td>{r['perfiles_main']}</td><td><span class="{r['riesgo']}">{r['riesgo']}</span></td><td>{r['puntos']:.2f}</td></tr>
<tr hidden id="d{addr}"><td colspan="7"><section><strong>{label}</strong><p>{esc(r['prueba'])}</p>
<p>Complejidad {r['complejidad']} · {r['lineas']} líneas de C · {r['ramas']} ramas · {r['directas']} llamadas directas y {r['indirectas']} indirectas en el código · {r['llamadores']} llamadores directos · {r['bytes_arm64']} bytes ARM64 · índice de trabajo {num(r['indice_trabajo'])}</p>
<p>{num(r['posteriores'])} entradas desde el primer perfil en partida · {num(r['pico_bloque'])} ejecuciones del bloque más activo · CPU26, ms inclusivos por cuadro ({r['muestras_cpu26']} muestras): {time}</p>
<small>{path} · línea {r['linea']} · {r['unidad']} · línea {r['linea_c']} · {r['estado']}</small></section></td></tr></tbody>""")
    page="""<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>New Vegas · Candidatas ARM64</title>
<style>
*{box-sizing:border-box}body{margin:0 auto;padding:30px 4%;max-width:1240px;color:#e5eceb;background:#111b21;font:16px/1.5 system-ui}header{color:#ffc577;font:bold 13px monospace;letter-spacing:2px}h1{font-size:clamp(26px,4vw,44px);margin:12px 0 6px;line-height:1.12}p{max-width:84ch;color:#bfcdcf;margin:10px 0}nav{display:flex;align-items:center;gap:12px;flex-wrap:wrap;margin:24px 0 12px}input,select{background:#1c2b33;color:white;border:1px solid #51656b;border-radius:6px;padding:10px;font:inherit}input{flex:1;min-width:160px}a,button{color:#93e2d9}a{margin-right:18px}button{cursor:pointer;text-align:left;font:bold 15px system-ui;background:none;border:none;padding:0;overflow-wrap:anywhere}button:hover{text-decoration:underline}button:before{content:'▸ ';color:#ffc577}button[aria-expanded=true]:before{content:'▾ '}small{display:block;color:#aabfc5;font:13px/1.65 monospace;overflow-wrap:anywhere}div{overflow:auto;max-height:65vh;border:1px solid #394b55;border-radius:8px}table{border-collapse:collapse;min-width:810px;width:100%;font-variant-numeric:tabular-nums}td,th{text-align:right;padding:10px 13px;border-bottom:1px solid #33434a}th{background:#29404a;position:sticky;top:0;font-size:14px}td:nth-child(2),th:nth-child(2){text-align:left;width:36%}td:first-child{color:#ffc577}tbody:hover{background:#192830}section{background:#20323b;padding:15px;text-align:left;overflow-wrap:anywhere;max-width:92vw}section p{max-width:none}span{border-radius:4px;padding:3px 7px;font-size:14px}.alto{background:#602d30}.medio{background:#58442c}.bajo{background:#175042}
</style><header>NEW VEGAS ANDROID &nbsp; / &nbsp; FASE 3.1 &nbsp; / &nbsp; PIXEL 7</header>
<h1>100 candidatas para ARM64</h1><p>6.788 funciones activas en 13 módulos. Selecciona una función para ver su fuente, las mediciones y la prueba recomendada.</p><a href="FASE_3_1.md">Método y prioridades</a><a href="top100.csv">Top 100 · CSV</a><a href="activas.csv">Todas · CSV</a>
<nav><input id="query" type="search" aria-label="Buscar" placeholder="Buscar función, archivo o dirección"><select id="risk" aria-label="Riesgo"><option value="">Todo riesgo</option>RISK</select><select id="action" aria-label="Estrategia"><option value="">Toda estrategia</option>ACTION</select><select id="sort" aria-label="Orden"><option value="pos">Por prioridad</option><option value="calls">Por llamadas</option><option value="loop">Por repetición</option><option value="hits">Por perfiles</option></select><b id="count" aria-live="polite">100 / 100</b></nav>
<div><table id="data"><thead><tr><th>#</th><th>Operación</th><th>Llamadas</th><th>Bloque / entrada</th><th>Perfiles</th><th>Riesgo</th><th>Puntos</th></tr></thead>ROWS</table></div>
<p>Bloque / entrada divide el máximo de un contador interno entre las entradas. Perfiles cuenta apariciones en 231 capturas históricas del hilo principal. Los puntos indican prioridad, sin equivalencia en FPS. Los tiempos inclusivos se solapan.</p>
<script>
const el=id=>document.getElementById(id), table=el('data'), rows=Array.from(table.tBodies);
for(const t of rows){const b=t.querySelector('button');b.onclick=()=>{const detail=t.rows[1];detail.hidden=!detail.hidden;b.setAttribute('aria-expanded',String(!detail.hidden))}}
function update(){const key=el('sort').value,r=el('risk').value,a=el('action').value,term=el('query').value.trim().toLowerCase();let n=0;
rows.sort((x,y)=>(key==='pos'?1:-1)*(x.dataset[key]-y.dataset[key])||x.dataset.pos-y.dataset.pos);
for(const t of rows){table.appendChild(t); t.hidden=!!((r&&r!==t.dataset.risk)||(a&&a!==t.dataset.action)||!t.textContent.toLowerCase().includes(term));if(!t.hidden)n++}el('count').textContent=n+' / 100'}
document.querySelectorAll('input,select').forEach(c=>c.oninput=update)
</script></html>"""
    (out/'index.html').write_text(page.replace('RISK',option('riesgo')).replace('ACTION',option('accion')).replace('ROWS',''.join(body)),encoding='utf8')

"""Rank CPU27 activity with explicit exclusions and risk penalties."""
import csv,math,re,json
from pathlib import Path
skip={
 0x439E90:'W64 implementada',0xA7FDD0:'W64 implementada',0xA694E0:'V parcial',
 0x401970:'referencias bajo diagnóstico',0x45CEC0:'protección CPU28',0x6C6200:'protección CPU28',
 0xA59C60:'protección CPU28',0x575D70:'protección CPU26',0x42FDA0:'protección CPU26',
 0x6D5490:'protección CPU26',0x9125B0:'protección CPU26',0x69AD00:'protección CPU25',
 0x40FCA0:'espera delegada',0x40FBE0:'stub',0x43B460:'atómica delegada',0x40FC90:'consulta al sistema',
 0x44D5B0:'consulta TLS',0xAA64D0:'entrada de hilo',0x40FBF0:'sincronización',0x40FBA0:'sincronización',
 0x44DE40:'uso de marcado compartido ambiguo',0x44E010:'marcado compartido',0x6ECBA0:'puntero etiquetado'}
def rank(r):
    k=int(r['hex'],16)
    n=r['llamadas'];p=r['pico_bloque'];h=r['perfiles_main']
    name=r['nombre'].lower()
    why=skip.get(k,'')
    if not why and r['estado'] not in ('recompilada','ajustada'):why=r['estado']
    if not r['linea']:why='sin ancla verificada'
    if not why and r['confianza']=='low':why='identificación débil'
    sync=re.search(r'lockfree|spinlock|atomic|interlocked|thread|mutex|criticalsection|semaphore|waitfor|tlsget|threadproc',name)
    life=re.search(r'nipointer|smartpointer|release|dealloc|destruct|delete|freememory|refcount|^(\?\?1|\?\?_g)|unload|removeall|heap|allocat|newobject|garbage|destroy|::~',name)
    if not why and (sync or life) and r['lineas']<24:why='envoltorio sensible'
    if not why and r['lineas']<=14 and not r['ramas'] and not r['directas'] and not r['indirectas']:why='demasiado trivial'
    if not why and r['lineas']>1100:why='descomponer primero'
    if not why and (r['indirectas']>=10 or r['directas']>48):why='demasiadas dependencias'
    if not why and max(n,p)<10000:why='actividad escasa'
    risk='alto' if sync or life or r['indirectas'] or r['complejidad']=='alta' else 'medio' if r['directas'] or r['escrituras'] or r['ramas']>2 or r['pilas_historicas'] or r['confianza']=='medium' else 'bajo'
    if k in (0xAA6DB0,0x559450,0x44DEC0,0x44DE20,0x44EE20,0x44DDC0):risk='medio'
    if k in (0x44E550,0x44B8D0,0xB49070):risk='alto'
    if k in (0x905330,0xA09080,0x6B94A0,0x411EC0):risk='alto'
    if why:risk='revisar'
    work=n*math.sqrt(min(1024,r['bytes_arm64'])/64)+max(0,p-n)
    score=55*math.log10(1+work)/10+20*math.log1p(h)/math.log1p(231)+8*r['posteriores']/n+min(9,3*math.log2(max(1,p/n)))+8*min(1,r['llamadores']/10)
    penalty={'alto':16,'medio':6,'bajo':0,'revisar':0}[risk]
    if r['lineas']>350:penalty+=7
    if r['estado']=='ajustada':penalty+=3
    if r['bytes_arm64']<80:penalty+=5
    if r['confianza']=='medium':penalty+=3
    r.update(indice_trabajo=round(work),riesgo=risk,puntos=round(score-penalty,2) if not why else None,exclusion=why,
             bucle=round(p/n,2),rango=None)
def publish(rows,out,frames,nh):
    assert nh==231
    for r in rows:rank(r)
    candidates=sorted((r for r in rows if not r['exclusion']),key=lambda r:(-r['puntos'],r['hex']))
    for i,r in enumerate(candidates,1):r['rango']=i
    top=candidates[:100]
    import runpy
    report=runpy.run_path(str(Path(__file__).with_name('report31.py')))
    for r in rows:
        if r.get('rango') and r['rango']<=100:report['annotate'](r)
        else:r.update(etiqueta='',accion='',prueba='')
    report['emit'](top,rows,out,frames,nh)
    for name,data in [('top100',top),('activas',rows)]:
        with (out/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(data[0]))
            w.writeheader();w.writerows(data)
    print(len(candidates),'eligible')
if __name__=='__main__':
    d=Path(__file__).resolve().parents[2]/'new-vegas-local/fase31'
    summary=json.loads((d/'summary.json').read_text())
    publish(json.loads((d/'evidence.json').read_text(encoding='utf8')),d,summary['frames'],summary['nh'])

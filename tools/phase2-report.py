"""Join complete Pixel profiling windows to the offline function map."""
import argparse
import csv
import sqlite3
from collections import defaultdict
from pathlib import Path

BASE=Path(__file__).resolve().parents[2]/'new-vegas-local'


def parse(text,light=False):
    windows={}
    pending=None
    skipped=0
    for line in text.splitlines():
        parts=line.split()
        if not parts:continue
        try:
            if parts[0]=='W':
                if pending:skipped+=1
                pending=None
                _,sid,w,mode,tid,duration,cpu,p95,n,lost,tick,heat,batt,mid,big,targets=parts
                key=(int(sid),int(w))
                info=list(map(int,(tid,duration,cpu,p95,n,lost,tick,heat,batt,mid,big,targets)))
                if info[1]<=0 or info[4] not in (0,6) or info[2]<0:raise ValueError()
                pending=(mode,info,[])
            elif parts[0]=='L' and pending and light:
                _,tid,addr,calls,timed,ns=parts
                record=(int(tid),int(addr,16),int(calls),int(timed),int(ns))
                if not pending[1][4] or min(record)<0 or record[3]>record[2]:
                    raise ValueError()
                pending[2].append(record)
            elif parts[0]=='F' and pending and not light:
                _,tid,addr,count,inc,own,outer=parts
                record=(int(tid),int(addr,16),int(count),int(inc),int(own),int(outer))
                if not pending[1][4] or not 0<=record[4]<=record[5]<=record[3] or record[2]<=0:
                    raise ValueError()
                pending[2].append(record)
            elif parts[0]=='E' and pending:
                if tuple(map(int,parts[1:]))!=key:raise ValueError()
                if key in windows and windows[key]!=pending:
                    raise RuntimeError(f'Conflicting records {key}')
                windows[key]=pending
                pending=None
            else:raise ValueError()
        except ValueError:
            skipped+=1
            pending=None
    return windows,skipped+int(pending is not None)


def save(out,name,header,rows):
    with (out/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(header.split())
        w.writerows(rows)


def report(windows,db,out,skip):
    out.mkdir(exist_ok=True,parents=True)
    lookup={}
    totals=defaultdict(lambda:[0]*6)
    denominators=defaultdict(int)
    timeline=[]
    detail=[]
    pairs=[]
    elapsed=defaultdict(float)
    controls={}
    for (sid,w),(mode,info,records) in sorted(windows.items()):
        main,duration,cpu,p95,n,lost,tick,heat,batt,mid,big,targets=info
        t=elapsed[sid]
        elapsed[sid]+=duration/1e9
        phase='inicio' if t<120 else 'sostenido' if t>=300 else 'intermedio'
        state='perfil' if n else 'control'
        groups=('total',phase,'térmico '+str(heat)) if heat>=0 else ('total',phase)
        fps=300e9/duration
        cost=cpu/300e6
        timeline.append([sid,w,mode,round(t,2),phase,state,round(fps,3),round(cost,4),p95/1e6,
                         heat if heat>=0 else '',batt/10 if batt>=0 else '',
                         mid/1000 if mid>0 else '',big/1000 if big>0 else '',n,lost,tick,targets,main])
        if not n:
            if (sid,w-1,mode) in controls:
                pf,pc=controls[sid,w-1,mode]
                pairs.append([sid,mode,w-1,w,round(pf-fps,3),round(pc-cost,4)])
            continue
        controls[sid,w,mode]=fps,cost
        for tid,a,c,inc,own,outer in records:
            if a not in lookup:
                lookup[a]=db.execute('SELECT hex,name,complexity,status,source,source_line FROM functions WHERE addr=?',(a,)).fetchone()
                if not lookup[a]:raise ValueError(f'Unknown address {a:X}')
            corrected=max(0,own-c*tick)
            role='present' if tid==main else 'worker'
            detail.append([sid,w,mode,tid,role,*lookup[a][:2],c/n,inc/n/1e6,own/n/1e6,
                           corrected/n/1e6,outer/n/1e6,lost])
            if lost:continue
            for group in groups:
                k=(sid,mode,group,a)
                row=totals[k]
                for i,value in enumerate([c,inc,own,corrected,outer,corrected if tid==main else 0]):
                    row[i]+=value
        if not lost:
            for group in groups:denominators[sid,mode,group]+=n
    ranking=[]
    for (sid,mode,phase,a),(c,inc,own,net,outer,main) in totals.items():
        n=denominators[sid,mode,phase]
        ranking.append([sid,mode,phase,*lookup[a],n,round(c/n,3),
                        *[round(x/n/1e6,6) for x in (net,main,own,inc,outer)],
                        'revisar ruido' if net<own*0.5 or not own else 'medir A/B'])
    ranking.sort(key=lambda r:(r[0],r[1],r[2],-r[12],-r[11]))
    save(out,'windows.csv','session window mode start_s phase type fps process_cpu_ms_frame p95_ms thermal_status battery_C policy4_MHz policy6_MHz samples dropped clock_ns targets present_tid',timeline)
    save(out,'threads.csv','session window mode tid role address function calls_frame inclusive_ms_frame self_raw_ms_frame self_est_ms_frame outer_ms_frame dropped',detail)
    save(out,'ranking.csv','session mode phase address function complexity status source line frames calls_frame self_est_ms_frame present_est_ms_frame self_raw_ms_frame inclusive_ms_frame outer_ms_frame quality',ranking)
    save(out,'pairs.csv','session mode sampled_window control_window delta_fps delta_cpu_ms_frame',pairs)
    md=['# Perfil de CPU por función','',
        f'{len(timeline)} ventanas completas · {len(pairs)} pares · {skip} incidencias de lectura.',
        '', 'La prioridad usa el tiempo propio estimado del hilo de presentación. Los tiempos se expresan en ms por cuadro muestreado. Las ventanas con pérdidas quedan fuera de la clasificación.',
        '', 'Inicio cubre los primeros 120 segundos registrados. Sostenido empieza a los 300 segundos. Consultar el estado térmico en windows.csv antes de interpretar esas etapas.',
        '', 'Las diferencias de pairs.csv son perfil menos control. Cambiar de escena o cargar una partida puede alterar la comparación.',
        '']
    md+=['## Comparación por periodo y estado térmico de Android','',
         'Solo las ventanas de control aportan FPS y CPU a esta tabla. El estado térmico es el observado al cerrar la ventana.','',
         '| Sesión | Modo | Periodo | Estado | Ventanas | FPS | CPU ms/cuadro | Batería °C |',
         '|---|---|---|---|---:|---:|---:|---:|']
    by_heat=defaultdict(list)
    for row in timeline:
        if row[5]=='control':
            by_heat[row[0],row[2],row[4],row[9]].append(row)
    for (sid,mode,period,heat),items in by_heat.items():
        fps=len(items)/sum(1/r[6] for r in items if r[6]) if all(r[6] for r in items) else 0
        cpu=sum(r[7] for r in items)/len(items)
        temp=[r[10] for r in items if r[10]!='']
        battery=round(sum(temp)/len(temp),1) if temp else 's/d'
        md.append(f'| {sid} | {mode} | {period} | {heat} | {len(items)} | {fps:.2f} | {cpu:.2f} | {battery} |')
    md.append('')
    for sid,mode,group in sorted(denominators):
        md+= [f'## {sid} · {mode} · {group}', '',
              '| Dirección | Función | Llamadas/cuadro | Propio | Presentación | Calidad |',
              '|---|---|---:|---:|---:|---|']
        for row in [r for r in ranking if r[:3]==[sid,mode,group]][:12]:
            md.append(f'| {row[3]} | {row[4].replace("|","/")} | {row[10]} | {row[11]} | {row[12]} | {row[-1]} |')
        md.append('')
    (out/'report.md').write_text('\n'.join(md),encoding='utf8')
    print(out/'report.md',len(timeline),'windows',len(detail),'rows',skip,'skipped')


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('file',type=Path)
    ap.add_argument('--db',type=Path,default=BASE/'function-map/functions.sqlite')
    ap.add_argument('--out',type=Path,default=BASE/'phase2')
    ap.add_argument('--session',type=int)
    ap.add_argument('--first',type=int,default=1)
    ap.add_argument('--last',type=int,default=10**9)
    args=ap.parse_args()
    windows,skip=parse(args.file.read_text(encoding='utf-8-sig',errors='replace'))
    windows={k:v for k,v in windows.items() if (args.session is None or k[0]==args.session)
             and args.first<=k[1]<=args.last}
    if not windows:ap.error('No complete matching windows')
    db=sqlite3.connect(args.db.resolve().as_uri()+'?mode=ro',uri=True)
    report(windows,db,args.out,skip)

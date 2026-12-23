"""Compare like-for-like control windows and sparse inclusive CPU samples."""
import argparse
import re
import runpy
import sqlite3
from collections import defaultdict
from pathlib import Path
from statistics import mean

v2=runpy.run_path(str(Path(__file__).with_name('phase2-report.py')))
BASE=v2['BASE']


def read_cache(path):
    metrics={}
    if path.is_file():
        for line in path.read_text(encoding='utf8',errors='replace').splitlines():
            if 'FNVCache: session=' not in line:continue
            d=dict(re.findall(r'(\w+)=([^\s]+)',line))
            try:
                key=int(d['session']),int(d['window']),d['mode']
                metrics[key]=[int(d[k]) for k in ('t_native','t_checks','t_fallback','t_disabled')]
            except (KeyError,ValueError):continue
    return metrics


def summarize(windows,cache,db,out):
    out.mkdir(parents=True,exist_ok=True)
    totals=defaultdict(lambda:[0,0,0,0])
    frames=defaultdict(int)
    timeline=[]
    perf=defaultdict(list)
    counts=defaultdict(list)
    for (sid,w),(mode,info,records) in sorted(windows.items()):
        main,ns,cpu,p95,n,lost,tick,heat,batt,mid,big,targets=info
        key=sid,mode,heat
        stats=cache.get((sid,w,mode))
        if stats is not None:counts[key].append(stats)
        timeline.append([sid,w,mode,heat,'perfil' if n else 'control',300e9/ns,cpu/3e8,p95/1e6,
                         n,lost,mid/1000 if mid>=0 else '',big/1000 if big>=0 else '',
                         *(stats or ['']*4)])
        perf[key,bool(n)].append((ns,cpu,p95))
        if not n or lost:continue
        frames[key]+=n
        for tid,a,calls,timed,total in records:
            for group in ('todos','presentación' if tid==main else 'otros'):
                values=totals[key,group,a]
                for i,value in enumerate((calls,timed,total,tick*timed)):
                    values[i]+=value
    rank=[]
    for (key,group,a),(calls,timed,total,bias) in totals.items():
        row=db.execute('SELECT hex,name FROM functions WHERE addr=?',(a,)).fetchone()
        if row is None:raise ValueError(f'Missing address {a:X}')
        per=calls/frames[key]
        # Below clock calibration, the difference is unresolved, not zero.
        cost=(total-bias)/timed if timed and total>bias else None
        rank.append([*key,group,*row,frames[key],round(per,3),timed,
                     round(cost,2) if cost else '',round(cost*per/1e6,5) if cost else ''])
    rank.sort(key=lambda r:(r[:4],-(r[-1] or 0)))
    save=v2['save']
    save(out,'windows.csv','session window mode thermal type fps cpu_ms_frame p95_ms samples dropped mid_MHz big_MHz native checks fallback disabled',timeline)
    save(out,'inclusive.csv','session mode thermal group hex name frames calls_frame timed inclusive_ns_call estimated_ms_frame',rank)
    lines=['# Comparación de sesiones · perfil ligero','',
           'Los tiempos incluyen llamadas hijas. No sumarlos. Las frecuencias son lecturas puntuales y el estado térmico corresponde al cierre de cada ventana.',
           '', '| Sesión | Modo | Estado | Tipo | Ventanas | FPS | CPU ms/cuadro | Media de P95 ms |',
           '|---|---|---|---|---:|---:|---:|---:|']
    for ((sid,mode,heat),active),items in sorted(perf.items()):
        ns,cpu,p95=map(mean,zip(*items))
        kind='perfil' if active else 'control'
        lines.append(f'| {sid} | {mode} | {heat} | {kind} | {len(items)} | {300e9/ns:.2f} | {cpu/3e8:.2f} | {p95/1e6:.2f} |')
    lines+=['','## NiTransform · 0062C250','']
    lines.append('Un tiempo sin dato indica que no hubo muestras o que el coste quedó por debajo de la calibración del reloj. Las llamadas por cuadro incluyen todos los hilos.')
    for sid,mode,heat,group,h,name,n,calls,timed,ns,ms in rank:
        if h!='0062C250' or group!='todos':continue
        stats=counts[sid,mode,heat]
        lines.append(f'- {sid} · {mode} · estado {heat} · {calls} llamadas/cuadro · {timed} muestras · {ns if ns!="" else "s/d"} ns/llamada · {ms if ms!="" else "s/d"} ms/cuadro')
        if mode=='T':
            if stats:
                native,checks,fallback,bad=zip(*stats)
                lines.append(f'  - {len(stats)} ventanas con registro · {sum(native)} nativas · {sum(checks)} comprobaciones · {sum(fallback)} retornos al original · desactivación {max(bad)}')
            else:lines.append('  - Sin contadores de validación para este periodo.')
    (out/'report.md').write_text('\n'.join(lines)+'\n',encoding='utf8')


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('file',type=Path)
    ap.add_argument('--db',type=Path,default=BASE/'function-map/functions.sqlite')
    ap.add_argument('--out',type=Path,default=BASE/'phase3')
    ap.add_argument('--session',type=int,nargs='+')
    ap.add_argument('--first',type=int,default=1)
    ap.add_argument('--last',type=int,default=10**9)
    args=ap.parse_args()
    windows,skip=v2['parse'](args.file.read_text(encoding='utf-8-sig',errors='replace'),light=True)
    windows={k:v for k,v in windows.items() if (not args.session or k[0] in args.session) and args.first<=k[1]<=args.last}
    if not windows:ap.error('No matching windows')
    db=sqlite3.connect(args.db.resolve().as_uri()+'?mode=ro',uri=True)
    summarize(windows,read_cache(args.file.with_name('cache-experiment.log')),db,args.out)
    print(args.out/'report.md',len(windows),'windows',skip,'skipped')

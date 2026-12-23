"""Summarize visibility, main thread waits and CPU masks in T/U windows."""
import argparse
import csv
import re
from pathlib import Path

COUNTS=[f'{route}_{side}' for route in ('simple','compound','multi','other')
        for side in ('cross','inside','outside')]
COUNTS+=['simple_calls','simple_reject','simple_full','simple_partial',
         'compound_calls','compound_pass','compound_reject','simple_valid',
         'checked','fallback','disabled']
WAITS=['other','manager','completion','render']


def read(path):
    rows={}
    conflicts=set()
    for line in path.read_text(encoding='utf-8-sig').splitlines():
        f=line.split()
        if len(f)<4 or f[0]!="V" or len(f)!=(59 if f[3] in ("V","W") else 53):
            print('Skipped incomplete record')
            continue
        row=dict(session=int(f[1]),window=int(f[2]),mode=f[3],
                 allowed=''.join(str(i) for i in range(8) if int(f[4])&(1<<i)),changes=int(f[5]))
        row.update(zip(COUNTS,map(int,f[6:29])))
        row['planes']=sum(row[k] for k in COUNTS[:12])
        row['native']=row['planes']-row['checked']-row['fallback'] if row['mode'] in ('U','V','W') else 0
        if f[3] in ('V','W'):
            row.update(zip(('loops','loop_planes','loop_checks','loop_fallback','loop_mismatch','loop_disabled'),map(int,f[53:])))
        for i,name in enumerate(WAITS):
            j=29+6*i
            calls,wall,blocks,sleep,peak=map(int,f[j:j+5])
            for key,val in zip(('calls','wall_ms','blocks','blocked_ms','peak_ms','last_pc'),
                               (calls,wall/1e6,blocks,sleep/1e6,peak/1e6,f[j+5])):
                row[name+'_'+key]=val
        key=(row['session'],row['window'],row['mode'])
        if key in conflicts:continue
        if key in rows and rows[key]!=row:
            print('Excluded ambiguous window',key)
            conflicts.add(key)
            del rows[key]
            continue
        rows[key]=row
    return rows


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('file',type=Path)
    ap.add_argument('--session',type=int)
    ap.add_argument('--first',type=int,default=1)
    ap.add_argument('--last',type=int,default=2**31)
    ap.add_argument('--out',type=Path)
    args=ap.parse_args()
    data=read(args.file)
    if not data:ap.error('No complete windows')
    sid=args.session or max(k[0] for k in data)
    rows=[r for (s,w,m),r in sorted(data.items()) if s==sid and args.first<=w<=args.last]
    if not rows or len({r['mode'] for r in rows})!=1:ap.error('Select one session and mode')
    mode=rows[0]['mode']
    stats={}
    ambiguous=set()
    cache=args.file.with_name('cache-experiment.log')
    if cache.exists():
        for line in cache.read_text(encoding='utf8',errors='replace').splitlines():
            if f'session={sid} mode={mode} ' in line:
                d=dict(re.findall(r'(\w+)=([^ ]+)',line))
                if 'window' in d:
                    w=int(d['window'])
                    if w in stats and stats[w]!=d:ambiguous.add(w)
                    stats[w]=d
    for w in ambiguous:stats.pop(w,None)
    for r in rows:
        for field in ('fps','cpu_ms_frame','p95_ms','max_ms'):
            r[field]=stats.get(r['window'],{}).get(field,'')
    out=args.out or args.file.with_name(f'visibility-{sid}-{rows[0]["window"]}-{rows[-1]["window"]}.csv')
    with out.open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    frames=len(rows)*300
    def total(k):return sum(r[k] for r in rows)
    print(f'{sid} mode={mode} frames={frames} mask={rows[-1]["allowed"]} changes={total("changes")}')
    if all(r['fps'] and float(r['fps'])>0 for r in rows):
        print('fps %.3f'%(len(rows)/sum(1/float(r['fps']) for r in rows)))
    print('planes/frame %.2f native/frame %.2f checked %d fallback %d disabled %d'%(
        total('planes')/frames,total('native')/frames,total('checked'),total('fallback'),max(r['disabled'] for r in rows)))
    if mode in ('V','W'):
        print('loops/frame %.2f fused planes/frame %.2f checks %d fallback %d mismatch %d disabled %d'%(
            total('loops')/frames,total('loop_planes')/frames,total('loop_checks'),total('loop_fallback'),
            total('loop_mismatch'),max(r['loop_disabled'] for r in rows)))
    for key in COUNTS[:20]:
        if total(key):print(f'{key}/frame {total(key)/frames:.3f}')
    for name in WAITS:
        print('%s calls=%d wall_ms/frame=%.5f blocks=%d blocked_ms/frame=%.5f peak_ms=%.3f'%(
            name,total(name+'_calls'),total(name+'_wall_ms')/frames,total(name+'_blocks'),
            total(name+'_blocked_ms')/frames,max(r[name+'_peak_ms'] for r in rows)))
    print('Manager includes completion. Blocked time counts each condition wait once.')
    print(out)


if __name__=='__main__':main()

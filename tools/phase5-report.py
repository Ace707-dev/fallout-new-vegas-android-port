"""Summarize the W counters, rejecting mixed settings or ambiguous windows."""
import argparse
from pathlib import Path
import re
fields='session window flags set_hits set_misses buffers triangles mesh_errors add bound checks mismatch bypass secondary_hits secondary_misses'.split()

def read(path):
    rows={}
    bad=set()
    for line in path.read_text(encoding='utf-8-sig').splitlines():
        f=line.split()
        if len(f)!=len(fields) or not all(i.isdecimal() for i in f):continue
        row=dict(zip(fields,map(int,f)))
        key=row['session'],row['window']
        if key in rows and row!=rows[key]:bad.add(key)
        rows[key]=row
    return {k:v for k,v in rows.items() if k not in bad}

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('file',type=Path)
    ap.add_argument('--first',type=int,default=3)
    ap.add_argument('--last',type=int,default=2**31)
    ap.add_argument('--session',type=int)
    args=ap.parse_args()
    data=read(args.file)
    if not data:ap.error('No unambiguous W windows')
    sid=args.session or max(s for s,w in data)
    rows=[r for (s,w),r in sorted(data.items()) if s==sid and args.first<=w<=args.last]
    if len({r['flags'] for r in rows})!=1:ap.error('Choose one session with a single preset')
    frames=300*len(rows)
    def total(key):return sum(r[key] for r in rows)
    print('session',sid,'flags',rows[0]['flags'],'frames',frames)
    for name in fields[3:]:
        print(f'{name} {total(name)} ({total(name)/frames:.3f}/frame)')
    for name in ('set','secondary'):
        hits=total(name+'_hits')
        queries=hits+total(name+'_misses')
        if queries:print(f'{name} hit rate {100*hits/queries:.2f}%')
    cache=args.file.with_name('cache-experiment.log')
    if not cache.exists():return
    stats={}
    for line in cache.read_text(encoding='utf8',errors='replace').splitlines():
        if f'session={sid} mode=W ' not in line:continue
        d=dict(re.findall(r'(\w+)=([^ ]+)',line))
        if all(k in d for k in ('window','fps','cpu_ms_frame','p95_ms')):
            key=int(d['window'])
            stats[key]=d if key not in stats or stats[key]==d else None
    vals=[stats.get(r['window']) for r in rows]
    if all(vals) and all(float(v['fps'])>0 for v in vals):
        print('fps %.3f CPU ms/frame %.3f mean window p95 ms %.3f'%(
              len(vals)/sum(1/float(v['fps']) for v in vals),
              sum(float(v['cpu_ms_frame']) for v in vals)/len(vals),
              sum(float(v['p95_ms']) for v in vals)/len(vals)))
if __name__=='__main__':main()

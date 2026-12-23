"""Report one automatic W sweep or the historical manual sessions."""
import argparse,csv,re,runpy,statistics as st
from collections import defaultdict
from pathlib import Path
here=Path(__file__).parent
names={0:'control',1:'Vulkan',2:'registros',4:'virtual',8:'orden',16:'x87',32:'mallas',64:'ARM64',87:'CPU+Vulkan',127:'todas'}
def sensors(d):
    samples=defaultdict(list)
    if (d/'sensors.csv').exists():
        with (d/'sensors.csv').open(encoding='utf-8-sig') as f:
            for row in csv.DictReader(f):
                try:
                    if row['charging']!='Discharging':continue
                    key=tuple(int(row[k]) for k in ('session','window','block','flags'))
                    power=abs(int(row['current_uA'])*int(row['voltage_uV']))/1e12
                    if power>0:samples[key].append(power)
                except (TypeError,KeyError,ValueError):continue
    return samples

def table(d):
    power=sensors(d)
    native=runpy.run_path(str(here/'phase5-report.py'))['read'](d/'native-w.tsv')
    parse=runpy.run_path(str(here/'phase2-report.py'))['parse']
    fp,_=parse((d/'functions-v3.tsv').read_text(encoding='utf8',errors='ignore'),True)
    vis=runpy.run_path(str(here/'phase4-report.py'))['read'](d/'visibility-v4.tsv')
    sweep={}
    runs=defaultdict(list)
    auto=set()
    if (d/'sweep26.tsv').exists():
        for line in (d/'sweep26.tsv').read_text().splitlines():
            try:s,w,index,step,mask,valid,bad=map(int,line.split())
            except ValueError:continue
            auto.add(s)
            # A loading window resets the block. Keep only its most recent run.
            run=runs[s,index]
            if step<=1:
                for old in run:sweep.pop(old,None)
                run.clear()
            run.append((s,w))
            sweep[s,w]=(index,step,mask,bad)
    groups=defaultdict(list)
    for key,r in native.items():
        s,w=key
        if s in auto and key not in sweep:continue
        if key not in fp or (s,w,'W') not in vis:continue
        v=vis[s,w,'W']
        mode,info,_=fp[key]
        if mode!='W' or v['simple_valid']<300000 or w<3:continue
        index,step,mask,bad=sweep.get(key,(-2,0,r['flags'],0))
        if index==-1 or (index>=0 and step<2) or mask!=r['flags']:continue
        tid,ns,cpu,p95,n,lost,tick,heat,batt,mid,big,targets=info
        if ns<=0:continue
        groups[s,index,mask,heat].append((w,step,ns,cpu,p95,big,mid,v['simple_valid'],r['set_hits'],r['set_misses'],r['mismatch']+bad+v['loop_mismatch']+v['loop_disabled'],r['triangles'],lost))
    for (sid,i,m,h),rows in sorted(groups.items()):
        n=len(rows)
        total=lambda j:sum(x[j] for x in rows)
        get=lambda j:round(total(j)/n,2)
        frames=n*300
        # Sensor labels describe the previous window. Discard boundaries.
        watts=[p for x in rows if i>=0 and 2<=x[1]<10 for p in power.get((sid,x[0],i,m),())]
        yield dict(session=sid,block=i,preset=names.get(m,m),thermal=h,windows=n,first=min(x[0] for x in rows),last=max(x[0] for x in rows),
            fps=round(frames*1e9/total(2),2),cpu_ms=round(total(3)/frames/1e6,3),p95_ms=round(get(4)/1e6,3),
            x1_mhz=round(get(5)/1000),a78_mhz=round(get(6)/1000),visits_frame=round(total(7)/frames),
            set_hits_pct=round(100*total(8)/(total(8)+total(9)),2) if total(8)+total(9) else '',
            triangles_frame=round(total(11)/frames),alerts=total(10),lost=total(12),
            power_samples=len(watts),device_w_median=round(st.median(watts),3) if watts else '')
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('dir',type=Path)
    args=ap.parse_args()
    rows=list(table(args.dir))
    if not rows:ap.error('No complete active windows')
    with (args.dir/'comparison.csv').open('w',encoding='utf-8-sig',newline='') as f:
        out=csv.DictWriter(f,fieldnames=list(rows[0]))
        out.writeheader();out.writerows(rows)
    for r in rows[-18:]:print(' '.join(str(x) for x in r.values()))

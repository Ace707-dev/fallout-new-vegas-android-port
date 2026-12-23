from pathlib import Path
import json,re,statistics as stats,sys
p=Path(sys.argv[1])
d=json.loads(p.read_text())
log=p.with_suffix('.log').read_text(errors='replace').rsplit('affinity-test: begin',1)[1]
t=int(re.search(r'ns=(\d+)',log)[1])
frames=sorted({v for a in d for v in a['frames']})
late=[]
for phase in range(1,4):
 rows=re.findall(r'affinity-test: phase='+str(phase)+r' valid=(\d+) ns=(\d+) frame=(\d+) fps=([\d.]+)',log)
 if not rows:break
 valid,end,frame,fps=rows[-1]
 end=int(end)
 ts=[v for v in frames if t+500000000<v<end-500000000]
 ms=[(y-x)/1e6 for x,y in zip(ts,ts[1:])]
 r=[a for a in d if a['frames'] and ts[0]<=max(a['frames'])<=ts[-1]]
 a,b=r[0],r[-1]
 dur=b['t']-a['t']
 out=dict(phase=phase,valid=all(v[0]=='1' for v in rows),duration=(end-t)/1e9,hook_fps=float(fps),fps=1000/stats.mean(ms),p95=stats.quantiles(ms,n=100)[94],max_ms=max(ms),slow=sum(v>=80 for v in ms),thermal=stats.mean(x['skin'] for x in r),cpu=(b['ticks']-a['ticks'])/dur,gpu=(b['gpu']-a['gpu'])/1e7/dur,allowed=sorted(set(x['allowed'] for x in r)),cores=sorted(set(x['core'] for x in r)),cap45=stats.mean(x['caps'][1] for x in r)/1e6,cap67=stats.mean(x['caps'][2] for x in r)/1e6)
 print({k:round(v,3) if isinstance(v,float) else v for k,v in out.items()})
 late.append(out)
 t=end
p.with_suffix('.summary.json').write_text(json.dumps(late,indent=2))

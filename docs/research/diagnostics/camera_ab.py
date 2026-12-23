import csv,sys,re,statistics as st
from pathlib import Path
sys.path.insert(0,'fallout-new-vegas-android-port/tools')
from work_report import summarize
d=Path('new-vegas-local/apk-build/fnv-session.rjALRk')
name=sys.argv[1]
s=(d/(name+'.log')).read_text(encoding='utf-8-sig')
start=float(sys.argv[2])
p=[(m.start(),*map(float,m.groups())) for m in re.finditer(r'perf5: boot=([\d.]+) frames=(\d+) fps=([\d.]+) cpu_pct=([\d.]+)',s)]
a=min(p,key=lambda x:abs(x[1]-start))
b=min(p,key=lambda x:abs(x[1]-start-60))
p=[x for x in p if a[1]<=x[1]<=b[1]]
dt=b[1]-a[1]
fps=(b[2]-a[2])/dt
cpu=sum((y[1]-x[1])*y[4] for x,y in zip(p,p[1:]))/dt
r=[x for x in csv.DictReader((d/(name+'.csv')).open()) if a[1]<=float(x['boot_s'])<=b[1]]
print(name,a[1],b[1],dt,fps,cpu,cpu*10/fps)
for k in ('skin_c','gpu_pct','max6_khz','thermal'):
 l=[float(x[k]) for x in r if x[k]]
 print(k,min(l),st.mean(l),max(l))
part=s[a[0]:b[0]]
w=list(re.finditer('nv-work window',part))
print('windows',len(w))
if len(w)>1:
 stats=next(iter(summarize(part[w[1].start():]).values()))
 n=stats['window']['sampled']
 print('sampled',n)
 for k in ('draw','node','compose','vsfloat','sampler','texture'):
  c=stats[k]
  print(k,round(c['calls']/n),c['timed'],round((c['ns']-c['clock_ns'])/max(1,c['timed'])*c['eligible']/n/1e6,2))
print(re.findall(r'[\d.]+%  f_E71FE0',part))

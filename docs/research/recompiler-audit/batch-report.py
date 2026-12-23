import sys,re,collections
from pathlib import Path
groups=collections.defaultdict(dict)
maps=collections.defaultdict(collections.Counter)
windows=[]
for l in Path(sys.argv[1]).read_text(encoding='utf-8-sig').splitlines():
 if ' I FNV' not in l: continue
 tid=l.split()[3]
 r=dict(re.findall(r'(\w+)=(\w+)',l))
 if 'FNVDrawMap:' in l and r.get('type')=='5':
  maps[tid][r['pc'].upper().lstrip('0')]+=int(r['n'])
 if 'FNVBatch:' in l:groups[tid][r['pc']]=r
 if 'FNVStrip:' in l:
  g=groups.pop(tid,{})
  m=maps.pop(tid,{})
  if len(g)!=2 or r['mode']!='B' or int(r['indexed'])<200000:continue
  assert all(int(row['calls'])==m[k] and row['indexed']==r['indexed'] for k,row in g.items())
  windows.append((l.split()[1],int(r['indexed']),g))
if not windows:sys.exit("No complete gameplay windows")
for t,n,g in windows:print(t,n,[v['joins'] for v in g.values()])
windows=windows[-int(sys.argv[2]):]
total=sum(n for _,n,_ in windows)
print('frames',120*len(windows),'total',total)
for pc in ['E749E8','E6D376']:
 s=collections.Counter()
 for _,_,g in windows:
  for k in ('calls','groups','multi','joins','unmatched'):s[k]+=int(g[pc][k])
 print(pc,dict(s),'longest',max(int(g[pc]['longest']) for _,_,g in windows),'pct',s['joins']*100/total)

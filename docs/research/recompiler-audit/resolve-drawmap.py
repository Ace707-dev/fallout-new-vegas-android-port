"""Analyze complete FNVDrawMap batches captured with adb logcat -v threadtime."""
from pathlib import Path
import sys,re,json,subprocess,collections
root=Path(__file__).resolve().parents[2]
gen=root/'new-vegas-local/gen'
pending=collections.defaultdict(list)
batches=[]
for line in Path(sys.argv[1]).read_text(encoding='utf-8-sig').splitlines():
 if 'FNVDrawMap:' not in line:continue
 pre,data=line.split('FNVDrawMap:',1)
 d=dict(re.findall(r'(\w+)=(\w+)',data))
 k=(*pre.split()[2:4],d['batch'])
 if 'pc' in d: pending[k].append(d)
 elif 'total' in d:
  rows=pending.pop(k,[])
  if sum(int(r['n']) for r in rows)+int(d['dropped'])==int(d['total']):
   batches.append((d,rows))
if len(sys.argv)>2:batches=batches[-int(sys.argv[2]):]
if not batches:sys.exit('No complete batches')
stats=collections.defaultdict(collections.Counter)
for d,rows in batches:
 for r in rows:
  s=stats[int(r['pc'],16)]
  for f in ('n','prim','ns','samples'):s[f]+=int(r[f])
  s[('DP','DIP','DPUP','DIPUP')[int(r['kind'])]+'/'+r['type']]+=int(r['n'])
total=sum(int(d['total']) for d,_ in batches)
print('batches',len(batches),'frames',sum(int(d['frames']) for d,_ in batches),'draws',total,'dropped',sum(int(d['dropped']) for d,_ in batches))
owners=collections.defaultdict(list)
for unit in json.loads((root/'fnv_decomp/build/units.json').read_text())['units']:
 for fn in unit['functions']:
  owners[int(fn['address'],16)].append((fn['symbol'].split('@@')[0],unit['source']))
pattern=r'M32\(esp\) = 0x('+'|'.join(f'{x:X}' for x in stats)+r')u; SPILL'
hits=subprocess.run(['rg','--no-ignore','-n','-g','exe_[0-9]*.c',pattern,'.'],cwd=gen,capture_output=True,text=True)
if hits.returncode>1:sys.exit(hits.stderr)
matches=collections.defaultdict(set)
for file,lines in __import__('itertools').groupby(sorted(hits.stdout.splitlines()),lambda l:l.split(':',1)[0]):
 wanted={int(l.split(':',2)[1]):int(re.search(pattern,l).group(1),16) for l in lines}
 addr=None
 for i,line in enumerate((gen/file).open(),1):
  if i>max(wanted):break
  if line.startswith('void f_'):addr=line.split('f_')[1].split('(')[0]
  if i in wanted and addr:matches[wanted[i]].add((addr,file,i))
for pc,s in sorted(stats.items(),key=lambda x:-x[1]['n']):
 print(f"{pc:08X} {s['n']/total:.2%} n={s['n']} prim={s['prim']} samples={s['samples']} ns/sample={s['ns']/max(1,s['samples']):.0f}",{k:v for k,v in s.items() if '/' in k})
 for addr,file,i in sorted(matches[pc]):
  print(' ',addr,file,i,owners.get(int(addr,16),'no exact symbol'))
 if not matches[pc]:print(' unmapped')

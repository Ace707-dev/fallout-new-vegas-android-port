"""Run from the workspace root. Missing top-30 entries count as zero."""
import re,collections,sys
from pathlib import Path
sys.path.insert(0,'fallout-new-vegas-android-port/tools')
from crash_report import Symbols
sy=Symbols(Path('fnv_decomp'))
for label,folder in [('pose-table','Yo32jV'),('node-history','DUhMD6')]:
 s=(Path('new-vegas-local/apk-build')/('fnv-session.'+folder)/'game.log').read_text(errors='replace')
 bins=collections.Counter();count=collections.Counter();total=0
 blocks=re.split(r'main-profile: tid=\d+ samples=(\d+)',s)[1:]
 for n,b in zip(blocks[::2],blocks[1::2]):
  total+=int(n)
  for v,k in re.findall(r'(?m)^ +([\d.]+)%  (\S+)',b)[:30]:
   bins[k]+=float(v)*int(n);count[k]+=1
 print(label,len(blocks)//2,total)
 for k,v in bins.most_common():
  if k not in dict(bins.most_common(23)) and k not in ('f_B6D5E0','f_B6DA10','f_B6DD00'): continue
  f=sy.lookup(int(k[2:],16)) if k.startswith('f_') else None
  print(k,round(v/total,2),count[k],f['name'] if f else '')
 print('com sums',list(map(sum,zip(*[map(int,x) for x in re.findall(r'frames=(\d+) calls=(\d+) rejected=(\d+) consecutive=(\d+) devices=(\d+)',s)]))))

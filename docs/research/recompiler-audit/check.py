import sys,os,struct,re,collections
from pathlib import Path
base=Path("new-vegas-local")
work=base/'recompiler-audit'
work.mkdir(exist_ok=True)
sys.argv=['audit',str(base/'FalloutNV.exe.unpacked.exe'),str(base/'analysis/functions.json'),str(work)]
import lift
from capstone import x86
import json
m=lift.md;m.detail=False
seen=set();hits=[];rx=collections.Counter()
for fa,blocks in lift.data['functions'].items():
 for a,b in blocks:
  if a in seen:continue
  seen.add(a)
  block=lift.img[a-lift.BASE:b-lift.BASE]
  for addr,size,mn,args in m.disasm_lite(block,a):
   if mn in ('bts','btr','btc','bt','push','movsd') and (mn not in ('push','movsd') or mn=='push' and block[addr-a:addr-a+2] in (b'\x66\x68',b'\x66\x6a') or mn=='movsd' and 'xmm' in args and '[' in args and args.startswith('qword')):
    hits.append((fa,hex(addr),mn,args));rx[mn]+=1
print(rx);print([h for h in hits if h[2]=='push' or 'word ptr' in h[3] and 'dword ptr' not in h[3]][:10])
(work/'occurrences.json').write_text(json.dumps(hits,indent=2))

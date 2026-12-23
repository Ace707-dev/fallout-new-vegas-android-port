"""Cross-check static RTTI and call sites. No inference of runtime counts."""
from pathlib import Path
import re,struct
local=Path(__file__).resolve().parents[1]
gen=local.parent/'fallout-new-vegas-android-port/.work/alpha1/gen'
raw=(local/'FalloutNV.exe').read_bytes()
def u(b,i):return struct.unpack_from('<I',b,i)[0]
pe=u(raw,60)
base=u(raw,pe+52)
img=bytearray(u(raw,pe+80))
off=pe+24+struct.unpack_from('<H',raw,pe+20)[0]
for i in range(struct.unpack_from('<H',raw,pe+6)[0]):
 addr,size,pos=struct.unpack_from('<III',raw,off+40*i+12)
 img[addr:addr+size]=raw[pos:pos+size]
def refs(value):
 x=struct.pack('<I',value)
 i=img.find(x)
 while i!=-1:
  yield i+base
  i=img.find(x,i+1)

for m in re.finditer(rb'\.\?AV(NiD3DShaderConstantMap|NiDX9Renderer|NiTriShape|NiTriStrips|ShadowLightShader|Lighting30Shader)@@',img):
 name=m[1].decode()
 for ptr in refs(m.start()+base-8):
  if img[ptr-base-12:ptr-base]!=bytes(12):continue
  for col in refs(ptr-12):
   v=col+4
   offsets={'NiD3DShaderConstantMap':[0x78,0x8c,0x90,0x94,0x98,0x9c,0xa4],
            'NiDX9Renderer':[0x1b4,0x1b8],'NiTriShape':[0xe0],'NiTriStrips':[0xe0]}.get(name,[0x6c,0x78,0x7c])
   print(name,hex(v),*(f'+{i:X}={u(img,v-base+i):X}' for i in offsets))
for unit,funcs in [(56,['E812F0','E826D0']),(40,['B70820','B78A90']),(34,['A71D70','A74600'])]:
 s=(gen/f'exe_{unit}.c').read_text()
 for f in funcs:
  start=s.index('void f_'+f+'(CPU *c) {')
  body=s[start:s.index('\n}',start)]
  print(f, *[r+'->'+(t or 'indirect') for r,t in re.findall(r'M32\(esp\) = 0x([A-F0-9]+)u; SPILL\(\); (?:f_([A-F0-9]+))?',body)])

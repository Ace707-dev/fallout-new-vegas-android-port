import struct,re
from pathlib import Path
local=Path(__file__).resolve().parents[1]
gen=local.parent/'fallout-new-vegas-android-port/.work/alpha1/gen'
raw=(local/'FalloutNV.exe').read_bytes()
u=lambda b,i:struct.unpack_from('<I',b,i)[0]
pe=u(raw,60)
base=u(raw,pe+52)
img=bytearray(u(raw,pe+80))
off=pe+24+struct.unpack_from('<H',raw,pe+20)[0]
for i in range(struct.unpack_from('<H',raw,pe+6)[0]):
 s=off+40*i
 addr,size,pos=struct.unpack_from('<III',raw,s+12)
 img[addr:addr+size]=raw[pos:pos+size]

def slots(v):return [u(img,v-base+i) for i in range(0,0x90,4)]
def ctors():
 for i in range(40,44):
  src=(gen/f'exe_{i}.c').read_text()
  for m in re.finditer(r'f_BE2200\(c\);',src):
   fn=src[src.rfind('\nvoid f_',0,m.start())+8:][:6]
   v=re.search(r'TS32\(\(uint32_t\)\(\w+\), \(uint32_t\)\(\(uint32_t\)0x(10\w{5})u\)\)',src[m.end():m.end()+2500])
   if v: yield fn,int(v[1],16)

# Constructor-derived candidates, not observed runtime counts.
print('ctor     vtable    +78       +7C')
for name,v in ctors():
 print(f'{name}   {v:08X}  {slots(v)[30]:08X}  {slots(v)[31]:08X}')

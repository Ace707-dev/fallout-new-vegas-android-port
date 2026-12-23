"""Extract guarded lifts and run them with stubbed allocator, release and dispatch."""
from pathlib import Path
import sys, re, runpy
patch=runpy.run_path(str(Path(__file__).resolve().parents[1]/'tools/guard28.py'))
print('''#include "x86.h"
#include "lift_prelude.h"
#include "nv_guard28.h"
#include <assert.h>
uint8_t *MEM;
_Thread_local NVArray28 nv_array28;
static int rejects[4], releases, frees, calls;
void nv_reject28(unsigned k,unsigned slot,unsigned v,unsigned d){
  if(k==1)assert(nv_array28.owner==0x20000 && (v==2 || v==0x86));
  rejects[k]++;
}
bool rt_is_callable(unsigned t){return t==0x420000;}
void f_401970(CPU*c){assert(c->r[1]==0x25000);releases++;c->r[4]+=4;}
void f_401030(CPU*c){abort();}
void f_6A8500(CPU*c){frees++;c->r[4]+=4;}
void invoke(CPU*c,unsigned t){assert(rt_is_callable(t));calls++;c->r[4]+=M32(c->r[4])==0xA59C76?12:4;}
''')
for n,fn in [(1,'45CEC0'),(22,'8228F0'),(22,'822820'),(14,'6C6200'),(24,'87D480'),(34,'A59C60')]:
    s=(Path(sys.argv[1])/f'exe_{n:02}.c').read_text(encoding='utf8')
    if n in (1,14,34) and 'nv_reject28' not in s:s=patch['inject'](s,n)
    f=re.search(r'^void f_'+fn+r'\(CPU \*c\) \{.*?^\}',s,re.M|re.S)[0]
    print(re.sub(r'SPILL\(\); \{ static .*? \} RELOAD\(\);','SPILL(); invoke(c,t_); RELOAD();',f))
print('''
int main(){
 MEM=calloc(1,0x40000);assert(MEM);
 unsigned sp=0x18000,a=0x20000,b=0x22000;
 CPU c={0};
 c.r[4]=sp;c.r[1]=a;c.r[5]=0x11800;M32(sp)=0xc5acab;
 M32(a+4)=b;M32(a+8)=4;M32(a+12)=4;
 M32(b)=0x86;M32(b+4)=0;M32(b+8)=2;M32(b+12)=0x25000;
 f_87D480(&c);
 assert(rejects[1]==2 && releases==1 && frees==1 && !nv_array28.owner);
 assert(c.r[4]==sp+4 && c.r[5]==0x11800 && !M32(a+4) && !M32(a+8));
 M32(a+4)=b;M32(a+8)=5;M32(a+12)=4;
 c.r[4]=sp;c.r[1]=a;f_87D480(&c);
 assert(rejects[0]==1 && frees==1 && c.r[4]==sp+4 && !nv_array28.owner);
 assert(!nv_valid_array28((NVArray28){a,0xfffffffc,2,2}));
 M32(sp)=0x713ea2;c.r[6]=0x12345;
 for(int i=0;i<4;i++){
  c.r[4]=sp;c.r[1]=a;
  M32(a)=i==0?0x4968e0:b;M32(b+0xa4)=i==1?0x8bfc4d89:0x420000;
  M32(a+24)=a;M32(b+0xfc)=i==2?0:0x420000;
  f_A59C60(&c);assert(c.r[4]==sp+8 && c.r[6]==0x12345);
 }
 assert(rejects[2]==2 && rejects[3]==1 && calls==3);
 puts("PASS CPU28: portal 86/02/null/live, capacity/overflow, invalid tile/parent, valid dispatch, stack and TLS");
}
''')

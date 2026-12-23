"""Exercise actual generated E6D310 ARM64 with stubbed D3D9 calls."""
from pathlib import Path
import sys,subprocess,tempfile
work=Path(__file__).parent
sys.path.insert(0,str(work.parent/'recompiler-deps'))
from unicorn import Uc,UC_ARCH_ARM64,UC_MODE_ARM,UC_HOOK_BLOCK
from unicorn.arm64_const import *
source=(work.parent/'gen/exe_56.c').read_text()
i=source.index('void f_E6D310(CPU *c) {')
body=source[i:source.index('\n}',i)+2]
assert 'partition_submit(' in body
src=r'''
#include "lift_prelude.h"
uint8_t *MEM;
enum {R=0x11000, G=0x12000, B=0x13000, DEV=0x14000, VT=0x15000, LENS=0x16000, SP=0x28000};
static unsigned n,start,fail,direct,enabled;
static void record(unsigned dev,unsigned base,unsigned vertices,unsigned count,unsigned type,unsigned first){
 unsigned expected=M32(B+76)?M16(LENS+2*n)-2:M32(B+64);
 if(dev!=DEV||base!=M32(B+56)||vertices!=M16(G+28)||count!=expected||
    type!=(M16(G+34)?5:4)||first!=start)fail=1;
 start+=expected+2;n++;
}
int partition_submit(uint32_t dev,uint32_t method,uint32_t base,uint32_t vertices,uint32_t count,uint32_t type,uint32_t first){
 if(!enabled||method!=82)return 0;
 ++direct;record(dev,base,vertices,count,type,first);return 1;
}
#define ARG(i) M32(c->r[4]+4+4*(i))
void rt_call_ic(CPU*c,uint32_t t,const FnEntry**cache){
 if(t!=M32(VT+328)||ARG(3)||M32(c->r[4])!=0xE6D376)fail=2;
 record(ARG(0),ARG(2),ARG(4),ARG(6),ARG(1),ARG(5));
 c->r[0]=0x80004005;c->r[4]+=32;
}
''' + body + r'''
unsigned __attribute__((section(".text.entry"))) run(CPU*c,uint8_t*base,unsigned mode,unsigned scenario){
 MEM=base;enabled=scenario;
 M32(R+0x288)=DEV;M32(DEV)=VT;
 M32(SP+4)=B;M32(SP+8)=G;
 unsigned expectedDirect=0;
 for(unsigned i=0;i<10000;i++){
  c->r[1]=R;c->r[3]=33;c->r[4]=SP;c->r[5]=55;c->r[6]=66;c->r[7]=77;
  start=n=0;
  unsigned segments=i%9;
  M32(VT+328)=i%11?82:83;
  M16(G+28)=3+(i*47)%65533;M16(G+34)=i&1;
  M32(B+56)=i%5?i*3:0xfffffffeu;M32(B+64)=i%108;
  M32(B+72)=segments;M32(B+76)=i%4<2?LENS:0;
  for(unsigned j=0;j<segments;j++){
   unsigned len=2+((i+j*17)%250);
   M16(LENS+2*j)=len;
   if(enabled && i%11 && (M32(B+76)?len>2:M32(B+64)!=0))expectedDirect++;
  }
  f_E6D310(c);
  if(fail)return fail;
  if(n!=segments||direct!=expectedDirect)return 3;
  if(c->r[4]!=SP+16||c->r[3]!=33||c->r[5]!=55||c->r[6]!=66||c->r[7]!=77)return 4;
  if(segments&&(c->r[0]!=segments||c->r[1]!=VT||c->r[2]!=M32(B+56)))return 5;
 }
 return 0;
}
'''

with tempfile.TemporaryDirectory(dir=work) as tmp:
    p=Path(tmp)/'draw.c'
    p.write_text(src)
    binary=p.with_suffix('.bin')
    subprocess.run([sys.argv[1],'--target=aarch64-linux-android28','-O2','-ffp-contract=off','-fwrapv','-fno-strict-aliasing','-fno-stack-protector','-ffreestanding','-fno-builtin','-nostdlib','-static','-I','Skyrim_Android/runtime','-Wl,--oformat=binary,-T,'+str(work/'layout.ld'),str(p),'-o',str(binary)],check=True)
    def execute(mode,scenario=0):
        m=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
        m.mem_map(0x100000,0x200000)
        m.mem_write(0x100000,binary.read_bytes())
        m.mem_map(0x20010000,0x20000)
        for reg,value in [(UC_ARM64_REG_X0,0x200000),(UC_ARM64_REG_X1,0x20000000),(UC_ARM64_REG_X2,mode),(UC_ARM64_REG_X3,scenario),(UC_ARM64_REG_SP,0x2ff000),(UC_ARM64_REG_LR,0x1ff000)]:
            m.reg_write(reg,value)
        sizes=[]
        if mode<2:m.hook_add(UC_HOOK_BLOCK,lambda m,pc,size,data:sizes.append(size//4))
        m.emu_start(0x100000,0x1ff000)
        return m.reg_read(UC_ARM64_REG_X0),sum(sizes)
    for mode in (0,1):
        err,_=execute(2,mode)
        if err: raise RuntimeError(err)
        print("PASS", "BC"[mode], "10000 cases: topology, segment start, count, vertices, ESP, registers, dispatch fallback")

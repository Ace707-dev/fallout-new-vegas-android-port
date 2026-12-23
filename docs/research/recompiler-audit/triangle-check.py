"""Offline comparison of E74840 draw arguments without skin partitions. Run from workspace root."""
from pathlib import Path
import sys,subprocess,tempfile
work=Path(__file__).parent
sys.path.insert(0,str(work.parent/'recompiler-deps'))
from unicorn import Uc,UC_ARCH_ARM64,UC_MODE_ARM,UC_HOOK_BLOCK
from unicorn.arm64_const import *
source=(work.parent/'gen/exe_56.c').read_text()
i=source.index('void f_E74840(CPU *c) {')
body=source[i:source.index('\n}',i)+2]
src=r'''
#include "lift_prelude.h"
uint8_t *MEM;
enum{R=0x11000,G=0x12000,D=0x13000,DT=0x14000,S=0x15000,STBL=0x16000,B=0x17000,DEV=0x18000,VT=0x19000,LENS=0x1a000,BOUND=0x1b000,SP=0x28000};
static unsigned active, calls, fail, start;
void f_E72C20(CPU*c){c->r[0]=0;c->r[4]+=12;}
#define ARG(i) M32(c->r[4]+4+4*(i))
void rt_call_ic(CPU*c,uint32_t t,const FnEntry **cache){
 c->r[0]=0;
 if(t==1||t==2){if(t==1)c->r[0]=active;c->r[4]+=4;return;}
 if(ARG(0)!=DEV||ARG(1)!=M32(B+60)||ARG(2)!=M32(B+56))fail=1;
 unsigned count=M32(B+64);
 if(t==82){
  if(M32(B+76))count=M16(LENS+2*calls)-2;
  if(!M32(B+52)||ARG(3)||ARG(4)!=M32(B+24)||ARG(5)!=start||ARG(6)!=count)fail=2;
  start+=count+2;c->r[4]+=32;
 }else{
  if(t!=81||M32(B+52)||ARG(3)!=count)fail=3;
  c->r[4]+=20;
 }
 calls++;
}
static unsigned direct,enabled;
int strip_submit(uint32_t dev,uint32_t method,uint32_t base,uint32_t vertices,uint32_t count,uint32_t type,uint32_t first,uint32_t*result){
 if(!enabled)return 0;
 unsigned expected=M32(B+76)?M16(LENS+2*calls)-2:M32(B+64);
 if(dev!=DEV||method!=82||base!=M32(B+56)||vertices!=512||count!=expected||type!=M32(B+60)||first!=start)fail=7;
 start+=count+2;
 ++direct;++calls;*result=0;return 1;
}
''' + body + r'''
unsigned __attribute__((section(".text.entry"))) run(CPU*c,uint8_t*base,unsigned mode,unsigned scenario){
 MEM=base;enabled=scenario;unsigned expectedDirect=0;
 M32(R+0x288)=DEV;M32(DEV)=VT;M32(VT+0x144)=81;M32(VT+0x148)=82;
 M32(G+0xb8)=D;M32(D)=DT;M32(DT+0x90)=1;M32(G+0xc0)=S;M32(S)=STBL;M32(STBL+0x90)=2;
 M32(G+0x20)=BOUND;M32(D+0x34)=B;
 for(unsigned i=0;i<10000;i++){
  calls=start=0;
  M32(SP+4)=G;c->r[1]=R;c->r[4]=SP;M16(D+14)=0xafff;
  M8(R+0x6fc)=i%17==1; active=i%19?512:0;
  M32(B+24)=512;M32(B+52)=i%3?DEV:0;M32(B+56)=i%59;
  M32(B+60)=i%3==2?5:4;M32(B+64)=1+i%100;
  M32(B+72)=i%3==2?(i/3)%9:1;M32(B+76)=i%3==2 && i%2?LENS:0;
  for(unsigned j=0;j<8;j++)M16(LENS+2*j)=3+(i+j)%38;
  unsigned skip=!active||M8(R+0x6fc);
  if(enabled && !skip && M32(B+52))expectedDirect+=M32(B+72);
  f_E74840(c);
  if(fail)return fail;
  if(calls!=(skip?0:M32(B+72)))return 4;
  if(c->r[4]!=SP+8)return 5;
  if(M16(D+14)!=(skip?0xafff:0xa000))return 6;
 }
 if(direct!=expectedDirect || (enabled && !direct))return 8;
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
        print("PASS", "AB"[mode], "10000 cases: topology, segment start, count, vertices, ESP, dirty flags")

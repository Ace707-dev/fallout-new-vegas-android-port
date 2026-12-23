"""Offline comparison of A694E0 visibility decisions. Run from workspace root."""
from pathlib import Path
import sys,subprocess,tempfile
work=Path(__file__).parent
sys.path.insert(0,str(work.parent/'recompiler-deps'))
from unicorn import Uc,UC_ARCH_ARM64,UC_MODE_ARM,UC_HOOK_BLOCK
from unicorn.arm64_const import *
src=r'''
#include "lift_prelude.h"
uint8_t *MEM;
enum { CAM=0x11000, OBJ=0x12000, BOUND=0x13000, SP=0x25000, VT=0x14000 };
static volatile unsigned seen;
void rt_call_ic(CPU*c,uint32_t t,const FnEntry **cache){
    seen=(c->r[1]==OBJ && M32(c->r[4]+4)==CAM && t==77)? M32(CAM+0x8c):9999;
    c->r[4]+=8;
}
'''
for unit,names in [('01','43D450'),('03','4B6190 4B6160 4B6100'),('34','A694E0')]:
    code=(work.parent/'gen'/f'exe_{unit}.c').read_text()
    for name in names.split():
        i=code.index('void f_'+name+'(CPU *c) {')
        body=code[i:code.index('\n}',i)+2]
        src+='__attribute__((noinline)) '+body+'\n'
assert 'f_4B6100(c)' in body
src+='__attribute__((noinline)) '+body[:body.index('L_A6951A:')].replace('f_A694E0','fast')+r'''
L_A6951A: {
    unsigned b=M32(M32(esp+0x18)+0x20);
    if(!b)b=0x11F4288;
    float dot=(double)MF32(ebx)*MF32(b)+(double)MF32(ebx+4)*MF32(b+4)+(double)MF32(ebx+8)*MF32(b+8);
    float distance=(float)((double)dot-MF32(ebx+12));
    float radius=MF32(b+12);
    eax=distance<=-radius?2u:distance>=radius?1u:0u;
}
'''+body[body.index('\n',body.index('f_4B6100(c)')):]
src+=r'''
static unsigned seed;
static float sample(void){seed=seed*1664525u+1013904223u;return (int)seed/536870912.f;}
static unsigned trial(CPU*c, unsigned fastmode, unsigned mask){
    M32(CAM+0x8c)=mask;
    c->r[1]=CAM;c->r[4]=SP;c->r[5]=0x88000;c->top=3;
    M32(SP+4)=OBJ;
    seen=128;
    if(fastmode)fast(c);else f_A694E0(c);
    if(c->r[4]!=SP+8 || c->r[5]!=0x88000 || c->top!=3 || M32(CAM+0x8c)!=mask)return 9999;
    return seen;
}
unsigned __attribute__((section(".text.entry"))) run(CPU*c,uint8_t*base,unsigned mode,unsigned scenario){
 MEM=base;seed=17;M32(OBJ)=VT;M32(VT+0xd4)=77;M32(OBJ+0x20)=BOUND;
 for(int j=0;j<6;j++){
    unsigned plane=CAM+0x2c+16*j;
    MF32(plane)=1;MF32(plane+4)=MF32(plane+8)=MF32(plane+12)=0;
 }
 MF32(BOUND+12)=1;MF32(BOUND)=scenario==1?-2:0;
 if(mode<2)return trial(c,mode,scenario==2?0:63);
 for(unsigned i=0;i<65536;i++){
    unsigned mask=i&63;
    if(i<448){
        M32(OBJ+0x20)=i<64?0:BOUND;
        MF32(BOUND+12)=i<128?0:1;
        MF32(BOUND)=(int)(i/64)-4;
    }else{
        for(unsigned j=0;j<24;j++)MF32(CAM+0x2c+j*4)=sample();
        for(unsigned j=0;j<3;j++)MF32(BOUND+j*4)=sample();
        MF32(BOUND+12)=__builtin_fabsf(sample());
    }
    unsigned a=trial(c,0,mask),b=trial(c,1,mask);
    if(a==9999||a!=b)return i+1;
 }
 return 0;
}
'''
with tempfile.TemporaryDirectory(dir=work) as tmp:
    p=Path(tmp)/'cull.c'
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
    err,_=execute(2)
    assert not err,err
    print("PASS 65536 cases: visibility, child mask, restored mask, ESP, EBP, x87 top")
    for i,name in enumerate(['six planes','first reject','mask zero']):
        a,x=execute(0,i);b,y=execute(1,i)
        assert a==b and a==[63,128,0][i]
        print(name,x,y)

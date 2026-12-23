"""Run from workspace root with LLVM pointing to the NDK bin directory."""
from pathlib import Path
import os, subprocess, sys, tempfile, re
work = Path('new-vegas-local/recompiler-audit')
sys.path.insert(0, str(work.parent/'recompiler-deps'))
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM
from unicorn.arm64_const import UC_ARM64_REG_SP, UC_ARM64_REG_LR, UC_ARM64_REG_X0, UC_ARM64_REG_X1

src = """
#include "lift_prelude.h"
uint8_t *MEM;
void f_40FBF0(CPU*c){ M32(0x11C5F84)=1; c->r[4]+=8; }
void f_40FBA0(CPU*c){ M32(0x11C5F84)=0; c->r[4]+=4; }
void f_43A080(CPU*c){ __builtin_trap(); }
"""
for i in ['01','39']:
    data = (work.parent/'gen'/f'exe_{i}.c').read_text()
    src += '\n'.join(re.findall(r'void f_(?:43A010|B58570|B602D0)\(CPU \*c\) \{.*?\n}', data, re.S))
src += """
#define check(x) if(!(x))return __LINE__
unsigned __attribute__((section(".text.entry"))) run(CPU*c,uint8_t*base){
 MEM=base;
 unsigned head=0x11C5F58, a=0x21000,b=0x22000,list=0x20078,sp=0x28000;
 M32(head)=a; M32(a)=b; M32(a+8)=1; M32(b+8)=1;
 for(unsigned i=0;i<1000;i++){
   unsigned p=0x24000+32*(i%16), q=p+0x800;
   for(unsigned j=0;j<2;j++){
     c->r[1]=list;c->r[4]=sp;M32(sp+4)=0x23000; M32(0x23000)=j?q:p;
     f_B58570(c);
     check(c->r[4]==sp+8 && M32(list+8)==j+1 && M32(list)==a);
     check(M32(a+8)==p && M32(list+4)==(j?b:a));
   }
   check(M32(a)==b && M32(b+4)==a && M32(b+8)==q && !M32(head));
   for(unsigned j=0;j<2;j++){
     c->r[1]=list;c->r[4]=sp;
     f_B602D0(c);
     check(c->r[4]==sp+4 && c->r[0]==(j?q:p));
     check(M32(list+8)==1-j && M32(head)==(j?b:a) && !M32(M32(head)+8));
     check(M32(list)==(j?0:b) && !M32(b+4));
   }
   check(!M32(list+4) && M32(b)==a && !M32(a));
   unsigned t=a;a=b;b=t;
 }
 // Positive control: the caller supplies 1 through the reference.
 c->r[1]=list;c->r[4]=sp;M32(sp+4)=0x23000;M32(0x23000)=1;
 f_B58570(c);
 check(M32(list)==a && M32(a+8)==1);
 return 0;
}
"""
with tempfile.TemporaryDirectory(dir=work) as d:
    source = Path(d)/'probe.c'
    binary = source.with_suffix('.bin')
    source.write_text(src)
    subprocess.run([os.environ['LLVM']+'/clang.exe','--target=aarch64-linux-android28','-O2',
        '-fwrapv','-fno-strict-aliasing','-fno-stack-protector','-ffreestanding','-fno-builtin',
        '-nostdlib','-static','-I','Skyrim_Android/runtime','-Wl,--oformat=binary,-T,'+str(work/'layout.ld'),
        str(source),'-o',str(binary)],check=True)
    m = Uc(UC_ARCH_ARM64,UC_MODE_ARM)
    m.mem_map(0x100000,0x200000)
    m.mem_write(0x100000,binary.read_bytes())
    m.mem_map(0x20010000,0x20000)
    m.mem_map(0x211c5000,0x1000)
    for reg,value in [(UC_ARM64_REG_X0,0x200000),(UC_ARM64_REG_X1,0x20000000),
                      (UC_ARM64_REG_SP,0x2ff000),(UC_ARM64_REG_LR,0x1ff000)]:
        m.reg_write(reg,value)
    m.emu_start(0x100000,0x1ff000)
    line=m.reg_read(UC_ARM64_REG_X0)
    if line:
        raise RuntimeError(src.splitlines()[line-1])
    print('PASS: 1000 serial cycles, 2000 appends and 2000 head removals, control 1 copied')

from pathlib import Path
import sys,subprocess,tempfile
work=Path(__file__).resolve().parent
sys.path.insert(0,str(work.parent/'recompiler-deps'))
from unicorn import Uc,UC_ARCH_ARM64,UC_MODE_ARM
from unicorn.arm64_const import UC_ARM64_REG_LR,UC_ARM64_REG_SP,UC_ARM64_REG_X0
s=(work.parent/'gen/exe_14.c').read_text()
code='#define LOG(...) ((void)0)\n'
for suffix,label in [('6C3C83','6C3C3E'),('6C3DAF','6C3D6A')]:
    z=s.index('    esp -= 4; M32(esp) = 0x'+suffix+'u;')
    a=s.rindex('    if (ecx < 0x10000u',0,z)
    assert z-a<400
    code+='int t'+suffix+'(unsigned ecx){\n'+s[a:z]+'return 0;\nL_'+label+': return 1;}\n'
code+='''
extern "C" unsigned __attribute__((section(".text.entry"))) run(){
 for(unsigned a=0;a<0x10000;++a)
    if(!t6C3DAF(a)||!t6C3C83(a))return 1;
 for(unsigned a=0x10000;a<0xff000000;a+=0x100000)
    if(t6C3DAF(a)||t6C3C83(a))return 2;
 if(!t6C3DAF(0xffffffbd)||t6C3C83(0xffffffbc))return 3;
 return 0;
}
'''

with tempfile.TemporaryDirectory(dir=work) as tmp:
    p=Path(tmp)/'probe.cpp'
    p.write_text(code)
    binary=p.with_suffix('.bin')
    subprocess.run([sys.argv[1],'--target=aarch64-linux-android28','-O2','-mno-outline-atomics','-fno-stack-protector','-ffreestanding','-nostdlib','-static','-Wl,--oformat=binary,-T,'+str(work/'layout.ld'),str(p),'-o',str(binary)],check=True)
    m=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
    m.mem_map(0x100000,0x200000)
    m.mem_write(0x100000,binary.read_bytes())
    m.reg_write(UC_ARM64_REG_LR,0x1ff000)
    m.reg_write(UC_ARM64_REG_SP,0x2ff000)
    m.emu_start(0x100000,0x1ff000)
    assert m.reg_read(UC_ARM64_REG_X0)==0
    print('PASS ARM64 probe, portal branches, low addresses and upper bounds')

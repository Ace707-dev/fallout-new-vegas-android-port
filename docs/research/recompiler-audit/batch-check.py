"""Verify strip stitching offline and execute the actual diagnostic on ARM64."""
from pathlib import Path
from random import Random
import sys, subprocess, tempfile
work=Path(__file__).resolve().parent
sys.path.insert(0,str(work.parent/'recompiler-deps'))
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM
from unicorn.arm64_const import UC_ARM64_REG_LR,UC_ARM64_REG_SP,UC_ARM64_REG_X0

def stitch(strips):
    out=[]
    for strip in strips:
        if len(strip)<3:
            raise ValueError('Invalid strip')
        if out:
            odd=len(out)&1
            out.extend([out[-1],strip[0]])
            if odd:
                out.append(strip[0])
        out.extend(strip)
    return out

def triangles(strip):
    for i in range(len(strip)-2):
        a,b,c=strip[i:i+3]
        if a!=b and a!=c and b!=c:
            yield (b,a,c) if i&1 else (a,b,c)

rng=Random(29321)
for _ in range(10000):
    parts=[[rng.randrange(64) for j in range(rng.randrange(3,32))]
           for i in range(rng.randrange(1,12))]
    assert list(triangles(stitch(parts)))==[t for part in parts for t in triangles(part)]
print('PASS 10000 strip sets, ordered nondegenerate triangles and winding')
src=(work.parents[1]/'Skyrim_Android/runtime/d3d9_bridge_gen.cpp').read_text()
code=src[src.index('struct StripRuns {'):src.index('static thread_local BatchProbe')]+r'''
extern "C" unsigned __attribute__((section(".text.entry"))) run(unsigned seed){
 BatchProbe p{};
 for(unsigned i=0;i<1000;i++){
   bool skin=i%2;
   unsigned start=0;
   for(unsigned j=0;j<1+i%5;j++){
     unsigned count=1+(seed++%101);
     p.observe(skin,1,i,300,count,5,start);
     start+=count+2;
   }
 }
 for(int i=0;i<2;++i){
   auto &r=p.paths[i];
   if(r.calls!=1500||r.groups!=500||r.multi!=400||r.joins!=1000||r.longest!=5||r.unmatched)return 1;
 }
 p.observe(false,1,3,4,10,5,0);
 p.observe(false,1,4,4,10,5,12);
 p.observe(false,1,4,4,10,4,0);
 p.observe(false,1,4,4,10,5,12);
 if(p.paths[0].unmatched!=2||p.paths[0].joins!=1000)return 2;
 return 0;
}
'''
with tempfile.TemporaryDirectory(dir=work) as tmp:
    p=Path(tmp)/'probe.cpp'
    p.write_text(code)
    binary=p.with_suffix('.bin')
    subprocess.run([sys.argv[1],'--target=aarch64-linux-android28','-O2','-fno-stack-protector','-ffreestanding','-nostdlib','-static','-Wl,--oformat=binary,-T,'+str(work/'layout.ld'),str(p),'-o',str(binary)],check=True)
    m=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
    m.mem_map(0x100000,0x200000)
    m.mem_write(0x100000,binary.read_bytes())
    m.reg_write(UC_ARM64_REG_LR,0x1ff000)
    m.reg_write(UC_ARM64_REG_SP,0x2ff000)
    m.emu_start(0x100000,0x1ff000)
    assert m.reg_read(UC_ARM64_REG_X0)==0
    print('PASS ARM64 probe, 1000 groups, discontinuities and list exclusion')

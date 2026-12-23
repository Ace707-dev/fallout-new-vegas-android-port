"""Generate an ARM64 differential test from three high frequency lifted getters."""
from pathlib import Path
import sys,runpy
o=runpy.run_path(str(Path(__file__).resolve().parents[1]/'tools/recompiler26.py'))
gen=Path(sys.argv[1])
print('''#include "x86.h"
#include "lift_prelude.h"
#include <stdio.h>
#include <stdlib.h>
#include <assert.h>
uint8_t *MEM;
static unsigned seed=99;
static unsigned pick(void){seed^=seed<<13;seed^=seed>>17;seed^=seed<<5;return seed;}
''')
for n,name in [(16,'726070'),(1,'44DDC0'),(26,'8D8520')]:
    text=(gen/f'exe_{n:02}.c').read_text(encoding='utf8')
    f=next(m for m in o['FUNCTION'].finditer(text) if m[1]==name)
    live=o['contract'](name,f[2])
    assert live and 4 in live
    assert not o['contract'](name,f[2].replace('SPILL();','rt_call(c,1); SPILL();'))
    print('__attribute__((noinline)) '+f[0])
    print('static void test_'+name+'(CPU* c,int reduced){')
    print('uint32_t '+','.join(f'{reg}=pick()' for reg in o['REGS'])+';')
    print('esp=0x12000; ecx=0x18000; if(reduced){'+o['compact'](name,live)+'}else{ SPILL(); f_'+name+'(c); RELOAD(); } SPILL();}')
src='''    fpush(c, (double)MF32((uint32_t)(eax)));
    ST(0) = ST(0) * (double)MF32((uint32_t)(edx));
    ST(1) = ST(1) + ST(0); fpop(c);'''
fast=o['PAIR'].sub(o['pair'],src)
assert fast!=src
print('static void dot(CPU*c,int fast){unsigned eax=0x15000,edx=0x15004; if(fast){\n'+fast+'\n}else{\n'+src+'\n}}')
print('''int main(void){
    MEM=calloc(1,262144);assert(MEM);
    void (*getters[])(CPU*,int)={test_726070,test_44DDC0,test_8D8520};
    for(int i=0;i<100000;i++){
        CPU a={0},b={0};
        for(int j=0;j<8;j++)a.r[j]=pick();
        a.top=i&7;b=a;
        M32(0x18004)=pick();M32(0x18008)=pick();M32(0x18068)=pick();
        unsigned before=seed;
        getters[i%3](&a,0);seed=before;getters[i%3](&b,1);
        assert(!memcmp(&a,&b,sizeof a));
        MF32(0x15000)=(float)((int)pick()*1.e-4);MF32(0x15004)=(float)((int)pick()*1.e-6);
        a.st[a.top]=b.st[b.top]=(double)(int)pick();
        dot(&a,0);dot(&b,1);assert(!memcmp(&a,&b,sizeof a));
    }
    puts("PASS 100000 register handoffs + 100000 x87 pairs, full CPU match");
}''')

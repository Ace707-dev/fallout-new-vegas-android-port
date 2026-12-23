"""Generate standalone NDK test against an uninstrumented gen directory."""
import runpy,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
gen=Path(sys.argv[1])
w=runpy.run_path(str(root/'tools/phase5.py'))
def fn(n,a):
    s=(gen/f'exe_{n:02}.c').read_text(encoding='utf8')
    assert 'w_original' not in s, 'restore gen before testing'
    start=s.index('void f_'+a+'(CPU *c) {')
    return s[start:s.index('\n}',start)+2]
print('''#include "x86.h"
#include <stdlib.h>
#include <stdio.h>
#include <assert.h>
uint8_t *MEM;
unsigned nv_w_flags;
static unsigned events[7];
void nv_w_count(unsigned i){events[i]++;}
''')
src='#include "lift_prelude.h"\n'+fn(1,'439E90')+'\n'+fn(35,'A7FDD0')
import contextlib,io
with contextlib.redirect_stdout(io.StringIO()):
    test=w['generated'](src,30)
i=test.index('void f_439E90')
print(test[:i])
print(fn(0,'416870'))
print(src.split('\n',1)[1].replace('void f_', 'void ref_'))
print(test[i:])
print('#include "nv_w_math.h"')
print(r'''
static unsigned calls;
static void count_fn(CPU *c){calls++;}
void rt_call_ic(CPU *c,uint32_t t,const FnEntry **cache){calls+=100;}
static void perturb(CPU *c){ref_439E90(c);c->r[0]++;}
static unsigned seed=39;
static float value(void){seed^=seed<<13;seed^=seed>>17;seed^=seed<<5;return (int)seed*0.00001f;}
int main(void){
    MEM=calloc(1,262144);assert(MEM);
    const unsigned sp=0x11000,a=0x13000,b=0x15000;
    for(int k=0;k<2;k++){
        void (*ref)(CPU*)=k?ref_A7FDD0:ref_439E90;
        void (*fast)(CPU*)=k?f_A7FDD0:f_439E90;
        for(unsigned n=0;n<100000;n++){
            unsigned d=n%2?a:0x18000;
            CPU init={0};init.top=n&7;init.r[1]=k?d:a;init.r[4]=sp;
            init.r[3]=seed;init.r[6]=~seed;init.r[7]=n;
            float input[4];for(int i=0;i<4;i++)input[i]=value();
            for(int i=0;i<13;i++)MF32(b+4*i)=value();
            CPU baseline;unsigned bytes=k?16:12;
            uint8_t expected[16];uint32_t stack;
            for(int variant=0;variant<3;variant++){
                CPU c=init;
                M32(sp+4)=k?a:d;M32(sp+8)=b;
                memcpy(MEM+a,input,16);
                nv_w_flags=127;
                if(!variant){
                    ref(&c);baseline=c;memcpy(expected,MEM+d,bytes);stack=M32(sp+4);
                }else{
                    if(variant==1)fast(&c);
                    else assert(w_math(&c,k,ref));
                    if(memcmp(&baseline,&c,sizeof c)||memcmp(MEM+d,expected,bytes)||stack!=M32(sp+4)||w_disabled){
                        printf("FAIL kind=%d case=%u variant=%d\n",k,n,variant);return 1;
                    }
                }
            }
        }
        printf("kind=%d matched 100000\n",k);
    }
    CPU c={0};c.r[4]=sp;c.r[1]=a;M32(sp+4)=a;M32(sp+8)=b;
    w_seq=0;assert(w_math(&c,0,perturb)&&w_disabled&&events[3]==1);
    assert(!w_math(&c,0,ref_439E90));
    for(unsigned i=0;i<4;i++){
        TS32(a+i,0x12345678u);assert(TL32(a+i)==0x12345678u);
        TS16(a+i,0x9876);assert(TL16(a+i)==0x9876);
        TS8(a+i,0x31);assert(TL8(a+i)==0x31);
    }
    FnEntry e={.addr=123,.fn=count_fn};
    WCache site={0};site.slots[3]=&e;
    w_lookup(&c,123,&site);assert(calls==1);
    w_lookup(&c,124,&site);assert(calls==101);
    printf("native checks=%u, injected mismatch, ordering access and IC dispatch passed\n",events[2]);
    return 0;
}''')

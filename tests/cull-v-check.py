"""Emit a standalone Android differential test of the same patched loop."""
from pathlib import Path
import sys, tempfile, runpy
root=Path(__file__).resolve().parents[1]
gen=Path(sys.argv[1])
print('''#include "x86.h"
#include "lift_prelude.h"
#include <stdio.h>
#include <stdlib.h>
#include <assert.h>
uint8_t *MEM;
int nv_u_mode;
static unsigned seen,visits,inject;
''')
def body(n,a):
    s=(gen/f'exe_{n:02}.c').read_text(encoding='utf8')
    i=s.index('void f_'+a+'(CPU *c) {')
    return s[i:s.index('\n}',i)+2]
print(body(1,'43D450'))
with tempfile.TemporaryDirectory() as tmp:
    t=Path(tmp)
    assert 'nv_v_loop' not in body(34,'A694E0'), 'Use a restored gen tree'
    (t/'exe_03.c').write_text(body(3,'4B6100'),encoding='utf8')
    (t/'exe_34.c').write_text(body(34,'A694E0'),encoding='utf8')
    runpy.run_path(str(root/'tools/phase4-hooks.py'))['patch_culling'](t)
    print(body(3,'4B6190'),body(3,'4B6160'))
    print((t/'exe_03.c').read_text(encoding='utf8'))
    loop=(t/'exe_34.c').read_text(encoding='utf8')
    dispatch=next(l for l in loop.splitlines() if 'rt_call_ic' in l)
    assert '0xA69561u' in dispatch
    print(loop.replace(dispatch,'visits++;seen=TL32(ebp+140);TS32(ebp+140,0);esp+=4;')
          .replace('nv_v_verify(c);','if(inject)v_mask^=1; nv_v_verify(c);'))
h=(root/'tests/visibility-research.h').read_text(encoding='utf8')
print(h[h.index('static unsigned seed'):h.index('static void update')])
print(r'''
int main(void){
    MEM=calloc(1,262144);assert(MEM);
    unsigned sp=0x11000,b=0x13000,c=0x17000,obj=0x18000;
    M32(obj)=0x19000;
    for(unsigned n=0;n<=100001;n++){
        CPU a={0};a.top=n&7;a.r[4]=sp;a.r[1]=c;a.r[2]=rnd();
        CPU z=a;
        M32(sp+4)=obj;M32(obj+32)=n%41?b:0;
        unsigned mask=n&63;
        for(int j=0;j<3;j++)MF32(b+4*j)=val();
        MF32(b+12)=n%23?fabsf(val()):0;
        for(int j=0;j<24;j++)MF32(c+44+4*j)=val();
        if(n%5==0){
            mask=1;MF32(c+44)=1;MF32(c+48)=MF32(c+52)=MF32(c+56)=0;
            unsigned r=M32(b+12);
            if(r)r=r+(n/10)%3-1;
            M32(b)=r|((n&1)<<31);
        }
        if(n%127==1)MF32(b+12)=-2;
        if(n%137==1){MF32(c+44)=NAN;mask=1;}
        if(n>=100000){
            mask=63;M32(obj+32)=b;MF32(b+12)=1;
            inject=1;v_sequence=0;
        }
        M32(c+140)=mask;visits=seen=nv_u_mode=0;
        f_A694E0(&a);
        unsigned count=visits,m=seen;
        assert(M32(c+140)==mask);
        visits=seen=0;nv_u_mode=3;
        f_A694E0(&z);
        if(memcmp(&a,&z,sizeof a)||visits!=count||seen!=m||M32(c+140)!=mask||v_disabled!=(n>=100000)){
            printf("mismatch n=%u disabled=%u\n",n,v_disabled);return 1;
        }
    }
    unsigned v[6];nv_v_take(v);
    printf("100000 matched, loops=%u planes=%u checks=%u bypass=%u injected mismatch=%u disabled=%u\n",
           v[0],v[1],v[2],v[3],v[4],v[5]);
    assert(v[0]>80000 && v[1]>100000 && v[2]>32 && v[3]>1 && v[4]==1 && v[5]==1);
    return 0;
}''')

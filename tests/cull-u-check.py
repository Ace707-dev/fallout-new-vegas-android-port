"""Produce an ARM64 test from the generated x86 lifter and the shipping U headers."""
import subprocess
import sys
from pathlib import Path

root=Path(__file__).resolve().parent
src=subprocess.check_output([sys.executable,'-B',str(root/'phase4-cull.py'),sys.argv[1]],text=True)
assert 'nv_u_original' not in src, 'Use an uninstrumented gen directory'
src=src[:src.index('/* Prototype only')]+src[src.index('static unsigned seed'):]
src=src.replace('void f_4B6100(CPU *c) {','void reference(CPU *c) {')
src=src.replace('static unsigned seed',r'''
#include <unistd.h>
#include "nv_cull.h"
#include "nv_u_track.h"
static int inject;
static void nv_u_original(CPU *c){
    reference(c);
    if(inject) c->r[0]=(c->r[0]+1)%3;
}
static unsigned seed''')
src=src.replace('int main(void){','int main(int argc,char **argv){assert(argc==2);nv_u_mode=2;')
src=src.replace('f_4B6100(&a);candidate(&z);',r'''
        static const unsigned pc[]={0xa6952b,0xc4a744,0xc50213,0xc50313};
        M32(sp)=pc[n%4];
        reference(&a);f_4B6100(&z);''')
src=src.replace('opt?candidate:f_4B6100','opt?f_4B6100:reference')
src=src.replace('    MF32(p)=1;MF32(p+4)=MF32(p+8)=MF32(p+12)=0;MF32(b+12)=1;',r'''
    unsigned v[23];nv_u_take(v);
    for(int j=0;j<12;j+=3)assert(v[j]+v[j+1]+v[j+2]==25000);
    assert(v[20]==129 && !v[21] && !v[22]);
    printf("checked=%u native=%u disabled=%u\n",v[20],100000-v[20],v[22]);
    MF32(p)=1;MF32(p+4)=MF32(p+8)=MF32(p+12)=0;MF32(b+12)=1;''')
print('#define _GNU_SOURCE')
print(src[:src.rindex('}')])
print(r'''
    nv_u_take(v);assert(!v[22]);
    float d;double r;
    assert(!u_classify(&orig,0,p,&d,&r));
    assert(!u_classify(&orig,b,0xfffffffc,&d,&r));
    assert(!u_classify(&orig,b,sp-4,&d,&r));
    assert(!u_classify(&orig,b,p+1,&d,&r));
    for(int i=0;i<4;i++){
        CPU c=orig,a=orig;
        MF32(b+12)=i==0?-1:i==1?NAN:i==2?INFINITY:1;
        c.df=a.df=i==3;reference(&a);f_4B6100(&c);
        assert(c.r[0]==a.r[0]);
    }
    nv_u_take(v);assert(v[21]==4 && !v[22]);
    CPU c=orig,a=orig;
    inject=1;u_sequence=0;
    nv_u_original(&a);f_4B6100(&c);
    assert(u_disabled && c.r[0]==a.r[0]);
    inject=0;c=orig;f_4B6100(&c);
    nv_u_take(v);assert(v[22]==1 && v[21]==1 && v[20]==1);
    puts("PASS guards, mismatch, original output, persistent shutdown");
    unsigned prev=0,inner=0;
    assert(!nv_u_begin(1,2,&prev));
    u_main=1;nv_u_tick();
    uint64_t ta=nv_u_begin(1,10,&prev),tb=nv_u_begin(2,20,&inner);
    uint64_t t=u_now();usleep(2000);u_woke(t);
    nv_u_end(tb,inner);nv_u_end(ta,prev);
    assert(!u_context && u_blocks[2]==1 && !u_blocks[1] && u_sleep[2]>=1000000);
    assert(u_wall[1]>=u_wall[2] && u_wall[2]>=u_sleep[2]);
    for(int i=0;i<8;i++)nv_u_node(i);
    nv_u_window(argv[1],1,1,'U');
    nv_u_window(argv[1],1,2,'U');
    puts("PASS nested waits and window reset");
}
''')

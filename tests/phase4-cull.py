"""Emit a standalone ARM64 experiment. No changes to the game or its build."""
import sys
from pathlib import Path
src=(Path(sys.argv[1])/'exe_03.c').read_text(encoding='utf8')
print("""
#include "x86.h"
#include "lift_prelude.h"
#include <stdio.h>
#include <sys/mman.h>
#include <time.h>
#include <assert.h>
#include <math.h>
uint8_t *MEM;
""")
for addr in ('4B6190','4B6160','4B6100'):
    i=src.index('void f_'+addr+'(CPU *c) {')
    print('__attribute__((noinline)) '+src[i:src.index('\n}',i)+2])
print(r"""
/* Prototype only. Assumes aligned, disjoint test memory and finite inputs.
 * Preserve register outputs including both inactive x87 slots touched. */
__attribute__((noinline)) static void candidate(CPU *c){
#pragma clang fp contract(off)
    unsigned b=c->r[1],p=M32(c->r[4]+4);
    double dot=(double)MF32(p)*MF32(b)+(double)MF32(p+4)*MF32(b+4);
    float rounded=(float)(dot+(double)MF32(p+8)*MF32(b+8));
    float dist=(float)((double)rounded-MF32(p+12));
    double radius=MF32(b+12);
    c->r[4]+=8;
    c->r[1]=b;c->r[2]=b;
    if(dist<=-radius){
        c->r[0]=2;ST(7)=-radius;ST(6)=dist;
        fcompare(c,dist,-radius);
    }else{
        c->r[0]=dist>=radius;ST(7)=dist;ST(6)=radius;
        fcompare(c,radius,dist);
    }
}
static unsigned seed=131;
static float next_value(void){
    seed^=seed<<13;seed^=seed>>17;seed^=seed<<5;
    return (int)seed*0.0000031f;
}
static unsigned long long timer(void){
    struct timespec t;clock_gettime(CLOCK_THREAD_CPUTIME_ID,&t);
    return t.tv_sec*1000000000ull+t.tv_nsec;
}
int main(void){
    MEM=mmap(NULL,1ull<<32,PROT_READ|PROT_WRITE,MAP_NORESERVE|MAP_ANONYMOUS|MAP_PRIVATE,-1,0);
    assert(MEM!=MAP_FAILED);
    const unsigned sp=0x100000,b=sp+128,p=b+128;
    M32(sp+4)=p;
    CPU orig={0};
    unsigned counts[3]={0};
    for(unsigned n=0;n<100000;n++){
        orig.top=n%8;orig.r[1]=b;orig.r[4]=sp;
        for(int k=0;k<4;k++){
            MF32(b+4*k)=next_value();MF32(p+4*k)=next_value();
        }
        MF32(b+12)=fabsf(MF32(b+12));
        if(n%2==0){
            MF32(p)=1;MF32(p+4)=MF32(p+8)=MF32(p+12)=0;
            if(n%16==0)MF32(b+12)=0;
            float edge=(n&2)?MF32(b+12):-MF32(b+12);
            MF32(b)=n%3==0?edge:nextafterf(edge,n%3==1?INFINITY:-INFINITY);
        }
        CPU a=orig,z=orig;
        f_4B6100(&a);candidate(&z);
        if(memcmp(&a,&z,sizeof a)){printf("Mismatch at %u %u/%u\n",n,a.r[0],z.r[0]);return 1;}
        counts[a.r[0]]++;
    }
    printf("Matched 100000, sides %u %u %u\n",counts[0],counts[1],counts[2]);
    MF32(p)=1;MF32(p+4)=MF32(p+8)=MF32(p+12)=0;MF32(b+12)=1;
    for(int j=0;j<8;j++){
        int opt=(j^(j>>1))&1;
        void (*fn)(CPU*)=opt?candidate:f_4B6100;
        unsigned sum=0;CPU c=orig;
        unsigned long long t=timer();
        for(unsigned n=0;n<300000;n++){
            c.r[1]=b;c.r[4]=sp;MF32(b)=(int)(n%3)-1;
            fn(&c);sum+=c.r[0];
        }
        printf("%s %.2f ns/test sum=%u\n",opt?"candidate":"original",(timer()-t)/300000.,sum);
        assert(sum==300000);
    }
}
""")

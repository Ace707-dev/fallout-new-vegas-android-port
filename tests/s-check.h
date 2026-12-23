#include <assert.h>
#include <stdlib.h>
#include <stdio.h>
#include <time.h>
#define NV_Q_TEXTURE
#define NV_FULL_TEXTURE
#include "nv_q.h"
uint8_t *MEM;
int nv_q_enabled=3;
_Thread_local unsigned nv_q_stats[7],nv_s_local[5];
unsigned nv_s_primary[5];
void *nv_s_owner;
static const unsigned sp=0x80000,base=0x50000,obj=0x60000;

static unsigned random32(void) { return rand()^((unsigned)rand()<<16); }
static void test(int pair) {
    CPU a={0},b;
    for (int k=0;k<8;k++) a.r[k]=random32();
    a.r[4]=sp; a.r[1]=pair?obj:base; b=a;
    unsigned key=rand()%8;
    M16(0x126f92e)=rand()%7; M16(0x126f930)=rand()%7;
    M32(sp+4)=key;
    if(pair) {
        M32(0x126f0b0+key*8)=random32();
        M32(0x126f0b4+key*8)=random32();
    } else {
        M16(0x126f92c+key*2)=rand()%7;
        M32(sp+8)=random32();
        M32(sp+12)=rand()%3;
        M32(sp+16)=rand()%3;
    }
    unsigned char initial[192],expected[192];
    for(int k=0;k<192;k++) initial[k]=rand();
    for(int k=0;k<5;k++){
        initial[0x80+k]=rand()%2;
        initial[0xa4+k]=rand()%2;
        initial[0xb0+k]=rand()%2;
    }
    memcpy(MEM+base,initial,192);
    if(pair) q_original_texture(&a); else s_original_sampler(&a);
    memcpy(expected,MEM+base,192);
    memcpy(MEM+base,initial,192);
    if(pair) f_E7DE90(&b); else f_E890C0(&b);
    assert(!memcmp(&a,&b,sizeof a) && !memcmp(expected,MEM+base,192));
    assert(!nv_s_stats[3]);
}
static long long now(void) {
    struct timespec t;
    clock_gettime(CLOCK_THREAD_CPUTIME_ID,&t);
    return t.tv_sec*1000000000LL+t.tv_nsec;
}
static void bench(int mode,int pair) {
    CPU c={0};
    nv_q_enabled=mode;
    M16(0x126f92e)=0;M16(0x126f930)=1;
    M8(base+0xa4)=M8(base+0xa5)=1;
    M8(base+0xb0)=M8(base+0xb1)=0;
    M32(sp+4)=1;M32(sp+8)=3;M32(sp+12)=M32(sp+16)=0;
    long long t=now();
    for(unsigned i=0;i<300000;i++){
        c.r[4]=sp;
        c.r[1]=pair?obj:base;
        if(pair) f_E7DE90(&c); else f_E890C0(&c);
    }
    printf("%c %d %.2f\n",'P'+mode,pair,(now()-t)/300000.);
}
int main(void) {
    nv_s_owner=__builtin_thread_pointer();
    MEM=calloc(1,0x1400000);assert(MEM);
    M32(obj+16)=base;
    for(unsigned n=0;n<100000;n++) { test(1); test(0); }
    assert(nv_s_stats[0]==100000 && nv_s_stats[1]==100000);
    printf("PASS pairs=%u singles=%u checks=%u transitions=%u\n",
      nv_s_stats[0],nv_s_stats[1],nv_s_stats[2],nv_s_stats[4]);
    for(int n=0;n<10;n++)for(int k=0;k<2;k++) {
        bench(2+(n%2),k);bench(3-(n%2),k);
    }
    assert(!nv_s_stats[3] && !nv_q_stats[4]);
    free(MEM);
}

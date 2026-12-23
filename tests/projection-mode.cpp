#include <cassert>
#include <sched.h>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include "x86.h"
#define LOG(...) ((void)0)
static char g_game_dir[1024]="/dev/null";
#include "nv_experiment.h"
uint8_t *MEM;
extern "C" void f_81827EF(CPU*);
extern "C" void f_83633E7(CPU*);
static GuestFn reference;
static unsigned original_calls;
static void counted(CPU* c){++original_calls;reference(c);}
static unsigned fallbacks;
static void fallback(CPU*){++fallbacks;}
static void mismatch(CPU* c){reference(c);M32(c->r[0])=0xdeadbeef;}
int main(int argc,char** argv){
    const bool vector=argc>1 && (!strcmp(argv[1],"L") || !strcmp(argv[1],"M") || !strcmp(argv[1],"N") || !strcmp(argv[1],"O"));
    reference=vector?f_83633E7:f_81827EF;
    const unsigned selector=vector?0x83633e7:0x81827ef;
    setenv("FNV_CACHE_MODE",vector?argv[1]:"K",1);
    MEM=(uint8_t*)calloc(1,0x8400000);assert(MEM);
    constexpr unsigned s=0x18000,out=s+32,a=0x30000,b=a+0xc0;
    M32(s)=0xb7c785;M32(s+4)=out;M32(s+8)=a;M32(s+12)=b;
    CPU c{};c.r[4]=s;
    fnv_wvp(&c,fallback);
    M32(0xfdf410)=0x81827e4;
    fnv_wvp(&c,fallback);
    M32(0x837b058)=selector;
    M32(s+8)=out;fnv_wvp(&c,fallback);M32(s+8)=a;
    M32(a)=0x7f800000;fnv_wvp(&c,fallback);
    assert(fallbacks==4);
    unsigned seed=214;
    for(unsigned j=0;j<100000;j++){
        for(unsigned i=0;i<32;i++){
            seed=seed*1664525u+1013904223u;
            MF32((i<16?a:b)+4*(i%16))=(int)seed/65536.f;
        }
        if(!(j%2)){
            MF32(a+12)=-0.f;MF32(a+28)=MF32(a+44)=0.f;MF32(a+60)=1.f;
        }
        c.r[4]=s;c.top=j%8;c.r[5]=seed;
        CPU ref=c;reference(&ref);
        char expected[64];memcpy(expected,MEM+out,64);memset(MEM+out,0,64);
        M32(s-4)=0;
        fnv_wvp(&c,counted);
        assert(!memcmp(c.xmm,ref.xmm,sizeof c.xmm));
        if(vector)assert(M32(s-4)==seed);
        assert(!memcmp(ref.r,c.r,sizeof c.r)&&c.top==ref.top&&!memcmp(expected,MEM+out,64));
        unsigned i=j%nv_projection::count;
        auto t=fnv_k_start(i);if(t)fnv_k_end(i,t);
    }
    auto& r=nv_projection::wvp;
    assert(original_calls==r.checks && original_calls<1000 && r.checks>=128 && !r.off);
    if(nv_experiment::lean()){
        assert(!r.fast && !r.fallback && !nv_projection::entry && !nv_projection::target);
        for(auto& v:nv_projection::stages)assert(!v.calls&&!v.cpu&&!v.samples);
    }else assert(r.fast>99000);
    if(argc>2){
        int core=atoi(argv[2]);assert(core==4||core==6);
        cpu_set_t mask;CPU_ZERO(&mask);CPU_SET(core,&mask);
        assert(!sched_setaffinity(0,sizeof mask,&mask));
        auto bench=[&](bool wrapper){
            auto t=nv_render::clock_ns();
            for(unsigned i=0;i<300000;i++){
                c.r[4]=s;MF32(a)=float(i);
                if(wrapper)fnv_wvp(&c,reference);else reference(&c);
            }
            return (nv_render::clock_ns()-t)/300000.;
        };
        for(int i=0;i<7;i++){
            double base,fast;
            if(i%2){fast=bench(true);base=bench(false);}
            else{base=bench(false);fast=bench(true);}
            printf("core %d direct %.2f wrapper %.2f ns\n",core,base,fast);
        }
    }
    c.r[4]=s;M32(0x837b058)=123;fnv_wvp(&c,fallback);assert(fallbacks==5);
    M32(0x837b058)=selector;
    char line[3900]="test\n";if(nv_experiment::lean())nv_experiment::guard_report(line,sizeof line);
    else nv_projection::report(line,sizeof line);
    puts(line);
    assert(!r.fast&&!r.checks&&r.verified>=128);
    for(auto& v:nv_projection::stages)assert(!v.calls&&!v.cpu&&!v.samples);
    r.verified=0;fnv_wvp(&c,mismatch);
    assert(r.off&&r.bad==1&&M32(out)==0xdeadbeef);
    c.r[4]=s;fnv_wvp(&c,fallback);assert(fallbacks==6);
    puts("PASS 100000 WVP, selector change, mismatch, reset");
    free(MEM);
}

// Link against the stock lbgen objects with --gc-sections on Android.
#include <cassert>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include "x86.h"
#include "rt_table.h"
#define LOG(...) ((void)0)
static char g_game_dir[1024]="/dev/null";
#include "nv_experiment.h"
extern "C" {
uint8_t *MEM;
void f_B71A40(CPU*);
void f_C4C2D0(CPU*);
void f_6815C0(CPU*);
void f_EE6DDA(CPU*){abort();}
void rt_call_ic(CPU *c,uint32_t target,const FnEntry **cache){
    static const FnEntry entry={0x6815c0,f_6815C0};
    assert(target==entry.addr);*cache=&entry;entry.fn(c);
}
}
static unsigned seed=91;
static float sample(){seed=seed*1664525+1013904223;return (int32_t)seed/2147483648.f;}
static unsigned fallbacks;
static void fallback(CPU*){++fallbacks;}
static void corrupt_reference(CPU *c){
    f_C4C2D0(c);
    M32(c->r[0])=0x12345678u;
}
int main(int argc,char** argv){
    bool extra=argc>1 && (!strcmp(argv[1],"J") || !strcmp(argv[1],"K") || !strcmp(argv[1],"L") || !strcmp(argv[1],"M") || !strcmp(argv[1],"N") || !strcmp(argv[1],"O"));
    bool minimal=extra || (argc>1 && !strcmp(argv[1],"I"));
    setenv("FNV_CACHE_MODE",extra?argv[1]:minimal?"I":"H",1);
    MEM=(uint8_t*)calloc(1,0x1200000);
    CPU c{};
    constexpr unsigned a=0x18000,sp=0x50000,o=0x30000;
    for(unsigned kind=0;kind<7;++kind){
        bool enabled=kind<2 || (kind==2 ? !minimal : extra);
        auto& r=nv_matrix::routes[kind];
        GuestFn ref=kind==2?f_B71A40:f_C4C2D0;
        for(unsigned j=0;j<100000;++j){
            for(auto& reg:c.r)reg=(unsigned)(sample()*1e6+1e6);
            c.r[4]=sp;c.top=j%8;
            for(int i=0;i<12;++i)MF32(a+4*i)=sample()*(i<9?1.f:65536.f);
            MF32(a+48)=j%2?1.f:sample()*4.f;
            if(MF32(a+48)==0)MF32(a+48)=-1.f;
            for(int i=0;i<3;++i)MF32(0x11f474c+4*i)=sample()*65536.f;
            M32(sp+4)=kind==2?o:a;M32(sp+8)=kind==2?a:0;
            M32(sp+12)=kind==2?a+36:o;M32(sp+16)=M32(a+48);
            CPU expect=c;
            ref(&expect);
            unsigned out[16];memcpy(out,MEM+o,64);memset(MEM+o,0xa5,64);
            fnv_matrix_call(&c,ref,kind);
            assert(!memcmp(out,MEM+o,64) && !memcmp(c.r,expect.r,sizeof c.r) && c.top==expect.top);
            if(j<128 && enabled)assert(r.fast==0 && r.checks==j+1);
        }
        if(!enabled){
            assert(!r.checks && !r.fast && !r.fallback);
            continue;
        }
        if(minimal){
            assert(!r.original_ns && !r.native_ns);
            assert(r.checks<200);
        }
        assert(!r.off && !r.bad && r.checks>128);
        if(nv_experiment::lean())assert(!r.fast && !r.fallback);
        else assert(r.fast>99000 && r.fast+r.checks==100000);
    }
    c.r[4]=sp;M32(sp+4)=a;M32(sp+8)=1;M32(sp+12)=o;
    fnv_matrix_call(&c,fallback,0); // skin
    M32(sp+8)=0;M32(sp+12)=a;fnv_matrix_call(&c,fallback,0); // alias
    M32(sp+12)=o;MF32(a+48)=0;fnv_matrix_call(&c,fallback,1);
    M32(a+48)=0x7fc00000;fnv_matrix_call(&c,fallback,1);
    M32(sp+4)=o;M32(sp+8)=a;M32(sp+12)=a+40;fnv_matrix_call(&c,fallback,2);
    assert(fallbacks==5);
    M32(sp+4)=a;M32(sp+8)=0;M32(sp+12)=o;MF32(a+48)=1;
    nv_matrix::routes[0].verified=0;
    fnv_matrix_call(&c,corrupt_reference,0);
    assert(M32(o)==0x12345678u && nv_matrix::routes[0].off);
    assert(!nv_matrix::routes[1].off && !nv_matrix::routes[2].off);
    c.r[4]=sp;fnv_matrix_call(&c,fallback,0);assert(fallbacks==6);
    fnv_matrix_target(0xB7DAB0);fnv_matrix_target(0xBBEF90);fnv_matrix_target(0);
    char log[1024]="test\n";
    if(nv_experiment::lean()){
        nv_experiment::guard_report(log,sizeof log);
        assert(strstr(log,"o_bad=1 o_off=1") && !strstr(log,"i_shadow="));
    }else if(minimal){
        nv_matrix::minimal_report(log,sizeof log);
        assert(strstr(log,"i_shadow=") && strstr(log,"i_lighting30=") && !strstr(log,"forward"));
        for(const char *key:{"j_adt=","j_adt4=","j_pass209=","j_px="})
            assert(bool(strstr(log,key))==extra);
        for(unsigned idx=3;idx<7;++idx)assert(!nv_matrix::routes[idx].off && !nv_matrix::routes[idx].fast);
        for(auto& x:nv_matrix::shaders)assert(!x);
    }else{
    nv_matrix::append(log,sizeof log);
    assert(strstr(log,"h_shaders=1,1,0,0,0,0,1"));
    }
    assert(nv_matrix::routes[0].off && !nv_matrix::routes[0].bad);
    puts(log);puts("PASS 700000 matrices, fallbacks, mismatch isolation, reset");
}

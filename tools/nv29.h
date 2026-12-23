/* CPU29. Thread-local sampling, striped relaxed totals. No PGO instrumentation. */
#ifndef NV29_H
#define NV29_H
#include <stdint.h>
#include <string.h>
#include <time.h>
#include <math.h>
#include <arm_neon.h>
typedef struct __attribute__((aligned(128))) { uint64_t v[10]; } Nv29Stats;
extern Nv29Stats nv29_stats[5][32];
extern unsigned nv29_mode,nv29_off[5];
static _Thread_local unsigned nv29_seq[5];
typedef struct {Nv29Stats *s; uint64_t start; unsigned id,check,active,used;} Nv29;
static inline uint64_t nv29_clock(void){
    struct timespec t;
    if(clock_gettime(CLOCK_THREAD_CPUTIME_ID,&t))return 0;
    return (uint64_t)t.tv_sec*1000000000ull+t.tv_nsec;
}
static inline void nv29_add(Nv29 *t,int col,uint64_t n){
    if(t->s)__atomic_fetch_add(&t->s->v[col],n,__ATOMIC_RELAXED);
}
static inline Nv29 nv29_begin(unsigned id,unsigned level){
    unsigned n=++nv29_seq[id];
    uintptr_t tid=(uintptr_t)__builtin_thread_pointer();
    Nv29 t={.s=&nv29_stats[id][(tid>>12)&31],.id=id};
    nv29_add(&t,0,1);
    t.active=__atomic_load_n(&nv29_mode,__ATOMIC_ACQUIRE)>=level &&
             !__atomic_load_n(nv29_off+id,__ATOMIC_RELAXED);
    t.check=t.active && (n<=16 || n%1021==0);
    if(!t.check && n%509==0)t.start=nv29_clock();
    return t;
}
static inline void nv29_fail(Nv29 *t){
    __atomic_store_n(nv29_off+t->id,1,__ATOMIC_RELEASE);
    nv29_add(t,4,1);
}
static inline void nv29_done(Nv29 *t){
    if(t->start){
        uint64_t end=nv29_clock();
        if(end>=t->start){nv29_add(t,7,1);nv29_add(t,8,end-t->start);}
    }
    if(t->used)nv29_add(t,1,1);
    else if(t->active && !t->check)nv29_add(t,2,1);
}
#define NV29_BEGIN(id,level) Nv29 t __attribute__((cleanup(nv29_done)))=nv29_begin(id,level)
static inline int nv29_span(uint32_t p,uint32_t n,uint32_t sp){
    return p>=65536 && !(p&3) && p<=UINT32_MAX-n && (p+n<=sp-128 || p>=sp+16);
}
static inline int nv29_safe(CPU*c){
    return !c->df && c->top<8 && c->r[4]>=65664 && c->r[4]<=UINT32_MAX-16 && !(c->r[4]&3);
}
static inline int nv29_finite3(float *x){
    return isfinite(x[0])&&isfinite(x[1])&&isfinite(x[2]);
}
static inline void nv29_compare(Nv29*t,CPU*c,CPU*expected,uint32_t dst,const float *v){
    nv29_add(t,3,1);
    if(memcmp(c->r,expected->r,sizeof c->r)||c->top!=expected->top||
       memcmp(c->st,expected->st,sizeof c->st)||memcmp(MEM+dst,v,12))nv29_fail(t);
}
static inline int nv29_vec(CPU*c,Nv29*t,int sub,void (*original)(CPU*)){
    if(!nv29_safe(c))return 0;
    uint32_t sp=c->r[4],self=c->r[1],dst=sub?M32(sp+4):self;
    if(!nv29_span(dst,12,sp))return 0;
    float v[3];
    if(sub){
        unsigned rhs=M32(sp+8);
        if(!nv29_span(self,12,sp)||!nv29_span(rhs,12,sp))return 0;
        float x[3],y[3];memcpy(x,MEM+self,12);memcpy(y,MEM+rhs,12);
        if(!nv29_finite3(x)||!nv29_finite3(y))return 0;
        for(int i=0;i<3;i++)v[i]=(float)((double)x[i]-y[i]);
    }else memcpy(v,MEM+sp+4,12);
    if(!nv29_finite3(v))return 0;
    if(t->check){
        CPU e=*c;e.r[0]=e.r[1]=e.r[2]=dst;e.r[4]+=sub?12:16;
        e.st[(e.top+7)&7]=v[2];
        original(c);nv29_compare(t,c,&e,dst,v);return 1;
    }
    M32(sp-4)=c->r[5];M32(sp-8)=self;
    if(sub){
        MF32(sp-12)=v[2];MF32(sp-16)=v[1];MF32(sp-20)=v[0];
        memcpy(MEM+sp-32,v,12);M32(sp-36)=0x439F41;M32(sp-40)=sp-4;M32(sp-44)=dst;
    }
    memcpy(MEM+dst,v,12);
    c->r[0]=c->r[1]=c->r[2]=dst;c->r[4]=sp+(sub?12:16);ST(7)=v[2];
    t->used=1;return 1;
}
#endif

/* 0x62C250 NiTransform::operator*. Full entry, not a call-site shortcut. */
#include <arm_neon.h>
#include <string.h>
#include <stdint.h>
extern int nv_t_enabled;
static unsigned nv_t_bad;
static _Thread_local unsigned nv_t_sequence;
static unsigned nv_t_counts[3];
static void nv_t_original(CPU *c);
void nv_t_take(unsigned *v){
    for(int i=0;i<3;i++)v[i]=__atomic_exchange_n(&nv_t_counts[i],0,__ATOMIC_RELAXED);
    v[3]=__atomic_load_n(&nv_t_bad,__ATOMIC_RELAXED);
}
static inline int nv_t_ok(uint32_t p,uint32_t sp){
    return p>=65536 && p<=UINT32_MAX-51 && !(p&3) &&
           (p+51<sp-256 || p>=sp+12);
}
static inline int nv_t_compute(CPU *c, float out[13],uint32_t *dest,double *stale){
#pragma clang fp contract(off)
    unsigned sp=c->r[4],a=c->r[1];
    if(c->df || sp<65536+256 || sp>UINT32_MAX-12 || (sp&3))return 0;
    unsigned b=M32(sp+8),d=M32(sp+4);
    if(!nv_t_ok(a,sp)||!nv_t_ok(b,sp)||!nv_t_ok(d,sp))return 0;
    float x[13],y[13];
    memcpy(x,MEM+a,52);memcpy(y,MEM+b,52);
    for(int i=0;i<13;i++)if(!__builtin_isfinite(x[i])||!__builtin_isfinite(y[i]))return 0;
    /* Pack the three matrix columns and the translation as two pairs.
       Use binary64 dot products in the guest's original addition order. */
    float64x2_t lo[3],hi[3];
    for(int i=0;i<3;i++){
        lo[i]=vcvt_f64_f32(vld1_f32(y+i*3));
        hi[i]=(float64x2_t){y[3*i+2],y[9+i]};
    }
    for(int r=0;r<3;r++){
        double u=x[3*r],v=x[3*r+1],w=x[3*r+2];
        float64x2_t l=(lo[0]*u+lo[1]*v)+lo[2]*w;
        float64x2_t h=(hi[0]*u+hi[1]*v)+hi[2]*w;
        vst1_f32(out+3*r,vcvt_f32_f64(l));
        out[3*r+2]=(float)h[0];
        float rotated=(float)h[1];
        float scaled=(float)((double)x[12]*rotated);
        out[9+r]=(float)((double)x[9+r]+scaled);
    }
    out[12]=(float)((double)x[12]*y[12]);
    for(int i=0;i<13;i++)if(!__builtin_isfinite(out[i]))return 0;
    *dest=d;
    *stale=(double)x[2]*y[11];
    return 1;
}
static inline void nv_t_commit(CPU *c,const float out[13],unsigned d,double stale){
    memcpy(MEM+d,out,52);
    c->r[0]=d;c->r[1]=0;c->r[2]=M32(d+8*4+8);c->r[4]+=12;
    c->st[(c->top+7)&7]=out[11];
    c->st[(c->top+6)&7]=stale;
}
void f_62C250(CPU *c) {
    if(!__atomic_load_n(&nv_t_enabled,__ATOMIC_ACQUIRE) ||
       __atomic_load_n(&nv_t_bad,__ATOMIC_RELAXED)){nv_t_original(c);return;}
    float out[13];unsigned d;double stale;
    if(!nv_t_compute(c,out,&d,&stale)){
        __atomic_fetch_add(nv_t_counts+2,1,__ATOMIC_RELAXED);
        nv_t_original(c);return;
    }
    unsigned n=nv_t_sequence++;
    if(n<16 || !(n&2047)){
        CPU expected=*c;
        expected.r[0]=d;expected.r[1]=0;memcpy(&expected.r[2],out+10,4);
        expected.r[4]+=12;
        expected.st[(c->top+7)&7]=out[11];expected.st[(c->top+6)&7]=stale;
        nv_t_original(c);
        if(memcmp(out,MEM+d,52)||memcmp(expected.r,c->r,sizeof c->r)||
           expected.top!=c->top||memcmp(expected.st,c->st,sizeof c->st))
            __atomic_store_n(&nv_t_bad,1,__ATOMIC_RELEASE);
        __atomic_fetch_add(nv_t_counts+1,1,__ATOMIC_RELAXED);
        return;
    }
    nv_t_commit(c,out,d,stale);
    __atomic_fetch_add(nv_t_counts,1,__ATOMIC_RELAXED);
}

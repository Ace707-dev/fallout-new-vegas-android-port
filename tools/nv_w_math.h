/* Include once in each selected translation unit, after lift_prelude.h. */
#include <string.h>
extern unsigned nv_w_flags;
extern void nv_w_count(unsigned);
static unsigned w_disabled;
static _Thread_local unsigned w_seq;
static inline int w_span(unsigned a,unsigned n,unsigned sp){
    return a>=65536 && a<=UINT32_MAX-n && !(a&3) && (a+n<=sp-80 || a>=sp+12);
}
static int w_math(CPU *c, int bound, void (*original)(CPU*)){
#pragma clang fp contract(off)
    if(!(__atomic_load_n(&nv_w_flags,__ATOMIC_RELAXED)&64) ||
       __atomic_load_n(&w_disabled,__ATOMIC_RELAXED))return 0;
    unsigned sp=c->r[4],n=bound?16:12;
    if(c->df || c->top>7 || sp<65616 || sp>UINT32_MAX-12 || (sp&3))goto skip;
    unsigned a=bound?M32(sp+4):c->r[1],b=M32(sp+8),d=bound?c->r[1]:M32(sp+4);
    if(!w_span(a,n,sp)||!w_span(b,bound?52:n,sp)||!w_span(d,n,sp)||
       (d!=a && d<a+n && a<d+n) || (bound && d<b+52 && b<d+n))goto skip;
    float x[4],y[13],z[4];
    memcpy(x,MEM+a,n);memcpy(y,MEM+b,bound?52:n);
    for(unsigned k=0;k<n/4;k++)if(!__builtin_isfinite(x[k]))goto skip;
    for(int k=0;k<(bound?13:3);k++)if(!__builtin_isfinite(y[k]))goto skip;
    double last,mid=0;
    if(bound){
        for(int i=0;i<3;i++){
            float *r=y+3*i;
            double dot=(double)x[0]*r[0]+(double)x[1]*r[1];
            double scaled=(double)(float)(dot+(double)x[2]*r[2])*y[12];
            if(i==1)mid=scaled;
            z[i]=(float)((double)y[9+i]+(float)scaled);
        }
        last=(double)x[3]*y[12];z[3]=(float)last;
    }else{
        for(int i=0;i<3;i++)z[i]=(float)((double)x[i]+y[i]);
        last=z[2];
    }
    for(unsigned k=0;k<n/4;k++)if(!__builtin_isfinite(z[k]))goto skip;
    unsigned seq=w_seq++,check=seq<32 || !(seq&1023);
    CPU copy,*out=c;
    if(check){memcpy(&copy,c,sizeof copy);out=&copy;}
    out->r[0]=bound?b:d;out->r[1]=d;out->r[2]=bound?a:d;out->r[4]+=12;
    out->st[(out->top+7)&7]=last;
    if(bound){out->st[(out->top+6)&7]=mid;out->st[(out->top+5)&7]=y[12];}
    if(check){
        original(c);nv_w_count(2);
        if(memcmp(out,c,sizeof copy)||memcmp(MEM+d,z,n)||(bound && memcmp(MEM+sp+4,y+12,4))){
            __atomic_store_n(&w_disabled,1,__ATOMIC_RELEASE);nv_w_count(3);
        }
    }else{
        if(bound)memcpy(MEM+sp+4,y+12,4);
        memcpy(MEM+d,z,n);nv_w_count(bound);
    }
    return 1;
skip:
    nv_w_count(4);return 0;
}

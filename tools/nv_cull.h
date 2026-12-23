/* Fold NiPoint3::Dot, NiPlane::Distance and NiBound::WhichSide.
 * T observes the old path. U falls back on exceptional inputs or disagreement. */
#include <stdint.h>
#include <string.h>
extern int nv_u_mode;
static void nv_u_original(CPU *);
static _Thread_local unsigned u_sequence,v_checking;
static unsigned u_disabled, u_checked, u_bypass, u_cases[12], u_nodes[8];
static inline void u_inc(unsigned *v){__atomic_fetch_add(v,1,__ATOMIC_RELAXED);}
void nv_u_node(unsigned event){
    if(__atomic_load_n(&nv_u_mode,__ATOMIC_RELAXED))u_inc(&u_nodes[event]);
}
static inline int u_range(unsigned a,unsigned sp){
    return a>=65536 && a<=UINT32_MAX-15 && !(a&3) && (a+15<sp-64 || a>=sp+8);
}
static inline int u_classify(CPU *c,unsigned b,unsigned p,float *distance,double *radius){
#pragma clang fp contract(off)
    unsigned sp=c->r[4];
    if(c->df || c->top>7 || !u_range(b,sp) || !u_range(p,sp))return 0;
    float center[4],plane[4];
    memcpy(center,MEM+b,16);memcpy(plane,MEM+p,16);
    for(int i=0;i<4;i++)
        if(!__builtin_isfinite(center[i]) || !__builtin_isfinite(plane[i]))return 0;
    if(center[3]<0)return 0;
    double dot=(double)plane[0]*center[0]+(double)plane[1]*center[1];
    float rounded=(float)(dot+(double)plane[2]*center[2]);
    *distance=(float)((double)rounded-plane[3]);
    *radius=center[3];
    return __builtin_isfinite(*distance);
}
static inline void u_finish(CPU *c,float dist,double radius){
    c->r[4]+=8;c->r[2]=c->r[1];
    if(dist<=-radius){
        c->r[0]=2;ST(7)=-radius;ST(6)=dist;
        fcompare(c,dist,-radius);
    }else{
        c->r[0]=dist>=radius;ST(7)=dist;ST(6)=radius;
        fcompare(c,radius,dist);
    }
}
void f_4B6100(CPU *c) {
    int mode=__atomic_load_n(&nv_u_mode,__ATOMIC_ACQUIRE);
    if(!mode){nv_u_original(c);return;}
    unsigned sp=c->r[4];
    if(sp<65536+64 || sp>UINT32_MAX-8 || (sp&3)){
        if(mode>=2)u_inc(&u_bypass);
        nv_u_original(c);if(c->r[0]<3)u_inc(&u_cases[9+c->r[0]]);return;
    }
    unsigned pc=M32(sp);
    unsigned offset=pc==0xA6952B?0:(pc==0xC4A744||pc==0xC4A7F4)?3:
                    (pc==0xC50283||pc==0xC50313)?6:9;
    float d;double r;
    if(v_checking){nv_u_original(c);u_inc(&u_checked);}
    else if(mode==1)nv_u_original(c);
    else if(__atomic_load_n(&u_disabled,__ATOMIC_ACQUIRE) ||
            !u_classify(c,c->r[1],M32(sp+4),&d,&r)){
        u_inc(&u_bypass);nv_u_original(c);
    }else{
        unsigned seq=u_sequence++;
        if(seq<32 || !(seq&1023)){
            CPU expected;memcpy(&expected,c,sizeof expected);
            u_finish(&expected,d,r);
            nv_u_original(c);
            u_inc(&u_checked);
            if(memcmp(&expected,c,sizeof expected)!=0){
                __atomic_store_n(&u_disabled,1,__ATOMIC_RELEASE);
            }
        }else u_finish(c,d,r);
    }
    if(c->r[0]<3)u_inc(&u_cases[offset+c->r[0]]);
}
void nv_u_take(unsigned *dest){
    for(unsigned i=0;i<12;i++)dest[i]=__atomic_exchange_n(&u_cases[i],0,__ATOMIC_RELAXED);
    for(unsigned i=0;i<8;i++)dest[12+i]=__atomic_exchange_n(&u_nodes[i],0,__ATOMIC_RELAXED);
    dest[20]=__atomic_exchange_n(&u_checked,0,__ATOMIC_RELAXED);
    dest[21]=__atomic_exchange_n(&u_bypass,0,__ATOMIC_RELAXED);
    dest[22]=__atomic_load_n(&u_disabled,__ATOMIC_ACQUIRE);
}

/* Q through S. Included after lift_prelude.h. Preserve the guest ABI, including
 * volatile register results. Never replay an original after a native write. */
extern int nv_q_enabled;
extern _Thread_local unsigned nv_q_stats[7];
static inline int q_enabled(void) {
    return __atomic_load_n(&nv_q_enabled,__ATOMIC_RELAXED);
}
static inline int q_sample(unsigned route) {
    return ((nv_q_stats[route]+nv_q_stats[route+2]) & 1023u)==0;
}
static inline void q_verify(unsigned route,int valid) {
    nv_q_stats[route+2]++;
    if (!valid) nv_q_stats[4]|=1u<<route;
}
#ifdef NV_Q_TEXTURE
static void q_original_texture(CPU *c);
#ifdef NV_FULL_TEXTURE
#include "nv_s.h"
#endif
static __attribute__((noinline)) void q_texture(CPU *c) {
    if (!q_enabled() || (nv_q_stats[4]&1)) goto original;
    uint32_t sp=c->r[4], owner=c->r[1], index=M32(sp+4);
    if (index>3 || owner<0x10000 || owner>0xffffffebu) goto fallback;
    uint32_t base=TL32(owner+16);
    if (base<0x10000 || base>0xffffff00u) goto fallback;
    unsigned i=TL16(0x126f92e), j=TL16(0x126f930);
    /* Only already active, unflagged B slots. Group changes and counters
       belong to E890C0. No cache across objects, passes or resets. */
    if (i>=5 || j>=5 || i==j || !TL8(base+0xa4+i) || !TL8(base+0xa4+j)
        || TL8(base+0xb0+i) || TL8(base+0xb0+j)) goto fallback;
    uint32_t a=base+0x90+4*i, b=base+0x90+4*j;
    uint32_t u=TL32(0x126f0b0+8*index), v=TL32(0x126f0b4+8*index);
    uint32_t r0=base+0xb0+j, r2=v&~255u;
    if (q_sample(0)) {
        q_original_texture(c);
        q_verify(0,c->r[0]==r0 && c->r[1]==base && c->r[2]==r2 &&
                   c->r[4]==sp+8 && TL32(a)==u && TL32(b)==v &&
                   !TL8(base+0xb0+i) && !TL8(base+0xb0+j));
        return;
    }
    TS32(a,u); TS32(b,v);
    c->r[0]=r0; c->r[1]=base; c->r[2]=r2; c->r[4]=sp+8;
    nv_q_stats[0]++;
    return;
fallback:
    nv_q_stats[5]++;
original:
    q_original_texture(c);
}
void f_E7DE90(CPU *c) {
#ifdef NV_FULL_TEXTURE
    if (__atomic_load_n(&nv_q_enabled,__ATOMIC_RELAXED)==3) { s_apply(c,1); return; }
#endif
    q_texture(c);
}
#endif
#ifdef NV_Q_LIGHT
/* B70820 prepares four raw float bits on the guest stack. Inline 4E20C0
 * only for its two bounded light arrays, leaving FP evaluation untouched. */
static inline int q_light(uint32_t sp,unsigned offset,unsigned *ra,
                          unsigned *rc,unsigned *rd) {
    if (!q_enabled() || (nv_q_stats[4]&2)) return 0;
    unsigned index=M32(sp);
    if (index-offset>=8) { nv_q_stats[6]++; return 0; }
    unsigned dst=0x11fa0c0+16*index;
    if (q_sample(1)) return 2;
    TS32(dst,M32(sp+4)); TS32(dst+4,M32(sp+8));
    *rc=M32(sp+12); TS32(dst+8,*rc);
    *rd=M32(sp+16); TS32(dst+12,*rd);
    *ra=dst;
    nv_q_stats[1]++;
    return 1;
}
static inline void q_light_check(unsigned sp,unsigned a,unsigned b,unsigned d) {
    unsigned dst=0x11fa0c0+16*M32(sp);
    q_verify(1,a==dst && b==M32(sp+12) && d==M32(sp+16) &&
        TL32(dst)==M32(sp+4) && TL32(dst+4)==M32(sp+8) &&
        TL32(dst+8)==b && TL32(dst+12)==d);
}
#endif

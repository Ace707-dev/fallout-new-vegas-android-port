/* Full native implementations for mode S. All state offsets below are relative
 * to the first counter (+0x64). No device state is cached across calls. */
static void s_original_sampler(CPU *);
extern void *nv_s_owner;
extern unsigned nv_s_primary[5];
static __attribute__((noinline,cold)) unsigned *s_local(void) {
    extern _Thread_local unsigned nv_s_local[5];
    return nv_s_local;
}
#define nv_s_stats (__builtin_thread_pointer()==nv_s_owner?nv_s_primary:s_local()) /* pairs, singles, checks, off, transitions */
static inline unsigned s_load(const volatile uint8_t *p,unsigned off) {
    return *(const volatile u32u *)(p+off);
}
static inline void s_store(volatile uint8_t *p,unsigned off,unsigned x) {
    *(volatile u32u *)(p+off)=x;
}
static inline void s_adjust(volatile uint8_t *p,unsigned off,int diff) {
    s_store(p,off,s_load(p,off)+diff);
}
static inline void s_slot(volatile uint8_t *p,unsigned base,unsigned slot,
                          unsigned value,uint8_t groupA,uint8_t flag,
                          unsigned *eax,unsigned *edx) {
    *eax=slot;
    if (slot>=5) return;
    unsigned group=groupA?0:0x24, other=group^0x24;
    unsigned active=group+0x1c+slot, previous=other+0x1c+slot;
    unsigned flags=0x4c+slot;
    if (p[active]) {
        s_store(p,group+8+4*slot,value);
        *eax=base+0xb0+slot;
        if (!!p[flags]!=!!flag) s_adjust(p,0x48,flag?1:-1);
    } else {
        if (p[previous]) {
            p[previous]=0;
            s_adjust(p,other,-1);
            if (p[flags]) s_adjust(p,0x48,-1);
            p[flags]=0;
        }
        p[active]=1;
        s_store(p,group+8+4*slot,value);
        s_adjust(p,group,1);
        if (flag) s_adjust(p,0x48,1);
        nv_s_stats[4]++;
    }
    p[flags]=flag;
    *edx=(value&~255u)|flag;
}
static inline void s_execute(CPU *c,uint8_t *state,unsigned base,int pair) {
    unsigned sp=c->r[4], key=M32(sp+4);
    if (pair) {
        unsigned u=TL32(0x126f0b0+8*key);
        unsigned i=TL16(0x126f92e), j=TL16(0x126f930);
        if (i<5 && j<5 && state[0x40+i] && state[0x40+j] &&
            !state[0x4c+i] && !state[0x4c+j]) {
            unsigned v=TL32(0x126f0b4+8*key);
            s_store(state,0x2c+4*i,u);
            s_store(state,0x2c+4*j,v);
            c->r[0]=base+0xb0+j;
            c->r[1]=base;
            c->r[2]=v&~255u;
            c->r[4]+=8;
            return;
        }
        s_slot(state,base,i,u,0,0,&c->r[0],&c->r[2]);
        c->r[2]=u;
        s_slot(state,base,j,TL32(0x126f0b4+8*key),0,0,&c->r[0],&c->r[2]);
        c->r[1]=base;
        c->r[4]+=8;
    } else {
        s_slot(state,base,TL16(0x126f92c+2*key),M32(sp+8),M8(sp+12),M8(sp+16),
               &c->r[0],&c->r[2]);
        c->r[4]+=20;
    }
}
static __attribute__((noinline,cold)) void s_check(CPU *c,unsigned base,int pair) {
    uint8_t *live=MEM+base+0x64;
    uint8_t shadow[0x51];
    memcpy(shadow,live,sizeof shadow);
    CPU predicted=*c;
    s_execute(&predicted,shadow,base,pair);
    if (pair) q_original_texture(c); else s_original_sampler(c);
    nv_s_stats[2]++;
    if (memcmp(shadow,live,sizeof shadow) || memcmp(c->r,predicted.r,sizeof c->r))
        nv_s_stats[3]=1;
}
static inline void s_apply(CPU *c,int pair) {
    unsigned *s=nv_s_stats;
    unsigned base=pair?TL32(c->r[1]+16):c->r[1];
    if (s[3] || base<0x10000u || base>0xffffff00u) {
        if (pair) q_original_texture(c); else s_original_sampler(c);
        return;
    }
    if ((s[!pair]++&1023u)==0) { s_check(c,base,pair); return; }
    s_execute(c,MEM+base+0x64,base,pair);
}
void f_E890C0(CPU *c) {
    if (__atomic_load_n(&nv_q_enabled,__ATOMIC_RELAXED)==3) s_apply(c,0);
    else s_original_sampler(c);
}

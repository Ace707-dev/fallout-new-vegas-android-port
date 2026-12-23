/* Targeted generated units include lift_prelude.h with LB_STRICT_ORDER first.
 * The slow arm reuses the runtime's aligned atomics and unaligned fences. */
extern unsigned nv_w_flags;
extern void nv_w_count(unsigned);
#define W_ON(bit) (__atomic_load_n(&nv_w_flags,__ATOMIC_RELAXED)&(bit))
#define W_ACCESS(n,T,U) \
static inline T w_load##n(unsigned a){ \
    if(W_ON(8))return TL##n(a); \
    return *(volatile U*)(MEM+a); \
} \
static inline void w_store##n(unsigned a,T v){ \
    if(W_ON(8))TS##n(a,v); \
    else *(volatile U*)(MEM+a)=v; \
}
W_ACCESS(8,uint8_t,uint8_t)
W_ACCESS(16,uint16_t,u16u)
W_ACCESS(32,uint32_t,u32u)
#define TL8 w_load8
#define TL16 w_load16
#define TL32 w_load32
#define TS8 w_store8
#define TS16 w_store16
#define TS32 w_store32
/* First slot stays inline. The other three are consulted on misses only. */
typedef struct {const FnEntry *slots[4]; unsigned cursor;} WCache;
static __attribute__((noinline)) void w_lookup(CPU *c,unsigned target,WCache *site){
    if(!W_ON(4)){rt_call_ic(c,target,site->slots);return;}
    for(unsigned i=1;i<4;i++){
        const FnEntry *e=__atomic_load_n(&site->slots[i],__ATOMIC_RELAXED);
        if(e && e->addr==target){nv_w_count(5);e->fn(c);return;}
    }
    const FnEntry *prev=__atomic_load_n(site->slots,__ATOMIC_RELAXED);
    if(prev){
        unsigned pos=1+__atomic_fetch_add(&site->cursor,1,__ATOMIC_RELAXED)%3;
        __atomic_store_n(&site->slots[pos],prev,__ATOMIC_RELAXED);
    }
    nv_w_count(6);rt_call_ic(c,target,site->slots);
}

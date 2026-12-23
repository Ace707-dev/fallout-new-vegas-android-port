/* Optional diagnostics. Never dereference a retired object or change its refcount. */
#pragma once
#include "rt.h"
#include <unistd.h>

struct nv_ni_slot {
    uint32_t slot, observed, old, next, caller, writer;
};
struct nv_ni_thread {
    struct nv_ni_slot slots[256];
    uint32_t serial;
    struct { uint32_t object, caller; } zero[64];
};
#ifdef NV_NI_IMPLEMENTATION
__thread struct nv_ni_thread nv_ni_tls;
uint64_t nv_ni_retired[4096];
unsigned nv_ni_reports[5];
#else
extern __thread struct nv_ni_thread nv_ni_tls;
extern uint64_t nv_ni_retired[4096];
extern unsigned nv_ni_reports[5];
#endif

static inline int nv_ni_report(unsigned kind) {
    unsigned n = __atomic_fetch_add(&nv_ni_reports[kind], 1u, __ATOMIC_RELAXED);
    return n < 12 || !(n & (n+1u));
}
static inline unsigned nv_ni_index(uint32_t p) {
    return ((p >> 3) ^ (p >> 15)) & 4095u;
}
static inline void nv_ni_dec(uint32_t p, uint32_t result, uint32_t caller) {
    if (result == 0) {
        struct nv_ni_thread *t = &nv_ni_tls;
        unsigned i = t->serial++ & 63u;
        t->zero[i].object = p;
        t->zero[i].caller = caller;
        __atomic_store_n(&nv_ni_retired[nv_ni_index(p)],
                         ((uint64_t)p << 32) | caller, __ATOMIC_RELAXED);
    } else if (result == UINT32_MAX && nv_ni_report(0)) {
        LOG("ni-ref underflow tid=%d object=%08x caller=%08x", gettid(), p, caller);
    }
}
static inline void nv_ni_first(uint32_t p, uint32_t caller) {
    uint64_t *slot = &nv_ni_retired[nv_ni_index(p)];
    uint64_t old = __atomic_load_n(slot, __ATOMIC_RELAXED);
    if (old && (old >> 32) == p &&
        __atomic_compare_exchange_n(slot,&old,0,0,__ATOMIC_RELAXED,__ATOMIC_RELAXED)
        && nv_ni_report(1))
        LOG("ni-ref address-return tid=%d object=%08x zero_caller=%08x retain_caller=%08x",
            gettid(),p,(uint32_t)old,caller);
}
static inline void nv_ni_cascade(uint32_t start, uint32_t slot, uint32_t old,
                                 uint32_t next, uint32_t caller) {
    struct nv_ni_thread *t = &nv_ni_tls;
    uint32_t count = t->serial - start;
    for (unsigned j=0; j<count && j<64; ++j) {
        unsigned i=(t->serial-1-j)&63u;
        if (t->zero[i].object == next) {
            if (nv_ni_report(2))
                LOG("ni-ref cascade tid=%d slot=%08x old=%08x next=%08x assign=%08x zero_caller=%08x",
                    gettid(),slot,old,next,caller,t->zero[i].caller);
            break;
        }
    }
}
static inline void nv_ni_watch(uint32_t owner,uint32_t model,uint32_t site) {
    uint32_t addr=owner+0x2cu;
    struct nv_ni_slot *s=&nv_ni_tls.slots[nv_ni_index(addr)&255u];
    if (s->slot!=addr) *s=(struct nv_ni_slot){.slot=addr};
    if (model && (model<65536u || model>UINT32_MAX-0x1bu) && nv_ni_report(3))
        LOG("ni-ref tile tid=%d site=%08x owner=%08x observed=%08x current=%08x write_before=%08x write_after=%08x write_caller=%08x writer=%u",
            gettid(),site,owner,s->observed,model,s->old,s->next,s->caller,s->writer);
    s->observed=model;
}
static inline void nv_ni_write(uint32_t addr,uint32_t old,uint32_t next,uint32_t caller) {
    struct nv_ni_slot *s=&nv_ni_tls.slots[nv_ni_index(addr)&255u];
    if (s->slot!=addr) return;
    s->old=old; s->next=next; s->caller=caller; s->writer=1;
    if (next && (next<65536u || next>UINT32_MAX-0x1bu) && nv_ni_report(4))
        LOG("ni-ref bad-write tid=%d slot=%08x before=%08x after=%08x caller=%08x",
            gettid(),addr,old,next,caller);
}

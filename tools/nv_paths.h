/* Protect only the affected call sites, not all virtual calls. */
#include "rt.h"
extern void nv_event(unsigned,unsigned,unsigned);
static inline int nv_span32(unsigned a,unsigned last){
    return a>=0x10000u && !(a&3u) && a<=UINT32_MAX-last;
}
static inline int nv_actor_ok(unsigned actor){
    // The Steam image's .text cannot contain a live TESObjectREFR.
    if(!nv_span32(actor,0x43) || (actor>=0x401000 && actor<0xECC4DB))return 0;
    unsigned table=TL32(actor);
    if(!nv_span32(table,0x1f7) || !rt_is_callable(TL32(table+0x1f4)))return 0;
    if(!TL32(actor+0x40)){
        unsigned extra=TL32(actor+0x18);
        if(!nv_span32(extra,3)||!rt_is_callable(TL32(extra)))return 0;
    }
    return 1;
}

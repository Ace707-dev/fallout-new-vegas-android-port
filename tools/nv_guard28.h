/* Only the portal destructor and the loading tile updater use these guards. */
#ifndef NV_GUARD28_H
#define NV_GUARD28_H
#include "rt.h"
typedef struct { unsigned owner,base,size,cap; } NVArray28;
extern _Thread_local NVArray28 nv_array28;
extern void nv_reject28(unsigned kind,unsigned slot,unsigned value,unsigned detail);
static inline int nv_data28(unsigned a,unsigned last){
    return a>=0x10000u && !(a&3u) && a<=UINT32_MAX-last &&
        !(a>=0x401000u && a<0xECC4DBu);
}
static inline int nv_valid_array28(NVArray28 a){
    return a.size<=a.cap && a.cap<=0x3fffffffu &&
        nv_data28(a.base,a.cap ? a.cap*4u-1u : 3u);
}
#endif

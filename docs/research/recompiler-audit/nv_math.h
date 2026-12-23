#pragma once
#include "lift_prelude.h"
static inline void nv_math_native(CPU *c, unsigned k) {
#pragma clang fp contract(off)
    uint32_t s=c->r[4], o=M32(s+4), a=c->r[1], b=M32(s+8);
    float x[13], y[13], t[13];
    memcpy(x,MEM+a,k==2?52:36);
    memcpy(y,MEM+b,k==2?52:k==1?36:12);
    for (int i=0;i<3;i++) {
        const float *r=x+3*i;
        if (k) for(int j=0;j<3;j++)
            t[3*i+j]=(double)r[0]*y[j]+(double)r[1]*y[3+j]+(double)r[2]*y[6+j];
        if (k!=1) {
            int j=k?9:0;
            float v=(double)r[0]*y[j]+(double)r[1]*y[j+1]+(double)r[2]*y[j+2];
            t[j+i]=k?(float)((double)x[j+i]+(float)((double)x[12]*v)):v;
        }
    }
    if(k==2) t[12]=(double)x[12]*y[12];
    memcpy(MEM+o,t,k==2?52:k==1?36:12);
    c->r[0]=o; c->r[1]=k?0:o;
    c->r[2]=k?b:o;
    if(k==2) memcpy(&c->r[2],t+10,4);
    c->r[4]=s+12;
}

#include "rt.h"
#include <sys/system_properties.h>
#include <unistd.h>
#include <time.h>
struct nv_math_stats {
    unsigned counts[3], batch, fallback;
    uint64_t start;
    int mode;
};
#include <pthread.h>
#ifdef NV_MATH_OWNER
static int nv_mode;
static pthread_once_t nv_init=PTHREAD_ONCE_INIT;
static void nv_read_mode(void) {
    char value[PROP_VALUE_MAX]={0};
    __system_property_get("debug.fnv.math",value);
    nv_mode=!strcmp(value,"1");
}
int nv_get_mode(void){pthread_once(&nv_init,nv_read_mode);return nv_mode;}
__thread struct nv_math_stats nv_stats;
#else
int nv_get_mode(void);
extern __thread struct nv_math_stats nv_stats;
#endif
static inline int nv_try_math(CPU *c,unsigned k) {
    struct nv_math_stats *p=&nv_stats;
    if (__builtin_expect((p->batch++ & 65535u)==0,0)) {
        struct timespec ts;
        clock_gettime(CLOCK_MONOTONIC,&ts);
        uint64_t now=ts.tv_sec*1000000000ULL+ts.tv_nsec;
        if(!p->start) {
            p->mode=nv_get_mode();
            LOG("nv-math start tid=%d mode=%d",gettid(),p->mode);
            p->start=now;
        } else if(now-p->start>=5000000000ULL) {
            LOG("nv-math tid=%d mode=%d ms=%llu vec=%u mat=%u compose=%u fallback=%u",
                gettid(),p->mode,(unsigned long long)((now-p->start)/1000000),
                p->counts[0],p->counts[1],p->counts[2],p->fallback);
            memset(p->counts,0,sizeof(p->counts)); p->fallback=0; p->start=now;
        }
    }
    ++p->counts[k];
    if(!p->mode) return 0;
    if(c->df) { ++p->fallback; return 0; }
    nv_math_native(c,k);
    return 1;
}

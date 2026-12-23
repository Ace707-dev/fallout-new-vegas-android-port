/* Diagnostic only. Count matching inputs, never suppress calls. */
#pragma once
#include <stdint.h>
#include <string.h>
#include <time.h>
#include "rt.h"
#ifdef __cplusplus
extern "C" {
#endif
enum { WP_RENDER,WP_SAMPLER,WP_STAGE,WP_TEX,WP_VS,WP_PS,WP_TRANSFORM,WP_VCONST,WP_PCONST,
       WP_DRAW,WP_COMPOSE,WP_NODE,WP_N };
typedef struct {
    uint64_t calls, eligible, compared, equal, cross, failed, timed, ns, clock_ns;
} WPCount;
typedef struct {
    uint32_t frame, key[4], size;
    unsigned char bytes[256];
} WPEntry;
typedef struct {
    unsigned active, frame, pair, depth, rng, delay, frames, sampled, initialized, disabled;
    uint64_t last, on_ns, off_ns, calibration;
    WPCount stats[WP_N];
    WPEntry *entries;
} WPState;
extern __thread WPState wp;
void wp_frame(void);
static inline uint64_t wp_cpu(void){
    struct timespec ts;
    if(clock_gettime(CLOCK_THREAD_CPUTIME_ID,&ts)) return 0;
    return (uint64_t)ts.tv_sec*1000000000u+ts.tv_nsec;
}
static inline unsigned wp_rand(void){
    unsigned x=wp.rng;
    x^=x<<13; x^=x>>17; x^=x<<5;
    return wp.rng=x;
}
static inline uint64_t wp_start(unsigned k){
    ++wp.stats[k].calls;
    ++wp.stats[k].eligible;
    return (wp_rand()&255u)==0 ? wp_cpu() : 0;
}
static inline void wp_end(unsigned k,uint64_t start){
    if(!start)return;
    uint64_t end=wp_cpu();
    uint64_t check=wp_cpu();
    if(end>=start && check>=end){
        ++wp.stats[k].timed;
        wp.stats[k].ns+=end-start;
        wp.stats[k].clock_ns+=check-end;
    }
}
static inline void wp_compare(unsigned k,uint32_t device,uint32_t a,uint32_t b,
                              const void *data,unsigned size){
    WPCount *c=&wp.stats[k];
    if(!data || !size || size>256){++c->failed;return;}
    unsigned math=k==WP_COMPOSE;
    uint32_t key[4]={k,device,a,b};
    unsigned hash=(a*2654435761u) ^ (b*2246822519u) ^ (k*3266489917u) ^ device;
    hash^=hash>>16;
    WPEntry *e=&wp.entries[math ? 512+(hash&2047u) : (hash&511u)];
    /* A constant range can overlap a previous one. Compare only consecutive
       requests within each shader stage, with equal base and length. */
    if(k==WP_VCONST || k==WP_PCONST) e=&wp.entries[2560+k-WP_VCONST];
    if(e->frame && (e->frame==wp.frame || (math && wp.pair==2 && e->frame==wp.frame-1))
       && e->size==size && !memcmp(e->key,key,sizeof key)){
        ++c->compared;
        if(!memcmp(e->bytes,data,size)){
            ++c->equal;
            if(e->frame!=wp.frame)++c->cross;
        }
    }
    memcpy(e->key,key,sizeof key);
    e->frame=wp.frame; e->size=size;
    memcpy(e->bytes,data,size);
}
static inline void wp_composition(CPU *c){
    uint32_t s=c->r[4],a=c->r[1],b=M32(s+8);
    if(c->df || a<65536 || b<65536 || a>UINT32_MAX-51u || b>UINT32_MAX-51u){
        ++wp.stats[WP_COMPOSE].failed;return;
    }
    unsigned char data[104];
    memcpy(data,MEM+a,52);
    memcpy(data+52,MEM+b,52);
    wp_compare(WP_COMPOSE,M32(s),a,b,data,sizeof data);
}
#ifdef WP_OWNER
#include <stdlib.h>
#include <unistd.h>
#include <pthread.h>
static pthread_key_t wp_key;
static int wp_key_error;
static pthread_once_t wp_once=PTHREAD_ONCE_INIT;
static void wp_init_key(void){wp_key_error=pthread_key_create(&wp_key,free);}
#include <sys/system_properties.h>
__thread WPState wp;
static const char *const wp_names[WP_N]={"render","sampler","stage","texture","vs","ps","transform","vsfloat","psfloat","draw","compose","node"};
void wp_frame(void){
    if(wp.disabled)return;
    if(!wp.initialized){
        char mode[PROP_VALUE_MAX]={0};
        __system_property_get("debug.fnv.work",mode);
        if(!strcmp(mode,"0")){wp.disabled=1;return;}
        pthread_once(&wp_once,wp_init_key);
        if(wp_key_error){wp.disabled=1;return;}
        wp.entries=(WPEntry*)calloc(2562,sizeof(WPEntry));
        if(!wp.entries || pthread_setspecific(wp_key,wp.entries)){free(wp.entries);wp.disabled=1;return;}
        wp.rng=0xa4f12b79u;
        wp.initialized=1;
        for(int i=0;i<128;i++){
            uint64_t t=wp_cpu(); wp.calibration+=wp_cpu()-t;
        }
        wp.calibration/=128;
        LOG("nv-work start tid=%d timer_ns=%llu",gettid(),(unsigned long long)wp.calibration);
    }else{
        uint64_t now=wp_cpu();
        if(wp.active){wp.sampled++;wp.on_ns+=now-wp.last;}
        else wp.off_ns+=now-wp.last;
        ++wp.frames;
        if(wp.frames>=300 && wp.pair!=1){
            LOG("nv-work window tid=%d frame=%u frames=%u sampled=%u on_us=%llu off_us=%llu timer_ns=%llu",
                gettid(),wp.frame,wp.frames,wp.sampled,(unsigned long long)(wp.on_ns/1000),
                (unsigned long long)(wp.off_ns/1000),(unsigned long long)wp.calibration);
            for(int i=0;i<WP_N;i++){
                WPCount *c=&wp.stats[i];
                LOG("nv-work cat=%s tid=%d frame=%u calls=%llu eligible=%llu compared=%llu equal=%llu cross=%llu skipped=%llu timed=%llu ns=%llu clock_ns=%llu",
                    wp_names[i],gettid(),wp.frame,(unsigned long long)c->calls,(unsigned long long)c->eligible,(unsigned long long)c->compared,
                    (unsigned long long)c->equal,(unsigned long long)c->cross,
                    (unsigned long long)c->failed,(unsigned long long)c->timed,(unsigned long long)c->ns,
                    (unsigned long long)c->clock_ns);
            }
            memset(wp.stats,0,sizeof wp.stats);
            wp.frames=wp.sampled=0;wp.on_ns=wp.off_ns=0;
        }
    }
    ++wp.frame;
    if(wp.pair==1)wp.pair=2;
    else if(wp.delay){wp.pair=0;--wp.delay;}
    else{wp.pair=1;wp.delay=115+(wp_rand()&63u);}
    wp.active=wp.pair!=0;
    wp.last=wp_cpu();
}
#endif
#ifdef __cplusplus
}
#endif

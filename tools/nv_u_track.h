/* Included early in kernel32.c. The guest main thread is the sole wait writer. */
#include <stdio.h>
#include <stdint.h>
#include <time.h>
#include <sched.h>
int nv_u_mode;
static _Thread_local int u_main;
static _Thread_local unsigned u_context;
static unsigned u_waits[4],u_blocks[4],u_pc[4];
static uint64_t u_wall[4],u_sleep[4],u_max[4];
static inline uint64_t u_now(void){
    struct timespec t;
    if(clock_gettime(CLOCK_MONOTONIC,&t))return 0;
    return (uint64_t)t.tv_sec*1000000000ull+t.tv_nsec;
}
unsigned long long nv_u_begin(unsigned kind,unsigned pc,unsigned *prev){
    if(!u_main)return 0;
    uint64_t tick=u_now();if(!tick)return 0;
    *prev=u_context;u_context=kind;
    __atomic_store_n(u_pc+kind,pc,__ATOMIC_RELAXED);
    __atomic_fetch_add(u_waits+kind,1,__ATOMIC_RELAXED);
    return tick;
}
void nv_u_end(unsigned long long t,unsigned prev){
    if(!t)return;
    uint64_t end=u_now();
    if(end>=t)__atomic_fetch_add(u_wall+u_context,end-t,__ATOMIC_RELAXED);
    u_context=prev;
}
static inline void u_woke(uint64_t start){
    if(!start)return;
    uint64_t now=u_now();
    if(now<start)return;
    uint64_t dt=now-start;
    unsigned i=u_context;
    __atomic_fetch_add(u_blocks+i,1,__ATOMIC_RELAXED);
    __atomic_fetch_add(u_sleep+i,dt,__ATOMIC_RELAXED);
    uint64_t old=__atomic_load_n(u_max+i,__ATOMIC_RELAXED);
    while(old<dt && !__atomic_compare_exchange_n(u_max+i,&old,dt,0,__ATOMIC_RELAXED,__ATOMIC_RELAXED)){}
}
static unsigned u_mask,u_changes;
static void u_poll(void){
    if(!u_main)return;
    cpu_set_t s;
    if(sched_getaffinity(0,sizeof s,&s))return;
    unsigned mask=0;
    for(int i=0;i<8;i++)if(CPU_ISSET(i,&s))mask|=1u<<i;
    unsigned old=__atomic_exchange_n(&u_mask,mask,__ATOMIC_RELAXED);
    if(old && old!=mask){
        __atomic_fetch_add(&u_changes,1,__ATOMIC_RELAXED);
        fprintf(stderr,"FNV-U mask ns=%llu tid=%d before=%02x after=%02x\n",
            (unsigned long long)u_now(),gettid(),old,mask);
    }
}
extern void nv_u_take(unsigned *);
void nv_u_window(const char *dir,long long session,unsigned window,int mode){
    if(mode!='V' && mode!='U' && mode!='T')return;
    if(!window){u_poll();return;}
    unsigned v[23];nv_u_take(v);
    char path[1200];
    snprintf(path,sizeof path,"%s/port/visibility-v4.tsv",dir);
    FILE *f=fopen(path,"a");
    if(!f){fprintf(stderr,"FNV-U cannot open visibility-v4.tsv\n");return;}
    fprintf(f,"V %lld %u %c %u %u",session,window,mode,
        __atomic_load_n(&u_mask,__ATOMIC_RELAXED),__atomic_exchange_n(&u_changes,0,__ATOMIC_RELAXED));
    for(unsigned i=0;i<23;i++)fprintf(f," %u",v[i]);
    for(unsigned i=0;i<4;i++){
        fprintf(f," %u %llu %u %llu %llu %x",
            __atomic_exchange_n(u_waits+i,0,__ATOMIC_RELAXED),
            (unsigned long long)__atomic_exchange_n(u_wall+i,0,__ATOMIC_RELAXED),
            __atomic_exchange_n(u_blocks+i,0,__ATOMIC_RELAXED),
            (unsigned long long)__atomic_exchange_n(u_sleep+i,0,__ATOMIC_RELAXED),
            (unsigned long long)__atomic_exchange_n(u_max+i,0,__ATOMIC_RELAXED),
            __atomic_exchange_n(u_pc+i,0,__ATOMIC_RELAXED));
    }
    if(mode=='V'){
        extern void nv_v_take(unsigned *);
        unsigned extra[6];nv_v_take(extra);
        for(unsigned i=0;i<6;i++)fprintf(f," %u",extra[i]);
    }
    fputc('\n',f);fclose(f);
}
void nv_u_tick(void){u_poll();}

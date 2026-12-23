/* Experimental only. Included once in kernel32.c after the generated address list. */
#include <pthread.h>
#include <time.h>
#include <stdio.h>
#include <unistd.h>
#include <stdlib.h>
#include <string.h>
#include <dlfcn.h>
#include <sys/syscall.h>

#define FP_N (sizeof fp_addr / sizeof fp_addr[0])
#define FP_THREADS 128
#define FP_DEPTH 128
typedef unsigned long long FPTime;
typedef struct { FPTime calls, inclusive, self, outer; } FPCount;
typedef struct {
    int tid, busy;
    FPCount stats[FP_N];
#ifdef NV_FP_LIGHT
    unsigned entries[FP_N];
#endif
} FPSlot;
typedef struct { FPTime start, children; unsigned id, epoch, recursive; } FPSpan;
static FPSlot fp_slots[FP_THREADS];
static _Thread_local FPSlot *fp_slot;
static _Thread_local FPSpan fp_stack[FP_DEPTH];
static _Thread_local unsigned fp_depth;
static _Thread_local unsigned fp_active[FP_N];
static unsigned fp_used, fp_lost;
unsigned fnv_fp_epoch;
static FPTime fp_clock(void) {
    struct timespec t;
    if(clock_gettime(CLOCK_THREAD_CPUTIME_ID,&t)) return 0;
    return (FPTime)t.tv_sec*1000000000ull+t.tv_nsec;
}
static void fp_lock(FPSlot *s) {
    while(__atomic_exchange_n(&s->busy,1,__ATOMIC_ACQUIRE)) sched_yield();
}
static void fp_unlock(FPSlot *s) { __atomic_store_n(&s->busy,0,__ATOMIC_RELEASE); }
static unsigned fp_drop(void) {
    __atomic_fetch_add(&fp_lost,1,__ATOMIC_RELAXED);
    return 0;
}
unsigned fnv_fp_enter(unsigned id,unsigned epoch) {
    if(!fp_slot) {
        unsigned n=__atomic_fetch_add(&fp_used,1,__ATOMIC_RELAXED);
        if(n>=FP_THREADS) return fp_drop();
        fp_slot=&fp_slots[n];
        __atomic_store_n(&fp_slot->tid,(int)syscall(SYS_gettid),__ATOMIC_RELEASE);
    }
#ifdef NV_FP_LIGHT
    static _Thread_local unsigned random_state;
    __atomic_fetch_add(&fp_slot->entries[id],1,__ATOMIC_RELAXED);
    unsigned x=random_state?random_state:(unsigned)fp_slot->tid+17;
    x^=x<<13;x^=x>>17;x^=x<<5;random_state=x;
    if(x&127u)return 0;
#endif
    if(fp_depth>=FP_DEPTH) return fp_drop();
    FPSpan *p=&fp_stack[fp_depth++];
    p->id=id; p->epoch=epoch; p->children=0; p->recursive=fp_active[id]++;
    p->start=fp_clock();
    return fp_depth;
}
void fnv_fp_leave(unsigned token) {
    FPTime end=fp_clock();
    if(!token || token!=fp_depth) {
        fp_depth=0; memset(fp_active,0,sizeof fp_active); fp_drop(); return;
    }
    FPSpan p=fp_stack[--fp_depth];
    --fp_active[p.id];
    if(!p.start || end<p.start) { fp_drop(); return; }
    FPTime elapsed=end-p.start;
    if(fp_depth) fp_stack[fp_depth-1].children+=elapsed;
    fp_lock(fp_slot);
    if(__atomic_load_n(&fnv_fp_epoch,__ATOMIC_ACQUIRE)==p.epoch) {
        FPCount *c=&fp_slot->stats[p.id];
        ++c->calls;
        c->inclusive+=elapsed;
        if(!p.recursive) c->outer+=elapsed;
        c->self+=elapsed>=p.children?elapsed-p.children:0;
    } else fp_drop();
    fp_unlock(fp_slot);
}
static int fp_read(const char *path) {
    int value=-1;
    FILE *f=fopen(path,"r");
    if(f){ if(fscanf(f,"%d",&value)!=1)value=-1; fclose(f); }
    return value;
}
static int fp_thermal(void){
    static int tried;
    static void *manager;
    static int (*status)(void*);
    if(!tried){
        tried=1;
        void *lib=dlopen("libandroid.so",RTLD_LOCAL|RTLD_LAZY);
        if(lib){
            void *(*acquire)(void)=(void *(*)(void))dlsym(lib,"AThermal_acquireManager");
            status=(int (*)(void*))dlsym(lib,"AThermal_getCurrentThermalStatus");
            if(acquire && status) manager=acquire();
        }
    }
    return manager?status(manager):-1;
}
/* One owner and one monotonically increasing epoch per sampled Present interval. */
void fnv_fp_present(const char *dir,long long session,unsigned window,unsigned n,
                    int mode,FPTime now,FPTime cpu,FPTime p95) {
    static unsigned owner,seq,rng=1729,offset,samples;
    static FPTime start,base,clock_cost;
    static _Thread_local int presenter;
    static int enabled=-1;
    if(!presenter){
        unsigned expected=0;
        presenter=__atomic_compare_exchange_n(&owner,&expected,1,0,__ATOMIC_ACQ_REL,__ATOMIC_RELAXED)?1:-1;
    }
    if(presenter<0)return;
    if(enabled<0){
        const char *flag=getenv("FNV_PHASE2");
        enabled=flag && !strcmp(flag,"1");
        if(!enabled)return;
        start=now; base=cpu;
        FPTime a=fp_clock();
        for(int j=0;j<128;j++)(void)fp_clock();
        FPTime b=fp_clock();
        clock_cost=b>a?(b-a)/129:0;
    }
    if(!enabled)return;
    __atomic_store_n(&fnv_fp_epoch,0,__ATOMIC_RELEASE);
    if(n==300){
        char path[1200];
#ifdef NV_FP_LIGHT
        snprintf(path,sizeof path,"%s/port/functions-v3.tsv",dir);
#else
        snprintf(path,sizeof path,"%s/port/functions-v2.tsv",dir);
#endif
        FILE *f=fopen(path,"a");
        unsigned lost=__atomic_exchange_n(&fp_lost,0,__ATOMIC_RELAXED);
        if(f)fprintf(f,"W %lld %u %c %u %llu %llu %llu %u %u %llu %d %d %d %d %d\n",
            session,window,mode,(unsigned)syscall(SYS_gettid),now-start,cpu-base,p95,
            samples,lost,clock_cost,fp_thermal(),fp_read("/sys/class/power_supply/battery/temp"),
            fp_read("/sys/devices/system/cpu/cpufreq/policy4/scaling_cur_freq"),
            fp_read("/sys/devices/system/cpu/cpufreq/policy6/scaling_cur_freq"),(int)FP_N);
        for(unsigned i=0;i<FP_THREADS;i++){
            FPSlot *s=&fp_slots[i];
            int tid=__atomic_load_n(&s->tid,__ATOMIC_ACQUIRE);
            if(!tid)continue;
            FPCount counts[FP_N];
            fp_lock(s);
            memcpy(counts,s->stats,sizeof counts);
            memset(s->stats,0,sizeof counts);
            fp_unlock(s);
            if(f)for(unsigned k=0;k<FP_N;k++){
                FPCount c=counts[k];
#ifdef NV_FP_LIGHT
                unsigned calls=__atomic_exchange_n(&s->entries[k],0,__ATOMIC_RELAXED);
                if(calls || c.calls)fprintf(f,"L %d %08X %u %llu %llu\n",tid,fp_addr[k],
                                            calls,c.calls,c.inclusive);
#else
                if(c.calls)fprintf(f,"F %d %08X %llu %llu %llu %llu\n",tid,fp_addr[k],
                                   c.calls,c.inclusive,c.self,c.outer);
#endif
            }
        }
        if(f){fprintf(f,"E %lld %u\n",session,window); fclose(f);}
        else fprintf(stderr,"FNV profile could not write %s\n",path);
        start=now; base=cpu; samples=0; n=0;
    }
    if(window%2==0){
        if(n%50==0){rng=rng*1664525u+1013904223u;offset=2+(rng>>16)%46;}
        if(n%50==offset){
            ++samples;
            __atomic_store_n(&fnv_fp_epoch,++seq,__ATOMIC_RELEASE);
        }
    }
}

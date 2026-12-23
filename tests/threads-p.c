#define _GNU_SOURCE
#include <assert.h>
#include <stdint.h>
#include <ctype.h>
#include <errno.h>
#include <dirent.h>
#include <string.h>
#include <unistd.h>
#include <pthread.h>
#include <sched.h>
#include <time.h>
#define LOG(...) fprintf(stderr,__VA_ARGS__)
static const char g_game_dir[]="/data/local/tmp/fnv-p-check";
static cpu_set_t g_fast;
static int nv_apply_mask(int tid,const cpu_set_t *set) {
    cpu_set_t actual;
    return !sched_setaffinity(tid,sizeof actual,set) &&
           !sched_getaffinity(tid,sizeof actual,&actual) && CPU_EQUAL(set,&actual);
}
#include "nv_threads.h"
static void snapshot(unsigned i) {
    nv_p_snapshot(1,i);
    while (__atomic_load_n(&nv_p_busy,__ATOMIC_ACQUIRE)) usleep(1000);
}
int main(void) {
    CPU_ZERO(&g_fast); CPU_SET(6,&g_fast); CPU_SET(7,&g_fast);
    assert(nv_apply_mask(0,&g_fast));
    nv_p_register(0xb023f0);
    assert(!nv_p_entry(gettid()));
    nv_p_main=gettid();
    nv_p_register(0xaa64d0);
    cpu_set_t actual;
    assert(!sched_getaffinity(0,sizeof actual,&actual) && CPU_EQUAL(&actual,&g_fast));
    snapshot(0);
    nv_p_unregister(NULL);
    assert(!nv_p_entry(gettid()));
    nv_p_register(0xb023f0);
    assert(nv_p_entry(gettid())==0xb023f0);
    cpu_set_t target=g_fast;
    CPU_SET(4,&target); CPU_SET(5,&target);
    assert(!sched_getaffinity(0,sizeof actual,&actual) && CPU_EQUAL(&actual,&target));
    snapshot(1);
    for(volatile int i=0;i<25000000;i++){}
    snapshot(2);
    assert(nv_apply_mask(0,&g_fast));
    nv_q_dispatch(0x8c7720);
    assert(!sched_getaffinity(0,sizeof actual,&actual) && CPU_EQUAL(&actual,&g_fast));
    nv_q_enabled=1;
    nv_q_dispatch(0x123456);
    assert(!sched_getaffinity(0,sizeof actual,&actual) && CPU_EQUAL(&actual,&g_fast));
    nv_q_dispatch(0x8c7720);
    assert(!sched_getaffinity(0,sizeof actual,&actual) && CPU_EQUAL(&actual,&target));
    snapshot(0);
    nv_s_owner=__builtin_thread_pointer();
    for(int mode=2;mode<=3;mode++) {
        assert(nv_apply_mask(0,&g_fast));
        nv_q_enabled=mode;
        nv_q_dispatch(0x8c7720);
        assert(!sched_getaffinity(0,sizeof actual,&actual) && CPU_EQUAL(&actual,&g_fast));
        snapshot(0);
    }
    char line[1024]="FNVCache: session=1 mode=S window=1 frames=300 fps=30 cpu_ms_frame=50 door_skips=0 mismatch=0 failures=0 o_neon=0 o_inverse=0 o_off=0 o_bad=0\n";
    nv_s_primary[0]=300; nv_s_primary[1]=600; nv_s_primary[2]=2;
    nv_q_report(line,sizeof line);
    assert(strstr(line,"s_pairs=300 s_single=600 s_checks=2 s_off=0"));
    assert(!nv_s_primary[0] && !nv_s_primary[1]);
    puts(line);
    puts("PASS P/Q/R/S worker masks and snapshots");
}

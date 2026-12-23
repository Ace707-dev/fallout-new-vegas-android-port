/* NDK standalone smoke test. No game data or APK required. */
#define WP_OWNER
#include "nv_work.h"
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <sched.h>
uint8_t *MEM;
int g_log_level=1;
static CPU cpu;
static volatile unsigned sink;
static void checks(void){
    wp_frame();
    assert(wp.active);
    unsigned value=42;
    wp_compare(WP_RENDER,1,7,0,&value,4);
    wp_compare(WP_RENDER,1,7,0,&value,4);
    ++value;
    wp_compare(WP_RENDER,1,7,0,&value,4);
    wp_compare(WP_RENDER,2,7,0,&value,4);
    assert(wp.stats[WP_RENDER].equal==1 && wp.stats[WP_RENDER].compared==2);
    wp_compare(WP_PCONST,1,0,17,&value,272);
    assert(wp.stats[WP_PCONST].failed==1);
    wp_composition(&cpu);
    wp_frame();
    assert(wp.pair==2);
    wp_compare(WP_RENDER,2,7,0,&value,4);
    assert(wp.stats[WP_RENDER].equal==1);
    wp_composition(&cpu);
    M32(cpu.r[1]+48)=1;
    wp_composition(&cpu);
    M32(0x18000+48)=2;
    wp_composition(&cpu);
    M32(cpu.r[4])=0x666;
    wp_composition(&cpu);
    assert(wp.stats[WP_COMPOSE].equal==1 && wp.stats[WP_COMPOSE].cross==1);
    assert(wp.stats[WP_COMPOSE].compared==3);
    memset(wp.entries,0,2562*sizeof(WPEntry));
    memset(wp.stats,0,sizeof wp.stats);
    wp.frame=wp.pair=wp.active=wp.delay=wp.frames=wp.sampled=0;
    wp.on_ns=wp.off_ns=0;
    puts("PASS device, value, frame, bounds, both transforms and caller");
}
__attribute__((noinline)) static void workload(int profile){
    for(unsigned i=0;i<4000;i++){
        if(profile && wp.active){
            uint64_t t=wp_start(WP_RENDER);
            sink+=i;
            wp_end(WP_RENDER,t);
            unsigned v=i&31;
            wp_compare(WP_RENDER,1,v,0,&v,4);
        }else sink+=i;
    }
    for(unsigned i=0;i<5000;i++){
        cpu.r[1]=0x10000+(i%512)*64;
        if(profile && wp.active){
            wp_composition(&cpu);
            uint64_t t=wp_start(WP_COMPOSE);
            sink+=M32(cpu.r[1]);
            wp_end(WP_COMPOSE,t);
        }else sink+=M32(cpu.r[1]);
    }
}
int main(void){
    MEM=calloc(1,0x40000);assert(MEM);
    cpu.r[4]=0x30000;cpu.r[1]=0x10000;M32(0x30008)=0x18000;
    cpu_set_t cpus;CPU_ZERO(&cpus);CPU_SET(6,&cpus);
    assert(!sched_setaffinity(0,sizeof cpus,&cpus));
    checks();
    for(unsigned i=0;i<5000;i++)workload(0);
    for(unsigned r=0;r<6;r++){
        wp.last=wp_cpu();
        unsigned enabled=(r==1 || r==2 || r==5);
        uint64_t start=wp_cpu();
        for(unsigned i=0;i<600;i++){
            if(enabled)wp_frame();
            workload(enabled);
        }
        printf("synthetic enabled=%u ns_per_frame=%llu\n",enabled,
               (unsigned long long)((wp_cpu()-start)/600));
    }
    free(MEM);
}

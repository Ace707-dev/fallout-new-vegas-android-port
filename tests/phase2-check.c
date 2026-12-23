#define _GNU_SOURCE
#include <assert.h>
#include <sys/stat.h>
static const unsigned fp_addr[]={0xA7F3F0,0xA7FDD0};
#include "../tools/nv_phase2.h"
static void *worker(void *arg){
    unsigned e=fnv_fp_epoch;
    unsigned a=fnv_fp_enter(0,e);
    unsigned b=fnv_fp_enter(1,e);
    unsigned c=fnv_fp_enter(1,e);
    for(volatile unsigned i=0;i<5000;i++){}
    fnv_fp_leave(c);fnv_fp_leave(b);fnv_fp_leave(a);
    assert(fp_slot->stats[0].calls==1 && fp_slot->stats[1].calls==2);
    assert(fp_slot->stats[0].self+fp_slot->stats[1].self==fp_slot->stats[0].inclusive);
    assert(fp_slot->stats[1].outer==fp_slot->stats[1].self);
    return NULL;
}
int main(int argc,char **argv){
    assert(argc==2);
    setenv("FNV_PHASE2","1",1);
    int frames=0;
    fnv_fp_present(argv[1],42,0,0,'S',1,1,0);
    for(unsigned i=1;i<=600;i++){
        if(fnv_fp_epoch){
            assert(i<=300);
            pthread_t t;
            assert(!pthread_create(&t,NULL,worker,NULL));
            pthread_join(t,NULL);
            if(!frames)worker(NULL);
            frames++;
        }
        fnv_fp_present(argv[1],42,i/300,(i-1)%300+1,'S',1+i*33333333ull,1+i*25000000ull,35000000);
    }
    assert(frames==6 && !fp_lost);
    puts("PASS nested recursion, 7 threads, 6 sampled frames, control window");
}

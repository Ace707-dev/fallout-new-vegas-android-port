/* Same synthetic workload with and without -DNV_FP_LIGHT. */
#define _GNU_SOURCE
#include <assert.h>
#include <stdio.h>
static const unsigned fp_addr[]={0x62C250,0xA7F3F0};
#include "../tools/nv_phase2.h"
static volatile unsigned work;
static void *run(void *ignored){
    for(int i=0;i<4000;i++){
        unsigned a=fnv_fp_enter(0,fnv_fp_epoch);
        unsigned b=fnv_fp_enter(1,fnv_fp_epoch);
        for(int j=0;j<30;j++)work=work*13u+11;
        if(b)fnv_fp_leave(b);
        if(a)fnv_fp_leave(a);
    }
    return NULL;
}
int main(int argc,char **argv){
    assert(argc==2);
    setenv("FNV_PHASE2","1",1);
    int measured=0;
    FPTime total=0;
    fnv_fp_present(argv[1],77,0,0,'T',1,1,0);
    for(unsigned i=1;i<=600;i++){
        if(fnv_fp_epoch){
            assert(i<=300);
            FPTime before=fp_clock();
            run(NULL);
            total+=fp_clock()-before;
            pthread_t thread;
            assert(!pthread_create(&thread,NULL,run,NULL));
            pthread_join(thread,NULL);
            ++measured;
        }
        fnv_fp_present(argv[1],77,i/300,(i-1)%300+1,'T',1+i*33333333ull,1+i*20000000ull,34000000);
    }
    assert(measured==6 && !fp_lost && !fp_depth);
    printf("PASS 6 sampled intervals + control. CPU for 48000 main entries = %.3f ms\n",total/1e6);
}

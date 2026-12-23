#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <unistd.h>
#include "nv_pgo.h"
__attribute__((noinline)) static int sample(int x){return x>8?1:2;}
int main(){
    setenv("FNV_PROFILE_DIR",".",1);
    volatile int count=0;
    for(int i=0;i<1000;i++)count+=sample(i);
    nv_profile_checkpoint(42,3);
    if(!access("nv-42.profraw",F_OK))return 1;
    nv_profile_checkpoint(42,4);
    if(access("nv-42.profraw",F_OK))return 2;
    count+=sample(1);
    nv_profile_checkpoint(42,30);
    return access("nv-42.profraw",F_OK) || !access("nv-42.profraw.tmp",F_OK);
}

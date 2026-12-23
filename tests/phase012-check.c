#include "x86.h"
#include "lift_prelude.h"
#include <assert.h>
#include <sys/stat.h>
#include "nv_paths.h"
#include "nv_diag26.h"
unsigned nv_w_flags,nv_w_dx_flags;
#include "nv_sweep.h"
uint8_t *MEM;
static int fp_thermal(void){return 0;}
static int fp_read(const char *p){return 42;}
bool rt_is_callable(uint32_t pc){return pc==0x1000u;}
int g_log_level;
int main(void){
    MEM=calloc(1,262144);assert(MEM);
    assert(!nv_span32(0x2d,0x107)&&!nv_span32(0xFFFFFF00u,0x107));
    assert(!nv_actor_ok(0x006d006c)&&!nv_actor_ok(0));
    unsigned p=0x19000;
    M32(p)=0x20000;M32(0x201f4)=0x1000;
    M32(p+24)=0x21000;
    assert(!nv_actor_ok(p));
    M32(0x21000)=0x1000;
    assert(nv_actor_ok(p));
    M32(p+64)=1;M32(p+24)=0;assert(nv_actor_ok(p));
    mkdir("port",0700);
    sweep=1;
    for(unsigned n=1;n<=3;n++)nv_next(".",1,n,500000,0);
    assert(sweep_ready && sweep_step==0);
    for(unsigned n=4;n<=113;n++){
        assert(nv_w_flags==presets[(n-4)/10] && nv_w_flags==nv_w_dx_flags);
        nv_next(".",1,n,500000,0);
    }
    assert(!sweep && !nv_w_flags);
    sweep=1;sweep_index=1;sweep_step=4;apply_flags(1);
    nv_next(".",2,1,0,0);
    assert(!sweep_step && sweep);
    nv_next(".",2,2,500000,1);
    assert(!sweep && !nv_w_dx_flags && !nv_w_flags);
    nv_event(1,45,7);nv_mark(0x6d5490);nv_snapshot(1,7,87,500000);
    assert(diag_counts[1]==1 && diag_last[1]==45 && diag_recent[0]==0x6d5490 && diag_state[6]==500000);
    puts("PASS 0x2D, patrol 006d006c, invalid/valid virtual target, 11 blocks, pause, shutdown, diagnostics");
}

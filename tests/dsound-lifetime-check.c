#include <assert.h>
#include <stdatomic.h>
#include <sys/mman.h>
#include <sched.h>
#include "dsound.c"

#undef main
uint8_t *MEM;
int g_log_level = 1;
void rt_fatal(const char *fmt, ...) { fprintf(stderr, "%s\n",fmt); abort(); }

enum { DESC=0x20000, IID3=0x21000, IIDBASE=0x22000, OUT=0x23000, SP=0x10000 };
static uint32_t invoke(ShimFn fn, uint32_t sp, unsigned argc, uint32_t g,
                       uint32_t arg1, uint32_t arg2, uint32_t arg3) {
    CPU cpu = {0};
    cpu.r[4] = sp;
    M32(sp) = 0xAEB047;
    M32(sp+4)=g; M32(sp+8)=arg1; M32(sp+12)=arg2; M32(sp+16)=arg3;
    fn(&cpu);
    assert(cpu.r[4] == sp+4+4*argc);
    return cpu.r[0];
}
#define ONE(f,g) invoke(shim_##f,SP,1,g,0,0,0)
static uint32_t create(void) {
    assert(!invoke(shim_ds_CreateSoundBuffer,SP,4,0,DESC,OUT,0));
    return M32(OUT);
}
static uint32_t query(uint32_t g) {
    assert(!invoke(shim_dsb_QueryInterface,SP,3,g,IID3,OUT,0));
    return M32(OUT);
}
static _Atomic int ready, running;
static void *mixer(void *ignored) {
    float out[128];
    while (atomic_load(&running)) {
        mix_cb(NULL,(Uint8*)out,sizeof(out));
        sched_yield();
    }
    return NULL;
}
typedef struct { ShimFn f; uint32_t g; } Drop;
static void *drop(void *arg) {
    Drop *d=arg;
    atomic_fetch_add(&ready,1);
    while (atomic_load(&ready)<2) sched_yield();
    assert(!invoke(d->f,SP+0x1000,1,d->g,0,0,0));
    return NULL;
}
static void race(Drop a,Drop b) {
    pthread_t t;
    atomic_store(&ready,0);
    assert(!pthread_create(&t,NULL,drop,&a));
    atomic_fetch_add(&ready,1);
    while (atomic_load(&ready)<2) sched_yield();
    assert(!invoke(b.f,SP,1,b.g,0,0,0));
    assert(!pthread_join(t,NULL));
}
static void empty(void) {
    for (int i=0;i<MAX_BUFFERS;i++) assert(!g_bufs[i]);
}

int main(void) {
    MEM=mmap(NULL,1ull<<32,PROT_READ|PROT_WRITE,MAP_PRIVATE|MAP_ANONYMOUS|MAP_NORESERVE,-1,0);
    assert(MEM!=MAP_FAILED);
    k_dsb.vtbl=0x20194a00; k_spatial_buffer.vtbl=0x20194c30; k_listener.vtbl=0x20194b00;
    M32(DESC+4)=DSBCAPS_CTRL3D;
    M32(DESC+8)=4096;
    memcpy(MEM+IID3,iid_spatial_buffer,16);
    uint32_t g=create(), s=query(g);
    unsigned calls=0;
    do { assert(++calls<5); } while(ONE(dsb_Release,g));
    assert(calls==1 && buf_lookup(s,1) && !buf_lookup(g,0));
    assert(!ONE(dsb_Release,g));
    assert(!invoke(shim_ds3d_QueryInterface,SP,3,s,IIDBASE,OUT,0));
    assert(M32(OUT)==g && ONE(dsb_AddRef,g)==2 && ONE(dsb_Release,g)==1);
    assert(ONE(ds3d_AddRef,s)==2 && ONE(ds3d_Release,s)==1);
    assert(!ONE(dsb_Release,g) && !ONE(ds3d_Release,s)); empty();
    puts("PASS drain to zero, base reacquisition, extra releases and both AddRefs");
    g=create(); s=query(g);
    assert(query(g)==s && ONE(ds3d_Release,s)==1 && !ONE(ds3d_Release,s));
    uint32_t s2=query(g);
    assert(s!=s2 && !ONE(ds3d_Release,s) && buf_lookup(s2,1));
    assert(!ONE(ds3d_Release,s2) && !ONE(dsb_Release,g)); empty();
    M32(DESC+4)|=1;
    memcpy(MEM+IID3,iid_listener,16);
    g=create(); s=query(g);
    assert(!ONE(dsb_Release,g) && !ONE(dsl_CommitDeferredSettings,s) && !ONE(ds3d_Release,s)); empty();
    M32(DESC+4)=DSBCAPS_CTRL3D;
    memcpy(MEM+IID3,iid_spatial_buffer,16);
    puts("PASS spatial-first, reacquire spatial interface, primary listener");
    g=create(); s=query(g);
    uint32_t idx=M32(g+8), gen=M32(g+12);
    M32(g+8)=UINT32_MAX; assert(!ONE(dsb_Release,g)); M32(g+8)=idx;
    M32(g+12)++; assert(!ONE(dsb_Release,g)); M32(g+12)=gen;
    assert(!ONE(ds3d_Release,g) && !ONE(dsb_Release,s) && buf_lookup(g,0) && buf_lookup(s,1));
    assert(!ONE(dsb_Release,g) && !ONE(ds3d_Release,s)); empty();
    puts("PASS invalid slot, generation and interface mismatch rejected");
    uint32_t many[MAX_BUFFERS];
    for(unsigned i=0;i<MAX_BUFFERS;i++) many[i]=create();
    assert(invoke(shim_ds_DuplicateSoundBuffer,SP,3,0,many[0],OUT,0)==DS_NOMEM);
    assert(buf_lookup(many[0],0)->d->refs==1);
    for(unsigned i=0;i<MAX_BUFFERS;i++) assert(!ONE(dsb_Release,many[i]));
    empty();
    puts("PASS full registry rolls back shared data reference");
    pthread_t mt;
    atomic_store(&running,1);
    assert(!pthread_create(&mt,NULL,mixer,NULL));
    for(unsigned i=0;i<200;i++){
        g=create(); s=query(g);
        assert(!invoke(shim_ds_DuplicateSoundBuffer,SP,3,0,g,OUT,0));
        uint32_t dup=M32(OUT);
        assert(buf_lookup(dup,0)->d==buf_lookup(g,0)->d && buf_lookup(g,0)->d->refs==2);
        assert(!invoke(shim_dsb_Play,SP,4,dup,0,0,1));
        race((Drop){shim_dsb_Release,g},(Drop){shim_ds3d_Release,s});
        assert(buf_lookup(dup,0)->d->refs==1);
        race((Drop){shim_dsb_Release,dup},(Drop){shim_dsb_Release,dup});
        g=create(); s=query(g);
        assert(!ONE(dsb_Release,g));
        race((Drop){shim_ds3d_Release,s},(Drop){shim_ds3d_Release,s});
        g=create();
        assert(!invoke(shim_ds_DuplicateSoundBuffer,SP,3,0,g,OUT,0));
        race((Drop){shim_dsb_Release,g},(Drop){shim_dsb_Release,M32(OUT)});
    }
    atomic_store(&running,0); assert(!pthread_join(mt,NULL)); empty();
    puts("PASS 800 two-thread races with concurrent mixer: base vs spatial, duplicate releases, shared data");
    for(unsigned i=0;i<DS_RETIRED;i++){
        g=create(); s=query(g);
        assert(!ONE(dsb_Release,g) && !ONE(ds3d_Release,s));
    }
    empty();
    puts("PASS 8192 further retirements, no active buffer slots");

    return 0;
}

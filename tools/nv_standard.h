#pragma once
// Included after nv_render_profile.h in the bridge translation unit.
namespace nv_standard {
// 0 inactive, 1 direct calls, 2 D3D9, 3 nested or unsampled Standard.
static thread_local unsigned scope;
static std::atomic<unsigned> passes[2]{};
static const char* const names[]={
    "collector","setup","prepare_a","prepare_b","update_a","update_b",
    "alpha","reset","shadow_test","submit","geo_end","shader_end",
    "vs_const","ps_const","state","bind","buffers","device_draw"
};
static nv_render::Bucket stats[sizeof(names)/sizeof(*names)];
static void record(unsigned id,uint64_t start){
    const auto end=nv_render::clock_ns();
    if(!start || end<start)return;
    stats[id].cpu.fetch_add(end-start,std::memory_order_relaxed);
    stats[id].samples.fetch_add(1,std::memory_order_relaxed);
}
// Only time outer bridge calls on the bridge-only subsample. This covers
// cache hits as well as calls reaching DXVK, including early returns.
struct Bridge {
    unsigned id;
    uint64_t start=0;
    explicit Bridge(unsigned i):id(i){
        if(scope==2){scope=3;start=nv_render::clock_ns();if(!start)scope=2;}
    }
    ~Bridge(){if(start){record(id,start);scope=2;}}
};
static void append(char* line,size_t cap){
    size_t n=strlen(line);
    if(!n || n>=cap)return;
    --n;
    int len=snprintf(line+n,cap-n," g_stages=%u g_bridge=%u",
        passes[0].exchange(0),passes[1].exchange(0));
    if(len<0 || size_t(len)>=cap-n)return;
    n+=len;
    for(unsigned i=0;i<sizeof(stats)/sizeof(*stats);++i){
        len=snprintf(line+n,cap-n," g_%s=%u,%llu",names[i],
            stats[i].samples.exchange(0),(unsigned long long)stats[i].cpu.exchange(0));
        if(len<0 || size_t(len)>=cap-n)return;
        n+=len;
    }
    if(n+1<cap){line[n]='\n';line[n+1]=0;}
}
}
extern "C" unsigned fnv_std_enter(void){
    using namespace nv_standard;
    unsigned prev=scope;
    if(!nv_experiment::standard_profile())return prev;
    scope=3;
    if(!prev){
        static thread_local uint32_t x=0xb98e80u;
        x^=x<<13;x^=x>>17;x^=x<<5;
        // Each group gets ~1 in 128 passes. No shared RNG with mode F.
        if((x&127u)<2){
            scope=1+(x&1u);
            passes[scope-1].fetch_add(1,std::memory_order_relaxed);
        }
    }
    return prev;
}
extern "C" unsigned fnv_std_stages(void){return nv_standard::scope==1;}
extern "C" void fnv_std_leave(unsigned prev){nv_standard::scope=prev;}
extern "C" unsigned long long fnv_std_clock(void){return nv_render::clock_ns();}
extern "C" void fnv_std_end(unsigned kind,unsigned long long start){
    nv_standard::record(kind,start);
}

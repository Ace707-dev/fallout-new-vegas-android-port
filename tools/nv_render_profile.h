#pragma once
#include <atomic>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <ctime>

// Included once by nv_experiment.h. Times are inclusive and overlap.
namespace nv_render {
static const char* const names[]={"prep","draw","batch","standard","skinned","transform"};
struct Bucket {
    std::atomic<unsigned> calls{0},samples{0};
    std::atomic<uint64_t> cpu{0};
};
static Bucket buckets[6];
static Bucket baseline;
static std::atomic<unsigned> events[5]{};
static uint64_t clock_ns(){
    timespec ts{};
    if(clock_gettime(CLOCK_THREAD_CPUTIME_ID,&ts))return 0;
    return uint64_t(ts.tv_sec)*1000000000ull+ts.tv_nsec;
}
// Randomize the sample phase so repeated draw sequences do not select
// the same mesh every frame. Never touch the game's RNG.
static bool sample(){
    static thread_local uint32_t x=0x2b9f711du;
    x^=x<<13; x^=x>>17; x^=x<<5;
    return !(x&63u);
}
static void append(char* line,size_t cap){
    using namespace std;
    size_t n=strlen(line);
    if(!n || n>=cap)return;
    --n;
    for(unsigned i=0;i<6;++i){
        auto& b=buckets[i];
        unsigned calls=b.calls.exchange(0,memory_order_relaxed);
        unsigned samples=b.samples.exchange(0,memory_order_relaxed);
        auto cpu=b.cpu.exchange(0,memory_order_relaxed);
        // Raw totals allow pooling across windows, including sparse paths.
        int used=snprintf(line+n,cap-n," %s_calls=%u %s_samples=%u %s_sample_ns=%llu",
            names[i],calls,names[i],samples,names[i],(unsigned long long)cpu);
        if(used<0 || size_t(used)>=cap-n)return;
        n+=used;
    }
    unsigned counts[5];
    for(unsigned i=0;i<5;++i)counts[i]=events[i].exchange(0,memory_order_relaxed);
    snprintf(line+n,cap-n," prep_reuse=%u prep_slow=%u draw_skin=%u draw_indexed=%u draw_plain=%u clock_samples=%u clock_ns=%llu\n",
             counts[0],counts[1],counts[2],counts[3],counts[4],
             baseline.samples.exchange(0,memory_order_relaxed),
             (unsigned long long)baseline.cpu.exchange(0,memory_order_relaxed));
}
}
extern "C" unsigned long long fnv_render_begin(unsigned kind){
    if(!nv_experiment::render_profile())return 0;
    nv_render::buckets[kind].calls.fetch_add(1,std::memory_order_relaxed);
    return nv_render::sample()?nv_render::clock_ns():0;
}
extern "C" void fnv_render_end(unsigned kind,unsigned long long start){
    auto end=nv_render::clock_ns();
    if(!start || end<start)return;
    // Estimate clock cost on the same thread at its current frequency.
    static thread_local unsigned probes;
    if((++probes&15u)==0){
        auto t0=nv_render::clock_ns();
        auto t1=nv_render::clock_ns();
        if(t0 && t1>=t0){
            nv_render::baseline.cpu.fetch_add(t1-t0,std::memory_order_relaxed);
            nv_render::baseline.samples.fetch_add(1,std::memory_order_relaxed);
        }
    }
    auto& b=nv_render::buckets[kind];
    b.cpu.fetch_add(end-start,std::memory_order_relaxed);
    b.samples.fetch_add(1,std::memory_order_relaxed);
}
extern "C" void fnv_render_event(unsigned kind){
    if(nv_experiment::render_profile())
        nv_render::events[kind].fetch_add(1,std::memory_order_relaxed);
}

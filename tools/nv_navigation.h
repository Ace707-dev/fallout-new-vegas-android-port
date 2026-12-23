#pragma once
#include <atomic>
#include <mutex>
#include <cstdio>
#include <cstring>
#include <ctime>
#include <unistd.h>

namespace nv_navigation {
struct Window {
    unsigned calls[3],scans,doors,queries,skips;
    unsigned long long cpu[3],peak;
};
static Window w{};
static std::mutex gate;
static thread_local unsigned request;
static unsigned reports;
// Diagnostic reads only on rejected connections. An inaccessible guest page
// must never turn the report itself into a second fault.
static unsigned word(unsigned char* mem,unsigned base,unsigned offset) {
    if(!mem || base<0x10000u || (base&3u) || base>0xfffffffcu-offset)return 0;
    int fd[2];
    if(pipe(fd))return 0;
    unsigned v=0;
    if(write(fd[1],mem+base+offset,4)!=4 || read(fd[0],&v,4)!=4)v=0;
    close(fd[0]); close(fd[1]);
    return v;
}
static unsigned take_skips(){
    std::lock_guard<std::mutex> lock(gate);
    unsigned n=w.skips;w={};return n;
}
static void append(char* line,size_t cap,uint64_t elapsed) {
    Window a;
    {std::lock_guard<std::mutex> lock(gate);a=w;w={};}
    size_t n=strlen(line);
    if(!n||n>=cap)return;
    snprintf(line+n-1,cap-n+1,
        " paths=%u paths_s=%.2f path_cpu_ms=%.3f path_peak_ms=%.3f astar=%u astar_cpu_ms=%.3f tasks=%u task_cpu_ms=%.3f scans=%u doors=%u teleport_checks=%u door_skips=%u\n",
        a.calls[0],elapsed?a.calls[0]*1e9/elapsed:0.,a.cpu[0]/1e6,a.peak/1e6,
        a.calls[1],a.cpu[1]/1e6,a.calls[2],a.cpu[2]/1e6,a.scans,a.doors,a.queries,a.skips);
}
}
extern "C" unsigned fnv_nav_begin(unsigned req) {
    unsigned prior=nv_navigation::request;
    nv_navigation::request=req;
    return prior;
}
extern "C" void fnv_nav_end(unsigned prior){nv_navigation::request=prior;}
extern "C" unsigned long long fnv_nav_clock(){
#ifdef NV_MINIMAL_PROFILE
    if(NV_MINIMAL_PROFILE)return 0;
#endif
    timespec t{};
    if(clock_gettime(CLOCK_THREAD_CPUTIME_ID,&t))return 0;
    return (unsigned long long)t.tv_sec*1000000000ull+t.tv_nsec;
}
extern "C" void fnv_nav_cost(unsigned kind,unsigned long long start) {
    using namespace nv_navigation;
    if(!start)return;
    auto end=fnv_nav_clock();
    auto delta=start && end>=start?end-start:0;
    std::lock_guard<std::mutex> lock(gate);
    ++w.calls[kind];w.cpu[kind]+=delta;
    if(!kind && delta>w.peak)w.peak=delta;
}
extern "C" void fnv_nav_scan(unsigned count,unsigned queries) {
#ifdef NV_MINIMAL_PROFILE
    if(NV_MINIMAL_PROFILE)return;
#endif
    using namespace nv_navigation;
    std::lock_guard<std::mutex> lock(gate);
    ++w.scans;w.doors+=count;w.queries+=queries;
}
extern "C" void fnv_nav_skip(unsigned char* mem,unsigned site,unsigned index,unsigned door,unsigned bad) {
    using namespace nv_navigation;
    unsigned seq;
    {std::lock_guard<std::mutex> lock(gate);++w.skips;seq=++reports;}
    if(seq>8 && (seq&(seq-1)))return;
    // Layout inferred from the decomp. Never use these IDs to make game decisions.
    unsigned actor=word(mem,request,8);
    fprintf(stderr,"FNVNav: skip=%u tid=%d site=%08x request=%08x actor_hint=%08x src_hint=%08x dst_hint=%08x door_index=%u door=%08x door_form=%08x invalid=%08x\n",
        seq,(int)gettid(),site,request,word(mem,actor,12),
        word(mem,word(mem,request,0x24),12),word(mem,word(mem,request,0x4c),12),
        index,door,word(mem,door,12),bad);
}

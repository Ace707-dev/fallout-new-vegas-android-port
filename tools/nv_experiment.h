#pragma once
#include <algorithm>
#include <atomic>
#include <cstdlib>
#include <ctime>
#include <cstdio>

namespace nv_experiment {
// Read once in the game process, after SDL has set up the environment.
static char mode() {
    static const char selected=[] {
        const char *p=getenv("FNV_CACHE_MODE");
        char m=p && *p>='A' && *p<='S' && !p[1] ? *p : 'A';
        fprintf(stderr,"FNVCache: mode=%c\n",m);
        return m;
    }();
    return selected;
}
#ifdef NV_THREAD_PROFILE
extern "C" void nv_light_report(char*,size_t);
extern "C" void nv_q_report(char*,size_t);
extern "C" void nv_p_snapshot(long long,unsigned);
#endif
static bool lean(){return mode()>='O';}
static bool minimal(){return mode()>='I';}
static bool render_profile(){return mode()>='F' && !minimal();}
static bool standard_profile(){return mode()>='G' && !minimal();}
static bool sampler(){return mode()=='C'||mode()=='D'||mode()>='E';}
static bool vertex(){return mode()=='B'||mode()=='D'||mode()>='E';}
}
#define NV_MINIMAL_PROFILE nv_experiment::minimal()
#include "nv_navigation.h"
#undef NV_MINIMAL_PROFILE
namespace nv_experiment {
static bool pixel(){return mode()>='E';}
// One counter per completed light update, including the base register.
// No extra reads of guest data or change to the order of shader writes.
static std::atomic<unsigned> light_histogram[9]{};
}
extern "C" void fnv_light_update(unsigned writes) {
    using namespace nv_experiment;
    if(!writes || minimal())return;
    if(writes>=9) light_histogram[8].fetch_add(writes-8,std::memory_order_relaxed);
    light_histogram[std::min(writes,8u)-1].fetch_add(1,std::memory_order_relaxed);
}
#define NV_CACHE_EXPERIMENT
#include "nv_sampler.h"
#undef NV_CACHE_EXPERIMENT
#include "nv_render_profile.h"
#include "nv_standard.h"
#include "nv_matrix.h"
#include "nv_projection.h"
#include "nv_pairs.h"

namespace nv_experiment {
// O keeps the live correctness checks but only reports sampled work.
static void guard_report(char* line,size_t cap){
    size_t n=strlen(line);
    if(!n || n>=cap)return;
    unsigned inverse=0,bad=0,disabled=0;
    for(unsigned i=0;i<7;i++){
        auto& r=nv_matrix::routes[i];
        inverse+=r.checks.exchange(0);
        bad+=r.bad.exchange(0);
        if(r.off.load())disabled|=1u<<i;
    }
    auto& w=nv_projection::wvp;
    if(w.off.load())disabled|=1u<<7;
    snprintf(line+n-1,cap-n+1," o_inverse=%u o_neon=%u o_bad=%u o_off=%u\n",
        inverse,w.checks.exchange(0),bad+w.bad.exchange(0),disabled);
}
static uint64_t ns(clockid_t id) {
    timespec t{};
    clock_gettime(id,&t);
    return uint64_t(t.tv_sec)*1000000000ull+t.tv_nsec;
}
// Present intervals, not SurfaceFlinger timestamps. Mark menu/loading stalls
// instead of silently discarding them. Only the presenting thread records time.
static void present(){
    static thread_local struct Window {
        uint64_t start,prev,cpu,intervals[300];
        unsigned n,window;
        time_t session;
    } w{};
    uint64_t now=ns(CLOCK_MONOTONIC);
    if(!w.prev){
        w.start=w.prev=now; w.cpu=ns(CLOCK_PROCESS_CPUTIME_ID); w.session=time(nullptr);
        (void)mode();
#ifdef NV_THREAD_PROFILE
        if(mode()>='P')nv_p_snapshot(w.session,0);
#endif
        return;
    }
    w.intervals[w.n++]=now-w.prev; w.prev=now;
    if(w.n!=300)return;
    auto cpu=ns(CLOCK_PROCESS_CPUTIME_ID);
    std::sort(w.intervals,w.intervals+300);
    nv_sampler::Stats s{};
    nv_vcache::Stats v{},p{};
    if(mode()!='A'){
        std::lock_guard<std::mutex> lock(nv_sampler::gate);
        s=nv_sampler::state; v=nv_vcache::state; p=nv_vcache::pixel_state;
        static_cast<nv_vcache::Stats&>(nv_vcache::pixel_state)={};
        static_cast<nv_sampler::Stats&>(nv_sampler::state)={};
        static_cast<nv_vcache::Stats&>(nv_vcache::state)={};
    }
    unsigned h[9]{},calls=0,writes=0;
    if(!minimal())for(unsigned i=0;i<9;++i) {
        h[i]=light_histogram[i].exchange(0,std::memory_order_relaxed);
        if(i<8){calls+=h[i];writes+=h[i]*(i+1);}
    }
    writes+=h[8];
    char line[3900];
    ++w.window;
#ifdef NV_THREAD_PROFILE
    if(mode()>='P')nv_p_snapshot(w.session,w.window);
#endif
    if(!minimal())snprintf(line,sizeof line,
        "FNVCache: session=%lld mode=%c window=%u frames=300 fps=%.2f cpu_ms_frame=%.3f p95_ms=%.2f max_ms=%.2f vs=%u vs_skip=%u sampler=%u sampler_skip=%u checks=%u mismatch=%u failures=%u ps=%u ps_skip=%u ps_checks=%u ps_mismatch=%u ps_failures=%u light_calls=%u light_writes=%u light_hist=%u,%u,%u,%u,%u,%u,%u,%u\n",
        (long long)w.session,mode(),w.window,300e9/double(now-w.start),
        double(cpu-w.cpu)/300e6,w.intervals[284]/1e6,w.intervals[299]/1e6,
        v.calls,v.hits,s.calls,s.hits,v.checks+s.checks+p.checks,
        v.mismatches+s.misses+p.mismatches,v.failures+s.failures+p.failures,
        p.calls,p.hits,p.checks,p.mismatches,p.failures,calls,writes,
        h[0],h[1],h[2],h[3],h[4],h[5],h[6],h[7]);
    if(minimal()){
        snprintf(line,sizeof line,
            "FNVCache: session=%lld mode=%c window=%u frames=300 fps=%.2f cpu_ms_frame=%.3f p95_ms=%.2f max_ms=%.2f mismatch=%u failures=%u door_skips=%u\n",
            (long long)w.session,mode(),w.window,300e9/double(now-w.start),double(cpu-w.cpu)/300e6,
            w.intervals[284]/1e6,w.intervals[299]/1e6,v.mismatches+s.misses+p.mismatches,
            v.failures+s.failures+p.failures,nv_navigation::take_skips());
        if(lean())guard_report(line,sizeof line);
        else{
            nv_matrix::minimal_report(line,sizeof line);
            if(mode()>='K')nv_projection::report(line,sizeof line);
            if(mode()>='M')nv_pairs::report(line,sizeof line);
        }
    }else nv_navigation::append(line,sizeof line,now-w.start);
    if(render_profile()) nv_render::append(line,sizeof line);
    if(standard_profile()) nv_standard::append(line,sizeof line);
    if(mode()=='H') nv_matrix::append(line,sizeof line);
#ifdef NV_THREAD_PROFILE
    if(mode()>='Q')nv_q_report(line,sizeof line);
    nv_light_report(line,sizeof line);
#endif
    fputs(line,stderr);
    char path[1100];
    snprintf(path,sizeof path,"%s/port/cache-experiment.log",g_game_dir);
    if(FILE *out=fopen(path,"a")){fputs(line,out);fclose(out);}
    w.start=now; w.cpu=cpu; w.n=0;
}
}

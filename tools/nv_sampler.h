#pragma once
#include <atomic>
#include <cstdint>
#include <cstring>
#include <sys/system_properties.h>

#include <mutex>

// Shared metadata only. Never hold the mutex while calling the driver, including
// GetSamplerState, which can reenter the bridge or wait for another thread.
namespace nv_sampler {
static std::mutex gate;
static std::atomic<unsigned> recording{0};
static unsigned fences;
static uint64_t epoch=1;
struct Fence {
    Fence(){ std::lock_guard<std::mutex> lock(gate); ++fences; ++epoch; }
    ~Fence(){ std::lock_guard<std::mutex> lock(gate); ++epoch; --fences; }
    Fence(const Fence&)=delete;
    Fence& operator=(const Fence&)=delete;
};
struct Entry {
    uint64_t stamp, revision;
    unsigned pending, writer;
    uint32_t value;
};
struct Stats {
    unsigned calls, hits, checks, misses, failures, overlaps, cross, bypass, stale;
};
struct State : Stats {
    void *device;
    unsigned mode, frames, threads;
    Entry entries[16][14];
};
static State state{};
static thread_local unsigned thread_id;
static unsigned mode(){
    char p[PROP_VALUE_MAX]={};
    __system_property_get("debug.fnv.sampler",p);
    return !strcmp(p,"0") ? 1u : !strcmp(p,"check") ? 3u : 2u;
}
static void present(){
    Stats stats;
    unsigned m,threads;
    {
        std::lock_guard<std::mutex> lock(gate);
        if(++state.frames%300) return;
        stats=state;
        static_cast<Stats&>(state)={};
        m=state.mode; threads=state.threads;
    }
    LOG("nv-sampler frames=300 mode=%u calls=%u avoided=%u checks=%u mismatches=%u failures=%u threads=%u cross_hits=%u overlaps=%u bypass=%u stale=%u recording=%u",
        m,stats.calls,stats.hits,stats.checks,stats.misses,stats.failures,threads,
        stats.cross,stats.overlaps,stats.bypass,stats.stale,recording.load());
}
template<class Send,class Read>
static int32_t set(void *device,unsigned stage,unsigned type,uint32_t value,bool trace,Send send,Read read){
#ifdef NV_CACHE_EXPERIMENT
    if(!nv_experiment::sampler()) return send();
#endif
    std::unique_lock<std::mutex> lock(gate);
    State &s=state;
    if(!thread_id) thread_id=++s.threads;
    if(!s.mode){
#ifdef NV_CACHE_EXPERIMENT
        s.mode=2;
#else
        s.mode=mode();
#endif
        LOG("nv-sampler start mode=%u shared=1",s.mode);
    }
    ++s.calls;
    if(!device || stage>=16 || !type || type>13 || s.mode==1){
        ++s.bypass;
        lock.unlock();
        return send();
    }
    if(s.device!=device){s.device=device;++epoch;}
    Entry &e=s.entries[stage][type];
    bool cacheable=!trace && !fences && !recording.load();
    if(cacheable && !e.pending && e.stamp==epoch && e.value==value){
        if(s.mode==3 || (s.hits&1023u)==0){
            ++s.checks;
            const uint64_t version=epoch, ticket=++e.revision;
            // A concurrent setter must submit its value while this read is pending.
            e.stamp=0;
            lock.unlock();
            uint32_t actual=0;
            bool ok=read(&actual);
            lock.lock();
            if(version!=epoch || ticket!=e.revision || s.mode==1){
                ++s.stale;
                cacheable=false;
            }else if(!ok || actual!=value){
                ++s.misses; s.mode=1; ++epoch;
                lock.unlock();
                LOG("nv-sampler disabled stage=%u type=%u expected=%08x read=%08x ok=%u",
                    stage,type,value,actual,(unsigned)ok);
                return send();
            }else e.stamp=epoch;
        }
        if(cacheable){
            ++s.hits;
            s.cross+=e.writer!=thread_id;
            return 0;
        }
    }
    // Overlapping writes have no reliable completion order. Neither may
    // publish its value; the next uncontended successful write repopulates.
    const bool overlap=e.pending++!=0;
    if(overlap) ++s.overlaps;
    if(!cacheable) ++s.bypass;
    const uint64_t version=epoch,ticket=++e.revision;
    e.stamp=0;
    lock.unlock();
    int32_t hr=send();
    lock.lock();
    --e.pending;
    if(hr!=0) ++s.failures;
    else if(cacheable && !overlap && ticket==e.revision && version==epoch && s.mode!=1){
        e.value=value; e.writer=thread_id; e.stamp=epoch;
    }else ++s.stale;
    return hr;
}
}

// Float constants are addressed in overlapping ranges of float4 registers.
// Only skip a request when every register matches on this device and epoch.
// Concurrent setters invalidate the corresponding shader shadow, including disjoint writes.
namespace nv_vcache {
using nv_sampler::gate;
struct Stats {
    unsigned calls,hits,checks,mismatches,bypass,overlaps,failures;
};
struct State : Stats {
    unsigned mode,frames,pending;
    uint64_t revision,stamp;
    void *device;
    uint32_t words[1024],valid[8];
};
static State state{};
static void present(){
    Stats st;
    unsigned m;
    {
        std::lock_guard<std::mutex> lock(gate);
        if(++state.frames%300)return;
        st=state; m=state.mode;
        static_cast<Stats&>(state)={};
    }
    LOG("nv-vcache mode=%u calls=%u avoided=%u checks=%u mismatches=%u bypass=%u overlaps=%u failures=%u",
        m,st.calls,st.hits,st.checks,st.mismatches,st.bypass,st.overlaps,st.failures);
}
static State pixel_state{};
template<bool Pixel=false,class Send,class Read>
static int32_t set(void *dev,unsigned base,unsigned count,const void *src,bool trace,Send send,Read read){
#ifdef NV_CACHE_EXPERIMENT
    if(!(Pixel ? nv_experiment::pixel() : nv_experiment::vertex())) return send(src);
#endif
    std::unique_lock<std::mutex> lock(gate);
    State &s=Pixel ? pixel_state : state;
    constexpr unsigned limit=Pixel ? 224u : 256u;
    if(!s.mode){
#ifdef NV_CACHE_EXPERIMENT
        s.mode=2;
#else
        char p[PROP_VALUE_MAX]={};
        __system_property_get("debug.fnv.vcache",p);
        s.mode=!strcmp(p,"0")?1u:!strcmp(p,"check")?3u:2u;
#endif
        LOG("nv-%s start mode=%u",Pixel?"pcache":"vcache",s.mode);
    }
    ++s.calls;
    if(!dev || !src || !count || base>=limit || count>limit-base || s.mode==1 ||
       count>16 || trace || nv_sampler::recording.load() || nv_sampler::fences || s.pending){
        ++s.bypass; ++s.revision; s.stamp=0;
        s.overlaps+=s.pending!=0;
        ++s.pending;
        lock.unlock();
        int32_t result=send(src);
        lock.lock();
        --s.pending;
        return result;
    }
    const uint64_t version=nv_sampler::epoch;
    bool eligible=true;
    if(s.device!=dev || s.stamp!=version){
        memset(s.valid,0,sizeof s.valid);
        s.stamp=version;s.device=dev;
    }
    const uint64_t ticket=++s.revision;
    alignas(16) float snapshot[64];
    size_t bytes=count*16u;
    memcpy(snapshot,src,bytes);
    auto known=[&](unsigned i){return s.valid[i/32] & (1u<<(i%32));};
    bool hit=true;
    for(unsigned i=base;i<base+count;++i)if(!known(i)){hit=false;break;}
    if(hit && !memcmp(s.words+base*4,snapshot,bytes)){
        if(s.mode==3 || (s.hits&1023u)==0){
            ++s.checks; ++s.pending;
            lock.unlock();
            alignas(16) float actual[64];
            bool match=read(actual) && !memcmp(actual,snapshot,bytes);
            lock.lock();
            --s.pending;
            if(ticket!=s.revision || version!=nv_sampler::epoch) eligible=false;
            else if(!match){
                ++s.mismatches; s.stamp=0; s.mode=1;
                lock.unlock();
                LOG("nv-%s disabled base=%u count=%u",Pixel?"pcache":"vcache",base,count);
                return send(snapshot);
            }
        }
        if(eligible){++s.hits;return 0;}
    }
    ++s.pending;
    lock.unlock();
    int32_t hr=send(snapshot);
    lock.lock();
    --s.pending;
    if(hr==0 && eligible && ticket==s.revision && version==nv_sampler::epoch){
        memcpy(s.words+base*4,snapshot,bytes);
        for(unsigned i=base;i<base+count;++i)s.valid[i/32]|=1u<<(i%32);
    }else{
        s.failures+=hr!=0;
        s.stamp=0;
    }
    return hr;
}
}

namespace nv_vs {
struct Sample {
    uint32_t device,tag[256],words[256][4],slot[256];
    unsigned calls,vectors,known,same,full,large,partial;
};
static thread_local Sample v{};
static void observe(unsigned frame,unsigned device,unsigned base,unsigned n,const void *src){
    if(!src || !n || base>=256 || n>256-base){++v.large;return;}
    if(device!=v.device){memset(v.tag,0,sizeof v.tag);v.device=device;}
    ++v.calls; v.vectors+=n; ++v.slot[base];
    unsigned equal=0;
    for(unsigned i=0;i<n;i++){
        unsigned r=base+i;
        const unsigned char *value=(const unsigned char*)src+16*i;
        if(v.tag[r]==frame){
            ++v.known;
            if(!memcmp(value,v.words[r],16)){++equal;continue;}
        }
        memcpy(v.words[r],value,16);
        v.tag[r]=frame;
    }
    v.same+=equal;
    v.full+=equal==n;
    v.partial+=equal>0 && equal<n;
}
static void report(){
    if(!v.calls)return;
    unsigned top=0;
    for(unsigned i=1;i<256;i++)if(v.slot[i]>v.slot[top])top=i;
    LOG("nv-vs calls=%u vectors=%u known=%u equal=%u full=%u partial=%u omitted=%u top_start=%u top_calls=%u",
        v.calls,v.vectors,v.known,v.same,v.full,v.partial,v.large,top,v.slot[top]);
    memset(&v,0,sizeof v);
}
}

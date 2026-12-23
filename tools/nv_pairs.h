#pragma once
#include <atomic>
#include <cstdint>
#include <cstdio>
#include <cstring>

// History holds identities only. Never retain host pointers between calls.
namespace nv_pairs {
struct Pair {
    void *device,*resource;
    uint64_t dev,key;
};
#ifdef NV_PAIR_REGISTRY
Pair resolve(uint32_t device,uint32_t resource){
    std::lock_guard<std::recursive_mutex> l(g_lock);
    ComLookup d{},r{};
    auto *dev=device?lookup_locked(device,&d,"lookup-rejected"):nullptr;
    auto *obj=resource?lookup_locked(resource,&r,"lookup-rejected"):nullptr;
    return {dev,obj,(uint64_t(d.slot.generation)<<32)|device,
                    (uint64_t(r.slot.generation)<<32)|resource};
}
#else
Pair resolve(uint32_t device,uint32_t resource);
enum Kind : unsigned {Stream,Indices,Declaration,FVF,Texture,VS,PS,Count};
struct Counts {
    std::atomic<unsigned> calls{0},paired{0},repeats{0},errors{0},bypass{0};
};
static Counts counts[Count];
static std::atomic<unsigned> epoch{1},next_thread{1},writer{0};
struct Binding {
    uint64_t key;
    unsigned offset,stride,kind;
    bool valid;
};
struct History {
    uint64_t device;
    unsigned stamp;
    Binding slots[18]; // 16 streams, indices, shared declaration/FVF
};
static thread_local History state{};
static void invalidate(){
    if(nv_experiment::mode()=='M'||nv_experiment::mode()=='N')epoch.fetch_add(1,std::memory_order_relaxed);
}
// Only N suppresses redundant bindings. Do not hold any mutex across DXVK.
// A competing/reentrant call always goes through and invalidates both sides.
static std::atomic<unsigned> barriers{0};
struct Fence {
    bool active;
    Fence():active(nv_experiment::mode()=='N'){
        if(active)++barriers;
        invalidate();
    }
    ~Fence(){if(active){invalidate();--barriers;}}
};
struct CacheStats {
    std::atomic<unsigned> skipped{0},checks{0},bad{0},verified{0};
    std::atomic<bool> disabled{false};
};
static CacheStats cache[2];
static std::atomic_flag binding=ATOMIC_FLAG_INIT;
struct Transaction {
    bool active,owner;
    Transaction():active(nv_experiment::mode()=='N'),owner(active && !binding.test_and_set()){
        if(active&&!owner){++barriers;invalidate();}
    }
    ~Transaction(){
        if(owner)binding.clear();
        else if(active){invalidate();--barriers;}
    }
};
static bool sample(){
    static thread_local uint32_t x=0xa65c191du;
    x^=x<<13;x^=x>>17;x^=x<<5;
    return !(x&1023u);
}
template<class Check>
static bool skip(const Transaction& tx,Kind kind,const Pair& p,unsigned stamp,Check check,
                 unsigned stream=0,unsigned offset=0,unsigned stride=0){
    if(!tx.owner || kind>Indices || !p.device || !p.resource || stream>=16 ||
       state.stamp!=stamp || state.device!=p.dev || barriers.load() ||
       nv_sampler::recording.load())return false;
    auto& v=cache[kind];
    const auto& last=state.slots[kind==Stream?stream:16];
    if(v.disabled.load() || !last.valid || last.kind!=kind || last.key!=p.key ||
       last.offset!=offset || last.stride!=stride || epoch.load()!=stamp)return false;
    if(v.verified.load(std::memory_order_relaxed)<64 || sample()){
        // Submit the real call on verification frames, even when it matches.
        bool matches=check();
        if(epoch.load()!=stamp || barriers.load())return false;
        ++v.checks;
        if(!matches){
            v.disabled.store(true);++v.bad;invalidate();
            fprintf(stderr,"FNVBuffer: disabled kind=%u\n",unsigned(kind));
        }else ++v.verified;
        return false;
    }
    v.skipped.fetch_add(1,std::memory_order_relaxed);
    return true;
}
static unsigned begin(Kind kind){
    if(kind>FVF)return 0;
    static thread_local const unsigned tid=next_thread.fetch_add(1,std::memory_order_relaxed);
    if(writer.load(std::memory_order_relaxed)!=tid){
        writer.store(tid,std::memory_order_relaxed);
        invalidate();
    }
    return epoch.load(std::memory_order_relaxed);
}
static void observe(Kind kind,const Pair& pair,unsigned stamp,bool paired,bool ok,
                    unsigned stream=0,unsigned offset=0,unsigned stride=0){
    auto& stats=counts[kind];
    stats.calls.fetch_add(1,std::memory_order_relaxed);
    if(paired)stats.paired.fetch_add(1,std::memory_order_relaxed);
    if(!ok){
        stats.errors.fetch_add(1,std::memory_order_relaxed);
        if(kind<=FVF)invalidate();
        return;
    }
    if(kind>FVF)return;
    if(nv_sampler::recording.load(std::memory_order_relaxed) || stream>=16 ||
       stamp!=epoch.load(std::memory_order_relaxed) || (kind==FVF && !pair.key)){
        stats.bypass.fetch_add(1,std::memory_order_relaxed);
        invalidate();return;
    }
    if(state.device!=pair.dev || state.stamp!=stamp){
        state={};state.device=pair.dev;state.stamp=stamp;
    }
    auto& old=state.slots[kind==Stream?stream:kind==Indices?16:17];
    if(old.valid && old.kind==kind && old.key==pair.key && old.offset==offset && old.stride==stride)
        stats.repeats.fetch_add(1,std::memory_order_relaxed);
    old={pair.key,offset,stride,kind,true};
}
static void report(char* line,size_t cap){
    size_t n=strlen(line);
    if(!n || n>=cap)return;
    --n;
    const char* names[]={"stream","indices","decl","fvf","tex","vs","ps"};
    for(unsigned i=0;i<Count;i++){
        auto& v=counts[i];
        int k=snprintf(line+n,cap-n," m_%s=%u,%u,%u,%u,%u%s",names[i],
            v.calls.exchange(0),v.paired.exchange(0),v.repeats.exchange(0),
            v.errors.exchange(0),v.bypass.exchange(0),i+1==Count?"\n":"");
        if(k<0 || size_t(k)>=cap-n)return;
        n+=k;
    }
    if(nv_experiment::mode()=='N'){
        --n;
        for(unsigned i=0;i<2;i++){
            auto& v=cache[i];
            int k=snprintf(line+n,cap-n," n_%s=%u,%u,%u,%u%s",i?"indices":"stream",
                v.skipped.exchange(0),v.checks.exchange(0),v.bad.exchange(0),
                unsigned(v.disabled.load()),i?"\n":"");
            if(k<0||size_t(k)>=cap-n)return;
            n+=k;
        }
    }
}
#endif
}

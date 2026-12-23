#pragma once
#if defined(__aarch64__)
#include <arm_neon.h>
#endif
// B7C785 only. The return slots and D3DX addresses belong to the pinned build.
namespace nv_projection {
static nv_matrix::Stats wvp;
static std::atomic<unsigned> entry{0},target{0},unsupported{0};
static const char* const labels[]={"shadow","adt","lights","eye","direction","vs0","vs25",
    "map30","map34","position","normal","normalize","eye_coord"};
static constexpr unsigned count=sizeof(labels)/sizeof(labels[0]);
static nv_render::Bucket stages[count],calibration;
// SSE variant 83633E7 has different rounding and leaves all eight XMMs live.
struct VectorResult : nv_matrix::Result { Xmm xmm[8]; };
#if defined(__aarch64__)
static inline bool vector_product(unsigned a,unsigned b,unsigned out,VectorResult& result){
#pragma clang fp contract(off)
    float32x4_t x[4],y[4],rows[4];
    memcpy(x,MEM+a,64);memcpy(y,MEM+b,64);
    uint32x4_t largest=vdupq_n_u32(0);
    for(unsigned i=0;i<4;i++){
        largest=vmaxq_u32(largest,vreinterpretq_u32_f32(vabsq_f32(x[i])));
        largest=vmaxq_u32(largest,vreinterpretq_u32_f32(vabsq_f32(y[i])));
    }
    if(vmaxvq_u32(largest)>=0x7f800000u)return false;
    for(unsigned i=0;i<4;i++){
        auto ab=vaddq_f32(vmulq_laneq_f32(y[0],x[i],0),vmulq_laneq_f32(y[1],x[i],1));
        auto c=vmulq_laneq_f32(y[2],x[i],2);
        auto d=vmulq_laneq_f32(y[3],x[i],3);
        // First and last use pairwise addition, middle rows add left to right.
        rows[i]=(i==0||i==3)?vaddq_f32(ab,vaddq_f32(c,d)):vaddq_f32(vaddq_f32(ab,c),d);
        largest=vmaxq_u32(largest,vreinterpretq_u32_f32(vabsq_f32(rows[i])));
    }
    if(vmaxvq_u32(largest)>=0x7f800000u)return false;
    float32x4_t regs[8]={rows[3],vzip2q_f32(rows[0],rows[1]),vzip2q_f32(rows[2],rows[3]),
        vmulq_laneq_f32(y[3],x[3],3),vzip1q_f32(rows[0],rows[1]),rows[1],
        vzip1q_f32(rows[2],rows[3]),vdupq_laneq_f32(x[3],3)};
    memcpy(result.xmm,regs,sizeof regs);
    float32x4x4_t transposed={{rows[0],rows[1],rows[2],rows[3]}};
    vst4q_f32(result.matrix,transposed);
    result.out=out;result.ecx=b;result.edx=out;
    return true;
}
#endif
static bool product(CPU* c,VectorResult& result,bool vector){
    using namespace nv_matrix;
    unsigned s=c->r[4];
    if(c->df || !valid(s,96) || s<0x10100 || M32(s)!=0xB7C785u)return false;
    unsigned out=M32(s+4),a=M32(s+8),b=M32(s+12);
    // The temporary is in B7C750's frame, above the arguments.
    if(out!=s+32 || !valid(a,64) || !valid(b,64) || b-a!=0xc0 ||
       overlaps(s-96,192,a,64) || overlaps(s-96,192,b,64))return false;
    if(vector){
#if defined(__aarch64__)
        return vector_product(a,b,out,result);
#else
        return false;
#endif
    }
    float x[16],y[16];
    memcpy(x,MEM+a,64);memcpy(y,MEM+b,64);
    if(!finite_values(x,16)||!finite_values(y,16))return false;
    result.out=out;result.ecx=b;result.edx=a;
    // Mirror the scalar x87 order and round only on storage.
    for(unsigned j=0;j<4;j++)for(unsigned i=0;i<4;i++){
        const float *r=x+4*i;
        result.matrix[4*j+i]=(double)r[1]*y[j+4]+(double)r[0]*y[j]+
                             (double)r[2]*y[j+8]+(double)r[3]*y[j+12];
    }
    return finite_values(result.matrix,16);
}
static void report(char *line,size_t cap){
    size_t n=strlen(line);
    if(!n||n>=cap)return;
    --n;
    auto& r=wvp;
    int k=snprintf(line+n,cap-n,
        " k_wvp=%u,%u,%u,%u,%u k_entry=%x k_target=%x k_unknown=%u k_clock=%u,%llu",
        r.fast.exchange(0),r.fallback.exchange(0),r.checks.exchange(0),
        r.bad.exchange(0),unsigned(r.off.load()),entry.load(),target.load(),unsupported.exchange(0),
        calibration.samples.exchange(0),(unsigned long long)calibration.cpu.exchange(0));
    if(k<0||size_t(k)>=cap-n)return;
    n+=k;
    for(unsigned i=0;i<count;i++){
        auto& b=stages[i];
        k=snprintf(line+n,cap-n," k_%s=%u,%u,%llu%s",labels[i],b.calls.exchange(0),
            b.samples.exchange(0),(unsigned long long)b.cpu.exchange(0),i+1==count?"\n":"");
        if(k<0||size_t(k)>=cap-n)return;
        n+=k;
    }
}
}
extern "C" void fnv_wvp(CPU* c,GuestFn original){
    if(nv_experiment::mode()<'K'){original(c);return;}
    using namespace nv_projection;
    auto& r=wvp;
    const unsigned fn=M32(0xFDF410u);
    const unsigned impl=fn==0x81827E4u?M32(0x837B058u):0;
    const bool lean=nv_experiment::lean();
    if(!lean){
        entry.store(fn,std::memory_order_relaxed);
        target.store(impl,std::memory_order_relaxed);
    }
    VectorResult result;
    const bool vector=nv_experiment::mode()>='L';
    const unsigned supported=vector?0x83633E7u:0x81827EFu;
    if(impl!=supported || r.off.load() || !product(c,result,vector)){
        if(!lean && impl!=supported)++unsupported;
        if(!lean)++r.fallback;original(c);return;
    }
    if(r.verified.load(std::memory_order_relaxed)<128 || nv_matrix::periodic(true)){
        unsigned regs[8],top=c->top;
        memcpy(regs,c->r,sizeof regs);
        regs[0]=result.out;regs[1]=result.ecx;regs[2]=result.edx;regs[4]+=16;
        original(c);
        ++r.checks;
        if(c->top!=top || memcmp(regs,c->r,sizeof regs) ||
           memcmp(result.matrix,MEM+result.out,64) ||
           (vector && memcmp(result.xmm,c->xmm,sizeof result.xmm))){
            r.off.store(true);++r.bad;
            fprintf(stderr,"FNVMatrix: disabled projection\n");
        }else ++r.verified;
        return;
    }
    if(r.off.load()){if(!lean)++r.fallback;original(c);return;}
    if(vector){
        M32(c->r[4]-4)=c->r[5];
        memcpy(c->xmm,result.xmm,sizeof result.xmm);
    }
    memcpy(MEM+result.out,result.matrix,64);
    c->r[0]=result.out;c->r[1]=result.ecx;c->r[2]=result.edx;c->r[4]+=16;
    if(!lean)r.fast.fetch_add(1,std::memory_order_relaxed);
}
extern "C" unsigned long long fnv_k_start(unsigned i){
    if(nv_experiment::mode()<'K'||nv_experiment::lean())return 0;
    nv_projection::stages[i].calls.fetch_add(1,std::memory_order_relaxed);
    // Independent sequence from validation and guest RNG. Sample 1/512.
    static thread_local uint32_t x=0x97bcf125u;
    x^=x<<13;x^=x>>17;x^=x<<5;
    if(x&511u)return 0;
    if(!(x&4095u)){
        auto a=nv_render::clock_ns(),b=nv_render::clock_ns();
        if(a && b>=a){++nv_projection::calibration.samples;nv_projection::calibration.cpu+=b-a;}
    }
    return nv_render::clock_ns();
}
extern "C" void fnv_k_end(unsigned i,unsigned long long start){
    auto end=nv_render::clock_ns();
    if(start && end>=start){
        auto& b=nv_projection::stages[i];
        ++b.samples;b.cpu+=end-start;
    }
}

#pragma once
// Only called from the verified guest call sites in profile-work.py.
namespace nv_matrix {
struct Stats {
    std::atomic<unsigned> verified{0},fast{0},fallback{0},checks{0},bad{0};
    std::atomic<bool> off{false};
    std::atomic<uint64_t> original_ns{0},native_ns{0};
};
// 0 ShadowLight, 1 Lighting30, 2 forward (H only), 3..6 special passes (J and K).
static Stats routes[7];
static std::atomic<unsigned> shaders[7]{};
static bool valid(unsigned p,unsigned bytes){
    return p>=0x10000u && !(p&3u) && p<=0xffffffffu-bytes;
}
static bool overlaps(unsigned a,unsigned n,unsigned b,unsigned m){
    return a<b+m && b<a+n;
}
static bool finite_values(const float *v,unsigned n){
    for(unsigned i=0;i<n;++i)if(!__builtin_isfinite(v[i]))return false;
    return true;
}
struct Result {float matrix[16]; unsigned out,ecx,edx;};
static bool compute(CPU *c,unsigned kind,Result& res){
    const unsigned sp=c->r[4];
    if(c->df || !valid(sp,20) || sp<0x10400)return false;
    const bool forward=kind==2;
    if(!forward && M32(sp+8))return false; // skin requires the original code
    const unsigned out=M32(sp+(forward?4:12)),a=M32(sp+(forward?8:4));
    if(!valid(a,52)||!valid(out,64)||overlaps(out,64,a,52)||
       overlaps(out,64,sp-1024,1044)||overlaps(a,52,sp-1024,1044))return false;
    float w[13];
    if(forward){
        if(M32(sp+12)!=a+36 || overlaps(out,64,0x11f474c,12))return false;
        memcpy(w,MEM+a,48);
        w[12]=MF32(sp+16);
    }else memcpy(w,MEM+a,sizeof w);
    if(!finite_values(w,13)||__builtin_fabsf(w[12])<1e-12f)return false;
    float *m=res.matrix;
    m[3]=m[7]=m[11]=0.f;m[15]=1.f;
    res.out=out;
    if(forward){
        for(unsigned i=0;i<3;++i){
            for(unsigned j=0;j<3;++j)m[4*i+j]=w[3*j+i]*w[12];
            m[12+i]=w[9+i]-MF32(0x11f474c+4*i);
        }
        res.ecx=a+36;res.edx=c->r[2];
    }else{
        // Preserve the guest float roundings between the x87 operations.
        const float inv=(float)(1.0/(double)w[12]);
        for(unsigned i=0;i<3;++i){
            for(unsigned j=0;j<3;++j)m[4*i+j]=w[3*i+j]*inv;
            double t=(double)w[i]*-w[9]+(double)w[i+3]*-w[10]+(double)w[i+6]*-w[11];
            m[12+i]=(float)t*inv;
        }
        res.ecx=res.edx=out;
    }
    return finite_values(m,16);
}
static bool periodic(bool minimal){
    static thread_local uint32_t x=0x9dcd5391u;
    x^=x<<13;x^=x>>17;x^=x<<5;
    return !(x&(minimal?4095u:255u));
}
static void minimal_report(char* line,size_t cap){
    size_t n=strlen(line);
    if(!n||n>=cap)return;
    --n;
    const char* names[]={"i_shadow","i_lighting30",nullptr,"j_adt","j_adt4","j_pass209","j_px"};
    const unsigned limit=nv_experiment::mode()>='J'?7:2;
    for(unsigned i=0;i<limit;++i){
        if(i==2)continue;
        auto& r=routes[i];
        int k=snprintf(line+n,cap-n," %s=%u,%u,%u,%u,%u%s",names[i],
            r.fast.exchange(0),r.fallback.exchange(0),r.checks.exchange(0),
            r.bad.exchange(0),unsigned(r.off.load()),i+1==limit?"\n":"");
        if(k<0 || size_t(k)>=cap-n)return;
        n+=k;
    }
}
static void append(char* line,size_t cap){
    size_t n=strlen(line);
    if(!n||n>=cap)return;
    --n;
    const char* names[]={"shadow","lighting30","forward"};
    for(unsigned i=0;i<3;++i){
        auto& r=routes[i];
        int k=snprintf(line+n,cap-n," h_%s=%u,%u,%u,%u,%u,%llu,%llu",names[i],
            r.fast.exchange(0),r.fallback.exchange(0),r.checks.exchange(0),
            r.bad.exchange(0),unsigned(r.off.load()),
            (unsigned long long)r.original_ns.exchange(0),
            (unsigned long long)r.native_ns.exchange(0));
        if(k<0 || size_t(k)>=cap-n)return;
        n+=k;
    }
    snprintf(line+n,cap-n," h_shaders=%u,%u,%u,%u,%u,%u,%u\n",
        shaders[0].exchange(0),shaders[1].exchange(0),shaders[2].exchange(0),
        shaders[3].exchange(0),shaders[4].exchange(0),shaders[5].exchange(0),
        shaders[6].exchange(0));
}
}
extern "C" void fnv_matrix_target(unsigned t){
    if(nv_experiment::mode()!='H')return;
    unsigned i;
    switch(t){
        case 0xB7DAB0:i=0;break; case 0xBBEF90:i=1;break;
        case 0xB864D0:i=2;break; case 0xB89D80:i=3;break;
        case 0xBAC9C0:i=4;break; case 0xBC9A50:i=5;break;
        default:i=6;
    }
    nv_matrix::shaders[i].fetch_add(1,std::memory_order_relaxed);
}
extern "C" void fnv_matrix_call(CPU *c,GuestFn original,unsigned kind){
    using namespace nv_matrix;
    const bool minimal=nv_experiment::minimal();
    const char mode=nv_experiment::mode();
    const bool enabled=(mode=='H' && kind<3) || (minimal && kind<2) ||
                       (mode>='J' && kind>=3 && kind<7);
    if(!enabled){original(c);return;}
    auto& r=routes[kind];
    if(r.off.load()){if(mode<'O')r.fallback.fetch_add(1,std::memory_order_relaxed);original(c);return;}
    bool check=r.verified.load(std::memory_order_relaxed)<128 || periodic(minimal);
    Result result;
    auto start=check && !minimal?nv_render::clock_ns():0;
    if(!compute(c,kind,result)){
        if(mode<'O')r.fallback.fetch_add(1,std::memory_order_relaxed);
        original(c);return;
    }
    if(check){
        auto end=minimal?0:nv_render::clock_ns();
        unsigned regs[8],top=c->top;
        memcpy(regs,c->r,sizeof regs);
        regs[0]=result.out;regs[1]=result.ecx;regs[2]=result.edx;regs[4]+=4;
        auto before=minimal?0:nv_render::clock_ns();
        original(c); // Authoritative output, including on mismatch.
        auto after=minimal?0:nv_render::clock_ns();
        if(start && end>=start && before && after>=before){
            r.native_ns.fetch_add(end-start,std::memory_order_relaxed);
            r.original_ns.fetch_add(after-before,std::memory_order_relaxed);
        }
        ++r.checks;
        if(c->top!=top||memcmp(regs,c->r,sizeof regs)||
           memcmp(result.matrix,MEM+result.out,sizeof result.matrix)){
            r.off.store(true);++r.bad;
            fprintf(stderr,"FNVMatrix: disabled route=%u\n",kind);
        }else ++r.verified;
        return;
    }
    if(r.off.load()){if(mode<'O')++r.fallback;original(c);return;}
    memcpy(MEM+result.out,result.matrix,sizeof result.matrix);
    c->r[0]=result.out;c->r[1]=result.ecx;c->r[2]=result.edx;c->r[4]+=4;
    if(mode<'O')r.fast.fetch_add(1,std::memory_order_relaxed);
}

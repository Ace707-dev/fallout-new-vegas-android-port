"""Extract the generated fast paths after profile-work.py --cache-experiment."""
from pathlib import Path
rc=Path(__file__).resolve().parents[1]/'.work/alpha1'
s=(rc/'Skyrim_Android/runtime/d3d9_bridge_gen.cpp').read_text()
out=r"""
#include <atomic>
#include <cassert>
#include <thread>
namespace nv_experiment{static char selected; static char mode(){return selected;}}
namespace nv_sampler{static std::atomic<unsigned> recording{0};}
#include "nv_pairs.h"
struct CPU{unsigned args[5],n;int hr;};
#define ARG(i) c->args[i]
#define RET(v,nargs) do{c->hr=int(v);c->n=nargs;return;}while(0)
#define SUCCEEDED(x) ((x)>=0)
using UINT=unsigned;
unsigned refs,streams,indices,pairs,gen=1;
struct IDirect3DVertexBuffer9{void Release(){--refs;}} vb;
struct IDirect3DIndexBuffer9{void Release(){--refs;}} ib;
bool fail,diverge,g_d3d_trace;
struct IDirect3DDevice9{
    unsigned o=0,t=0;
    void SetStreamSource(){}
    void SetIndices(){}
    int GetStreamSource(unsigned,IDirect3DVertexBuffer9** p,UINT *a,UINT *b){
        *p=&vb;++refs;*a=o;*b=diverge?0:t;return 0;
    }
    int GetIndices(IDirect3DIndexBuffer9** p){*p=&ib;++refs;return 0;}
} device;
nv_pairs::Pair nv_pairs::resolve(uint32_t d,uint32_t r){
    ++pairs;void* p=r==2?(void*)&vb:r==3?(void*)&ib:nullptr;
    return {&device,p,d,(uint64_t(gen)<<32)|r};
}
int bridge_call(IDirect3DDevice9* d,void(IDirect3DDevice9::*)(),unsigned,IDirect3DVertexBuffer9*,unsigned offset,unsigned stride){
    ++streams;if(fail)return -1;d->o=offset;d->t=stride;return 0;
}
int bridge_call(IDirect3DDevice9*,void(IDirect3DDevice9::*)(),IDirect3DIndexBuffer9*){
    ++indices;return 0;
}
"""
for name in ['SetStreamSource','SetIndices']:
 i=s.index("    if(nv_experiment::mode()>='M'",s.index('static void B_IDirect3DDevice9_'+name+'(CPU'))
 out+='void '+name+'(CPU *c){\n'+s[i:s.index('/* WP_END */',i)]+'    assert(false);\n}\n'
out+=r"""
int main(int argc,char** argv){
    assert(argc==2);
    nv_experiment::selected=argv[1][0];
    CPU a{{1,3,2,4,16},0},b{{1,3},0};
    using namespace nv_pairs;
    for(int i=0;i<2000;i++){
        a.n=b.n=0;SetStreamSource(&a);SetIndices(&b);
        assert(a.n==5 && b.n==2 && !a.hr && !b.hr && !refs);
    }
    if(nv_experiment::mode()=='O'){
        assert(pairs==4000 && streams==2000 && indices==2000);
        assert(!counts[Stream].calls && !counts[Indices].calls && !writer);
        assert(!cache[Stream].checks && !cache[Indices].checks);
        puts("PASS O pairs and forwards 4000 calls without tracking");return 0;
    }
    assert(counts[Stream].repeats==1999 && counts[Indices].repeats==1999);
    if(nv_experiment::mode()=='M'){
        assert(streams==2000&&indices==2000);
        puts("PASS M forwards all 4000 calls");return 0;
    }
    assert(streams>=65 && indices>=65 && streams<100 && indices<100);
    assert(streams+cache[Stream].skipped==2000 && indices+cache[Indices].skipped==2000);
    char line[1300]="test\n";report(line,sizeof line);puts(line);
    auto require_send=[&](){auto n=streams;SetStreamSource(&a);assert(streams==n+1);};
    ++gen;require_send();++a.args[3];require_send();++a.args[4];require_send();
    ++a.args[1];require_send();++a.args[0];require_send();
    a.args[2]=0;require_send();require_send();a.args[2]=2;require_send();
    {Fence f;require_send();require_send();}require_send();
    nv_sampler::recording=1;require_send();require_send();nv_sampler::recording=0;require_send();
    {Transaction tx;require_send();}require_send();
    std::thread worker(require_send);worker.join();require_send();
    fail=true;++a.args[3];require_send();assert(a.hr==-1);fail=false;require_send();
    cache[Stream].verified=0;diverge=true;require_send();require_send();
    assert(!refs&&cache[Stream].disabled&&cache[Stream].bad==1&&!cache[Indices].disabled);
    puts("PASS N hits, generations, device, offsets, stride, null, fencing, recording, reentry, threads, errors, mismatch");
}
"""
(rc/'pair-forward.cpp').write_text(out)

// Link this test against the registry fixture built by tests/pair-fixture.py.
#include <cassert>
#include <atomic>
#include <thread>
namespace nv_experiment {static char mode(){return 'M';}}
namespace nv_sampler {static std::atomic<unsigned> recording{0};}
#include "nv_pairs.h"
extern void registry_test();
int main(){
    registry_test();
    using namespace nv_pairs;
    Pair p{nullptr,nullptr,100,201};
    auto bind=[&](Kind k,unsigned stream=0,unsigned offset=0,unsigned stride=16){
        observe(k,p,begin(k),k!=FVF,true,stream,offset,stride);
    };
    bind(Stream);bind(Stream);bind(Stream,1);bind(Stream,0,4);bind(Stream,0,4,32);
    assert(counts[Stream].repeats==1);
    p.key+=1ull<<32;bind(Stream,0,4,32);
    ++p.dev;bind(Stream,0,4,32);
    assert(counts[Stream].repeats==1);
    bind(Indices);bind(Indices);invalidate();bind(Indices);
    nv_sampler::recording=1;bind(Indices);nv_sampler::recording=0;bind(Indices);
    observe(Indices,p,begin(Indices),true,false);bind(Indices);
    assert(counts[Indices].repeats==1&&counts[Indices].bypass==1&&counts[Indices].errors==1);
    bind(Declaration);bind(FVF);bind(Declaration);bind(Declaration);bind(FVF);bind(FVF);
    assert(counts[Declaration].repeats==1&&counts[FVF].repeats==1);
    bind(Stream,16);bind(Stream);
    std::thread other([&]{bind(Stream);});other.join();bind(Stream);
    assert(counts[Stream].repeats==1&&counts[Stream].bypass==1);
    char line[1024]="test\n";report(line,sizeof line);puts(line);
    assert(!counts[Stream].calls&&!counts[Indices].repeats);
    puts("PASS device, generation, offsets, streams, stride, state, FVF, threads, errors");
}

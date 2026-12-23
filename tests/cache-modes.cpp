#include <cassert>
#include <cstdio>
#include <cstdint>
#include <cstdlib>
#include <cstring>
#define LOG(...) ((void)0)
static char g_game_dir[1024]="/dev/null";
#include "x86.h"
uint8_t *MEM;
#include "nv_experiment.h"
int main(int argc, char **argv) {
    assert(argc==2);
    setenv("FNV_CACHE_MODE",argv[1],1);
    char m=argv[1][0];
    assert(nv_experiment::mode()==m);
    for(unsigned i=0;i<32768;++i){
        auto prev=fnv_std_enter();
        auto scope=nv_standard::scope;
        assert(!prev && (((m=='G'||m=='H'))==(scope!=0)));
        auto nested=fnv_std_enter();
        assert(!fnv_std_stages() && nv_standard::scope!=2);
        fnv_std_leave(nested);
        assert(nv_standard::scope==scope);
        if(fnv_std_stages()){
            for(unsigned k=0;k<12;++k)fnv_std_end(k,fnv_std_clock());
        }
        for(unsigned k=12;k<18;++k){
            nv_standard::Bridge outer(k);
            nv_standard::Bridge inner(k);
        }
        fnv_std_leave(prev);
    }
    for(unsigned i=0;i<18;++i){
        unsigned count=nv_standard::passes[i>=12].load();
        assert((m=='G'||m=='H')?(count>100 && count<400):count==0);
        assert(nv_standard::stats[i].samples==count);
    }
    for(unsigned i=0;i<6;++i){
        for(unsigned j=0;j<4096;++j){
            auto t=fnv_render_begin(i);
            if(t)fnv_render_end(i,t);
        }
        auto& b=nv_render::buckets[i];
        assert(b.calls==((m>='F' && m<='H')?4096u:0u));
        assert((m>='F' && m<='H')?(b.samples>0 && b.samples<200 && b.cpu>0):b.samples==0);
    }
    for(unsigned i=0;i<5;++i)fnv_render_event(i);
    assert(nv_render::events[0]==((m>='F' && m<='H')?1u:0u));
    int s=0,v=0;
    unsigned sampler=0;
    float constants[4]={1,2,3,4},actual[4]={};
    auto submit=[&] {
        nv_sampler::set(&s,0,5,11,false,[&]{++s; sampler=11;return 0;},
             [&](uint32_t* out){*out=sampler;return true;});
        nv_vcache::set(&v,25,1,constants,false,[&](const void* data){
            ++v; memcpy(actual,data,16);return 0;
        },[&](float* out){memcpy(out,actual,16);return true;});
    };
    nv_experiment::present();
    submit(); submit();
    assert(s==((m=='C'||m=='D'||m>='E')?1:2));
    assert(v==((m=='B'||m=='D'||m>='E')?1:2));
    int lastS=s,lastV=v;
    {nv_sampler::Fence fence;}
    submit();
    assert(s==lastS+1 && v==lastV+1);
    constants[1]=5;
    submit();
    assert(v==lastV+2 && actual[1]==5);
    // Same device and index as VS, but an independent register bank.
    int ps=0;
    float regs[8]={},data[8]={1,5,3,4,5,6,7,8};
    auto pixel=[&](unsigned start,unsigned count,const float* input) {
        nv_vcache::set<true>(&v,start,count,input,false,[&](const void* ptr){
            ++ps; memcpy(regs+4*(start-25),ptr,count*16); return 0;
        },[&](float* out){memcpy(out,regs+4*(start-25),count*16);return true;});
    };
    pixel(25,1,data);
    assert(ps==1);
    pixel(25,2,data);
    pixel(26,1,data+4);
    assert(ps==(m>='E'?2:3));
    data[4]=99;
    pixel(26,1,data+4);
    assert(regs[4]==99);
    int before=ps;
    {nv_sampler::Fence f;}
    pixel(25,2,data);
    assert(ps==before+1);
    if(m>='E'){
        nv_vcache::pixel_state.mode=3;
        regs[0]=100;
        pixel(25,2,data);
        assert(nv_vcache::pixel_state.mode==1 && regs[0]==1);
        assert(nv_vcache::state.mode==2 && nv_sampler::state.mode==2);
    }
    fnv_light_update(1);fnv_light_update(3);fnv_light_update(11);
    if(m>='I'){
        assert(!fnv_nav_clock());
        fnv_nav_scan(3,7);
        assert(nv_navigation::w.scans==0);
        for(auto& e:nv_experiment::light_histogram)assert(!e);
    }else{
    assert(nv_experiment::light_histogram[0]==1 && nv_experiment::light_histogram[2]==1);
    assert(nv_experiment::light_histogram[7]==1 && nv_experiment::light_histogram[8]==3);
    }
    for(int i=0;i<300;i++)nv_experiment::present();
    assert(nv_experiment::light_histogram[7]==0);
    for(auto& b:nv_render::buckets)assert(!b.calls && !b.samples && !b.cpu);
    for(auto& e:nv_render::events)assert(!e);
    for(auto& b:nv_standard::stats)assert(!b.samples && !b.cpu);
    for(auto& p:nv_standard::passes)assert(!p);
    printf("PASS mode %c\n",m);
}

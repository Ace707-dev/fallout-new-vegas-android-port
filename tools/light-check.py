"""Build a Pixel regression test from local guarded functions. Pass NDK clang++."""
from pathlib import Path
import sys,subprocess,tempfile
root=Path(__file__).resolve().parent
s=Path('new-vegas-local/gen/exe_40.c').read_text()
src=r'''
extern "C" {
#include "rt.h"
#include "lift_prelude.h"
}
#include <cassert>
#include <thread>
#include "nv_sampler.h"
int g_log_level=0;
uint8_t *MEM;
'''
for fn in ['B70590','B70600','B70680','B70700','B70790','B707D0']:
    i=s.index('void f_'+fn+'(CPU *c) {')
    src+=s[i:s.index('\n}',i)+2]+'\n'
src+=r'''
int main(){
 MEM=(uint8_t*)calloc(1,0x100000);
 unsigned owner=0x10000,head=0x20000,base=0x30000,sp=0x50000,it=0x60000;
 auto invoke=[&](void(*fn)(CPU*),bool iter){
    CPU c={};c.r[1]=owner;c.r[4]=sp;M32(sp+4)=it;
    fn(&c);assert(c.r[4]==sp+(iter?8:4));return c.r[0];
 };
 // Exhaustive sequences of 3 entries: invalid, active, shadow, hidden, culled.
 for(unsigned scenario=0;scenario<125;scenario++){
    unsigned expect[2][4]={},count[2]={},code=scenario;
    M32(owner+0x60)=head;
    for(unsigned i=0;i<3;i++){
        unsigned kind=code%5;code/=5;
        unsigned node=head+i*16,obj=base+i*512,light=obj+320;
        M32(node)=i==2?0:node+16;M32(node+8)=obj;
        M32(obj+0xf8)=kind?light:0;
        M16(obj+0x110)=kind==4?255:0;
        M8(light+48)=kind==3;
        M8(obj+0xec)=kind==2;
        if(kind==1 || kind==2)expect[0][count[0]++]=obj;
        if(kind==1)expect[1][count[1]++]=obj;
    }
    for(unsigned k=0;k<2;k++){
        assert(invoke(k?f_B707D0:f_B70790,false)==count[k]);
        unsigned obj=invoke(k?f_B70600:f_B70590,true);
        for(unsigned j=0;j<count[k];j++){
            assert(obj==expect[k][j]);
            obj=invoke(k?f_B70700:f_B70680,true);
        }
        assert(obj==0);
    }
 }
 puts("PASS 125 light lists, counts and iterators");
 using namespace nv_sampler;
 int sent=0;uint32_t actual=0;int result=0;
 auto setval=[&](unsigned v,unsigned stage=0,int device=1){
    return nv_sampler::set((void*)(uintptr_t)device,stage,5,v,false,
        [&](){sent++;if(!result)actual=v;return result;},
        [&](uint32_t*out){*out=actual;return true;});
 };
 state.mode=2;
 setval(1);setval(1);assert(sent==1);
 setval(2);assert(sent==2);
 {Fence fence;setval(2);}setval(2);assert(sent==4);
 recording.store(1);setval(2);setval(2);recording.store(0);setval(2);assert(sent==7);
 setval(2,0,2);assert(sent==8);
 result=-1;assert(setval(3)==-1);assert(setval(3)==-1);assert(sent==10);
 result=0;setval(3);setval(3);assert(sent==11);
 setval(4,16);setval(4,16);assert(sent==13);
 state.mode=3;actual=7;setval(3);assert(state.mode==1 && sent==14 && actual==3);
 setval(3);assert(sent==15);
 state.mode=2;setval(3);assert(sent==16);
 std::thread([&]{setval(3);setval(8);}).join();
 assert(sent==17 && state.cross==1);
 setval(8);assert(sent==17 && state.cross==2);
 nv_sampler::set((void*)1,0,5,11,false,[&](){
     std::thread([&]{setval(9);}).join();
     actual=11;return 0;
 },[](uint32_t*){return false;});
 assert(state.overlaps==1);
 setval(9);assert(sent==19 && actual==9);
 state.mode=3;
 nv_sampler::set((void*)1,0,5,9,false,[&](){actual=9;return 0;},
     [&](uint32_t*out){std::thread([&]{setval(7);}).join();*out=actual;return true;});
 assert(actual==9 && state.mode==3);
 puts("PASS sampler cross-thread hits, overlapping writes and read invalidation");
 float regs[1024]={},input[80]={};
 unsigned draws=0;
 auto vs=[&](unsigned start,unsigned count,const float *src){
     return nv_vcache::set((void*)1,start,count,src,false,[&](const void *p){
        ++draws; memcpy(regs+4*start,p,count*16);return 0;
     },[&](float *out){memcpy(out,regs+4*start,count*16);return true;});
 };
 nv_vcache::state.mode=2;
 vs(31,3,input);
 std::thread([&]{vs(32,2,input);}).join();
 assert(draws==1);
 input[0]=1;vs(32,1,input);input[0]=0;vs(31,3,input);assert(draws==3);
 {Fence f;vs(31,3,input);}vs(31,3,input);assert(draws==5);
 vs(0,17,input);vs(31,3,input);assert(draws==7);
 nv_vcache::set((void*)1,2,1,input,false,[&](const void*){
    std::thread([&]{vs(2,1,input);}).join();return 0;
 },[](float*){return false;});
 vs(2,1,input);assert(draws==9 && nv_vcache::state.overlaps==1);
 nv_vcache::state.mode=3;regs[8]=4;vs(2,1,input);
 assert(draws==10 && nv_vcache::state.mode==1 && regs[8]==0);
 puts("PASS vertex ranges, cross-thread cache, overlap, invalidation and fallback");
 unsigned a[12]={};
 nv_vs::observe(1,1,2,3,a);nv_vs::observe(1,1,3,2,a);
 a[4]=1;nv_vs::observe(1,1,3,2,a);nv_vs::observe(2,1,3,2,a);
 assert(nv_vs::v.full==1 && nv_vs::v.partial==1 && nv_vs::v.same==3);
 puts("PASS overlapping constants, partial update and frame boundary");
 free(MEM);
}
'''
with tempfile.TemporaryDirectory() as tmp:
    p=Path(tmp)/'test.cpp'
    p.write_text(src)
    subprocess.run([sys.argv[1],'--target=aarch64-linux-android28','-std=c++17','-static-libstdc++','-O2','-fwrapv','-fno-strict-aliasing','-I','Skyrim_Android/runtime','-I',str(root),str(p),'-o','new-vegas-local/recompiler-audit/light-check'],check=True)

from pathlib import Path
root=Path(__file__).resolve().parents[2]
rc=root/'fallout-new-vegas-android-port/.work/alpha1'
src=(rc/'Skyrim_Android/runtime/d3d9_bridge.cpp').read_text()
def section(a,b):
 i=src.index(a)
 return src[i:src.index(b,i)]
test="""#include <cstdint>
#include <mutex>
#include <vector>
#include <cstdio>
#include <cassert>
#include <sched.h>
#include <ctime>
struct CPU {};
#define GUEST_HEAP_BASE 0x20000000u
#define GUEST_HEAP_END 0x60000000u
uint32_t words[65536];
#define M32(g) words[((g)-GUEST_HEAP_BASE)/4]
"""+section('struct IfaceInfo','// Host-owned')+"""
std::vector<ComSlot> g_objs(4097);
static void trace_com(const char*,const ComLookup&,const CPU*,uint32_t){}
"""+section('bool matches_wrapper_after_id','void retire_wrapper')+'__attribute__((noinline)) '+section('void *com_host(uint32_t','uint32_t com_wrap')+"""
struct Pair {void *d,*b;};
__attribute__((noinline)) Pair both(uint32_t d,uint32_t b){
 std::lock_guard<std::recursive_mutex> l(g_lock);
 return {host_locked(d),host_locked(b)};
}
static uint64_t now(){ timespec t;clock_gettime(CLOCK_THREAD_CPUTIME_ID,&t);return t.tv_sec*1000000000ULL+t.tv_nsec;}
static volatile uintptr_t sink;
double run(bool merged){
 uintptr_t total=0;
 auto t=now();
 for(unsigned j=0;j<400000;j++){
  unsigned d=GUEST_HEAP_BASE+16,b=d+16+16*(j&2047);
  auto p=merged?both(d,b):Pair{com_host(d),com_host(b)};
  total+=uintptr_t(p.d)+uintptr_t(p.b);
 }
 sink=total;return (now()-t)/400000.;
}
int main(){
 for(unsigned i=1;i<=2049;i++){
  unsigned g=GUEST_HEAP_BASE+16*i;int iface=i==1?1:2;
  g_ifaces[iface].vtbl=100+iface;
  g_objs[i]={&g_objs[i],g,i+300,iface};
  M32(g)=100+iface; M32(g+4)=i;M32(g+8)=iface;M32(g+12)=i+300;
 }
 unsigned d=GUEST_HEAP_BASE+16,b=d+16;
 assert(both(d,b).d==com_host(d)&&both(d,b).b==&g_objs[2]);
 assert(!both(d,0).b);
 for(unsigned i=0;i<16;i+=4){
  M32(b+i)^=1;assert(!both(d,b).b&&!com_host(b));M32(b+i)^=1;
 }
 for(int core:{6,4}){
  cpu_set_t mask;CPU_ZERO(&mask);CPU_SET(core,&mask);
  assert(!sched_setaffinity(0,sizeof mask,&mask));
  run(false);run(true);
  for(int i=0;i<9;i++){
   double x,y;
   if(i%2){y=run(true);x=run(false);}else{x=run(false);y=run(true);}
   printf("%d %.2f %.2f %.2f\\n",core,x,y,x-y);
  }
 }
}
"""
(rc/'pair-check.cpp').write_text(test)

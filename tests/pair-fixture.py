from pathlib import Path
root=Path(__file__).resolve().parents[1]
rc=root/'.work/alpha1'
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

#define NV_PAIR_REGISTRY
#include "nv_pairs.h"
void registry_test(){

 for(unsigned i=1;i<=2049;i++){
  unsigned g=GUEST_HEAP_BASE+16*i;int iface=i==1?1:2;
  g_ifaces[iface].vtbl=100+iface;
  g_objs[i]={&g_objs[i],g,i+300,iface};
  M32(g)=100+iface; M32(g+4)=i;M32(g+8)=iface;M32(g+12)=i+300;
 }
 unsigned d=GUEST_HEAP_BASE+16,b=d+16;
 assert(nv_pairs::resolve(d,b).device==com_host(d)&&nv_pairs::resolve(d,b).resource==&g_objs[2]);
 assert(!nv_pairs::resolve(d,0).resource);
 for(unsigned i=0;i<16;i+=4){
  M32(b+i)^=1;assert(!nv_pairs::resolve(d,b).resource&&!com_host(b));M32(b+i)^=1;
 }

 assert(!nv_pairs::resolve(0,b).device);
 auto p=nv_pairs::resolve(d,b);
 ++g_objs[2].generation;++M32(b+12);
 auto q=nv_pairs::resolve(d,b);
 assert(p.key!=q.key&&p.dev==q.dev&&q.resource==com_host(b));
 puts("PASS grouped registry lookup, null, stale wrappers and recycled ID");
}
"""
(rc/'pair-fixture.cpp').write_text(test)

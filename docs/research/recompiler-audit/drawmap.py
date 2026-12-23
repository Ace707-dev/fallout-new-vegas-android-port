from pathlib import Path
p=Path('Skyrim_Android/runtime/d3d9_bridge_gen.cpp')
s=p.read_bytes().decode()
assert 'FNVDrawMap' not in s
code=r'''
#include <android/log.h>
#include <time.h>
namespace drawmap {
struct Entry { unsigned pc,kind,type,n,samples; uint64_t primitives,ns; };
static thread_local struct Map {
 Entry rows[128];
 unsigned used,total,dropped,frames,seq,rng;
} m;
static void flush(){
 if(m.total){
  for(unsigned i=0;i<m.used;i++){
   const auto &e=m.rows[i];
   __android_log_print(ANDROID_LOG_INFO,"FNVDrawMap",
    "batch=%u pc=%08x kind=%u type=%u n=%u prim=%llu samples=%u ns=%llu",
    m.seq,e.pc,e.kind,e.type,e.n,(unsigned long long)e.primitives,e.samples,(unsigned long long)e.ns);
  }
  __android_log_print(ANDROID_LOG_INFO,"FNVDrawMap","batch=%u total=%u dropped=%u frames=%u",m.seq++,m.total,m.dropped,m.frames);
 }
 m.used=m.total=m.dropped=m.frames=0;
}
static uint64_t now(){
 timespec t{};
 clock_gettime(CLOCK_THREAD_CPUTIME_ID,&t);
 return uint64_t(t.tv_sec)*1000000000+t.tv_nsec;
}
struct Sample {
 Entry *row=nullptr;
 uint64_t begin;
 Sample(unsigned pc,unsigned kind,unsigned type,unsigned primitives){
  if(m.total>=524288)flush();
  ++m.total;
  unsigned i=0;
  while(i<m.used && (m.rows[i].pc!=pc || m.rows[i].kind!=kind || m.rows[i].type!=type))++i;
  if(i==128){++m.dropped;return;}
  if(i==m.used)m.rows[m.used++]={pc,kind,type,0,0,0,0};
  auto &e=m.rows[i];++e.n;e.primitives+=primitives;
  m.rng=m.rng*1664525u+1013904223u;
  if((m.rng>>25)==0){row=&e;begin=now();}
 }
 ~Sample(){if(row){row->ns+=now()-begin;++row->samples;}}
};
}
'''
key='static void B_IDirect3DDevice9_DrawPrimitive(CPU *c)'
s=s.replace(key,code+key)
for kind,(method,arg) in enumerate([('DrawPrimitive',3),('DrawIndexedPrimitive',6),('DrawPrimitiveUP',2),('DrawIndexedPrimitiveUP',4)]):
 k='static void B_IDirect3DDevice9_'+method+'(CPU *c) {'
 assert s.count(k)==1
 s=s.replace(k,k+f'\n    drawmap::Sample draw_sample(M32(c->r[4]),{kind},ARG(1),ARG({arg}));')
k='static void strip_present() {'
assert s.count(k)==1
s=s.replace(k,k+'\n    if(++drawmap::m.frames>=120)drawmap::flush();')
p.write_bytes(s.encode())

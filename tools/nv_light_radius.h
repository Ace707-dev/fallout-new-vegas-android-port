/* FalloutNV retail, B9DAE0. The guest arena is mapped in full except for
 * the null guard. Never call through a vtable obtained from a queued light. */
#include <pthread.h>
#include <stdio.h>
#include <unistd.h>
#include <math.h>
#include <string.h>
#include <time.h>

enum { L_ADD,L_UPDATE,L_REMOVE,L_PULL_ADD,L_PULL_UPDATE,L_PULL_REMOVE,L_OBJECT,
       L_RADIUS,L_SUN,L_SKIP,L_BATCH,L_COUNT };
static unsigned light_counts[L_COUNT];
static unsigned light_reports;
static struct LightEvent {
    unsigned op,site,scene,item,light,tid;
} history_light[64];
static unsigned history_head;
static pthread_mutex_t history_lock=PTHREAD_MUTEX_INITIALIZER;
static inline void light_count(unsigned k) {
    __atomic_fetch_add(&light_counts[k],1,__ATOMIC_RELAXED);
}
static inline int light_range(unsigned p,unsigned size) {
    return p>=0x400000u && !(p&3u) && p<=0xe0000000u-size;
}
static inline int light_object(unsigned p) {
    return p>=0x20000000u && light_range(p,0x114);
}
static const char *light_names[]={"add","update","remove","pull_add","pull_update","pull_remove","object"};
void nv_light_event(unsigned op,unsigned site,unsigned scene,unsigned item) {
    light_count(op);
    if (op==L_BATCH) return;
    unsigned light=(op!=L_OBJECT && light_object(item))?TL32(item+0xf8):0;
    struct LightEvent e={op,site,scene,item,light,(unsigned)gettid()};
    pthread_mutex_lock(&history_lock);
    history_light[history_head++ % 64]=e;
    pthread_mutex_unlock(&history_lock);
}
void nv_light_enqueue(unsigned op,unsigned site,unsigned scene,unsigned ref) {
    nv_light_event(op,site,scene,light_range(ref,4)?TL32(ref):0);
}
static void light_reject(const char *why,unsigned site,unsigned owner,unsigned light,
                         unsigned table,unsigned target,unsigned bound) {
    light_count(L_SKIP);
    unsigned seq=__atomic_fetch_add(&light_reports,1,__ATOMIC_RELAXED);
    if(seq>=16 && (seq & (seq-1)))return;
    fprintf(stderr,"FNVLight reject=%u reason=%s site=%08x owner=%08x light=%08x vt=%08x getrtti=%08x bound=%08x tid=%d\n",
            seq+1,why,site,owner,light,table,target,bound,gettid());
    if(seq>=8)return;
    struct LightEvent copy[64];
    pthread_mutex_lock(&history_lock);
    unsigned n=history_head<64?history_head:64;
    for(unsigned i=0;i<n;i++)copy[i]=history_light[(history_head-1-i)%64];
    pthread_mutex_unlock(&history_lock);
    for(unsigned i=0;i<n;i++) {
        struct LightEvent e=copy[i];
        if(i>=6 && e.item!=owner && (!light || e.light!=light))continue;
        fprintf(stderr,"FNVLight recent=%u op=%s site=%08x scene=%08x item=%08x light=%08x tid=%u\n",
                i,light_names[e.op],e.site,e.scene,e.item,e.light,e.tid);
    }
}
int nv_light_wrapper(unsigned site,unsigned item) {
    if(light_object(item))return 1;
    light_reject("wrapper",site,item,0,0,0,0);
    return 0;
}
void nv_light_report(char *line,size_t size) {
    unsigned v[L_COUNT];
    size_t n=strlen(line);
    if(!n || n>=size || line[n-1]!='\n' || size-n<360)return;
    for(unsigned i=0;i<L_COUNT;i++)v[i]=__atomic_exchange_n(&light_counts[i],0,__ATOMIC_RELAXED);
    snprintf(line+n-1,size-n+1," l_add=%u l_update=%u l_remove=%u l_pull_add=%u l_pull_update=%u l_pull_remove=%u l_object=%u l_radius=%u l_sun=%u l_skip=%u l_batch=%u\n",
        v[0],v[1],v[2],v[3],v[4],v[5],v[6],v[7],v[8],v[9],v[10]);
}
/* Match the five NiLight vtables and their slot +8 in this executable.
 * Resolve the type without an indirect guest call. */
static inline unsigned light_getter(unsigned vt) {
    switch(vt) {
        case 0x109ce4c:return 0xa72000;
        case 0x109d7b4:return 0xa75c70;
        case 0x109dd0c:return 0xa7d790;
        case 0x10a01cc:return 0xa94d50;
        case 0x10a12cc:return 0xa9b390;
        default:return 0;
    }
}
static inline float light_float(unsigned bits) {
    float v; memcpy(&v,&bits,4); return v;
}
static inline int light_finite(float v) {
    unsigned u; memcpy(&u,&v,4); return (u&0x7f800000u)!=0x7f800000u;
}
void f_B9DAE0(CPU *c) {
#pragma clang fp contract(off)
    unsigned sp=c->r[4],owner=c->r[1],bound=M32(sp+4),arg=M32(sp+8),light=arg;
    unsigned table=0,fn=0;
    const char *why="owner";
    c->r[4]=sp+16;
    if(!light) {
        if(!light_object(owner))goto reject;
        light=TL32(owner+0xf8);
    }
    why="pointer";
    if(!light_object(light))goto reject;
    table=TL32(light);
    unsigned expected=light_getter(table);
    why="type";
    if(!expected)goto reject;
    fn=TL32(table+8);
    why="rtti";
    if(fn!=expected)goto reject;
    if(table==0x109d7b4) {
        light_count(L_SUN);
        c->r[0]=0x11f4a01; c->r[1]=light; c->r[2]=fn;
        return;
    }
    unsigned scene=TL32(0x11f91c8);
    why="geometry";
    if(!light_range(bound,16) || !light_range(scene,0x1f0))goto reject;
    unsigned ox=TL32(scene+0x1e4),oy=TL32(scene+0x1e8),oz=TL32(scene+0x1ec);
    float x=light_float(ox)+(light_float(TL32(light+0x8c))-MF32(bound));
    float y=light_float(oy)+(light_float(TL32(light+0x90))-MF32(bound+4));
    float z=light_float(oz)+(light_float(TL32(light+0x94))-MF32(bound+8));
    float radius=light_float(TL32(light+0xe0));
    float squared=(float)(((double)y*y+(double)x*x)+(double)z*z);
    float distance=(float)sqrt((double)squared);
    float limit=(float)((double)distance-(double)MF32(bound+12)*MF32(sp+12));
    why="number";
    if(!light_finite(squared)||!light_finite(limit)||!light_finite(radius))goto reject;
    why="changed";
    if(TL32(light)!=table || (!arg && TL32(owner+0xf8)!=light))goto reject;
    light_count(L_RADIUS);
    /* Reproduce the visible output of the positive finite sqrt path and
       fnstsw. No writes to dead guest stack temporaries are required. */
    double d=squared;
    uint64_t bits; memcpy(&bits,&d,sizeof bits);
    fcompare(c,radius,limit);
    c->r[0]=((unsigned)(bits>>32)&0xffff0000u)|(fstatus(c)&0xff00u)|(radius>limit);
    c->r[1]=TL32(0x126fd90)?ox:0x11c1740;
    c->r[2]=(c->fpu_cw==0x27f?(oy&0xffff0000u):((c->fpu_cw&0x300u)|0x7fu)<<16)|c->fpu_cw;
    return;
reject:
    light_reject(why,M32(sp),owner,light,table,fn,bound);
    c->r[0]=0;
}

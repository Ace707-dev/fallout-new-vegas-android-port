#include <stdlib.h>
extern unsigned nv_w_dx_flags;
extern void nv_w_dx_take(unsigned*);
unsigned nv_w_flags;
static int nv_w_selected;
static unsigned w_totals[7];
void nv_w_count(unsigned i){__atomic_fetch_add(w_totals+i,1,__ATOMIC_RELAXED);}
static void nv_w_init(int active){
    const char* value=getenv("FNV_W_FLAGS");
    unsigned flags=active?(value?(unsigned)strtoul(value,NULL,10)&127:87):0;
    nv_w_selected=active;
    __atomic_store_n(&nv_w_flags,flags,__ATOMIC_RELEASE);
    __atomic_store_n(&nv_w_dx_flags,flags,__ATOMIC_RELEASE);
}
static void nv_w_report(const char* dir,long long session,unsigned window){
    unsigned dx[5];nv_w_dx_take(dx);
    char path[1200];snprintf(path,sizeof path,"%s/port/native-w.tsv",dir);
    FILE* f=fopen(path,"a");if(!f)return;
    fprintf(f,"%lld %u %u",session,window,__atomic_load_n(&nv_w_flags,__ATOMIC_ACQUIRE));
    for(int i=0;i<5;i++)fprintf(f," %u",dx[i]);
    for(int i=0;i<7;i++)fprintf(f," %u",__atomic_exchange_n(w_totals+i,0,__ATOMIC_RELAXED));
    fputc('\n',f);fclose(f);
}

#include "nv29.h"
Nv29Stats nv29_stats[5][32];
unsigned nv29_mode,nv29_off[5];
static void nv29_init(int enabled){
    const char *v=getenv("FNV_CPU29");
    unsigned n=(enabled && v && v[0]>='A' && v[0]<='E' && !v[1])?v[0]-'A':0;
    __atomic_store_n(&nv29_mode,n,__ATOMIC_RELEASE);
    fprintf(stderr,"FNV29 mode=%c PGO=off base=W0\n",'A'+n);
}
static void nv29_report(const char*dir,long long session,unsigned window){
    static const char *names[]={"set","sub","merge","pool","visible"};
    char path[1200];
    if(snprintf(path,sizeof path,"%s/port/cpu29.tsv",dir)>=(int)sizeof path)return;
    FILE *f=fopen(path,"a");if(!f)return;
    for(unsigned id=0;id<5;id++){
        uint64_t v[10]={0};
        for(unsigned j=0;j<32;j++)for(unsigned i=0;i<10;i++)
            v[i]+=__atomic_exchange_n(&nv29_stats[id][j].v[i],0,__ATOMIC_RELAXED);
        fprintf(f,"%lld\t%u\t%c\t%s",session,window,'A'+__atomic_load_n(&nv29_mode,__ATOMIC_RELAXED),names[id]);
        for(unsigned i=0;i<10;i++)fprintf(f,"\t%llu",(unsigned long long)v[i]);
        fprintf(f,"\t%u\n",__atomic_load_n(nv29_off+id,__ATOMIC_RELAXED));
        if(v[4])fprintf(stderr,"FNV29 disabled %s mismatch=%llu\n",names[id],(unsigned long long)v[4]);
    }
    fclose(f);
}

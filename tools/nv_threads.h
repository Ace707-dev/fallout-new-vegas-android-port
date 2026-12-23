/* Included only in the experimental kernel32.c build. No guest memory reads. */
#include <stdlib.h>
#include <stdio.h>
static int nv_p_main;
int nv_q_enabled; /* 0 = A-P, 1 = Q, 2 = R, 3 = S */
void *nv_s_owner;
unsigned nv_s_primary[5];
_Thread_local unsigned nv_s_local[5];
_Thread_local unsigned nv_q_stats[7];
void nv_q_report(char *line,size_t size) {
    unsigned *s=nv_q_stats;
    size_t n=strlen(line);
    if (!n || n>=size || line[n-1]!='\n') return;
    snprintf(line+n-1,size-n+1," q_tex=%u q_light=%u q_tex_checks=%u q_light_checks=%u q_off=%u q_tex_fallback=%u q_light_fallback=%u\n",
             s[0],s[1],s[2],s[3],s[4],s[5],s[6]);
    if (__atomic_load_n(&nv_q_enabled,__ATOMIC_RELAXED)==3) {
        unsigned *v=__builtin_thread_pointer()==nv_s_owner?nv_s_primary:nv_s_local;
        n=strlen(line);
        if (n && n<size && line[n-1]=='\n')
            snprintf(line+n-1,size-n+1," s_pairs=%u s_single=%u s_checks=%u s_off=%u s_transitions=%u\n",
                     v[0],v[1],v[2],v[3],v[4]);
        v[0]=v[1]=v[2]=v[4]=0;
    }
    s[0]=s[1]=s[2]=s[3]=s[5]=s[6]=0;
}
/* AA64D0 dispatches vtable slot +4. Use the actual target, never TID,
 * startup order, or a second read from the guest thread object. */
void nv_q_dispatch(unsigned target) {
    if (__atomic_load_n(&nv_q_enabled,__ATOMIC_ACQUIRE)!=1) return;
    int ok=0,restored=0;
    if (target==0x8c7720 && __atomic_load_n(&nv_p_main,__ATOMIC_ACQUIRE)) {
        cpu_set_t mask=g_fast;
        CPU_SET(4,&mask); CPU_SET(5,&mask);
        ok=nv_apply_mask(0,&mask);
        if (!ok) restored=nv_apply_mask(0,&g_fast);
    }
    LOG("FNV-Q tid=%d proc=%08x linear=%d verified47=%d restored67=%d",
        gettid(),target,target==0x8c7720,ok,restored);
}
static pthread_mutex_t nv_p_lock=PTHREAD_MUTEX_INITIALIZER;
static struct { int tid; uint32_t entry; } nv_p_guest[128];

static void nv_p_register(uint32_t entry) {
    if (!__atomic_load_n(&nv_p_main,__ATOMIC_ACQUIRE)) return;
    int tid=gettid();
    if (entry==0x00b023f0u) {
        cpu_set_t target=g_fast;
        CPU_SET(4,&target); CPU_SET(5,&target);
        int ok=nv_apply_mask(0,&target);
        int restored=!ok && nv_apply_mask(0,&g_fast);
        LOG("FNV-P task tid=%d verified47=%d restored67=%d",tid,ok,restored);
    }
    pthread_mutex_lock(&nv_p_lock);
    for (unsigned i=0;i<128;i++) if (!nv_p_guest[i].tid) {
        nv_p_guest[i].entry=entry; nv_p_guest[i].tid=tid; break;
    }
    pthread_mutex_unlock(&nv_p_lock);
}
static void nv_p_unregister(void *arg) {
    (void)arg;
    pthread_mutex_lock(&nv_p_lock);
    for (unsigned i=0;i<128;i++) if (nv_p_guest[i].tid==gettid()) nv_p_guest[i].tid=0;
    pthread_mutex_unlock(&nv_p_lock);
}
static unsigned nv_p_entry(int tid) {
    unsigned entry=0;
    pthread_mutex_lock(&nv_p_lock);
    for (unsigned i=0;i<128;i++) if (nv_p_guest[i].tid==tid) { entry=nv_p_guest[i].entry; break; }
    pthread_mutex_unlock(&nv_p_lock);
    return entry;
}
static FILE *nv_p_open(int tid,const char *leaf) {
    char path[96];
    snprintf(path,sizeof path,"/proc/self/task/%d/%s",tid,leaf);
    return fopen(path,"re");
}
static int nv_p_busy;
static long long nv_p_session;
static unsigned nv_p_window;
static void *nv_p_scan(void *arg) {
    (void)arg;
    char path[1200];
    snprintf(path,sizeof path,"%s/port/cpu-threads-%c.tsv",g_game_dir,'P'+__atomic_load_n(&nv_q_enabled,__ATOMIC_RELAXED));
    DIR *dir=opendir("/proc/self/task");
    FILE *out=dir?fopen(path,nv_p_window?"a":"w"):NULL;
    if (out) {
        struct timespec ts;
        clock_gettime(CLOCK_MONOTONIC,&ts);
        int main_tid=__atomic_load_n(&nv_p_main,__ATOMIC_ACQUIRE);
        fprintf(out,"# %lld %u %lld %ld %d\n",nv_p_session,nv_p_window,
                (long long)ts.tv_sec*1000000000+ts.tv_nsec,sysconf(_SC_CLK_TCK),main_tid);
        struct dirent *de;
        while ((de=readdir(dir))) {
            int tid=atoi(de->d_name);
            if (!tid || tid==gettid()) continue;
            char buf[1024],name[32],mask[65]="?";
            FILE *f=nv_p_open(tid,"stat");
            if (!f) continue;
            int read_ok=fgets(buf,sizeof buf,f)!=NULL;
            fclose(f);
            if (!read_ok) continue;
            char *a=strchr(buf,'('), *b=strrchr(buf,')');
            if (!a || !b || b<=a || b-a>31) continue;
            *b=0;
            strcpy(name,a+1);
            for (char *q=name;*q;q++) if (isspace((unsigned char)*q)) *q='_';
            char *save=NULL,*tok=strtok_r(b+1," ",&save);
            unsigned long long ticks=0,birth=0;
            for (int k=3;tok && k<=22;k++,tok=strtok_r(NULL," ",&save)) {
                if (k==14 || k==15) ticks+=strtoull(tok,NULL,10);
                if (k==22) birth=strtoull(tok,NULL,10);
            }
            if (!birth) continue;
            cpu_set_t set;
            if (!sched_getaffinity(tid,sizeof set,&set)) {
                int n=0;
                for (int i=0;i<8;i++) if (CPU_ISSET(i,&set)) mask[n++]='0'+i;
                mask[n]=0;
            }
            long long run=-1,wait=-1,groups[3]={-1,-1,-1};
            if ((f=nv_p_open(tid,"schedstat"))) {
                if (fscanf(f,"%lld %lld",&run,&wait)!=2) run=wait=-1;
                fclose(f);
            }
            if ((f=nv_p_open(tid,"time_in_state"))) {
                int group=-1;
                while (fgets(buf,sizeof buf,f)) {
                    int id; long long amount;
                    if (sscanf(buf,"cpu%d",&id)==1) {
                        group=id==0?0:id==4?1:id==6?2:-1;
                        if (group>=0) groups[group]=0;
                    } else if (group>=0 && sscanf(buf,"%d %lld",&id,&amount)==2) groups[group]+=amount;
                }
                fclose(f);
            }
            fprintf(out,"%d %llu %08x %s %llu %lld %lld %lld %lld %lld %s\n",
                tid,birth,nv_p_entry(tid),*mask?mask:"?",ticks,run,wait,
                groups[0],groups[1],groups[2],*name?name:"?");
        }
        fputs("# end\n",out);
        fclose(out);
    } else LOG("FNV-P snapshot unavailable errno=%d",errno);
    if (dir) closedir(dir);
    __atomic_store_n(&nv_p_busy,0,__ATOMIC_RELEASE);
    return NULL;
}
void nv_p_snapshot(long long session,unsigned window) {
    if (__atomic_exchange_n(&nv_p_busy,1,__ATOMIC_ACQUIRE)) return;
    nv_p_session=session; nv_p_window=window;
    pthread_t pt;
    if (!pthread_create(&pt,NULL,nv_p_scan,NULL)) pthread_detach(pt);
    else __atomic_store_n(&nv_p_busy,0,__ATOMIC_RELEASE);
}

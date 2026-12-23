/* No guest memory reads, allocation or symbol lookup in the crash path. */
static _Thread_local unsigned diag_recent[8],diag_cursor;
static unsigned diag_counts[8],diag_last[8],diag_detail[8],diag_state[7];
static long long diag_session;
#define NV_LOAD(v) __atomic_load_n(&(v),__ATOMIC_RELAXED)
#define NV_SAVE(v,x) __atomic_store_n(&(v),(x),__ATOMIC_RELAXED)
void nv_mark(unsigned fn){diag_recent[diag_cursor++&7]=fn;}
void nv_event(unsigned kind,unsigned value,unsigned detail){
    if(kind>=8)return;
    NV_SAVE(diag_last[kind],value);NV_SAVE(diag_detail[kind],detail);
    unsigned n=__atomic_add_fetch(&diag_counts[kind],1,__ATOMIC_RELAXED);
    if(kind<5 && !(n&(n-1)))
        fprintf(stderr,"FNVGuard kind=%u value=%08x detail=%08x count=%u\n",kind,value,detail,n);
}
static int fp_read(const char*);
static int fp_thermal(void);
static void nv_snapshot(long long session,unsigned window,unsigned flags,unsigned planes){
    NV_SAVE(diag_session,session);
    NV_SAVE(diag_state[0],window);NV_SAVE(diag_state[1],flags);
    NV_SAVE(diag_state[2],fp_thermal());
    NV_SAVE(diag_state[3],fp_read("/sys/class/power_supply/battery/temp"));
    NV_SAVE(diag_state[4],fp_read("/sys/devices/system/cpu/cpufreq/policy4/scaling_cur_freq"));
    NV_SAVE(diag_state[5],fp_read("/sys/devices/system/cpu/cpufreq/policy6/scaling_cur_freq"));
    NV_SAVE(diag_state[6],planes);
}
void nv_dump26(FILE* f){
    fprintf(f,"FNVContext session=%lld window=%u flags=%u thermal=%d batt_dC=%d mid_kHz=%d big_kHz=%d valid=%u\n",
        NV_LOAD(diag_session),NV_LOAD(diag_state[0]),NV_LOAD(diag_state[1]),(int)NV_LOAD(diag_state[2]),
        (int)NV_LOAD(diag_state[3]),(int)NV_LOAD(diag_state[4]),(int)NV_LOAD(diag_state[5]),NV_LOAD(diag_state[6]));
    fprintf(f,"FNVRecent");
    for(unsigned i=0;i<8;i++)fprintf(f," %08x",diag_recent[(diag_cursor+i)&7]);
    fprintf(f,"\n");
    for(unsigned i=0;i<8;i++)fprintf(f,"FNVGuard kind=%u value=%08x detail=%08x count=%u\n",
        i,NV_LOAD(diag_last[i]),NV_LOAD(diag_detail[i]),NV_LOAD(diag_counts[i]));
}

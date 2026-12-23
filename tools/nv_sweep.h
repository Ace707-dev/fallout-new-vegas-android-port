/* Optional, single-owner sweep. Current settings always describe the window
 * just finished. Never mix a partially loaded scene into an accepted block. */
static unsigned sweep,sweep_index,sweep_step,sweep_ready;
static const unsigned presets[]={0,1,2,4,8,16,32,64,87,127,0};
static void apply_flags(unsigned flags){
    __atomic_store_n(&nv_w_flags,flags,__ATOMIC_RELEASE);
    __atomic_store_n(&nv_w_dx_flags,flags,__ATOMIC_RELEASE);
}
static void nv_next(const char *dir,long long sid,unsigned window,unsigned valid,unsigned checks_failed){
    if(!sweep)return;
    unsigned current=NV_LOAD(nv_w_flags);
    char path[1200];
    snprintf(path,sizeof path,"%s/port/sweep26.tsv",dir);
    FILE* f=fopen(path,"a");
    if(!f){apply_flags(0);sweep=0;return;}
    int active=valid>=300000;
    // Require three consecutive windows in a populated scene before starting.
    if(!sweep_ready){
        sweep_step=active?sweep_step+1:0;
        if(sweep_step==3){sweep_step=0;sweep_ready=1;}
        fprintf(f,"%lld %u -1 0 %u %u 0\n",sid,window,current,valid);
    }else{
        if(!active)sweep_step=0;
        if(active)++sweep_step;
        fprintf(f,"%lld %u %u %u %u %u %u\n",sid,window,sweep_index,sweep_step,current,valid,checks_failed);
        if(sweep_step==10){
            sweep_step=0;
            if(++sweep_index==sizeof presets/sizeof presets[0]){
                sweep=0;apply_flags(0);
                fprintf(stderr,"FNVSweep complete session=%lld window=%u\n",sid,window);
            }else apply_flags(presets[sweep_index]);
        }
    }
    if(checks_failed){sweep=0;apply_flags(0);fprintf(stderr,"FNVSweep stopped on mismatch\n");}
    fclose(f);
}

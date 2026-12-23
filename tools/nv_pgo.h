/* Compiler-rt instrumentation is linked only into a training build. Snapshot
 * counters into private storage. Checkpoints replace each other atomically. */
extern uint64_t __llvm_profile_get_size_for_buffer(void);
extern int __llvm_profile_write_buffer(char *);
static void nv_profile_checkpoint(long long session,unsigned window){
    if(window!=4 && window%30)return;
    const char *dir=getenv("FNV_PROFILE_DIR");
    if(!dir || !*dir)return;
    char dst[1024],tmp[1040];
    if(snprintf(dst,sizeof dst,"%s/nv-%lld.profraw",dir,session)>=(int)sizeof dst)return;
    snprintf(tmp,sizeof tmp,"%s.tmp",dst);
    uint64_t bytes=__llvm_profile_get_size_for_buffer();
    if(!bytes || bytes>128u*1024u*1024u)return;
    char *buf=malloc(bytes);
    if(!buf)return;
    if(!__llvm_profile_write_buffer(buf)){
        FILE *fp=fopen(tmp,"wb");
        if(fp){
            size_t n=fwrite(buf,1,bytes,fp);
            int closed=fclose(fp);
            if(n==bytes && !closed && !rename(tmp,dst))
                fprintf(stderr,"FNV PGO session=%lld window=%u bytes=%llu\n",session,window,(unsigned long long)bytes);
            else unlink(tmp);
        }
    }
    free(buf);
}

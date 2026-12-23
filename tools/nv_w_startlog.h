/* Android may assign a transient unique_fd to 2 during startup.
 * Never close and reopen the stderr slot, or take another owner's fd. */
extern uint64_t android_fdsan_get_owner_tag(int) __attribute__((weak));
static FILE *nv_private_log;
static void nv_open_log(const char *path) {
    int fd=open(path,O_WRONLY|O_CREAT|O_TRUNC|O_CLOEXEC,0600);
    if(fd<0)return;
    if(fd==STDERR_FILENO){
        clearerr(stderr);
    }else if((android_fdsan_get_owner_tag && android_fdsan_get_owner_tag(STDERR_FILENO)) ||
             dup2(fd,STDERR_FILENO)<0){
        nv_private_log=fdopen(fd,"w");
        if(!nv_private_log){close(fd);return;}
        setvbuf(nv_private_log,NULL,_IOLBF,0);
        fprintf(nv_private_log,"FNV: separate launch/crash log, stderr unavailable\n");
        return;
    }else{
        close(fd);
        clearerr(stderr);
    }
    setvbuf(stderr,NULL,_IOLBF,0);
}
static FILE *nv_main_log(void){return nv_private_log?nv_private_log:stderr;}
#undef stderr
#define stderr nv_main_log()

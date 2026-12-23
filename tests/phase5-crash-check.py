"""Emit a standalone Android regression test for both cpu23 traces."""
import sys, tempfile, runpy
from pathlib import Path
root=Path(__file__).resolve().parents[1]
gen=Path(sys.argv[1])
s=(gen/'exe_14.c').read_text(encoding='utf8')
if 'FNV nav: skipped' not in s:
    with tempfile.TemporaryDirectory() as td:
        p=Path(td)
        (p/'exe_14.c').write_text(s,encoding='utf8')
        (p/'main.c').write_bytes((gen.parent/'Skyrim_Android/runtime/main.c').read_bytes())
        runpy.run_path(str(root/'tools/phase5.py'))['guard_startup_and_nav'](p,p)
        s=(p/'exe_14.c').read_text(encoding='utf8')
def function(text,name):
    i=text.index('void f_'+name+'(CPU *c) {')
    return text[i:text.index('\n}',i)+2]
print(r'''
#include "x86.h"
#include "lift_prelude.h"
#include <assert.h>
#include <fcntl.h>
#include <stdio.h>
#include <unistd.h>
#include <stdlib.h>
#include <sys/stat.h>
#include <sys/wait.h>
#define LOG(...) ((void)0)
uint8_t *MEM;
static int calls;
static void f_690890(CPU *c){calls++; c->r[4]+=4;}
static void f_559450(CPU *c){c->r[0]=1;c->r[4]+=4;}
static unsigned simulated_owner;
#define android_fdsan_get_owner_tag test_fd_owner
#include "nv_w_startlog.h"
uint64_t test_fd_owner(int fd){return simulated_owner;}
''')
print(function((gen/'exe_13.c').read_text(encoding='utf8'),'68F320'))
print(function(s,'69AD00'))
print(r'''
int main(void){
    MEM=calloc(1,0x30000);
    const unsigned cases[]={0,4,0xfffc,0x13001,0xfffffffc,0x13000,0x13000};
    for(unsigned i=0;i<7;i++){
        CPU c={0};c.r[4]=0x20000;c.r[1]=cases[i];c.r[5]=1234;
        M32(0x13008)=i==5?16:0;
        M32(0x13054)=0x18000;
        M32(0x20004)=0x1a000;M32(0x1a000)=0;
        f_69AD00(&c);
        assert(c.r[4]==0x20008 && c.r[5]==1234);
        assert((c.r[0]&255)==(i==6) && calls==(i==6));
        assert(M32(0x1a000)==0);
    }
    for(int x=0;x<3;x++){
        pid_t child=fork();assert(child>=0);
        if(child==0){
            struct stat old,now;
            assert(!fstat(2,&old));
            if(x==2)close(2);
            simulated_owner=x==1;
            nv_open_log("probe.log");
            if(x==1)assert(nv_private_log && !fstat(2,&now) && old.st_ino==now.st_ino);
            else assert(!nv_private_log);
            fprintf(stderr,"probe %d\n",x);fflush(stderr);
            _exit(0);
        }
        int status;assert(waitpid(child,&status,0)==child && status==0);
        FILE* fp=fopen("probe.log","r");assert(fp);
        char line[200]={0};int value=-1;
        while(fgets(line,sizeof line,fp))if(sscanf(line,"probe %d",&value)==1)break;
        fclose(fp);assert(value==x);
    }
    puts("PASS nav: null, low, unaligned, overflow, disabled, valid; log: open, simulated owner, closed");
}''')

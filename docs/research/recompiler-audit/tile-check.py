"""Compile a standalone Android regression test from the actual guarded functions."""
import sys,re,subprocess
from pathlib import Path
d=Path(__file__).parent
s=(d.parent/'gen/exe_32.c').read_text()
code=s[s.index('/* NV_TILE_MODEL'):s.index('void f_A04640(CPU')]
for f in ['A04640','A08A20']:
    i=s.index('void f_'+f+'(CPU *c) {')
    code+=s[i:s.index('\n}',i)+2]+'\n'
stubs=''.join('void f_'+f+'(CPU*c){puts(__func__);exit(5);}\n' for f in sorted(set(re.findall(r'\bf_([A-F0-9]+)\(c\)',code))) if f!='A08A20')
test=r"""
#include "funcs_exe.h"
#include "rt.h"
#include "lift_prelude.h"
#include <stdlib.h>
#include <assert.h>
uint8_t *MEM;
int g_log_level=1;
static int locks, enters, callbacks;
void rt_call_ic(CPU*c,uint32_t t,const FnEntry **cache){
    if(t==1){locks++;enters++;}
    else if(t==2)locks--;
    else if(t==3){callbacks++; M32(0x2002c)=2;c->r[0]=callbacks==2;c->r[4]+=4;return;}
    else {printf("unexpected %x\\n",t);exit(6);}
    c->r[4]+=8;
}
"""
main=r"""
int main(){
 MEM=calloc(1,0x1400000);
 CPU cpu={0};
 cpu.fs_base=0x40000;
 M32(0xFDF05C)=1;M32(0xFDF100)=2;
 M32(0x20000)=0x50000;M32(0x50008)=3;
 M32(0x4002c)=0x60000;M32(0x60000)=0x70000;M32(0x702b4)=42;
 uint32_t values[]={2,1,65535,0xffffffff,0,0x30000,0,0};
 for(int i=0;i<8;i++)for(int update=0;update<2;update++){
    if(i>=5 && !update)continue;
    cpu.r[1]=0x20000;cpu.r[4]=0x80000;cpu.r[5]=0x98765;
    M32(0x40000)=0x12345;M32(0x2002c)=values[i];
    M32(0x20030)=(i==4 || i==5)?0:2;M32(0x80008)=0;M32(0x80004)=0;
    int old=enters;
    if(update)f_A04640(&cpu);else f_A08A20(&cpu);
    assert(locks==0 && enters==old+update);
    assert(M32(0x40000)==0x12345 && cpu.r[5]==0x98765);
    assert(cpu.r[4]==0x80004+4*update && M32(0x702b4)==42);
    assert(M32(0x2002c)==(i>=6?2:values[i]));
    if(update)assert(!(cpu.r[0]&255));
 }
 assert(callbacks==2);
 puts("PASS 13 cases: stack, FS, owner, render heap and menu lock");
}
"""
(d/'tile-check.c').write_text(test+stubs+code+main)
subprocess.run([sys.argv[1],'--target=aarch64-linux-android28','-O2','-fwrapv','-fno-strict-aliasing','-w','-I','Skyrim_Android/runtime','-I',str(d.parent/'gen'),str(d/'tile-check.c'),'-o',str(d/'tile-check')],check=True)

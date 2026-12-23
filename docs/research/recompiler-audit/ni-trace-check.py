"""From workspace root pass NDK clang.exe. Uses local generated files only."""
from pathlib import Path
import sys, subprocess
d=Path(__file__).parent
gen=d.parent/'gen'
code=r"""
#include "funcs_exe.h"
#include "rt.h"
#include "lift_prelude.h"
#include <assert.h>
#include <stdlib.h>
#define NV_NI_IMPLEMENTATION
#include "nv_ni_trace.h"
int g_log_level=1;
uint8_t *MEM;
"""
for line in Path('Skyrim_Android/runtime/kernel32.c').read_text().splitlines():
    if line.startswith(('SHIM(InterlockedIncrement) ', 'SHIM(InterlockedDecrement) ')):
        code+=line+'\n'
for unit, names in [('00','401970 4019A0 40F6E0 40B460'),('13','66B0D0'),('48','CFCC20'),('32','A08A20')]:
    s=(gen/f'exe_{unit}.c').read_text()
    if unit=='32':
        code+=s[s.index('/* NV_TILE_MODEL'):s.index('void f_A04640(CPU')]
    for name in names.split():
        i=s.index('void f_'+name+'(CPU *c) {')
        code+=s[i:s.index('\n}',i)+2]+'\n'
code+=r"""
enum { A=0x20000,B=0x21000,VT=0x30000,OWNER=0x40000,SLOT=OWNER+0x2c,SP=0x80000 };
static int cascade, deadA,deadB,late,inc,dec,attached,sever;
static CPU cpu;
void f_A01750(CPU *c){sever++; c->r[4]+=4;}
void rt_call_ic(CPU*c,uint32_t t,const FnEntry **cache){
 if(t==1 || t==2){
    unsigned addr=ARG(0);
    assert(addr==A+4 || addr==B+4);
    if(t==1){inc++;if(addr==B+4 && deadB)late++;shim_InterlockedIncrement(c);}
    else {dec++;shim_InterlockedDecrement(c);}
    return;
 }
 if(t==3){f_CFCC20(c);return;}
 assert(t==4 && ARG(0)==1);
 unsigned obj=c->r[1];
 assert((obj==A || obj==B) && !M32(obj+4));
 // Logical tombstone, never recycle the storage in this simulation.
 if(obj==A){
    deadA++;
    attached+=M32(SLOT)==A;
    if(cascade){
        c->r[4]-=4;M32(c->r[4])=0;c->r[1]=B;f_401970(c);
    }
 } else deadB++;
 c->r[4]+=8;
}
static void init(unsigned n){
 memset(&cpu,0,sizeof cpu);cpu.fs_base=0x50000;
 M32(A)=M32(B)=VT;M32(A+4)=n;M32(B+4)=1;M32(SLOT)=A;
 M32(SP)=0;cpu.r[4]=SP;
 cascade=deadA=deadB=late=inc=dec=attached=sever=0;
}
static void set(unsigned p){
 cpu.r[4]=SP;cpu.r[1]=SLOT;M32(SP+4)=p;f_66B0D0(&cpu);
 assert(cpu.r[4]==SP+8 && cpu.r[0]==SLOT && M32(SLOT)==p);
}
static void hold(unsigned p,int add){
 cpu.r[4]=SP;cpu.r[1]=p;
 if(add)f_40F6E0(&cpu);else f_401970(&cpu);
 assert(cpu.r[4]==SP+4);
}
int main(){
 MEM=calloc(1,0x1400000);assert(MEM);
 M32(0xFDF1C0)=1;M32(0xFDF1C4)=2;M32(VT+4)=3;M32(VT)=4;
 init(1);set(A);assert(!inc&&!dec);
 set(B);assert(deadA==1 && attached==1 && M32(B+4)==2 && !late);
 set(0);assert(M32(B+4)==1 && !deadB);
 set(0);assert(dec==2);
 init(1);for(int i=0;i<100000;i++){hold(A,1);hold(A,0);}
 assert(!deadA && M32(A+4)==1);
 for(int j=0;j<5;j++)assert(nv_ni_reports[j]==0);
 puts("PASS assignment, self, null, 100000 balanced pairs");
 for(int n=1;n<=2;n++){
   init(n);cpu.r[1]=OWNER;f_A08A20(&cpu);
   assert(cpu.r[4]==SP+4 && !M32(SLOT) && M32(A+4)==n-1);
   assert(inc==1 && dec==2 && deadA==(n==1) && !attached && sever==1);
 }
 init(1);M32(SLOT)=2;cpu.r[1]=OWNER;f_A08A20(&cpu);
 assert(M32(SLOT)==2 && !inc && !dec && !sever);
 assert(nv_ni_reports[3]==1);
 init(2); nv_ni_watch(OWNER,A,0xA04694);set(B);
 struct nv_ni_slot *s=&nv_ni_tls.slots[nv_ni_index(SLOT)&255u];
 assert(s->writer && s->old==A && s->next==B);
 nv_ni_watch(OWNER,2,0xA04705);
 assert(nv_ni_reports[3]==2);
 puts("PASS Tile hold, clear, release (1 and 2 owners), low pointer guard");
 init(0);hold(A,0);assert(M32(A+4)==0xffffffffu && !deadA);
 assert(nv_ni_reports[0]==1);
 puts("CONTROL decrement from zero -> 0xffffffff without DeleteThis");
 init(1);cascade=1;set(B);assert(deadA==1 && deadB==1 && late==1);
 assert(nv_ni_reports[1]==1 && nv_ni_reports[2]==1);
 puts("CONTROL old owner drops last B: one retain after logical destruction");
 init(1);cascade=1;hold(B,1);set(B);hold(B,0);
 assert(deadA==1 && !deadB && !late && M32(B+4)==1);
 assert(nv_ni_reports[2]==1);
 puts("PASS temporary hold prevents late retain in synthetic cascade");
}
"""
(d/'ni-trace-check.c').write_text(code)
subprocess.run([sys.argv[1],'--target=aarch64-linux-android28','-O2','-fwrapv','-fno-strict-aliasing','-I','Skyrim_Android/runtime','-I',str(gen),str(d/'ni-trace-check.c'),'-o',str(d/'ni-trace-check')],check=True)

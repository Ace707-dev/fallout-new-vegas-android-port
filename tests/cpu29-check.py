"""Emit a standalone differential harness from either a CPU29 or clean lift."""
import sys,re
from pathlib import Path
gen=Path(sys.argv[1])
print('''#include "x86.h"
#include "lift_prelude.h"
#include "nv29.h"
#include <stdio.h>
#include <assert.h>
#include <stdlib.h>
#include <sys/mman.h>
#include <unistd.h>
#include <sys/stat.h>
#define W_ON(x) 0
unsigned fnv_fp_epoch;
void fp_finish(unsigned*p){}
unsigned fnv_fp_enter(unsigned a,unsigned b){return 0;}
uint8_t *MEM;
static int seen;
static unsigned order;
void f_A59E00(CPU*c){
 unsigned sp=c->r[4];
 assert(M32(sp)==0xA5DC23 && M32(sp+4)==0x456);
 order=order*31+c->r[1];seen++;
 if(seen==1)M32(0x200a0)=0x28000;
 c->r[4]+=8;c->r[0]=0x345;c->r[1]=0x789;
}
void f_EC6040(CPU*c){
 assert(M32(c->r[4])==0xA7F494 || M32(c->r[4])==0xA7F53C);
 ST(0)=sqrt(ST(0));c->r[4]+=4;c->r[0]=0x55550000;
}
#include "nv29_math.h"
#include "nv29_report.h"
''')
for n,h,level,call in [(0,'416870',1,'nv29_vec(c,&t,0,'),(1,'439EF0',1,'nv29_vec(c,&t,1,'),(35,'A7F3F0',2,'nv29_merge(c,&t,'),(35,'AA6DB0',3,'nv29_pool(c,&t,'),(34,'A5DBE0',4,'')]:
    s=(gen/f'exe_{n:02}.c').read_text(encoding='utf8')
    def get(name):
        return re.search(r'^'+name+r'\(CPU \*c\) \{.*?^\}',s,re.M|re.S)[0]
    f=get('void f_'+h)
    if 'NV29_BEGIN' in f:
        if call:print(get('static void original29_'+h))
        print(f)
    elif call:
        print(f.replace('void f_'+h,'static void original29_'+h,1))
        i=['416870','439EF0','A7F3F0','AA6DB0'].index(h)
        print(f'void f_{h}(CPU*c){{NV29_BEGIN({i},{level});if(!t.active || !{call}original29_{h}))original29_{h}(c);}}')
    else:
        loop=(Path(__file__).resolve().parents[1]/'tools/nv29_visible.h').read_text()
        print(f.replace('L_A5DBE0:', 'NV29_BEGIN(4,4);\nL_A5DBE0:').replace('L_A5DC10:',loop+'\nL_A5DC10:'))
print(r'''
static unsigned seed=83;
static unsigned rnd(void){seed^=seed<<13;seed^=seed>>17;seed^=seed<<5;return seed;}
static float val(void){return ((int)(rnd()%20001)-10000)*0.007f;}
static void wrong(CPU*c){original29_416870(c);c->r[0]^=1;}
int main(){
 MEM=calloc(1,0x1300000);assert(MEM);
 MF32(0x11AB3C0)=0.00001f;MF64(0x1011588)=0.5;
 void (*fn[])(CPU*)={f_416870,f_439EF0,f_A7F3F0,f_AA6DB0,f_A5DBE0};
 unsigned sp=0x18000,d=0x20000,b=0x23000;
 for(int k=0;k<5;k++)for(unsigned j=0;j<20000;j++){
  CPU old={0};
  for(int i=0;i<8;i++){old.r[i]=rnd();old.st[i]=val();}
  old.top=j%8;old.r[4]=sp;old.r[1]=d;old.fpu_cw=0x27f;
  for(int i=0;i<4;i++){MF32(d+4*i)=val();MF32(b+4*i)=val();MF32(sp+4+4*i)=val();}
  if(k==1){M32(sp+4)=j%3==0?d:0x21000;M32(sp+8)=b;}
  if(k==2){
    MF32(d+12)=fabsf(val());MF32(b+12)=fabsf(val());M32(sp+4)=b;
    if(j%5==0)memcpy(MEM+b,MEM+d,12);
    if(j%7==0)MF32(b+12)=MF32(d+12);
    if(j%11==0)M32(sp+4)=d;
    if(j%13==0){memcpy(MEM+b,MEM+d,16);MF32(b)+=0.000001f;}
  }
  if(k==3){
    unsigned n=j%257;M32(sp)=0xAA6ACE;M32(d+72)=b;M32(d+76)=n;
    for(unsigned i=0;i<n;i++)M16(b+i*2)=i;
    if(n && j%4)M16(b+2*(j%3==0?n-1:rnd()%n))=0xffff;
    if(n && j%5==0)M16(b)=0xffff;
  }
  if(k==4){
    M32(sp+4)=0x456;M32(d+32)=b;MF32(b+12)=j%19?1:0;
    M16(d+0xa6)=j%41;M32(d+0xa0)=0x26000;
    for(unsigned i=0;i<41;i++){
        M32(0x26000+i*4)=i%2?0:0x32000+4*i;
        M32(0x28000+i*4)=i%3?0x33000+4*i:0;
    }
  }
  unsigned char buf[0x3000],stk[144],post[144],output[0x3000];
  memcpy(buf,MEM+d,sizeof buf);memcpy(stk,MEM+sp-128,144);
  CPU ref=old,test=old;
  nv29_mode=0;seen=order=0;fn[k](&ref);unsigned visits=seen,hash=order;
  memcpy(output,MEM+d,sizeof output);memcpy(post,MEM+sp-128,144);
  memcpy(MEM+d,buf,sizeof buf);memcpy(MEM+sp-128,stk,144);
  nv29_mode=4;seen=order=0;fn[k](&test);
  if(nv29_off[k]||memcmp(output,MEM+d,sizeof output)||memcmp(post,MEM+sp-128,144)||memcmp(&ref,&test,sizeof ref)||visits!=seen||hash!=order){
    printf("FAIL k=%d j=%u off=%u seen=%u/%u\n",k,j,nv29_off[k],visits,seen);
    for(int i=0;i<8;i++)printf("r%d %x %x st %a %a\n",i,ref.r[i],test.r[i],ref.st[i],test.st[i]);
    for(int i=0;i<144;i++)if(post[i]!=MEM[sp-128+i])printf("stack %d\n",i-128);
    return 2;
  }
 }
 for(int k=0;k<5;k++){
   unsigned long long done=0,checks=0;
   for(int i=0;i<32;i++){done+=nv29_stats[k][i].v[1];checks+=nv29_stats[k][i].v[3];}
   printf("PASS %d native=%llu checks=%llu\n",k,done,checks);assert(done>10000 && checks>0);
 }
 size_t page=sysconf(_SC_PAGESIZE);
 char* region=mmap(NULL,page*2,PROT_READ|PROT_WRITE,MAP_ANONYMOUS|MAP_PRIVATE,-1,0);
 assert(region!=MAP_FAILED&&mprotect(region+page,page,PROT_NONE)==0);
 for(unsigned n=0;n<96;n++){
    uint16_t *p=(uint16_t*)(region+page)-n;
    memset(p,0,n*2);assert(nv29_find(p,n)==UINT32_MAX);
    for(unsigned i=n;i>0;i--){p[i-1]=65535;assert(nv29_find(p,n)==i-1);}
 }
 assert(!nv29_span(2,12,sp)&&!nv29_span(sp-4,12,sp)&&!nv29_span(0xfffffffcu,12,sp));
 for(unsigned level=0;level<5;level++){
    char mode[]={ 'A'+level,0 };setenv("FNV_CPU29",mode,1);nv29_init(1);
    for(unsigned k=0;k<5;k++){
      Nv29 t=nv29_begin(k,k==0?1:k);
      assert(t.active==(level>=(k==0?1:k)));
    }
 }
 CPU x={0};x.r[1]=d;x.r[4]=sp;
 for(int i=0;i<3;i++)MF32(sp+4+4*i)=0.25f;
 Nv29 chk=nv29_begin(0,1);chk.check=1;
 assert(nv29_vec(&x,&chk,0,wrong));
 assert(nv29_off[0] && !nv29_begin(0,1).active && nv29_begin(1,1).active);
 mkdir("port",0700);nv29_report(".",42,1);
 puts("PASS guard page, 4560 first match cases, mode gates, forced mismatch disables only set");
 return 0;
}
''')

import sys,os,struct,re,collections
from pathlib import Path
base=Path("new-vegas-local")
work=base/'recompiler-audit'
work.mkdir(exist_ok=True)
sys.argv=['audit',str(base/'FalloutNV.exe.unpacked.exe'),str(base/'analysis/functions.json'),str(work)]
import lift
from capstone import x86

from unicorn import Uc,UC_ARCH_ARM64,UC_ARCH_X86,UC_MODE_32,UC_MODE_ARM
from unicorn import x86_const as X,arm64_const as A
import subprocess,random,json
R='eax ecx edx ebx esp ebp esi edi'.split()
cases={}
for name in 'c79680 c79a50 761540 42fc00 aa4150 ec44d0 b6dd00 b6d5e0 6d9480 6e5cc0'.split():
 for a,b in lift.data['functions']['0x'+name]:
  for i in lift.decode_block(a,b):
   if i.mnemonic in 'cwde movzx movsx shl shr shufps unpckhps mulps addps subps addss movss movaps andps xorps'.split() or i.mnemonic in ('rep movsd','rep movsb'):
    if any(o.type==x86.X86_OP_MEM and (abs(o.mem.disp)>1024 or o.mem.index and o.mem.index!=x86.X86_REG_ECX) for o in i.operands):continue
    cases.setdefault(bytes(i.bytes),hex(i.address))
for h in '660fbae010 6668ff7f f20f1107 66d3e0 0fbf06 660fabc8 660fba2f10 660fba3710 660fba3f10'.split():
 cases.setdefault(bytes.fromhex(h),'control')
src=r"""
#include "lift_prelude.h"
uint8_t *MEM;
__attribute__((section(".text.entry"))) void run(CPU*c, unsigned id,uint8_t*base,Flags *fp,Xmm *x){
 MEM=base;
 uint32_t eax,ecx,edx,ebx,esp,ebp,esi,edi;
 Flags f=*fp;RELOAD();
 for(int k=0;k<8;k++)c->xmm[k]=x[k];
 switch(id){
"""
tests=[]
for op,addr in cases.items():
 i=next(lift.md.disasm(op,0x100000))
 try:lines=lift.Lifter(0x100000,[],set()).lift(i)
 except lift.Unsupported:continue
 src+='case %s: { %s }break;\n'%(len(tests),' '.join(lines))
 tests.append((op,addr,i.mnemonic+' '+i.op_str))
src+=r"""
 }
 SPILL(); *fp=f;
 for(int k=0;k<8;k++)x[k]=c->xmm[k];
}
void *memmove(void*d,const void*s,size_t n){
 unsigned char*p=d;const unsigned char*q=s;
 if(p<q)for(size_t j=0;j<n;j++)p[j]=q[j];else while(n){--n;p[n]=q[n];}
 return d;
}
void *memcpy(void*d,const void*s,size_t n){return memmove(d,s,n);}
"""
(work/'ops.c').write_text(src)
(work/'layout.ld').write_text('SECTIONS { . = 0x100000; .text : { *(.text.entry) *(.text*) } .rodata : { *(.rodata*) } .data : { *(.data*) *(.bss*) } /DISCARD/ : { *(.eh_frame*) *(.note*) } }')
subprocess.run([os.environ['LLVM']+'/clang.exe','--target=aarch64-linux-android28','-O2','-fwrapv','-fno-strict-aliasing','-fno-stack-protector','-ffreestanding','-fno-builtin','-nostdlib','-static','-I','Skyrim_Android/runtime','-Wl,--oformat=binary,-T,'+str(work/'layout.ld'),str(work/'ops.c'),'-o',str(work/'ops.bin')],check=True)
m=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
m.mem_map(0x100000,0x200000);m.mem_write(0x100000,(work/'ops.bin').read_bytes())
m.mem_map(0x20010000,0x10000)
r=random.Random(123)
bad=[];n=0
for j,(op,addr,name) in enumerate(tests):
 u=Uc(UC_ARCH_X86,UC_MODE_32);u.mem_map(0x100000,4096);u.mem_write(0x100000,op);u.mem_map(0x10000,65536)
 for k in range(16):
  vals=[0x12000,k,0x13000,0x14000,0x15000,0x16000,0x17000,0x18000]
  if '[ecx' in name:vals[1]=0x19000
  if name.startswith('rep '):vals[7]=vals[6]+[4,-4,0,128][k%4]
  reg=struct.pack('<8I',*vals)
  data=bytearray(r.randbytes(65536))
  for off in [0x2000,0x2004,0x3000+2*k,0x7000]:
   struct.pack_into('<H',data,off,[0,1,0x7fff,0x8000,0xffff,0xfffe,0x1234,0xabcd][k%8])
  xmm=struct.pack('<32f',*[r.uniform(-100,100) for _ in range(32)])
  df=k%2 if name.startswith('rep ') else 0
  u.mem_write(0x10000,bytes(data));m.mem_write(0x20010000,bytes(data))
  for rr,v in zip(R,vals):u.reg_write(getattr(X,'UC_X86_REG_'+rr.upper()),v)
  for q in range(8):u.reg_write(X.UC_X86_REG_XMM0+q,int.from_bytes(xmm[q*16:q*16+16],'little'))
  u.reg_write(X.UC_X86_REG_EFLAGS,2+(df<<10))
  m.mem_write(0x200000,reg+struct.pack('<II',0,df)+bytes(512));m.mem_write(0x201000,bytes(20));m.mem_write(0x202000,xmm)
  for q,v in enumerate([0x200000,j,0x20000000,0x201000,0x202000]):m.reg_write(A.UC_ARM64_REG_X0+q,v)
  m.reg_write(A.UC_ARM64_REG_SP,0x2ff000);m.reg_write(A.UC_ARM64_REG_LR,0x1ff000)
  try:
   u.emu_start(0x100000,0x100000+len(op),count=500)
   m.emu_start(0x100000,0x1ff000,count=10000)
   assert m.reg_read(A.UC_ARM64_REG_PC)==0x1ff000
  except:print('ERROR',name,hex(m.reg_read(A.UC_ARM64_REG_PC)));raise
  regs=struct.pack('<8I',*[u.reg_read(getattr(X,'UC_X86_REG_'+rr.upper())) for rr in R])
  xx=b''.join(u.reg_read(X.UC_X86_REG_XMM0+q).to_bytes(16,'little') for q in range(8))
  diff=[key for key,a,b in [('regs',regs,m.mem_read(0x200000,32)),('xmm',xx,m.mem_read(0x202000,128)),('mem',u.mem_read(0x10000,65536),m.mem_read(0x20010000,65536))] if a!=b]
  if diff:bad.append((addr,name,k,diff))
  n+=1
print('cases',len(tests),'executions',n,'bad',collections.Counter((a,b) for a,b,k,d in bad))
(work/'results.json').write_text(json.dumps(dict(tests=[(a,b,c.hex()) for c,a,b in tests],executions=n,bad=bad),indent=2))

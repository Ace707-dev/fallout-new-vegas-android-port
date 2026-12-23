"""Run isolated checks on the actual guarded list code with a simulated guest and lock."""
from pathlib import Path
import ctypes as ct
import subprocess,sys,tempfile

root,llvm=map(Path,sys.argv[1:3])
def body(i,n):
    s=(root/'new-vegas-local/gen'/f'exe_{i:02d}.c').read_text()
    j=s.index(f'void f_{n}(CPU *c) {{')
    return s[j:s.index('\n}',j)+2]
header=(root/'Skyrim_Android/runtime/lift_prelude.h').read_text()
pop=body(19,'7B5390')
read=body(32,'A07580')
drain=body(32,'A04200')
drain=drain[drain.index('L_A04279:'):drain.index('L_A0429F:')]
code=r'''
typedef unsigned uint32_t;
typedef unsigned char uint8_t;
typedef struct {uint32_t r[8],fs_base;} CPU;
typedef struct {int zf;} Flags;
static uint32_t mem[0x1200000/4];
static int depth, frees, reads, fault, change;
#define M32(x) mem[(x)/4]
#define M8(x) ((uint8_t*)mem)[x]
#define TS32(x,v) (M32(x)=(v))
#define LOG(...) ((void)0)
#define H 0x11F3318u
#define T (H+4)
#define N (H+8)
#define A 0x1000
#define B 0x2000
static unsigned TL32(unsigned a) {
 if(a<16 || a>=sizeof mem){fault=1;return 0;}
 if(a==H && ++reads==change) return change<0 ? B : 0;
 return M32(a);
}
static unsigned logic32(unsigned x, Flags *f){f->zf=!x; return x;}
#define sub32(a,b,f) logic32((a)-(b),f)
#define add32(a,b,f) logic32((a)+(b),f)
static void f_A044F0(CPU *c){depth++; c->r[4]+=4;}
static void f_A04500(CPU *c){depth--; c->r[4]+=4;}
static void f_4A49E0(CPU *c){frees++; if(M32(c->r[4]+4)!=A)fault=1; c->r[4]+=8;}
'''
code+=header[header.index('#define SPILL'):header.index('static inline void rt_movsd')]
code+=pop+'\n'+read+'\n'
code+='''
static void drain_one(CPU *c){
 uint32_t eax=0,ecx=0,edx=0,ebx=0,esp=c->r[4],ebp=c->r[5],esi=0,edi=0;
 Flags f={0};
'''+drain+'''
L_A042BA: fault=2; return;
L_A0429F: fault=3; return;
L_A04373: return;
}
__declspec(dllexport) int check(unsigned n) {
 unsigned sp=0x100000;
 CPU cpu={{0,H,0,0,sp,0x110000,0,0},0x8000};
 CPU *c=&cpu;
 M32(0x8000)=0xabcdef;
 depth=frees=reads=fault=change=0;
 M32(H)=0;M32(T)=0;M32(N)=1;M32(sp+4)=1;
 M32(A)=0;M32(A+8)=0x3000;M32(0x3030)=0x401;
 if(n==0) M32(N)=0;
 if(n==1) M32(sp+4)=0;
 if(n==2 || n==3) M32(T)=B;
 if(n==3) {
   drain_one(c);
   return fault || depth || frees || M32(N)!=1 || M32(T)!=B || M32(0x8000)!=0xabcdef;
 }
 if(n>=4) M32(T)=M32(H)=A;
 if(n==4) M32(sp+4)=0;
 if(n==6) {M32(T)=M32(A)=B; M32(B+4)=A; M32(N)=2;}
 if(n==7)change=3;
 if(n==8)change=2;
 if(n==9)M32(H)=M32(T)=0;
 if(n==9)f_7B5390(c);else f_A07580(c);
 if(fault || depth || c->r[4]!=sp+4 || c->r[5]!=0x110000 || M32(0x8000)!=0xabcdef)return 10;
 if(n==4)return frees || c->r[0]!=0x3000 || M32(N)!=1 || M32(H)!=A || M32(0x3030)!=0x401;
 if(n==5 || n==6)return frees!=1 || c->r[0]!=0x3000 || M32(0x3030)!=1 ||
    M32(H)!=(n==6?B:0) || M32(T)!=M32(H) || M32(N)!=(n==6) || (n==6 && M32(B+4));
 if(n==7 || n==8)return frees || c->r[0] || M32(N)!=1 || M32(H)!=A;
 return frees || c->r[0] || M32(N)!=(n==2 || n==9) || M32(T)!=(n==2?B:0);
}
'''
with tempfile.TemporaryDirectory(dir=root/'new-vegas-local/apk-build',ignore_cleanup_errors=True) as temp:
    p=Path(temp)
    (p/'test.c').write_text(code)
    subprocess.run([llvm/'clang.exe','--target=x86_64-pc-windows-msvc','-O2','-fno-strict-aliasing','-c','test.c','-o','test.obj'],cwd=p,check=True)
    subprocess.run([llvm/'ld.lld.exe','-flavor','link','/dll','/noentry','/nodefaultlib','/out:test.dll','test.obj'],cwd=p,check=True)
    lib=ct.CDLL(str(p/'test.dll'))
    for n in range(10):
        result=lib.check(n)
        assert not result,(n,result)
        print(n,'ok')
    import _ctypes
    _ctypes.FreeLibrary(lib._handle)

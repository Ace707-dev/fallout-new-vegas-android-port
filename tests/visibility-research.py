"""Host-only differential experiment. No modifications to the generated tree or phone."""
import argparse
import ctypes
from pathlib import Path
import subprocess

root=Path(__file__).resolve().parents[1]
ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('--tree',type=Path,default=root/'.work/alpha1')
ap.add_argument('--bin',type=Path,default=Path.home()/'AppData/Local/Android/Sdk/ndk/27.1.12297006/toolchains/llvm/prebuilt/windows-x86_64/bin')
args=ap.parse_args()
rt=args.tree/'Skyrim_Android/runtime'
out=args.tree/'visibility-host'
out.mkdir(exist_ok=True)
def part(s,first,last):
    i=s.index(first)
    return s[i:s.index(last,i)]
x=(rt/'x86.h').read_text(encoding='utf8')
pre=(rt/'lift_prelude.h').read_text(encoding='utf8')
code=['#include <stdint.h>\nint _fltused=0;',
      part(x,'typedef union','static inline double fround'),
      part(pre,'#define SPILL','static inline void rt_movsd'),
      part(pre,'#define TL8','#elif defined(__aarch64__)'),
      'static unsigned char mem[262144];uint8_t *MEM=mem;static unsigned visits,seen;']
for n,a in [(0,'416870'),(1,'439E90'),(1,'43D450'),(3,'4B6190'),(3,'4B6160'),(3,'4B6100'),(34,'A694E0'),(35,'A7FDD0')]:
    s=(args.tree/'gen'/f'exe_{n:02d}.c').read_text(encoding='utf8')
    body=part(s,'void f_'+a+'(CPU *c) {','\n}')+'\n}'
    if a=='A694E0':
        dispatch=next(l for l in body.splitlines() if 'rt_call_ic' in l)
        assert '0xA69561u' in dispatch
        body=body.replace(dispatch,'    visits++; seen=TL32(ebp+0x8Cu); TS32(ebp+0x8Cu,0); esp+=4;')

    code.append('__attribute__((noinline)) '+body)
code.append(Path(__file__).with_name('visibility-research.h').read_text(encoding='utf8'))
(out/'trial.c').write_text('\n'.join(code),encoding='utf8')
def run(*cmd):
    subprocess.run(cmd,check=True,cwd=out)
flags=['-ffreestanding','-ffp-contract=off','-O2','-fno-strict-aliasing','-fwrapv']
run(args.bin/'clang.exe','--target=x86_64-pc-windows-msvc',*flags,'-c','trial.c','-o','trial.obj')
run(args.bin/'ld.lld.exe','-flavor','link','/dll','/noentry','/nodefaultlib','trial.obj','/out:trial.dll')
lib=ctypes.CDLL(str((out/'trial.dll').resolve()))
for kind in (0,1,2):
    result=lib.trial(kind)
    if result:raise RuntimeError(f'case {result} differed on path {kind}')
    print(('NiBound::Update','DoCulling plane loop','Point3 add')[kind], '100000 matched')

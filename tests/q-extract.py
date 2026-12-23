from pathlib import Path
import sys
gen=Path(sys.argv[1])
def func(num,name):
    s=(gen/f'exe_{num:02d}.c').read_text()
    i=s.rindex('void f_'+name+'(CPU *c) {')
    return s[i:s.index('\n}',i)+2]
print('#include "x86.h"\n#include "lift_prelude.h"')
full='--full' in sys.argv
if full: print('static void s_original_sampler(CPU *);\n#define f_E890C0 s_original_sampler')
print(func(56,'E890C0'))
print(func(56,'E7DE90').replace('void f_E7DE90','static void q_original_texture'))
if full:
    print('#undef f_E890C0\n#include "s-check.h"')
    sys.exit()
print(func(4,'4E20C0'))
print('#include "q-check.h"')

"""Build a standalone ARM64 parity test with the actual lifted FNV routines."""
from pathlib import Path
import sys
gen=Path(sys.argv[1])
def func(n,name):
    s=(gen/f'exe_{n:02d}.c').read_text()
    i=s.rindex('void f_'+name+'(CPU *c) {')
    return s[i:s.index('\n}',i)+2]
print(r"""
#include "x86.h"
#include "lift_prelude.h"
#include <stdlib.h>
#include <assert.h>
#include <sys/mman.h>
#include "nv_light_radius.h"
uint8_t *MEM;
void f_ED27AC(CPU *c){abort();}
void f_ED2737(CPU *c){abort();}
""")
for n in ('ED2795','ED2808','EC605D','EC6040'): print(func(58,n))
for i,n in enumerate(('A72000','A75C70','A7D790','A94D50','A9B390')):print(func(34 if i<3 else 35,n))
print('void rt_call_ic(CPU *c,uint32_t t,const FnEntry **unused){ switch(t){')
for n in ('A72000','A75C70','A7D790','A94D50','A9B390'):
    print(f'case 0x{n}: f_{n}(c);break;')
print('default:abort();}}')
print(func(41,'B9DAE0').replace('void f_B9DAE0','void original_radius'))
print('#include "light-check.h"')

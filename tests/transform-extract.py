from pathlib import Path
def fn(a):
 for p in Path(sys.argv[1]).glob('exe_[0-9]*.c'):
  s=p.read_bytes().decode().replace("\r","")
  i=s.find('void f_'+a+'(CPU *c) {')
  if i>=0:return s[i:s.index('\n}',i)+2]
import sys
print("""
#include "x86.h"
#include "lift_prelude.h"
#include <stdlib.h>
#include <stdio.h>
#include <assert.h>
#include <sys/mman.h>
#include <time.h>
#include "nv_transform.h"
uint8_t *MEM;
int nv_t_enabled=1;
""")
for name in '6815C0 476A80 416870 43F8D0 4B4500 4A3760 439E90 62C250'.split():
    print(fn(name).replace('void f_62C250','static void nv_t_original'))
print('#include "transform-test.h"')

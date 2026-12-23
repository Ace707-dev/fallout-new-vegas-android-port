"""Emit only the lifted routines needed by the isolated no-skin test."""
from pathlib import Path
import re, sys
gen=Path(sys.argv[1])
names="401050 416870 4768C0 476930 476980 4769C0 4A0BD0 4A3760 4B4500 4B4880 6815C0 C4C2D0".split()
print('#include "funcs_exe.h"\n#include "rt.h"\n#include "lift_prelude.h"')
for i in (0,1,2,3,4,13,44):
    src=(gen/f"exe_{i:02}.c").read_text()
    for name in names.copy():
        match=re.search(r"^void f_"+name+r"\(CPU \*c\) \{.*?^\}",src,re.M|re.S)
        if match:
            print('__attribute__((noinline)) '+match[0])
            names.remove(name)
assert not names,names

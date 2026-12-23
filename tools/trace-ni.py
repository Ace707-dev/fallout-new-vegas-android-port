"""Opt-in after guard-runtime.py and optimize-hot.py. Use --remove before regeneration."""
import argparse
from pathlib import Path
import re

def apply(folder, remove):
    header = Path(__file__).with_name("nv_ni_trace.h").read_bytes()
    edits = {}
    for unit in ('00','13','32'):
        path = folder / f'exe_{unit}.c'
        original = path.read_bytes()
        newline = b'\r\n' if b'\r\n' in original else b'\n'
        src = original.replace(newline,b'\n').decode()
        src = re.sub(r'(?ms)^/\* NI_BEGIN \*/\n.*?^/\* NI_END \*/\n', '', src)
        if 'NI_BEGIN' in src or 'NI_END' in src:
            raise ValueError(f'incomplete instrumentation in {path}')
        def insert(name, needle, lines, before=False):
            nonlocal src
            i=src.index('void f_'+name+'(CPU *c) {') if name else 0
            j=src.index('\n}',i) if name else len(src)
            if src.count(needle,i,j)!=1:
                raise ValueError(f'{path}: unexpected {name} anchor {needle}')
            k=src.index(needle,i,j)
            k=src.rindex('\n',0,k)+1 if before else src.index('\n',k)+1
            src=src[:k]+'/* NI_BEGIN */\n'+lines+'\n/* NI_END */\n'+src[k:]
        if not remove:
            insert('', '#include "lift_prelude.h"', ('#define NV_NI_IMPLEMENTATION\n' if unit=='00' else '')+'#include "nv_ni_trace.h"')
            if unit=='00':
                insert('401970','0x401983u; SPILL();', '''    if (!eax || eax == UINT32_MAX)
        nv_ni_dec(M32(ebp-4u),eax,M32(ebp+4u));''')
                insert('40F6E0','0x40F6F3u; SPILL();',
                       '    if (eax == 1u) nv_ni_first(M32(ebp-4u),M32(ebp+4u));')
            if unit=='13':
                insert('66B0D0','L_66B0E1:', '''    ;
    uint32_t ni_previous = ecx;''')
                insert('66B0D0','0x66B0F3u; SPILL();', '''    uint32_t ni_target = M32(ebp+8u);
    uint32_t ni_start = ni_target ? nv_ni_tls.serial : 0;
    uint32_t ni_released = ecx;''', True)
                insert('66B0D0','0x66B0F3u; SPILL();', '''    if (ni_target && ni_start != nv_ni_tls.serial)
        nv_ni_cascade(ni_start,M32(ebp-4u),ni_released,ni_target,M32(ebp+4u));''')
                insert('66B0D0','TS32((uint32_t)(ecx), (uint32_t)(edx));',
                       '    nv_ni_write(ecx,ni_previous,edx,M32(ebp+4u));')
            if unit=='32':
                insert('', 'static void nv_tile_observe(', '    nv_ni_watch(owner,model,site);')
                insert('A08A20','0xA08ABBu; SPILL();',
                       '    if (eax == 1u) nv_ni_first(M32(ebp-16u),0xA08ABBu);')
                insert('A08A20','0xA08AF9u; SPILL();', '''    if (!eax || eax == UINT32_MAX)
        nv_ni_dec(M32(ebp-16u),eax,0xA08AF9u);''')
        data=src.encode().replace(b'\n',newline)
        if data!=original:
            edits[path]=data
    if not remove:
        dst=folder/'nv_ni_trace.h'
        if not dst.exists() or dst.read_bytes()!=header:
            edits[dst]=header
    for path,data in edits.items():
        tmp=path.with_suffix(path.suffix+'.ni.tmp')
        tmp.write_bytes(data)
        tmp.replace(path)
    print('Changed files:', len(edits))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--remove',action='store_true')
    args=parser.parse_args()
    apply(args.folder,args.remove)

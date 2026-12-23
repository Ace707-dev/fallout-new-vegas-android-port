"""Patch the CPU28 non-PGO lift after its stability passes."""
from pathlib import Path
here=Path(__file__).resolve().parent
def once(s,a,b):
    if s.count(a)!=1:raise ValueError((a,s.count(a)))
    return s.replace(a,b)
def read(name):return (here/name).read_text(encoding='utf8')
def patch(tree):
    rt=tree/'Skyrim_Android/runtime'
    (rt/'nv29.h').write_bytes(read('nv29.h').encode())
    for n,items in [(0,[('416870',0,1,'nv29_vec(c,&t,0,')]),(1,[('439EF0',1,1,'nv29_vec(c,&t,1,')]),
                    (35,[('A7F3F0',2,2,'nv29_merge(c,&t,'),('AA6DB0',3,3,'nv29_pool(c,&t,')]),(34,[])]:
        p=tree/'gen'/f'exe_{n:02}.c'
        s=p.read_text(encoding='utf8')
        marker='void f_'+(items[0][0] if items else 'A5DBE0')+'(CPU *c) {'
        s=once(s,marker,'#include "nv29.h"\n'+(read('nv29_math.h')+'\n' if n==35 else '')+marker)
        for addr,i,level,call in items:
            head=f'void f_{addr}(CPU *c) {{'
            start=s.index(head)+len(head)
            stop=s.index('    uint32_t eax = c->r[0]',start)
            assert stop-start<1000
            # Keep the lightweight profiler at the public entry.
            name='original29_'+addr
            s=s[:start-len(head)]+f'static void {name}(CPU*);\n'+s[start-len(head):stop]+f'''
    NV29_BEGIN({i},{level});
    if(!t.active || !{call}{name})){name}(c);
}}
static void {name}(CPU *c) {{
'''+s[stop:]
        if n==34:
            s=once(s,'L_A5DBE0:','    NV29_BEGIN(4,4);\nL_A5DBE0:')
            s=once(s,'L_A5DC10:',read('nv29_visible.h')+'\nL_A5DC10:')
        p.write_bytes(s.encode())
    p=rt/'kernel32.c'
    s=p.read_text(encoding='utf8')
    key='static void nv_w_init(int active){'
    s=once(s,key,read('nv29_report.h')+'\n'+key+'\n    nv29_init(active);')
    key='        nv_w_report(dir,session,window);'
    s=once(s,key,key+'\n        nv29_report(dir,session,window);')
    p.write_bytes(s.encode())

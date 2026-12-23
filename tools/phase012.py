"""Hot path guards and measurement hooks. Applied only in CPU26+."""
from pathlib import Path
HERE=Path(__file__).resolve().parent

def once(s,a,b):
    if s.count(a)!=1:raise ValueError((a,s.count(a)))
    return s.replace(a,b)
def read(p):return p.read_text(encoding='utf8')
def save(p,s):p.write_bytes(s.encode('utf8'))

def guards(gen):
    header=read(HERE/'nv_paths.h')+'\nextern void nv_mark(unsigned);\n'
    for n in (0,7,15,27,39):
        p=gen/f'exe_{n:02}.c'
        s=read(p)
        # Insert after the includes (funcs_exe.h provides CPU).
        a='#include "lift_prelude.h"'
        s=once(s,a,a+'\n'+header)
        if n==15:
            a='    esp -= 4; M32(esp) = 0x6D5533u; SPILL(); f_559450(c); RELOAD();'
            s=once(s,a,'''    if(!nv_span32(ecx,3)){
        nv_event(0,ecx,M32(ebp-0x220c));goto L_6D54F8;
    }
'''+a+'''
    if(!nv_span32(eax,0x107)){
        nv_event(1,eax,M32(ebp-0x220c));goto L_6D54F8;
    }''')
            for label in ('6D5490','6D91D0','6E9FC0','6DCD70'):
                a='L_'+label+':\n'
                s=once(s,a,a+'    nv_mark(0x'+label+');\n')
            for pc in ('6D920F','6D92BB'):
                a='0x'+pc+'u; SPILL(); f_'+('5F36F0' if pc=='6D920F' else '459470')+'(c); RELOAD();'
                s=once(s,a,a+'\n    nv_event(5,eax,0x'+pc+');')
            a='L_6E9FC0:\n'
            s=once(s,a,a+'    nv_event(6,ecx,M32(esp));\n')
            # An invalid mesh pointer must not reach the smart-pointer cleanup later.
        if n==0:
            a='L_42FDA0:\n'
            s=once(s,a,a+'''    if(nv_span32(ecx,3)){
        unsigned mesh=TL32(ecx);
        if(mesh && !nv_span32(mesh,0x23)){
            nv_event(2,mesh,M32(esp));
            esp+=4;SPILL();return;
        }
    }
''')
        if n==27:
            # Both actors must be valid before constructing either local PathingLocation.
            a='L_912883:\n'
            s=once(s,a,a+'''    nv_mark(0x912883);
    if(!nv_actor_ok(M32(ebp+8)) || !nv_actor_ok(M32(ebp-20))){
        nv_event(3,M32(ebp+8),M32(ebp-20));
        goto L_912940;
    }
''')
        if n==7:
            i=s.index('L_575D91:');j=s.index('L_575DA4:',i)
            b=s[i:j]
            a='    eax = (uint32_t)(TL32((uint32_t)(edx)));'
            b=once(b,a,'''    if(!nv_span32(edx,3)){
        nv_event(4,ecx,edx);goto L_575DB5;
    }
'''+a+'''
    if(!rt_is_callable(eax)){
        nv_event(4,ecx,eax);goto L_575DB5;
    }''')
            s=s[:i]+b+s[j:]
        if n==39:
            for label in ('B5DAC0','B5FD60'):
                a='L_'+label+':\n'
                s=once(s,a,a+'    nv_mark(0x'+label+');nv_event(7,ecx,0x'+label+');\n')
        save(p,s)

def patch(tree):
    gen=tree/'gen'
    rt=tree/'Skyrim_Android/runtime'
    guards(gen)
    p=rt/'main.c'
    s=read(p)
    # main.c also has a glibc handler. Only the Android handler includes the thread.
    marker='    fprintf(stderr, "CRASH: signal %d code %d at address %p (thread %d)'
    if s.count(marker)!=1:raise ValueError("Android crash handler changed")
    i=s.index('\n',s.index(marker))
    save(p,s[:i]+'\n    extern void nv_dump26(FILE*);nv_dump26(stderr);'+s[i:])
    p=rt/'kernel32.c'
    s=read(p)
    a='static void nv_w_init(int active){'
    s=once(s,a,read(HERE/'nv_diag26.h')+'\n'+read(HERE/'nv_sweep.h')+'\n'+a)
    s=once(s,'    nv_w_selected=active;', '''    sweep=active && value && !strcmp(value,"255");
    if(sweep)flags=0;
    nv_w_selected=active;''')
    s=once(s,"    if(mode=='W')nv_w_report(dir,session,window);",'')
    a='    unsigned v[23];nv_u_take(v);'
    s=once(s,a,a+'''
    nv_snapshot(session,window,NV_LOAD(nv_w_flags),v[19]);
    if(mode=='W'){
        unsigned failed=NV_LOAD(w_totals[3])|v[22];
        nv_w_report(dir,session,window);
        nv_next(dir,session,window,v[19],failed);
    }''')
    s=once(s,'unsigned fnv_fp_enter(unsigned id,unsigned epoch) {','unsigned fnv_fp_enter(unsigned id,unsigned epoch) {\n    nv_mark(fp_addr[id]);')
    save(p,s)

"""Patch the lifted paths from McCarran only after applying the CPU27 passes."""
from pathlib import Path
here=Path(__file__).resolve().parent

def once(text,old,new):
    if text.count(old)!=1:raise ValueError((old,text.count(old)))
    return text.replace(old,new)

def inject(s,n):
    s=once(s,'#include "lift_prelude.h"','#include "lift_prelude.h"\n'+(here/'nv_guard28.h').read_text(encoding='utf8'))
    if n==14:
        # f_87D480 saves EBP before calling RemoveAll. Limit checks to BSPortalGraph.
        call='    esp -= 4; M32(esp) = 0x6C6226u; SPILL(); f_822820(c); RELOAD();'
        s=once(s,call,'''    {
    NVArray28 saved28=nv_array28;
    if(M32(ebp+4)==0x87D49Au && M32(M32(ebp)+4)==0xC5ACABu){
        nv_array28=(NVArray28){ecx,M32(esp),M32(esp+4),TL32(ecx+12)};
        if(!nv_valid_array28(nv_array28)){
            nv_reject28(0,ecx,nv_array28.base,0x6C6226);
            nv_array28=saved28;
            esp+=8; /* discard arguments; never free an untrusted array */
            goto L_6C6254;
        }
    }else nv_array28=(NVArray28){0};
'''+call+'''
    nv_array28=saved28;
    }''')
    if n==1:
        # Check the exact snapshot used for DecRefCount, after the second load.
        a=s.index('L_45CECF:')
        b=s.index('L_45CED9:',a)
        marker='    esp -= 4; M32(esp) = 0x45CED9u;'
        s=s[:a]+once(s[a:b],marker,'''    if(M32(ebp+4)==0x8228FFu && nv_array28.owner &&
       eax>=nv_array28.base && (eax-nv_array28.base)/4u<nv_array28.size &&
       !nv_data28(ecx,7)){
        nv_reject28(1,eax,ecx,0x45CED9);
        goto L_45CED9;
    }
'''+marker)+s[b:]
    if n==34:
        a=s.index('L_A59C60:')
        b=s.index('L_A59C89:',a)
        body=s[a:b]
        for obj,off,k in [('esi','A4',2),('ecx','FC',3)]:
            get='    eax = (uint32_t)(TL32((uint32_t)('+obj+')));'
            target='    edx = (uint32_t)(TL32((uint32_t)(eax + 0x'+off+'u)));'
            guard='M32(esp+4)==0x713EA2u'
            def check(expr,value):
                return f'    if({guard} && !{expr}){{nv_reject28({k},{obj},{value},0x{off});goto L_A59C89;}}'
            body=once(body,get,check('nv_data28('+obj+',0x1Bu)',obj)+'\n'+get)
            body=once(body,target,check('nv_data28(eax,0x'+off+'u+3u)','eax')+'\n'+target+'\n'+check('rt_is_callable(edx)','edx'))
        s=s[:a]+body+s[b:]
    return s

def patch(tree):
    for n in (1,14,34):
        p=tree/'gen'/f'exe_{n:02}.c'
        p.write_bytes(inject(p.read_text(encoding='utf8'),n).encode())
    p=tree/'Skyrim_Android/runtime/main.c'
    s=p.read_text(encoding='utf8')
    header=(here/'nv_guard28.h').read_text(encoding='utf8')
    impl=r'''
_Thread_local NVArray28 nv_array28;
static unsigned nv_counts28[4];
static void nv_dump28(FILE *f){
    fprintf(f,"FNV28 counters array=%u ref=%u tile=%u parent=%u\n",
        __atomic_load_n(nv_counts28,__ATOMIC_RELAXED),__atomic_load_n(nv_counts28+1,__ATOMIC_RELAXED),
        __atomic_load_n(nv_counts28+2,__ATOMIC_RELAXED),__atomic_load_n(nv_counts28+3,__ATOMIC_RELAXED));
}
void nv_reject28(unsigned kind,unsigned slot,unsigned value,unsigned detail){
    unsigned n=__atomic_add_fetch(nv_counts28+kind,1,__ATOMIC_RELAXED);
    if(n>8 && (n&(n-1)))return;
    NVArray28 a=nv_array28;
    fprintf(stderr,"FNV28 reject kind=%u slot=%08x value=%08x detail=%08x array=%08x base=%08x index=%d size=%u cap=%u count=%u\n",
        kind,slot,value,detail,a.owner,a.base,kind==1?(int)((slot-a.base)/4):-1,a.size,a.cap,n);
}
'''
    s=once(s,'uint8_t *MEM;',header+impl+'\nuint8_t *MEM;')
    s=once(s,'nv_dump26(stderr);','nv_dump26(stderr);nv_dump28(stderr);')
    s=once(s,'nv_open_log(logp);','nv_open_log(logp);fprintf(stderr,"FNV28 variant=%s\\n",getenv("FNV_VARIANT28")?getenv("FNV_VARIANT28"):"unknown");')
    p.write_bytes(s.encode())

"""Add U after T. Keep the T/U diagnostics identical except the optimized call."""
from pathlib import Path
HERE=Path(__file__).resolve().parent


def once(s,anchor,replacement):
    if s.count(anchor)!=1:
        raise ValueError(f'Expected one match for {anchor!r}, got {s.count(anchor)}')
    return s.replace(anchor,replacement)


def patch_culling(gen):
    p=gen/'exe_03.c'
    s=p.read_text(encoding='utf8')
    header=(HERE/'nv_cull.h').read_text(encoding='utf8')+'\n'+(HERE/'nv_v_loop.h').read_text(encoding='utf8')
    s=once(s,'void f_4B6100(CPU *c) {',header+'\nstatic void nv_u_original(CPU *c) {')
    p.write_bytes(s.encode())
    p=gen/'exe_34.c'
    s=p.read_text(encoding='utf8')
    s=once(s,'L_A69512:\n','''    int v_active=__atomic_load_n(&nv_u_mode,__ATOMIC_ACQUIRE)==3;
    if(v_active){
        SPILL();
        int done=nv_v_loop(c);
        RELOAD();
        if(done)goto L_A6954A;
    }
L_A69512:
''')
    s=once(s,'L_A6954A:\n','L_A6954A:\n    if(v_active){SPILL();nv_v_verify(c);}\n')
    s=once(s,'L_A694E0:\n','L_A694E0:\n    nv_u_node(0);\n')
    s=once(s,'L_A6954A:\n','L_A6954A:\n    if(edi!=6)nv_u_node(1);\n')
    s=once(s,'L_A69552:\n','L_A69552:\n    nv_u_node((TL32(ebp+0x8Cu)&63)?3:2);\n')
    s=once(s,'L_A694FB:\n','L_A694FB:\n    nv_u_node(7);\n')
    s=once(s,'void f_A694E0(CPU *c) {','extern int nv_u_mode; extern int nv_v_loop(CPU*); extern void nv_v_verify(CPU*);\nvoid f_A694E0(CPU *c) {')
    p.write_bytes(('extern void nv_u_node(unsigned);\n'+s).encode())


def patch(gen,rt):
    patch_culling(gen)
    p=gen/'exe_44.c'
    s=p.read_text(encoding='utf8')
    s=once(s,'L_C491A0:\n','L_C491A0:\n    nv_u_node(4);\n')
    s=once(s,'L_C4938B:\n','L_C4938B:\n    nv_u_node((eax&255)?5:6);\n')
    p.write_bytes(('extern void nv_u_node(unsigned);\n'+s).encode())
    p=gen/'exe_25.c'
    s=p.read_text(encoding='utf8')
    for kind,addr in enumerate(('8C7990','8C7490','8C80D0'),1):
        sig=f'void f_{addr}(CPU *c) {{'
        wrapper=f"""static void u_wait_{addr}(CPU *);
{sig}
    unsigned prev=0;
    unsigned long long t=nv_u_begin({kind},M32(c->r[4]),&prev);
    u_wait_{addr}(c);
    if(t)nv_u_end(t,prev);
}}
static void u_wait_{addr}(CPU *c) {{"""
        s=once(s,sig,wrapper)
    p.write_bytes(('extern unsigned long long nv_u_begin(unsigned,unsigned,unsigned*);\n'
                   'extern void nv_u_end(unsigned long long,unsigned);\n'+s).encode())
    p=rt/'kernel32.c'
    s=p.read_text(encoding='utf8')
    s=once(s,'#define ERROR_FILE_NOT_FOUND 2',(HERE/'nv_u_track.h').read_text(encoding='utf8')+'\n#define ERROR_FILE_NOT_FOUND 2')
    s=once(s,'        int timed_out = 0;\n','        uint64_t u_before=u_main?u_now():0;\n        int timed_out = 0;\n')
    s=once(s,'        if (me->prev) me->prev->next', '        if(u_before)u_woke(u_before);\n        if (me->prev) me->prev->next')
    s=once(s,'int t=q_mode && !strcmp(q_mode,"T");','''int v=q_mode && !strcmp(q_mode,"V");
    int u=v || (q_mode && !strcmp(q_mode,"U"));
    int t=u || (q_mode && !strcmp(q_mode,"T"));
    u_main=t;
    __atomic_store_n(&nv_u_mode,v?3:u?2:t,__ATOMIC_RELEASE);''')
    s=once(s,'!strcmp(mode,"T")','!strcmp(mode,"T") || !strcmp(mode,"U") || !strcmp(mode,"V")')
    s=once(s,"?'T':'P'+","?(__atomic_load_n(&nv_u_mode,__ATOMIC_RELAXED)==3?'V':__atomic_load_n(&nv_u_mode,__ATOMIC_RELAXED)==2?'U':'T'):'P'+")
    s=once(s,'void nv_q_dispatch(unsigned target) {','''void nv_q_dispatch(unsigned target) {
    if(__atomic_load_n(&nv_u_mode,__ATOMIC_ACQUIRE))
        LOG("FNV-U worker tid=%d target=%08x",gettid(),target);''')
    s=once(s,'        struct dirent *de;\n        while ((de=readdir(dir))) {','''        static struct {int tid;unsigned long long birth;char mask[9];} seen[256];
        struct dirent *de;
        while ((de=readdir(dir))) {''')
    s=once(s,'            long long run=-1,wait=-1,groups[3]',r'''            if(__atomic_load_n(&nv_u_mode,__ATOMIC_ACQUIRE) && *mask && *mask!='?'){
                unsigned slot=(unsigned)tid%256;
                for(unsigned n=0;n<256;n++,slot=(slot+1)%256){
                    if(seen[slot].tid && seen[slot].tid!=tid)continue;
                    if(seen[slot].birth==birth && strcmp(seen[slot].mask,mask))
                        LOG("FNV-U affinity session=%lld window=%u tid=%d before=%s after=%s",
                            nv_p_session,nv_p_window,tid,seen[slot].mask,mask);
                    seen[slot].tid=tid;seen[slot].birth=birth;
                    snprintf(seen[slot].mask,9,"%.8s",mask);break;
                }
            }
            long long run=-1,wait=-1,groups[3]''')
    p.write_bytes(s.encode())
    p=rt/'nv_experiment.h'
    s=p.read_text(encoding='utf8')
    s=once(s,"*p<='T'","*p<='V'")
    s=once(s,"if(mode()=='T'){","if(mode()=='T'||mode()=='U'||mode()=='V'){")
    s=once(s,'        fnv_fp_present(g_game_dir,w.session,w.window,w.n,mode(),now,w.cpu,0);',
        '        nv_u_window(g_game_dir,w.session,0,mode());\n        fnv_fp_present(g_game_dir,w.session,w.window,w.n,mode(),now,w.cpu,0);')
    s=once(s,'    if(w.n!=300){','    if(w.n%30==0)nv_u_tick();\n    if(w.n!=300){')
    s=once(s,'    ++w.window;', '    ++w.window;\n    nv_u_window(g_game_dir,w.session,w.window,mode());')
    p.write_bytes(('extern "C" void nv_u_tick(void);\nextern "C" void nv_u_window(const char*,long long,unsigned,int);\n'+s).encode())

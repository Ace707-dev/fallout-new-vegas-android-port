"""Build a separate profiling runtime from the prepared experimental tree."""
import argparse
import hashlib
import json
import runpy
import shutil
import sqlite3
import subprocess
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
cache=runpy.run_path(str(HERE/'profile-work.py'))
DECL="""
extern unsigned fnv_fp_epoch;
extern unsigned fnv_fp_enter(unsigned,unsigned);
extern void fnv_fp_leave(unsigned);
static inline void fp_finish(unsigned *t){if(*t)fnv_fp_leave(*t);}
"""
PRESENT='extern "C" void fnv_fp_present(const char*,long long,unsigned,unsigned,int,unsigned long long,unsigned long long,unsigned long long);\n'


def select(db,limit,extra):
    rows=db.execute("""SELECT addr FROM samples JOIN profiles USING(id)
        WHERE scope='main' GROUP BY addr ORDER BY count(distinct id) DESC,max(pct) DESC,addr LIMIT ?""",(limit,))
    addresses={a for a, in rows}
    addresses.update([0xA7F3F0,0xA7FDD0,0x4B4500,0xB9DAE0,0xB5DAC0,0xB5FD60,
                      0xE7DE90,0xE890C0,0xB70820,0xB98E80,0xB994F0,0xB7C750])
    addresses.update(extra)
    if len(addresses)>96:raise ValueError('Maximum 96 targets')
    return [db.execute('SELECT addr,gen_file,name FROM functions WHERE addr=?',(a,)).fetchone()
            for a in sorted(addresses)]


def transform(gen,rt):
    once=cache['once']
    source=gen/'exe_11.c'
    s=source.read_text(encoding='utf8')
    signature='void f_62C250(CPU *c) {'
    header=(HERE/'nv_transform.h').read_text(encoding='utf8')
    source.write_bytes(once(s,signature,header+'\nstatic void nv_t_original(CPU *c) {').encode())
    kernel=rt/'kernel32.c'
    s=kernel.read_text(encoding='utf8')
    s=once(s,'int nv_q_enabled;', 'int nv_t_enabled;\nint nv_q_enabled;')
    s=once(s,'int selected=!q_mode?', 'int t=q_mode && !strcmp(q_mode,"T");\n    __atomic_store_n(&nv_t_enabled,t,__ATOMIC_RELEASE);\n    int selected=t?3:!q_mode?')
    s=once(s,'!strcmp(mode,"S")','!strcmp(mode,"S") || !strcmp(mode,"T")')
    s=once(s,"'P'+__atomic_load_n(&nv_q_enabled,__ATOMIC_RELAXED)",
           "__atomic_load_n(&nv_t_enabled,__ATOMIC_ACQUIRE)?'T':'P'+__atomic_load_n(&nv_q_enabled,__ATOMIC_RELAXED)")
    kernel.write_bytes(s.encode())
    h=rt/'nv_experiment.h'
    s=once(h.read_text(encoding='utf8'),"*p<='S'","*p<='T'")
    s=once(s,'    fputs(line,stderr);',"""    if(mode()=='T'){
        unsigned v[4];nv_t_take(v);
        size_t n=strlen(line);
        if(n && line[n-1]=='\\n')snprintf(line+n-1,sizeof line-n+1,
          " t_native=%u t_checks=%u t_fallback=%u t_disabled=%u\\n",v[0],v[1],v[2],v[3]);
    }
    fputs(line,stderr);""")
    h.write_bytes(('extern "C" void nv_t_take(unsigned*);\n'+s).encode())


def instrument(gen,rt,targets,phase3=False):
    for filename in sorted({f for a,f,name in targets}):
        p=gen/filename
        src=p.read_text(encoding='utf8')
        for i,(addr,f,name) in enumerate(targets):
            if f!=filename:continue
            sig=f'void f_{addr:X}(CPU *c) {{'
            # The public entry comes before the renamed fallback in experimental wrappers.
            pos=src.index(sig)+len(sig)
            while src.startswith("\n#pragma clang fp",pos):
                pos=src.index("\n",pos+1)
            code=f"""
    unsigned fp_epoch_=__atomic_load_n(&fnv_fp_epoch,__ATOMIC_RELAXED);
    unsigned fp_token_ __attribute__((cleanup(fp_finish)))=fp_epoch_?fnv_fp_enter({i},fp_epoch_):0;
"""
            src=src[:pos]+code+src[pos:]
        p.write_bytes((DECL+src).encode())
    table=','.join(hex(a) for a,_,_ in targets)
    with (rt/'kernel32.c').open('ab') as f:
        f.write(('\nstatic const unsigned fp_addr[]={'+table+'};\n').encode())
        if phase3:f.write(b'#define NV_FP_LIGHT\n')
        f.write((HERE/'nv_phase2.h').read_bytes())
    h=rt/'nv_experiment.h'
    s=h.read_text(encoding='utf8')
    once=cache['once']
    call='fnv_fp_present(g_game_dir,w.session,w.window,w.n,mode(),now,'
    s=once(s,'        (void)mode();','        '+call+'w.cpu,0);')
    s=once(s,'    if(w.n!=300)return;', '    if(w.n!=300){'+call+'0,0);return;}')
    s=once(s,'    ++w.window;', '    ++w.window;\n    '+call+'cpu,w.intervals[284]);')
    h.write_bytes((PRESENT+s).encode())


def build(tree,db,targets,ninja,jobs,phase3=False,phase4=False,phase5=False):
    gen=tree/'gen'
    rt=tree/'Skyrim_Android/runtime'
    dest=tree/('phase5-build' if phase5 else 'phase4-build' if phase4 else 'phase3-build' if phase3 else 'phase2-build')
    dest.mkdir(exist_ok=True)
    digest=hashlib.sha256((gen/'exe_table.c').read_bytes())
    for p in sorted(gen.glob('exe_[0-9]*.c')):
        digest.update(p.read_bytes())
    if digest.hexdigest()!=db.execute("SELECT value FROM metadata WHERE key='generated_sha256'").fetchone()[0]:
        raise ValueError('Regenerate phase 1 before instrumenting this build')
    paths={gen/f for _,f,_ in targets}
    paths.update(gen/f'exe_{i}.c' for i in (11,15,34,35,39,40,41,56))
    if phase4:paths.update(gen/f'exe_{i:02d}.c' for i in (3,25,34,44))
    paths.update(rt/f for f in ['kernel32.c','d3d9_bridge.cpp','d3d9_bridge_gen.cpp'])
    paths.update(rt/p.name for p in HERE.glob('nv_*.h'))
    if phase5:
        w=runpy.run_path(str(HERE/"phase5.py"))
        paths.update(w["paths"](tree))
    originals={p:p.read_bytes() if p.exists() else None for p in paths}
    if any(b'WP_BEGIN' in data for data in originals.values() if data):
        raise RuntimeError('Start with a restored runtime')
    command=[str(ninja),'-C',str(tree/'build'),'-j',str(jobs),'game/libmain.so']
    try:
        cache['apply'](gen,rt,False,True)
        if phase3:transform(gen,rt)
        instrument(gen,rt,targets,phase3)
        if phase4:runpy.run_path(str(HERE/'phase4-hooks.py'))['patch'](gen,rt)
        if phase5:w["patch"](tree)
        subprocess.run(command,check=True)
        for file in ['game/libmain.so','dxvk/libdxvk_d3d9.so','SDL2/libSDL2.so']:
            (dest/file).parent.mkdir(exist_ok=True)
            shutil.copy2(tree/'build'/file,dest/file)
        (dest/'targets.json').write_text(json.dumps(targets,indent=2),encoding='utf8')
    finally:
        for p,data in originals.items():
            if data is None:p.unlink(missing_ok=True)
            elif p.read_bytes()!=data:p.write_bytes(data)
        subprocess.run(command,check=True)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--tree',type=Path,default=ROOT/'.work/alpha1')
    ap.add_argument('--db',type=Path,default=ROOT.parent/'new-vegas-local/function-map/functions.sqlite')
    ap.add_argument('--limit',type=int,default=24)
    ap.add_argument('--add',type=lambda v:int(v,16),nargs='*',default=[])
    ap.add_argument('--jobs',type=int,default=5)
    ap.add_argument('--ninja',default=Path.home()/'AppData/Local/Android/Sdk/cmake/3.22.1/bin/ninja.exe')
    ap.add_argument('--phase3',action='store_true')
    ap.add_argument('--phase4',action='store_true')
    ap.add_argument('--phase5',action='store_true')
    args=ap.parse_args()
    if args.phase5:args.phase4=True
    if args.phase4:args.phase3=True
    if args.phase3:args.add.append(0x62C250)
    db=sqlite3.connect(args.db.resolve().as_uri()+'?mode=ro',uri=True)
    targets=select(db,args.limit,args.add)
    if None in targets:ap.error('Unknown target')
    print(len(targets),'targets',flush=True)
    build(args.tree,db,targets,args.ninja,args.jobs,args.phase3,args.phase4,args.phase5)

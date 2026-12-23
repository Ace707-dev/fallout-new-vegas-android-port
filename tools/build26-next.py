"""Build a separate recompilation pilot, profile collector or PGO consumer."""
import argparse,hashlib,json,re,runpy,shutil,sqlite3,subprocess
from pathlib import Path
from collections import Counter
here=Path(__file__).resolve().parent
base=runpy.run_path(str(here/'build-phase2.py'))
w=runpy.run_path(str(here/'phase5.py'))
opt=runpy.run_path(str(here/'recompiler26.py'))

def compile_rules(ninja,units,train,profile):
    # Keep the original Ninja graph untouched. Limit PGO to selected objects.
    blocks=ninja.split('\nbuild ')
    found=set()
    for i,b in enumerate(blocks):
        m=re.search(r'/exe_(\d+)\.c\.o: C_COMPILER__lbgen',b.splitlines()[0]) if b else None
        if m and int(m[1]) in units:
            found.add(int(m[1]))
            flags='-fprofile-instr-generate -fprofile-update=atomic' if train else '-fprofile-instr-use="'+profile.as_posix()+'"'
            blocks[i]=b.replace('  FLAGS = ','  FLAGS = '+flags+' ',1)
        if train and b.startswith('game/libmain.so:'):
            blocks[i]=b.replace('  LINK_FLAGS = ','  LINK_FLAGS = -fprofile-instr-generate ',1)
    if found!=set(units):raise RuntimeError('Unexpected ninja graph')
    return '\nbuild '.join(blocks)

def apply_next(tree,units,train,out):
    gen=tree/'gen'
    rt=tree/'Skyrim_Android/runtime'
    safe=opt['contracts'](sorted(gen.glob('exe_[0-9]*.c')))
    totals=Counter()
    for n in units:
        p=gen/f'exe_{n:02}.c'
        s=p.read_text(encoding='utf8')
        if n not in w['UNITS']:
            s=w['generated'](s,n)
        # Register handoff and pair folding retain an unmodified control arm.
        def call(m):
            t=m[1]
            if t not in safe:return m[0]
            totals['direct']+=1
            totals['register_transfers']+=2*(8-len(safe[t]))
            return 'if(W_ON(2)){'+opt['compact'](t,safe[t])+'}else{'+m[0]+'}'
        def dot(m):
            code=opt['pair'](m)
            if code==m[0]:return code
            totals['x87']+=1
            return '    if(W_ON(16)){\n'+code+'\n    }else{\n'+m[0]+'\n    }'
        s=opt['CALL'].sub(call,s)
        s=opt['PAIR'].sub(dot,s)
        totals['virtual']+=s.count('static WCache w_site;')
        # Promote a repeated secondary target without caching mutable guest data.
        s=w['once'](s,'nv_w_count(5);e->fn(c);return;',"""nv_w_count(5);
            static _Thread_local const FnEntry *last;
            static _Thread_local WCache *last_site;
            if(last==e && last_site==site){
                const FnEntry *old=__atomic_exchange_n(site->slots,e,__ATOMIC_RELAXED);
                if(old && old!=e)__atomic_store_n(site->slots+i,old,__ATOMIC_RELAXED);
                last_site=0;
            }else{last=e;last_site=site;}
            e->fn(c);return;""")
        p.write_bytes(s.encode())
    if train:
        p=rt/'kernel32.c'
        s=p.read_text(encoding='utf8')
        s=w['once'](s,'static void nv_w_report(', '#include <unistd.h>\n'+w['header']('nv_pgo.h')+'static void nv_w_report(')
        s=w['once'](s,'        nv_w_report(dir,session,window);','        nv_w_report(dir,session,window);\n        nv_profile_checkpoint(session,window);')
        p.write_bytes(s.encode())
    print('CPU27',totals,flush=True)
    (out/'sites.json').write_text(json.dumps(dict(units=units,sites=totals),indent=2))

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--tree',type=Path,default=here.parent/'.work/alpha1')
    ap.add_argument('--db',type=Path,default=here.parents[1]/'new-vegas-local/function-map/functions.sqlite')
    ap.add_argument('--all',action='store_true')
    ap.add_argument('--jobs',type=int,default=5)
    ap.add_argument('--ninja',default=Path.home()/'AppData/Local/Android/Sdk/cmake/3.22.1/bin/ninja.exe')
    pg=ap.add_mutually_exclusive_group()
    pg.add_argument('--train',action='store_true')
    pg.add_argument('--profile',type=Path)
    ap.add_argument('--cpu28',action='store_true',help='Build both guarded control and PGO libraries')
    ap.add_argument('--cpu29',action='store_true')
    args=ap.parse_args()
    if args.cpu29 and (args.cpu28 or args.train or args.profile or args.all):ap.error('CPU29 uses the non-PGO CPU28 control')
    if args.cpu28 and (not args.profile or args.all):ap.error('CPU28 requires --profile and the same 13 training units')
    tree=args.tree.resolve()
    gen=tree/'gen'
    rt=tree/'Skyrim_Android/runtime'
    units=list(range(64)) if args.all else sorted(set(w['UNITS'])|{0,7,14,15,27,32})
    if args.profile:
        args.profile=args.profile.resolve(strict=True)
        if not args.profile.stat().st_size:raise ValueError('empty profile')
        # Reject the synthetic checkpoint test and unrelated data before touching the tree.
        reader=shutil.which('llvm-profdata') or next((Path.home()/'AppData/Local/Android/Sdk/ndk').glob('27.1.*/toolchains/llvm/prebuilt/windows-x86_64/bin/llvm-profdata.exe'))
        stats=subprocess.check_output([reader,'show','--all-functions','--counts',str(args.profile)],text=True)
        if not re.search(r'(?m)^\s*f_[A-Fa-f0-9]+:\s*\n\s*Hash:.*\n\s*Counters:.*\n\s*Function count: [1-9]',stats):
            raise ValueError('No active lifted game function in profile')
    db=sqlite3.connect(args.db.resolve().as_uri()+'?mode=ro',uri=True)
    targets=base['select'](db,24,[0x62C250])
    out=tree/('pgo-train' if args.train else 'pgo-use' if args.profile else 'pilot27')
    if args.cpu28:out=tree/'cpu28'
    if args.cpu29:out=tree/'cpu29'
    out.mkdir(exist_ok=True)
    digest=hashlib.sha256((gen/'exe_table.c').read_bytes())
    for p in sorted(gen.glob('exe_[0-9]*.c')):digest.update(p.read_bytes())
    assert digest.hexdigest()==db.execute("SELECT value FROM metadata WHERE key='generated_sha256'").fetchone()[0]
    paths=w['paths'](tree)|{gen/f'exe_{n:02}.c' for n in set(units)|{3,11,25,41,44,56}}
    paths.update(gen/f for _,f,_ in targets)
    paths.update(rt/f for f in ('kernel32.c','d3d9_bridge.cpp','d3d9_bridge_gen.cpp'))
    paths.update(rt/p.name for p in here.glob('nv_*.h'))
    if args.cpu29:paths.add(rt/'nv29.h')
    orig={p:p.read_bytes() if p.exists() else None for p in paths}
    if any(b'WP_BEGIN' in b for b in orig.values() if b):raise ValueError('Start from restored tree')
    build=tree/'build'
    command=[str(args.ninja),'-C',str(build),'-j',str(args.jobs)]
    extra=[]
    if args.train or args.profile:
        graph=compile_rules((build/'build.ninja').read_text(encoding='utf8'),units,args.train,args.profile)
        (build/'pilot.ninja').write_bytes(graph.encode())
        extra=['-f','pilot.ninja']
    try:
        base['cache']['apply'](gen,rt,False,True)
        base['transform'](gen,rt)
        base['instrument'](gen,rt,targets,True)
        runpy.run_path(str(here/'phase4-hooks.py'))['patch'](gen,rt)
        w['patch'](tree)
        apply_next(tree,units,args.train,out)
        if args.cpu28 or args.cpu29:
            runpy.run_path(str(here/'guard28.py'))['patch'](tree)
        if args.cpu29:runpy.run_path(str(here/'cpu29.py'))['patch'](tree)
        subprocess.run(command+extra+['game/libmain.so'],check=True)
        for file in ('game/libmain.so','dxvk/libdxvk_d3d9.so','SDL2/libSDL2.so'):
            (out/file).parent.mkdir(exist_ok=True)
            shutil.copy2(build/file,out/file)
        if args.cpu28:
            # Reuse all unprofiled objects and recompile the 13 trained units only.
            graph=(build/'build.ninja').read_text(encoding='utf8')
            graph=w['once'](graph,'  SONAME = libmain.so','  SONAME = libcontrol28.so')
            (build/'control28.ninja').write_bytes(graph.encode())
            subprocess.run(command+['-f','control28.ninja','game/libmain.so'],check=True)
            shutil.copy2(build/'game/libmain.so',out/'game/libcontrol28.so')
    finally:
        for p,b in orig.items():
            if b is None:p.unlink(missing_ok=True)
            elif p.read_bytes()!=b:p.write_bytes(b)
        subprocess.run(command+['game/libmain.so'],check=True)
if __name__=='__main__':main()

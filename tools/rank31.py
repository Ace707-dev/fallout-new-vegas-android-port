"""Offline phase 3.1. Recreate the ranking from the immutable CPU27 training session."""
import csv, re, json, hashlib, subprocess, sqlite3, runpy, math, os, argparse
from collections import defaultdict,Counter
from pathlib import Path
root=Path(__file__).resolve().parents[1]
local=root.parent/'new-vegas-local'
decomp=root.parent/'fnv_decomp'
gen=root/'.work/alpha1/gen'
cpu=local/'phases012/cpu27'
ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('--bin',type=Path,default=Path.home()/'AppData/Local/Android/Sdk/ndk/27.1.12297006/toolchains/llvm/prebuilt/windows-x86_64/bin')
ap.add_argument('--out',type=Path,default=local/'fase31')
args=ap.parse_args()
out=args.out
out.mkdir(exist_ok=True,parents=True)
db=sqlite3.connect((local/'function-map/functions.sqlite').as_uri()+'?mode=ro',uri=True)
db.row_factory=sqlite3.Row
q=lambda sql:db.execute(sql).fetchall()
meta=dict(q('select * from metadata'))
digest=hashlib.sha256((gen/'exe_table.c').read_bytes())
for f in sorted(gen.glob('exe_??.c')):digest.update(f.read_bytes())
assert digest.hexdigest()==meta['generated_sha256'], 'Restore unmodified C lift before ranking'
def profile(path):
    text=subprocess.check_output([args.bin/'llvm-profdata.exe','show','--counts','--all-functions',path],text=True)
    found={}
    for k,n,t in re.findall(r'^  f_([0-9A-Fa-f]+):\n    Hash:.*\n    Counters:.*\n    Function count: (\d+)\n    Block counts: \[([^\]]*)\]',text,re.M):
        k=int(k,16)
        assert k not in found
        found[k]=(int(n),tuple(map(int,t.split(', '))) if t else ())
    assert len(found)==len(re.findall(r'^  f_[0-9A-Fa-f]+:',text,re.M))
    return found
final=cpu/'session-1797928568-c9fd54eb608e.profdata'
first=cpu/'game-1797928568.profraw'
assert hashlib.sha256(final.read_bytes()).hexdigest().startswith('d6e416345916ddc6')
a,b=profile(first),profile(final)
assert a.keys()==b.keys()
active={k for k,(n,_) in b.items() if n}
assert len(active)==6788
m={r['addr']:dict(r) for r in q('select * from functions') if r['addr'] in active}
assert active==m.keys()
# Confirm the actual anchor. Some manifest .cpp files just include a .inl.
anchors=defaultdict(list)
paths={decomp/r['source'] for r in m.values() if r['source']}
for ext in ('*.inl','*.h','*.hpp'):paths.update((decomp/'src').rglob(ext))
for f in sorted(paths):
    if not f.is_file():continue
    s=f.read_bytes()
    pos=0
    line=1
    for t in re.finditer(rb'@fnv\s+0x([0-9a-fA-F]+)\b',s):
        k=int(t[1],16)
        if k not in active:continue
        line+=s.count(b'\n',pos,t.start());pos=t.start()
        anchors[k].append((f.relative_to(decomp).as_posix(),line))
lib=root/'.work/alpha1/cpu28/game/libcontrol28.so'
nm=subprocess.check_output([args.bin/'llvm-nm.exe','--defined-only','--print-size',lib],text=True)
size={int(h,16):int(v,16) for v,h in re.findall(r'^\w+\s+(\w+) [Tt] f_([0-9A-F]+)$',nm,re.M)}
hist={k:(n,round(p,3)) for k,n,p in q("select addr,count(distinct id),avg(pct) from samples join profiles using(id) where scope='main' group by addr")}
nh=q("select count(*) from profiles where scope='main'")[0][0]
crashes=dict(q('select addr,count(distinct id) from frames group by addr'))
callers=dict(q('select callee,count(distinct caller) from edges group by callee'))
# Fixed-camera W control in CPU26. Exclude loads, warm-up and partial windows.
wins=runpy.run_path(str(root/'tools/phase2-report.py'))['parse']((local/'phases012/1797925549/functions-v3.tsv').read_text(encoding='utf8',errors='ignore'),True)[0]
timings=defaultdict(lambda:[0,0,0])
frames=0
for (sid,w),(mode,info,records) in wins.items():
    if sid!=1797925549 or mode!='W' or not (12<=w<=20 or 112<=w<=120) or not info[4] or info[5]:continue
    frames+=info[4]
    for tid,k,n,c,ns in records:
        if tid==info[0]:
            t=timings[k];t[0]+=n;t[1]+=c;t[2]+=ns-c*info[6]
assert frames, "No clean CPU26 windows"
rows=[]
for k in sorted(active):
    r=m[k]
    n,blocks=b[k];base,prior=a[k]
    assert n>=base and len(blocks)==len(prior)
    delta=n-base
    peak=max(blocks,default=0)
    late=max((i-j for i,j in zip(blocks,prior)),default=0)
    hits,pct=hist.get(k,(0,0))
    entries,timed,ns=timings[k]
    ms=round(ns/timed*entries/frames/1e6,5) if timed>=20 and ns>0 else None
    refs=anchors[k]
    src,line=next((x for x in refs if x[0]==r['source']),refs[0] if len(refs)==1 else (r['source'],None))
    name=r['name']
    item=dict(hex=r['hex'],nombre=name,modulo=r['subsystem'],llamadas=n,posteriores=delta,pico_bloque=peak,pico_posterior=late,
              bytes_arm64=size.get(k),lineas=r['lines'],ramas=r['branches'],directas=r['direct_sites'],indirectas=r['indirect_sites'],
              escrituras=r['stores'],complejidad=r['complexity'],llamadores=callers.get(k,0),perfiles_main=hits,pct_si_aparece=pct,
              muestras_cpu26=timed,ms_inclusivos_cpu26=ms,pilas_historicas=crashes.get(k,0),estado=r['status'],
              fuente=src,linea=line,confianza=r['confidence'],unidad=r['gen_file'],linea_c=r['gen_line'])
    rows.append(item)
(out/'summary.json').write_text(json.dumps(dict(frames=frames,nh=nh,hash=hashlib.sha256(final.read_bytes()).hexdigest(),lib=hashlib.sha256(lib.read_bytes()).hexdigest())))
print('active',len(rows),'anchor',sum(bool(x['linea']) for x in rows),'ARM64',sum(bool(x['bytes_arm64']) for x in rows),'profiles',nh,'frames',frames)
(out/'evidence.json').write_text(json.dumps(rows,ensure_ascii=False),encoding='utf8')



runpy.run_path(str(root/'tools/priority31.py'))['publish'](rows,out,frames,nh)

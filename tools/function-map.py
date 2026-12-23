"""Offline phase 1 index for the Steam 1.4.0.525 port. Python 3.10+, stdlib."""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import struct

from crash_report import parse

ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT.parent / "new-vegas-local"
BUILD = "19406942e48724d797300c4ea6be9ac69a32f670b8c35db09279a2258422739f"
# Explicit inventory of experimental hooks. Never infer replacement from a name.
HOOKS = {
    0x4B6100: ("nativa", "U cpu21 · visibilidad ARM64 con validación", "nv_cull.h"),
    0x62C250: ("nativa", "T cpu20 · NEON con validación", "nv_transform.h"),
    0xB70590: ("protección", "iterador de iluminación", "guard-runtime.py"),
    0xB70600: ("protección", "iterador de iluminación", "guard-runtime.py"),
    0xB9DAE0: ("nativa", "A–T desde cpu18", "nv_light_radius.h"),
    0xE7DE90: ("nativa", "S/T completa, Q/R parcial", "nv_s.h"),
    0xE890C0: ("nativa", "S/T", "nv_s.h"),
    0xB70820: ("parcial", "Q–T dos escrituras de constantes", "nv_q.h"),
    0xC4C2D0: ("parcial", "sitios de llamada específicos", "nv_matrix.h"),
    0xB71A40: ("parcial", "sitio E6FBD4", "nv_matrix.h"),
    0xEE6DFE: ("parcial", "proyección en sitios seleccionados", "nv_projection.h"),
    0xB5DAC0: ("protección", "cola de iluminación", "profile-work.py"),
    0xB5FD60: ("protección", "procesamiento de luces", "profile-work.py"),
    0xAA64D0: ("instrumentada", "afinidad de trabajadores Q", "nv_threads.h"),
    0xB023F0: ("instrumentada", "afinidad de tareas P–T", "nv_threads.h"),
}
RENDER = dict(prep=0xE71FE0, draw=0xE74840, batch=0xB994F0, standard=0xB98E80,
              skinned=0xB99110, transform=0xE6FBB0)
SCHEMA = """
CREATE TABLE metadata(key TEXT PRIMARY KEY,value TEXT);
CREATE TABLE functions(addr INTEGER PRIMARY KEY,hex TEXT UNIQUE, rva INTEGER,
 name TEXT, subsystem TEXT,source TEXT,source_line INTEGER,confidence TEXT,
 original_size INTEGER,gen_file TEXT,gen_line INTEGER,lines INTEGER,branches INTEGER,
 direct_sites INTEGER,indirect_sites INTEGER,stores INTEGER,complexity TEXT,
 status TEXT,scope TEXT,hook TEXT);
CREATE TABLE symbols(addr INTEGER,source TEXT,line INTEGER,symbol TEXT,pdb TEXT,
 confidence TEXT,origin TEXT,size INTEGER,manifest INTEGER);
CREATE TABLE edges(caller INTEGER,callee INTEGER,kind TEXT,gen_line INTEGER,
 return_pc INTEGER,verified_e8 INTEGER,expression TEXT);
CREATE TABLE rejected(addr INTEGER PRIMARY KEY,reason TEXT);
CREATE TABLE crashes(id TEXT PRIMARY KEY,signal INTEGER,first_guest INTEGER,
 pc_guest INTEGER,return_pc INTEGER,fault TEXT,log TEXT,line INTEGER);
CREATE TABLE frames(id TEXT,position INTEGER,addr INTEGER);
CREATE TABLE profiles(id TEXT PRIMARY KEY,samples INTEGER,log TEXT,line INTEGER,scope TEXT);
CREATE TABLE samples(id TEXT,addr INTEGER,pct REAL);
CREATE TABLE windows(id TEXT PRIMARY KEY,session INTEGER,mode TEXT,window INTEGER,
 frames INTEGER,fps REAL,cpu_ms_frame REAL,max_ms REAL,log TEXT,line INTEGER);
CREATE TABLE metrics(id TEXT,addr INTEGER,kind TEXT,calls INTEGER,checks INTEGER,
 cpu_ms_frame REAL);
CREATE TABLE copies(kind TEXT,id TEXT,log TEXT,line INTEGER);
"""
INDEXES = """
CREATE INDEX sym_addr ON symbols(addr);
CREATE INDEX e_from ON edges(caller);
CREATE INDEX e_to ON edges(callee);
CREATE INDEX e_pc ON edges(return_pc);
CREATE INDEX c_addr ON frames(addr);
CREATE INDEX m_addr ON metrics(addr);
CREATE INDEX s_addr ON samples(addr);
CREATE INDEX idx_mod ON functions(subsystem);
CREATE VIEW unmatched AS SELECT * FROM symbols WHERE addr NOT IN (SELECT addr FROM functions);
CREATE VIEW dependencies AS SELECT e.*,a.name caller_name,b.name callee_name
 FROM edges e JOIN functions a ON a.addr=e.caller LEFT JOIN functions b ON b.addr=e.callee;
CREATE VIEW evidence AS SELECT f.*,coalesce(d.callers,0) callers,
 coalesce(c.traces,0) traces,coalesce(h.firsts,0) firsts,
 coalesce(s.blocks,0) blocks,s.max_pct,coalesce(m.windows,0) windows
 FROM functions f LEFT JOIN (SELECT callee,count(distinct caller) callers FROM edges GROUP BY callee) d ON d.callee=f.addr
 LEFT JOIN (SELECT addr,count(distinct id) traces FROM frames GROUP BY addr) c USING(addr)
 LEFT JOIN (SELECT first_guest,count(*) firsts FROM crashes GROUP BY first_guest) h ON h.first_guest=f.addr
 LEFT JOIN (SELECT addr,count(*) blocks,max(pct) max_pct FROM samples GROUP BY addr) s USING(addr)
 LEFT JOIN (SELECT addr,count(distinct id) windows FROM metrics GROUP BY addr) m USING(addr);
"""

def digest(data):
    return hashlib.sha256(data).hexdigest()

def image(path):
    raw=path.read_bytes()
    if digest(raw)!=BUILD:
        raise ValueError("El ejecutable no coincide con la versión verificada del port")
    pe=struct.unpack_from("<I",raw,60)[0]
    base=struct.unpack_from("<I",raw,pe+52)[0]
    img=bytearray(struct.unpack_from("<I",raw,pe+80)[0])
    off=pe+24+struct.unpack_from("<H",raw,pe+20)[0]
    for i in range(struct.unpack_from("<H",raw,pe+6)[0]):
        va,n,start=struct.unpack_from("<III",raw,off+40*i+12)
        img[va:va+n]=raw[start:start+n]
    return base,img

def subsystem(src,pdb):
    if pdb and pdb.startswith(("ShadowSceneLight::","ShadowSceneNode::","ShadowLightShader::","BSBatchRenderer::","Lighting30Shader::")):return "bsshader"
    if pdb and pdb.startswith(("NiD3D","NiDX9")):return "niconsolerenderer"
    if not src: return "sin fuente"
    parts=src.split("/")
    if parts[1]=="staging":
        return "staging/"+pdb.split("::")[0] if pdb and "::" in pdb else "staging"
    if "corelibs" in parts:return parts[parts.index("corelibs")+1]
    if parts[1]=="fallout" and len(parts)>3:return "/".join(parts[1:3])
    return parts[1] if len(parts)>2 else "src"

def names(db,root):
    raw=(root/"build/units.json").read_bytes()
    manifest=json.loads(raw)
    if '1.4.0.525' not in manifest['note']:raise ValueError('Versión del decomp incompatible')
    db.execute("INSERT INTO metadata VALUES('units_sha256',?)",(digest(raw),))
    entries=defaultdict(dict)
    for unit in manifest["units"]:
        for f in unit["functions"]:
            entries[unit["source"].replace(chr(92),"/")][int(f["address"],16)]=f
    selected={}
    files=set(entries)|{p.relative_to(root).as_posix() for p in (root/'src').rglob('*.cpp')}
    marker=re.compile(r'^//\s*@fnv\s+0x([\da-f]+)\b',re.I|re.M)
    for src in sorted(files):
        path=root/src
        if '..' in Path(src).parts or Path(src).is_absolute(): raise ValueError(src)
        s=path.read_text(encoding='utf8',errors='replace') if path.is_file() else ''
        line,prev=1,0
        items=[]
        seen=set()
        for m in marker.finditer(s):
            addr=int(m[1],16)
            seen.add(addr)
            line+=s.count('\n',prev,m.start());prev=m.start()
            pdb=level=origin=None
            for row in s[m.end():m.end()+1500].splitlines():
                if row.strip() and not row.startswith('//'):break
                if row.startswith('// src:'):origin=row[7:].strip()
                if row.startswith('// pdb:') and '|' in row:
                    pdb=row[7:].split('|')[0].strip()
                    level=row.rsplit(',',1)[-1].strip()
            items.append((addr,line,pdb,level,origin))
        items.extend((a,None,None,None,None) for a in sorted(entries[src].keys()-seen))
        for addr,num,pdb,level,origin in items:
            f=entries[src].get(addr,{})
            sym=f.get("symbol")
            db.execute('INSERT INTO symbols VALUES(?,?,?,?,?,?,?,?,?)',
                       (addr,src,num,sym,pdb,level,origin,f.get("size"),int(bool(f))))
            rank=(bool(f),level=="high",bool(num),bool(pdb))
            if addr in selected and selected[addr][0]>=rank:continue
            name=pdb if pdb and (level=='high' or not sym) else sym
            if name and name.startswith('?') and not name.startswith('??'):
                fields=name[1:].split('@@')[0].split('@')
                name='::'.join(reversed(fields))
            selected[addr]=(rank,(name,subsystem(src,pdb or name),src,num,level if name==pdb and pdb else 'símbolo' if sym else 'dirección',f.get("size")))
    # Keep alternative locations in symbols rather than mixing their line numbers.
    return selected

DEF=re.compile(rb'^void f_([\da-fA-F]+)\(CPU \*c\) \{',re.M)
CALL=re.compile(rb'\bf_([A-Fa-f0-9]+)\(c\);|\brt_call_ic\(c,|\brt_call\(c, ([^)]+)\)')
PC=re.compile(rb'M32\(esp\) = 0x([A-Fa-f0-9]+)u; SPILL\(\);')
IND=re.compile(rb'uint32_t t_ = (.*?);')
def edges(body,addr,line,base,img):
    prev=0
    for hit in CALL.finditer(body):
        i=body.rfind(b'\n',0,hit.start())+1
        prefix=body[i:hit.start()]
        line+=body.count(b'\n',prev,hit.start());prev=hit.start()
        ret=PC.search(prefix)
        pc=int(ret[1],16) if ret else None
        target=verified=expr=None
        if hit[1]:
            target=int(hit[1],16);kind='direct'
            if pc and 5<=pc-base<=len(img):
                k=pc-base
                verified=int(img[k-5]==232 and (pc+struct.unpack_from('<i',img,k-4)[0])&0xffffffff==target)
        elif hit[2]:
            expr=hit[2].decode()
            if re.fullmatch('0x[0-9a-fA-F]+u',expr):
                target=int(expr[:-1],16);kind='dispatch'
            else:kind='dynamic'
        else:
            m=IND.search(prefix);expr=m[1].decode() if m else None
            kind='indirect'
        yield addr,target,kind,line,pc,verified,expr

def complexity(lines,branches,direct,indirect,stores):
    if indirect or lines>250 or branches>25 or direct>12 or stores>32:return 'alta'
    if direct or lines>50 or branches>4 or stores>6:return 'media'
    return 'baja'

def generated(db,gen,syms,base,img):
    tab=(gen/'exe_table.c').read_bytes()
    defs={int(a,16):int(b,16) for a,b in re.findall(rb'\{0x(\w+)u, f_(\w+)\}',tab)}
    if len(defs)!=int(re.search(rb'g_fn_count_exe = (\d+)',tab)[1]) or any(k!=v for k,v in defs.items()):
        raise ValueError('Tabla de funciones incompatible')
    rejected=json.loads((gen/'exe_rejected.json').read_text())
    db.executemany('INSERT INTO rejected VALUES(?,?)',((int(k,16),v) for k,v in rejected.items()))
    combined=hashlib.sha256(tab)
    for p in sorted(gen.glob('exe_[0-9]*.c')):
        s=p.read_bytes()
        if b'WP_BEGIN' in s:raise ValueError('Genera el mapa fuera de la instrumentación temporal')
        combined.update(s)
        start,line=0,1
        calls=[]
        for m in DEF.finditer(s):
            a=int(m[1],16)
            line+=s.count(b'\n',start,m.start());start=m.start()
            end=s.index(b'\n}',start)+2
            body=s[start:end]
            sites=list(edges(body,a,line,base,img));calls.extend(sites)
            direct=sum(r[1] is not None for r in sites)
            indirect=len(sites)-direct
            lines=body.count(b'\n')+1
            branches=body.count(b'if (')+body.count(b'switch (')-body.count(b'if (e_ &&')
            stores=sum(body.count(t) for t in (b'TS32(',b'TS16(',b'TS8('))
            name,sub,src,num,level,size=syms.get(a,(None,(None,'sin fuente',None,None,None,None)))[1]
            status,scope,hook=HOOKS.get(a,('recompilada',None,None))
            if status=='recompilada' and b'NV_HOT_' in body:
                status,scope,hook='ajustada','optimización de código generado','optimize-hot.py'
            if a==0x62C250:
                name,level='NiTransform::operator*','alias revisado'
            if a==0xE890C0:sub='niconsolerenderer'
            if a==0xE890C0:name='NiD3DTextureStageGroup::SetSamplerState'
            if a==0xB78A90:name='UpdateLightPass'
            if a in (0xE890C0,0xB78A90):level='alias revisado'
            db.execute('INSERT INTO functions VALUES('+','.join(['?']*20)+')',
                (a,f'{a:08X}',a-base,name or f'f_{a:X}',sub,src,num,level,size,p.name,line,lines,
                 branches,direct,indirect,stores,complexity(lines,branches,direct,indirect,stores),status,scope,hook))
        db.executemany('INSERT INTO edges VALUES(?,?,?,?,?,?,?)',calls)
    db.execute("INSERT INTO metadata VALUES('generated_sha256',?)",(combined.hexdigest(),))
    if {r[0] for r in db.execute('SELECT addr FROM functions')}!=defs.keys():
        raise ValueError('Las definiciones no coinciden con exe_table.c')
    return set(defs)

# Direct callees verified in the generated port. Omit dynamic shader-map
# slots from per-function attribution. A counter is not a CPU duration.
STAGES={'shadow':0xB7C750,'adt':0xB7C750,'lights':0xB78A90,'eye':0xB78EF0,
        'direction':0xB7C7B0,'position':0xEE6DF8,'normal':0xEE6DF2,
        'normalize':0xEE6DEC,'eye_coord':0xEE6DF8}
ROUTES={'q_tex':0xE7DE90,'q_light':0xB70820,'s_pairs':0xE7DE90,'s_single':0xE890C0,
        'l_radius':0xB9DAE0,'l_sun':0xB9DAE0,'l_batch':0xB5FD60,'l_object':0xB5DAC0}
def metrics(r):
    def estimate(n,ns,base,calls):
        if n and base is not None:
            return max(0,ns/n-base)*calls/int(r['frames'])/1e6
    for k,addr in RENDER.items():
        if k+'_sample_ns' not in r:continue
        calls=int(r[k+'_calls']);count=int(r[k+'_samples'])
        n=int(r.get('clock_samples',0))
        base=int(r['clock_ns'])/n if n else None
        yield addr,k,calls,count,estimate(count,int(r[k+'_sample_ns']),base,calls)
    if 'k_clock' in r:
        n,t=map(int,r['k_clock'].split(','))
        for k,addr in STAGES.items():
            if 'k_'+k not in r:continue
            calls,samples,ns=map(int,r['k_'+k].split(','))
            yield addr,'k_'+k,calls,samples,estimate(samples,ns,t/n if n else None,calls)
    for k,addr in ROUTES.items():
        if k in r and not (k=='q_tex' and 's_pairs' in r):
            yield addr,k,int(r[k]),int(r.get(k+'_checks',0)),None

def logfiles(local):
    for folder in ('','pixel-bench','apk-build','diagnostics','alpha-backup'):
        directory=local/folder
        for p in sorted(directory.rglob('*') if folder else directory.iterdir()):
            if p.suffix.lower() in ('.log','.txt') and p.is_file():
                yield p

def evidence(db,local,known):
    seen=set();total=0
    def unique(kind,key):
        if key in seen:
            db.execute("INSERT INTO copies VALUES(?,?,?,?)",(kind,key,path,line))
            return False
        seen.add(key)
        return True
    for p in logfiles(local):
        total+=1
        path=p.relative_to(local).as_posix()
        raw=p.read_bytes()
        if raw[:2] in (b'\xff\xfe',b'\xfe\xff'):raw=raw.decode('utf16','replace').encode()
        if not any(token in raw for token in (b'CRASH: signal ',b'main-profile: tid=',b'profile: ',b'FNVCache: session=')):continue
        text=raw.decode('utf8','replace').replace('\r','')
        if 'CRASH: signal ' in text:
            # Parse each trace separately to avoid importing later watchdog frames.
            for match in re.finditer(r'^CRASH: signal .*$',text,re.M):
                line=text.count('\n',0,match.start())+1
                block=text[match.start():].split('\nCRASH: signal ',1)[0]
                stop=re.search(r'^\s*#-?\d+\s+\S+.*\n(?![ \t]*#-?\d+\s)',block,re.M)
                if stop:block=block[:stop.end()]
                key,row=next(parse(block))
                ident=digest(repr(key if key[1] and key[2] else (key,path,line)).encode())
                if not unique('crash',ident):continue
                frames=[(f['number'],f['guest']) for f in row['frames']
                        if f['number']!=-2 and f['guest'] in known]
                ret=re.findall(r'FATAL: no recompiled code .*?return address (?:0x)?([0-9a-f]+)',text[max(0,match.start()-2500):match.start()],re.I)
                pc=(row['origin'] or {}).get('guest')
                db.execute('INSERT INTO crashes VALUES(?,?,?,?,?,?,?,?)',
                    (ident,int(match[0].split()[2]),frames[0][1] if frames else None,pc if pc in known else None,
                     int(ret[-1],16) if ret else None,row['guest_fault'],path,line))
                db.executemany('INSERT INTO frames VALUES(?,?,?)',((ident,i,a) for i,a in frames))
        if 'profile: ' in text:
            for match in re.finditer(r'(?:main-profile: tid=\d+ samples=|profile: )(\d+)(?: samples)?[^\n]*(?:\n[ \t]+[\d.]+% +[^\n]+)+',text):
                line=text.count('\n',0,match.start())+1
                key=digest(match[0].encode())
                if not unique('profile',key):continue
                db.execute('INSERT INTO profiles VALUES(?,?,?,?,?)',(key,int(match[1]),path,line,'main' if match[0].startswith('main-') else 'legacy'))
                for pct,addr in re.findall(r'([\d.]+)% +f_([0-9a-f]+)\b',match[0],re.I):
                    if int(addr,16) in known:
                        db.execute('INSERT INTO samples VALUES(?,?,?)',(key,int(addr,16),float(pct)))
        if 'FNVCache: session=' not in text:continue
        for line,row in enumerate(text.splitlines(),1):
            if 'FNVCache: session=' not in row:continue
            r=dict(re.findall(r'(\w+)=([\dA-Z.,-]+)',row.split('FNVCache: ',1)[1]))
            try:
                vals=(int(r['session']),r['mode'],int(r['window']),int(r['frames']),
                      float(r['fps']),float(r['cpu_ms_frame']),float(r['max_ms']))
                if not vals[3]:continue
                data=list(metrics(r))
            except (KeyError,ValueError,ZeroDivisionError):
                db.execute('INSERT INTO copies VALUES(?,?,?,?)',('incomplete','',path,line))
                continue
            key=digest(repr(sorted(r.items())).encode())
            if not unique('window',key):continue
            db.execute('INSERT INTO windows VALUES(?,?,?,?,?,?,?,?,?,?)',(key,*vals,path,line))
            db.executemany('INSERT INTO metrics VALUES(?,?,?,?,?,?)',
                           ((key,*m) for m in data if m[0] in known))
    db.execute("INSERT INTO metadata VALUES('logs_scanned',?)",(str(total),))

def build(out,gen,decomp,local):
    out.mkdir(exist_ok=True,parents=True)
    import tempfile,contextlib
    with tempfile.NamedTemporaryFile(dir=out,delete=False,suffix='.part') as tmp:
        pending=Path(tmp.name)
    try:
        with contextlib.closing(sqlite3.connect(pending)) as db:
            db.executescript(SCHEMA)
            db.executemany('INSERT INTO metadata VALUES(?,?)',[
                ('exe_sha256',BUILD),('version','1.4.0.525'),('schema','1')])
            source=names(db,decomp)
            print("Decomp",len(source),flush=True)
            known=generated(db,gen,source,*image(local/'FalloutNV.exe.unpacked.exe'))
            print("Funciones",len(known),flush=True)
            evidence(db,local,known)
            db.executescript(INDEXES)
            db.commit()
            if db.execute("PRAGMA integrity_check").fetchone()[0]!='ok':
                raise ValueError("Error de integridad SQLite")
            if db.execute("SELECT count(*) FROM edges WHERE verified_e8=0").fetchone()[0]:
                raise ValueError("Llamadas directas incompatibles con el ejecutable")
        pending.replace(out/'functions.sqlite')
    finally:
        pending.unlink(missing_ok=True)

def export(out):
    import contextlib
    with contextlib.closing(sqlite3.connect((out/'functions.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        q=db.execute
        cur=q('SELECT * FROM evidence ORDER BY addr')
        rows=cur.fetchall()
        for filename,cursor,data in [('functions',cur,rows),('unmatched',q('SELECT * FROM unmatched ORDER BY addr'),None)]:
            with (out/(filename+'.csv')).open('w',newline='',encoding='utf-8-sig') as f:
                writer=csv.writer(f)
                writer.writerow([c[0] for c in cursor.description])
                writer.writerows(cursor if data is None else data)
        graph=defaultdict(list)
        for a,b in q('SELECT DISTINCT caller,callee FROM edges JOIN functions ON functions.addr=callee ORDER BY caller,callee'):
            graph[a].append(b)
        notes=defaultdict(list)
        for a,mode,k,n,rate,ms in q("""SELECT addr,mode,kind,count(*),sum(calls)*1.0/sum(frames),
            sum(metrics.cpu_ms_frame*frames)/sum(case when metrics.cpu_ms_frame is not null then frames end)
            FROM metrics JOIN windows USING(id) GROUP BY addr,mode,kind ORDER BY mode,kind"""):
            label=f'{mode} · {k} · {n} ventanas · {rate:.2f} llamadas/cuadro'
            notes[a].append(label if ms is None else label+f' · ≈{ms:.4f} ms/cuadro')
        for a,scope,n,pct in q('SELECT addr,scope,count(distinct id),max(pct) FROM samples JOIN profiles USING(id) GROUP BY addr,scope'):
            notes[a].append(f'Perfil {scope} · {n} bloques · máximo {pct:g} %')
        for a,sig,guest,log,line in q('SELECT DISTINCT addr,signal,first_guest,log,line FROM frames JOIN crashes USING(id)'):
            notes[a].append(f'Señal {sig} · '+('primera función' if a==guest else 'en pila')+f' · {log} L{line}')
        payload=json.dumps([rows,graph,notes],ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
        html=Path(__file__).with_suffix('.html').read_text(encoding='utf8')
        (out/'index.html').write_text(html.replace('__DATA__',payload),encoding='utf8')
        report=['# Mapa de funciones · New Vegas 1.4.0.525','',
                '[Explorar funciones](index.html) · [Tabla completa](functions.csv) · [Símbolos sin entrada](unmatched.csv)','',
                f'{len(rows)} entradas del recompilador. {sum(bool(r[5]) for r in rows)} coinciden por dirección con el decomp.',
                '', '## Cobertura','']
        for sql in ['SELECT status,count(*) FROM functions GROUP BY status',
                    'SELECT complexity,count(*) FROM functions GROUP BY complexity',
                    'SELECT kind,count(*) FROM edges GROUP BY kind',
                    'SELECT scope,count(*) FROM profiles GROUP BY scope']:
            report.extend(f'- {k} · {v}' for k,v in q(sql))
        for table in ['crashes','windows','rejected','unmatched']:
            report.append(f'- {table} · '+str(q(f'SELECT count(distinct '+('addr' if table in ('rejected','unmatched') else 'id')+f') FROM {table}').fetchone()[0]))
        report.extend(['','## Funciones recurrentes en el perfil del hilo principal','',
            'Orden por presencia en bloques históricos. El máximo corresponde a un bloque. Las sesiones mezclan escenas y modos.','',
            '| Dirección | Función | Bloques | Máximo | Complejidad | Estado |','|---|---|---:|---:|---|---|'])
        for h,name,n,pct,c,status in q("""SELECT hex,name,count(distinct id),max(pct),complexity,status FROM samples
            JOIN profiles USING(id) JOIN functions USING(addr) WHERE profiles.scope='main'
            GROUP BY addr ORDER BY 3 DESC,4 DESC,addr LIMIT 25"""):
            report.append(f'| [{h}](index.html#{h}) | {name.replace("|","/")} | {n} | {pct:g} % | {c} | {status} |')
        report.extend(['','## Interpretación','',
            'La complejidad describe el código generado. El estado refleja las rutas experimentales inventariadas. Verificar el modo activo antes de comparar.',
            'Las pilas sitúan funciones en un cierre y por sí solas no identifican la causa. Los contadores pueden solaparse. No sumar tiempos inclusivos.',
            'Las llamadas indirectas conservan su expresión en SQLite. Las entradas rechazadas no pertenecen al conjunto ejecutable indexado.','',
            '## Identificación','']+[f'- {k} · {v}' for k,v in q('SELECT * FROM metadata')])
        (out/'NATIVE_REPLACEMENT_ROADMAP.md').write_text('\n'.join(report)+'\n',encoding='utf8')
        print(out/'index.html')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--local',type=Path,default=LOCAL)
    parser.add_argument('--out',type=Path)
    parser.add_argument('--gen',type=Path,default=ROOT/'.work/alpha1/gen')
    parser.add_argument('--decomp',type=Path,default=ROOT.parent/'fnv_decomp')
    parser.add_argument('--export-only',action='store_true')
    args=parser.parse_args()
    target=(args.out or args.local/'function-map').resolve()
    if not args.export_only:
        build(target,args.gen,args.decomp,args.local)
    export(target)

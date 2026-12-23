"""Symbolize the most recent crash in each local runtime log using the FNV function map."""
import argparse,re,sqlite3
from pathlib import Path

def describe(db,addr):
    row=db.execute('SELECT name,source,source_line FROM functions WHERE addr=?',(addr,)).fetchone()
    if not row:return 'sin símbolo'
    name,file,line=row
    return f'{name} ({Path(file).name}, línea {line})' if file else name or 'sin símbolo'

def report(p,db):
    log=p.read_text(encoding='utf8',errors='replace')
    before,marker,after=log.rpartition('CRASH: signal ')
    if not marker:return
    yield f'## {p.name}\n'
    yield marker+after.splitlines()[0]+'\n'
    addr=re.search(r'^(?:7|11) .*?at address (0x\w+)',after)
    base=re.search(r'guest mem base (0x\w+)',after)
    if addr and base:
        offset=int(addr[1],16)-int(base[1],16)
        if 0<=offset<2**32:yield f'Dirección invitada `{offset:#010x}`\n'
    context=before.rsplit('CRASH:',1)[-1].splitlines()+after.splitlines()
    for prefix in ('FNVCache:', 'bad call:', 'FATAL:', 'FNVContext','FNVRecent','FNV28 variant=','FNV28 counters '):
        match=next((s for s in reversed(context) if s.startswith(prefix)),None)
        if match:yield '- `'+(' '.join(match.split()[:11]) if prefix=='FNVCache:' else match)+'`'
    guards={}
    for line in context:
        event=re.match(r'FNV28 reject kind=([0-3]) ',line)
        if event:guards['cpu28-'+event[1]]=line
        g=re.match(r'FNVGuard kind=(\d+).*count=(\d+)',line)
        if g:guards[g[1]]=line if int(g[2]) else ''
    for line in guards.values():
        if line:yield '- `'+line+'`'
    yield '\n### Pila del juego\n'
    for frame,a in re.findall(r'^\s*#(\d+) .*?\(f_([0-9a-fA-F]+)\+',after,re.M):
        yield f'- {frame} · `f_{a}` · {describe(db,int(a,16))}'
    yield ''

if __name__=='__main__':
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument('folder',type=Path)
    arg.add_argument('--db',type=Path,default=Path(__file__).resolve().parents[2]/'new-vegas-local/function-map/functions.sqlite')
    args=arg.parse_args()
    db=sqlite3.connect(args.db.resolve().as_uri()+'?mode=ro',uri=True)
    paths=[p for p in args.folder.rglob('*') if p.name in ('log.txt','log.previous.txt') or p.match('crash-*.log')]
    lines=[line for p in sorted(paths) for line in report(p,db)]
    if not lines:arg.error('No crash records found')
    (args.folder/'diagnosis.md').write_text('# Diagnóstico de cierres\n\n'+'\n'.join(lines),encoding='utf8')

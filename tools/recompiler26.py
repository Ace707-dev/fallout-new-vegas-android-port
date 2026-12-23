"""Conservative second-pass optimization for the verified C lift."""
from pathlib import Path
from collections import Counter
import re,hashlib,json
REGS=('eax','ecx','edx','ebx','esp','ebp','esi','edi')
FUNCTION=re.compile(r'^void f_([0-9A-F]+)\(CPU \*c\) \{\n(.*?)^\}',re.M|re.S)
CALL=re.compile(r'SPILL\(\); f_([0-9A-F]+)\(c\); RELOAD\(\);')
REG=re.compile(r'\b(e(?:ax|bx|cx|dx|di|si|bp|sp))\b')
# Accept only straight-line, single-exit lifts. Keep every operand for any
# register that is touched, including an assignment or a stack save.
def contract(name,text):
    first='L_'+name+':\n'
    if first not in text or text.count('SPILL()')!=1 or not text.rstrip().endswith('SPILL(); return;'):return None
    prologue,code=text.split(first,1)
    if 'uint32_t eax = c->r[0]' not in prologue or 'fnv_' in prologue or 'NV_' in prologue:return None
    if any(k in code for k in ('goto ','if (','if(','c->','rt_','f_','__','return;\\n    ','#','RELOAD','LOG(','asm(')):return None
    if len(code)>2600 or ':' in code:return None
    # No CPU-pointer aliases, calls, opaque intrinsics or callbacks.
    if re.search(r'\bc\b',code):return None
    allowed={'M8','M16','M32','MF32','TL8','TL16','TL32','TS8','TS16','TS32','SPILL',
             'logic8','logic16','logic32','add32','sub32','neg32','inc32','dec32','shl32','shr32','sar32','sbb32'}
    if set(re.findall(r'\b([A-Za-z_]\w*)\s*\(',code))-allowed:return None
    used=set(REG.findall(code))|{'esp'}
    if len(used)>=7:return None
    return tuple(i for i,r in enumerate(REGS) if r in used)
def contracts(files):
    out={}
    for p in files:
        src=p.read_text(encoding='utf8')
        for f in FUNCTION.finditer(src):
            a,b=f.groups()
            entry=contract(a,b)
            if entry:out[a]=entry
    return out
def compact(target,live):
    before=''.join('c->r[%d]=%s;'%(i,REGS[i]) for i in live)
    after=''.join('%s=c->r[%d];'%(REGS[i],i) for i in live)
    return 'do{'+before+'f_'+target+'(c);'+after+'}while(0);'
# A pair of x87 loads followed by a multiply and pop into the previous slot.
# Preserve the inactive slot. No reassociation, FMA, pointer arithmetic
# changes or removal of the float store.
PAIR=re.compile(r'^    fpush\(c, \(double\)(MF32\([^;\n]+\))\);\n'
                r'    ST\(0\) = ST\(0\) \* \(double\)(MF32\([^;\n]+\));\n'
                r'    ST\(1\) = ST\(1\) ([+-]) ST\(0\); fpop\(c\);$',re.M)
def pair(m):
    x,y,op=m.groups()
    if any(k in x+y for k in ('ST(','c->','++','--','=')):return m[0]
    return ('    { double nv_product=(double)'+x+';\n'
            '      nv_product *= (double)'+y+';\n'
            '      ST(7)=nv_product; ST(0)=ST(0) '+op+' nv_product; }')
def rewrite(s,safe,stats):
    def call(m):
        target=m[1]
        if target not in safe:return m[0]
        stats['spills']+=1
        stats['transfers']+=2*(8-len(safe[target]))
        return compact(target,safe[target])
    s=CALL.sub(call,s)
    s,n=PAIR.subn(pair,s)
    stats['x87_pairs']+=n
    return s
def analyze(gen,out):
    files=sorted(gen.glob('exe_[0-9]*.c'))
    safe=contracts(files)
    calls=Counter()
    report={}
    for p in files:
        s=p.read_text(encoding='utf8')
        stats=Counter()
        rewrite(s,safe,stats)
        calls.update(a for a in CALL.findall(s) if a in safe)
        stats['indirect']=s.count('else rt_call_ic(c, t_, &ic_);')
        report[p.name]=dict(stats)
    data={'eligible':len(safe),'units':report,'top':calls.most_common(50),
          'totals':dict(sum((Counter(v) for v in report.values()),Counter()))}
    out.write_text(json.dumps(data,indent=2),encoding='utf8')
    print(data['eligible'],data['totals'],data['top'][:4])
if __name__=='__main__':
    import sys
    analyze(Path(sys.argv[1]),Path(sys.argv[2]))

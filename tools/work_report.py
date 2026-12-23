"""Summarize complete nv-work windows by presentation thread."""
from collections import Counter, defaultdict
from pathlib import Path
import re
import sys

CATS = 'render sampler stage texture vs ps transform vsfloat psfloat draw compose node'.split()

def summarize(text):
    windows = {}
    for line in text.splitlines():
        if 'nv-work ' not in line:
            continue
        fields = dict(re.findall(r'(\w+)=(\w+)', line))
        if 'frame' not in fields or 'tid' not in fields:
            continue
        cat = fields.pop('cat', 'window')
        if cat not in CATS + ['window']:
            continue
        try:
            values = Counter({k:int(v) for k,v in fields.items()})
        except ValueError:
            continue
        needed = ('frames sampled on_us off_us' if cat=='window' else
                  'calls eligible compared equal cross skipped timed ns clock_ns')
        if not all(k in values for k in needed.split()):
            continue
        key = (values['tid'], values['frame'])
        windows.setdefault(key,{})[cat]=values
    threads = defaultdict(lambda:defaultdict(Counter))
    for (tid,_),window in windows.items():
        if len(window)!=len(CATS)+1 or not window['window']['sampled']:
            continue
        for cat,counts in window.items():
            threads[tid][cat].update(counts)
    if not threads:
        raise ValueError('No hay ventanas completas de nv-work en este registro.')
    return threads

def show(threads):
    for tid,stats in threads.items():
        f=stats['window']
        n=f['sampled']
        print(f"Hilo {tid}  |  {n} cuadros muestreados de {f['frames']}")
        if f['frames']>n:
            print('CPU del hilo por cuadro (ms), con muestra %.3f, sin muestra %.3f' %
                  (f['on_us']/n/1000,f['off_us']/(f['frames']-n)/1000))
        print('Categoría   llamadas/cuadro   comparadas   iguales   entre cuadros   omitidas   tiempos    CPU ms/cuadro')
        for cat in CATS:
            c=stats[cat]
            net=c['ns']-c['clock_ns']
            cost='—'
            if c['timed']>=100 and net>0:
                cost='%.4f'%(net/c['timed']*c['eligible']/n/1e6)
                if net/c['timed']<50 or net*5<c['clock_ns']:
                    cost+='*'
            print(f"{cat:<11} {c['calls']/n:>14.1f} {c['compared']:>12} {c['equal']:>9} {c['cross']:>15} {c['skipped']:>10} {c['timed']:>9} {cost:>16}")
        print('Tiempos inclusivos estimados. No sumar categorías. Igualdad de entradas no demuestra ahorro.')
        print('* Señal próxima al coste del reloj. — Sin suficientes muestras o señal positiva.')

def show_sampler(text):
    for prefix,keys,metric in [
        ('nv-sampler frames=', 'frames calls avoided checks mismatches failures', 'avoided'),
        ('nv-vcache mode=', 'calls avoided checks mismatches bypass overlaps failures', 'avoided'),
        ('nv-vs calls=', 'calls vectors known equal full partial omitted', 'full')]:
        total=Counter()
        for line in text.splitlines():
            if prefix not in line:
                continue
            fields=dict(re.findall(r'(\w+)=(\d+)',line))
            if all(k in fields for k in keys.split()):
                total.update({k:int(fields[k]) for k in keys.split()})
        if total['calls']:
            print(prefix.split()[0], ' '.join(f'{k}={v}' for k,v in total.items()),
                  '%.2f%%'%(100*total[metric]/total['calls']))
    for line in text.splitlines():
        if 'nv-sampler disabled' in line or 'nv-vcache disabled' in line:
            print(line)

if __name__=='__main__':
    if len(sys.argv)!=2:
        sys.exit('Uso: python work_report.py game.log')
    try:
        text=Path(sys.argv[1]).read_text(encoding='utf-8-sig',errors='replace')
        show_sampler(text)
        show(summarize(text))
    except ValueError as error:
        sys.exit(str(error))

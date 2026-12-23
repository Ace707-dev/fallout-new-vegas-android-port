from pathlib import Path
import re
root=Path(__file__).resolve().parents[1]
s=(root.parent/'fallout-new-vegas-android-port/.work/alpha1/gen/exe_40.c').read_text()
def body(fn):
 i=s.index('void f_'+fn+'(CPU *c) {')
 return s[i:s.index('\n}',i)]
def calls(fn):
 b=body(fn)
 return re.findall(r'SPILL\(\); f_(\w+)\(c\);',b)

for fn,site,light in [('B7DDE0','B7DE82','B7C7B0'),('B7DED0','B7DF75','B7C850'),
                      ('B7DFE0','B7E089','B7CB00'),('B7E150','B7E242','B7C7B0')]:
 b=body(fn)
 assert fn in calls('B98E80')
 assert calls(fn).count('C4C2D0')==1
 assert calls(fn).index('C4C2D0')<calls(fn).index('B7C750')<calls(fn).index(light)
 before=b.split('0x'+site+'u; SPILL(); f_C4C2D0(c);')[0]
 assert before!=b and 'return;' not in before
 assert re.findall(r'v_ = (\w+); esp -= 4;',before)[-2]=='0x0u'
 print(fn,site,light)
assert 'B78A90' in calls('B7DAB0') and 'B7C850' not in calls('B7DAB0')
assert s.count('f_B7C850(c);')==1
for name,lo in [('G-1797574025-cold',3),('G-1797574025-followup',46),('H-1797575473-cold',4),('H-1797575473-hot',38),('H-1797575473-hot2',48)]:
 a=[dict(t.split('=',1) for t in l.split()[1:]) for l in (root/'pixel-bench'/('camp-'+name+'.log')).read_text().splitlines() if l.strip()]
 b=[r for r in a if lo<=int(r['window'])<lo+4]
 tot=lambda k:sum(int(r[k]) for r in b)
 def col(k,i=0):return sum(int(r[k].split(',')[i]) for r in b)
 n=tot('frames'); scale=tot('standard_calls')/tot('g_stages')/n; setup=col('g_setup')*scale
 print(name,'light',tot('light_calls'),'special',round(setup,2),'setup_ms',round(scale*(col('g_setup',1)-col('g_setup')*tot('clock_ns')/tot('clock_samples'))/1e6,3),'proj_ns382',round(setup*382/1e6,3))
 if name.startswith('H'):
  print('normal',col('h_shaders')/n,'forward',tot('transform_calls')/n,'VS',col('g_vs_const')*tot('standard_calls')/tot('g_bridge')/n)

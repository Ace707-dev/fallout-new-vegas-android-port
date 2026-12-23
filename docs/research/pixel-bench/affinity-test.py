from pathlib import Path
src=Path('new-vegas-local/pixel-bench/measure.py').resolve()
mod={'__file__':str(src)}
exec(src.read_text(encoding='utf8').split('parser = argparse.ArgumentParser()')[0],mod)
globals().update(mod)
pid=int(shell('pidof '+PACKAGE))
uid=int(shell(f'stat -c %u /proc/{pid}'))
layer,=re.findall(r"RequestedLayerState\{([^}\r\n]+SurfaceView\[" + re.escape(PACKAGE) + r"[^}\r\n]+?\(BLAST\)#\d+) parentId=",shell('dumpsys SurfaceFlinger --list'))
latency='dumpsys SurfaceFlinger --latency '+shlex.quote(layer)
path=HERE/f'affinity-{int(time.time())}.json'
print(path,pid,flush=True)
logpath='files/game/port/log.txt'
before=private('cat '+logpath)
tid=int(re.findall(rb'affinity-test: ready tid=(\d+)',before)[-1])
def mask():
 return shell(f"grep Cpus_allowed_list /proc/{pid}/task/{tid}/status").split()[-1]
assert mask()=='6-7'
print('thread',tid,'initial',mask(),flush=True)
request=f'files/game/port/nv-affinity-{pid}.once'
data=[]
start=time.monotonic()
def sample():
 cmd=f"cat /proc/uptime /proc/{pid}/task/{tid}/stat; grep Cpus_allowed_list /proc/{pid}/task/{tid}/status; cat /sys/devices/system/cpu/cpufreq/policy*/scaling_max_freq; dumpsys thermalservice | grep 'VIRTUAL-SKIN, mStatus' | tail -1; dumpsys gpu --gpuwork | grep '^0 {uid} '; echo LATENCY; "+latency
 raw,lat=shell(cmd).replace('\r','').split('LATENCY',1)
 v=raw.strip().splitlines()
 f=v[1].rsplit(')',1)[1].split()
 ts=sorted(set(int(l.split()[1]) for l in lat.splitlines() if len(l.split())==3 and 0<int(l.split()[1])<2**63-1))
 return dict(t=float(v[0].split()[0]),ticks=int(f[11])+int(f[12]),core=int(f[36]),allowed=v[2].split()[-1],caps=list(map(int,v[3:6])),skin=float(re.search('mValue=([0-9.]+)',v[6])[1]),gpu=int(v[7].split()[2]),frames=ts)
data.append(sample())
assert private('touch '+request+' && echo ready').strip()==b'ready'
try:
 while time.monotonic()-start<82:
  time.sleep(.7)
  a=sample()
  if a['allowed']!=data[-1]['allowed'] or len(data)%12==0:
   print(round(a['t']-data[0]['t'],1),a['allowed'],a['caps'],a['skin'],flush=True)
  data.append(a)
  path.write_text(json.dumps(data))
  if len(data)==9 and private('test -f '+request+' && echo pending').strip()==b'pending':
   print('request unconsumed',flush=True)
   break
finally:
 log=private('cat '+logpath)
 path.with_suffix('.log').write_bytes(log)
 print('\n'.join(l for l in log[len(before):].decode(errors='replace').splitlines() if 'affinity-test:' in l),flush=True)
 print('final mask',mask(),flush=True)

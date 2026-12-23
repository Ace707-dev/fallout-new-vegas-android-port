from pathlib import Path
from hashlib import sha1
import re
base=Path(__file__).resolve().parent
local={p.name.casefold():p for p in (base/'Pixel/Saves').glob('*.fos')}
for src in ['initial.vdf','final.vdf']:
    data=(base/src).read_text(encoding='utf-8-sig')
    cloud={}
    for name,block in re.findall(r'"My Games/FalloutNV/Saves/([^"/]+\.fos)"\s*\{([^}]+)\}',data,re.I):
        v=dict(re.findall(r'"([^"]+)"\s+"([^"]*)"',block))
        assert (v['syncstate'],v['persiststate'])==('1','0') and name.casefold() not in cloud
        cloud[name.casefold()]=(int(v['size']),v['sha'].lower())
    assert len(cloud)==data.lower().count('.fos"') and cloud
    room=200*1024**2-sum(size for size,h in cloud.values())
    print(src,'cloud',len(cloud),'free',room,'cloud only',len(cloud.keys()-local.keys()))
    for k,p in sorted(local.items()):
        blob=p.read_bytes()
        status=('same' if (len(blob),sha1(blob).hexdigest())==cloud[k] else 'conflict') if k in cloud else ('fits alone' if len(blob)<=room else 'over')
        print(status,len(blob),p.name)

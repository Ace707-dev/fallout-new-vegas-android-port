"""Guard only the two portal triangle-count calls during navmesh reconnection."""
from pathlib import Path
p=Path(__file__).resolve().parents[1]/'gen/exe_14.c'
raw=p.read_bytes()
a=raw.index(b'void f_6C3BA0(CPU *c) {')
z=raw.index(b'\n}',a)
body=raw[a:z].decode()
for address,skip in [('6C3C83','6C3C3E'),('6C3DAF','6C3D6A')]:
    call='    esp -= 4; M32(esp) = 0x'+address+'u; SPILL(); f_558200(c); RELOAD();'
    if body.count(call)!=1 or 'goto L_'+skip+';' not in body:
        raise ValueError(address)
    guard='''    /* Skip the same portal as the out-of-range triangle branch. */
    if (ecx < 0x10000u || ecx > 0xffffffbcu) {
        static int reported;
        if (!__atomic_exchange_n(&reported, 1, __ATOMIC_RELAXED))
            LOG("FNVPortal: invalid mesh=%08x site=SITE", ecx);
        goto L_SKIP;
    }
'''.replace('SITE',address).replace('L_SKIP','L_'+skip)
    if guard+call not in body:
        body=body.replace(call,guard+call)
p.write_bytes(raw[:a]+body.encode()+raw[z:])

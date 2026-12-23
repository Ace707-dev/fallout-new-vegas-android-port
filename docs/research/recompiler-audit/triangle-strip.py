"""Apply after strip-ab.py and drawmap.py. Keep the guest segment loop intact."""
from pathlib import Path
root=Path(__file__).resolve().parents[2]
gen=root/'new-vegas-local/gen/exe_56.c'
bridge=root/'Skyrim_Android/runtime/d3d9_bridge_gen.cpp'
g=gen.read_bytes().decode()
b=bridge.read_bytes().decode()
def replace(s,a,z):
    if s.count(a)!=1: raise ValueError(a)
    return s.replace(a,z)
g=replace(g,'extern int strip_submit('+5*'uint32_t,'+'uint32_t*);',
          'extern int strip_submit('+7*'uint32_t,'+'uint32_t*);')
a=g.index('    if (TL32(edi+0x48u)==1')
z=g.index('    M32(',g.index('goto L_E74A1A;',a))
g=g[:a]+g[z:]
a=g.index('    { uint32_t v_ = ebx;',g.index('L_E749C7:'))
z=g.index('\n',g.index('M32(esp) = 0xE749E8u;',a))+1
assert z-a<1500 and 'RELOAD()' in g[a:z]
g=g[:a]+'''    {
        uint32_t topology=TL32(edi+0x3cu);
        uint32_t result;
        if ((topology==4 || topology==5) && ebx && ebx<=0x7fffffffu &&
            strip_submit(eax,edx,TL32(edi+0x38u),ecx,ebx,topology,esi,&result)) {
            ecx=topology;
            goto strip_segment_done;
        }
    }
'''+g[a:z]+'strip_segment_done:\n'+g[z:]
b=replace(b,'uint32_t vertices,uint32_t count,uint32_t *result)',
          'uint32_t vertices,uint32_t count,uint32_t topology,uint32_t start,uint32_t *result)')
b=replace(b,'    if (!strip.on) return 0;', '''    if (!strip.on) return 0;
    drawmap::Sample direct_sample(0xE749E8u,1,topology,count);''')
b=replace(b,'D3DPT_TRIANGLELIST,(INT)base,0u,vertices,0u,count);',
          'static_cast<D3DPRIMITIVETYPE>(topology),(INT)base,0u,vertices,start,count);')
# Invalid wrappers take the same null-safe bridge_call path as the ordinary wrapper.
b=replace(b,'    if (!self) return 0;\n    auto hr=bridge_call(self,&IDirect3DDevice9::DrawIndexedPrimitive,',
          '    auto hr=bridge_call(self,&IDirect3DDevice9::DrawIndexedPrimitive,')
b=replace(b,'    unsigned frames, indexed, eligible, sent, failed;', '    unsigned frames, indexed, eligible, sent, failed, strips;')
b=replace(b,'failed=%u next=%c','failed=%u strips=%u next=%c')
b=replace(b,'strip.sent,strip.failed,next','strip.sent,strip.failed,strip.strips,next')
b=replace(b,'    ++strip.sent;', '    ++strip.sent;\n    if(topology==5) ++strip.strips;')
gen.write_bytes(g.encode())
bridge.write_bytes(b.encode())

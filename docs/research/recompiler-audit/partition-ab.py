"""Apply after triangle-strip.py. debug.fnv.strip=2 enables B plus skin partitions."""
from pathlib import Path
root=Path(__file__).resolve().parents[2]
gen=root/'new-vegas-local/gen/exe_56.c'
bridge=root/'Skyrim_Android/runtime/d3d9_bridge_gen.cpp'
g=gen.read_bytes().decode()
b=bridge.read_bytes().decode()
def sub(s,old,new):
    if s.count(old)!=1: raise ValueError(old)
    return s.replace(old,new)
g=sub(g,'void f_E6D310(CPU *c) {','''extern int partition_submit(uint32_t,uint32_t,uint32_t,uint32_t,uint32_t,uint32_t,uint32_t);
void f_E6D310(CPU *c) {''')
a=g.index('    { uint32_t v_ = esi;',g.index('L_E6D34B:'))
z=g.index('\n',g.index('M32(esp) = 0xE6D376u;',a))+1
assert z-a<1500 and 'RELOAD()' in g[a:z]
# EAX is replaced by the segment index at the join. ECX and EDX must
# retain the device vtable and base vertex just like the D3D9 thunk.
g=g[:a]+'''    if (esi && esi<=0x7fffffffu) {
        uint32_t base=TL32(edi+0x38u);
        if (partition_submit(eax,TL32(ecx+0x148u),base,edx,esi,f.zf?4u:5u,ebx)) {
            edx=base;
            goto partition_segment_done;
        }
    }
'''+g[a:z]+'partition_segment_done:\n'+g[z:]
b=sub(b,'    bool on;\n} strip;', '''    unsigned mode, partitions, submitted, partitionFailures;
} strip;''')
b=sub(b,'bool next=!strcmp(value,"1");','unsigned next=!strcmp(value,"2")?2u:(!strcmp(value,"1")?1u:0u);')
b=sub(b,'    strip.on=next;', '    strip.mode=next;')
b=sub(b,"strip.on?'B':'A'",'"ABC"[strip.mode]')
b=sub(b,"next?'B':'A');",'"ABC"[next],strip.partitions,strip.submitted,strip.partitionFailures);')
b=sub(b,'strips=%u next=%c"', 'strips=%u next=%c partitions=%u partDirect=%u partFailed=%u"')
b=sub(b,'extern "C" int strip_submit(uint32_t device','static inline int submit_indexed(bool partition,uint32_t device')
b=sub(b,'''    if (!strip.on) return 0;
    drawmap::Sample direct_sample(0xE749E8u,1,topology,count);''','''    if (partition) ++strip.partitions;
    if (strip.mode < (partition ? 2u : 1u)) return 0;
    drawmap::Sample direct_sample(partition?0xE6D376u:0xE749E8u,1,topology,count);''')
b=sub(b,'    *result=(uint32_t)hr;', '''    if (partition) {
        ++strip.submitted;
        if (FAILED(hr)) ++strip.partitionFailures;
    }
    if (result) *result=(uint32_t)hr;''')
k='static void B_IDirect3DDevice9_DrawIndexedPrimitive(CPU *c) {'
b=sub(b,k,'''extern "C" int strip_submit(uint32_t device,uint32_t target,uint32_t base,
        uint32_t vertices,uint32_t count,uint32_t topology,uint32_t start,uint32_t *result) {
    return submit_indexed(false,device,target,base,vertices,count,topology,start,result);
}
extern "C" int partition_submit(uint32_t device,uint32_t target,uint32_t base,
        uint32_t vertices,uint32_t count,uint32_t topology,uint32_t start) {
    return submit_indexed(true,device,target,base,vertices,count,topology,start,nullptr);
}

'''+k)
gen.write_bytes(g.encode())
bridge.write_bytes(b.encode())

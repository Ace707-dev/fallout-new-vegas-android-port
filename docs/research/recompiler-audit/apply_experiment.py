from pathlib import Path
import sys,shutil
d=Path(sys.argv[1])
src=Path(__file__).parent
for h in ['nv_math.h','nv_trace.h']:
    if not (d/h).exists() or (d/h).read_bytes()!=(src/h).read_bytes():
        shutil.copyfile(src/h,d/h)
def splice(s,anchor,code,before=False):
    assert s.count(anchor)==1,anchor
    return s.replace(anchor,code+anchor if before else anchor+code)
for k,(i,f) in enumerate([('03','4B4500'),('01','43F8D0'),('11','62C250'),('40','')]):
    file=d/f'exe_{i}.c'
    s=file.read_text()
    if '// NV_PIXEL_EXPERIMENT' in s: continue
    prefix='// NV_PIXEL_EXPERIMENT\n'
    if f:
        if not k: prefix+='#define NV_MATH_OWNER\n'
        prefix+='#include "nv_math.h"\n'
        s=splice(s,'void f_'+f+'(CPU *c) {\n',f'    if (nv_try_math(c,{k})) return;\n')
    else:
        prefix+='#include "nv_trace.h"\n'
        def trace(anchor,args,before=False):
            global s
            s=splice(s,anchor,'    nv_trace_node('+args+');\n',before)
        for label,var,args in [('B6D73E','esi','"borrow-invalid",ebx,edi,esi,esi,0'),
                               ('B6DC65','ecx','"return-invalid",edi,eax,ecx,ecx,0'),
                               ('B6DD12','esi','"cleanup-invalid",ebp-0x78,eax,esi,esi,0')]:
            a=s.index('L_'+label+':')
            b=s.index('    if ('+var+' < 0x10000u) {\n',a)+len('    if ('+var+' < 0x10000u) {\n')
            s=s[:b]+'        nv_trace_node('+args+');\n'+s[b:]
        trace('L_B6D8FA:\n','"reuse",ebx,M32(esp+0x20),M32(esp+0x10),M32(esp+0x10),0')
        trace('0xB6D91Cu; SPILL(); f_43A010(c); RELOAD();\n    edx = (uint32_t)(M32((uint32_t)(esp + 0x10u)));\n    TS32((uint32_t)(eax + 0x8u), (uint32_t)(edx));\n','"used",ebx,eax,edx,M32(eax+8),1')
        trace('0xB6DC99u; SPILL(); f_B58570(c); RELOAD();\n','"available",edi,eax,M32(esp+0x34),M32(eax+8),1')
        trace('    edx = (uint32_t)((uint32_t)(esp + 0x10u));\n    { uint32_t v_ = edx; esp -= 4; M32(esp) = v_; }\n    ecx = (uint32_t)(ebx);\n    esp -= 4; M32(esp) = 0xB6DCA5u;', '"return",edi,M32(esp+0x10),M32(esp+0x34),M32(esp+0x34),0',True)
        trace('L_B6DD2B:\n','"cleanup",ebp-0x78,M32(esp+12),esi,esi,0')
    s=splice(s,'#include "lift_prelude.h"\n',prefix)
    file.write_bytes(s.encode())

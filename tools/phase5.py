"""Experimental W patches. Applied only to the disposable native build."""
from pathlib import Path
import re,runpy
HERE=Path(__file__).resolve().parent
once=runpy.run_path(str(HERE/'phase4-hooks.py'))['once']
UNITS=(1,30,31,34,35,39,40)
def header(name):
    return (HERE/name).read_text(encoding='utf8')+'\n'
def paths(tree):
    dx=tree/'Skyrim_Android/android/app/jni/dxvk/src'
    return {tree/'gen'/'exe_27.c',tree/'gen'/'exe_00.c',tree/'gen'/'exe_07.c',tree/'gen'/'exe_14.c',tree/'Skyrim_Android/runtime/main.c'}|{tree/'gen'/f'exe_{n:02}.c' for n in UNITS}|{dx/p for p in (
        'dxvk/dxvk_context.h','dxvk/dxvk_context.cpp','d3d9/d3d9_device.cpp','d3d9/d3d9_common_buffer.h')}

def graphics(tree):
    dx=tree/'Skyrim_Android/android/app/jni/dxvk/src'
    mo=tree.parent/'meshoptimizer/src'
    if not (mo/'vcacheoptimizer.cpp').exists():raise RuntimeError('Missing .work/meshoptimizer v0.22')
    p=dx/'dxvk/dxvk_context.h'
    s=p.read_text(encoding='utf8')
    a='    VkDescriptorSet m_gpSet = VK_NULL_HANDLE;'
    p.write_bytes(('#include <vector>\n#include <cstring>\n'+once(s,a,header('nv_w_sets.h')+a)).encode())
    p=dx/'dxvk/dxvk_context.cpp'
    s=p.read_text(encoding='utf8')
    s=once(s,'    m_cmd->beginRecording();','    m_cmd->beginRecording();\n    if(!++w_recording){w_sets.clear();++w_recording;}')
    s=once(s,'namespace dxvk {','''extern "C" {
unsigned nv_w_dx_flags;
static unsigned w_dx[5];
void nv_w_dx_add(unsigned i,unsigned n){__atomic_fetch_add(w_dx+i,n,__ATOMIC_RELAXED);}
void nv_w_dx_take(unsigned *out){
    for(unsigned i=0;i<5;i++)out[i]=__atomic_exchange_n(w_dx+i,0,__ATOMIC_RELAXED);
}
}
namespace dxvk {
  void DxvkContext::w_note(unsigned i){nv_w_dx_add(i,1);}''')
    a=s.index('      set = allocateDescriptorSet(layout->descriptorSetLayout());')
    b=s.index('    } else {',a)
    s=s[:a]+'''      auto create = [&](){
        auto fresh=allocateDescriptorSet(layout->descriptorSetLayout());
        m_cmd->updateDescriptorSetWithTemplate(fresh,layout->descriptorTemplate(),descriptors.data());
        return fresh;
      };
      set=(__atomic_load_n(&nv_w_dx_flags,__ATOMIC_RELAXED)&1)
          ?w_select(layout,descriptors,create):create();
'''+s[b:]
    p.write_bytes(s.encode())
    p=dx/'d3d9/d3d9_common_buffer.h'
    s=p.read_text(encoding='utf8')
    a='    D3D9CommonBuffer('
    s=once(s,a,'    DxvkBufferSlice w_optimized;\n    bool w_attempted=false;\n'+a)
    p.write_bytes(s.encode())
    p=dx/'d3d9/d3d9_device.cpp'
    s=p.read_text(encoding='utf8')
    s=once(s,'    pResource->IncrementLockCount();','''    if(!(Flags&D3DLOCK_READONLY)){
      pResource->w_optimized=DxvkBufferSlice();
      pResource->w_attempted=false;
    }
    pResource->IncrementLockCount();''')
    a=s.index('  HRESULT STDMETHODCALLTYPE D3D9DeviceEx::DrawIndexedPrimitive(')
    b=s.index('  HRESULT STDMETHODCALLTYPE D3D9DeviceEx::DrawPrimitiveUP(',a)
    draw=once(s[a:b],'    EmitCs([this,',header('nv_w_mesh.h')+'    EmitCs([this,w_new,w_old,')
    draw=once(draw,'      ctx->drawIndexed(','''      if(w_new.defined())ctx->bindIndexBuffer(w_new,VK_INDEX_TYPE_UINT16);
      ctx->drawIndexed(''')
    draw=once(draw,'        cBaseVertexIndex, 0);','''        cBaseVertexIndex, 0);
      if(w_new.defined())ctx->bindIndexBuffer(w_old,VK_INDEX_TYPE_UINT16);''')
    p.write_bytes((f'#include "{mo.resolve().as_posix()}/vcacheoptimizer.cpp"\n'+
        'extern "C" unsigned nv_w_dx_flags;\nextern "C" void nv_w_dx_add(unsigned,unsigned);\n'+s[:a]+draw+s[b:]).encode())

# Only closed x87 sequences with a single scratch slot, no jumps or calls.
FP=re.compile(r'^    fpush\(c, (?P<src>\(double\)MF32\([^;\n]+\))\);\n'
              r'(?P<ops>(?:    ST\(0\) = ST\(0\) [*+\-] \(double\)MF32\([^;\n]+\);\n){1,4})'
              r'    (?P<dst>MF32\([^;\n]+\)) = \(float\)ST\(0\); fpop\(c\);$',re.M)
def fold(m):
    if 'ST(' in m['src']+m['dst'] or '++' in m[0]:return m[0]
    return ('    if(W_ON(16)){\n        double w_x='+m['src']+';\n'+
            m['ops'].replace('ST(0)','w_x')+'        ST(7)=w_x; '+m['dst']+
            '=(float)w_x;\n    }else{\n'+m[0]+'\n    }')
def generated(s,n):
    a='#include "lift_prelude.h"'
    s=once(s,a,'#define LB_STRICT_ORDER 1\n'+a+'\n'+header('nv_w_gen.h'))
    sig='static const FnEntry *ic_; const FnEntry *e_ = __atomic_load_n(&ic_, __ATOMIC_RELAXED);'
    tail='else rt_call_ic(c, t_, &ic_);'
    assert s.count(sig)==s.count(tail)
    ic=s.count(sig)
    s=s.replace(sig,'static WCache w_site; const FnEntry *e_ = __atomic_load_n(w_site.slots, __ATOMIC_RELAXED);').replace(tail,'else w_lookup(c,t_,&w_site);')
    # f_416870 uses eax,ecx,edx,esp,ebp only. Dead guest registers stay local.
    call='SPILL(); f_416870(c); RELOAD();'
    compact='''if(W_ON(2)){
        c->r[0]=eax;c->r[1]=ecx;c->r[2]=edx;c->r[4]=esp;c->r[5]=ebp;
        f_416870(c);
        eax=c->r[0];ecx=c->r[1];edx=c->r[2];esp=c->r[4];ebp=c->r[5];
    }else{'''+call+'''}'''
    spills=s.count(call)
    s=s.replace(call,compact)
    s,fps=FP.subn(fold,s)
    print('W',n,'IC',ic,'SPILL',spills,'x87',fps,flush=True)
    if n in (1,35):
        addr='439E90' if n==1 else 'A7FDD0'
        sig='void f_'+addr+'(CPU *c) {'
        s=once(s,sig,header('nv_w_math.h')+'static void w_original(CPU*);\n'+sig+
            '\n    if(!w_math(c,'+str(int(n==35))+',w_original))w_original(c);\n}\nstatic void w_original(CPU *c) {')
    return s

def guard_startup_and_nav(gen,rt):
    p=rt/'main.c'
    s=p.read_text(encoding='utf8')
    s=once(s,'uint8_t *MEM;',header('nv_w_startlog.h')+'\nuint8_t *MEM;')
    s=once(s,'if (freopen(logp, "w", stderr)) setvbuf(stderr, NULL, _IOLBF, 0);','nv_open_log(logp);')
    p.write_bytes(s.encode())
    p=gen/'exe_14.c'
    s=p.read_text(encoding='utf8')
    call='    esp -= 4; M32(esp) = 0x69AD0Fu; SPILL(); f_68F320(c); RELOAD();'
    s=once(s,call,'''    /* A missing high-level navigation entry is an unresolved mesh.
       Use the normal disabled branch, preserving the caller's cleanup. */
    if(ecx<0x10000u || ecx>UINT32_MAX-0x57u || (ecx&3u)){
        static unsigned skipped;
        unsigned n=__atomic_add_fetch(&skipped,1,__ATOMIC_RELAXED);
        if(!(n&(n-1)))LOG("FNV nav: skipped invalid NavMeshInfo %08x caller=%08x count=%u",ecx,M32(ebp+4),n);
        eax=0;
        goto L_69AD16;
    }
'''+call)
    get='    esp -= 4; M32(esp) = 0x6A6E34u; SPILL(); f_6A7AD0(c); RELOAD();\n'
    read='    ecx = (uint32_t)(TL32((uint32_t)(eax)));'
    s=once(s,get+read,get+'    ecx = eax>=0x10000u && eax<=UINT32_MAX-3u && !(eax&3u) ? TL32(eax) : 0;')
    p.write_bytes(s.encode())


def patch(tree):
    rt=tree/'Skyrim_Android/runtime'
    gen=tree/'gen'
    src=(gen/'exe_00.c').read_text(encoding='utf8')
    fn=src.split('void f_416870(CPU *c) {',1)[1].split('\n}',1)[0]
    if re.search(r'\b(ebx|esi|edi)\b|rt_call|f_[0-9A-F]+\(c\)',fn.split('L_416870:',1)[1]):
        raise ValueError('416870 register contract changed')
    guard_startup_and_nav(gen,rt)
    graphics(tree)
    for n in UNITS:
        p=gen/f'exe_{n:02}.c'
        p.write_bytes(generated(p.read_text(encoding='utf8'),n).encode())
    p=rt/'kernel32.c'
    s=p.read_text(encoding='utf8')
    s=once(s,'int nv_u_mode;',header('nv_w_stats.h')+'int nv_u_mode;')
    s=once(s,'int v=q_mode && !strcmp(q_mode,"V");','''int w=q_mode && !strcmp(q_mode,"W");
    nv_w_init(w);
    int v=w || (q_mode && !strcmp(q_mode,"V"));''')
    s=once(s,'|| !strcmp(mode,"V")','|| !strcmp(mode,"V") || !strcmp(mode,"W")')
    s=once(s,"==3?'V':","==3?(nv_w_selected?'W':'V'):")
    s=once(s,"if(mode!='V' &&","if(mode!='W' && mode!='V' &&")
    s=once(s,"if(mode=='V'){","if(mode=='W'||mode=='V'){")
    s=once(s,'    unsigned v[23];nv_u_take(v);','    if(mode==\'W\')nv_w_report(dir,session,window);\n    unsigned v[23];nv_u_take(v);')
    p.write_bytes(s.encode())
    p=rt/'nv_experiment.h'
    s=once(p.read_text(encoding='utf8'),"*p<='V'","*p<='W'")
    p.write_bytes(once(s,"||mode()=='V'","||mode()=='V'||mode()=='W'").encode())
    runpy.run_path(str(HERE/'phase012.py'))['patch'](tree)

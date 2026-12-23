"""Apply after bridge generation, guard-runtime, math and NI trace. Reversible."""
from pathlib import Path
import argparse,re
methods={
 'SetRenderState':('RENDER','ARG(1),0','ARG(2)'),
 'SetSamplerState':('SAMPLER','ARG(1),ARG(2)','ARG(3)'),
 'SetTextureStageState':('STAGE','ARG(1),ARG(2)','ARG(3)'),
 'SetTexture':('TEX','ARG(1),0','ARG(2)'),
 'SetVertexShader':('VS','0,0','ARG(1)'),
 'SetPixelShader':('PS','0,0','ARG(1)'),
 'SetTransform':('TRANSFORM','ARG(1),0',''),
 'SetVertexShaderConstantF':('VCONST','ARG(1),ARG(3)',''),
 'SetPixelShaderConstantF':('PCONST','ARG(1),ARG(3)',''),
 'DrawIndexedPrimitive':('DRAW','',''),
 'DrawPrimitive':('DRAW','','')}
def block(body):
    return '/* WP_BEGIN */\n'+body+'\n/* WP_END */\n'
def once(s,a,b):
    if s.count(a)!=1:raise ValueError(a)
    return s.replace(a,b)
def game(s,name,kind):
    fn='void f_'+name+'(CPU *c) {'
    if kind=='NODE':
        body='''    if (!wp.active) { wp_body_NAME(c); return; }
    if (wp.depth++) {
        ++wp.stats[WP_NODE].calls;
        wp_body_NAME(c);
    } else {
        uint64_t t=wp_start(WP_NODE);
        wp_body_NAME(c);
        wp_end(WP_NODE,t);
    }
    --wp.depth;'''
    else:
        body='''    if (!wp.active) { wp_body_NAME(c); return; }
    wp_composition(c);
    uint64_t t=wp_start(WP_COMPOSE);
    wp_body_NAME(c);
    wp_end(WP_COMPOSE,t);'''
    # Keep original function text intact between reversible macro boundaries.
    i=s.index(fn)
    j=s.index('\n}',i)+2
    wrapper='static void wp_body_'+name+'(CPU *c);\n'+fn+'\n'+body.replace('NAME',name)+'\n}\n#define f_'+name+' wp_body_'+name
    return s[:i]+block(wrapper)+s[i:j]+'\n'+block('#undef f_'+name)+s[j+1:]
def bridge(s):
    for method,(kind,key,value) in methods.items():
        i=s.index('static void B_IDirect3DDevice9_'+method+'(CPU *c) {\n')
        j=s.index('\n}',i)
        b=s.index('\n',i)+1
        e=s.index('    RET((uint32_t)r,',b,j)
        k='WP_'+kind
        before='    uint64_t wp_t = wp.active ? wp_start('+k+') : 0;'
        after='    if (wp.active) {\n        wp_end('+k+',wp_t);\n'
        after+='        if (FAILED(r)) ++wp.stats['+k+'].failed;\n'
        if key:
            after+='        else {\n'
            if value:
                after+='            uint32_t value='+value+';\n'
                data='&value,4'
            else:
                length='64' if kind=='TRANSFORM' else '(ARG(3)<=16 ? 16u*ARG(3) : 0u)'
                data='GPTR(ARG(2)),'+length
            if kind=='VCONST':
                after+='            nv_vs::observe(wp.frame,ARG(0),ARG(1),ARG(3),GPTR(ARG(2)));\n'
            after+='            wp_compare('+k+',ARG(0),'+key+','+data+');\n        }\n'
        s=s[:b]+block(before)+s[b:e]+block(after+'    }')+s[e:]
    return caches(s,False)

def caches(s,experiment):
    for iface in ('Device','SwapChain'):
        sym='B_IDirect3D'+iface+'9_Present'
        line='    '+sym+',\n'
        decl='void '+sym+'(CPU *c);\n'
        code=('nv_experiment::present(); ' if experiment else
              'wp_frame(); nv_sampler::present(); nv_vcache::present(); if (!wp.frames) nv_vs::report(); ')
        wrapper='static void wp_'+sym+'(CPU *c) { '
        if experiment:
            wrapper+='if (nv_experiment::mode()==\'A\') { '+code+sym+'(c); return; } '
        s=once(s,decl,decl+block(wrapper+'nv_sampler::Fence fence; '+code+sym+'(c); }'))
        s=once(s,line,block('#define '+sym+' wp_'+sym)+line+block('#undef '+sym))
    # Wrap only the generated dispatch lines; preserve every original line for --remove.
    for method,extra in [('Device9_BeginStateBlock',1),('Device9_EndStateBlock',2),('StateBlock9_Apply',0)]:
        i=s.index('static void B_IDirect3D'+method+'(CPU *c) {\n')
        b=s.index('\n',i)+1
        j=s.index('\n}',i)
        e=s.index('    RET(',b,j)
        if extra:
            s=s[:e]+block('    if (SUCCEEDED(r)) nv_sampler::recording.store('+str(2-extra)+'u);')+s[e:]
        s=s[:b]+block('    nv_sampler::Fence nv_fence;')+s[b:]
    for name in ['B_IDirect3DDevice9_Reset','B_IDirect3D9_CreateDevice']:
        decl='void '+name+'(CPU *c);\n'
        line='    '+name+',\n'
        s=once(s,decl,decl+block('static void wp_'+name+'(CPU *c) { nv_sampler::Fence fence; '+name+'(c); }'))
        s=once(s,line,block('#define '+name+' wp_'+name)+line+block('#undef '+name))
    line='    auto r = bridge_call(self, &IDirect3DDevice9::SetSamplerState, ARG(1), ARG(2), ARG(3));\n'
    s=once(s,line,block('    auto submit = [&]() {')+line+block('''        return r;
    };
    auto r=nv_sampler::set(self,ARG(1),ARG(2),ARG(3),g_d3d_trace,submit,
        [&](uint32_t *out){
            DWORD actual=0;
            HRESULT hr=self->GetSamplerState(ARG(1),(D3DSAMPLERSTATETYPE)ARG(2),&actual);
            *out=actual;
            return SUCCEEDED(hr);
        });'''))
    line='    auto r = bridge_call(self, &IDirect3DDevice9::SetVertexShaderConstantF, ARG(1), GPTR(ARG(2)), ARG(3));\n'
    s=once(s,line,block('#if 0')+line+block('''#endif
    const unsigned base=ARG(1), count=ARG(3);
    auto r=nv_vcache::set(self,base,count,GPTR(ARG(2)),g_d3d_trace,
        [&](const void *data){
            return bridge_call(self,&IDirect3DDevice9::SetVertexShaderConstantF,
                               base,static_cast<const float*>(data),count);
        },
        [&](float *out){return SUCCEEDED(self->GetVertexShaderConstantF(base,out,count));});'''))
    if experiment:
        line='    auto r = bridge_call(self, &IDirect3DDevice9::SetPixelShaderConstantF, ARG(1), GPTR(ARG(2)), ARG(3));\n'
        replacement="""#endif
    const unsigned base=ARG(1), count=ARG(3);
    auto r=nv_vcache::set<true>(self,base,count,GPTR(ARG(2)),g_d3d_trace,
        [&](const void *data){
            return bridge_call(self,&IDirect3DDevice9::SetPixelShaderConstantF,
                               base,static_cast<const float*>(data),count);
        },
        [&](float *out){return SUCCEEDED(self->GetPixelShaderConstantF(base,out,count));});"""
        s=once(s,line,block('#if 0')+line+block(replacement))
    return s

def light_counts(s):
    start=s.index('void f_B7C850(CPU *c) {')
    end=s.index('\n}',start)
    body=s[start:end]
    if body.count('return;')!=1 or body.count('0xB7C8AEu; SPILL()')!=1:
        raise ValueError('Unexpected B7C850 layout')
    body=once(body,'L_B7C850:\n',block('    unsigned light_writes=1;')+'L_B7C850:\n')
    pos=body.rindex('\n',0,body.index('0xB7C9EBu; SPILL()'))+1
    body=body[:pos]+block('    ++light_writes;')+body[pos:]
    tail='    esp += 12; SPILL(); return;'
    body=once(body,tail,block('    fnv_light_update(light_writes);')+tail)
    return s[:start]+block('extern void fnv_light_update(unsigned);')+body+s[end:]

def navigation(s):
    # Reversible edits, confined to the verified generated translation unit.
    decl = """extern unsigned fnv_nav_begin(unsigned);
extern void fnv_nav_end(unsigned);
extern void fnv_nav_skip(unsigned char *,unsigned,unsigned,unsigned,unsigned);
extern unsigned long long fnv_nav_clock(void);
extern void fnv_nav_cost(unsigned,unsigned long long);
extern void fnv_nav_scan(unsigned,unsigned);"""
    for kind,name in enumerate(('6D0900','6F3D90','6E9FC0')):
        fn='void f_'+name+'(CPU *c) {'
        i=s.index(fn)
        j=s.index('\n}',i)+2
        body='static void nv_body_'+name+'(CPU *c);\n'+fn+'\n'
        if not kind:
            body+='    unsigned prior=fnv_nav_begin(M32(c->r[4]+4u));\n'
        body+='    unsigned long long start=fnv_nav_clock();\n    nv_body_'+name+'(c);\n'
        body+='    fnv_nav_cost('+str(kind)+',start);\n'
        if not kind:
            body+='    fnv_nav_end(prior);\n'
        body+='}\n#define f_'+name+' nv_body_'+name
        s=s[:i]+block(body)+s[i:j]+'\n'+block('#undef f_'+name)+s[j+1:]
    i=s.index('void f_6F36D0(CPU *c) {')
    j=s.index('\n}',i)
    body=s[i:j]
    if body.count('f_568E50(c);')!=11 or body.count('return;')!=1:
        raise ValueError('Unexpected door search')
    body=once(body,'L_6F36D0:\n',block('    unsigned nv_doors=0, nv_queries=0;')+'L_6F36D0:\n')
    def inject(code,site,reg,door,dest,extra):
        pos=code.index('0x'+site+'u; SPILL();')
        pos=code.index('\n',pos)+1
        guard=extra+f"""    if ({reg}<0x10000u || {reg}>0xffffffc0u || ({reg}&3u)) {{
        fnv_nav_skip(MEM,0x{site}u,M32(ebp-16u),{door},{reg});
        goto L_{dest};
    }}"""
        return code[:pos]+block(guard)+code[pos:]
    body=inject(body,'6F37A5','eax','0','6F3773','    ++nv_doors;\n')
    before='    esp -= 4; M32(esp) = 0x6F37B2u; SPILL(); f_440DA0(c); RELOAD();'
    body=once(body,before,block("""    if (ecx<0x10000u || ecx>0xffffff00u || (ecx&3u)) {
        fnv_nav_skip(MEM,0x6F37A9u,M32(ebp-16u),ecx,ecx);
        goto L_6F3773;
    }""")+before)
    for site in ('6F37C3','6F37D6','6F37ED','6F382E','6F3848','6F385B',
                 '6F39F7','6F3A3D','6F3A61','6F3A89','6F3AAF'):
        if '0x'+site+'u; SPILL(); f_568E50(c); RELOAD();' not in body:
            raise ValueError(site)
        # After DoorAccessData construction the original destructor is mandatory.
        dest='6F3AD8' if site>'6F387E' else '6F3773'
        body=inject(body,site,'eax','M32(ebp-24u)',dest,'    ++nv_queries;\n')
    body=once(body,'L_6F3AEC:\n','L_6F3AEC:\n'+block('    fnv_nav_scan(nv_doors,nv_queries);'))
    return block(decl)+s[:i]+body+s[j:]

def standard_profile(body):
    # Return addresses in B98E80, cross-checked with DrawGeometryPass.
    groups = (
        'B98ED5', 'B98F05 B98F3E B98F48 B98F81', 'B98FD9', 'B98FE3',
        'B98F31 B98F74 B98FA9 B9900E', 'B98F19 B98F5C B98F95 B9903E',
        'B98FCA B99087', 'B99063', 'B98FFA B9904F', 'B99099','B990AA','B990B7')
    sites={site:i for i,group in enumerate(groups) for site in group.split()}
    out=[]
    for line in body.splitlines(keepends=True):
        m=re.search(r'M32\(esp\) = 0x([0-9A-F]+)u; SPILL\(\);',line)
        if not m:
            out.append(line)
            continue
        kind=sites.pop(m[1])
        if m[1]=='B98FE3':
            if 'uint32_t t_ = eax;' not in line:raise ValueError('PrepareB target')
            out.append(block('    fnv_matrix_target(eax);'))
        out.extend([block('    if(g_profile)g_start=fnv_std_clock();'),line,
                    block(f'    if(g_profile)fnv_std_end({kind},g_start);')])
    if sites:raise ValueError(sites)
    out.insert(1,block('    unsigned g_profile=fnv_std_stages();\n    unsigned long long g_start=0;'))
    return ''.join(out)

def standard_bridge(s):
    groups=('SetVertexShaderConstantF','SetPixelShaderConstantF',
            'SetRenderState SetSamplerState SetTextureStageState SetTransform',
            'SetTexture SetVertexShader SetPixelShader',
            'SetStreamSource SetIndices SetVertexDeclaration SetFVF',
            'DrawPrimitive DrawIndexedPrimitive')
    for kind,methods in enumerate(groups,12):
        for method in methods.split():
            anchor='static void B_IDirect3DDevice9_'+method+'(CPU *c) {\n'
            s=once(s,anchor,anchor+block(f'    nv_standard::Bridge g_bridge({kind});'))
    return s

def render_profile(s,geometry):
    decl="""extern unsigned long long fnv_render_begin(unsigned);
extern void fnv_render_end(unsigned,unsigned long long);
extern void fnv_render_event(unsigned);
extern unsigned fnv_std_enter(void);
extern unsigned fnv_std_stages(void);
extern void fnv_std_leave(unsigned);
extern unsigned long long fnv_std_clock(void);
extern void fnv_std_end(unsigned,unsigned long long);"""
    targets=(('E71FE0',0),('E74840',1),('E6FBB0',5)) if geometry else (
        ('B994F0',2),('B98E80',3),('B99110',4))
    for name,kind in targets:
        fn='void f_'+name+'(CPU *c) {'
        if s.count(fn)!=1:raise ValueError(fn)
        i=s.index(fn)
        j=s.index('\n}',i)+2
        original=s[i:j]
        if name=='B98E80':
            original=standard_profile(original)
        if name=='E71FE0':
            for event,label in enumerate(('E7202D','E72037')):
                anchor='L_'+label+':\n'
                original=once(original,anchor,anchor+block(f'    fnv_render_event({event});'))
        if name=='E74840':
            for event,site in enumerate(('E7497D','E749E8','E74A1A'),2):
                line,=[l for l in original.splitlines() if '0x'+site+'u; SPILL();' in l]
                original=once(original,line,block(f'    fnv_render_event({event});')+line)
        wrapper=f"""static void nv_render_{name}(CPU *c);
{fn}
    unsigned long long start=fnv_render_begin({kind});
    nv_render_{name}(c);
    if(start)fnv_render_end({kind},start);
}}
#define f_{name} nv_render_{name}"""
        if name=='B98E80':
            wrapper=wrapper.replace('    unsigned long long start=', '    unsigned prev=fnv_std_enter();\n    unsigned long long start=')
            wrapper=wrapper.replace('start);', 'start);\n    fnv_std_leave(prev);')
        s=s[:i]+block(wrapper)+original+'\n'+block('#undef f_'+name)+s[j+1:]
    return block(decl)+s

def matrix_calls(s,site,name,kind,count):
    anchor='#include "lift_prelude.h"\n'
    if kind<3:s=once(s,anchor,anchor+block('extern void fnv_matrix_call(CPU *, GuestFn, unsigned);\nextern void fnv_matrix_target(unsigned);'))
    line=f'    esp -= 4; M32(esp) = 0x{site}u; SPILL(); f_{name}(c); RELOAD();\n'
    if s.count(line)!=count:raise ValueError(site)
    # Keep the original line intact for --remove. BBF02E has two lifted copies.
    return s.replace(line,block(f'#define f_{name}(cpu) fnv_matrix_call(cpu, f_{name}, {kind})')+line+block(f'#undef f_{name}'))

def projection(s):
    anchor='#include "lift_prelude.h"\n'
    s=once(s,anchor,anchor+block("""extern void fnv_wvp(CPU *, GuestFn);
extern unsigned long long fnv_k_start(unsigned);
extern void fnv_k_end(unsigned,unsigned long long);"""))
    # Caller return addresses in exe_40. Braces keep timers local to a call.
    sites="B7DB60 B7DE8E B7DBB1 B7DC08 B7DE9A B7C7A4 B7C83D B7DCE4 B7DD1F B78C47 B78D11 B78D20 B7901E".split()
    for i,site in enumerate(sites):
        lines=[x for x in s.splitlines(True) if f'0x{site}u; SPILL();' in x]
        if len(lines)!=(2 if site=='B7901E' else 1):raise ValueError(site)
        for line in set(lines):
            s=s.replace(line,block(f'    {{ unsigned long long k_t=fnv_k_start({i});')+
                        line+block(f'    if(k_t)fnv_k_end({i},k_t); }}'))
    line='    esp -= 4; M32(esp) = 0xB7C785u; SPILL(); f_EE6DFE(c); RELOAD();\n'
    return once(s,line,block('#define f_EE6DFE(cpu) fnv_wvp(cpu, f_EE6DFE)')+
                line+block('#undef f_EE6DFE'))

def paired_bindings(s):
    # Preserve the generated path for A-L and for full D3D trace.
    for method,kind,arg in [('SetStreamSource','Stream',2),('SetIndices','Indices',1),
                            ('SetVertexDeclaration','Declaration',1),('SetFVF','FVF',0),
                            ('SetTexture','Texture',2),('SetVertexShader','VS',1),
                            ('SetPixelShader','PS',1)]:
        anchor=f'static void B_IDirect3DDevice9_{method}(CPU *c) {{\n'
        start=s.index(anchor)+len(anchor)
        body=s[start:s.index('\n}',start)]
        call=next(x for x in body.splitlines() if 'auto r = bridge_call(' in x)
        ret=next(x for x in body.splitlines() if 'RET(' in x)
        if body.count('com_host(')!=1+int(bool(arg)) or 'Device9::'+method+',' not in call:
            raise ValueError(method)
        if arg:
            host=f'com_host(ARG({arg}))'
            if call.count(host)!=1:raise ValueError(method)
            call=call.replace(host,'p.resource')
        res=f'ARG({arg})' if arg else '0u'
        args=',ARG(1),ARG(3),ARG(4)' if kind=='Stream' else ''
        value='p.key=ARG(1);' if not arg else ''
        fast=''
        if kind in ('Stream','Indices'):
            if kind=='Stream':
                check="""IDirect3DVertexBuffer9 *actual=nullptr;
            UINT offset=0,stride=0;
            auto hr=self->GetStreamSource(ARG(1),&actual,&offset,&stride);
            bool same=SUCCEEDED(hr) && actual==p.resource && offset==ARG(3) && stride==ARG(4);"""
            else:
                check="""IDirect3DIndexBuffer9 *actual=nullptr;
            auto hr=self->GetIndices(&actual);
            bool same=SUCCEEDED(hr) && actual==p.resource;"""
            fast=f"""nv_pairs::Transaction tx;
        if(nv_pairs::skip(tx,nv_pairs::{kind},p,stamp,[&](){{
            {check}
            if(actual)actual->Release();
            return same;
        }}{args})){{
            nv_pairs::observe(nv_pairs::{kind},p,stamp,true,true{args});
            {ret.strip().replace('(uint32_t)r','0u')}
        }}"""
            if '(uint32_t)r' not in ret:raise ValueError(ret)
        patch=f"""    if(nv_experiment::mode()>='M' && !g_d3d_trace){{
        const unsigned device=ARG(0), resource={res};
        auto p=nv_pairs::resolve(device,resource);
        {value}
        auto *self=static_cast<IDirect3DDevice9*>(p.device);
        if(nv_experiment::lean()){{
        {call}
        {ret}
        }}
        const auto stamp=nv_pairs::begin(nv_pairs::{kind});
        {fast}
    {call}
        nv_pairs::observe(nv_pairs::{kind},p,stamp,device && resource,
            SUCCEEDED(r) && self && (!resource || p.resource){args});
    {ret}
    }}
    nv_pairs::Fence n_trace_fence;"""
        s=once(s,anchor,anchor+block(patch))
    for method in ('DrawPrimitiveUP','DrawIndexedPrimitiveUP','SetStreamSourceFreq'):
        anchor=f'static void B_IDirect3DDevice9_{method}(CPU *c) {{\n'
        s=once(s,anchor,anchor+block('    nv_pairs::Fence n_fence;'))
    return s.replace('nv_sampler::Fence fence;', 'nv_pairs::Fence n_fence; nv_sampler::Fence fence;').replace('nv_sampler::Fence nv_fence;', 'nv_pairs::Fence n_fence; nv_sampler::Fence nv_fence;')

def light_queue(s):
    decl="""extern void nv_light_enqueue(unsigned,unsigned,unsigned,unsigned);
extern void nv_light_event(unsigned,unsigned,unsigned,unsigned);
extern int nv_light_wrapper(unsigned,unsigned);"""
    anchor='#include "lift_prelude.h"\n'
    s=once(s,anchor,anchor+block(decl))
    # Addresses are return PCs of AddTail, including overlapping lifted bodies.
    for site,op,reg,count in [('B5CA1D',0,'ebp',1),('B5CCAF',0,'ebp',1),
                              ('B5D2C3',1,'ebx',2),('B5D01E',2,'esi',2),('B5D1F8',2,'edi',1)]:
        line=f'    esp -= 4; M32(esp) = 0x{site}u; SPILL(); f_A5A310(c); RELOAD();\n'
        if s.count(line)!=count:raise ValueError(site)
        s=s.replace(line,block(f'    nv_light_enqueue({op},0x{site},{reg},M32(esp));')+line)
    # Reject malformed scene wrappers before the original +110/+F8 reads.
    for label,reg,skip in [('B5B31D','esi','B5B342'),('B5B37D','esi','B5B3A2'),
                           ('B5B3C3','edi','B5B3E8'),('B5DB9D','esi','B5DBEA'),
                           ('B5DC30','esi','B5DC7D'),('B5DCBE','esi','B5DD0B')]:
        anchor=f'L_{label}:\n'
        s=once(s,anchor,anchor+block(f'    if (!nv_light_wrapper(0x{label},{reg})) goto L_{skip};'))
    for label,op,skip in [('B5FDAB',3,'B5FDC3'),('B5FDDC',4,'B5FDF4'),('B5FE15',5,'B5FEDC')]:
        anchor=f'L_{label}:\n'
        s=once(s,anchor,anchor+block(f'    nv_light_event({op},0x{label},ebp,eax);\n    if (!nv_light_wrapper(0x{label},eax)) goto L_{skip};'))
    for label,op,args in [('B5FD60',10,'ecx,0'),('B5DAC0',6,'M32(esp+8),M32(esp+4)')]:
        anchor=f'L_{label}:\n'
        s=once(s,anchor,anchor+block(f'    nv_light_event({op},0x{label},{args});'))
    return s

def apply(gen,rt,remove,experiment=False):
    header=Path(__file__).with_name('nv_work.h').read_bytes()
    edits={}
    for p in (gen/'exe_11.c',gen/'exe_15.c',gen/'exe_35.c',gen/'exe_34.c',gen/'exe_39.c',gen/'exe_40.c',gen/'exe_41.c',gen/'exe_56.c',rt/'d3d9_bridge_gen.cpp',rt/'d3d9_bridge.cpp',rt/'kernel32.c'):
        data=p.read_bytes()
        nl=b'\r\n' if b'\r\n' in data else b'\n'
        s=re.sub(r'(?ms)^/\* WP_BEGIN \*/\n.*?^/\* WP_END \*/\n','',data.replace(nl,b'\n').decode())
        if 'WP_BEGIN' in s or 'WP_END' in s:raise ValueError(p)
        if p.name=='kernel32.c':
            if experiment and not remove:
                anchor='void nv_affinity_register(void) {\n'
                s=once(s,anchor,block(Path(__file__).with_name('nv_threads.h').read_text())+anchor)
                s=once(s,anchor,anchor+block('    const char *q_mode=getenv("FNV_CACHE_MODE");\n    nv_s_owner=__builtin_thread_pointer();\n    int selected=!q_mode?0:!strcmp(q_mode,"S")?3:!strcmp(q_mode,"R")?2:!strcmp(q_mode,"Q");\n    __atomic_store_n(&nv_q_enabled,selected,__ATOMIC_RELEASE);'))
                anchor='            nv_android_schedule = 1;\n'
                s=once(s,anchor,anchor+block("""            const char *mode=getenv("FNV_CACHE_MODE");
            if (mode && (!strcmp(mode,"P") || !strcmp(mode,"Q") || !strcmp(mode,"R") || !strcmp(mode,"S")))
                __atomic_store_n(&nv_p_main,gettid(),__ATOMIC_RELEASE);"""))
                anchor='    t_preset_tid = t->tid;\n    rt_thread_init(c);\n'
                s=once(s,anchor,anchor+block('    nv_p_register(t->start);'))
                for anchor in ('    t->exit_code = rt_invoke(c, t->start, 1, args);\n','SHIM(ExitThread) {\n'):
                    s=once(s,anchor,anchor+block('    if (__atomic_load_n(&nv_p_main,__ATOMIC_ACQUIRE)) nv_p_unregister(NULL);'))
        elif p.name=='d3d9_bridge.cpp':
            if experiment and not remove:
                anchor='void *com_host(uint32_t g) {\n'
                s=once(s,anchor,block('#define NV_PAIR_REGISTRY\n#include "nv_pairs.h"\n#undef NV_PAIR_REGISTRY')+anchor)
        elif p.name=='exe_35.c':
            if experiment and not remove:
                line,=[l for l in s.splitlines(True) if '0xAA64E0u; SPILL();' in l]
                assert 't_ = eax;' in line
                s=once(s,line,block('    { extern void nv_q_dispatch(unsigned); nv_q_dispatch(eax); }')+line)
        elif p.name=='exe_15.c':
            if experiment and not remove:
                s=navigation(s)
        elif p.name=='exe_39.c':
            if experiment and not remove:
                s=light_queue(s)
        elif p.name=='exe_40.c':
            if experiment and not remove:
                s=matrix_calls(render_profile(light_counts(s),False),'B7DB4D','C4C2D0',0,1)
                # B7E089 also occurs in an overlapping lifted function.
                for kind,(site,count) in enumerate((('B7DE82',1),('B7DF75',1),('B7E089',2),('B7E242',1)),3):
                    s=matrix_calls(s,site,'C4C2D0',kind,count)
                s=projection(s)
                helper=Path(__file__).with_name('nv_q.h').read_text()
                i=s.index('void f_B70820(CPU *c) {')
                j=s.index('\n}',i)
                body=s[i:j]
                for site,offset in [('B70953',19),('B70AE9',11)]:
                    line=f'    esp -= 4; M32(esp) = 0x{site}u; SPILL(); f_4E20C0(c); RELOAD();\n'
                    body=once(body,line,block('    { unsigned q=q_light(esp,'+str(offset)+',&eax,&ecx,&edx); if(q!=1) {')+line+block('    if(q==2) q_light_check(esp,eax,ecx,edx); } }'))
                s=s[:i]+block('#define NV_Q_LIGHT\n'+helper)+body+s[j:]
        elif p.name=='exe_41.c':
            if experiment and not remove:
                s=matrix_calls(s,'BBF02E','C4C2D0',1,2)
                i=s.index('void f_B9DAE0(CPU *c) {')
                j=s.index('\n}',i)+3
                helper=Path(__file__).with_name('nv_light_radius.h').read_text()
                s=s[:i]+block(helper+'\n#if 0')+s[i:j]+block('#endif')+s[j:]
        elif p.name=='exe_56.c':
            if experiment and not remove:
                s=matrix_calls(render_profile(s,True),'E6FBD4','B71A40',2,1)
                helper=Path(__file__).with_name('nv_q.h').read_text()
                helper=once(helper,'#include "nv_s.h"',Path(__file__).with_name('nv_s.h').read_text())
                a=s.index('void f_E890C0(CPU *c) {')
                b=s.index('\n}',a)+3
                s=s[:a]+block('#define f_E890C0 s_original_sampler')+s[a:b]+block('#undef f_E890C0')+s[b:]
                i=s.index('void f_E7DE90(CPU *c) {')
                j=s.index('\n}',i)+3
                s=s[:i]+block('#define NV_FULL_TEXTURE\n#define NV_Q_TEXTURE\n'+helper+'\n#define f_E7DE90 q_original_texture\n#define f_E890C0 s_original_sampler')+s[i:j]+block('#undef f_E7DE90\n#undef f_E890C0')+s[j:]
        elif experiment and not remove:
            if p.suffix=='.cpp':
                anchor='#include "d3d9_bridge.h"\n'
                s=once(caches(s,True),anchor,anchor+block('#define NV_THREAD_PROFILE\n#include "nv_experiment.h"'))
                s=paired_bindings(standard_bridge(s))
                for filename in ('nv_sampler.h','nv_experiment.h','nv_navigation.h','nv_render_profile.h','nv_standard.h','nv_matrix.h','nv_projection.h','nv_pairs.h'):
                    dst=p.parent/filename
                    blob=Path(__file__).with_name(filename).read_bytes()
                    if not dst.exists() or dst.read_bytes()!=blob: edits[dst]=blob
        elif not remove:
            if p.suffix=='.cpp':
                s=bridge(s)
                anchor='#include "d3d9_bridge.h"\n'
            else:
                s=game(s,*({'exe_11.c':('62C250','COMPOSE'),'exe_34.c':('A5DD70','NODE')}[p.name]))
                anchor='#include "lift_prelude.h"\n'
            s=once(s,anchor,anchor+block(('#define WP_OWNER\n' if p.name=='exe_34.c' else '')+'#include "nv_work.h"'))
            if p.suffix=='.cpp':
                s=once(s,anchor,anchor+block('#include "nv_sampler.h"'))
                cache=Path(__file__).with_name('nv_sampler.h').read_bytes()
                dst=p.parent/'nv_sampler.h'
                if not dst.exists() or dst.read_bytes()!=cache: edits[dst]=cache
            h=p.parent/'nv_work.h'
            if not h.exists() or h.read_bytes()!=header: edits[h]=header
        result=s.encode().replace(b'\n',nl)
        if result!=data: edits[p]=result
    for p,data in edits.items():
        tmp=p.with_suffix(p.suffix+'.wp.tmp')
        tmp.write_bytes(data)
        tmp.replace(p)
    print('Changed files:',len(edits))
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('gen',type=Path)
    ap.add_argument('runtime',type=Path)
    ap.add_argument('--remove',action='store_true')
    ap.add_argument('--cache-experiment',action='store_true')
    args=ap.parse_args()
    apply(args.gen,args.runtime,args.remove,args.cache_experiment)

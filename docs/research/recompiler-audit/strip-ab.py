"""Apply to current generated files once after regeneration. Fail closed on drift."""
from pathlib import Path
root=Path(__file__).resolve().parents[2]
gen=root/'new-vegas-local/gen/exe_56.c'
bridge=root/'Skyrim_Android/runtime/d3d9_bridge_gen.cpp'
reg=bridge.with_name('d3d9_bridge.cpp')
files={p:p.read_bytes().decode() for p in (gen,bridge,reg)}
def insert(p,key,new):
    assert files[p].count(key)==1 and new not in files[p],key
    files[p]=files[p].replace(key,new+key)
insert(reg,'void com_register_iface(', 'uint32_t strip_draw_target = 0;\n')
insert(reg,'    g_ifaces[iface].name = name;', '''    if (iface == IFACE_IDirect3DDevice9 && n > 82) strip_draw_target = M32(vt + 328);
''')
insert(bridge,'static void B_IDirect3DDevice9_DrawIndexedPrimitive(CPU *c)',r'''
#include <sys/system_properties.h>
#include <android/log.h>
extern uint32_t strip_draw_target;
static thread_local struct StripStats {
    unsigned frames, indexed, eligible, sent, failed;
    bool on;
} strip;

static void strip_present() {
    if (++strip.frames < 120) return;
    char value[PROP_VALUE_MAX]={};
    __system_property_get("debug.fnv.strip",value);
    bool next=!strcmp(value,"1");
    __android_log_print(ANDROID_LOG_INFO,"FNVStrip",
        "mode=%c frames=120 indexed=%u eligible=%u direct=%u failed=%u next=%c",
        strip.on?'B':'A',strip.indexed,strip.eligible,strip.sent,strip.failed,next?'B':'A');
    strip={};
    strip.on=next;
}

// Never submit twice, including when the device returns an error.
extern "C" int strip_submit(uint32_t device,uint32_t target,uint32_t base,
                            uint32_t vertices,uint32_t count,uint32_t *result) {
    if (!target || target!=strip_draw_target || g_bisect || g_d3d_trace) return 0;
    ++strip.eligible;
    if (!strip.on) return 0;
    uint64_t time=wp.active?wp_start(WP_DRAW):0;
    auto *self=(IDirect3DDevice9*)com_host(device);
    if (!self) return 0;
    auto hr=bridge_call(self,&IDirect3DDevice9::DrawIndexedPrimitive,
                        D3DPT_TRIANGLELIST,(INT)base,0u,vertices,0u,count);
    if (wp.active) {
        wp_end(WP_DRAW,time);
        if (FAILED(hr)) ++wp.stats[WP_DRAW].failed;
    }
    ++strip.sent;
    ++strip.indexed;
    if (FAILED(hr)) ++strip.failed;
    *result=(uint32_t)hr;
    return 1;
}

''')
for name in ('Device','SwapChain'):
    key='static void wp_B_IDirect3D'+name+'9_Present(CPU *c) {'
    assert files[bridge].count(key)==1
    files[bridge]=files[bridge].replace(key,key+' strip_present();')
key='static void B_IDirect3DDevice9_DrawIndexedPrimitive(CPU *c) {'
files[bridge]=files[bridge].replace(key,key+'\n    ++strip.indexed;')
insert(gen,'void f_E74840(CPU *c) {','extern int strip_submit(uint32_t,uint32_t,uint32_t,uint32_t,uint32_t,uint32_t*);\n')
key='L_E749A2:'
assert files[gen].count(key)==1
files[gen]=files[gen].replace(key,key+r'''
    if (TL32(edi+0x48u)==1 && !TL32(edi+0x4cu) && TL32(edi+0x3cu)==4) {
        uint32_t dev=TL32(ebp+0x288u);
        uint32_t method=TL32(TL32(dev)+0x148u);
        uint32_t result;
        if (strip_submit(dev,method,TL32(edi+0x38u),TL32(edi+0x18u),TL32(edi+0x40u),&result)) {
            edx=method;
            M32(esp+0x34u)=1;
            goto L_E74A1A;
        }
    }
''')
for p,data in files.items():p.write_bytes(data.encode())

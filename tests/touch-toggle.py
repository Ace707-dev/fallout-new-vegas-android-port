"""Emit an isolated Android C++ test from the patched touch.cpp. Run in an empty directory."""
from pathlib import Path
import sys

src = Path(sys.argv[1]).read_text(encoding="utf8")
def part(start, end):
    pos = src.index(start)
    return src[pos:src.index(end, pos)]

print(r'''
#define GAME_NEW_VEGAS 1
#define SDL_MAIN_HANDLED
#include <SDL.h>
#include <cassert>
#include <cstdio>
#include <cmath>
#include <string>
const char g_save_dir[] = ".";
int keys, active;
extern "C" int platform_text_input(int toggle) {
    if (toggle == 1) keys ^= 1;
    return keys;
}
extern "C" void bridge_view_rect(float *l,float *t,float *r,float *b) {
    *l=.1f; *r=.9f; *t=0; *b=1;
}
extern "C" void input_set_virtual(uint16_t b, int16_t x,int16_t y,int16_t u,int16_t v,uint8_t l,uint8_t r) {
    active=b||x||y||u||v||l||r;
}
extern "C" void input_set_nintendo(int) {}
''')
print(part("namespace {", "// ---------------------------------------------------------------- drawing"))
print(part("struct Vtx {", "};") + "};")
print(part("void quad(Vtx", "#ifdef GAME_NEW_VEGAS"))
print("int hud_screen_crosshair() { return 0; }")
print("void draw_check(bool on) { float h=720, w=h*g_aspect;")
print(part("    // Keyboard (10)", "    d->DrawPrimitiveUP"))
print(r'''
    assert(n == (on ? 2 + 10 + STICK_COUNT * 2 + NB : 3));
    assert(std::abs((v[0].x+v[1].x)/2 - .22f*h) < .01f);
    assert(std::abs((v[0].y+v[2].y)/2 - .07f*h) < .01f);
    assert(v[7].x-v[6].x > v[8].y-v[6].y);
    if (!on) assert(v[13].x-v[12].x < v[14].y-v[12].y);
}
''')
print(part("static std::string cfg_path()", "static uint32_t guest_str"))
print(part('extern "C" void touch_setup_guest(void)', '#else\n    if (!available()) return;\n    if (FILE *f = fopen(cfg_path()'))
print(r'''
#endif
}
void touch(int id, float x, float y, unsigned type=SDL_FINGERDOWN) {
    SDL_Event e={};
    e.type=type; e.tfinger.fingerId=id; e.tfinger.x=.1f+.8f*x; e.tfinger.y=y;
    touch_handle_event(&e);
}
int main(){
    for(float aspect : {4.f/3,16.f/9,20.f/9}) {
        g_aspect=aspect;
        draw_check(true); draw_check(false);
        float tx=.22f/aspect, kx=.08f/aspect;
        touch(1,kx,.07f); assert(keys);
        touch(2,.27f/aspect,.20f); assert(g_triggers);
        touch(3,.29f/aspect,.74f); assert(g_sticks[0].x!=0);
        touch(4,1-.20f/aspect,.86f); assert(g_buttons && active);
        touch(5,tx,.07f);
        assert(!keys && !active && !enabled() && !g_triggers && !g_buttons && !g_sticks[0].x);
        for (auto &f:g_fingers) assert(!f.used);
        touch(5,tx,.07f,SDL_FINGERMOTION);
        touch(5,tx,.07f,SDL_FINGERUP);
        touch(6,kx,.07f); touch(7,1-.20f/aspect,.86f);
        assert(!keys && !active && !enabled());
        g_touch_on=true; touch_setup_guest(); assert(!enabled());
        touch(8,tx,.07f); assert(enabled() && !active);
        touch(4,1-.20f/aspect,.86f,SDL_FINGERMOTION); assert(!active);
        touch(4,1-.20f/aspect,.86f); assert(active);
        touch(4,1-.20f/aspect,.86f,SDL_FINGERUP); assert(!active);
        g_touch_on=false; touch_setup_guest(); assert(enabled());
    }
    puts("PASS geometry, toggle, multi-touch, keyboard, persistence, letterboxing, 3 aspect ratios");
}
''')

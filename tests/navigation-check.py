"""Emit an Android C++ test using the guards from the generated exe_15.c."""
import re
import sys
from pathlib import Path

source = Path(sys.argv[1]).read_text(encoding="utf-8")
search = source.split("void f_6F36D0(CPU *c) {", 1)[1].split("\n}", 1)[0]
cleanup = search.split("L_6F3AD8:", 1)[1].split("L_6F3AEC:", 1)[0]
assert cleanup.count("f_501E50(c);") == 1 and cleanup.strip().endswith("goto L_6F3773;")
blocks = re.findall(r"/\* WP_BEGIN \*/\n(.*?)/\* WP_END \*/", search, re.S)
guards = [b for b in blocks if "fnv_nav_skip(" in b]
assert len(guards) == 13
assert search.count("f_568E50(c); RELOAD();\n/* WP_BEGIN */\n    ++nv_queries;") == 11
print(r'''
#include <cassert>
#include <cstdint>
#include "nv_navigation.h"
static unsigned memory[0x30000/4];
#define MEM ((unsigned char*)memory)
#define M32(x) memory[(x)/4]
static unsigned check(unsigned site,unsigned bad) {
    unsigned eax=bad,ecx=bad,ebp=0x20000,nv_doors=0,nv_queries=0,cleanup=0;
    M32(ebp-24u)=0x11000;
    switch(site) {
''')
for i, guard in enumerate(guards):
    print("case %d: {" % i, guard, "break;}")
print(r'''
    }
    return 0;
L_6F3AD8: ++cleanup;
L_6F3773: return 1+cleanup;
}
int main() {
    M32(0x1100c)=42;
    assert(nv_navigation::word(MEM,0x11000,12)==42);
    auto previous=fnv_nav_begin(0x12000);
    for(unsigned i=0;i<13;++i) {
        for(unsigned bad: {0u,1u,0xfffffffcu,0x10001u})
            assert(check(i,bad)==(i<8?1:2));
        assert(!check(i,0x11000));
    }
    fnv_nav_end(previous);
    assert(!nv_navigation::request);
    for(unsigned i=0;i<3;++i)fnv_nav_cost(i,fnv_nav_clock());
    fnv_nav_scan(13,11);
    char line[1024]="test\n";
    nv_navigation::append(line,sizeof line,1000000000);
    assert(strstr(line,"paths=1 paths_s=1.00") && strstr(line,"astar=1 ") &&
           strstr(line,"tasks=1 ") && strstr(line,"scans=1 doors=13 teleport_checks=11 door_skips=52"));
    puts(line);
    strcpy(line,"test\n");
    nv_navigation::append(line,sizeof line,1000000000);
    assert(strstr(line,"paths=0 ") && strstr(line,"door_skips=0"));
    puts("PASS 13 guards, 65 cases, profiling and reset");
}
''')

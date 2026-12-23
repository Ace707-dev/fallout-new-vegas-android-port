"""Extract the actual guarded function and diagnostic into a standalone ARM64 test."""
import sys
from pathlib import Path

rc = Path(sys.argv[1])
files = [p for p in (rc/'gen').glob('exe_*.c') if b'void f_A59D30(CPU *c) {' in p.read_bytes()]
assert len(files) == 1
def extract(path, start):
    s = path.read_text()
    i = s.index(start)
    return s[i:s.index('\n}',i)+2]

print("""
#include "rt.h"
#include "lift_prelude.h"
#include <assert.h>
#include <sys/mman.h>
#include <unistd.h>
uint8_t *MEM;
static int called;
bool rt_is_callable(uint32_t a) {return a == 0x400123;}
void rt_call_ic(CPU *c, uint32_t t, const FnEntry **cache) {
    assert(t == 0x400123);
    called++;
    c->r[0] = 3;
    c->r[4] += 4;
}
""")
print(extract(files[0], 'void f_A59D30(CPU *c) {'))
print(extract(rc/'Skyrim_Android/runtime/dispatch.c', 'static int diagnostic_stack('))
print("""
static void trial(uint32_t obj, uint32_t table, uint32_t target, uint32_t next, uint32_t expected) {
    CPU c = {0};
    c.r[1]=0x10000; c.r[4]=0x20000; c.r[3]=7; c.r[6]=8; c.r[7]=9;
    M32(0x20004)=3;
    M32(0x10024)=0x11000;
    M32(0x11008)=obj; M32(0x11000)=next;
    M32(0x12000)=table; M32(0x1308c)=target;
    M32(0x14008)=0x15000; M32(0x15000)=0x16000; M32(0x1608c)=0x400123;
    f_A59D30(&c);
    assert(c.r[0]==expected && c.r[4]==0x20008 && c.r[3]==7 && c.r[6]==8 && c.r[7]==9);
}
int main(void) {
    MEM=mmap(NULL,0x40000,PROT_READ|PROT_WRITE,MAP_PRIVATE|MAP_ANONYMOUS,-1,0);
    assert(MEM!=MAP_FAILED);
    trial(0x12000,0x13000,0,0,0);
    trial(0x12000,0x13000,0xdeadbeef,0x14000,0x15000);
    trial(0x12000,0x13000,0x400123,0,0x12000);
    trial(0x12000,0,0,0,0);
    trial(0xfffffffe,0,0,0,0);
    assert(called==2);
    uint32_t words[5];
    M32(0x20000)=0xa59d68; M32(0x20004)=0xfffffffe;
    assert(diagnostic_stack(0x20000, words) && words[0]==0xa59d68 && words[1]==0xfffffffe);
    assert(!diagnostic_stack(0xfffffffe, words));
    assert(!mprotect(MEM+0x30000,0x10000,PROT_NONE));
    assert(!diagnostic_stack(0x30000, words));
    assert(!diagnostic_stack(0x2fffc, words));
    puts("PASS property dispatch and diagnostic stack");
}
""")

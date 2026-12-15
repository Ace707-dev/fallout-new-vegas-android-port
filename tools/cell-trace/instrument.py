"""Optional cell and area timers for generated New Vegas Steam C."""
import argparse
from pathlib import Path
import re

BEGIN = "/* FNV_CELL_BEGIN */"
END = "/* FNV_CELL_END */"


def block(code):
    return BEGIN + "\n" + code + "\n" + END + "\n"


def add(body, pattern, code, before=False):
    match, = re.finditer(pattern + r"\n", body, flags=re.M)
    i = match.start() if before else match.end()
    return body[:i] + block(code) + body[i:]


def patch(text):
    text = add(text, '^#include "lift_prelude.h"', """#include <time.h>
#include <unistd.h>
#include "rt.h"
#include "cell_work.h"
static inline uint64_t cell_ns(void) {
    struct timespec t;
    if (clock_gettime(CLOCK_MONOTONIC, &t)) return 0;
    return (uint64_t)t.tv_sec * 1000000000ULL + t.tv_nsec;
}""")
    for name in ("451A50", "452580"):
        start = text.index("void f_" + name + "(CPU *c) {")
        end = text.index("\n}", start)
        body = text[start:end] + "\n"
        if body.count("return;") != 1:
            raise ValueError("Unexpected exits in " + name)
        ret = r"^    esp \+= \d+; SPILL\(\); return;"
        if name == "451A50":
            body = add(body, "^L_451A50:", """    uint64_t ct_start = cell_ns(), ct_tmp = 0, ct_land = 0;
    uint32_t ct_id = 0;
    int32_t ct_x = 0, ct_y = 0;
    int ct_load = 0;""", True)
            for addr, func, dest in (("451AA1", "585B30", "ct_tmp"),
                                     ("451BD0", "535B90", "ct_land")):
                pattern = rf"^    .*0x{addr}u; SPILL\(\); f_{func}\(c\); RELOAD\(\);"
                body = add(body, pattern, f"    {dest} = cell_ns();", True)
                body = add(body, pattern, f"    {dest} = cell_ns() - {dest};")
            for addr, func, code in (("451B3C", "84E3A0", "ct_id = eax;"),
                                     ("451B48", "544C60", "ct_y = (int32_t)eax;"),
                                     ("451B54", "544C30", "ct_x = (int32_t)eax; ct_load = 1;")):
                body = add(body, rf"^    .*0x{addr}u; SPILL\(\); f_{func}\(c\); RELOAD\(\);", "    " + code)
            body = add(body, ret, """    if (ct_load && ct_start) {
        uint64_t stop = cell_ns();
        if (stop >= ct_start)
            LOG("cell-time: id=%08x x=%d y=%d tid=%d start_ns=%llu ms=%.3f temp_ms=%.3f land_ms=%.3f",
                ct_id, ct_x, ct_y, (int)gettid(), (unsigned long long)ct_start,
                (stop - ct_start) / 1e6, ct_tmp / 1e6, ct_land / 1e6);
    }""", True)
        else:
            body = add(body, "^L_452580:", """    uint64_t area_start = cell_ns();
    cw_area(area_start, 0);""", True)
            body = add(body, ret, """    {
        uint64_t stop = cell_ns();
        if (area_start && stop >= area_start + 1000000ULL) {
            cw_area(area_start, stop);
            LOG("area-time: tid=%d start_ns=%llu ms=%.3f", (int)gettid(),
                (unsigned long long)area_start, (stop - area_start) / 1e6);
        }
    }""", True)
        text = text[:start] + body[:-1] + text[end:]
    return text


def clean(text):
    result = re.sub(re.escape(BEGIN) + ".*?" + re.escape(END) + "\n", "", text, flags=re.S)
    if BEGIN in result or END in result:
        raise ValueError("Incomplete cell trace block")
    return result


def phase(text, name, kind):
    text = add(text, '^#include "lift_prelude.h"', '#include "cell_work.h"')
    start = text.index("void f_" + name + "(CPU *c) {")
    end = text.index("\n}", start)
    body = text[start:end] + "\n"
    if body.count("return;") != 1:
        raise ValueError("Unexpected exits in " + name)
    body = add(body, "^L_" + name + ":", "    uint64_t phase_start = cw_start();", True)
    body = add(body, r"^    esp \+= \d+; SPILL\(\); return;",
               f"    cw_finish(CW_{kind}, phase_start);", True)
    return text[:start] + body[:-1] + text[end:]


def prepare(path, remove, name, kind):
    raw = path.read_bytes()
    newline = b"\r\n" if b"\r\n" in raw else b"\n"
    base = clean(raw.replace(newline, b"\n").decode())
    result = base if remove else (phase(base, name, kind) if name else patch(base))
    if clean(result) != base:
        raise ValueError("Cell trace removal would change generated code")
    return result.encode().replace(b"\n", newline)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("generated", type=Path)
    parser.add_argument("--remove", action="store_true")
    args = parser.parse_args()
    changes = {}
    for i, name, kind in [(1, None, None), (6, "535B90", "LAND"), (8, "585B30", "TEMP")]:
        path = args.generated / f"exe_{i:02d}.c"
        changes[path] = prepare(path, args.remove, name, kind)
    for path, payload in changes.items():
        if path.read_bytes() == payload:
            continue
        tmp = path.with_suffix(".cell-tmp")
        tmp.write_bytes(payload)
        tmp.replace(path)
        print("Updated", path.name)

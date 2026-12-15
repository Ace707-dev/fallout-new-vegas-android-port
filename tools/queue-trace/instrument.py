"""Opt-in tracing for an already guarded Steam build. Remove before regenerating C."""
import argparse
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
START = "/* FNV_QUEUE_BEGIN */"
END = "/* FNV_QUEUE_END */"


def block(code):
    return START + "\n" + code + "\n" + END + "\n"


def instrument(text, name, queue_expr, hooks):
    start = text.index("void f_" + name + "(CPU *c) {")
    end = text.index("\n}", start)
    body = text[start:end]
    for pattern, kind, position, slot, value, site in hooks:
        hits = list(re.finditer(pattern, body, flags=re.M))
        if len(hits) != 1:
            raise ValueError(f"{name} / {kind}: expected one match, got {len(hits)}")
        pos = hits[0].start() if position == "before" else hits[0].end()
        code = f"    fnv_queue_event(c, QT_{kind}, {site}, {queue_expr}, {slot}, {value});"
        if queue_expr not in ("QT_ACTIVE", "QT_PENDING"):
            code = f"    if (fnv_traced_queue({queue_expr}))\n    " + code
        body = body[:pos] + block(code) + body[pos:]
    return text[:start] + body + text[end:]


def call(ret):
    return rf"^ +esp -= 4; M32\(esp\) = 0x{ret}u; SPILL\(\); f_[A-F0-9]+\(c\); RELOAD\(\);\n"


def patch(text, number):
    prelude = '#include "lift_prelude.h"\n'
    if text.count(prelude) != 1:
        raise ValueError("Missing generated prelude")
    text = text.replace(prelude, prelude + block('#include "queue_trace.h"'))
    caller = "M32(ebp + 4u)"
    if number == 20:
        # Use the original queue argument saved by the guest before the first call.
        return instrument(text, "7CB2E0", "M32(ebp - 8u)", [
            (call("7CB2F1"), "PUSH", "before", "0", "0", caller),
            (call("7CB2F1"), "RESERVED", "after", "0", "eax", caller),
            (r"^    TS32\(\(uint32_t\)\(edx \+ eax\*4\), \(uint32_t\)\(ecx\)\);\n",
             "STORED", "after", "edx + eax * 4u", "ecx", caller),
        ])
    for fn, ret, a, b in (("867F50", "867F61", "WAIT", "ACQUIRED"),
                          ("867F80", "867F8D", "UNLOCK", "UNLOCKED")):
        text = instrument(text, fn, "QT_ACTIVE", [
            (call(ret), a, "before", "0", "0", caller),
            (call(ret), b, "after", "0", "0", caller),
        ])
    # Instrument after existing lookups. Never dereference a suspected bad pointer.
    text = instrument(text, "869510", "M32(ebp + 12u)", [
        (call("869541") + r"^    edx = .*TL32.*\n", "TRANSFER", "after",
         "eax", "edx", "0x869541u"),
    ])
    text = instrument(text, "868850", "QT_ACTIVE", [
        (call("868C7D") + r"^    ecx = .*TL32.*\n", "HEAD", "after", "eax", "ecx", "0x868C7Du"),
        (call("868C95"), "POP", "after", "0", "0", "0x868C95u"),
    ])
    for fn in ("868D70", "869000"):
        text = instrument(text, fn, "QT_ACTIVE", [
            (call("86908B") + r"^    ecx = .*TL32.*\n", "BULK", "after", "eax", "ecx", "0x86908Bu"),
            (call("8690A3"), "CLEAR", "before", "0", "0", "0x8690A3u"),
            (call("8690A3"), "CLEARED", "after", "0", "0", "0x8690A3u"),
        ])
    return text


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("generated", type=Path)
    parser.add_argument("--remove", action="store_true")
    args = parser.parse_args()
    changes = {}
    for i in (20, 23):
        path = args.generated / f"exe_{i:02d}.c"
        raw = path.read_bytes()
        newline = b"\r\n" if b"\r\n" in raw else b"\n"
        text = raw.replace(newline, b"\n").decode()
        clean = re.sub(re.escape(START) + ".*?" + re.escape(END) + "\n", "", text, flags=re.S)
        if START in clean or END in clean:
            raise ValueError("Incomplete tracing block")
        if i == 23 and "queue 868C7D: skipped release" not in clean:
            raise ValueError("Run guard-runtime.py before instrumenting")
        updated = clean if args.remove else patch(clean, i)
        changes[path] = updated.encode().replace(b"\n", newline)
    for name in ("queue_trace.c", "queue_trace.h"):
        target = args.generated / name
        source = (HERE / name).read_bytes()
        if target.exists() and not target.read_bytes().startswith(b"/* FNV queue tracing */"):
            raise ValueError(f"Unexpected file: {target}")
        changes[target] = None if args.remove else b"/* FNV queue tracing */\n" + source
    for path, payload in changes.items():
        if payload is None:
            path.unlink(missing_ok=True)
        elif not path.exists() or path.read_bytes() != payload:
            tmp = path.with_suffix(path.suffix + ".tracing-tmp")
            tmp.write_bytes(payload)
            tmp.replace(path)
            print("Updated", path.name)


if __name__ == "__main__":
    main()

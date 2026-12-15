"""Reversible CPU optimizations for selected functions of the guarded Steam build."""
import argparse
import hashlib
from pathlib import Path

# Guard the exact input functions, including their original register semantics.
TARGETS = {
    0: {"416870": "bbaf339eccfccee4"},
    1: {"43F8D0": "2a634dc7e91a545c", "44E550": "6ba2a8f2161ecbca"},
    7: {"559450": "b4a7b38085e6ef63"},
    11: {"62C250": "e14cdaf705263de1"},
    13: {"6815C0": "21eec85746912bc7"},
    34: {"A5DD70": "e51d706db557400d"},
    35: {"AA6AA0": "7f3159a8200f6546"},
    39: {"B49070": "f80926e6cf885e92", "B64020": "fc780070a973c82c"},
}
# The mapping is created once at startup. Cache its base, never guest values.
# Existing TL/TS volatile or strict-order accesses keep their original semantics.
BASE = ("    /* NV_HOT_BASE */ uint8_t *const nv_mapping = MEM;\n"
        "    uint8_t *const MEM = nv_mapping;\n")
EXIT = "    esp += 4; SPILL(); return;"
# These two leaf functions restore EBP, preserve ECX/EDX/EBX/ESI/EDI and flags.
# Keep all guest stack writes (including the case where ECX points into the stack).
SHORT = "    /* NV_HOT_EXIT */ c->r[0] = eax; c->r[4] = esp + 4u; return;"


def transform(source, targets, enabled):
    for name, fingerprint in targets.items():
        signature = f"void f_{name}(CPU *c) {{\n"
        if source.count(signature) != 1:
            raise ValueError(f"Missing or duplicate function {name}")
        start = source.index(signature)
        end = source.index("\n}", start) + 2
        original = source[start:end]
        body = original.replace(BASE, "").replace(SHORT, EXIT)
        if hashlib.sha256(body.encode()).hexdigest()[:16] != fingerprint:
            raise ValueError(f"Unexpected body for {name}, refusing to patch")
        if enabled:
            body = body.replace(signature, signature + BASE, 1)
            if name in ("559450", "6815C0"):
                if body.count(EXIT) != 1 or body.count("SPILL()") != 1:
                    raise ValueError(f"Unexpected leaf exit for {name}")
                body = body.replace(EXIT, SHORT)
        source = source[:start] + body + source[end:]
    return source


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("generated", type=Path)
    parser.add_argument("--remove", action="store_true")
    args = parser.parse_args()
    changes = {}
    for unit, targets in TARGETS.items():
        path = args.generated / f"exe_{unit:02d}.c"
        raw = path.read_bytes()
        if args.remove and b"NV_HOT_" not in raw:
            continue
        newline = b"\r\n" if b"\r\n" in raw else b"\n"
        source = raw.replace(newline, b"\n").decode()
        updated = transform(source, targets, not args.remove)
        if source != updated:
            changes[path] = updated.encode().replace(b"\n", newline)
    for path, data in changes.items():
        temp = path.with_suffix(".hot.tmp")
        temp.write_bytes(data)
        temp.replace(path)
        print("Updated", path.name)


if __name__ == "__main__":
    main()

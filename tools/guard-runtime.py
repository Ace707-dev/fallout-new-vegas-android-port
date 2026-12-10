"""Apply local runtime guards to the verified Steam build."""

import argparse
import hashlib
from pathlib import Path


UNPACKED_SHA256 = "19406942e48724d797300c4ea6be9ac69a32f670b8c35db09279a2258422739f"
FAILURE = b"L_830FEA:\n    M8((uint32_t)(ebp + 0xFFFFFE83u)) = (uint8_t)((uint8_t)0x0u);\n"
GUARDED = FAILURE + b"    goto L_8311B8;\n"
FALLTHROUGH = b"L_830FF1:\n"
CLEANUP = b"L_8311B8:\n"
DEPENDENCY = (
    b"    esp -= 4; M32(esp) = 0x6B7D54u; SPILL(); f_6A7AD0(c); RELOAD();\n"
    b"    ecx = (uint32_t)(TL32((uint32_t)(eax)));\n"
)
NULL_DEPENDENCY = DEPENDENCY + b"    if (!ecx) goto L_6B7D68;\n"
CHECK_DEPENDENCY = b"    esp -= 4; M32(esp) = 0x6B7D5Bu; SPILL(); f_6286D0(c); RELOAD();\n"
TRANSITION_ENTRY = (
    b"    esp -= 4; M32(esp) = 0x713E59u; SPILL(); f_877A30(c); RELOAD();\n"
    b"    edx = (uint32_t)(TL32((uint32_t)(eax)));\n"
)
TRANSITION_ENTRY_GUARD = (
    b"    if (edx < 0x10000u || edx > UINT32_MAX - 0x34u) {\n"
    b"        if (edx) LOG(\"cell transition: ignored invalid entry %08x\", edx);\n"
    b"        goto L_713E33;\n"
    b"    }\n"
)
TRANSITION_OBJECT = b"    ecx = (uint32_t)(M32((uint32_t)(ebp + 0xFFFFFFF4u)));\n"
TRANSITION_UPDATE = b"    esp -= 4; M32(esp) = 0x713EA2u; SPILL(); f_A59C60(c); RELOAD();\n"
TRANSITION_GUARD_V1 = b"    if (!TL32(ecx)) { esp += 4; goto L_713EA2; }\n"
TRANSITION_GUARD = (
    b"    uint32_t transition_vtable = ecx >= 0x10000u && ecx <= UINT32_MAX - 3u ? TL32(ecx) : 0;\n"
    b"    if (transition_vtable < 0x10000u || transition_vtable > UINT32_MAX - 0xA7u) {\n"
    b"        esp += 4;\n"
    b"        goto L_713EA2;\n"
    b"    }\n"
)
CLEANUP_CHILD = (
    b"    M32((uint32_t)(ebp + 0xFFFFFFF8u)) = (uint32_t)(ecx);\n"
    b"    edx = (uint32_t)(M32((uint32_t)(ebp + 0xFFFFFFB4u)));\n"
    b"    { uint32_t v_ = edx; esp -= 4; M32(esp) = v_; }\n"
    b"    eax = (uint32_t)(M32((uint32_t)(ebp + 0xFFFFFFF8u)));\n"
    b"    edx = (uint32_t)(TL32((uint32_t)(eax)));\n"
)
CLEANUP_CHILD_GUARD = b"    if (!ecx) goto L_C3CA45;\n"


def patch_function(parser, sources, symbol, before, after, destination, legacy=None):
    candidates = [(path, data) for path, data in sources if symbol in data]
    if len(candidates) != 1:
        parser.error(f"cannot identify the generated function {symbol.decode()}")

    source, original = candidates[0]
    newline = b"\r\n" if b"\r\n" in original else b"\n"
    code = original.replace(newline, b"\n")
    if code.count(destination) != 1:
        parser.error(f"the expected destination is missing or ambiguous in {source.name}")
    if code.count(after) == 1:
        print(f"Runtime guard is already present in {source.name}.")
        return
    if legacy is not None and code.count(legacy) == 1:
        before = legacy
    if code.count(before) != 1:
        parser.error(f"the generated branch does not match the verified build in {source.name}")

    updated = code.replace(before, after, 1)
    temporary = source.with_suffix(".c.tmp")
    temporary.write_bytes(updated.replace(b"\n", newline))
    temporary.replace(source)
    print(f"Applied runtime guard in {source.name}.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("unpacked_exe", type=Path)
    parser.add_argument("generated_dir", type=Path)
    args = parser.parse_args()

    with args.unpacked_exe.open("rb") as executable:
        if hashlib.file_digest(executable, "sha256").hexdigest() != UNPACKED_SHA256:
            parser.error("these runtime guards are specific to the verified Steam executable")

    media = b"void f_830B30(CPU *c) {"
    dependencies = b"void f_6B7CB0(CPU *c) {"
    transition = b"void f_713E20(CPU *c) {"
    cleanup = b"void f_C3C930(CPU *c) {"
    sources = []
    for source in args.generated_dir.glob("exe_[0-9][0-9].c"):
        original = source.read_bytes()
        if any(symbol in original for symbol in (media, dependencies, transition, cleanup)):
            sources.append((source, original))

    patch_function(parser, sources, media, FAILURE + FALLTHROUGH, GUARDED + FALLTHROUGH, CLEANUP)
    # A missing dependency contributes nothing to the game's existing validity check.
    patch_function(parser, sources, dependencies, DEPENDENCY + CHECK_DEPENDENCY,
                   NULL_DEPENDENCY + CHECK_DEPENDENCY, b"L_6B7D68:\n")
    # An invalid entry cannot be updated or have flags cleared.
    patch_function(parser, sources, transition, TRANSITION_ENTRY,
                   TRANSITION_ENTRY + TRANSITION_ENTRY_GUARD, b"L_713E33:\n")
    # Reject missing objects and sentinels before reading the vtable.
    # Drop the pushed argument and take the caller's existing cleanup path.
    patch_function(parser, sources, transition, TRANSITION_OBJECT + TRANSITION_UPDATE,
                   TRANSITION_OBJECT + TRANSITION_GUARD + TRANSITION_UPDATE, b"L_713EA2:\n",
                   legacy=TRANSITION_OBJECT + TRANSITION_GUARD_V1 + TRANSITION_UPDATE)
    transition_sources = [(source, source.read_bytes()) for source, original in sources if transition in original]
    prelude = b'#include "lift_prelude.h"\n'
    patch_function(parser, transition_sources, transition, prelude, b'#include "rt.h"\n' + prelude,
                   b"L_713E33:\n")
    # A null listener has no cleanup method to call.
    first, rest = CLEANUP_CHILD.split(b"\n", 1)
    patch_function(parser, sources, cleanup, CLEANUP_CHILD,
                   first + b"\n" + CLEANUP_CHILD_GUARD + rest, b"L_C3CA45:\n")


if __name__ == "__main__":
    main()

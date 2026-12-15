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
OUTDOOR_LOOKUP = (
    b"    esp -= 4; M32(esp) = 0x6D9659u; SPILL(); f_6950D0(c); RELOAD();\n"
    b"    ecx = (uint32_t)(TL32((uint32_t)(eax)));\n"
)
OUTDOOR_CHECK = b"    esp -= 4; M32(esp) = 0x6D9660u; SPILL(); f_69AD00(c); RELOAD();\n"
OUTDOOR_MISSING = b"    if (!ecx) { esp += 4; goto L_6D975A; }\n"
OUTDOOR_ENTRY_GUARD = (
    b"    if (ecx < 0x10000u || ecx > UINT32_MAX - 0x57u) {\n"
    b"        static int reported;\n"
    b"        if (ecx && !__atomic_exchange_n(&reported, 1, __ATOMIC_RELAXED))\n"
    b'            LOG("outdoor navmesh: skipped invalid candidate %08x", ecx);\n'
    b"        esp += 4;\n"
    b"        goto L_6D975A;\n"
    b"    }\n"
)
OUTDOOR_NEIGHBOR = (
    b"    esp -= 4; M32(esp) = 0x6D96ABu; SPILL(); f_5582F0(c); RELOAD();\n"
    b"    ecx = (uint32_t)(eax);\n"
)
OUTDOOR_NEIGHBOR_GUARD = (
    b"    if (ecx < 0x10000u) {\n"
    b"        static int reported;\n"
    b"        if (!__atomic_exchange_n(&reported, 1, __ATOMIC_RELAXED))\n"
    b'            LOG("outdoor navmesh: skipped invalid neighbor %08x", ecx);\n'
    b"        esp += 4;\n"
    b"        goto L_6D9755;\n"
    b"    }\n"
)
OUTDOOR_NEIGHBOR_CHECK = b"    esp -= 4; M32(esp) = 0x6D96B2u; SPILL(); f_68F200(c); RELOAD();\n"
OUTDOOR_RELEASE_VTABLE = (
    b"L_40198A:\n"
    b"    ecx = (uint32_t)(M32((uint32_t)(ebp + 0xFFFFFFFCu)));\n"
    b"    edx = (uint32_t)(TL32((uint32_t)(ecx)));\n"
)
OUTDOOR_RELEASE_GUARD = (
    b"    if (!edx && M32(ebp + 4u) == 0x42FDBCu) {\n"
    b"        uint32_t release_frame = M32(ebp);\n"
    b"        if (M32(release_frame + 4u) == 0x42FA4Fu &&\n"
    b"            M32(M32(release_frame) + 4u) == 0x6D9766u) {\n"
    b"            static int reported;\n"
    b"            if (!__atomic_exchange_n(&reported, 1, __ATOMIC_RELAXED))\n"
    b'                LOG("outdoor navmesh: skipped final release with null vtable for %08x", ecx);\n'
    b"            goto L_401997;\n"
    b"        }\n"
    b"    }\n"
)
CANDIDATE_LOOKUPS = (
    (b"9F3225", b"edx", b"eax", b"9F337C"),
    (b"9F32F0", b"eax", b"edx", b"9F3358"),
)
OUTDOOR_REFERENCE = (
    b"L_69AD1A:\n"
    b"    ecx = (uint32_t)(M32((uint32_t)(ebp + 0xFFFFFFFCu)));\n"
    b"    edx = (uint32_t)(TL32((uint32_t)(ecx + 0x54u)));\n"
)
OUTDOOR_REFERENCE_GUARD = (
    b"    if (edx & 3u) {\n"
    b"        static int reported;\n"
    b"        if (!__atomic_exchange_n(&reported, 1, __ATOMIC_RELAXED))\n"
    b'            LOG("outdoor reference: rejected unaligned object %08x for entry %08x", edx, ecx);\n'
    b"        goto L_69AD16;\n"
    b"    }\n"
)
DRAW_SLOT = (
    b"    eax = (uint32_t)(TL32((uint32_t)(ecx)));\n"
    b"    eax = (uint32_t)(TL32((uint32_t)(eax + 0x78u)));\n"
)
LOAD_OBJECT = (
    b"    ecx = (uint32_t)(M32((uint32_t)(ebp + 0xFFFFFFDCu)));\n"
    b"    ecx = (uint32_t)(add32(ecx, (uint32_t)0x8u, &f));\n"
    b"    esp -= 4; M32(esp) = 0x493C03u; SPILL(); f_559450(c); RELOAD();\n"
)
LOAD_OBJECT_GUARD = (
    b"    if (ecx < 0x10000u || ecx > UINT32_MAX - 0xFu) {\n"
    b"        static int reported;\n"
    b"        if (!__atomic_exchange_n(&reported, 1, __ATOMIC_RELAXED))\n"
    b'            LOG("load object: ignored invalid pointer %08x", ecx);\n'
    b"        goto L_493C10;\n"
    b"    }\n"
)
LOAD_DESCRIPTOR = (
    b"    ecx = (uint32_t)(M32((uint32_t)(ebp + 0xFFFFFFE4u)));\n"
    b"    edx = (edx & 0xFFFF0000u) | (uint16_t)(TL16((uint32_t)(ecx + 0x14u)));\n"
)
LOAD_DESCRIPTOR_GUARD = (
    b"    if (ecx < 0x10000u || ecx > UINT32_MAX - 0x15u) {\n"
    b"        static int reported;\n"
    b"        if (!__atomic_exchange_n(&reported, 1, __ATOMIC_RELAXED))\n"
    b'            LOG("load callback: ignored invalid descriptor %08x", ecx);\n'
    b"        goto L_A017AF;\n"
    b"    }\n"
)
SCENE_NODE_LOOKUP = (
    b"    esp -= 4; M32(esp) = 0x94B3A1u; SPILL(); f_950BB0(c); RELOAD();\n"
)
MISSING_SCENE_NODE = (
    b"    if (!eax) {\n"
    b"        static int reported;\n"
    b"        if (!__atomic_exchange_n(&reported, 1, __ATOMIC_RELAXED))\n"
    b'            LOG("scene update: deferred because the node is missing");\n'
    b"        goto L_94C366;\n"
    b"    }\n"
)
SCENE_UPDATE_END = (
    b"    esp -= 4; M32(esp) = 0x94C366u; SPILL(); f_950290(c); RELOAD();\n"
)
SCENE_UPDATE_CLEANUP = b"    ecx = (uint32_t)(M32((uint32_t)(ebp + 0xFFFFFFF4u)));\n"
SCENE_TRANSFORM_LOOKUP = b"    ecx = (uint32_t)(TL32((uint32_t)(0x11E07D0u)));\n"
SCENE_TRANSFORM_CALL = b"    esp -= 4; M32(esp) = 0x94B1B4u; SPILL(); f_461130(c); RELOAD();\n"
MISSING_SCENE_TRANSFORM_LEGACY = (
    b"    if (!ecx) {\n"
    b"        static int reported;\n"
    b"        if (!__atomic_exchange_n(&reported, 1, __ATOMIC_RELAXED))\n"
    b'            LOG("scene transform: skipped null object in f_94AE40");\n'
    b"        goto L_94B1E8;\n"
    b"    }\n"
)
MISSING_SCENE_TRANSFORM = MISSING_SCENE_TRANSFORM_LEGACY.replace(
    b'LOG("scene transform: skipped null object in f_94AE40");',
    b'LOG("scene transform: skipped null object in f_94AE40 tid=%u", M32(c->fs_base + 0x24u));',
)
SCENE_OBJECT_LOOKUP = b"    esp -= 4; M32(esp) = 0x94BCD1u; SPILL(); f_8B70D0(c); RELOAD();\n"
SCENE_OBJECT_READ = (
    b"    ecx = (uint32_t)(eax);\n"
    b"    esp -= 4; M32(esp) = 0x94BCD8u; SPILL(); f_453700(c); RELOAD();\n"
)
MISSING_SCENE_OBJECT = (
    b"    if (!eax) {\n"
    b"        esp += 4; /* Drop the argument already staged for f_8D1B30. */\n"
    b"        goto L_94BE05;\n"
    b"    }\n"
)
SCENE_LOOKUP_BRANCHES = b"    goto L_8B70FC;\nL_8B70FA:\n"
SCENE_LOOKUP_ZERO = b"    eax = (uint32_t)(logic32(0, &f));\n"
SCENE_LOOKUP_DIAGNOSTICS_LEGACY = (
    b"    if (!eax && M32(ebp + 4u) == 0x94BCD1u) {\n"
    b"        static int reported;\n"
    b"        if (!__atomic_exchange_n(&reported, 1, __ATOMIC_RELAXED))\n"
    b'            LOG("scene object: skipped f_453700 after f_8B70D0 virtual slot +0x1b8 returned null for %08x", M32(ebp - 4u));\n'
    b"    }\n"
    + SCENE_LOOKUP_BRANCHES
    + b"    if (M32(ebp + 4u) == 0x94BCD1u) {\n"
    b"        static int reported;\n"
    b"        if (!__atomic_exchange_n(&reported, 1, __ATOMIC_RELAXED))\n"
    b'            LOG("scene object: skipped f_453700 after f_8B70D0 found null field +0x68 for %08x", eax);\n'
    b"    }\n"
)
SCENE_LOOKUP_CALLERS = (
    b"60A42A", b"60A43D", b"8A389A", b"8A420E", b"8AD4E6", b"8B0B8A",
    b"9C76AD", b"9C77E2", b"9C801F", b"9C8733", b"9CA431", b"94BCD1",
)
SCENE_LOOKUP_TEST = b"    (void)sub32(TL32((uint32_t)(eax + 0x68u)), (uint32_t)0x0u, &f);\n    if (f.zf) goto L_8B70FA;\n"
SCENE_LOOKUP_SNAPSHOT = (
    b"    uint32_t scene_link = TL32(eax + 0x68u);\n"
    b"    (void)sub32(scene_link, 0, &f);\n"
    b"    if (f.zf) goto L_8B70FA;\n"
)
SCENE_LOOKUP_EXIT = b"L_8B70FC:\n"
SCENE_LOOKUP_TRACE = (
    SCENE_LOOKUP_EXIT
    + b"    if (g_log_level > 0) {\n"
    b"        uint32_t caller = M32(ebp + 4u);\n"
    b"        unsigned caller_index;\n"
    b"        switch (caller) {\n"
    + b"".join(b"        case 0x%su: caller_index = %du; break;\n" % item
               for item in zip(SCENE_LOOKUP_CALLERS, range(len(SCENE_LOOKUP_CALLERS))))
    + b"        default: caller_index = %du; break;\n" % len(SCENE_LOOKUP_CALLERS)
    + b"        }\n"
    b"        if (caller_index < %du) {\n" % len(SCENE_LOOKUP_CALLERS)
    + b"            static unsigned seen[%du];\n" % len(SCENE_LOOKUP_CALLERS)
    + b"            unsigned outcome = !scene_link ? 1u : (!eax ? 2u : 4u);\n"
    b"            if (!(__atomic_fetch_or(&seen[caller_index], outcome, __ATOMIC_RELAXED) & outcome)) {\n"
    b'                const char *reason = !scene_link ? "null-field" : (!eax ? "null-virtual-result" : "resolved");\n'
    b'                LOG("scene refs: lookup caller=%08x tid=%u owner=%08x link=%08x result=%08x outcome=%s",\n'
    b"                    caller, M32(c->fs_base + 0x24u), M32(ebp - 4u), scene_link, eax, reason);\n"
    b"            }\n"
    b"        }\n"
    b"    }\n"
)
SCENE_GLOBAL_ASSIGN = b"    TS32((uint32_t)(0x11E07D0u), (uint32_t)(eax));\n"
SCENE_GLOBAL_CLEAR = b"    TS32((uint32_t)(0x11E07D0u), (uint32_t)((uint32_t)0x0u));\n"
SCENE_PROCESS_ASSIGN = b"    TS32((uint32_t)(edx + 0x68u), (uint32_t)(eax));\n"
SCENE_PROCESS_TRACE = (
    b"    {\n"
    b"        uint32_t previous = TL32(edx + 0x68u);\n"
    + b"    " + SCENE_PROCESS_ASSIGN
    + b"        static unsigned reports;\n"
    b"        if (g_log_level > 0 && __atomic_load_n(&reports, __ATOMIC_RELAXED) < 32u &&\n"
    b"            __atomic_fetch_add(&reports, 1, __ATOMIC_RELAXED) < 32u)\n"
    b'            LOG("scene refs: link-write site=8AA91F tid=%u owner=%08x previous=%08x value=%08x",\n'
    b"                M32(c->fs_base + 0x24u), edx, previous, eax);\n"
    b"    }\n"
)


def trace_scene_global_write(store, site, value):
    return (
        b"    {\n"
        b"        uint32_t previous = TL32(0x11E07D0u);\n"
        + b"    " + store
        + b"        static unsigned reports;\n"
        b"        if (g_log_level > 0 && __atomic_load_n(&reports, __ATOMIC_RELAXED) < 32u &&\n"
        b"            __atomic_fetch_add(&reports, 1, __ATOMIC_RELAXED) < 32u)\n"
        b'            LOG("scene refs: global 011e07d0 site=%s tid=%%u previous=%%08x value=%%08x",\n'
        b"                M32(c->fs_base + 0x24u), previous, %s);\n" % (site, value)
        + b"    }\n"
    )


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
    release_array = b"void f_C3D980(CPU *c) {"
    outdoor = b"void f_6D9480(CPU *c) {"
    outdoor_reference = b"void f_69AD00(CPU *c) {"
    outdoor_release = b"void f_401970(CPU *c) {"
    exterior_draw = b"void f_BCA980(CPU *c) {"
    load_object = b"void f_493BD0(CPU *c) {"
    load_descriptor = b"void f_A01750(CPU *c) {"
    scene_update = b"void f_94AE40(CPU *c) {"
    scene_lookup = b"void f_8B70D0(CPU *c) {"
    candidate_search = b"void f_9F31C0(CPU *c) {"
    queue_cleanup = b"void f_868850(CPU *c) {"
    list_pop = b"void f_7B5390(CPU *c) {"
    list_read = b"void f_A07580(CPU *c) {"
    list_drain = b"void f_A04200(CPU *c) {"
    sources = []
    for source in args.generated_dir.glob("exe_[0-9][0-9].c"):
        original = source.read_bytes()
        if any(symbol in original for symbol in
               (media, dependencies, transition, cleanup, outdoor, outdoor_reference, outdoor_release, exterior_draw,
                load_object, load_descriptor, scene_update, scene_lookup, candidate_search, queue_cleanup, release_array,
                list_pop, list_read, list_drain)):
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
    outdoor_sources = [(path, path.read_bytes()) for path, original in sources if outdoor in original]
    patch_function(parser, outdoor_sources, outdoor, prelude, b'#include "rt.h"\n' + prelude,
                   b"L_6D975A:\n")
    outdoor_sources = [(path, path.read_bytes()) for path, _ in outdoor_sources]
    # Drop the pushed argument before taking the candidate's existing cleanup path.
    patch_function(parser, outdoor_sources, outdoor, OUTDOOR_LOOKUP + OUTDOOR_CHECK,
                   OUTDOOR_LOOKUP + OUTDOOR_ENTRY_GUARD + OUTDOOR_CHECK, b"L_6D975A:\n",
                   legacy=OUTDOOR_LOOKUP + OUTDOOR_MISSING + OUTDOOR_CHECK)
    outdoor_sources = [(path, path.read_bytes()) for path, _ in outdoor_sources]
    # A missing neighbor uses the existing continuation for an unusable edge.
    patch_function(parser, outdoor_sources, outdoor, OUTDOOR_NEIGHBOR + OUTDOOR_NEIGHBOR_CHECK,
                   OUTDOOR_NEIGHBOR + OUTDOOR_NEIGHBOR_GUARD + OUTDOOR_NEIGHBOR_CHECK, b"L_6D9755:\n")
    # The outdoor cleanup can reach a null vtable after its reference decrement.
    # Keep the decrement and take the existing return before dispatching.
    release_sources = [(path, path.read_bytes()) for path, original in sources if outdoor_release in original]
    patch_function(parser, release_sources, outdoor_release, prelude, b'#include "rt.h"\n' + prelude,
                   b"L_401997:\n")
    release_sources = [(path, path.read_bytes()) for path, _ in release_sources]
    patch_function(parser, release_sources, outdoor_release, OUTDOOR_RELEASE_VTABLE,
                   OUTDOOR_RELEASE_VTABLE + OUTDOOR_RELEASE_GUARD, b"L_401997:\n")
    # Reject an unaligned reference before storing it or calling InterlockedIncrement.
    reference_sources = [(path, path.read_bytes()) for path, original in sources if outdoor_reference in original]
    patch_function(parser, reference_sources, outdoor_reference, prelude, b'#include "rt.h"\n' + prelude,
                   b"L_69AD16:\n")
    reference_sources = [(path, path.read_bytes()) for path, _ in reference_sources]
    patch_function(parser, reference_sources, outdoor_reference, OUTDOOR_REFERENCE,
                   OUTDOOR_REFERENCE + OUTDOOR_REFERENCE_GUARD, b"L_69AD16:\n")
    # These optional draws already have a continuation for missing inputs.
    # Validate the method before pushing arguments so that path keeps its stack.
    exterior_sources = [(path, path.read_bytes()) for path, original in sources if exterior_draw in original]
    patch_function(parser, exterior_sources, exterior_draw, prelude, b'#include "rt.h"\n' + prelude,
                   b"L_BCAAD7:\n")
    for entry, continuation in ((b"BCAA6F", b"BCAA95"), (b"BCAAB1", b"BCAAD7")):
        source = [(path, path.read_bytes()) for path, _ in exterior_sources]
        before = b"L_" + entry + b":\n    edx = (uint32_t)(M32((uint32_t)(esp + 0x10u)));\n" + DRAW_SLOT
        guard = (
            b"    if (!rt_is_callable(eax)) {\n"
            b"        static int reported;\n"
            b"        if (!__atomic_exchange_n(&reported, 1, __ATOMIC_RELAXED))\n"
            b'            LOG("exterior draw ' + entry + b': invalid method %08x for object %08x", eax, ecx);\n'
            b"        goto L_" + continuation + b";\n"
            b"    }\n"
        )
        patch_function(parser, source, exterior_draw, before, before + guard, b"L_" + continuation + b":\n")

    # Reuse the game's cleanup when a load callback has no object or descriptor.
    for symbol, before, guard, exit_label in (
        (load_object, LOAD_OBJECT, LOAD_OBJECT_GUARD, b"L_493C10:\n"),
        (load_descriptor, LOAD_DESCRIPTOR, LOAD_DESCRIPTOR_GUARD, b"L_A017AF:\n"),
    ):
        first, rest = before.split(b"\n", 1)
        source = [(path, path.read_bytes()) for path, original in sources if symbol in original]
        patch_function(parser, source, symbol, prelude, b'#include "rt.h"\n' + prelude, exit_label)
        source = [(path, path.read_bytes()) for path, _ in source]
        patch_function(parser, source, symbol, before, first + b"\n" + guard + rest, exit_label)

    # Defer the scene update if the node is missing and restore the original guest stack.
    scene_sources = [(path, path.read_bytes()) for path, original in sources if scene_update in original]
    patch_function(parser, scene_sources, scene_update, prelude, b'#include "rt.h"\n' + prelude,
                   b"L_94B394:\n")
    scene_sources = [(path, path.read_bytes()) for path, _ in scene_sources]
    scene_exit = b"L_94C366:\n"
    patch_function(parser, scene_sources, scene_update, SCENE_UPDATE_END + SCENE_UPDATE_CLEANUP,
                   SCENE_UPDATE_END + scene_exit + SCENE_UPDATE_CLEANUP, b"L_94B394:\n")
    scene_sources = [(path, path.read_bytes()) for path, _ in scene_sources]
    patch_function(parser, scene_sources, scene_update, SCENE_NODE_LOOKUP,
                   SCENE_NODE_LOOKUP + MISSING_SCENE_NODE, scene_exit)
    # Keep the previously computed transform when the optional object is absent.
    scene_sources = [(path, path.read_bytes()) for path, _ in scene_sources]
    patch_function(parser, scene_sources, scene_update, SCENE_TRANSFORM_LOOKUP + SCENE_TRANSFORM_CALL,
                   SCENE_TRANSFORM_LOOKUP + MISSING_SCENE_TRANSFORM + SCENE_TRANSFORM_CALL, b"L_94B1E8:\n",
                   legacy=SCENE_TRANSFORM_LOOKUP + MISSING_SCENE_TRANSFORM_LEGACY + SCENE_TRANSFORM_CALL)
    # The optional update already has an exit before consuming its staged argument.
    scene_sources = [(path, path.read_bytes()) for path, _ in scene_sources]
    patch_function(parser, scene_sources, scene_update, SCENE_OBJECT_LOOKUP + SCENE_OBJECT_READ,
                   SCENE_OBJECT_LOOKUP + MISSING_SCENE_OBJECT + SCENE_OBJECT_READ, b"L_94BE05:\n")

    for writer, store, site, value, destination in (
        (b"void f_94E1D0(CPU *c) {", SCENE_GLOBAL_ASSIGN, b"94E559/assign", b"eax", b"L_94E1D0:\n"),
        (b"void f_94EB40(CPU *c) {", SCENE_GLOBAL_CLEAR, b"94EC2F/clear", b"0u", b"L_94EB40:\n"),
    ):
        writer_sources = [(path, path.read_bytes()) for path, _ in scene_sources]
        patch_function(parser, writer_sources, writer, store, trace_scene_global_write(store, site, value), destination)

    # Match the return address to the audited caller and preserve the existing return value.
    lookup_sources = [(path, path.read_bytes()) for path, original in sources if scene_lookup in original]
    patch_function(parser, lookup_sources, scene_lookup, prelude, b'#include "rt.h"\n' + prelude,
                   b"L_8B70FC:\n")
    lookup_sources = [(path, path.read_bytes()) for path, _ in lookup_sources]
    patch_function(parser, lookup_sources, scene_lookup, SCENE_LOOKUP_TEST,
                   SCENE_LOOKUP_SNAPSHOT, b"L_8B70FA:\n")
    lookup_sources = [(path, path.read_bytes()) for path, _ in lookup_sources]
    patch_function(parser, lookup_sources, scene_lookup, SCENE_LOOKUP_BRANCHES + SCENE_LOOKUP_ZERO + SCENE_LOOKUP_EXIT,
                   SCENE_LOOKUP_BRANCHES + SCENE_LOOKUP_ZERO + SCENE_LOOKUP_TRACE, SCENE_LOOKUP_EXIT,
                   legacy=SCENE_LOOKUP_DIAGNOSTICS_LEGACY + SCENE_LOOKUP_ZERO + SCENE_LOOKUP_EXIT)
    lookup_sources = [(path, path.read_bytes()) for path, _ in lookup_sources]
    patch_function(parser, lookup_sources, b"void f_8AA4C0(CPU *c) {", SCENE_PROCESS_ASSIGN,
                   SCENE_PROCESS_TRACE, b"L_8AA91F:\n")

    # The head of 0x11DE924 can be empty while its count is nonzero. Release
    # only a real object, then let the original code remove the head either way.
    queue_sources = [(path, path.read_bytes()) for path, original in sources if queue_cleanup in original]
    patch_function(parser, queue_sources, queue_cleanup, prelude, b'#include "rt.h"\n' + prelude,
                   b"L_868C53:\n")
    queue_sources = [(path, path.read_bytes()) for path, _ in queue_sources]
    lookup = (
        b"    esp -= 4; M32(esp) = 0x868C7Du; SPILL(); f_877A30(c); RELOAD();\n"
        b"    ecx = (uint32_t)(TL32((uint32_t)(eax)));\n"
    )
    release = (
        b"    ecx = (uint32_t)(add32(ecx, (uint32_t)0x1Cu, &f));\n"
        b"    esp -= 4; M32(esp) = 0x868C87u; SPILL(); f_401970(c); RELOAD();\n"
    )
    guarded_release = (
        b"    if (ecx) {\n"
        + b"".join(b"    " + line for line in release.splitlines(keepends=True))
        + b"    } else {\n"
        b"        static int reported;\n"
        b"        if (!__atomic_exchange_n(&reported, 1, __ATOMIC_RELAXED))\n"
        b'            LOG("queue 868C7D: skipped release of null entry at %08x", eax);\n'
        b"    }\n"
    )
    patch_function(parser, queue_sources, queue_cleanup, lookup + release, lookup + guarded_release,
                   b"    esp -= 4; M32(esp) = 0x868C95u; SPILL(); f_6BF8F0(c); RELOAD();\n")

    candidate_sources = [(path, path.read_bytes()) for path, original in sources if candidate_search in original]
    patch_function(parser, candidate_sources, candidate_search, prelude, b'#include "rt.h"\n' + prelude,
                   b"L_9F337C:\n")
    # Validate the virtual method before pushing the guest return address.
    # A failed lookup takes the same path as f_9F3390 returning no candidate.
    for entry, method, vtable, continuation in CANDIDATE_LOOKUPS:
        candidate_sources = [(path, path.read_bytes()) for path, _ in candidate_sources]
        before = (
            b"L_" + entry + b":\n"
            b"    " + method + b" = (uint32_t)(M32((uint32_t)(ebp + 0xFFFFFFDCu)));\n"
            b"    " + vtable + b" = (uint32_t)(TL32((uint32_t)(" + method + b")));\n"
            b"    ecx = (uint32_t)(M32((uint32_t)(ebp + 0xFFFFFFDCu)));\n"
            b"    " + method + b" = (uint32_t)(TL32((uint32_t)(" + vtable + b" + 0x1F4u)));\n"
        )
        after = (
            b"L_" + entry + b": {\n"
            b"    ecx = (uint32_t)(M32((uint32_t)(ebp + 0xFFFFFFDCu)));\n"
            b"    " + vtable + b" = ecx >= 0x10000u && ecx <= UINT32_MAX - 3u ? TL32(ecx) : 0;\n"
            b"    " + method + b" = " + vtable + b" >= 0x10000u && " + vtable
            + b" <= UINT32_MAX - 0x1F7u ? TL32(" + vtable + b" + 0x1F4u) : 0;\n"
            b"    if (!rt_is_callable(" + method + b")) {\n"
            b"        static int reported;\n"
            b"        if (!__atomic_exchange_n(&reported, 1, __ATOMIC_RELAXED))\n"
            b'            LOG("candidate search ' + entry + b': skipped object %08x vtable %08x method %08x", ecx, '
            + vtable + b", " + method + b");\n"
            b"        goto L_" + continuation + b";\n"
            b"    }\n"
            b"}\n"
        )
        patch_function(parser, candidate_sources, candidate_search, before, after, b"L_" + continuation + b":\n")


    # Check the actual second load, immediately before the refcount decrement.
    # Follow the existing null branch without modifying the array or the global shim.
    array_sources = [(p, p.read_bytes()) for p, orig in sources if release_array in orig]
    patch_function(parser, array_sources, release_array, prelude, b'#include "rt.h"\n' + prelude,
                   b"L_C3D9D6:\n")
    array_sources = [(p, p.read_bytes()) for p, _ in array_sources]
    call = b"    esp -= 4; M32(esp) = 0xC3D9E0u; SPILL(); f_44DD60(c); RELOAD();\n"
    guard = b"""    if (ecx < 0x10000u || ecx > UINT32_MAX - 11u) {
        static unsigned reports;
        unsigned n = __atomic_fetch_add(&reports, 1u, __ATOMIC_RELAXED);
        if (n < 16u || !(n & (n - 1u)))
            LOG("array-release: site=C3D9D6 skipped=%08x owner=%08x base=%08x slot=%08x index=%u count=%u hit=%u",
                ecx, M32(ebp-32u), M32(ebp-24u), edx, M32(ebp-4u), M32(ebp-28u), n+1u);
        goto L_C3D9E0;
    }
"""
    patch_function(parser, array_sources, release_array, call, guard + call, b"L_C3D9E0:\n")

    # This list is drained under the guest critical section at 0x11F3330.
    # Do not unlink one node and free another if the two head reads disagree.
    def list_patch(symbol, old, new, label):
        fresh = [(p, p.read_bytes()) for p, orig in sources if symbol in orig]
        patch_function(parser, fresh, symbol, old, new, label)

    list_patch(list_pop, prelude, b'#include "rt.h"\n' + prelude, b"L_7B5390:\n")
    load = b"""    M32((uint32_t)(ebp + 0xFFFFFFF8u)) = (uint32_t)(ecx);
    edx = (uint32_t)(M32((uint32_t)(ebp + 0xFFFFFFF4u)));
    eax = (uint32_t)(TL32((uint32_t)(edx)));
    ecx = (uint32_t)(M32((uint32_t)(ebp + 0xFFFFFFF4u)));
"""
    deref = b"    edx = (uint32_t)(TL32((uint32_t)(eax)));\n"
    safe = b"""    if (ecx == 0x11F3318u && (!eax || eax != M32(ebp - 8u))) {
        static unsigned reports;
        if (__atomic_fetch_add(&reports, 1u, __ATOMIC_RELAXED) < 8u)
            LOG("list-pop 7B5390: first=%08x second=%08x ret=%08x", M32(ebp-8u), eax, M32(ebp+4u));
        eax = 0;
        esp = ebp;
        ebp = M32(esp);
        esp += 8; SPILL(); return;
    }
"""
    list_patch(list_pop, load + deref, load + safe + deref, b"L_7B53CD:\n")

    # Reuse the existing empty-list exit including its lock release and SEH restore.
    # The count is stale only if BOTH ends are empty. Never drop a surviving tail.
    list_patch(list_read, prelude, b'#include "rt.h"\n' + prelude, b"L_A07580:\n")
    empty = b"L_A075C4:\n"
    repair = b"""    if (!TL32(0x11F3318u)) {
        uint32_t tail = TL32(0x11F331Cu), count = TL32(0x11F3320u);
        if (count) {
            static unsigned reports;
            if (__atomic_fetch_add(&reports, 1u, __ATOMIC_RELAXED) < 8u)
                LOG("list-empty A07580: tail=%08x count=%u pop=%u", tail, count, M8(ebp+8u));
            if (!tail && !TL32(0x11F3318u)) TS32(0x11F3320u, 0u);
        }
    }
"""
    # Do not add work to a normal empty lookup.
    found = b"L_A075E4:\n"
    list_patch(list_read, found, found + b"    if (!TL32(0x11F3318u)) goto nv_empty_A07580;\n", empty)
    list_patch(list_read, empty, b"nv_empty_A07580:\n" + repair + empty,
               b"L_A0767C:\n")
    pop = b"    esp -= 4; M32(esp) = 0xA075F6u; SPILL(); f_7B5390(c); RELOAD();\n"
    list_patch(list_read, pop, pop + b"    if (!eax && !TL32(0x11F3318u)) goto nv_empty_A07580;\n", empty)
    peek = b"L_A07654:\n    eax = (uint32_t)(TL32((uint32_t)(0x11F3318u)));\n"
    list_patch(list_read, peek, peek + b"    if (!eax) goto nv_empty_A07580;\n", empty)

    # A missing head with a surviving tail must not spin in the count-driven loop.
    drain = b"""    esp -= 4; M32(esp) = 0xA04293u; SPILL(); f_A07580(c); RELOAD();
    esp = (uint32_t)(add32(esp, (uint32_t)0x4u, &f));
"""
    list_patch(list_drain, drain, drain + b"    if (!eax && !TL32(0x11F3318u)) goto L_A04373;\n",
               b"L_A04373:\n")


if __name__ == "__main__":
    main()

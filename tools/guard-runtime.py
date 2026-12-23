"""Apply local runtime guards to the verified Steam build."""

import argparse
import hashlib
import re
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
    # Optional A/B instrumentation inserts observations inside the texture
    # guards. Ignore only those standalone calls when checking idempotence.
    checked = code
    if b"nv_trace_node(" in code and b"B6D" in after:
        checked = re.sub(rb"(?m)^ +nv_trace_node\([^\n]+\);\n", b"", code)
    if checked.count(after) == 1:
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


def guard_shader_lights(folder):
    """Keep the count and iterator predicates in sync for the verified build."""
    path = folder / "exe_40.c"
    raw = path.read_bytes()
    nl = b"\r\n" if b"\r\n" in raw else b"\n"
    s = raw.replace(nl,b"\n").decode()
    for fn,site,container,light,skip in (
        ("B70590","B705BA","eax","edx","B705C6"),
        ("B70590","B705E5","eax","edx","B705F1"),
        ("B70600","B70632","eax","edx","B70645"),
        ("B70600","B70664","eax","edx","B70677"),
        ("B70680","B706B2","eax","edi","B706BD"),
        ("B70680","B706E1","eax","ecx","B706EC"),
        ("B70700","B70732","eax","edi","B70745"),
        ("B70700","B70769","eax","ecx","B7077C"),
        ("B70790","B707B9","edx","edx","B707C6"),
        ("B707D0","B707F9","ecx","esi","B7080F"),
    ):
        start = s.index('void f_'+fn+'(CPU *c) {')
        end = s.index('\n}',start)
        old = f'L_{site}:\n    {light} = (uint32_t)(TL32((uint32_t)({container} + 0xF8u)));\n'
        new = f'''L_{site}:
    {{
        uint32_t nv_light_entry = {container};
        {light} = (uint32_t)(TL32((uint32_t)(nv_light_entry + 0xF8u)));
        if ({light} < 0x10000u || {light} > UINT32_MAX - 0x30u) {{
            static unsigned reports;
            unsigned n = __atomic_fetch_add(&reports, 1u, __ATOMIC_RELAXED);
            if (n < 8u || !(n & (n+1u)))
                LOG("nv-light site={site} owner=%08x entry=%08x light=%08x caller=%08x count=%u",
                    c->r[1], nv_light_entry, {light}, M32(c->r[4]), n+1u);
            goto L_{skip};
        }}
    }}
'''
        if new in s[start:end]:
            continue
        if s.count(old,start,end)!=1 or f'L_{skip}:\n' not in s[start:end]:
            raise ValueError(f"unexpected shader light loop at {site}")
        s = s[:start]+s[start:end].replace(old,new)+s[end:]
    result=s.encode().replace(b"\n",nl)
    if result!=raw:
        tmp=path.with_suffix('.lights.tmp')
        tmp.write_bytes(result)
        tmp.replace(path)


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
    record_copy = b"void f_ADAD80(CPU *c) {"
    node_search = b"void f_B6D5E0(CPU *c) {"
    transforms = b"void f_C79680(CPU *c) {"
    resize = b"void f_AA4150(CPU *c) {"
    reconnect = b"void f_6C3BA0(CPU *c) {"
    prop = b"void f_A59D30(CPU *c) {"
    sources = []
    for source in args.generated_dir.glob("exe_[0-9][0-9].c"):
        original = source.read_bytes()
        if any(symbol in original for symbol in
               (media, dependencies, transition, cleanup, outdoor, outdoor_reference, outdoor_release, exterior_draw, reconnect,
                load_object, load_descriptor, scene_update, scene_lookup, candidate_search, queue_cleanup, release_array,
                list_pop, list_read, list_drain, record_copy, node_search, transforms, resize, prop)):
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

    # NiAVObject property lookup. The next list node is already in ESI.
    # Continue the original search without pushing a guest return address.
    list_patch(prop, prop, b'#include "rt.h"\n' + prop, b"L_A59D6C:\n")
    prop_read = b"""L_A59D5C:
    eax = (uint32_t)(TL32((uint32_t)(edi)));
    edx = (uint32_t)(TL32((uint32_t)(eax + 0x8Cu)));
    ecx = (uint32_t)(edi);
"""
    prop_checked = br"""L_A59D5C:
    eax = edx = 0;
    if (edi >= 0x10000u && edi <= 0xfffffffcu && !(edi & 3u)) {
        eax = TL32(edi);
        if (eax >= 0x10000u && eax <= 0xffffff70u && !(eax & 3u))
            edx = TL32(eax + 0x8cu);
    }
    if (!edx || !rt_is_callable(edx)) {
        static unsigned invalid_property_reports;
        unsigned n = __atomic_add_fetch(&invalid_property_reports, 1u, __ATOMIC_RELAXED);
        if (n <= 4 || !(n & (n - 1u)))
            fprintf(stderr, "FNVProperty: skip #%u type=%u object=%08x table=%08x target=%08x\n",
                    n, ebx, edi, eax, edx);
        goto L_A59D6C;
    }
    ecx = (uint32_t)(edi);
"""
    list_patch(prop, prop_read, prop_checked, b"L_A59D6C:\n")

    # Tile::UpdateTile holds the menu lock. Reject a bad model before switching
    # render heaps. The normal unlock epilogue also restores FS and returns false.
    tile = b"void f_A04640(CPU *c) {"
    delete = b"void f_A08A20(CPU *c) {"
    tile_helpers = b"""/* NV_TILE_MODEL: samples are observations, not object identities. */
static int nv_tile_invalid(uint32_t p) {
    return p && (p < 0x10000u || p > UINT32_MAX - 0x1bu);
}
static void nv_tile_observe(uint32_t owner, uint32_t model, uint32_t site, uint32_t caller) {
    struct sample { uint32_t owner, model, site; };
    static __thread struct sample history[256];
    static unsigned reports;
    struct sample *prev = &history[((owner >> 3) ^ (owner >> 12)) & 255u];
    if (nv_tile_invalid(model)) {
        unsigned n = __atomic_fetch_add(&reports, 1u, __ATOMIC_RELAXED);
        if (n < 16u || !(n & (n-1u))) {
            LOG("tile-model site=%08x owner=%08x model=%08x flags=%08x vtbl=%08x caller=%08x matched=%u prior=%08x prior_site=%08x count=%u",
                site, owner, model, TL32(owner+0x30u), TL32(owner), caller,
                (unsigned)(prev->owner==owner), prev->model, prev->site, n+1u);
        }
        return;
    }
    *prev = (struct sample){owner, model, site};
}
"""
    list_patch(tile, tile + b"\n", tile_helpers + tile + b"\n", b"L_A04640:\n")
    entry = b"L_A04694:\n"
    list_patch(tile, entry, entry + b"""    {
        uint32_t model = TL32(eax + 0x2cu);
        nv_tile_observe(eax, model, 0xA04694u, M32(ebp+4u));
        if (nv_tile_invalid(model)) goto L_A06DA7;
    }
""", b"L_A04640:\n")
    # A direct call may bypass UpdateTile. Check the saved pointer itself.
    saved = b"""    M32((uint32_t)(ebp + 0xFFFFFFECu)) = (uint32_t)(edx);
    (void)sub32(M32((uint32_t)(ebp + 0xFFFFFFECu)), (uint32_t)0x0u, &f);
    if (!f.zf) goto L_A08A62;
"""
    list_patch(delete, saved, b"""    nv_tile_observe(eax, edx, 0xA08A20u, M32(ebp+4u));
    if (nv_tile_invalid(edx)) goto L_A08B0A;
""" + saved, b"L_A08B0A:\n")
    # Observe the result of the virtual model callback, including replacement.
    callback = b"""    (void)logic32((uint32_t)(eax & eax), &f);
    if (f.zf) goto L_A0475C;
    goto L_A04709;
"""
    list_patch(tile, callback, b"""    {
        uint32_t owner = M32(ebp-0x3e8u);
        uint32_t model = TL32(owner+0x2cu);
        nv_tile_observe(owner, model, 0xA04705u, M32(ebp+4u));
        if (nv_tile_invalid(model)) goto L_A06D43;
    }
""" + callback, b"L_A0475C:\n")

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

    # ADADDE retains record->ref and ADAEDB later releases that same field.
    # Normalize only protected-page references before either operation.
    list_patch(record_copy, prelude, b'#include "rt.h"\n' + prelude, b"L_ADAD80:\n")
    copy = b"""    { uint32_t v_ = edx; esp -= 4; M32(esp) = v_; }
    ecx = (uint32_t)((uint32_t)(ebp + 0xFFFFFFF0u));
    esp -= 4; M32(esp) = 0xADADDEu; SPILL(); f_6E5CC0(c); RELOAD();
"""
    normalize = b"""    {
        uint32_t ref = TL32(edx);
        if (ref && ref < 0x10000u && !(edx & 3u) &&
            __atomic_compare_exchange_n((uint32_t *)(MEM + edx), &ref, 0u, 0,
                                        __ATOMIC_RELAXED, __ATOMIC_RELAXED)) {
            static unsigned reports;
            if (__atomic_fetch_add(&reports, 1u, __ATOMIC_RELAXED) < 8u)
                LOG("record-ref ADAD80: record=%08x invalid=%08x ret=%08x",
                    edx - 0x10u, ref, M32(ebp + 4u));
        }
    }
"""
    list_patch(record_copy, copy, normalize + copy, b"L_ADAE55:\n")

    # A low payload (observed 1) cannot be dereferenced. Follow the original
    # non-match branch without unlinking the node or modifying its payload.
    list_patch(node_search, prelude, b'#include "rt.h"\n' + prelude, b"L_B6D5E0:\n")
    payload = b"""L_B6D73E:
    esi = (uint32_t)(TL32((uint32_t)(edi + 0x8u)));
"""
    skip = b"""    if (esi < 0x10000u) {
        static unsigned reports;
        if (__atomic_fetch_add(&reports, 1u, __ATOMIC_RELAXED) < 8u)
            LOG("node-skip B6D73E: owner=%08x node=%08x payload=%08x", ebx, edi, esi);
        goto L_B6D815;
    }
"""
    list_patch(node_search, payload, payload + skip,
               b"L_B6D815:\n    edi = (uint32_t)(TL32((uint32_t)(edi)));\n")

    # B6DA10 transfers payloads from owner+84 to owner+78. Remember the
    # latest insertion at each hashed node address without retaining objects.
    history = b"""static uint64_t nv_recent_nodes[4096];
static inline unsigned nv_node_slot(uint32_t node) {
    return ((node >> 2) * 2654435761u) >> 20;
}

"""
    list_patch(node_search, node_search, history + node_search, b"L_B6D5E0:\n")
    source = b"""L_B6DC65:
    ecx = (uint32_t)(TL32((uint32_t)(eax + 0x8u)));
"""
    list_patch(node_search, source, source + b"""    if (ecx < 0x10000u) {
        static unsigned reports;
        if (__atomic_fetch_add(&reports, 1u, __ATOMIC_RELAXED) < 8u)
            LOG("node-transfer B6DC65: owner=%08x node=%08x payload=%08x", edi, eax, ecx);
        goto L_B6DC70;
    }
""", b"L_B6DC70:\n")
    append = b"    esp -= 4; M32(esp) = 0xB6DC99u; SPILL(); f_B58570(c); RELOAD();\n"
    list_patch(node_search, append, append + b"""    __atomic_store_n(&nv_recent_nodes[nv_node_slot(eax)],
        ((uint64_t)eax << 32) | M32(esp + 0x34u), __ATOMIC_RELAXED);
""", b"L_B6DC8C:\n")
    visit = b"""L_B6DD12:
    (void)sub8(M8((uint32_t)(esp + 0x18u)), (uint8_t)0x0u, &f);
    esi = (uint32_t)(TL32((uint32_t)(eax + 0x8u)));
"""
    # Preserve the normal next-node path, including the iterator stack slot.
    list_patch(node_search, visit, visit + b"""    if (esi < 0x10000u) {
        static unsigned reports;
        if (__atomic_fetch_add(&reports, 1u, __ATOMIC_RELAXED) < 32u) {
            uint64_t old = __atomic_load_n(&nv_recent_nodes[nv_node_slot(eax)], __ATOMIC_RELAXED);
            LOG("node-skip B6DD12: owner=%08x node=%08x payload=%08x matched=%u last_input=%08x",
                ebp - 0x78u, eax, esi, (unsigned)((old >> 32) == eax), (uint32_t)old);
        }
        goto L_B6DD69;
    }
""", b"L_B6DD69:\n    eax = (uint32_t)(TL32((uint32_t)(eax)));\n")

    # A missing object must not turn into a matrix at address 0x34.
    # Mirror the C799AA cursor updates without writing a transform or its flags.
    list_patch(transforms, prelude, b'#include "rt.h"\n' + prelude, b"L_C79680:\n")
    entry = b"""L_C796E0:
    eax = (uint32_t)(TL32((uint32_t)(esi + 0xA4u)));
    ecx = (uint32_t)(TL32((uint32_t)(ebx + eax)));
"""
    offset = b"    ecx = (uint32_t)(add32(ecx, (uint32_t)0x34u, &f));\n"
    missing = b"""    if (!ecx) {
        static unsigned reports;
        if (__atomic_fetch_add(&reports, 1u, __ATOMIC_RELAXED) < 8u)
            LOG("transform-skip C796E0: owner=%08x table=%08x index=%u count=%u",
                esi, eax, ebx / 4u, M32(esp + 0x38u));
        M32(esp + 0x1Cu) += 1u;
        M32(esp + 0x20u) += 0x30u;
        ebx += 4u;
        M32(esp + 0x2Cu) = ebx;
        M32(esp + 0x24u) = sub32(M32(esp + 0x24u), 1u, &f);
        if (!f.zf) goto L_C796E0;
        goto L_C799FB;
    }
"""
    # All three sites live in the same generated unit in the verified build.
    helpers = b"""#ifdef LB_NV_TRANSFORM_TRACE
#include <time.h>
#include <unistd.h>
static uint64_t nv_pose_time(void) {
    struct timespec t;
    clock_gettime(CLOCK_BOOTTIME, &t);
    return (uint64_t)t.tv_sec * 1000000000ull + t.tv_nsec;
}
#endif
static inline uint32_t nv_pose_target(uint32_t owner, uint32_t index, uint32_t expected, unsigned site) {
    uint32_t size = TL32(owner + 0xA8u);
    uint32_t capacity = TL32(owner + 0xACu);
    uint32_t table = TL32(owner + 0xA4u);
    uint32_t value = 0;
    const char *reason;
    if (index >= size) reason = "length";
    else if (index >= capacity) reason = "capacity";
    else if (table < 0x10000u || (table & 3u) || index > (UINT32_MAX - table) / 4u)
        reason = "table";
    else {
        value = __atomic_load_n((uint32_t *)(MEM + table + 4u * index), __ATOMIC_ACQUIRE);
        if (value >= 0x10000u && value <= UINT32_MAX - 0x63u) return value;
        reason = value ? "invalid" : "null";
    }
#ifdef LB_NV_TRANSFORM_TRACE
    // Suppress identical consecutive misses per slot on this thread.
    static _Thread_local struct { uint32_t owner, table, size, cap, value, index, expected; } seen[2][64];
    __typeof__(seen[0][0]) *last = &seen[site][index % 64];
    if (last->owner != owner || last->table != table || last->size != size ||
        last->cap != capacity || last->value != value || last->index != index || last->expected != expected) {
        *last = (__typeof__(*last)){owner, table, size, capacity, value, index, expected};
        static unsigned misses;
        if (__atomic_fetch_add(&misses, 1u, __ATOMIC_RELAXED) < 2048u)
            LOG("pose-miss ns=%llu tid=%d site=%s owner=%08x table=%08x index=%u expected=%u size=%u cap=%u value=%08x reason=%s",
                (unsigned long long)nv_pose_time(), (int)gettid(), site ? "C79AB9" : "C796E0",
                owner, table, index, expected, size, capacity, value, reason);
    }
#endif
    return 0;
}

"""
    list_patch(transforms, transforms, helpers + transforms, b"L_C79680:\n")
    checked = b"""L_C796E0:
    ecx = nv_pose_target(esi, ebx / 4u, M32(esp + 0x38u), 0);
    if (!ecx) {
""" + missing[missing.index(b"        M32(esp + 0x1Cu)"):]
    patch_function(parser, [(p, p.read_bytes()) for p, orig in sources if transforms in orig],
                   transforms, entry + offset, checked + offset,
                   b"L_C799FB:\n    edi = (uint32_t)(M32((uint32_t)(esp + 0x38u)));\n",
                   legacy=entry + missing + offset)

    target = b"""L_C79AB9:
    eax = (uint32_t)(TL32((uint32_t)(esi + 0xA4u)));
    edx = (uint32_t)(TL32((uint32_t)(eax + ecx*4)));
"""
    list_patch(transforms, target, b"""L_C79AB9:
    edx = nv_pose_target(esi, ecx, M32(esp + 0x20u), 1);
""", b"L_C79A50:\n")
    # Finish internal pose processing, then bypass only the external writeback.
    write = b"L_C79CB4:\n"
    list_patch(transforms, write, write + b"    if (!M32(esp + 0x18u)) goto L_C79D2A;\n",
               b"L_C79D2A:\n")
    insert = b"""    esp -= 4; M32(esp) = 0xC7B5BDu; SPILL(); f_761540(c); RELOAD();
    edx = (uint32_t)(TL32((uint32_t)(ebx + 0x4u)));
"""
    store = b"    TS32((uint32_t)(edx + eax*4), (uint32_t)(esi));\n"
    publish = b"""    {
#ifdef LB_NV_TRANSFORM_TRACE
        uint64_t reserved = nv_pose_time();
#endif
        __atomic_store_n((uint32_t *)(MEM + (uint32_t)(edx + eax*4)), esi, __ATOMIC_RELEASE);
#ifdef LB_NV_TRANSFORM_TRACE
        uint64_t written = nv_pose_time();
        static unsigned entries;
        unsigned seq = __atomic_fetch_add(&entries, 1u, __ATOMIC_RELAXED);
        if (seq < 8192u)
            LOG("pose-add reserved=%llu written=%llu tid=%d owner=%08x table=%08x index=%u size=%u cap=%u value=%08x",
                (unsigned long long)reserved, (unsigned long long)written, (int)gettid(),
                ebx - 0xA0u, edx, eax, TL32(ebx + 8u), TL32(ebx + 12u), esi);
        else if (seq == 8192u) LOG("pose-add trace limit reached");
#endif
    }
"""
    list_patch(transforms, insert + store, insert + publish, b"L_C7B4F0:\n")

    # Only trace reallocations of the active pose table on this thread.
    # No heap calls or log writes while the allocator holds the old buffer.
    trace = b"""#ifdef LB_NV_TRANSFORM_TRACE
_Thread_local uint32_t nv_pose_copy[5]; /* old table, usable, copied, dst[2], dst[3] */
#endif
"""
    list_patch(resize, resize, trace + resize, b"L_AA4150:\n")
    size_call = b"    esp -= 4; M32(esp) = 0xAA416Cu; SPILL(); f_AA44C0(c); RELOAD();\n"
    list_patch(resize, size_call, size_call + b"""#ifdef LB_NV_TRANSFORM_TRACE
    if (nv_pose_copy[0] && nv_pose_copy[0] == M32(ebp + 8u)) nv_pose_copy[1] = eax;
#endif
""", b"L_AA4192:\n")
    copy_call = b"    esp -= 4; M32(esp) = 0xAA41A3u; SPILL(); f_EC44D0(c); RELOAD();\n"
    list_patch(resize, copy_call, copy_call + b"""#ifdef LB_NV_TRANSFORM_TRACE
    if (nv_pose_copy[0] && nv_pose_copy[0] == M32(ebp + 8u)) {
        uint32_t dst = M32(esp);
        nv_pose_copy[2] = M32(esp + 8u);
        if (dst && nv_pose_copy[2] >= 16u) {
            nv_pose_copy[3] = TL32(dst + 8u);
            nv_pose_copy[4] = TL32(dst + 12u);
        }
    }
#endif
""", b"L_AA41D3:\n")
    start = b"""#ifdef LB_NV_TRANSFORM_TRACE
    {
        extern _Thread_local uint32_t nv_pose_copy[5];
        uint32_t old = TL32(ebx + 4u), used = TL32(ebx + 8u), cap = TL32(ebx + 12u);
        uint32_t prior2 = 0, prior3 = 0;
        if (old && used >= 4u && cap >= used) {
            prior2 = TL32(old + 8u);
            prior3 = TL32(old + 12u);
        }
        nv_pose_copy[0] = used && used == cap ? old : 0;
        nv_pose_copy[1] = nv_pose_copy[2] = UINT32_MAX;
        nv_pose_copy[3] = nv_pose_copy[4] = 0;
#endif
"""
    end = b"""#ifdef LB_NV_TRANSFORM_TRACE
        nv_pose_copy[0] = 0;
        static unsigned samples;
        if (edx && eax >= 3u && eax < TL32(ebx + 12u) &&
            __atomic_fetch_add(&samples, 1u, __ATOMIC_RELAXED) < 8192u)
            LOG("pose-step ns=%llu tid=%d owner=%08x index=%u old=%08x new=%08x used=%u cap=%u before=%08x,%08x usable=%d copied=%d immediate=%08x,%08x after=%08x,%08x",
                (unsigned long long)nv_pose_time(), (int)gettid(), ebx - 0xA0u, eax, old, edx,
                used, cap, prior2, prior3, (int)nv_pose_copy[1], (int)nv_pose_copy[2],
                nv_pose_copy[3], nv_pose_copy[4], TL32(edx + 8u), TL32(edx + 12u));
    }
#endif
"""
    list_patch(transforms, insert + publish, start + insert + publish + end, b"L_C7B4F0:\n")
    guard_shader_lights(args.generated_dir)
    # ReconnectPortals can observe a non-null sentinel while restoring the world.
    # Skip only this portal before pushing the return address of GetTriangleCount.
    for address, skip in (("6C3C83", "6C3C3E"), ("6C3DAF", "6C3D6A")):
        call = f"    esp -= 4; M32(esp) = 0x{address}u; SPILL(); f_558200(c); RELOAD();".encode()
        guard = f"""    if (ecx < 0x10000u || ecx > 0xffffffbcu) {{
        static int reported;
        if (!__atomic_exchange_n(&reported, 1, __ATOMIC_RELAXED))
            LOG("FNVPortal: invalid mesh=%08x site={address}", ecx);
        goto L_{skip};
    }}
""".encode()
        list_patch(reconnect, call, guard + call, f"L_{skip}:\n".encode())


if __name__ == "__main__":
    main()

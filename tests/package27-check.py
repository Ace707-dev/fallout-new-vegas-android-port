"""Validate the CPU27 A/B package against a completed PGO build."""
from pathlib import Path
import json
import re
from zipfile import ZipFile

root = Path(__file__).resolve().parents[1] / ".work"
tree = root / "alpha1"
out = tree / "pgo-use"
sites = json.loads((out / "sites.json").read_text())
graph = (tree / "build/pilot.ninja").read_text(encoding="utf8")
modules = []
for entry in graph.split("\nbuild "):
    if "-fprofile-instr-use=" in entry:
        modules.append(int(re.search(r"/exe_(\d+)\.c\.o:", entry)[1]))
assert sorted(modules) == sorted(sites["units"])
assert "-fprofile-instr-generate" not in graph

with ZipFile(root / "new-vegas-cpu27-optimized.apk") as apk:
    assert apk.testzip() is None
    assert not any(n.endswith((".profraw", ".profdata")) for n in apk.namelist())
    for native in ("game/libmain.so", "dxvk/libdxvk_d3d9.so", "SDL2/libSDL2.so"):
        packaged = apk.read("lib/arm64-v8a/" + Path(native).name)
        assert packaged == (out / native).read_bytes(), native
    main = apk.read("lib/arm64-v8a/libmain.so")
    for marker in (b"__llvm_prf_cnts", b"__llvm_prf_data", b"FNV PGO session=", b"__llvm_profile_write_buffer"):
        assert marker not in main, marker
    assert b"native-w.tsv" in main
    dex = apk.read("classes.dex")
    for marker in (b"CPU27 A W=0", b"CPU27 B W=87", b"pgo27Preset"):
        assert marker in dex
    assert b"FNV_PROFILE_DIR" not in dex
print("PASS: PGO use on", len(modules), "modules, A/B, exact ARM64 libraries, no LLVM training")

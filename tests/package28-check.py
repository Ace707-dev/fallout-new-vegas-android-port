"""Verify A/B packaging and the actual shared objects produced by both graphs."""
from pathlib import Path
import json,subprocess,sys,re,hashlib
from zipfile import ZipFile

root=Path(__file__).resolve().parents[1]/'.work'
tree=root/'alpha1'
out=tree/'cpu28'
elf=Path(sys.argv[1])/'llvm-readelf.exe'
profiled=(tree/'build/pilot.ninja').read_text(encoding='utf8')
control=(tree/'build/control28.ninja').read_text(encoding='utf8')
units=json.loads((out/'sites.json').read_text())['units']
assert sorted(int(re.search(r'/exe_(\d+)\.c\.o:',entry)[1]) for entry in profiled.split('\nbuild ') if '-fprofile-instr-use' in entry)==units
assert '-fprofile' not in control
assert re.sub(r'-fprofile-instr-use="[^"]+" ','',profiled)==control.replace('  SONAME = libcontrol28.so','  SONAME = libmain.so')
with ZipFile(root/'new-vegas-cpu28-ab.apk') as apk:
    assert apk.testzip() is None
    assert not any(p.endswith(('.profraw','.profdata')) for p in apk.namelist())
    dex=apk.read('classes.dex')
    for mark in ('cpu28Preset','control28','A-noPGO','B-PGO','Sin PGO','Con PGO'):
        assert mark.encode() in dex,mark
    assert b'FNV_PROFILE_DIR' not in dex
    hashes=set()
    for name in ('libcontrol28.so','libmain.so'):
        lib=out/'game'/name
        data=apk.read('lib/arm64-v8a/'+name)
        assert data==lib.read_bytes()
        dyn=subprocess.check_output([str(elf),'-d',str(lib)],text=True)
        assert f'Library soname: [{name}]' in dyn
        for mark in (b'FNV28 reject',b'FNV28 variant',b'FNV28 counters',b'FNVContext',b'SDL_main'):
            assert mark in data,mark
        assert b'__llvm_prf_cnts' not in data and b'FNV PGO session=' not in data
        hashes.add(hashlib.sha256(data).hexdigest())
        print(name,len(data))
    assert len(hashes)==2
print("PASS: same compilation settings except for PGO and SONAME, 2 distinct libraries, diagnostics and A/B launcher")

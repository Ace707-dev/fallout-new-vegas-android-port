"""Check a locally signed ARM64 candidate using the Android SDK."""
import argparse
from pathlib import Path
from zipfile import ZipFile
import hashlib
import subprocess

def require(condition, message):
    if not condition:
        raise SystemExit(message)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("apk", type=Path)
    p.add_argument("--sdk", type=Path, required=True)
    p.add_argument("--jdk", type=Path, required=True)
    args = p.parse_args()
    tools = args.sdk / 'build-tools/35.0.0'
    apk = args.apk
    def output(*cmd):
        return subprocess.check_output(cmd, text=True, encoding='utf8', errors='replace')
    badging = output(tools/'aapt.exe', 'dump','badging', apk)
    for item in ("name='dev.ace707.fnv'", "versionCode='4'", "versionName='0.1.0-alpha.4'",
                 "sdkVersion:'28'", "targetSdkVersion:'30'", "android.permission.MANAGE_EXTERNAL_STORAGE", "native-code: 'arm64-v8a'", "name='local.fnv.runtime.LauncherActivity'"):
        require(item in badging, 'Missing attribute ' + item)
    require('application-debuggable' not in badging, 'Debugging enabled')
    signature = output(args.jdk/'bin/java.exe','-jar',tools/'lib/apksigner.jar',
                       'verify','--print-certs',apk)
    require('Android Debug' not in signature, 'Debug signer')
    output(tools/'zipalign.exe','-c','-P','16','4',apk)
    with ZipFile(apk) as z:
        names = z.namelist()
        require(len(names) == len(set(names)) and z.testzip() is None, 'Duplicate or corrupt entry')
        expected = {'AndroidManifest.xml','classes.dex','resources.arsc',
                    'res/drawable/ic_launcher.xml','res/mipmap-anydpi-v26/ic_launcher.xml'}
        expected.update('lib/arm64-v8a/'+lib for lib in
                        ('libmain.so','libSDL2.so','libdxvk_d3d9.so','libc++_shared.so'))
        for name in names:
            require(name in expected or (name.startswith('META-INF/') and
                    name.endswith(('.MF','.RSA','.SF','.EC'))), 'Unexpected entry ' + name)
        require(expected.issubset(names), 'Missing component')
        native = z.read('lib/arm64-v8a/libmain.so')
        for marker in (b'FNVBatch', b'FNVDrawMap', b'FNVStrip', b'debug.fnv.strip',
                       b'partDirect=', b'perf5: boot='):
            require(marker not in native, 'Experimental code present ' + repr(marker))
        require(native.count(b'FNVPortal:') == 2, 'Portal guards missing')
        dex = z.read('classes.dex')
        for key in (b'DXVK_FRAME_RATE', b'FO3SAVEGAME', b'diagnostics/crashes'):
            require(key in dex, 'Missing launcher marker ' + repr(key))
    actual = hashlib.sha256(apk.read_bytes()).hexdigest()
    require(Path(str(apk)+'.sha256').read_text().split()[0]==actual,'Digest mismatch')
    print('PASS package, version, signature, alignment, contents and SHA-256', actual)
    print('The native library contains translated game code. This test does not clear redistribution.')

if __name__ == '__main__':
    main()

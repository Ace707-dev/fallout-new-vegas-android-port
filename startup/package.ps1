param(
    [Parameter(Mandatory)][string]$Jdk,
    [string]$Sdk = "$env:LOCALAPPDATA\Android\Sdk",
    [switch]$JavaOnly,
    [switch]$Release,
    [switch]$CacheExperiment,
    [switch]$Phase2,
    [switch]$Phase3,
    [switch]$Phase4,
    [switch]$Phase5,
    [switch]$Cpu26Side,
    [switch]$Train27,
    [string]$KeyStore,
    [string]$KeyAlias = 'fnv',
    [string]$Source,
    [string]$NativeBuild
)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$task = Join-Path $root '.work'
$repo = Join-Path $root 'Skyrim_Android'
if ($Source) { $repo = (Resolve-Path -LiteralPath $Source).Path }
$env:JAVA_HOME = (Resolve-Path -LiteralPath $Jdk).Path
$buildTools = Join-Path $Sdk 'build-tools\35.0.0'
$platform = Join-Path $Sdk 'platforms\android-34\android.jar'
$work = Join-Path $task 'apk-build'
if ($Release) { $work = Join-Path $task 'alpha-package' }
$classes = Join-Path $work ('classes-' + [guid]::NewGuid().ToString('N'))
$build = Join-Path $task 'build-android'
if ($NativeBuild) { $build = (Resolve-Path -LiteralPath $NativeBuild).Path }
New-Item -ItemType Directory -Path $classes -Force | Out-Null

function Invoke-Checked([string]$Program, [string[]]$Arguments) {
    & $Program @Arguments
    if ($LASTEXITCODE -ne 0) { throw "$Program exited with status $LASTEXITCODE." }
}

$java = Join-Path $env:JAVA_HOME 'bin'
$javaSources = @(Get-ChildItem -LiteralPath (Join-Path $repo 'android\app\src\main\java\org\libsdl\app') -Filter '*.java' | ForEach-Object FullName)
$javaSources += @(Get-ChildItem -LiteralPath $PSScriptRoot -Filter '*.java' | ForEach-Object FullName)
if ($CacheExperiment -and $Release) { throw 'Use a development APK for the cache experiment.' }
if ($Phase5) { $Phase4 = $true }
if ($Cpu26Side -and (!$Phase5 -or $Train27 -or (Split-Path -Leaf $build) -ne 'phase5-build')) {
    throw 'Use -Cpu26Side only with -CacheExperiment -Phase5 -NativeBuild .work/alpha1/phase5-build.'
}
$wFlag = if ($Phase5) { 'true' } else { 'false' }
if ($Phase4) { $Phase3 = $true }
$cullFlag = if ($Phase4) { 'true' } else { 'false' }
if ($Phase3) { $Phase2 = $true }
$transformFlag = if ($Phase3) { 'true' } else { 'false' }
if ($Phase2 -and !$CacheExperiment) { throw 'Phase2 requires CacheExperiment.' }
$profileFlag = if ($Phase2) { 'true' } else { 'false' }
$cpu29 = if ($Phase5 -and !$Train27 -and (Split-Path -Leaf $build) -eq 'cpu29') { 'true' } else { 'false' }
$cpu28 = if ($Phase5 -and !$Train27 -and (Split-Path -Leaf $build) -eq 'cpu28') { 'true' } else { 'false' }
$optimized27 = if ($Phase5 -and !$Train27 -and (Split-Path -Leaf $build) -eq 'pgo-use') { 'true' } else { 'false' }
$variant = Join-Path $work 'BuildVariant.java'
$flag = if ($CacheExperiment) { 'true' } else { 'false' }
[IO.File]::WriteAllText($variant,"package local.fnv.runtime; final class BuildVariant { static final boolean CACHE = $flag; static final boolean PHASE2 = $profileFlag; static final boolean PHASE3 = $transformFlag; static final boolean PHASE4 = $cullFlag; static final boolean PHASE5 = $wFlag; static final boolean PGO27 = $optimized27; static final boolean CPU28 = $cpu28; static final boolean CPU29 = $cpu29; }")
$javaSources += $variant
$jar = Join-Path $work 'classes.jar'
Invoke-Checked (Join-Path $java 'javac.exe') (@('--release', '8', '-encoding', 'UTF-8', '-classpath', $platform, '-d', $classes) + $javaSources)
Invoke-Checked (Join-Path $java 'jar.exe') @('--create', '--file', $jar, '-C', $classes, '.')
Invoke-Checked (Join-Path $java 'java.exe') @('-cp', (Join-Path $buildTools 'lib\d8.jar'), 'com.android.tools.r8.D8', '--min-api', '28', '--lib', $platform, '--output', $work, $jar)
if ($JavaOnly) { return }

$unsigned = Join-Path $work 'unsigned.apk'
$aligned = Join-Path $work 'aligned.apk'
$apk = Join-Path $task 'new-vegas-startup.apk'
$manifest = Join-Path $work 'AndroidManifest.xml'
$xml = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'AndroidManifest.xml') -Raw -Encoding utf8
if ($Release) {
    if (!$KeyStore -or !$env:FNV_STORE_PASS) { throw 'Supply -KeyStore and FNV_STORE_PASS for private signing.' }
    $xml = $xml.Replace('package="local.fnv.runtime"', 'package="dev.ace707.fnv"').Replace('android:label="Fallout: New Vegas"', 'android:label="New Vegas Alpha"')
    $apk = Join-Path $task 'new-vegas-0.1.0-alpha.4-arm64.apk'
    $cache = Get-Content -LiteralPath (Join-Path $build 'CMakeCache.txt') -Raw
    if ($cache -notmatch 'LB_NV_MAIN_PROFILE:BOOL=OFF' -or $cache -notmatch 'LB_NV_LOW_OVERHEAD:BOOL=ON') {
        throw 'Build the release runtime with -CpuMode HotFunctions or LowOverhead.'
    }
} else {
    $xml = $xml.Replace('android:debuggable="false"', 'android:debuggable="true"').Replace('android:name="local.fnv.runtime.StartupActivity" android:exported="false"', 'android:name="local.fnv.runtime.StartupActivity" android:exported="true"')
}
if ($CacheExperiment) {
    $xml = $xml.Replace('android:label="Fallout: New Vegas"', 'android:label="New Vegas CPU A-S"').Replace('0.1.0-alpha.4','0.1.0-alpha.4-cpu18')
    $apk = Join-Path $task 'new-vegas-cpu-abcdefghijklmnopqrs-light.apk'
}
if ($Phase2) {
    $xml = $xml.Replace('New Vegas CPU A-S', 'New Vegas CPU Perfil').Replace('-cpu18','-cpu19')
    $apk = Join-Path $task 'new-vegas-cpu19-phase2.apk'
}
if ($Phase3) {
    $xml = $xml.Replace('New Vegas CPU Perfil','New Vegas CPU S-T').Replace('-cpu19','-cpu20')
    $apk = Join-Path $task 'new-vegas-cpu20-phase3.apk'
}
if ($Phase4) {
    $xml = $xml.Replace('New Vegas CPU S-T','New Vegas CPU T-V').Replace('-cpu20','-cpu22')
    $apk = Join-Path $task 'new-vegas-cpu22-phase4.apk'
}
if ($Phase5) {
    $xml = $xml.Replace('New Vegas CPU T-V','New Vegas CPU T-W').Replace('-cpu22','-cpu26')
    $apk = Join-Path $task 'new-vegas-cpu26-phase5.apk'
    if ($Cpu26Side) {
        $xml = $xml.Replace('package="local.fnv.runtime"', 'package="local.fnv.cpu26"').Replace('New Vegas CPU T-W', 'New Vegas CPU26')
        $apk = Join-Path $task 'new-vegas-cpu26-side-toggle.apk'
    }
}
if ($Train27) {
    if (!$Phase5 -or !(Select-String -InputObject $NativeBuild -Pattern 'pgo-train[\\/]?$' -Quiet)) { throw 'Use -Phase5 with pgo-train' }
    $xml = $xml.Replace('-cpu26','-cpu27-pgo')
    $apk = Join-Path $task 'new-vegas-cpu27-pgo.apk'
}
if ($Phase5 -and !$Train27) {
    $variantDir = Split-Path -Leaf $build
    if ($variantDir -in @('pilot27','pgo-use')) {
        $suffix = if ($variantDir -eq 'pilot27') { 'pilot' } else { 'optimized' }
        $xml = $xml.Replace('-cpu26',"-cpu27-$suffix")
        if ($optimized27 -eq 'true') { $xml = $xml.Replace('New Vegas CPU T-W','New Vegas CPU27 A/B') }
        $apk = Join-Path $task "new-vegas-cpu27-$suffix.apk"
    }
}
if ($cpu28 -eq 'true') {
    $xml = $xml.Replace('-cpu26','-cpu28-ab').Replace('New Vegas CPU T-W','New Vegas CPU28 A/B')
    $apk = Join-Path $task 'new-vegas-cpu28-ab.apk'
}
if ($cpu29 -eq 'true') {
    $xml = $xml.Replace('-cpu26','-cpu29-ae').Replace('New Vegas CPU T-W','New Vegas CPU29 A-E')
    $apk = Join-Path $task 'new-vegas-cpu29-ae.apk'
}
[IO.File]::WriteAllText($manifest, $xml, [Text.UTF8Encoding]::new($false))
$resources = Join-Path $work 'resources.zip'
Invoke-Checked (Join-Path $buildTools 'aapt2.exe') @('compile', '--dir', (Join-Path $PSScriptRoot 'res'), '-o', $resources)
Invoke-Checked (Join-Path $buildTools 'aapt2.exe') @('link', '-I', $platform, '--manifest', $manifest, '-o', $unsigned, $resources)

$stl = Join-Path $Sdk 'ndk\27.1.12297006\toolchains\llvm\prebuilt\windows-x86_64\sysroot\usr\lib\aarch64-linux-android\libc++_shared.so'
$native = @((Join-Path $build 'SDL2\libSDL2.so'), (Join-Path $build 'dxvk\libdxvk_d3d9.so'), (Join-Path $build 'game\libmain.so'), $stl)
if ($cpu28 -eq 'true') { $native += (Join-Path $build 'game\libcontrol28.so') }
$addFiles = @'
import sys
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

apk, dex, *libraries = map(Path, sys.argv[7:])
main = next(lib for lib in libraries if lib.name == "libmain.so")
data = main.read_bytes()
control = next((lib for lib in libraries if lib.name == "libcontrol28.so"), None)
cpu29 = main.parent.parent.name == 'cpu29'
if cpu29 != (b'cpu29.tsv' in data) or (cpu29 and (control or b'__llvm_prf_cnts' in data or b'cpu29Preset' not in dex.read_bytes())):
    raise SystemExit('CPU29 requires the guarded non-PGO runtime and A-E launcher')
if (b'FNV28 variant=' in data) != (bool(control) or cpu29):
    raise SystemExit('CPU28 native pair required')
if control:
    other = control.read_bytes()
    if data == other or b'FNV28 variant=' not in other or any(b'__llvm_prf_cnts' in x for x in (data,other)):
        raise SystemExit('Invalid CPU28 control or training instrumentation')
if (b"FNV PGO session=" in data) != (sys.argv[6] == "True"):
    raise SystemExit("Native profile collection and -Train27 do not match")
w = sys.argv[5] == "true"
if (b"native-w.tsv" in data) != w or (b"nv_w_dx_take" in libraries[1].read_bytes()) != w:
    raise SystemExit("Native libraries and -Phase5 do not match")
if (b"visibility-v4.tsv" in data) != (sys.argv[4] == "true"):
    raise SystemExit("Native build and -Phase4 do not match")
v3 = sys.argv[3] == "true"
if (b"functions-v3.tsv" in data and b"t_native=" in data) != v3:
    raise SystemExit("Native build and -Phase3 do not match")
if (b"functions-v2.tsv" in data) != (sys.argv[2] == "true" and not v3):
    raise SystemExit("Native build and -Phase2 do not match")
if (b"FNVCache: mode=" in data) != (sys.argv[1] == "true"):
    raise SystemExit("Native build and -CacheExperiment do not match")
with ZipFile(apk, "a", compression=ZIP_DEFLATED) as archive:
    if w: archive.write(apk.parent.parent/"meshoptimizer"/"LICENSE.md","assets/licenses/meshoptimizer.txt")
    archive.write(dex, "classes.dex")
    for library in libraries:
        archive.write(library, f"lib/arm64-v8a/{library.name}")
'@
$addFiles | & python.exe -B - $flag $profileFlag $transformFlag $cullFlag $wFlag $Train27.ToString() $unsigned (Join-Path $work 'classes.dex') @native
if ($LASTEXITCODE -ne 0) { throw "APK assembly failed with exit code $LASTEXITCODE." }
Invoke-Checked (Join-Path $buildTools 'zipalign.exe') @('-f', '-P', '16', '4', $unsigned, $aligned)
$signer = Join-Path $buildTools 'lib\apksigner.jar'
if ($Release) {
    Invoke-Checked (Join-Path $java 'java.exe') @('-jar', $signer, 'sign', '--ks', $KeyStore, '--ks-key-alias', $KeyAlias,
        '--ks-pass', 'env:FNV_STORE_PASS', '--key-pass', 'env:FNV_STORE_PASS', '--out', $apk, $aligned)
    Invoke-Checked (Join-Path $java 'java.exe') @('-jar', $signer, 'verify', '--verbose', $apk)
    Invoke-Checked (Join-Path $buildTools 'zipalign.exe') @('-c', '-P', '16', '4', $apk)
    $digest = (Get-FileHash -Algorithm SHA256 -LiteralPath $apk).Hash.ToLowerInvariant()
    Set-Content -LiteralPath "$apk.sha256" -Encoding ascii -Value "$digest  $(Split-Path -Leaf $apk)"
    return
}

$key = Join-Path $work 'debug.keystore'
if ($KeyStore) { $key = (Resolve-Path -LiteralPath $KeyStore).Path }
if (-not (Test-Path -LiteralPath $key)) {
    Invoke-Checked (Join-Path $java 'keytool.exe') @(
        '-genkeypair', '-keystore', $key, '-alias', 'androiddebugkey', '-storepass', 'android',
        '-keypass', 'android', '-keyalg', 'RSA', '-keysize', '2048', '-validity', '3650',
        '-dname', 'CN=Android Debug,O=Android,C=US'
    )
}
Invoke-Checked (Join-Path $java 'java.exe') @(
    '-jar', $signer, 'sign', '--ks', $key, '--ks-pass', 'pass:android', '--v2-signing-enabled', 'true', '--out', $apk, $aligned
)
Invoke-Checked (Join-Path $java 'java.exe') @('-jar', $signer, 'verify', '--verbose', $apk)

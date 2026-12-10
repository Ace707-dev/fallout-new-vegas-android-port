param(
    [Parameter(Mandatory)][string]$Jdk,
    [string]$Sdk = "$env:LOCALAPPDATA\Android\Sdk",
    [switch]$JavaOnly
)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$task = Join-Path $root '.work'
$repo = Join-Path $root 'Skyrim_Android'
$env:JAVA_HOME = (Resolve-Path -LiteralPath $Jdk).Path
$buildTools = Join-Path $Sdk 'build-tools\35.0.0'
$platform = Join-Path $Sdk 'platforms\android-34\android.jar'
$work = Join-Path $task 'apk-build'
$classes = Join-Path $work 'classes'
$build = Join-Path $task 'build-android'
New-Item -ItemType Directory -Path $classes -Force | Out-Null

function Invoke-Checked([string]$Program, [string[]]$Arguments) {
    & $Program @Arguments
    if ($LASTEXITCODE -ne 0) { throw "$Program exited with status $LASTEXITCODE." }
}

$java = Join-Path $env:JAVA_HOME 'bin'
$javaSources = @(Get-ChildItem -LiteralPath (Join-Path $repo 'android\app\src\main\java\org\libsdl\app') -Filter '*.java' | ForEach-Object FullName)
$javaSources += @(Get-ChildItem -LiteralPath $PSScriptRoot -Filter '*.java' | ForEach-Object FullName)
$jar = Join-Path $work 'classes.jar'
Invoke-Checked (Join-Path $java 'javac.exe') (@('--release', '8', '-classpath', $platform, '-d', $classes) + $javaSources)
Invoke-Checked (Join-Path $java 'jar.exe') @('--create', '--file', $jar, '-C', $classes, '.')
Invoke-Checked (Join-Path $buildTools 'd8.bat') @('--min-api', '28', '--lib', $platform, '--output', $work, $jar)
if ($JavaOnly) { return }

$unsigned = Join-Path $work 'unsigned.apk'
$aligned = Join-Path $work 'aligned.apk'
$apk = Join-Path $task 'new-vegas-startup.apk'
$manifest = Join-Path $PSScriptRoot 'AndroidManifest.xml'
Invoke-Checked (Join-Path $buildTools 'aapt2.exe') @('link', '-I', $platform, '--manifest', $manifest, '-o', $unsigned)

$stl = Join-Path $Sdk 'ndk\27.1.12297006\toolchains\llvm\prebuilt\windows-x86_64\sysroot\usr\lib\aarch64-linux-android\libc++_shared.so'
$native = @((Join-Path $build 'SDL2\libSDL2.so'), (Join-Path $build 'dxvk\libdxvk_d3d9.so'), (Join-Path $build 'game\libmain.so'), $stl)
$addFiles = @'
import sys
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

apk, dex, *libraries = map(Path, sys.argv[1:])
with ZipFile(apk, "a", compression=ZIP_DEFLATED) as archive:
    archive.write(dex, "classes.dex")
    for library in libraries:
        archive.write(library, f"lib/arm64-v8a/{library.name}")
'@
$addFiles | & python.exe -B - $unsigned (Join-Path $work 'classes.dex') @native
if ($LASTEXITCODE -ne 0) { throw "APK assembly failed with exit code $LASTEXITCODE." }
Invoke-Checked (Join-Path $buildTools 'zipalign.exe') @('-f', '4', $unsigned, $aligned)

$key = Join-Path $work 'debug.keystore'
if (-not (Test-Path -LiteralPath $key)) {
    Invoke-Checked (Join-Path $java 'keytool.exe') @(
        '-genkeypair', '-keystore', $key, '-alias', 'androiddebugkey', '-storepass', 'android',
        '-keypass', 'android', '-keyalg', 'RSA', '-keysize', '2048', '-validity', '3650',
        '-dname', 'CN=Android Debug,O=Android,C=US'
    )
}
Invoke-Checked (Join-Path $buildTools 'apksigner.bat') @(
    'sign', '--ks', $key, '--ks-pass', 'pass:android', '--v2-signing-enabled', 'true', '--out', $apk, $aligned
)
Invoke-Checked (Join-Path $buildTools 'apksigner.bat') @('verify', '--verbose', $apk)

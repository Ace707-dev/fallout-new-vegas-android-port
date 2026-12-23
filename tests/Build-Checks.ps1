param(
    [string]$Sdk = "$env:LOCALAPPDATA\Android\Sdk",
    [string]$Source = (Join-Path $PSScriptRoot '..\Skyrim_Android')
)

$ErrorActionPreference = 'Stop'
$bin = Join-Path $Sdk 'ndk\27.1.12297006\toolchains\llvm\prebuilt\windows-x86_64\bin'
$runtime = Join-Path $Source 'runtime'
$jni = Join-Path $Source 'android\app\jni'
$out = Join-Path $PSScriptRoot '..\.work\tests'
New-Item -ItemType Directory -Path $out -Force | Out-Null

$flags = @(
    '--target=aarch64-linux-android28', '-O2', '-DGAME_NEW_VEGAS', '-DDXVK_NATIVE',
    '-ffunction-sections', '-fdata-sections', '-fno-strict-aliasing',
    "-I$runtime", "-I$jni\sdlinc", "-I$jni\dxvk\include\native\directx",
    "-I$jni\dxvk\include\native\windows", "-I$jni\dxvk\include\native"
)
& "$bin\clang.exe" @flags -c "$runtime\heap.c" -o "$out\heap.o"
if ($LASTEXITCODE) { throw "Could not compile the guest allocator." }
& "$bin\clang.exe" @flags "$PSScriptRoot\dsound-lifetime-check.c" "$out\heap.o" '-Wl,--gc-sections' -lm -o "$out\dsound-check"
if ($LASTEXITCODE) { throw "Could not build the DirectSound test." }
& "$bin\clang++.exe" @flags -std=c++17 -static-libstdc++ "$PSScriptRoot\com-owner-check.cpp" "$out\heap.o" '-Wl,--gc-sections' -o "$out\com-check"
if ($LASTEXITCODE) { throw "Could not build the D3D9 test." }
& "$bin\clang.exe" @flags "$PSScriptRoot\main-profile-check.c" '-Wl,--export-dynamic' -ldl -o "$out\main-profile-check"
if ($LASTEXITCODE) { throw "Could not build the main thread profiling test." }

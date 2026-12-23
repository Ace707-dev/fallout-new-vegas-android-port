param(
    [Parameter(Mandatory)][string]$GameDir,
    [Parameter(Mandatory)][string]$UnpackedExe,
    [string]$D3dxDll = "$env:WINDIR\SysWOW64\d3dx9_38.dll",
    [string]$Sdk = "$env:LOCALAPPDATA\Android\Sdk",
    [ValidateSet('O0', 'O1', 'O2')]
    [string]$Optimization = 'O1',
    [ValidateRange(1, 16)]
    [int]$GeneratedJobs = 2,
    [ValidateSet('Default','LowOverhead','HotFunctions','MainProfile')]
    [string]$CpuMode = 'Default'
)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$repo = Join-Path $root 'Skyrim_Android'
$work = Join-Path $root '.work'
$analysis = Join-Path $work 'analysis'
$generated = Join-Path $work 'gen'
$build = Join-Path $work 'build-android'
$python = (Get-Command python.exe -ErrorAction Stop).Source
$cmakeBin = Join-Path $Sdk 'cmake\3.22.1\bin'
$cmake = Join-Path $cmakeBin 'cmake.exe'
$ninja = Join-Path $cmakeBin 'ninja.exe'
$ndk = Join-Path $Sdk 'ndk\27.1.12297006'

function Invoke-Checked([string]$Program, [string[]]$Arguments) {
    & $Program @Arguments
    if ($LASTEXITCODE -ne 0) { throw "$Program exited with status $LASTEXITCODE." }
}

New-Item -ItemType Directory -Path $analysis, $generated -Force | Out-Null
Invoke-Checked $python @('-B', '-c', 'import capstone, pefile')

$modules = @(
    @{ Name = 'exe'; Path = (Resolve-Path -LiteralPath $UnpackedExe).Path; Base = $null },
    @{ Name = 'd3dx9'; Path = $D3dxDll; Base = '08000000' },
    @{ Name = 'bink'; Path = (Join-Path $GameDir 'binkw32.dll'); Base = '09000000' },
    @{ Name = 'vorbis'; Path = (Join-Path $GameDir 'libvorbis.dll'); Base = '0A000000' },
    @{ Name = 'vorbisfile'; Path = (Join-Path $GameDir 'libvorbisfile.dll'); Base = '0B000000' }
)

# The existing Skyrim lifter profile uses an empty host override table.
$env:LIFT_GAME = 'skyrim'
foreach ($module in $modules) {
    $name = $module.Name
    $path = (Resolve-Path -LiteralPath $module.Path).Path
    $json = Join-Path $analysis "functions_$name.json"
    $table = Join-Path $generated "${name}_table.c"
    $hash = (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash
    $stamp = Join-Path $analysis "$name.sha256"
    $sourceMatches = (Test-Path -LiteralPath $stamp) -and ((Get-Content -LiteralPath $stamp -Raw).Trim() -eq $hash)
    if ($sourceMatches -and (Test-Path -LiteralPath $table) -and (Test-Path -LiteralPath $json)) { continue }

    Write-Host "Discovering and translating $name from $path"
    $base = @($module.Base | Where-Object { $_ })
    Invoke-Checked $python (@('-B', '-u', (Join-Path $repo 'tools\discover.py'), $path, $json) + $base)
    Invoke-Checked $python (@('-B', '-u', (Join-Path $repo 'tools\lift.py'), $path, $json, $generated, $name) + $base)
    Set-Content -LiteralPath $stamp -Encoding ascii -Value $hash
}

Invoke-Checked $python @('-B', (Join-Path $PSScriptRoot 'guard-runtime.py'),
    $modules[0].Path, $generated)

$hotArgs = @('-B', (Join-Path $PSScriptRoot 'optimize-hot.py'), $generated)
if ($CpuMode -notin 'HotFunctions','MainProfile') { $hotArgs += '--remove' }
Invoke-Checked $python $hotArgs
$lowOverhead = if ($CpuMode -eq 'Default') { 'OFF' } else { 'ON' }
$mainProfile = if ($CpuMode -eq 'MainProfile') { 'ON' } else { 'OFF' }

Invoke-Checked $cmake @(
    '-S', (Join-Path $repo 'android\app\jni'), '-B', $build, '-G', 'Ninja',
    "-DCMAKE_MAKE_PROGRAM=$ninja", "-DCMAKE_TOOLCHAIN_FILE=$ndk\build\cmake\android.toolchain.cmake",
    '-DANDROID_ABI=arm64-v8a', '-DANDROID_PLATFORM=android-28', '-DANDROID_STL=c++_shared',
    '-DCMAKE_BUILD_TYPE=Release', "-DLB_NEW_VEGAS_GEN_DIR=$generated", "-DLB_GEN_OPT=-$Optimization", "-DLB_GEN_JOBS=$GeneratedJobs",
    "-DLB_NV_LOW_OVERHEAD=$lowOverhead", "-DLB_NV_MAIN_PROFILE=$mainProfile"
)
Invoke-Checked $cmake @('--build', $build, '--target', 'main', '--parallel', [string]($GeneratedJobs + 1))

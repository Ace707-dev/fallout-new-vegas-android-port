# Fallout: New Vegas (PC, 2010) for Android

An unofficial ARM64 Android port of the **Steam PC release 1.4.0.525**. It builds on Toby Tomkinson’s [Skyrim Android recompiler and runtime](https://github.com/ttom795/Skyrim_Android). You need your own copy of New Vegas, a matching unpacked executable and a Windows PC to build the APK.

**Experimental · December 15, 2026**

On a Pixel 7 with a Mali-G710, test builds reached character creation, loaded and saved games, and ran outdoors and in The Strip. Crashes can still occur during play and area transitions. Recent changes handle inconsistent cleanup lists and let Android schedule the main game thread across cores 4–7 on the Pixel 7. See [testing and known issues](#4-testing-and-known-issues) for measured performance and limitations.

[Game files](#game-files-you-need) · [Build](#1-building-on-windows) · [Install](#2-installing-on-android) · [Saves and logs](#3-saves-and-logs) · [Testing](#4-testing-and-known-issues)

## Functionality

- **Static recompilation.** The build translates the x86 executable and four DLLs into C, then compiles them for ARM64 using the Android NDK.
- **Graphics.** A patched DXVK Native 1.9.2b translates Direct3D 9 to Vulkan 1.1. The New Vegas patch handles GPUs without shader clip distances, including the tested Pixel 7.
- **Launcher.** Import a folder or individual files, review missing files and configure resolution, antialiasing, texture filtering, shadows, water reflections and draw distances. The interface is in Spanish.
- **Controls and audio.** The touch overlay has two virtual sticks and gamepad buttons. SDL2 mixes DirectSound effects in stereo. The DirectShow compatibility layer uses Android’s media player for music.

## Game files you need

Use the same executable and DLLs on the build PC and the phone. This repository contains [source changes](patches/new-vegas-runtime.patch), build scripts and tests. It does not include game files, generated game code or a prebuilt APK.

| File or folder | Build on PC | Play on Android |
|---|:---:|:---:|
| `FalloutNV.exe.unpacked.exe` | Yes | Yes |
| `d3dx9_38.dll` (32-bit) | Yes | Yes |
| `binkw32.dll` | Yes | Yes |
| `libvorbis.dll` | Yes | Yes |
| `libvorbisfile.dll` | Yes | Yes |
| `Fallout_default.ini` | — | Yes |
| Complete `Data/` folder | — | Yes |

The game folder supplies Bink, Vorbis, the INI and `Data/`. The scripts look for the 32-bit DirectX library at `C:\Windows\SysWOW64\d3dx9_38.dll` by default. Use `-D3dxDll` when building and `--d3dx-dll` when deploying to specify another path.

### Which executable?

The [generated-code checks](tools/guard-runtime.py) target specific addresses in one unpacked Steam executable. Supply this file separately before building. The scripts do not unpack it. Renaming a different executable will fail the SHA-256 check.

```powershell
Get-FileHash 'C:\work\FalloutNV.exe.unpacked.exe' -Algorithm SHA256
```

The expected SHA-256 for the unpacked file is

```text
19406942e48724d797300c4ea6be9ac69a32f670b8c35db09279a2258422739f
```

Other releases, mods and DLC combinations remain unverified.

## 1. Building on Windows

### 1.1 Prepare the tools and source

Use PowerShell with Git, Python 3.11 or newer and JDK 21. Install Android SDK Platform 34, Build-Tools 35.0.0, CMake 3.22.1 with Ninja and NDK 27.1.12297006. Install Platform-Tools for the optional ADB commands.

Clone both repositories and apply the patch once to the pinned Skyrim revision.

```powershell
git clone https://github.com/Ace707-dev/fallout-new-vegas-android-port.git
cd fallout-new-vegas-android-port
git clone https://github.com/ttom795/Skyrim_Android.git Skyrim_Android
git -C Skyrim_Android checkout --detach 70700b03ac6ec44130383bbc1bfb225788449f09
git -C Skyrim_Android apply --check ../patches/new-vegas-runtime.patch
git -C Skyrim_Android apply ../patches/new-vegas-runtime.patch
python -m pip install capstone==5.0.9 pefile==2024.8.26
```

### 1.2 Generate the code and build the APK

Run the remaining commands from the New Vegas repository root. Replace the example paths with your own. Both PowerShell scripts accept `-Sdk` if your SDK is outside `$env:LOCALAPPDATA\Android\Sdk`.

```powershell
$game = 'C:\Games\Fallout New Vegas'
$exe = 'C:\work\FalloutNV.exe.unpacked.exe'
$jdk = 'C:\Program Files\Java\jdk-21'

.\tools\Build-Native.ps1 -GameDir $game -UnpackedExe $exe -Optimization O2
.\startup\package.ps1 -Jdk $jdk
```

[Build-Native.ps1](tools/Build-Native.ps1) discovers functions, generates C under `.work/gen/`, applies the Steam-specific checks and links the native runtime. The first build is the slowest. The script caches module hashes and generated tables. Its default is `O1`, with `O0` and `O2` also available. The Pixel 7 tests used `O2` with ThinLTO off. Leave `-GeneratedJobs` at its default of 2 on memory-constrained machines.

To reproduce the latest Pixel 7 build, add `-CpuMode HotFunctions` to the native build command above. CPU mode controls compilation independently of the phone's scheduling policy.

| `-CpuMode` | Behavior |
|---|---|
| `Default` | Keeps periodic CPU profiling and frame gap logging. |
| `LowOverhead` | Skips periodic profiling and frame gap logging while retaining crash reports. |
| `HotFunctions` | Uses `LowOverhead` and [optimizes ten frequently sampled functions](tools/optimize-hot.py). The script verifies their input before editing the generated C. |

Switching back to `Default` or `LowOverhead` removes the generated function optimizations on the next native build. Repackage the APK after rebuilding.

[package.ps1](startup/package.ps1) produces the debug-signed **`.work/new-vegas-startup.apk`**. Keep `.work/apk-build/debug.keystore` private and backed up. Reuse the same signing key to update an existing installation.

## 2. Installing on Android

Use an ARM64 device running Android 9 or newer with Vulkan 1.1. Only the Pixel 7 has been tested here. Choose one transfer method.

### 2.1 Import through the launcher

1. Copy the APK to the phone and install it. For an update, close the game first and install the new APK over the existing one.
2. Put the game files in a dedicated folder accessible from Android’s Files app, such as `Internal storage/New Vegas/`. Keep `Data` beside the executable and DLLs. Allow storage for both the source folder and the app’s private copy.
3. Open the [launcher](startup/LauncherActivity.java), tap **Elegir carpeta**, select `New Vegas` and grant access. Keep the launcher open during the transfer. You can also select `Data` separately if it contains `FalloutNV.esm`.
4. Tap **Ver archivos pendientes** to see what is missing. Use **Elegir archivos** to add one or more individual files. The launcher checks the unpacked executable against the hash above.
5. Choose graphics settings and tap **Jugar**. The launcher saves your preferences before starting the game.

```text
New Vegas/
├── FalloutNV.exe.unpacked.exe
├── Fallout_default.ini
├── d3dx9_38.dll
├── binkw32.dll
├── libvorbis.dll
├── libvorbisfile.dll
└── Data/
    ├── FalloutNV.esm
    ├── Fallout - Meshes.bsa
    ├── Fallout - Misc.bsa
    ├── Fallout - Sound.bsa
    ├── Fallout - Textures.bsa
    ├── Fallout - Textures2.bsa
    ├── Fallout - Voices1.bsa
    └── … all remaining files and subfolders
```

The [launcher checklist](startup/GameFiles.java) covers the 13 named files above. Copy the whole `Data` folder to preserve music, shaders, sound and video. Loose ESM, ESP, BSA and NAM files go directly into `Data/`.

**Resuming an import.** Tapping **Cancelar importación** keeps completed files. Selecting the folder again skips files in `Data/` with the same size. To replace a same-size archive, select it individually. The [importer](startup/GameImport.java) leaves saves and graphics preferences in place.

### 2.2 Deploy from a PC with ADB

With USB debugging authorized and `adb` on your PATH, [deploy.py](startup/deploy.py) installs the APK, transfers the game directly to private storage, checks the sizes of the files under `Data/` and opens the launcher. Use the PowerShell variables from the build step.

```powershell
python .\startup\deploy.py --game-dir $game --unpacked-exe $exe
```

Add `--serial DEVICE_ID` if multiple devices are connected. Use `--skip-data` only after verifying a complete transfer. The optional `--prefs .\startup\FalloutPrefs.pixel7.ini` seeds a 1280 × 720 Mali-G710 profile when preferences are absent. For another GPU, omit it or supply your own profile.

## 3. Saves and logs

> [!WARNING]
> The launcher copies game files into the private storage of `local.fnv.runtime`. **Uninstalling the app or clearing its storage removes local saves.** Back them up first. Your selected source folder does not contain the saves created by this port.

| Contents | Path inside the app |
|---|---|
| Saves | `files/game/port/save/Documents/My Games/FalloutNV/Saves/` |
| Graphics preferences | `files/game/port/save/Documents/My Games/FalloutNV/FalloutPrefs.ini` |
| Latest game log | `files/game/port/log.txt` |
| Previous game log | `files/game/port/log.previous.txt` |
| Optional DXVK configuration | `files/game/dxvk.conf` |

### Back up saves before updating

Close the game and connect the phone with ADB. From the repository root, run the following in PowerShell to copy the save directory to a timestamped archive under `.work/`. Check that the archive lists your `.fos` files before clearing any data.

```powershell
New-Item -ItemType Directory -Force .work | Out-Null
$backup = ".work/saves-$(Get-Date -Format yyyyMMdd-HHmmss).tar"
@'
import subprocess
import sys

command = "run-as local.fnv.runtime tar -C files/game/port/save -cf - Documents"
with open(sys.argv[1], "xb") as archive:
    subprocess.run(["adb", "exec-out", command], stdout=archive, check=True)
'@ | python - $backup
if ($LASTEXITCODE) { throw "Save backup failed." }
tar.exe -tf $backup
```

### Report a crash

Collect the log before starting another session. This command displays the last 100 lines from the debug build.

```powershell
adb shell run-as local.fnv.runtime tail -n 100 files/game/port/log.txt
```

For a bug report, include the device, GPU, Android version, build commit, steps to reproduce and relevant log lines. Remove personal information before sharing.

For diagnostic runs, the runtime recognizes these empty files in the app’s private `files/game/port/save/` directory. Restart the game after changing them.

| File | Effect |
|---|---|
| `singlecore.txt` | Requests one CPU core for guest threads. This can slow the game down. |
| `allcores.txt` | Disables the default preference for faster cores. Leave `singlecore.txt` absent for this test. |
| `noprof.txt` | Turns off the sampling profiler in the log. |
| `adaptive.txt` | On Pixel 7, enable the experimental automatic switch between CPU pairs 4–5 and 6–7. |
| `noadaptive.txt` | On Pixel 7, keep the original 6–7 affinity. Takes precedence over `adaptive.txt`. |

On Pixel 7 (`panther`), Android schedules the main game thread on cores 4–7 by default. Look for `android-cpu: ready` in the log to verify the allowed cores. With `adaptive.txt`, the runtime checks frequency limits every five seconds and logs pair changes under `adaptive-cpu:`. Both modes respect Android's thermal controls. The single-core and all-core overrides take precedence.

## 4. Testing and known issues

| Area | Current evidence |
|---|---|
| Graphics | The Pixel 7 compiled the corrected shader path with `shaderClipDistance = 0`. The D3D9 bridge rejected two stale vertex-buffer releases during play and rendering continued. |
| Performance | The test setup used 1280 × 720 and `d3d9.maxFrameRate = 30` in `dxvk.conf`. The overlay counts successful presentation calls. Actual display timing can differ. |
| Audio | A crash entering a building led to separate reference counts for base and 3D buffers. The isolated test passed 800 two-thread races. Repeating that transition, radio and full voice playback still need verification. |
| Cleanup | A later session hit a null queue entry. The new check skips that release while still removing the entry. An isolated ARM64 test passed. The cause of the null entry remains open. |
| List handling | A crash in `f_7B5390` exposed a missing list head. New checks handle empty or changing heads and prevent a drain loop from spinning on a stale count. Ten isolated checks passed. The next 9-minute session had no crash and did not trigger the new guards. |
| Other crashes | A separate guard skips invalid low addresses during array cleanup. Exit code `0xC0000417` now triggers a stack trace to help identify the invalid C runtime argument. The underlying causes remain open. |
| Import | File checks and cancellation passed local tests. Folder and multiple-file selection passed a simulated provider test. A full first-time import and launch through the Android picker remain unverified. |

### Pixel 7 scheduling results

In The Strip after more than ten minutes of play, a 45.8-second SurfaceFlinger sample averaged **23.0 FPS** at a mean estimated surface temperature of **41.3 °C**. The 95th percentile frame interval was 50.0 ms and the longest was 66.7 ms. The main thread spent 52.4% of its recorded CPU time on cores 4–5 and 47.6% on 6–7.

The runtime verified the 4–7 mask at startup. Android later reported 0–7 as allowed, although no execution time on 0–3 was recorded during that sample. The reason for the wider mask is still unknown. A separate test with automatic switching between pairs averaged 25.6 FPS over 9 minutes 18 seconds, including a cold start. The two averages cover different thermal conditions and cannot establish which mode is faster.

### Optional diagnostics

After a native build, run either [queue tracing](tools/queue-trace/instrument.py) or [cell timing](tools/cell-trace/instrument.py) on the generated sources. Use `-CpuMode Default` for cell timing so frame gap reports are enabled. For example, to collect both traces with the standard SDK path, run these commands before packaging.

```powershell
python -B tools/queue-trace/instrument.py .work/gen
python -B tools/cell-trace/instrument.py .work/gen
& "$env:LOCALAPPDATA\Android\Sdk\cmake\3.22.1\bin\cmake.exe" --build .work/build-android --target main --parallel 3
.\startup\package.ps1 -Jdk $jdk
```

Look for `cell-time`, `area-time`, `cell-work` and `frame-gap` in `files/game/port/log.txt`. Timings can overlap across threads. Queue tracing records recent events and anomaly snapshots in `files/game/port/queue-trace.bin`. Use the [decoder](tools/queue-trace/decode.py) on a binary copy with `python -B tools/queue-trace/decode.py queue-trace.bin -o queue.csv`. Run each instrument command again with `--remove` before regenerating sources or switching build modes, then rebuild and repackage.

### Regression checks

Run the [file import test](tests/GameFilesCheck.java) on Windows using the JDK and executable paths above. Omit the final `$exe` to run the synthetic cases alone.

```powershell
New-Item -ItemType Directory -Force .work\tests | Out-Null
& "$jdk\bin\javac.exe" -d .work\tests startup\GameFiles.java tests\GameFilesCheck.java
& "$jdk\bin\java.exe" -ea -cp .work\tests local.fnv.runtime.GameFilesCheck $exe
```

The [ARM64 tests](tests/Build-Checks.ps1) use the patched runtime and simulated callers. They require the NDK and one authorized ARM64 device. No game files are needed.

```powershell
.\tests\Build-Checks.ps1
adb push .work/tests/dsound-check .work/tests/com-check /data/local/tmp/
adb shell chmod 700 /data/local/tmp/dsound-check /data/local/tmp/com-check
adb shell /data/local/tmp/dsound-check
adb shell /data/local/tmp/com-check
```

Both programs should print `PASS` lines and exit successfully. The tests deliberately submit stale or mismatched handles, so rejection messages are expected.

## Credits and legal

This independent project builds on [Toby Tomkinson’s Skyrim Android port](https://github.com/ttom795/Skyrim_Android/tree/70700b03ac6ec44130383bbc1bfb225788449f09), SDL2 and DXVK Native. See the [upstream licensing notice](https://github.com/ttom795/Skyrim_Android/blob/70700b03ac6ec44130383bbc1bfb225788449f09/LICENSE.md).

Fallout: New Vegas and its assets belong to their respective owners. This project is unaffiliated with Bethesda or Obsidian. Keep game files, generated game code, build outputs and signing keys out of the repository.

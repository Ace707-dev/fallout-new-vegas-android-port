# Fallout: New Vegas Android port experiment

This is an unofficial ARM64 Android port experiment for the Steam PC build of Fallout: New Vegas (1.4.0.525). On a Pixel 7, the test build reached character creation, loaded a manual save in Doc Mitchell's house, and wrote an autosave on the way outside to Goodsprings. Later builds reached outdoor gameplay. A crash entering a building led to the DirectSound fix below. Repeating that transition in the game and testing other devices are still pending.

## Recompiler and data provenance

The project uses Toby Tomkinson's Skyrim Android recompiler and runtime as its base. Function discovery and x86-to-C translation come from that project, and its runtime uses SDL2 and DXVK Native. This repository adds the New Vegas modules, Windows API compatibility, and graphics fixes. [Upstream repository](https://github.com/ttom795/Skyrim_Android) · [Upstream licensing notice](https://github.com/ttom795/Skyrim_Android/blob/70700b03ac6ec44130383bbc1bfb225788449f09/LICENSE.md)

The generated C depends on the executable and DLLs from each user's own Windows installation. This repository contains source patches and build tools. The game executable, assets, generated C, compiled shaders, SDK binaries, and APK are separate local build inputs or outputs.

## Build on Windows

- Python 3.11+ with `capstone==5.0.9` and `pefile==2024.8.26`.
- Android SDK Platform 34, Build-Tools 35.0.0, CMake 3.22.1 with Ninja, and NDK 27.1.12297006. The test APK packaging was verified with JDK 21.
- A local Steam installation of New Vegas 1.4.0.525, the corresponding unpacked `FalloutNV.exe` used by the recompiler, and the 32-bit `d3dx9_38.dll` from the DirectX redistributable. The wrapper uses `binkw32.dll`, `libvorbis.dll`, and `libvorbisfile.dll` from the game directory. The generated-code guards check the SHA-256 of the unpacked executable before applying.
- For deployment, add Android Platform-Tools (`adb`) to PATH and authorize USB debugging on the device.

Clone the matching upstream revision beside this README and apply the patch:

```powershell
git clone https://github.com/ttom795/Skyrim_Android.git Skyrim_Android
git -C Skyrim_Android checkout --detach 70700b03ac6ec44130383bbc1bfb225788449f09
git -C Skyrim_Android apply --check ../patches/new-vegas-runtime.patch
git -C Skyrim_Android apply ../patches/new-vegas-runtime.patch
python -m pip install capstone==5.0.9 pefile==2024.8.26
```

Replace the paths with the ones for your local installation:

```powershell
.\tools\Build-Native.ps1 -GameDir 'C:\Games\Fallout New Vegas' `
  -UnpackedExe 'C:\work\FalloutNV.exe.unpacked.exe'
.\startup\package.ps1 -Jdk 'C:\Program Files\Java\jdk-21'
python .\startup\deploy.py --game-dir 'C:\Games\Fallout New Vegas' `
  --unpacked-exe 'C:\work\FalloutNV.exe.unpacked.exe' --prefs .\startup\FalloutPrefs.pixel7.ini
```

Discovery and compilation take a long time. Generated code, native libraries, and the signed startup test APK go in `.work/`. The debug APK uses package ID `local.fnv.runtime` and reads game inputs from the app's private `files/game/` directory. Deployment copies the executable, DLLs, configuration, and `Data/` from the local installation. Use `--serial` to select a device and `--skip-data` after verifying a previous transfer. The optional Pixel 7 profile uses 1280×720 and names the Mali-G710 Vulkan adapter. For a different GPU, use a profile with its adapter name. The app keeps startup diagnostics in `files/game/port/log.txt` and the previous session in `files/game/port/log.previous.txt`.

## Graphics launcher

Opening the app shows the graphics launcher. It lets you set the resolution, antialiasing, anisotropic filtering, texture quality, shadows, water reflections, and draw distances. Selecting **Jugar** saves the settings to the game's preferences and starts New Vegas.

The build script compiles the generated C with `-O1` by default. Pass `-Optimization O2` for the latest Pixel 7 test configuration, or `-Optimization O0` for a comparison build. ThinLTO is experimental and disabled by default. Use `-GeneratedJobs 6` to allow six generated-code compilation jobs on a Windows host with enough memory. The runtime logs the first few invalid frees in each category, followed by cumulative counts at powers of two.

The Pixel 7 test used 1280×720 with `d3d9.maxFrameRate = 30` in the app's `files/game/dxvk.conf`. The patch updates Android frame pacing, adds a second touch stick and displays a performance counter. The counter tracks successful presentation calls. Use display timestamps to measure frame delivery.

## ARM64 regression checks

After applying the runtime patch, run `./tests/Build-Checks.ps1` on Windows with the NDK listed above. The tests use the runtime's guest heap and simulated callers. They run independently of the game and need no game data. With one authorized ARM64 Android device connected, run these commands from the repository root.

```powershell
adb push .work/tests/dsound-check .work/tests/com-check /data/local/tmp/
adb shell chmod 700 /data/local/tmp/dsound-check /data/local/tmp/com-check
adb shell /data/local/tmp/dsound-check
adb shell /data/local/tmp/com-check
```

Both programs should exit successfully and print `PASS` lines. Rejection messages are expected when the tests deliberately pass stale or mismatched handles.

## What was verified

- In a Pixel 7 session, the D3D9 bridge rejected two releases from stale vertex-buffer wrappers and rendering continued. The bridge now checks the owner and generation before releasing a resource. Retired buffer wrappers are held in a bounded queue to delay address reuse.
- The same session ended in DirectSound cleanup while entering a building. An isolated test reproduced a dangling 3D interface when the caller repeatedly released the base buffer until the count reached zero. The fix counts the two interfaces separately and synchronizes destruction and shared sample ownership with the mixer. The isolated ARM64 test passed both release orders, 800 two-thread races and 8192 further interface retirements.
- The generated-code checks now cover specific navmesh, scene update and object lookup paths in the verified Steam build. The cause of the invalid references remains under investigation.
- The recompiler processed the Steam executable and its four companion DLLs on Windows. The Android NDK linked the ARM64 test runtime, and the debug APK installed on a Pixel 7.
- On the Pixel 7, the graphics launcher saved a 960×540 selection, the runtime created its Direct3D device at that resolution, and reopening the launcher recalled the selection.
- The Pixel 7 reports `shaderClipDistance = 0`. The original DXVK-generated vertex shader declared `ClipDistance` anyway. With the capability check in this patch, the previously failing graphics pipeline compiled on the phone. Vulkan's requirements for this feature are documented in [VkPhysicalDeviceFeatures](https://docs.vulkan.org/refpages/latest/refpages/source/VkPhysicalDeviceFeatures.html).
- DirectSound and WinMM handle the effects used during startup. The DirectShow compatibility layer sends music streams to Android's media player. Spatial DirectSound objects currently use the stereo mixer. Radio and full voice playback have not been independently verified.
- The Steam-specific transition guards handle invalid pointers and missing cleanup entries encountered on leaving Doc Mitchell's house. The guards are local to those call sites. The origin of the invalid transition entries remains undetermined.

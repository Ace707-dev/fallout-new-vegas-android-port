# Fallout: New Vegas Android port experiment

This is an unofficial ARM64 Android port experiment for the Steam PC build of Fallout: New Vegas (1.4.0.525). It can start the recompiled executable, initialize input and graphics, read the game archives, and compile the first rendering pipelines on a Pixel 7. **It does not reach the main menu.** The last run crashed in a guest thread after `CoCreateInstance` returned `E_NOINTERFACE`. That sequence is recorded as an observation; the cause of the later crash is still undetermined.

## Recompiler and data provenance

The project uses Toby Tomkinson's [Skyrim Android recompiler and runtime](https://github.com/ttom795/Skyrim_Android) as its base. Function discovery and x86-to-C translation come from that project. Its runtime uses SDL2 and DXVK Native. The patches here add the New Vegas modules, Windows API compatibility work, and graphics fixes. See the [upstream licensing notice](https://github.com/ttom795/Skyrim_Android/blob/70700b03ac6ec44130383bbc1bfb225788449f09/LICENSE.md) for the underlying source and components.

The generated C depends on the executable and DLLs from each user's own Windows installation. This repository contains source patches and build tools. The game executable, assets, generated C, compiled shaders, SDK binaries, and APK are separate local build inputs or outputs.

## Build on Windows

- Python 3.10+ with `capstone==5.0.9` and `pefile==2024.8.26`.
- Android SDK Platform 34, Build-Tools 35.0.0, CMake 3.22.1 with Ninja, and NDK 27.1.12297006. The test APK packaging was verified with JDK 21.
- A local Steam installation of New Vegas 1.4.0.525, the corresponding unpacked `FalloutNV.exe` used by the recompiler, and the 32-bit `d3dx9_38.dll` from the DirectX redistributable. The wrapper uses the Steam build's `binkw32.dll`, `libvorbis.dll`, and `libvorbisfile.dll` from the game directory.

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
```

Discovery and compilation take a long time. Generated code, native libraries, and the signed startup test APK go in `.work/`. The APK is a debug test harness for `arm64-v8a`, using the package ID `local.fnv.runtime`. It expects the local game inputs under the app's private `files/game/` directory, including the unpacked executable named `FalloutNV.exe.unpacked.exe` and the complete `Data/` directory. The first-run test used a local `FalloutPrefs.ini` derived from `low.ini`, with 1280×720 and `sD3DDevice` set to the Vulkan adapter's device name. The app writes diagnostics to `files/game/port/log.txt`.

## What was verified

- The recompiler processed the Steam executable and its four companion DLLs on Windows. The Android NDK linked the ARM64 test runtime, and the debug APK installed on a Pixel 7.
- The Pixel 7 reports `shaderClipDistance = 0`. The original DXVK-generated vertex shader declared `ClipDistance` anyway. With the capability check in this patch, the previously failing graphics pipeline compiled on the phone. Vulkan's requirements for this feature are documented in [VkPhysicalDeviceFeatures](https://docs.vulkan.org/refpages/latest/refpages/source/VkPhysicalDeviceFeatures.html).
- The later crash prevented a verified main-menu or gameplay test.

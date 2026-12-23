# New Vegas Android · 0.1.0-alpha.4

Unofficial ARM64 test candidate by Ace707-dev. The project builds on Toby Tomkinson’s [Skyrim Android](https://github.com/ttom795/Skyrim_Android/tree/70700b03ac6ec44130383bbc1bfb225788449f09), SDL2 and DXVK Native. Fallout and New Vegas belong to their respective owners. This project is independent of Bethesda and Obsidian.

## Scope

- Windows Steam executable 1.4.0.525 and matching files as described in the [build guide](README.md). Android 9 or newer, ARM64 and Vulkan 1.1. The Pixel 7 was used for development. Other devices remain unverified.
- The launcher can verify the required files, choose a frame limit, import and export individual saves and export diagnostic logs. The diagnostic ZIP includes basic device details and the last 2 MiB of each selected log. It excludes saves and game data. Review the contents before sending it to anyone.
- The candidate uses the standard draw path and disables periodic profiling. It retains the COM lifetime checks and a guard for invalid navmesh references during portal reconnection. The origin of the invalid reference remains under investigation. Check NPC navigation after loading.
- No Steam login, Steam Cloud integration or automatic save synchronization. Manual transfers loaded successfully in both directions on the test devices. These checks do not establish automatic Steam Cloud support.

## Local candidate build

Start with a clean checkout. Follow the README through the upstream patch step. Use a new build directory when changing upstream revisions. Supply the game paths, JDK and SDK using the variables in the README. Create a private signing key outside the repository. The following example uses a PKCS12 key with alias `fnv` and the same password for the store and key. Back up the key and its password separately.

```powershell
.\tools\Build-Native.ps1 -GameDir $game -UnpackedExe $exe -Optimization O2 -CpuMode HotFunctions -Sdk $sdk
$key = Read-Host 'Private PKCS12 file'
$secret = Read-Host 'Keystore password' -AsSecureString
try {
    $env:FNV_STORE_PASS = [System.Net.NetworkCredential]::new('', $secret).Password
    .\startup\package.ps1 -Release -Jdk $jdk -Sdk $sdk -KeyStore $key
} finally {
    Remove-Item Env:FNV_STORE_PASS -ErrorAction SilentlyContinue
}
python -B tests/check_release.py .work/new-vegas-0.1.0-alpha.4-arm64.apk --sdk $sdk --jdk $jdk
```

The candidate uses dev.ace707.fnv, version code 4. It shares /sdcard/New Vegas with local.fnv.runtime. Grant access separately for each app. Back up older private saves before upgrading. Verify the shared saves load before removing any older installation.

Keep the same signing identity and increase the version code for future releases. The generated checksum is adjacent to the APK. Keep the exact native library and generated tables privately for debugging.

## Local checks

Use a separate directory of manual .fos copies for the document test. Originals are read only. Run the following commands at the repository root.

```powershell
$saves = Read-Host 'Folder of test saves'
& "$jdk\bin\javac.exe" --release 8 -encoding UTF-8 -d .work/java-check startup/GameFiles.java startup/PortableFiles.java tests/GameFilesCheck.java tests/PortableFilesCheck.java
& "$jdk\bin\java.exe" -ea -cp .work/java-check local.fnv.runtime.GameFilesCheck $exe
& "$jdk\bin\java.exe" -ea -cp .work/java-check local.fnv.runtime.PortableFilesCheck $saves
python -B -m unittest discover -s tests -p 'test_*.py'
.\tests\Build-Checks.ps1 -Sdk $sdk
```

The last command builds native checks for Android. Compiling them does not exercise them on the device.

## Acceptance before marking a prerelease ready

- [ ] Perform a clean install, import the base files, cancel and resume a transfer, and check wrong or missing files.
- [ ] Start a new game, save, quit and reload. Confirm export and import preserve the original. Reinstall a compatible signed build and verify the saves.
- [ ] Load a Strip save and a Windows save ten times each from a cold start. Check for crashes, navigation problems and FNVPortal warnings.
- [ ] Play two 30-minute sessions covering doors, exterior cell transitions, NPCs, audio, controls, suspend and resume. Record device, Android version, graphics settings, frame rate and temperature.
- [ ] Test the diagnostics export after an interrupted session. Retain the previous APK and separate save backups.
- [ ] Resolve reproducible crashes and any progress loss. Document remaining issues and supported devices.
- [ ] Confirm distribution permissions and applicable notices before attaching any binary. The native library embeds translated game and DLL code even when data archives are absent. Never upload signing keys, logs, saves, generated game code or private game files.

## References

[Upstream notice](https://github.com/ttom795/Skyrim_Android/blob/70700b03ac6ec44130383bbc1bfb225788449f09/LICENSE.md) · [Android signing](https://developer.android.com/studio/publish/app-signing) · [Android versioning](https://developer.android.com/studio/publish/versioning)

"""Install the debug APK and copy locally owned game files into its private directory."""

import argparse
import os
from pathlib import Path
import shlex
import subprocess


PACKAGE = "local.fnv.runtime"
GAME_ROOT = "files/game"
PREFS = GAME_ROOT + "/port/save/Documents/My Games/FalloutNV/FalloutPrefs.ini"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--game-dir", required=True, type=Path)
    parser.add_argument("--unpacked-exe", required=True, type=Path)
    parser.add_argument("--d3dx-dll", type=Path,
                        default=Path(os.environ.get("WINDIR", r"C:\Windows")) / "SysWOW64" / "d3dx9_38.dll")
    parser.add_argument("--apk", type=Path,
                        default=Path(__file__).resolve().parents[1] / ".work" / "new-vegas-startup.apk")
    parser.add_argument("--serial", help="ADB serial when more than one device is connected")
    parser.add_argument("--prefs", type=Path, help="Copy preferences if the app has none")
    parser.add_argument("--skip-data", action="store_true", help="Reuse an already verified Data transfer")
    opts = parser.parse_args()
    adb = ["adb", "-s", opts.serial] if opts.serial else ["adb"]
    game_files = {"FalloutNV.exe.unpacked.exe": opts.unpacked_exe,
                  "d3dx9_38.dll": opts.d3dx_dll}
    for name in ("binkw32.dll", "libvorbis.dll", "libvorbisfile.dll", "Fallout_default.ini"):
        game_files[name] = opts.game_dir / name
    inputs = [*game_files.values(), opts.apk, opts.game_dir / "Data" / "FalloutNV.esm"]
    if opts.prefs:
        inputs.append(opts.prefs)
    for source in inputs:
        if not source.is_file():
            parser.error(f"missing local input: {source}")

    def shell(script, **kwargs):
        command = f"run-as {PACKAGE} sh -c {shlex.quote(script)}"
        return subprocess.run([*adb, "shell", "-T", command], check=True, **kwargs)

    def copy_file(source, dest):
        path = shlex.quote(dest)
        temporary = shlex.quote(dest + ".incoming")
        with source.open("rb") as stream:
            shell(f"cat > {temporary} && test \"$(wc -c < {temporary})\" -eq {source.stat().st_size} && "
                  f"mv {temporary} {path}", stdin=stream)

    subprocess.run([*adb, "install", "--no-incremental", "-r", str(opts.apk)], check=True)
    shell(f"mkdir -p {GAME_ROOT}/Data")
    for name, source in game_files.items():
        copy_file(source, f"{GAME_ROOT}/{name}")
    if opts.prefs:
        prefs_dir = shlex.quote(PREFS.rsplit("/", 1)[0])
        shell(f"mkdir -p {prefs_dir}")
        exists = subprocess.run([*adb, "shell", "-T",
                                 f"run-as {PACKAGE} test -f {shlex.quote(PREFS)}"])
        if exists.returncode == 1:
            copy_file(opts.prefs, PREFS)
        else:
            exists.check_returncode()

    if not opts.skip_data:
        data = opts.game_dir / "Data"
        files = {path.relative_to(data).as_posix(): path.stat().st_size
                 for path in data.rglob("*") if path.is_file()}
        print(f"Copying {len(files)} files ({sum(files.values()) / 1e9:.2f} GB).", flush=True)
        with subprocess.Popen(["tar.exe", "-C", str(opts.game_dir), "-cf", "-", "Data"],
                              stdout=subprocess.PIPE) as archive:
            try:
                shell(f"tar -xf - -C {GAME_ROOT}", stdin=archive.stdout)
            finally:
                archive.stdout.close()
            if archive.wait():
                raise SystemExit("Could not stream the complete Data directory.")
        listing = shell(f"find {GAME_ROOT}/Data -type f -exec stat -c '%s %n' {{}} +",
                        capture_output=True, encoding="utf-8").stdout
        remote = {}
        for line in listing.splitlines():
            size, name = line.split(" ", 1)
            remote[name.removeprefix(f"{GAME_ROOT}/Data/")] = int(size)
        mismatches = [name for name, size in files.items() if remote.get(name) != size]
        if mismatches:
            raise SystemExit(f"{len(mismatches)} Data files missing or incomplete: {mismatches[:5]}")
        print(f"Verified the sizes of all {len(files)} Data files.")

    shell(f"test -s {GAME_ROOT}/Data/FalloutNV.esm")
    subprocess.run([*adb, "shell", "am", "start", "-W", "-n", PACKAGE + "/.LauncherActivity"], check=True)


if __name__ == "__main__":
    main()

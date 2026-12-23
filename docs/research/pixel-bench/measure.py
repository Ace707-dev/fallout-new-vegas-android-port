import os
import argparse
import base64
import json
from pathlib import Path
import re
import shlex
import statistics
import subprocess
import time

ADB = "C:/platform-tools/adb.exe"
DEVICE = os.environ["ANDROID_SERIAL"]
PACKAGE = "local.fnv.runtime"
ACTIVITY = PACKAGE + "/.StartupActivity"
HERE = Path(__file__).parent
CONFIG = "files/game/dxvk.conf"
PREFS = "files/game/port/save/Documents/My Games/FalloutNV/FalloutPrefs.ini"
SAVES = str(Path(PREFS).parent / "Saves").replace("\\", "/")

def adb(*args, payload=None):
    return subprocess.run([ADB, "-s", DEVICE, *args], input=payload,
                          stdout=subprocess.PIPE, check=True, timeout=15).stdout

def shell(command):
    return adb("shell", command).decode(errors="replace")

def private(command):
    return adb("exec-out", f"run-as {PACKAGE} sh -c {shlex.quote(command)}")

def write_private(path, data):
    temp = shlex.quote(path + ".bench-tmp")
    encoded = base64.b64encode(data).decode("ascii")
    private(f"printf %s {encoded} | base64 -d > {temp} && mv {temp} {shlex.quote(path)}")
    assert private("cat " + shlex.quote(path)) == data

def screenshot(name="screen"):
    (HERE / f"{name}.png").write_bytes(adb("exec-out", "screencap", "-p"))

def backup():
    for path, name in ((CONFIG, "dxvk.original"), (PREFS, "prefs.original")):
        destination = HERE / name
        if not destination.exists():
            destination.write_bytes(private("cat " + shlex.quote(path)))
    if not (HERE / "saves-before.txt").exists():
        save_hashes("saves-before")

def save_hashes(name):
    data = private(f"find {shlex.quote(SAVES)} -type f -exec sha256sum {{}} +")
    (HERE / f"{name}.txt").write_bytes(data)

def configure(cap, height):
    backup()
    shell(f"am force-stop {PACKAGE}")
    config = (HERE / "dxvk.original").read_bytes()
    prefs = (HERE / "prefs.original").read_bytes()
    if cap:
        config = config.rstrip(b"\r\n") + f"\nd3d9.maxFrameRate = {cap}\n".encode()
    if height:
        for key, value in (
            (b"iSize W", height * 16 // 9), (b"iSize H", height)
        ):
            prefs, count = re.subn(rb"(?m)^" + key + rb"=[0-9]+",
                                   key + b"=" + str(value).encode(), prefs)
            assert count == 1, key
    for path, data in ((CONFIG, config), (PREFS, prefs)):
        write_private(path, data)
    print(shell(f"am start -n {ACTIVITY}").strip(), flush=True)

def restore():
    shell(f"am force-stop {PACKAGE}")
    for path, name in ((CONFIG, "dxvk.original"), (PREFS, "prefs.original")):
        baseline = (HERE / name).read_bytes()
        write_private(path, baseline)
    verify_saves()

def verify_saves():
    save_hashes("saves-after")
    before = set((HERE / "saves-before.txt").read_text().splitlines())
    after = set((HERE / "saves-after.txt").read_text().splitlines())
    print(f"Saves identical to start: {before == after}", flush=True)

def thermal():
    text = shell("dumpsys thermalservice")
    _, _, current = text.partition("Current temperatures from HAL:")
    if current:
        text = current.split("Current cooling devices from HAL:", 1)[0]
    values = re.findall(r"Temperature\{mValue=([-\d.]+), mType=-?\d+, mName=(VIRTUAL-SKIN|battery), mStatus=(\d+)\}", text)
    return {name: {"c": float(temp), "status": int(status)} for temp, name, status in values}

def benchmark(label, seconds, thermal_every):
    layers = shell("dumpsys SurfaceFlinger --list")
    matches = re.findall(r"RequestedLayerState\{([^}\r\n]+SurfaceView\[" + re.escape(PACKAGE) +
                         r"[^}\r\n]+?\(BLAST\)#\d+) parentId=", layers)
    assert len(matches) == 1, matches
    latency = "dumpsys SurfaceFlinger --latency " + shlex.quote(matches[0])
    pid = int(shell(f"pidof {PACKAGE}").strip())
    hz = int(shell("getconf CLK_TCK"))
    proc = f"cat /proc/{pid}/stat"

    def cpu():
        fields = shell(proc).rsplit(")", 1)[1].split()
        return (int(fields[11]) + int(fields[12])) / hz

    initial_temperature = thermal()
    start_cpu = cpu()
    start = time.monotonic()
    last = 0
    times = []
    temperatures = [{"seconds": 0, "sensors": initial_temperature}]
    next_temperature = thermal_every
    while time.monotonic() - start < seconds:
        data = shell(latency)
        presented = set()
        for line in data.splitlines()[1:]:
            row = line.split()
            if len(row) == 3:
                stamp = int(row[1])
                if 0 < stamp < 9223372036854775807:
                    presented.add(stamp)
        if presented:
            if last:
                times.extend(sorted(t for t in presented if t > last))
            last = max(presented)
        elapsed = time.monotonic() - start
        if thermal_every and elapsed >= next_temperature:
            sampled_cpu = cpu()
            sensors = thermal()
            temperatures.append({"seconds": round(elapsed, 1), "sensors": sensors})
            if len(times) > 1:
                checkpoint = dict(label=label, seconds=round(elapsed, 1), frames=len(times),
                                  fps=round((len(times)-1) * 1e9/(times[-1]-times[0]), 2),
                                  cpu_core_pct=round((sampled_cpu-start_cpu)/elapsed*100, 1),
                                  temp_before=initial_temperature, temp_after=sensors)
                (HERE / f"{label}.partial.json").write_text(json.dumps(checkpoint, indent=2))
            next_temperature += thermal_every
        time.sleep(0.55)
    elapsed = time.monotonic() - start
    final_cpu = cpu()
    assert int(shell(f"pidof {PACKAGE}").strip()) == pid
    intervals = [(b-a)/1e6 for a,b in zip(times, times[1:])]
    assert len(intervals) > seconds * 5, len(intervals)
    log = private("cat files/game/port/log.txt").decode(errors="replace")
    final_temperature = thermal()
    temperatures.append({"seconds": round(elapsed, 1), "sensors": final_temperature})
    result = dict(label=label, seconds=round(elapsed,1), frames=len(times),
                  fps=round(1000/statistics.mean(intervals),2),
                  p95_ms=round(statistics.quantiles(intervals,n=100)[94],2),
                  cpu_core_pct=round((final_cpu-start_cpu)/elapsed*100,1),
                  temp_before=initial_temperature, temp_after=final_temperature,
                  temperature_samples=temperatures,
                  render_devices=re.findall(r"(?m)^CreateDevice [^\r\n]+", log),
                  effective_caps=re.findall(r"(?m)^info:\s+d3d9\.maxFrameRate = \d+", log),
                  profiler_enabled="profiler on (save/noprof.txt turns it off)" in log,
                  raw_frame_intervals_ms=intervals)
    (HERE / f"{label}.json").write_text(json.dumps(result, indent=2))
    (HERE / f"{label}.log").write_text("\n".join(log.splitlines()[-220:]), encoding="utf-8")
    screenshot(label)
    del result["raw_frame_intervals_ms"]
    del result["temperature_samples"]
    print(json.dumps(result), flush=True)

parser = argparse.ArgumentParser()
parser.add_argument("action", choices=["screen", "backup", "configure", "bench", "restore", "verify-saves"])
parser.add_argument("--cap", type=int, default=0)
parser.add_argument("--height", type=int, default=0)
parser.add_argument("--label", default="screen")
parser.add_argument("--seconds", type=int, default=45)
parser.add_argument("--thermal-every", type=int, default=0)
args = parser.parse_args()
if args.action == "screen":
    screenshot(args.label)
elif args.action == "backup":
    backup()
elif args.action == "configure":
    configure(args.cap, args.height)
elif args.action == "bench":
    benchmark(args.label, args.seconds, args.thermal_every)
elif args.action == "restore":
    restore()
elif args.action == "verify-saves":
    verify_saves()

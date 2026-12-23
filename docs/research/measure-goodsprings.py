import os
"""Time a confirmed Goodsprings save load on the connected Pixel 7."""

import argparse
import datetime
import math
from pathlib import Path
import re
import struct
import subprocess
from statistics import mean
import time


ADB = ["C:/platform-tools/adb.exe", "-s", os.environ["ANDROID_SERIAL"]]
SURFACE = re.compile(r"RequestedLayerState\{(.*SurfaceView.*local\.fnv\.runtime.*\(BLAST\)#\d+) parentId=")


def read_device(*command, text=False):
    for attempt in range(3):
        try:
            return subprocess.check_output(ADB + list(command), text=text, timeout=12, stderr=subprocess.PIPE)
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
            if attempt == 2:
                raise
            time.sleep(1)


def hud_visible(frame):
    width, height = struct.unpack_from("<II", frame)
    if (width, height) != (2400, 1080):
        return False
    offset = len(frame) - width * height * 4
    if offset not in (12, 16):
        raise ValueError(f"Unexpected screencap header size: {offset}")

    def gold_pixels(y):
        count = 0
        for x in range(384, 560, 4):
            pixel = offset + 4 * (y * width + x)
            red, green, blue = frame[pixel : pixel + 3]
            count += red >= 185 and green >= 100 and red >= green + 25 and green >= blue + 45
        return count

    # Gold horizontal lines below the HP bar have a dark gap between them.
    return gold_pixels(977) >= 40 and gold_pixels(984) >= 40 and gold_pixels(981) <= 22


def measure_fps(warmup, duration):
    layers = read_device("shell", "dumpsys", "SurfaceFlinger", "--list", text=True)
    match = SURFACE.search(layers)
    if not match:
        raise ValueError("Game surface was not found")
    command = f"dumpsys SurfaceFlinger --latency '{match[1]}'"

    def frame_times():
        result = read_device("shell", command, text=True)
        for row in result.splitlines():
            fields = row.split()
            if len(fields) == 3 and all(field.isdecimal() for field in fields):
                actual = int(fields[1])
                if 0 < actual < 2**63 - 1:
                    yield actual

    def resources():
        command = """p=$(pidof local.fnv.runtime); test -n "$p" || exit 1
        read -r uptime _ < /proc/uptime
        printf '%s %s\n' "$p" "$uptime"
        run-as local.fnv.runtime cat /proc/"$p"/stat /proc/"$p"/statm"""
        identity, stat, statm = read_device("shell", command, text=True).splitlines()
        pid, uptime = identity.split()
        fields = stat.rsplit(")", 1)[1].split()
        ticks = int(fields[11]) + int(fields[12])
        return pid, float(uptime), ticks, int(statm.split()[1])

    page_size, ticks_per_second, cores, mem_kib = map(int, read_device("shell", """
        getconf PAGESIZE; getconf CLK_TCK; getconf _NPROCESSORS_ONLN
        awk '/^MemTotal:/ {print $2}' /proc/meminfo
        """, text=True).split())
    time.sleep(warmup)
    samples = [resources()]
    first = max(frame_times())
    frames = {first}
    previous = first
    skipped_seconds = 0.0
    dropped_windows = 0
    gaps = set()
    start = time.monotonic()
    deadline = start + duration
    next_sample = start + 5
    while time.monotonic() < deadline:
        time.sleep(0.65)
        sample = set(frame_times())
        if sample and min(sample) > previous:
            skipped_seconds += (min(sample) - previous) / 1e9
            dropped_windows += 1
            gaps.add(min(sample))
        frames.update(timestamp for timestamp in sample if timestamp > first)
        previous = max(frames)
        if time.monotonic() >= next_sample:
            samples.append(resources())
            next_sample += 5
    samples.append(resources())
    seconds = (max(frames) - first) / 1e9 - skipped_seconds
    if seconds < duration - 5:
        raise ValueError(f"Only {seconds:.2f} s of gameplay frames were available")
    ordered = sorted(frames)
    if len({sample[0] for sample in samples}) != 1:
        raise ValueError("Game process restarted during sampling")
    _, t0, ticks0, _ = samples[0]
    _, t1, ticks1, _ = samples[-1]
    cpu = 100 * (ticks1 - ticks0) / ((t1 - t0) * ticks_per_second * cores)
    ram_mib = mean(sample[3] for sample in samples) * page_size / (1024 * 1024)
    memory_percent = 100 * ram_mib * 1024 / mem_kib
    return ([(later - earlier) / 1e6 for earlier, later in zip(ordered, ordered[1:]) if later not in gaps],
            seconds, cpu, ram_mib, memory_percent, len(samples), dropped_windows, skipped_seconds)


def device_state():
    return read_device("shell", """
        dumpsys thermalservice | grep 'Thermal Status' | head -n 1
        for i in 0 4 6; do
          printf 'cpu%s max kHz: ' "$i"
          cat /sys/devices/system/cpu/cpufreq/policy$i/scaling_max_freq
        done
        """, text=True).strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("build", choices=("O0", "O1", "watchdog-baseline", "watchdog-sampled",
                                          "watchdog-baseline-resources", "watchdog-sampled-resources",
                                          "load-fix-O1", "load-fix-O1-noprof", "load-fix-O2"))
    parser.add_argument("--save-label", default="Save 4", help="Identity of the save selected on screen")
    parser.add_argument("--fps-only", action="store_true", help="Measure FPS after an already timed load")
    parser.add_argument("--warmup", type=int, default=10)
    parser.add_argument("--duration", type=int, default=30)
    args = parser.parse_args()
    output = Path(__file__).resolve().parent
    log = output / f"goodsprings-benchmark-{args.build}.txt"
    with log.open("a" if args.fps_only else "w", encoding="utf-8") as stream:
        def record(message):
            print(message, flush=True)
            print(message, file=stream, flush=True)

        if args.fps_only:
            if not hud_visible(read_device("exec-out", "screencap")):
                raise SystemExit("Gameplay HUD is not visible")
            record("FPS measurement resumed separately after the load")
        else:
            stamp = datetime.datetime.now().astimezone().isoformat(timespec="milliseconds")
            start = time.monotonic()
            record(f"{args.build} confirmed Load for {args.save_label} at {stamp}")
            subprocess.run(ADB + ["shell", "input", "swipe", "2015", "925", "2015", "925", "200"], check=True)
            previous = 0.0
            while time.monotonic() - start < 480:
                elapsed = time.monotonic() - start
                if hud_visible(read_device("exec-out", "screencap")):
                    record(f"Gameplay HUD appeared between {previous:.1f} and {time.monotonic() - start:.1f} s")
                    png = read_device("exec-out", "screencap", "-p")
                    (output / f"goodsprings-benchmark-{args.build}.png").write_bytes(png)
                    break
                previous = elapsed
                time.sleep(4)
            else:
                raise SystemExit("Gameplay HUD did not appear within 480 s")
        record("Before sampling:\n" + device_state())
        intervals, elapsed, cpu, ram, memory_percent, samples, gaps, skipped = measure_fps(
            args.warmup, args.duration)
        record("After sampling:\n" + device_state())
        frames = len(intervals)
        record(f"{frames} presented frames in {elapsed:.2f} s after {args.warmup} s warmup: {frames / elapsed:.2f} FPS")
        ordered = sorted(intervals)
        p95 = ordered[math.ceil(frames * 0.95) - 1]
        p99 = ordered[math.ceil(frames * 0.99) - 1]
        slow = sum(interval >= 45 for interval in intervals)
        record(f"p95 {p95:.2f} ms; p99 {p99:.2f} ms; intervals >=45 ms: {slow}/{frames} ({slow / frames:.2%})")
        record(f"App CPU {cpu:.2f}% of total; resident RAM {ram:.1f} MiB ({memory_percent:.2f}%) over {samples} samples")
        if gaps:
            record(f"Excluded {gaps} missing presentation intervals covering {skipped:.2f} s")
        (output / f"goodsprings-benchmark-{args.build}-intervals.csv").write_text(
            "frame_interval_ms\n" + "".join(f"{interval:.6f}\n" for interval in intervals), encoding="utf-8")


if __name__ == "__main__":
    main()

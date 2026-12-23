"""Compare two complete per-thread snapshots from P. CPU percent is per core."""
import argparse
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("file", type=Path)
parser.add_argument("--first", type=int)
parser.add_argument("--last", type=int)
args = parser.parse_args()
samples = {}
pending = None
for line in args.file.read_text(encoding="utf-8-sig", errors="replace").splitlines():
    if line == "# end":
        if pending is not None:
            samples[window] = session, time, hz, main, pending
        pending = None
    elif line.startswith("# "):
        session, window, time, hz, main = map(int, line.split()[1:])
        pending = {}
    elif pending is not None:
        fields = line.split()
        if len(fields) == 11:
            tid, birth, entry, mask, *values, name = fields
            pending[int(tid), birth] = entry, mask, list(map(int, values)), name
if len(samples) < 2:
    parser.error("Need two complete samples")
first = min(samples) if args.first is None else args.first
last = max(samples) if args.last is None else args.last
if first not in samples or last not in samples or first >= last:
    parser.error("Check window numbers")
s, start, hz, main, a = samples[first]
other, end, hz2, owner, b = samples[last]
if (s,hz,main) != (other,hz2,owner) or end <= start or hz <= 0:
    parser.error("Incompatible snapshots")
print(f"session={s} windows={first}-{last} seconds={(end-start)/1e9:.2f} main={main} unmatched={len(a.keys() ^ b.keys())}")
print("TID entry mask CPU% runqueue_ms A55/A78/X1% name")
rows = []
for key in a.keys() & b.keys():
    tid, birth = key
    old_entry, old_mask, before, _ = a[key]
    entry, mask, after, name = b[key]
    if entry != old_entry:
        continue
    ticks, run, wait, *clusters = [y-x for x,y in zip(before,after)]
    if ticks < 0:
        continue
    if before[1] < 0 or run < 0 or (not run and ticks):
        run = ticks*1e9/hz
    cpu = run*100/(end-start)
    delay = f"{wait/1e6:.2f}" if before[2]>=0 and wait>=0 else "?"
    shares = "?"
    if min(before[3:])>=0 and min(clusters)>=0 and sum(clusters)>0:
        shares = "/".join(f"{x*100/sum(clusters):.1f}" for x in clusters)
    if old_mask != mask:
        mask = old_mask+"->"+mask
    rows.append((cpu, f"{tid} {entry} {mask} {cpu:.2f} {delay} {shares} {name}"))
for _, row in sorted(rows,reverse=True):
    print(row)

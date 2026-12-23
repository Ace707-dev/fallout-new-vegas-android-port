"""Aggregate complete CPU29 windows. Run on an adb pull of port/cpu29.tsv."""
import argparse
from collections import defaultdict
from pathlib import Path

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("file", type=Path)
p.add_argument("--first", type=int, default=0)
p.add_argument("--last", type=int, default=2**32)
args = p.parse_args()
names = ["set","sub","merge","pool","visible"]
windows = defaultdict(list)
for line in args.file.read_text(encoding="utf-8-sig").splitlines():
    fields = line.split("\t")
    if len(fields) != 15:
        raise SystemExit("Incomplete line. Pull again after a window closes.")
    session, window, mode, name = fields[:4]
    if args.first <= int(window) <= args.last:
        windows[session,mode,int(window)].append((name,list(map(int,fields[4:]))))
totals = defaultdict(lambda: [[0]*11 for _ in names])
counts = defaultdict(int)
for (session,mode,window), rows in windows.items():
    if [r[0] for r in rows] != names:
        raise SystemExit(f"Missing or duplicate rows in {session} {mode} {window}")
    counts[session,mode] += 1
    for dest, (_, values) in zip(totals[session,mode], rows):
        for i,v in enumerate(values):
            dest[i] = max(dest[i],v) if i == 10 else dest[i]+v
if not totals:
    raise SystemExit("No windows selected")
print("session mode windows route calls native fallback checks mismatch work groups samples cpu_ns partial off native% ns/sample")
for key, rows in totals.items():
    for name, v in zip(names,rows):
        print(*key, counts[key], name, *v, round(100*v[1]/v[0],2) if v[0] else "-",
              round(v[8]/v[7],1) if v[7] else "-")

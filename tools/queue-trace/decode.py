"""Decode a pulled queue-trace.bin or queue-trace.previous.bin to CSV."""
import argparse
import csv
from pathlib import Path
import struct
import sys

HEADER = struct.Struct("<6I3Q")
ENTRY = struct.Struct("<QQ14I")
NAMES = ("-", "wait", "acquired", "unlock", "unlocked", "push", "reserved", "stored",
         "transfer", "head", "pop", "bulk", "clear", "cleared")
WINDOWS = ("tail", "first-null-head", "first-null-active-store", "first-null-pending-store",
           "first-null-transfer", "first-null-bulk", "repeat")
FIELDS = ("seq", "ns", "frame", "tid", "guest", "op", "caller", "queue", "slot", "value",
          "active_base", "active_n", "pending_base", "pending_n", "owner", "depth")


def read_trace(data):
    if len(data) < HEADER.size:
        raise ValueError("Missing trace header")
    magic, version, cap, size, windows, pid, seq, skipped, anomalies = HEADER.unpack_from(data)
    if (magic, version, cap, size, windows) != (0x3151564e, 1, 512, ENTRY.size, len(WINDOWS)):
        raise ValueError("Not a supported queue trace")
    stride = 8 + cap * size
    if len(data) != HEADER.size + windows * stride:
        raise ValueError("Incomplete trace")
    result = {}
    for ix, name in enumerate(WINDOWS):
        pos = HEADER.size + ix * stride
        end = struct.unpack_from("<Q", data, pos)[0] if ix else seq
        if not end:
            continue
        rows = []
        for index in range(cap):
            row = ENTRY.unpack_from(data, pos + 8 + index * size)
            if not row[0] or not end - cap < row[0] <= end:
                continue
            if (row[0] - 1) % cap != index or not 0 < row[5] < len(NAMES):
                raise ValueError("Invalid event in " + name)
            rows.append(dict(zip(FIELDS, row)))
        result[name] = sorted(rows, key=lambda row: row["seq"])
    return {"pid": pid, "events": seq, "skipped": skipped, "anomalies": anomalies}, result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trace", type=Path)
    parser.add_argument("-o", "--output", type=Path)
    args = parser.parse_args()
    meta, windows = read_trace(args.trace.read_bytes())
    print(meta, file=sys.stderr)
    out = args.output.open("w", newline="", encoding="utf8") if args.output else sys.stdout
    try:
        writer = csv.DictWriter(out, fieldnames=("window", *FIELDS))
        writer.writeheader()
        for name, rows in windows.items():
            print(name, len(rows), file=sys.stderr)
            for row in rows:
                row["op"] = NAMES[row["op"]]
                for key in ("caller", "queue", "slot", "value", "active_base", "pending_base"):
                    row[key] = f"0x{row[key]:08x}"
                writer.writerow({"window": name, **row})
    finally:
        if args.output:
            out.close()


if __name__ == "__main__":
    main()

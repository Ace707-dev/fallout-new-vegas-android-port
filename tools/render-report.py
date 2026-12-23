"""Summarize F/G/H/I/J/K/L/M/N/O/P/Q/R/S/T/U windows of cache-experiment.log."""
import argparse
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("log", type=Path)
parser.add_argument("--session")
parser.add_argument("--mode", choices=("F","G","H","I","J","K","L","M","N","O","P","Q","R","S","T","U"), default="F")
parser.add_argument("--first", type=int, default=1)
parser.add_argument("--last", type=int, default=2**31)
args = parser.parse_args()
rows = []
for line in args.log.read_text(encoding="utf-8-sig").splitlines():
    if "FNVCache:" not in line:
        continue
    row = dict(t.split("=", 1) for t in line.split() if "=" in t)
    if row.get("mode") == args.mode and ("o_neon" if args.mode in ("O","P","Q","R","S","T","U") else "i_lighting30" if args.mode in ("I","J","K","L","M","N","O","P","Q","R","S","T","U") else "clock_ns") in row:
        rows.append(row)
if not rows:
    parser.error("No matching profile data")
session = args.session or rows[-1]["session"]
rows = [r for r in rows if r["session"] == session and
        args.first <= int(r["window"]) <= args.last]
if not rows:
    parser.error("No matching windows")

def total(key):
    return sum(int(r[key]) for r in rows)

frames = total("frames")
if all("l_radius" in row for row in rows):
    print("lighting totals", " ".join(f"{k}={total(k)}" for k in rows[0] if k.startswith("l_")))
print(f"session={session} frames={frames} windows={len(rows)}")
if args.mode in ("I","J","K","L","M","N","O","P","Q","R","S","T","U"):
    if any(float(r["fps"])<=0 for r in rows):
        parser.error("Nonpositive FPS in window")
    elapsed=sum(int(r["frames"])/float(r["fps"]) for r in rows)
    cpu=sum(int(r["frames"])*float(r["cpu_ms_frame"]) for r in rows)/frames
    print(f"fps={frames/elapsed:.2f} cpu_ms_frame={cpu:.3f} door_skips={total('door_skips')} "
          f"cache_mismatch={total('mismatch')} failures={total('failures')}")
    if args.mode in ("O","P","Q","R","S","T","U"):
        off=0
        for row in rows:
            off |= int(row["o_off"])
        print(f"inverse_checks={total('o_inverse')} neon_checks={total('o_neon')} "
              f"matrix_mismatches={total('o_bad')} disabled_mask={off:#x}")
        if args.mode in ("Q","R","S","T","U"):
            if any("q_off" not in r for r in rows):
                parser.error("Missing Q counters")
            mask=0
            for r in rows:
                mask |= int(r["q_off"])
            if args.mode in ("T","U"):
                if any("t_disabled" not in r for r in rows):
                    parser.error("Missing T counters")
                print(f"transform_native/frame={total('t_native')/frames:.2f} checks={total('t_checks')} "
                      f"fallback={total('t_fallback')} disabled={max(int(r['t_disabled']) for r in rows)}")
            if args.mode in ("S","T","U"):
                if any("s_off" not in r for r in rows):
                    parser.error("Missing S counters")
                print(f"pair_calls/frame={total('s_pairs')/frames:.2f} single_calls/frame={total('s_single')/frames:.2f} "
                      f"checks={total('s_checks')} transitions={total('s_transitions')} "
                      f"disabled={max(int(r['s_off']) for r in rows)}")
            for route in (("q_light",) if args.mode in ("S","T","U") else ("q_tex","q_light")):
                print(f"{route}_per_frame={total(route)/frames:.2f} "
                      f"checks={total(route+'_checks')} fallback_per_frame={total(route+'_fallback')/frames:.2f}")
            print(f"q_disabled_mask={mask:#x}")
        raise SystemExit(0)
    if args.mode in ("M","N"):
        grouped=0
        for name in ("stream","indices","decl","fvf","tex","vs","ps"):
            calls,pairs,repeats,errors,bypass=map(sum,zip(*(map(int,r["m_"+name].split(",")) for r in rows),strict=True))
            grouped+=pairs
            eligible=calls-errors-bypass
            ratio=f"{100*repeats/eligible:.2f}%" if eligible and name in ("stream","indices","decl","fvf") else "n/a"
            print(f"m_{name} calls/frame={calls/frames:.2f} pairs/frame={pairs/frames:.2f} "
                  f"repeats/frame={repeats/frames:.2f} rate={ratio} errors={errors} bypass={bypass}")
        skipped=0
        if args.mode=="N":
            for name in ("stream","indices"):
                hits,checks,bad,off=zip(*(map(int,r["n_"+name].split(",")) for r in rows),strict=True)
                skipped+=sum(hits)
                print(f"n_{name} skipped/frame={sum(hits)/frames:.2f} checks={sum(checks)} "
                      f"mismatches={sum(bad)} disabled={max(off)}")
        print(f"grouped/frame={grouped/frames:.2f} skipped_buffer_calls={skipped} skipped/frame={skipped/frames:.2f}")
    routes=["i_shadow","i_lighting30"]
    if args.mode in ("J","K","L","M","N"):
        routes.extend(["j_adt","j_adt4","j_pass209","j_px"])
    if args.mode in ("K","L","M","N"):
        routes.append("k_wvp")
        print(f"D3DX entries={sorted({r['k_entry'] for r in rows})} "
              f"targets={sorted({r['k_target'] for r in rows})} unsupported={total('k_unknown')}")
        n,ns=map(sum,zip(*(map(int,r["k_clock"].split(",")) for r in rows),strict=True))
        print(f"clock samples={n} inclusive estimates, do not sum nested stages")
        for name in ("shadow","adt","lights","eye","direction","vs0","vs25",
                     "map30","map34","position","normal","normalize","eye_coord"):
            calls,samples,cpu=map(sum,zip(*(map(int,r["k_"+name].split(",")) for r in rows),strict=True))
            estimate="n/a"
            if samples and n:
                estimate=f"{max(0,cpu/samples-ns/n)*calls/frames/1e6:.4f}"
            print(f"k_{name} calls/frame={calls/frames:.2f} samples={samples} cpu_ms/frame={estimate}")
    for route in routes:
        fast,fallback,checks,bad,off=zip(*(map(int,r[route].split(",")) for r in rows),strict=True)
        print(f"{route} fast/frame={sum(fast)/frames:.2f} fallback/frame={sum(fallback)/frames:.2f} "
              f"checks={sum(checks)} mismatches={sum(bad)} disabled={max(off)}")
    raise SystemExit(0)
if not total("clock_samples"):
    parser.error("No clock calibration samples")
clock = total("clock_ns") / total("clock_samples")
print(f"Clock baseline {clock:.0f} ns. Inclusive CPU estimates overlap. Do not sum.")
for name in ("batch", "standard", "skinned", "prep", "transform", "draw"):
    calls = total(name+"_calls")
    n = total(name+"_samples")
    value = "insufficient samples"
    if n >= 30:
        ns = total(name+"_sample_ns") / n - clock
        value = f"{ns*calls/frames/1e6:.3f} ms/frame" if ns > 0 else "below clock baseline"
    print(f"{name:10} {calls/frames:8.2f} calls/frame {n:8} samples   {value}")
for name in ("prep_reuse", "prep_slow", "draw_skin", "draw_indexed", "draw_plain"):
    print(f"{name}={total(name)}")

if args.mode in ("G","H"):
    print("Separate views of Standard. Never add bridge times to stage times.")
    for group, fields in (
        ("stages","collector setup prepare_a prepare_b update_a update_b alpha reset shadow_test submit geo_end shader_end"),
        ("bridge","vs_const ps_const state bind buffers device_draw"),
    ):
        passes=total("g_"+group)
        print(f"{group}: {passes} sampled passes")
        if not passes:
            continue
        for name in fields.split():
            pairs=[tuple(map(int,r["g_"+name].split(","))) for r in rows]
            n=sum(count for count,_ in pairs)
            ns=sum(t for _,t in pairs)-n*clock
            # Normalize by sampled passes, including passes with no such call.
            scale=total("standard_calls")/passes/frames
            value="insufficient samples" if n<30 else (
                f"{ns*scale/1e6:.3f} ms/frame" if ns>0 else "below clock baseline")
            print(f"{name:12} {n*scale:8.2f} estimated calls/frame {n:8} samples   {value}")

if args.mode == "H":
    def columns(key):
        return list(zip(*(map(int, r[key].split(",")) for r in rows), strict=True))

    print("PrepareB dispatches per frame")
    for name, counts in zip(("ShadowLight","Lighting30","Water","Sky","Grass","NoLighting","Other"),
                            columns("h_shaders"), strict=True):
        print(f"{name:12} {sum(counts)/frames:8.2f}")
    print("Matrix routes. Paired CPU deltas exclude the native commit and dispatch overhead.")
    for name in ("shadow","lighting30","forward"):
        fast,fallback,checks,bad,off,orig,native=columns("h_"+name)
        n=sum(checks)
        delta=f"{(sum(orig)-sum(native))/n:.1f} ns/check" if n>=30 else "insufficient samples"
        print(f"{name:12} fast/frame={sum(fast)/frames:.2f} fallback/frame={sum(fallback)/frames:.2f} "
              f"checks={n} mismatches={sum(bad)} disabled={max(off)} delta={delta}")

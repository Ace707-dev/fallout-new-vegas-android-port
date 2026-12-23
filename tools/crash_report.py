"""Resolve archived Android crash traces against a local fnv_decomp checkout."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import re
from urllib.parse import quote


HEADER = re.compile(r"^CRASH: signal .*$", re.M)
FRAME = re.compile(r"^\s*#(-?\d+)\s+(\S+)(?:[ \t]+\(([^)\n]+)\))?", re.M)
GUEST = re.compile(r"f_([0-9a-fA-F]+)(?:\+0x[0-9a-fA-F]+)?$")
MARKER = re.compile(r"^//\s*@fnv\s+0x([0-9a-f]+)\b", re.I | re.M)


class Symbols:
    def __init__(self, root, generated=None):
        self.root = root.resolve()
        manifest = json.loads((root / "build/units.json").read_text(encoding="utf-8"))
        if "1.4.0.525" not in manifest.get("note", ""):
            raise ValueError("Expected a Steam 1.4.0.525 manifest")
        self.index = {int(f["address"], 16): (u["source"], f["symbol"])
                      for u in manifest["units"] for f in u["functions"]}
        self.files = {}
        self.modules = {}
        if generated:
            for table in sorted(generated.glob("*_table.c")):
                if table.name != "exe_table.c":
                    for addr in re.findall(r"\{0x([0-9a-fA-F]+)u,\s*f_", table.read_text()):
                        self.modules[int(addr, 16)] = table.stem.removesuffix("_table")

    def lookup(self, address):
        if address not in self.index:
            return None
        src, sym = self.index[address]
        file = (self.root / src).resolve()
        if not file.is_relative_to(self.root):
            raise ValueError("Invalid source path")
        if src not in self.files:
            locations = self.files[src] = {}
            if file.is_file():
                code = file.read_text(encoding="utf-8", errors="replace")
                last, line = 0, 1
                for marker in MARKER.finditer(code):
                    line += code.count("\n", last, marker.start())
                    last = marker.start()
                    name, confidence, origin = None, None, None
                    for row in code[marker.end():marker.end()+1800].splitlines():
                        if row.strip() and not row.lstrip().startswith("//"):
                            break
                        if row.startswith("// src:"):
                            origin = row[7:].strip()
                        if row.startswith("// pdb:") and "|" in row:
                            name = row.split(":", 1)[1].split("|")[0].strip()
                            confidence = row.rsplit(",", 1)[-1].strip()
                            break
                    locations[int(marker[1], 16)] = (line, name, confidence, origin)
        line, pdb, confidence, origin = self.files[src].get(address, (None,)*4)
        name = pdb
        if not name or confidence != "high":
            name = sym[1:].split("@")[0] if sym.startswith("?") and not sym.startswith("??") else sym
        return dict(name=name, source=src, line=line, symbol=sym, pdb=pdb,
                    confidence=confidence, provenance=origin)


def parse(text):
    hits = list(HEADER.finditer(text))
    for i, hit in enumerate(hits):
        body = text[hit.start():hits[i+1].start() if i+1 < len(hits) else None]
        frames = []
        for match in FRAME.finditer(body):
            number, module, name = match.groups()
            guest = GUEST.fullmatch(name or "") if module.startswith("libmain.so+") else None
            frames.append(dict(number=int(number), native=module, label=name,
                               guest=int(guest[1], 16) if guest else None))
        base = re.search(r"guest mem base (0x[0-9a-f]+)", body, re.I)
        fault = re.search(r"at address (0x[0-9a-f]+)", hit[0], re.I)
        offset = int(fault[1], 16) - int(base[1], 16) if fault and base else -1
        saved = next((f for f in frames if f["number"] == -1), None)
        pc = saved["native"] if saved else None
        origin = next((f for f in frames if f["number"] >= 0 and f["native"] == pc), None)
        if not origin:
            origin = saved
        if not origin:
            sig = next((j for j,f in enumerate(frames) if "sigreturn" in (f["label"] or "")), None)
            if sig is not None and sig+1 < len(frames):
                origin = frames[sig+1]
        regs = re.findall(r"^ +(?:sp |x\d+ |eax |guest mem base ).+$", body, re.M)
        key = (hit[0], tuple(regs), tuple(f["native"] for f in frames))
        yield key, dict(header=hit[0], line=text.count("\n", 0, hit.start())+1,
                        guest_fault=hex(offset) if 0 <= offset < 2**32 else None,
                        pc=pc or (origin and origin["native"]), origin=origin, frames=frames)


def report(paths, symbols, out):
    out.mkdir(parents=True, exist_ok=True)
    unique = {}
    for path in sorted(set(paths)):
        raw = path.read_bytes()
        if b"CRASH: signal " not in raw:
            continue
        text = raw.decode("utf-8", errors="replace").replace("\r", "")
        for key, row in parse(text):
            if key in unique and key[1] and key[2]:
                unique[key]["copies"].append(str(path))
                continue
            if key in unique:
                key += (str(path), row["line"])
            unique[key] = row
            row.update(log=str(path), copies=[])
            for f in row["frames"]:
                f["resolved"] = symbols.lookup(f["guest"]) if f["guest"] else None
                f["module"] = symbols.modules.get(f["guest"])
            # #-2 is the saved link register, not an unwound frame.
            first = next((f for f in row["frames"] if f["guest"] and f["number"] != -2), None)
            row["first_guest"] = first
            row["group"] = (first["label"].split("+")[0] if first else
                            (row["pc"] or "unknown").split("+")[0])
    rows = list(unique.values())
    counts = Counter(r["group"] for r in rows)
    def link(file, line):
        rel = quote(Path(os.path.relpath(file, out)).as_posix())
        return rel + (f"#L{line}" if line else "")
    def label(f):
        if f and f["module"] and not f["resolved"]:
            return f["module"] + " (tabla del port)"
        if not f or not f["resolved"]:
            return "Sin correspondencia"
        info = f["resolved"]
        return "[\u0060{}\u0060]({}){}".format(info["name"], link(symbols.root/info["source"], info["line"]),
                                             "" if info["confidence"] == "high" else " (tentativo)")
    copies = sum(len(r["copies"]) for r in rows)
    md = ["# Cierres de New Vegas · Steam 1.4.0.525", "",
          f"{len(rows)} informes distintos · {copies} copias idénticas excluidas · "
          f"{sum(bool(r['first_guest'] and r['first_guest']['resolved']) for r in rows)} con nombre para el primer marco del juego.",
          "", "Agrupación por la primera función recompilada de la pila o, si falta, por módulo. "
          "El historial mezcla versiones y pruebas. Los recuentos no estiman la frecuencia actual. "
          "Los enlaces apuntan al marcador de función en el C++ reconstruido. "
          "Los desplazamientos ARM64 no se suman a direcciones x86. "
          "Solo se usa el nombre PDB cuando el proyecto marca confianza alta. Los demás son símbolos tentativos del manifiesto.",
          "", "| Grupo | Función de referencia | Informes |", "|---|---|---:|"]
    for group, n in counts.most_common():
        first = next(r["first_guest"] for r in rows if r["group"] == group)
        md.append(f"| {group} | {label(first)} | {n} |")
    for r in rows:
        origin = r["origin"]
        md.extend(["", f"## {r['group']} · [{Path(r['log']).name}]({link(r['log'], r['line'])})",
                   "", r["header"], "", "PC nativo \u0060" + (r["pc"] or "desconocido") +
                   "\u0060 · Dirección de acceso en el juego \u0060" + (r["guest_fault"] or "desconocida") + "\u0060", ""])
        for f in r["frames"]:
            if f["guest"] and f["number"] != -2 and (f["number"] >= 0 or not any(
                    other["number"] >= 0 and other["native"] == f["native"] for other in r["frames"])):
                md.append(f"- #{f['number']:02} \u0060{f['label']}\u0060 {label(f)}" +
                          (" **(PC del fallo)**" if f is origin else ""))
    (out/"crashes.md").write_text("\n".join(md)+"\n", encoding="utf-8")
    (out/"crashes.json").write_text(json.dumps(rows, indent=2, ensure_ascii=False), encoding="utf-8")
    print(md[2])


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--decomp", type=Path, required=True)
    ap.add_argument("--generated", type=Path, help="Optional generated module tables from the same build")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("logs", nargs="+", type=Path)
    args = ap.parse_args()
    files = []
    for p in args.logs:
        if p.is_dir():
            files.extend(q for q in p.rglob("*") if q.is_file() and q.suffix.lower() in (".log", ".txt"))
        elif p.is_file():
            files.append(p)
        else:
            ap.error(f"Missing input {p}")
    report(files, Symbols(args.decomp, args.generated), args.out)

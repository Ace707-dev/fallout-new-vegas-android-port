"""Build a separate, portable Saves folder from Windows and Android snapshots."""
import argparse
import hashlib
import json
import re
import tarfile
import zipfile
from pathlib import Path


def metadata(data):
    if len(data) < 100 or data[:11] != b'FO3SAVEGAME' or data[15:20] != b'0\0\0\0|':
        raise ValueError('Unsupported FNV header')
    def number(i, size=4):
        return int.from_bytes(data[i:i+size], 'little')
    def string(i):
        end = i + 3 + number(i, 2)
        if data[i+2:i+3] != b'|' or data[end:end+1] != b'|':
            raise ValueError('Malformed string')
        return data[i+3:end].decode('cp1252'), end + 1
    player, i = string(100)
    _, i = string(i)
    location, i = string(i + 5)
    duration, i = string(i)
    if i != 15 + number(11):
        raise ValueError('Unexpected header length')
    i += 3 * number(85) * number(90)
    if i + 7 >= len(data) or data[i+6:i+7] != b'|':
        raise ValueError('Missing plugin table')
    end = i + 5 + number(i+1)
    count = data[i+5]
    i += 7
    plugins = []
    for _ in range(count):
        plugin, i = string(i)
        plugins.append(plugin)
    if i != end or end + 16 >= len(data) or not plugins or plugins[0].lower() != 'falloutnv.esm':
        raise ValueError('Unexpected plugin table or truncated file')
    return dict(slot=number(95), player=player, location=location, duration=duration,
                plugins=plugins, sha256=hashlib.sha256(data).hexdigest())


def manual(name):
    return bool(re.fullmatch(r'Save\s+\d+.*\.fos', name, re.I))


def files(source):
    if source.is_dir():
        for f in sorted(source.iterdir()):
            if manual(f.name) and not f.is_symlink() and f.is_file():
                yield f.name, f.read_bytes()
    elif zipfile.is_zipfile(source):
        with zipfile.ZipFile(source) as archive:
            for member in archive.infolist():
                name = Path(member.filename).name
                if not member.is_dir() and manual(name):
                    yield name, archive.read(member)
    else:
        with tarfile.open(source) as archive:
            for member in archive:
                name = Path(member.name).name
                if member.isfile() and manual(name):
                    with archive.extractfile(member) as stream:
                        yield name, stream.read()


def normalize(sources, output):
    for source in sources:
        if source.resolve() == output.resolve() or source.resolve() in output.resolve().parents:
            raise ValueError('Use a separate output folder')
    output.mkdir(parents=True, exist_ok=False)
    saves = output / 'Saves'
    saves.mkdir()
    seen, names, rows = {}, set(), []
    for source in sources:
        for name, data in files(source):
            row = dict(source=source.name, original=name)
            rows.append(row)
            try:
                info = metadata(data)
            except ValueError as exc:
                row['skipped'] = str(exc)
                continue
            row.update(info)
            digest = info['sha256']
            if digest in seen:
                row['duplicate'] = seen[digest]
                continue
            # Preserve the original game-generated time when it differs from play time.
            match = re.fullmatch(r'Save\s+\d+\s+(.+)\.fos', name, re.I)
            label = match[1] if match else '{}  {}  {}'.format(
                info['player'], info['location'], info['duration'].replace('.', ' '))
            label = re.sub(r'[^a-zA-Z0-9 _().-]', '_', label)[:110].strip(' .') or 'Courier'
            stem = f"Save {info['slot']}   {label}"
            target = stem + '.fos'
            if target.lower() in names:
                target = stem + ' ' + digest[:12] + '.fos'
            with (saves / target).open('xb') as out:
                out.write(data)
            if hashlib.sha256((saves / target).read_bytes()).hexdigest() != digest:
                raise IOError(target)
            names.add(target.lower())
            seen[digest] = row['copy'] = target
    (output / 'manifest.json').write_text(json.dumps(rows, indent=2), encoding='utf8')
    return rows


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('sources', type=Path, nargs='+', help='Saves directory or Android tar/zip backup')
    parser.add_argument('--output', required=True, type=Path, help='New staging directory')
    args = parser.parse_args()
    rows = normalize(args.sources, args.output)
    for key in ('copy', 'duplicate', 'skipped'):
        print(key, sum(key in r for r in rows))
    orders = {tuple(p.lower() for p in r['plugins']) for r in rows if 'plugins' in r}
    print('Plugin sets:', len(set(map(frozenset, orders))), 'Load orders:', len(orders))
    if any('skipped' in r for r in rows):
        raise SystemExit(1)

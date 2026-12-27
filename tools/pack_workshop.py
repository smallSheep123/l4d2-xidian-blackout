"""Split the rebuilt campaign VPK into the two Steam Workshop parts.

Reads build/release100/xd_signal.vpk produced by src/rebuild.py and partitions
its entries the same way as the published Workshop items:

  Part 1  maps, scripts, missions, addoninfo, addonimage, menu images
          (materials/maps, materials/vgui) and level-surface materials
          (materials/xdu/lv_*, materials/xdu/cv_*)
  Part 2  models and all remaining materials (plus its own addoninfo/addonimage)

Each part gets its own addoninfo.txt ("[1/2]" / "[2/2]") and is written to
xd_signal_part1.vpk / xd_signal_part2.vpk next to a report.json.

Run from the project root:
    python -X utf8 tools/pack_workshop.py
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))

from srctools.vpk import VPK  # noqa: E402

TITLE = '西电失联'
AUTHOR = 'Xidian 031'
PART1_DESC = '{count} 章地图、导航、任务脚本与界面。需同时启用两个分包，请勿与整包或五包版混用。'
PART2_DESC = '校园模型与场景材质。需同时启用两个分包，请勿与整包或五包版混用。'

ADDONINFO = (
    '"AddonInfo"\r\n'
    '{{\r\n'
    '    "addonSteamAppID"        "550"\r\n'
    '    "addontitle"             "{title} [{part}/2]"\r\n'
    '    "addonversion"           "{version}"\r\n'
    '    "addonauthor"            "{author}"\r\n'
    '    "addonContent_Campaign"  "1"\r\n'
    '    "addonContent_Map"       "1"\r\n'
    '    "addonDescription"       "{desc}"\r\n'
    '}}\r\n'
)


def is_part1(name: str) -> bool:
    """Published partition: Part 1 = playable maps, UI and level surfaces."""
    if name in ('addoninfo.txt', 'addonimage.jpg'):
        return True
    if name.startswith(('maps/', 'scripts/', 'missions/')):
        return True
    if name.startswith(('materials/maps/', 'materials/vgui/')):
        return True
    if name.startswith('materials/xdu/'):
        return name.rsplit('/', 1)[-1].startswith(('lv_', 'cv_'))
    return False


def addoninfo(part: int, version: str, map_count: int) -> bytes:
    desc = PART1_DESC.format(count=map_count) if part == 1 else PART2_DESC
    return ADDONINFO.format(title=TITLE, part=part, version=version, author=AUTHOR, desc=desc).encode('utf8')


def sha_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def write_vpk(path: Path, entries: dict[str, bytes]) -> None:
    """Write a version-1 VPK, sorted by name, deduplicating identical blocks."""
    arc = VPK(str(path), mode='w', version=1)
    raw = bytearray()
    blocks: dict[tuple[int, int], int] = {}
    for name in sorted(entries):
        blob = entries[name]
        f = arc.new_file(name)
        f.offset = len(raw)
        f.arch_len = len(blob)
        f.crc = zlib.crc32(blob)
        key = (len(blob), f.crc)
        off = blocks.get(key)
        if off is not None and raw[off:off + len(blob)] == blob:
            f.offset = off
        else:
            blocks[key] = len(raw)
            raw.extend(blob)
    arc.footer_data = raw
    arc.write_dirfile()


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--source', type=Path, default=ROOT / 'build' / 'release100' / 'xd_signal.vpk')
    ap.add_argument('--out', type=Path, default=ROOT / 'build' / 'workshop')
    ap.add_argument('--version', help='addonversion, defaults to xdu.missions.VERSION')
    opts = ap.parse_args()

    version = opts.version
    if not version:
        from xdu import missions
        version = missions.VERSION

    src = VPK(str(opts.source))
    part1: dict[str, bytes] = {}
    part2: dict[str, bytes] = {}
    for entry in src:
        name = entry.filename
        if name == 'addoninfo.txt':
            continue  # rebuilt per part below
        data = entry.read()
        (part1 if is_part1(name) else part2)[name] = data
    # Use the selected archive, including when --source names an older build.
    map_count = sum(name.startswith('maps/') and name.endswith('.bsp') for name in part1)
    # addonimage.jpg belongs to both parts
    image = part1.get('addonimage.jpg')
    if image is None:
        raise SystemExit('addonimage.jpg missing from source VPK')
    part2['addonimage.jpg'] = image

    opts.out.mkdir(parents=True, exist_ok=True)
    report = {
        'version': version,
        'source': opts.source.name,
        'source_bytes': opts.source.stat().st_size,
        'source_sha256': sha_file(opts.source),
        'parts': [],
    }
    for part, entries, name in (
        (1, part1, 'xd_signal_part1.vpk'),
        (2, part2, 'xd_signal_part2.vpk'),
    ):
        entries['addoninfo.txt'] = addoninfo(part, version, map_count)
        path = opts.out / name
        write_vpk(path, entries)
        check = VPK(str(path))
        if not check.verify_all():
            raise SystemExit(f'{name}: VPK verify_all failed')
        row = {
            'part': part,
            'file': name,
            'bytes': path.stat().st_size,
            'sha256': sha_file(path),
            'entries': len(entries),
            'addoninfo': entries['addoninfo.txt'].decode('utf8'),
        }
        if row['bytes'] >= 400_000_000:
            raise SystemExit(f'{name}: {row["bytes"]} bytes is too large for a Workshop upload')
        report['parts'].append(row)
        print(f'Part {part}: {len(entries)} entries, {row["bytes"]} bytes, sha256 {row["sha256"]}')
    (opts.out / 'report.json').write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n', 'utf8')
    print('Report:', opts.out / 'report.json')


if __name__ == '__main__':
    main()

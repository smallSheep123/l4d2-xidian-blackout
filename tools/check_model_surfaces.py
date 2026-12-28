"""Audit the campaign's placed models, skins and material dependencies offline.

    python -B tools/check_model_surfaces.py --game-root "D:/.../Left 4 Dead 2" --build build/trial94

Reads the compiled campaign BSPs, installed MDL metadata and VMT references.
No extraction, texture payload reads, VPK edits or game process. Explicit BSP
placements only. The engine may change skins or body groups at runtime. A
missing reference on an inactive variant is reported but does not fail the run.
"""
import argparse
from collections import Counter, defaultdict
from functools import lru_cache
from io import BytesIO
from zipfile import ZipFile
from pathlib import Path
import re
import struct
import sys

from srctools import Keyvalues
from srctools.keyvalues import KeyValError
from srctools.vpk import VPK

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'src'))
from xdu import chapters
from xdu.action_check import lump as bsp_lump


STATIC = struct.Struct('<6f3H2Bi6f8BI')   # L4D2 static prop v9
TEXTURES = set("""
    $basetexture $basetexture2 $bumpmap $bumpmap2 $detail $normalmap
    $envmap $envmapmask $selfillummask $phongexponenttexture $phongwarptexture
    $iris $lightwarptexture $refracttexture $dudvmap $blendmodulatetexture
    $phongboosttexture $emissiveblendtexture $emissiveblendbasetexture
    $emissiveblendflowtexture $ambientoccltexture $corneatexture
""".split())


def norm(path):
    return path.strip().lower().replace('\\', '/').strip('/')


def catalogue(game,addon=None):
    """Match this game's SearchPaths order, preserving raw MDL spelling."""
    roots = [game / k for k in ('update', 'left4dead2_dlc3', 'left4dead2_dlc2',
                                 'left4dead2_dlc1', 'left4dead2', 'hl2')]
    packs = [VPK(str(p)) for root in roots if (p := root / 'pak01_dir.vpk').is_file()]
    if not packs:
        raise FileNotFoundError('No installed pak01_dir.vpk under ' + str(game))

    if addon is not None:
        # A stock-only search misses campaign-owned contour models.
        # Resolve them in the actual shipping archive, not in a build cache.
        packs.insert(0,VPK(str(addon)))

    @lru_cache(None)
    def lookup(path):
        if '//' in path or '..' in path.split('/') or ':' in path:
            return None
        for pack in packs:
            if path in pack:
                return pack[path]
        return None
    return lookup


def placements(data):
    """Use actual instance skin fields, rather than the entire BSP dictionary."""
    if data[:8] != b'VBSP\x15\0\0\0':
        raise ValueError('expected a L4D2 BSP v21')

    def lump(i):
        start, size = struct.unpack_from('<II', data, 12 + i*16)
        return data[start:start+size]

    game = lump(35)
    if game:
        n, = struct.unpack_from('<I', game)
        for k in range(n):
            tag, _, version, offset, size = struct.unpack_from('<4sHHII', game, 4 + k*16)
            if tag != b'prps':
                continue
            if version != 9:
                raise ValueError(f'unsupported static prop lump {version}')
            count, = struct.unpack_from('<I', data, offset)
            pos = offset + 4
            names = [norm(data[i:i+128].split(b'\0')[0].decode('ascii'))
                     for i in range(pos, pos+128*count, 128)]
            pos += 128*count
            leaves, = struct.unpack_from('<I', data, pos)
            pos += 4 + 2*leaves
            instances, = struct.unpack_from('<I', data, pos)
            pos += 4
            if pos + instances*STATIC.size != offset + size:
                raise ValueError('unexpected static prop record size')
            for i in range(instances):
                row = STATIC.unpack_from(data, pos + i*STATIC.size)
                yield names[row[6]], row[11], 0, row[:3]

    for block in re.findall(r'\{(.*?)\}', lump(0).decode('utf8'), re.S):
        kv = dict(re.findall(r'"([^"]+)"\s*"([^"]*)"', block))
        model = norm(kv.get('model', ''))
        if model.endswith('.mdl'):
            pos = tuple(map(float, kv.get('origin', '0 0 0').split()))
            yield model, int(kv.get('skin', 0)), int(kv.get('body', 0)), pos


def model_tables(data):
    """Material slots of each body model, and the skin-to-texture remap."""
    def integer(offset):
        return struct.unpack_from('<i', data, offset)[0]

    def string(offset):
        return data[offset:data.index(b'\0', offset)].decode('ascii')

    if data[:4] != b'IDST' or integer(4) not in (44, 48, 49):
        raise ValueError('unsupported studio header')
    count, off, ndirs, paths, cols, rows, idx, parts, start = struct.unpack_from('<9I', data, 204)
    names = [string(i + integer(i)) for i in range(off, off + 64*count, 64)]
    dirs = [string(integer(i)) for i in range(paths, paths + 4*ndirs, 4)]
    skins = [struct.unpack_from(f'<{cols}H', data, idx + r*cols*2) for r in range(rows)]
    bodies = []
    for i in range(start, start + 16*parts, 16):
        _, models, stride, relative = struct.unpack_from('<4I', data, i)
        options = []
        for j in range(models):
            model = i + relative + j*148
            meshes, table = struct.unpack_from('<2I', data, model+72)
            slots = {integer(model + table + k*116) for k in range(meshes)}
            if any(slot < 0 or slot >= cols for slot in slots):
                raise ValueError('mesh slot outside the skin table')
            options.append(slots)
        if not options or not stride:
            raise ValueError('invalid body group')
        bodies.append((stride, options))
    if not (names and skins and bodies) or any(t >= count for row in skins for t in row):
        raise ValueError('invalid or empty material table')
    return names, dirs, skins, bodies


def material_path(path):
    return 'materials/' + norm(path).removeprefix('materials/').removesuffix('.vmt') + '.vmt'


def texture_path(path):
    # Several Valve VMTs include a source extension, e.g. police_cab_ref.tga.
    path = norm(path).removeprefix('materials/')
    return 'materials/' + re.sub(r'\.(vtf|tga|psd|png|bmp|jpg)$', '', path) + '.vtf'


def lod_overrides(data):
    """DX90 optimized-model header and the optional per-LOD material tables."""
    version, = struct.unpack_from('<i', data)
    if version != 7:
        raise ValueError(f'unsupported VTX v{version}')
    levels, offset = struct.unpack_from('<II', data, 20)
    for lod in range(levels):
        header = offset + 8*lod
        count, relative = struct.unpack_from('<II', data, header)
        for i in range(count):
            pos = header + relative + 6*i
            slot, delta = struct.unpack_from('<hi', data, pos)
            start = pos + delta
            yield lod, slot, data[start:data.index(b'\0', start)].decode('ascii')


def material_reader(lookup):
    @lru_cache(None)
    def read(path, ancestors=()):
        if path in ancestors or len(ancestors) > 12:
            raise ValueError('material include loop at ' + path)
        root = Keyvalues.parse(lookup(path).read().decode('utf-8-sig', 'replace'),
                               allow_escapes=False, single_line=True)
        if not len(root):
            raise ValueError('empty VMT')
        refs = {}
        # A patch's own insert/replace values override its included defaults.
        def walk(node):
            for child in node:
                if child.has_children():
                    yield from walk(child)
                else:
                    yield child.name, child.value
        fields = list(walk(root))
        for key, value in fields:
            if key == 'include':
                parent = material_path(value)
                if lookup(parent) is None:
                    refs['include'] = parent
                else:
                    refs.update(read(parent, ancestors + (path,)))
        for key, value in fields:
            if key not in TEXTURES:
                continue
            val = norm(value)
            if val in ('env_cubemap', '0', '1', '') or val.startswith(('_rt_', '[', '$')):
                continue
            refs[key] = texture_path(val)
        return refs
    return read


def check(game, build, addon=None):
    game, build = Path(game), Path(build)
    lookup = catalogue(game, addon)
    read = material_reader(lookup)
    uses = defaultdict(lambda: defaultdict(list))
    failures = []
    counts = Counter()
    if (build / 'trial94').is_dir():
        build = build / 'trial94'
    if (build / 'maps').is_dir():
        build = build / 'maps'
    embedded = {}
    for chapter in chapters.IDS:
        path = build / f'xd_signal{chapter}.bsp'
        try:
            data = path.read_bytes()
            with ZipFile(BytesIO(bsp_lump(data, 40))) as bundle:
                local = {norm(name): bundle.read(name) for name in bundle.namelist()
                         if name.endswith(('.mdl', '.dx90.vtx'))}
            for model, skin, body, pos in placements(data):
                if model in local:
                    for file in (model, model[:-4]+'.dx90.vtx'):
                        if file in embedded and embedded[file] != local[file]:
                            failures.append(f'Conflicting embedded model {file}')
                        embedded[file] = local[file]
                uses[model][skin, body].append((chapter, pos))
                counts['placements'] += 1
            counts['maps'] += 1
        except (OSError, IndexError, struct.error, ValueError) as exc:
            failures.append(f'UNVERIFIED {path}: {exc}')

    materials, textures = set(), set()
    for model, groups in sorted(uses.items()):
        all_spots = [spot for sites in groups.values() for spot in sites]

        def report(status, message, spots=None):
            sites = all_spots if spots is None else spots
            chapters = sorted(set(ch for ch, _ in sites))
            where = ','.join(map(str, chapters))
            sample = ' '.join(f'{ch}@' + ','.join(f'{v:g}' for v in xyz)
                              for ch, xyz in sites[:15])
            line = f'{status} {model} | {message} | chapters {where} x{len(sites)} | {sample}'
            if status == 'INACTIVE':
                counts['inactive'] += 1
                print(line)
            else:
                failures.append(line)

        mdl = BytesIO(embedded[model]) if model in embedded else lookup(model)
        if mdl is None:
            report('MISSING', 'model')
            continue
        try:
            names, dirs, skins, bodies = model_tables(mdl.read())
        except (ValueError, IndexError, OSError, struct.error) as exc:
            report('UNVERIFIED', str(exc))
            continue
        active = defaultdict(list)
        for (skin, body), spots in groups.items():
            if not 0 <= skin < len(skins) or body < 0:
                report('UNVERIFIED', f'skin {skin}, body {body}', spots)
                skin, body = 0, 0
            slots = set()
            for stride, variants in bodies:
                slots.update(variants[(body // stride) % len(variants)])
            for index in {skins[skin][slot] for slot in slots}:
                active[index].extend(spots)
        possible = {row[slot] for row in skins for _, variants in bodies
                    for option in variants for slot in option}
        entries = [(i, name, '') for i, name in enumerate(names)]
        vtx = model[:-4] + '.dx90.vtx'
        stream = BytesIO(embedded[vtx]) if vtx in embedded else lookup(vtx)
        if stream is None:
            report('UNVERIFIED', vtx)
        else:
            try:
                for level, index, name in lod_overrides(stream.read()):
                    if not 0 <= index < len(names):
                        report('UNVERIFIED', f'LOD {level} replacement {index}: {name}')
                    else:
                        entries.append((index, name, f'LOD {level} '))
            except (ValueError, OSError, struct.error) as exc:
                report('UNVERIFIED', f'{vtx}: {exc}')
        for index, name, prefix in entries:
            spots = active.get(index)
            variant = 'used' if spots else 'alternate' if index in possible else 'unbound'
            label = f'{prefix}{variant} index={index}'
            candidates = [material_path(d.rstrip('/\\') + '/' + name) for d in dirs or ['']]
            path = next((p for p in candidates if lookup(re.sub('/+', '/', p)) is not None), None)
            if path is None:
                report('MISSING' if spots else 'INACTIVE',
                       f'{label} VMT ' + ' or '.join(candidates), spots)
                continue
            if '//' in path:
                # A real in-game checkerboard occurred on pallet_stack01.
                # Do not silently normalise corrupt $cdmaterials directories.
                report('RISK' if spots else 'INACTIVE', f'{label} double separator {path}', spots)
                path = re.sub('/+', '/', path)
            materials.add(path)
            try:
                refs = read(path)
            except (ValueError, OSError, KeyValError) as exc:
                report('UNVERIFIED' if spots else 'INACTIVE', f'{path} {exc}', spots)
                continue
            for key, ref in refs.items():
                if ref.endswith('.vtf'):
                    textures.add(ref)
                if lookup(ref) is None:
                    report('MISSING' if spots else 'INACTIVE',
                           f'{label} {path} {key} -> {ref}', spots)

    for row in failures:
        print(row)
    print(f"Maps {counts['maps']}/{len(chapters.IDS)}, placements {counts['placements']}, models {len(uses)}, "
          f"materials {len(materials)}, texture refs {len(textures)}, "
          f"inactive findings {counts['inactive']}, active findings {len(failures)}")
    return failures


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--game-root', type=Path, required=True)
    parser.add_argument('--build', type=Path,
                        default=Path(__file__).resolve().parents[1] / 'build' / 'trial94')
    parser.add_argument('--addon',type=Path)
    args = parser.parse_args()
    raise SystemExit(1 if check(args.game_root, args.build, args.addon) else 0)

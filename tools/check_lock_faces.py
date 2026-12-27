"""Read-only outside-face checks for the breakable lock and moving switches.

Usage: python -B tools/check_lock_faces.py [dist/xd_signal.vpk | BSP | folder]
Checks the actual inline dmodels and oriented planes, not an optional glow
model or a render of the Python source mesh. No installed game is needed.
"""
from argparse import ArgumentParser
from collections import defaultdict
from pathlib import Path
import re
from struct import iter_unpack, unpack_from
import sys

import numpy as np
from srctools.vpk import VPK

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src'))
from xdu.action_check import lump

# Heading points out of the fixed cabinet, along the cap's travel axis.
TARGETS = {1: ('xd_call1', 0), 2: ('xd_call2', 1), 4: ('xd_street_reset', 1),
           5: ('xd_lock', None), 9: ('xd_call2', 0)}


def mesh(data, name):
    entities = re.findall(rb'\{[^{}]*\}', lump(data, 0))
    entity, = (e for e in entities if b'"targetname" "'+name.encode()+b'"' in e)
    idx = int(re.search(rb'"model" "\*(\d+)"', entity)[1])
    *bounds, start, count = unpack_from('<6f16x2i', lump(data, 14), 48*idx)
    vertices = np.frombuffer(lump(data, 3), '<f4').reshape(-1, 3).astype(float)
    edges = np.frombuffer(lump(data, 12), '<u2').reshape(-1, 2)
    refs = np.frombuffer(lump(data, 13), '<i4')
    planes = list(iter_unpack('<4f4x', lump(data, 1)))
    faces = lump(data, 7)
    result = {}
    for i in range(start, start+count):
        plane, first, size = unpack_from('<H2xih', faces, 56*i)
        ring = refs[first:first+size]
        ids = edges[abs(ring), (ring < 0).astype(int)]
        v = vertices[ids]
        normal = np.asarray(planes[plane][:3])
        if not (np.all(v >= bounds[:3]) and np.all(v <= bounds[3:])):
            raise ValueError(name, 'face outside inline hull', i)
        # Source faces are clockwise from outside. A matching oriented
        # plane is necessary, though it might still face the hollow side.
        wound = np.cross(np.roll(v, -1, axis=0), v).sum(0)
        if wound @ normal <= 0:
            raise ValueError(name, 'face and plane disagree', i)
        result[i] = (ids, v, normal)
    return idx, result


def components(faces):
    """Join by actual edges, never by coincident bounding boxes."""
    shared = defaultdict(set)
    links = defaultdict(set)
    for i, (ids, _, _) in faces.items():
        for a, b in zip(ids, np.roll(ids, 1)):
            edge = shared[min(a, b), max(a, b)]
            for j in edge:
                links[i].add(j)
                links[j].add(i)
            edge.add(i)
    pending = set(faces)
    while pending:
        group = {pending.pop()}
        queue = list(group)
        while queue:
            extra = pending.intersection(links[queue.pop()])
            pending.difference_update(extra)
            group.update(extra)
            queue.extend(extra)
        yield {i: faces[i] for i in group}


def bounds(faces):
    v = np.vstack([q for _, q, _ in faces.values()])
    return (v.max(0)+v.min(0))*.5, np.ptp(v, axis=0)


def check_lock(faces):
    bad = []
    parts = []
    for group in components(faces):
        centre, (width, depth, height) = bounds(group)
        if width >= 16 and height > 12 and depth > 6:
            part = 'body'
        elif centre[2] > 5 and width > 12 and height > 9:
            part = 'bow'
        elif centre[1] < -3 and width >= 6 and height > 6:
            part = 'core'
        elif centre[1] < -3 and abs(centre[0]) > 5 and depth > .4:
            part = 'screw'
        else:
            part = 'trim'
        parts.append(part)
        for i, (_, q, n) in group.items():
            mid = q.mean(0)
            radial = mid-centre
            if part == 'bow':
                # The inner bend of the U points towards the hole. Use
                # distance to the tube path, not to the model centre.
                x, _, z = mid
                stem = np.array((x, 0., max(0., z-6)))
                radial = mid-(0., 0., min(z, 6.))-5.8*stem/np.linalg.norm(stem)
            elif part == 'core':
                # The lip folds back into a recess around the key slot.
                # The exposed annulus and the inner wall both face -Y.
                if abs(n[1]) > .01:
                    radial = np.array((0., -1., 0.))
            elif len(group) == 1 and depth == 0:
                radial = np.array((0., -1., 0.))
            if radial @ n <= .001:
                bad.append((part, i))
    for part in ('body', 'bow', 'core', 'screw', 'screw'):
        if part not in parts:
            raise ValueError('missing 3D lock part', part)
        parts.remove(part)
    return bad


def check(data, chapter):
    name, axis = TARGETS[chapter]
    idx, faces = mesh(data, name)
    centre, size = bounds(faces)
    if axis is None:
        bad = check_lock(faces)
    else:
        # Pick a point inside the smaller shaft, past the expansion into
        # the cap. The turned profile must be visible from outside.
        if size[axis] < 5 or min(np.delete(size, axis)) < 9:
            raise ValueError(chapter, name, 'missing raised plunger', size)
        centre[axis] = 1
        bad = [('button', i) for i, (_, q, n) in faces.items()
               if (q.mean(0)-centre) @ n <= .001]
    print(chapter, name, f'*{idx}', 'HU', size.round(2).tolist(), 'faces', len(faces))
    for part in sorted({k for k, _ in bad}):
        ids = sorted(i for k, i in bad if k == part)
        print(' ', part, 'inward', len(ids), 'example face IDs', ids[:4])
    return len(bad)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path, nargs='?', default=ROOT/'dist/xd_signal.vpk')
    path = parser.parse_args().source
    archive = VPK(str(path)) if path.suffix.lower() == '.vpk' else None
    checked = failures = 0
    for chapter in TARGETS:
        name = f'xd_signal{chapter}.bsp'
        if archive is not None:
            data = archive['maps/'+name].read()
        else:
            file = path/name if path.is_dir() else path
            if file.name != name or not file.is_file():
                continue
            data = file.read_bytes()
        checked += 1
        failures += check(data, chapter)
    if not checked:
        parser.error('expected campaign VPK or xd_signal{1,2,4,5,9}.bsp')
    if failures:
        raise SystemExit(f'{failures} inward-facing hardware surfaces')
    print('PASS', checked, 'inline models')


if __name__ == '__main__':
    main()

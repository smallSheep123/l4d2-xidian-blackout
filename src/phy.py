"""Generate L4D2 LUMP_PHYSCOLLIDE for ordinary and rotated Source brushes.

The BSP brush table must use the same order as the flattened input. VPhysics
uses the number in each convex piece to look up its BSP brush.
"""

import math
from struct import pack, pack_into, unpack_from

METRES = 0.0254
HEADER = 48
LEDGE = 16 * (1 + 12)
NODE = 28
SENTINEL = pack('<4i', -1, -1, 0, 0)


def _triangles():
    """Vertex bits 0, 1, 2 select the high X, Y, Z bound respectively."""
    # Start with the three negative faces. Central reflection generates their
    # positive partners, with winding reversed to preserve outward normals.
    negative = [(0, 4, 6), (0, 6, 2), (0, 1, 5),
                (0, 5, 4), (0, 2, 3), (0, 3, 1)]
    tris = negative + [(a ^ 7, c ^ 7, b ^ 7) for a, b, c in reversed(negative)]
    # Opposite half-edges use signed 15-bit offsets in 4-byte words, including
    # the one-word triangle header separating each group of three half-edges.
    slots = {(a, tri[(k + 1) % 3]): 4 * t + k + 1
             for t, tri in enumerate(tris) for k, a in enumerate(tri)}
    for t, tri in enumerate(tris):
        record = [t | ((11 - t) << 12)]
        for k, a in enumerate(tri):
            b = tri[(k + 1) % 3]
            record.extend((a, (slots[b, a] - slots[a, b]) & 0x7fff))
        yield tuple(record)


TRIANGLES = tuple(_triangles())


def _convert(box, dynamic):
    if len(box) != 6 or not all(map(math.isfinite, box)):
        raise ValueError(f'Invalid physics bounds: {box!r}')
    x, y, z, xx, yy, zz = box
    # Source (inches) -> IVP (metres). The Y axis points down in IVP.
    lo, hi = [x, -zz, y], [xx, -z, yy]
    for k in range(3):
        if lo[k] >= hi[k]:
            raise ValueError(f'Empty physics brush: {box!r}')
        if dynamic and hi[k] - lo[k] > 1.5:
            lo[k] += 0.5
            hi[k] -= 0.5
    return tuple(v * METRES for v in lo + hi)


def _tree(boxes, start):
    """Preorder median-split tree. All byte offsets are relative to the node."""
    points = [tuple((b[i] + b[i+3]) / 2 for i in range(3)) for b in boxes]
    nodes = bytearray()
    sequence = 0

    def build(group):
        nonlocal sequence
        columns = list(zip(*(boxes[j] for j in group)))
        lo = [min(col) for col in columns[:3]]
        hi = [max(col) for col in columns[3:]]
        center = [(l + h) / 2 for l, h in zip(lo, hi)]
        half = [(h - l) / 2 for l, h in zip(lo, hi)]
        radius = math.hypot(*half)
        extents = [math.ceil(250 * h / radius) for h in half]
        if len(group) == 1:
            offset = HEADER + LEDGE * group[0] - (start + len(nodes))
            tag = sequence if len(boxes) <= 255 else 0
            nodes.extend(pack('<ii4f4B', 0, offset, *center, radius, *extents, tag))
            sequence += 1
        else:
            middle = len(group) // 2
            # Left subtree has (2 * middle - 1) fixed-size records.
            nodes.extend(pack('<ii4f4B', 2 * NODE * middle, 0,
                              *center, radius, *extents, 0))
            axis = max(range(3), key=half.__getitem__)
            group.sort(key=lambda j: points[j][axis])
            build(group[:middle])
            build(group[middle:])

    build(list(range(len(boxes))))
    return nodes


def _mass_properties(boxes):
    """Uniform density, diagonal inertia per unit mass, conservative radius."""
    sides = [tuple(b[k + 3] - b[k] for k in range(3)) for b in boxes]
    volume = list(map(math.prod, sides))
    total = sum(volume)
    centers = [tuple((b[k] + b[k+3]) / 2 for k in range(3)) for b in boxes]
    center = [sum(c[k] * v for c, v in zip(centers, volume)) / total for k in range(3)]
    inertia = [0.0] * 3
    radius = 0
    for c, dims, v in zip(centers, sides, volume):
        delta = [abs(a - b) for a, b in zip(c, center)]
        moment = [d * d / 12 + r * r for d, r in zip(dims, delta)]
        for k in range(3):
            inertia[k] += (moment[(k+1) % 3] + moment[(k+2) % 3]) * v / total
        radius = max(radius, math.hypot(*(r + d / 2 for d, r in zip(dims, delta))))
    deviation = 250
    if len(boxes) == 1:
        deviation = min(250, math.ceil(250 * math.sqrt(1 - (min(sides[0]) / (2 * radius)) ** 2)))
    return center, inertia, radius, deviation, total


def _solid(boxes, first_brush, world, quads=None):
    table = {}
    vertex_base = HEADER + LEDGE * len(boxes)
    payload = bytearray(HEADER)
    material = (1 << 24) if world else 0
    for i, box in enumerate(boxes):
        indices = []
        quad = quads and quads.get(first_brush+i)
        for n in range(8):
            coord = tuple(box[k + (3 if n & (1 << k) else 0)] for k in range(3))
            if quad:
                # Source +X,+Y rotate in the IVP X,Z plane. Keep the same
                # corner winding and use the conservative bounds only in the BVH.
                x,y = quad[(0,1,3,2)[(n&1) + ((n&4)>>1)]]
                coord = (x*METRES, coord[1], y*METRES)
            indices.append(table.setdefault(coord, len(table)))
        if len(table) > 65536:
            raise ValueError('More than 65536 distinct vertices in one VPHY solid')
        # Shared vertex table. Conceptual ledge length is 21 16-byte words:
        # one header, twelve triangles and eight points.
        payload += pack('<iIIHH', vertex_base - len(payload), first_brush + i, 0x1504, 12, 0)
        for head, a, ab, b, bc, c, ca in TRIANGLES:
            payload += pack('<I6H', head | material, indices[a], ab, indices[b], bc, indices[c], ca)
    for vertex in table:
        payload += pack('<4f', *vertex, 0)
    tree_start = len(payload)
    payload += _tree(boxes, tree_start)
    center, inertia, radius, deviation, volume = _mass_properties(boxes)
    pack_into('<7f4I4s', payload, 0, *center, *inertia, radius,
              len(payload) << 8 | deviation, tree_start, 0, 0, b'IVPS')
    header = pack('<I4sHHi3fi', len(payload) + 28, b'VPHY', 0x100, 0,
                  len(payload), 1, 1, 1, 0)
    return header + payload, volume


def generate(models, quads=None, fluids=()):
    """Return uncompressed lump 29. Input bounds are local to each brush model."""
    lump = bytearray()
    first_brush = 0
    for model, src in enumerate(models):
        boxes = [_convert(b, model != 0) for b in src]
        if not boxes:
            if model == 0:
                raise ValueError('World cannot have an empty physics model')
            continue
        blocks = bytearray()
        script = ''
        # One world block can reference up to 8192 boxes with 16-bit vertices.
        # A brush entity must stay a single collision object.
        batch = 8192 if model == 0 else len(boxes)
        count = 0
        for offset in range(0, len(boxes), batch):
            binary, volume = _solid(boxes[offset:offset + batch], first_brush + offset, model == 0, quads)
            blocks += binary
            if model == 0:
                script += 'staticsolid {\n"index" "%d"\n"contents" "33570819"\n}\n' % count
            else:
                mass = min(50000, max(1, volume * 2000))
                script += ('solid {\n"index" "0"\n"mass" "%.6f"\n"surfaceprop" "default"\n'
                           '"volume" "%.6f"\n}\n' % (mass, volume / METRES ** 3))
                if model in fluids:
                    script=script.replace('"surfaceprop" "default"', '"contents" "32"\n"surfaceprop" "water"')
            count += 1
        if model == 0:
            script += 'materialtable {\n"concrete" "1"\n}\n'
        keys = script.encode('ascii') + b'\0'
        lump += pack('<4i', model, len(blocks), len(keys), count)
        lump += blocks
        lump += keys
        first_brush += len(boxes)
    if not first_brush:
        raise ValueError('Missing world model')
    return bytes(lump + SENTINEL)


def verify(data):
    """Read back headers, tree offsets, convex edges and brush indices."""
    pos = total = model_count = 0
    while data[pos:pos+16] != SENTINEL:
        model, block_size, script_size, count = unpack_from('<4i', data, pos)
        pos += 16
        end = pos + block_size
        for _ in range(count):
            size, tag, version, kind, n = unpack_from('<I4sHHI', data, pos)
            if (tag, version, kind, size) != (b'VPHY', 256, 0, n + 28):
                raise ValueError('Bad VPHY surface header')
            pos += 32
            surface = memoryview(data)[pos:pos+n]
            pos += n
            encoded_size, root = unpack_from('<II', surface, 28)
            if encoded_size >> 8 != n or surface[44:48] != b'IVPS' or (n - root) % NODE:
                raise ValueError('Bad IVPS compact surface')
            visited, leaves = set(), set()
            stack = [root]
            while stack:
                node = stack.pop()
                if node in visited or not root <= node <= n - NODE or (node - root) % NODE:
                    raise ValueError('Bad IVPS tree pointer')
                visited.add(node)
                right, convex = unpack_from('<ii', surface, node)
                if right:
                    stack.extend((node + NODE, node + right))
                    continue
                leaf = node + convex
                if not HEADER <= leaf <= root - LEDGE or leaf in leaves:
                    raise ValueError('Bad convex leaf pointer')
                leaves.add(leaf)
            if len(visited) * NODE != n - root or len(visited) != 2 * len(leaves) - 1:
                raise ValueError('Incomplete IVPS tree')
            vertices = HEADER + LEDGE * len(leaves)
            for leaf in sorted(leaves):
                vo, brush, bits, nt = unpack_from('<iIIH', surface, leaf)
                if (leaf + vo, brush, bits, nt) != (vertices, total, 0x1504, 12):
                    raise ValueError('Bad IVPS ledge header')
                edges = {}
                for t in range(nt):
                    tri = leaf + 16 * (t + 1)
                    hdr, a, ab, b, bc, c, ca = unpack_from('<I6H', surface, tri)
                    if hdr & 0xffffff != t | ((11 - t) << 12):
                        raise ValueError('Bad triangle pair')
                    for k, (x, y, off) in enumerate(((a, b, ab), (b, c, bc), (c, a, ca))):
                        if vertices + (x + 1) * 16 > root:
                            raise ValueError('Vertex outside table')
                        slot = 4 * t + 1 + k
                        delta = off if off < 16384 else off - 32768
                        edges[slot] = (x, y, slot + delta)
                for slot, (a, b, opposite) in edges.items():
                    if edges.get(opposite) != (b, a, slot):
                        raise ValueError('Invalid opposite edge')
                total += 1
        if pos != end or data[pos + script_size - 1] != 0:
            raise ValueError(f'Malformed physics model {model}')
        pos += script_size
        model_count += 1
    if pos + 16 != len(data) or not model_count:
        raise ValueError('Invalid physics lump length')
    return dict(physics_models=model_count, physics_brushes=total, physics_bytes=len(data))

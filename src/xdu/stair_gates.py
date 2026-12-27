"""Close optional upper rooms in campaign cuts, leaving the survey intact."""


def accessible(floor):
    # Both ends of the 707 delivery, the field's fuel platform and outdoor
    # links stay open. Basement stairs are authored separately in underpasses.
    key = floor['_group']
    return (key in ('dc', 'ht', 'north_field', 'de_walk', 'ef_walk')
            or floor.get('outdoor', False)
            or key in ('sport', 'swim') and floor['z'] == 196)


def sign():
    from materials import age, canvas, label
    im, d = canvas('#252923', 512, 192)
    for y in (0, 165):
        for x in range(-64, 512, 64):
            d.polygon([(x, y), (x+32, y), (x+59, y+27), (x+27, y+27)], '#d8ad49')
    d.rectangle((0, 27, 511, 164), '#d4d0b9')
    d.rectangle((5, 32, 506, 159), outline='#713829', width=4)
    d.ellipse((33, 45, 135, 147), '#a22d23')
    d.rectangle((47, 86, 121, 106), '#efe4cb')
    label(d, (311, 92), '楼梯封闭', 300, 72, '#5e261e')
    for x in (18, 493):
        for y in (46, 146):
            d.ellipse((x-4, y-4, x+4, y+4), '#4c4a3d')
    return age(im, 1.4)


def _screen(s, x, y, dx, dy, width, z, returns=0):
    """Steel mesh seated on the first tread, with no projecting ground lip."""
    face = (0 if dx > 0 else 1) if dx else (2 if dy > 0 else 3)
    half = width // 2

    def part(u, v, h, U, V, H, material, sides=None, solid=False):
        a = (x+dx*u-dy*v, y+dy*u+dx*v, z+h)
        b = (x+dx*U-dy*V, y+dy*U+dx*V, z+H)
        o = s.box(*map(min, a, b), *map(max, a, b), material,
                  sides=sides, mode='fit' if sides else 'tile', structural=solid)
        if not solid:
            o.visual_only = o.full = True
        return o.b

    mesh = 'scare_access_wing'
    body = part(6, -half, 0, 11, half, 96, 'iron', {face:mesh, face^1:mesh}, True)
    for v in (-half, half-4):
        part(4, v, 0, 13, v+4, 96, 'wr_zinc')
        if returns:
            # Low open stringers allow a jump around a flat front panel.
            part(13, v, 0, returns, v+4, 96, 'iron',
                 {face^2:mesh, face^3:mesh}, True)
            part(13, v-1, 96, returns, v+5, 99, 'wr_zinc')
    for h in (0, 92):
        part(4, -half+4, h, 13, half-4, h+4, 'wr_zinc')
    part(3, -32, 36, 6, 32, 60, 'iron', {face:'stair_closed'})
    return body


def install(s):
    # Floor dressing adds one more pair at the new complex after route
    # planning. Keep the first pass for supply selection and spawn lanes.
    if not hasattr(s, 'stair_gates'):
        s.stair_gates = {}
    old = s.group, s.tier
    s.group, s.tier = 'stair_gates', 0
    try:
        for f in s.upper:
            if accessible(f) or f.get('from_z'):
                continue
            for stair in f['stairs']:
                if stair in s.stair_gates:
                    continue
                x, y, dx, dy, width, _, run, rise = stair
                # The theatre and clinic have slightly inset stringers.
                width -= {'act':6, 'hospital':2}.get(f['_group'], 0)
                side = 6*run if f['_group'] in ('sport', 'act', 'hall', 'd') else 0
                body = _screen(s, x, y, dx, dy, width, f.get('first_tread', rise), side)
                s.stair_gates[stair] = body
            if f.get('podium_gate') and not hasattr(s, 'stand_gate'):
                # The southern grandstand also opens onto the outside bridge.
                l, b, r, _ = f['bounds']
                s.stand_gate = _screen(s, (l+r)//2, b-49, 0, 1, 178, 160)
    finally:
        s.group, s.tier = old

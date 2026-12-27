"""Aisle views of lecture benches, library stacks and study rooms.

The original seating hulls retain their stepped floors and clear aisles.
Academic stacks reuse cabinet solids for the five working shelf levels.
The additional reading desks, return walls and paired ranges in study_rooms
have explicit solids and must be installed before generating the NAV.
"""
from collections import Counter
import re

from source import HIDE, collision_brush
from . import uv


class _Bay:
    """Local u across the face, v inward, height measured from the base."""

    def __init__(self, s, bounds, side):
        self.s = s
        self.k = side//2
        self.sign = -1 if side % 2 else 1
        self.front = bounds[self.k+(side % 2)*3]
        self.start = bounds[1-self.k]
        self.w = bounds[4-self.k]-self.start
        self.z = bounds[2]
        self.h = bounds[5]-self.z

    def point(self, u, v, z):
        a, b = self.start+u, self.front+self.sign*v
        return (a, b, z+self.z) if self.k else (b, a, z+self.z)

    def face(self, poly, key, outward):
        # Source expects clockwise winding viewed from the exposed surface.
        points = tuple(self.point(*p) for p in poly)
        n = uv.frame(points)[0]
        want = uv.sub(self.point(*outward), self.point(0, 0, 0))
        if uv.dot(n, want) < 0:
            points = points[::-1]
        self.s.facet(points, key)

    def slab(self, u, v, z, U, V, Z, material, *, top=None, omit=()):
        """Small casework with a distinct upper surface, e.g. page edges."""
        for i, normal in enumerate(((-1, 0, 0), (1, 0, 0), (0, -1, 0),
                                    (0, 1, 0), (0, 0, -1), (0, 0, 1))):
            if i in omit:
                continue
            lo, hi = (u, v, z), (U, V, Z)
            axis = i//2
            a, b = (axis+1) % 3, (axis+2) % 3
            q = []
            for f, g in ((0, 0), (1, 0), (1, 1), (0, 1)):
                p = list(lo)
                if i % 2:
                    p[axis] = hi[axis]
                if f:
                    p[a] = hi[a]
                if g:
                    p[b] = hi[b]
                q.append(tuple(p))
            self.face(q, top if i == 5 and top else material, normal)

    def post(self, u, a, b, h):
        # Tapered, folded-steel pedestal. The top is tucked into the
        # underside of the seat or worktop, the other end rests on the deck.
        low = [(u-1.2, a, 0), (u+1.2, a, 0), (u, a+4, 0)]
        high = [(u-1.45, b, h), (u+1.45, b, h), (u, b+5, h)]
        for i, n in enumerate(((0, -1, 0), (1, 1, 0), (-1, 1, 0))):
            j = (i+1) % 3
            self.face((low[i], low[j], high[j], high[i]), 'silver' if i == 1 else 'iron', n)

    def pad(self, u, pitch, fabric):
        # Match the curved shoulder and centre height of the original
        # elevation. Each individual back slopes towards the seat pan at
        # its lower edge. Preserve the gaps at the top of the steel frame.
        tall = fabric == 'ivory'
        shoulder = 37.9 if tall else 32.8
        crown = 39.07 if tall else 35.09
        half = pitch*(.397 if tall else .369)
        bottom = pitch*(.362 if tall else .343)
        crown_width = half*(.77 if tall else .47)
        profile = ((u-bottom, 20.45), (u+bottom, 20.45), (u+half, shoulder),
                   (u+crown_width, crown), (u-crown_width, crown), (u-half, shoulder))
        rear = [(a, 0, z) for a, z in profile]
        front = [(a, 1.85+(crown-z)*.096, z) for a, z in profile]
        cloth = {'blue':'seat', 'green':'sage', 'ivory':'deskwhite', 'red':'red'}[fabric]
        self.face(front, cloth, (0, 1, 0))
        if self.s.chapter==7:
            # The stamped steel backplate tapers into the upholstered
            # shoulders. Keep all six points of the exposed cloth, joining
            # the two folds to each corner of the four-point backing.
            self.face((rear[0],rear[1],front[1],front[0]),'iron',(0,0,-1))
            self.face((rear[3],rear[4],front[4],front[3]),cloth,(0,0,1))
            for a,b,c,side in ((1,2,3,1),(0,5,4,-1)):
                self.face((rear[a],front[a],front[b]),'iron',(side,0,0))
                self.face((rear[a],front[b],rear[c]),'iron',(side,0,0))
                self.face((rear[c],front[b],front[c]),cloth,(0,0,1))
            return
        for i, n in enumerate(((0, 0, -1), (1, 0, 0), (0, 0, 1),
                               (0, 0, 1), (0, 0, 1), (-1, 0, 0))):
            j = (i+1) % 6
            self.face((rear[i], rear[j], front[j], front[i]),
                      cloth if i in (2, 3, 4) else 'iron', n)


def _lecture(s, counts):
    # Restore the edged worktop, then the frame below each upholstered pad.
    # The old UVs on top still align the upholstery with individual places.
    for o in s.boxes:
        if o.group not in s.ch.active or o.owner or collision_brush(o):
            continue
        if o.mats[5] in ('xdu/deskoak', 'xdu/deskwhite') and o.b[5]-o.b[2] == 3:
            o.full = True
        if o.mats[5].startswith('xdu/scare_cush_'):
            o.mats = ['xdu/iron']*4+['xdu/black', o.mats[5]]
            o.b = (*o.b[:2], o.b[5]-3, *o.b[3:])
            o.full = True
        for i, key in enumerate(o.mats[:4]):
            panel = re.fullmatch('xdu/scare_panel_(oak|ivory)([0-9]+)',key)
            if panel:
                # A solid wood skirt sits behind the printed face. Only
                # the upper eleven HU are joined across the row, so knees
                # and sunlight can still pass between the individual legs.
                s.group,s.tier=o.group,o.tier
                front=_Bay(s,o.b,i)
                inset=max(2.6,front.w/int(panel[2])*.15)
                ivory=panel[1]=='ivory'
                front.slab(inset,.08,15.1 if ivory else 18.1,
                           front.w-inset,2.48,27.01,
                           'deskwhite' if ivory else 'deskoak',omit=(5,))
                counts['skirts']+=1
                continue
            m = re.fullmatch('xdu/scare_bank_(ivory|green|blue|red)([0-9]+)', key)
            if not m:
                continue
            bay = _Bay(s, o.b, i)
            fabric, n = m[1], int(m[2])
            width = bay.w/n
            assert 17 <= width <= 26 and bay.h == 40
            s.group, s.tier = o.group, o.tier
            for a in range(n):
                bay.pad((a+.5)*width, width, fabric)
            # Seat and writing surface are independently fixed to the floor.
            # The end pedestals sit inside the end caps, never out in the aisle.
            for u in (3.5, bay.w-3.5):
                bay.post(u, 7, 5, 14)
                bay.post(u, 31, 29, 27)
            if n > 8 or s.chapter != 7 and n > 4:
                bay.post(bay.w/2, 7, 5, 14)
                bay.post(bay.w/2, 31, 29, 27)
            # The back stays bolted to the shared channel above the pan.
            # The dark pan is continuous under the individual cloth pads.
            bay.slab(1, .25, 17, bay.w-1, 2.9, 20.45, 'iron', top='silver', omit=(4,))
            bay.face([(1, 1, 16.55), (bay.w-1, 1, 16.55),
                      (bay.w-1, 19, 16.55), (1, 19, 16.55)], 'black', (0, 0, 1))
            counts['rows'] += 1
            counts['seats'] += n


def _stack(s, o, i, counts):
    """Only the short card drawers use this casework. The open bays have
    a plain recess behind the working fronts made in reading_detail.
    """
    bay = _Bay(s, o.b, i)
    s.group, s.tier = o.group, o.tier
    l, b, z, r, t, h = o.b
    y = b+11 if i == 2 else t-11
    s.skin(l, y-(i == 3), z, r, y+(i == 2), h, 'wc_return', (i,))
    w, h = bay.w, bay.h
    levels = [0, h*.249, h*.452, h*.655, h]
    board, divisions = 1.15, 4
    spans = []
    for a in range(divisions+1):
        u = (w-3)*a/divisions
        omit = (3, 4, 5) + ((0,) if not a else (1,) if a == divisions else ())
        bay.slab(u, 0, 0, u+3, 11, h, 'wood', omit=omit)
        if a:
            spans.append((u-(w-3)/divisions+3, u))
    for a, centre in enumerate(levels):
        low = 0 if not a else h-board if a == 4 else centre-board/2
        for L, R in spans:
            omit = (0, 1, 3) + ((4,) if not a else (5,) if a == 4 else ())
            bay.slab(L, 0, low, R, 11, low+board, 'birch',
                     top='wood', omit=omit)
    counts['folios'] += 1


def _library(s, counts):
    from . import academic_stacks
    if s.chapter == 8:
        academic_stacks.reshelve(s, counts)
    for o in list(s.boxes):
        if o.group not in ('lib', 'xy2') or o.group not in s.ch.active or o.owner:
            continue
        sides = [i for i in (2, 3) if o.mats[i].startswith('xdu/books')]
        if not sides or o.b[4]-o.b[1] < 30:
            continue
        solid = collision_brush(o)
        if not o.mats[sides[0]].endswith('__folio'):
            academic_stacks.replace(s, o, sides, counts)
        else:
            o.mats = list(o.mats)
            o.full = True
            for i in sides:
                o.mats[i] = HIDE
                _stack(s, o, i, counts)
            counts['cases'] += 1
        assert collision_brush(o) == solid


def install(s):
    """After model_seams, before plan_course. Also accepts finished trial cuts."""
    if hasattr(s, 'indoor_depth'):
        return s.indoor_depth
    if s.chapter not in (7, 8, 9, 10):
        return {}
    initial, old = len(s.surfaces), (s.group, s.tier)
    counts = Counter()
    try:
        if s.chapter in (7, 9, 10):
            _lecture(s, counts)
        if s.chapter in (8, 10):
            _library(s, counts)
        from . import study_rooms
        study_rooms.furnish(s, counts)
    finally:
        s.group, s.tier = old
    new = s.surfaces[initial:]
    if hasattr(s, 'geometry'):
        s.geometry.extend((poly, key) for g, t, poly, key in new)
    counts['facets'] = len(new)
    s.indoor_depth = dict(counts)
    return s.indoor_depth

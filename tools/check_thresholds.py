"""Assert both sides of every level change seal when their doors are shut.

The NAV rectangles include the open doorway. Subtract the swept footprint
of the closed checkpoint leaf plus a standing survivor radius, keeping any
walkable portion of each rectangle. Check that no path leaves the room.
check_campaign also checks the opposite (open) case in transition_check.
This is a walking test. It does not simulate boosts or thrown objects.
"""
import argparse
import pickle
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from xdu import chapters, shelter, transition_check as tc
from check_access import ground, closed_walk


def verify(root):
    total = 0
    pairs = {}
    for i in chapters.IDS:
        pref = root / f'xd_signal{i}.bsp'
        s = pickle.loads(pref.with_suffix('.pkl').read_bytes())
        bsp = tc.BSP(pref)
        nav = tc.navigation(pref.with_suffix('.nav'), pref.stat().st_size)
        X, Y = s.campus_origin
        assert len(s.rooms) == (i > 1) + (i < 15)
        for j, r in s.rooms.items():
            x, y = r['center']
            label = i, j
            center = (x+X, y+Y)
            assert center == tuple(round(v*48) for v in chapters.ROOMS[j][:2]), label
            assert pairs.setdefault(j, center) == center, label
            incoming = r['entering']
            assert incoming == (s.ch.outlet == j), label
            pt = r['ports'][int(not incoming)]
            name = 'checkpoint_entrance' if incoming else 'checkpoint_exit'
            door, = [v for v in bsp.entities['prop_door_rotating_checkpoint']
                     if v['targetname'] == name]
            dx, dy = tc.DIRS[pt[2]//90]
            px, py, _ = tc.xyz(door)
            assert abs(px-26.56*dy-pt[0]) < .02 and abs(py+26.56*dx-pt[1]) < .02, label
            starts = ground(nav,x,y,6)
            assert starts, (label, 'no start NAV')
            leaf = shelter._Frame(*pt,0).volume(-2,-33,6,2,33,117)
            inside = closed_walk(nav,leaf,starts,(x,y,6))
            assert inside, (label, 'no inside NAV')
            l,b,R,T = r['inside']
            escapes = [(k,q) for k,q in inside if
                       not (l-12 <= q[0] and b-12 <= q[1] and R+12 >= q[2] and T+12 >= q[3])]
            assert not escapes, (label, 'bypass', escapes[:2])
            approach = r['approach' if incoming else 'departure']
            assert ground(nav,*approach,6), (label, 'no approach')
            assert (approach[0]+X, approach[1]+Y) == chapters.door(j,-1 if incoming else 1), label
            total += 1
    assert set(pairs) == {ch.outlet for ch in chapters.CHAPTERS[:-1]} and total == 2*len(pairs)
    print(len(pairs), 'checkpoint pairs,', total, 'sealed sides and linked approaches')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('maps', type=Path)
    verify(p.parse_args().maps)


"""Read final BSP world vertices at short-range contacts that used to flicker.

Each sample travels a short distance along the exposed normal, stopping at
the first *drawn* axial face, independent of the collision hull. A guard
also checks its material and depth. Geometry behind the surface does not
count. Includes opaque trim in the BSP-local static model pack.
"""
import argparse
import struct
import pickle
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'src'))
from compiled_props import trim
from xdu.sector import site
from shapely import Polygon, intersects_xy


class Patches:
    def __init__(self, path):
        raw = path.read_bytes()
        def lump(i):
            start, n = struct.unpack_from('<2I', raw, 12 + i*16)
            assert 0 < start <= start+n <= len(raw)
            return memoryview(raw)[start:start+n]
        def array(i, typ):
            return np.frombuffer(lump(i), typ)
        start, count = struct.unpack_from('<2i', lump(14), 40)
        faces = array(7, '<u2,u1,u1,<i4,<i2,<i2,V44')[start:start+count]
        assert len(faces) == count and start == 0
        edges = array(12, '<u2').reshape(-1, 2)
        refs = array(13, '<i4')
        vertices = array(3, '<f4').reshape(-1, 3)[edges[np.abs(refs), (refs<0).astype(int)]]
        a, n = faces['f3'], faces['f4']
        assert np.all(a[:-1]+n[:-1] == a[1:])
        end = int(a[-1])+int(n[-1])
        self.lo = np.minimum.reduceat(vertices[:end], a, axis=0)
        self.hi = np.maximum.reduceat(vertices[:end], a, axis=0)
        self.n = array(1, '<f4').reshape(-1, 5)[faces['f0'], :3]
        # quickbsp stores both directions as separate signed plane records.
        # The low bit already selects the outward direction.
        tex = array(6, '<i4').reshape(-1, 18)[faces['f5'], 17]
        texdata = array(2, '<i4').reshape(-1, 8)[tex, 3]
        names = bytes(lump(43))
        self.mat = np.array([names[o:names.index(b'\0', o)].decode().removeprefix('xdu/')
                             for o in array(44, '<i4')], dtype=object)[texdata]
        self.polys = [vertices[i:i+num] for i,num in zip(a,n)]
        patches = []
        for _, name, xyz, normals, first, _ in trim(raw):
            patches.append((np.minimum.reduceat(xyz, first, axis=0),
                            np.maximum.reduceat(xyz, first, axis=0), normals[first],
                            np.full(len(first), name, dtype=object)))
            self.polys.extend(np.split(xyz, first[1:]))
        if patches:
            self.lo, self.hi, self.n, self.mat = map(np.concatenate, zip(
                (self.lo, self.hi, self.n, self.mat), *patches))
        self.patches = self.points = 0
        self.path = path

    def plane(self, normal, coord, box, material, tolerance=.12):
        """Sample 35 interiors away from seams. Box follows the other axes in XYZ order."""
        k = abs(normal)-1
        side = 1 if normal > 0 else -1
        u,v = [i for i in range(3) if i != k]
        l,b,r,t = box
        ids = np.where((self.n[:,k]*side>.9999) & (abs(self.lo[:,k]-coord)<3.2)
                       & (self.hi[:,u]>l) & (self.lo[:,u]<r)
                       & (self.hi[:,v]>b) & (self.lo[:,v]<t))[0]
        # Slanted kerbs and triangular paving can share a bounding box
        # with a deck without covering it. Test the actual face footprint.
        projected = {i:Polygon(self.polys[i][:,[u,v]]) for i in ids}
        for f in (.091,.202,.367,.531,.671,.814,.954):
            for g in (.143,.309,.487,.725,.893):
                x,y = l+f*(r-l), b+g*(t-b)
                seen = [(side*float(self.lo[i,k]), self.mat[i], int(i)) for i in ids
                        if intersects_xy(projected[i],x,y)]
                seen.sort(reverse=True)
                if (not seen or abs(seen[0][0]-side*coord)>tolerance
                        or seen[0][1]!=material
                        or len(seen)>1 and abs(seen[0][0]-seen[1][0])<.05):
                    raise ValueError(self.path.name, normal, coord, (x,y), material, seen)
                self.points += 1
        self.patches += 1


# Retain old floor seams even where the new route moved supplies. Probe
# actual counters as well. The E walk outside the threshold ends at z=4
# and begins at x=-1033; the interior tile sill stands two HU above it.
FLOORS = {
    2: [(3054,2584,4,'stone'),(1152,-2676,5,'tile'),(2758,-4472,5,'tile')],
    3: [(-5137,9062,5,'so_pier'),(-3632,6366,5,'so_pier'),(-5488,5194,0,'grass')],
    8: [(550,2374,5,'tile')],
    9: [(-1043,-1816,6,'tile'),(-1030,-1922,4,'deck'),(-5583,279,206,'carpet')],
    11: [(-5024,-2278,6,'carpet')],
    12:[(-5040,-41,6,'lv_terrazzo')],
    13:[(3024,3895,6,'lv_terrazzo'),(2176,4839,6,'lv_terrazzo')]
}


def run(maps):
    patches = total = 0
    for n,expected in {1:3,4:4,5:3,9:5,11:4,14:4}.items():
        f = Patches(maps/f'xd_signal{n}.bsp')
        check = f.plane
        scene = pickle.loads((maps/f'xd_signal{n}.pkl').read_bytes())
        for k in scene.ch.sectors:
            for x,y,z,t in FLOORS.get(k,()):
                a,b = site(scene,k,x,y)
                check(3,z,(a+3,b+2,a+46,b+44),t)
        # Exercise every outdoor supply station, including both axes of
        # service counters and both finished paving heights.
        bases = [o.b for o in scene.boxes
                 if o.group=='resupply' and o.mats[5]=='xdu/deck' and 4<=o.b[5]<=9]
        if n==14:
            assert any(t['pos']==site(scene,13,2153,2846,251) and 'frying_pan' in t['items']
                       and t['kind']=='interior' for t in scene.stores)
            assert any(t['kind']=='packing' for t in scene.stores)
        if len(bases)!=expected:
            raise ValueError(n,'Expected outdoor stations',expected,bases)
        for x,y,_,X,Y,h in bases:
            a,b = (x+X)//2-24,(y+Y)//2-23
            check(3,h,(a+3,b+2,a+46,b+44),'deck')
        if n==1:
            dx,dy=site(scene,2)
            for y,left,right in [(-4586,2957,3197),(-2695,2582,2798)]:
                check(1,dx+left+1,(dy+y-3,-166,dy+y+9,-59),'iron')
                check(-1,dx+right-1,(dy+y-3,-166,dy+y+9,-59),'iron')
        if n==9:
            # The route now crosses the old barricade site. Verify that
            # neither face of the removed sheet is still being rendered.
            sheet=(f.mat=='cp_sheet') & np.all(f.hi>site(scene,8,3128,-1272,20),axis=1) & np.all(f.lo<site(scene,8,3153,-1256,121),axis=1)
            if sheet.any():raise ValueError('Ghost barricade by the new opening')
        if n==14:
            for z in (154,310,466,622,778,934):
                for x,y in [(2730,-2001),(2730,-690),(4834,-935),(4882,-1522)]:
                    x,y=site(scene,14,x,y)
                    check(3,z,(x+1,y-41,x+27,y+41),'lift_sill')
            # South-facing 707, at the intersection of the two bedroom
            # axes and the shared passage. A half-turn reverses both X
            # and Y normals but leaves the sill and lintel normals intact.
            cx,cy=site(scene,14,3926,-2051)
            check(-1,cx+60,(cy+141,940,cy+153,1044),'silver')
            check(1,cx-61,(cy+141,940,cy+153,1044),'silver')
            for y in (cy-68,cy-132):
                check(3,936,(cx-69,y-23,cx-60,y+23),'wc_sill')
                check(-3,1034,(cx-68,y-23,cx-60,y+23),'wc_metal')
            for x in (cx+32,cx-32):
                check(3,936,(x-3,cy-237,x+3,cy-188),'wc_sill')
                check(-3,1048,(x-3,cy-238,x+3,cy-187),'wc_metal')
            for x in (cx+12,cx-12):
                check(2,cy-270,(x-8,986,x+8,1023),'scare_d7_rain')
            check(3,977,(cx-19,cy-266,cx+19,cy-257),'wc_sill')
        print(n,'patches',f.patches,'samples',f.points)
        patches+=f.patches
        total+=f.points
    print('Compiled world finishes', patches, 'patches', total, 'samples')


if __name__=='__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('maps', type=Path)
    run(ap.parse_args().maps)


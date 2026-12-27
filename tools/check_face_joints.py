"""Geometric regressions for rendered world faces, independent of the NAV.

Checks every exported face for degeneracy, and checks for material/UV
conflicts between opaque world surfaces lying on the same signed plane.
Thin, opposite-sided panels, alpha-tested lettering, chain-link, water and
inline models have different visibility rules. They are not a part of this
measurement. Pairs narrower than 1.45 HU or smaller than 23 HU² are ignored.
"""
from pathlib import Path
import argparse
import struct
import sys

import numpy as np
import shapely as geom

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from xdu import chapters
from xdu.surface_join import opaque, subtract, _cut


def exercise():
    # Cutting a window inside a wall must leave all four returns, including
    # the narrow lower piece. A zero width used to survive as a rendered face.
    a = (-5, -2, 27, 18)
    base = geom.box(*a)
    for x in (-17, -5, -1, 16, 21, 27, 40):
        for y in (-11, -2, 3, 6, 16, 18, 24):
            b = (x, y, x+12, y+9)
            expected = base.difference(geom.box(*b))
            rects = list(subtract(a,b))
            assert all(l<r and t<u for l,t,r,u in rects)
            def poly(r):
                return tuple((u,v,0) for u,v in geom.box(*r).exterior.coords[:-1])
            for parts in ([geom.box(*q) for q in rects],
                          [geom.Polygon(q) for q in _cut(poly(a),poly(b),0,1,1)]):
                assert abs(sum(q.area for q in parts)-expected.area) < .00001
                assert geom.union_all(parts).symmetric_difference(expected).area < .00001


def check(path):
    data = path.read_bytes()
    def lump(i):
        o,n = struct.unpack_from('<2I',data,12+16*i)
        return memoryview(data)[o:o+n]
    def array(i,fmt):
        return np.frombuffer(lump(i), fmt)
    faces = array(7,'<u2,u1,u1,<i4,<i2,<i2,<i2,<i2,8V,<f4,28V')
    assert (faces['f9']>0).all() and np.isfinite(faces['f9']).all(), (path,'zero area')
    assert (faces['f4']>=3).all()
    begin,stop = struct.unpack_from('<2i',lump(14),40)
    assert begin == 0
    world = faces[:stop]
    a,n = world['f3'],world['f4']
    edges = array(12,'<u2').reshape(-1,2)
    sides = array(13,'<i4')[:int(a[-1]+n[-1])]
    xyz = array(3,'<f4').reshape(-1,3)[edges[abs(sides),(sides<0).astype(np.int32)]].astype(float)
    lo = np.minimum.reduceat(xyz,a,axis=0)
    hi = np.maximum.reduceat(xyz,a,axis=0)
    planes = array(1,'<f4').reshape(-1,5)[world['f0']].astype(float)
    normals,d = planes[:,:3],planes[:,3]
    axis = np.argmax(abs(normals),axis=1)
    assert (np.sort(hi-lo,axis=1)[:,1]>0).all(), (path,'collapsed vertices')
    uv = array(6,'<f4').reshape(-1,18)[world['f5'],:8]
    tid = array(6,'<i4').reshape(-1,18)[world['f5'],17]
    strings = bytes(lump(43))
    names = np.array([strings[o:strings.index(b'\0',o)].decode()
                     for o in array(44,'<i4')],dtype=object)[array(2,'<i4').reshape(-1,8)[tid,3]]
    mask = np.array([opaque(k) for k in names]) & (world['f9']>=23)
    issues = []
    for k in range(3):
        u,v = (k+1)%3,(k+2)%3
        ids = np.nonzero(mask & (axis==k))[0]
        bucket = np.unique(np.round(d[ids],3),return_inverse=True)[1]*80000.
        bounds = geom.box(lo[ids,u]+bucket,lo[ids,v],hi[ids,u]+bucket,hi[ids,v])
        i,j = ids[geom.STRtree(bounds).query(bounds)]
        span = np.minimum(hi[i],hi[j])-np.maximum(lo[i],lo[j])
        use = ((i<j) & (span[:,u]>1.45) & (span[:,v]>1.45) &
               (span[:,u]*span[:,v]>23) & (hi[i,2]>-225) &
               (np.linalg.norm(normals[i]-normals[j],axis=1)<.00005))
        for l,r in zip(i[use],j[use]):
            if names[l] == names[r] and np.allclose(uv[l],uv[r],atol=.00001):continue
            p = xyz[a[l]:a[l]+n[l]]
            if np.max(abs(p@normals[r]-d[r]))>.004:continue
            q = xyz[a[r]:a[r]+n[r]]
            A = geom.Polygon(p[:,[u,v]])
            B = geom.Polygon(q[:,[u,v]])
            assert A.is_valid and B.is_valid,(path,l,r,'invalid polygon')
            common = A.intersection(B)
            if common.area<23:continue
            x,y,X,Y = common.bounds
            if min(X-x,Y-y)<1.45:continue
            issues.append((int(l),int(r),names[l],names[r],round(common.area,2),
                           np.round(np.maximum(lo[l],lo[r]),1).tolist()))
    return len(faces),len(world),issues


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('maps',type=Path)
    ap.add_argument('chapters',type=int,nargs='*')
    options = ap.parse_args()
    exercise()
    count = size = failures = 0
    for i in options.chapters or chapters.IDS:
        n,w,issues = check(options.maps/f'xd_signal{i}.bsp')
        print(i,n,'faces,',w,'world,',len(issues),'conflicts',*issues[:4])
        size += n
        count += w
        failures += len(issues)
    print('Faces',size,'world',count,'opaque material/UV conflicts',failures)
    assert not failures


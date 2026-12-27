"""BSP facade surfaces with radial and vaulted cross-sections.
The separate brush cores remain the units of collision, including in Hammer.
"""
from math import sin, cos, tau, pi
def facets(s):
    if hasattr(s,"geometry"):
        yield from s.geometry
        return
    yield from steps(s)
    yield from exteriors(s)

def steps(s):
    # Continuous stair soffits. Only the risers and tops are individually
    # rendered in the BSP. Keep the original stair collision and VMF steps.
    for level in s.upper:
        if 'from_z' not in level:continue
        for x,y,d,dy,w,n,run,rise in level['stairs']:
            if dy or n!=13 or rise not in (12,16):continue
            a,b=y-w//2,y+w//2
            z=level['from_z']-rise
            X,Z=x+d*n*run,z+n*rise
            poly=((x,a,z),(X,a,Z),(X,b,Z),(x,b,z))
            yield poly if d>0 else poly[::-1],'inside'

def exteriors(s):
    # Faces wind clockwise as viewed from outside.
    cx,cy=9480,-2736
    def pt(i,r,z):
        a=tau*i/44
        if r==32 and z==220:
            r=min(1157,938/max(.001,abs(cos(a))),720/max(.001,abs(sin(a))))
        return (round(cx+r*cos(a),4),round(cy+r*sin(a),4),z)
    # Silver fascia, deep shadow line, overhanging rim, radial glass skylight.
    bands=[(32,220,'iron'),(1158,220,'silver'),(1170,240,'gold'),(1284,391,'gold'),
           (1298,410,'iron'),(1310,425,'gold'),(1381,547,'gold'),(1398,558,'silver'),
           (1410,566,'silver'),(1410,592,'iron'),(1380,609,'silver'),
           (1330,628,'roof'),(935,656,'iron'),(912,666,'glazing'),(703,684,'glazing'),(32,686,'glazing')]
    for i in range(44):
        for j,((r,z,mat),(r2,z2,_)) in enumerate(zip(bands,bands[1:])):
            yield (pt(i,r,z),pt(i,r2,z2),pt(i+1,r2,z2),pt(i+1,r,z)),mat
            if j==5 or (j==2 and i%2==0):
                yield (pt(i,r+3,z),pt(i,r2+3,z2),pt(i+0.055,r2+3,z2),pt(i+0.055,r+3,z)),'silver' if j!=13 else 'iron'
    for i in range(44):
        yield ((cx,cy,686),pt(i+1,32,686),pt(i,32,686)),'glazing'
    import links
    yield from links.ramps()
    import innovation
    yield from innovation.facets()
    import quad
    yield from quad.facets()
    yield from quad.banks(s)
    import dining
    yield from dining.facets()
    import trackside
    yield from trackside.facets()
    import landmarks
    yield from landmarks.facets()
    import arena
    yield from arena.facets()
    yield from clerestory()

def clerestory():
    # Curved clerestory over D.
    for x,y,r,d,z,rise,material in [(840,3552,1145,655,819,165,'glazing')]:
        def arc(i,side,h):
            a=pi*i/32
            return (x-round(r*cos(a),4),y+side*d,z+round(h*sin(a),4))
        for i in range(32):
            yield (arc(i,-1,rise),arc(i,1,rise),arc(i+1,1,rise),arc(i+1,-1,rise)),material
            for side in (-1,1):
                points=(arc(i,side,0),arc(i,side,rise),arc(i+1,side,rise),arc(i+1,side,0))
                points=tuple(dict.fromkeys(points))
                yield points if side==-1 else points[::-1],'glazing'


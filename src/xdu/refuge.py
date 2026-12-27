"""Checkpoint approaches: repurposed campus guard/pump/utility buildings.
All native hinges and both 70x112 openings retain their measured clearances.
"""
from source import HIDE,mat
from .fixtures import rod
from .shelter import _Room
from shapely import Polygon,box
from math import sin,cos,pi

def trim_paint(s,frame):
    """Remove obsolete driving markings through a conversion. Stop centre
    and edge stripes before the threshold rather than cutting the street."""
    rect=box(*frame.rect(-377,-222,377,222))
    new=[]
    for g,t,points,m in s.surfaces:
        if g!='roadpaint' or len(points)!=4:
            new.append((g,t,points,m));continue
        p=Polygon(points)
        if not rect.intersects(p):
            new.append((g,t,points,m));continue
        if m not in ('scare_rd_side','scare_rd_center','scare_rd_paving'):continue
        # Fit long graphical strips over their remaining centreline segments.
        # These are affine parallelograms authored along the road tangent.
        from shapely import LineString
        a,b,c,d=points
        if abs(b[0]-a[0])+abs(b[1]-a[1]) < abs(d[0]-a[0])+abs(d[1]-a[1]):
            a,b,c,d=d,a,b,c
        def mid(a,b):return ((a[0]+b[0])/2,(a[1]+b[1])/2)
        line=LineString([mid(a,d),mid(b,c)])
        out=line.difference(rect)
        for piece in getattr(out,'geoms',[out]):
            if piece.length<96:continue
            from shapely import Point
            start,end=sorted(line.project(Point(pt),normalized=True) for pt in (piece.coords[0],piece.coords[-1]))
            def pt(a,b,h):return tuple(j+(k-j)*h for j,k in zip(a,b))
            new.append((g,t,(pt(a,b,start),pt(a,b,end),pt(d,c,end),pt(d,c,start)),m))
    s.surfaces=new


def canopy(f,inside=False):
    # The frame is centred on the wall. In both directions the weather
    # strip sits beyond the native frame and above its full opening arc.
    v=f.variant;s=f.s
    side=1 if inside else -1
    def trim(l,b,z,r,t,h,m,sides=None):
        ll,rr=sorted((side*l,side*r))
        return f.box(ll,b,z,rr,t,h,m,solid=False,sides=sides,fit=bool(sides))
    def pipe(p,q,r,m,n=5):rod(s,f.point(side*p[0],*p[1:]),f.point(side*q[0],*q[1:]),r,m,n)
    front=int(side>0)
    width=(77,110,92,69)[v]
    end=(292,278,301,286)[v]
    roof=('wr_zinc','wc_metal','lv_limestone','wr_oak')[v]
    # Sloping canopy or flat concrete hood, with rain channel, stays,
    # external edge trims and suspended twin lamps.
    if v==2:
        trim(237,-width,145,end,width,152,roof)
        trim(237,-width-2,152,end+2,width+2,154,'wc_sill')
    else:
        trim(237,-width,146,end,width,149,roof)
        for u in range(-width+3,width-2,13 if v==0 else 20):
            trim(239,u-1,149,end,u+1,151,'wc_metal' if v<2 else 'wood')
        trim(end-2,-width-2,142,end+1,width+2,150,'rb_rim')
    for sign in (-1,1):
        y=sign*(width-11)
        trim(237,y-2,125,241,y+2,146,'wc_metal')
        pipe((239,y,126),(end-7,y,145),1.9,'rb_rim',6)
        pipe((240,y,143),(end-5,y,143),1.5,'wc_metal')
    trim(250,-29,141,265,29,145,'rb_housing')
    for x in (253,261):
        trim(x,-26,139,x+2,26,141,'tube')
    for b in (-24,-12,0,12,24):
        trim(252,b,138,264,b+1,139,'wc_metal')
    # Compression seals attached to masonry, well clear of the door
    # horns. Leave room for the worn house mark on the approach side.
    for y in (-41,36):
        trim(237,y,32,242,y+5,118,'rb_rim')
        trim(240,y,7,242,y+5,32,'rb_gasket')
    if inside:return
    # Narrow vent box, rain cap and running pipes. The outer placement
    # leaves the left jamb and lettering untouched, even on wide screens.
    m=('stone','wc_sill','iron','wr_oak')[v]
    if f.index in (5,11):
        # The inset board here replaces the service grille.
        trim(237,-168,32,242,-163,135,m)
    else:
        for y in (-168,-78):trim(237,y,32,242,y+5,135,m)
    if f.index not in (5,11) and v!=3:
        trim(237,-153,57,243,-90,112,'wc_metal')
        trim(243,-147,62,244,-96,107,'iron',{front:'ed_louvre' if v!=2 else 'sh_privacy'})
        trim(242,-156,112,251,-88,116,'rb_rim')
        trim(240,-155,53,248,-88,57,'stone')
        if v in (0,1):
            for k in range(66,108,8):
                trim(244,-147,k,246,-96,k+1,'rb_rim')
        else:
            for y in range(-146,-95,10):
                pipe((247,y,57),(247,y,111),1.2,'iron')
    elif f.index not in (5,11):
        for j,y in enumerate((-152,-119)):
            trim(237,y,57+4*j,247,y+31,105-2*j,'iron')
            trim(247,y+1,59+4*j,249,y+30,103-2*j,'wr_zinc',{front:'sh_breaker' if j==0 else 'rb_rim'})
            pipe((245,y+16,105-2*j),(245,y+16,125),2,'wc_metal')
            pipe((245,y+16,124),(245,-167,124),1.8,'wc_metal')
    pipe((244,-176,14),(244,-176,158),3.0,'wc_metal',8)
    for z in (24,77,122,150):
        trim(237,-180,z,248,-172,z+3,'rb_rim')
    # A scuffed fixed tread across the masonry threshold has the same
    # height as the walkable interior floor. No clip brush or route gate.
    slab=f.box(-292,-78,0,-240,78,6,'stone',sides={5:'rd_granite'})
    slab.pave=True
    drain=f.box(-305,-78,0,-292,78,5,'wc_metal')
    drain.pave=True
    for y in range(-72,74,8):
        trim(293,y,5,304,y+2,6,'rb_gasket')
    f.light(-268,-59,118,(67,63,50),193)


def install(s):
    old=s.group,s.tier
    for spec in s.rooms.values():
        room=_Room(s,spec,spec['entering'],spec['variant'])
        s.group,s.tier=spec['name'],0
        trim_paint(s,room)
        if 'use' in spec:continue
        canopy(room,False)
        canopy(room,True)
    s.group,s.tier=old


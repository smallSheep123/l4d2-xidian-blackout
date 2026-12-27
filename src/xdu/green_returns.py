"""The ends of side streets in the campaign.

Keep security mesh at fields, works and genuine quarantine gates. On lawns,
use a planted stone bank instead of extending each emergency fence through
the trees. Physical edges have the same *inner* line as the street survey.
The change is made before clearance tests and NAV construction.
"""
from math import dist,ceil,sin,cos
from random import Random
from collections import Counter

import shapely as sh
from shapely import box,LineString,Point,Polygon

from .planar import beam,wall
from source import collision_brush


def _ground(o):
    return Polygon(o.quad) if hasattr(o,'quad') else box(o.b[0],o.b[1],o.b[3],o.b[4])


class Landscape:
    def __init__(self,s):
        paved=[]
        obstacles=[]
        for o in s.boxes:
            if o.b[2]>85 or o.b[5]<1 or getattr(o,'base',False) or o.owner:continue
            if getattr(o,'pave',False) and o.b[5]<18:
                paved.append(_ground(o))
            elif o.b[5]>38 and collision_brush(o) and o.group not in ('closures','detour','garden_edge'):
                obstacles.append(_ground(o))
        self.paving=sh.STRtree(paved)
        self.walls=sh.STRtree(obstacles)
        self.trunks=sh.STRtree([Point(p['origin'][:2]) for p in s.props if p['origin'][2]<170
                                  and p['kind'] not in ('understory','litter','papers','glass')])
        self.vehicles=sh.STRtree([_ground(o) for o in s.boxes if o.group=='traffic'
                                   and o.b[2]<72 and o.b[5]>22 and collision_brush(o)])
        self.s=s
        s.planted=Counter()
        sh.prepare(s.cordon_zone)
        self.ref=s.guide

    def run(self,a,b,kind,seed):
        s=self.s
        W=dist(a,b)
        if W<105:return False
        A=LineString([a,b])
        x,y=a
        u,v=(b[0]-x)/W,(b[1]-y)/W
        # Face the street. The outward side can hold soil and low planting.
        mid=A.centroid
        if not s.cordon_zone.contains(Point(mid.x+v*21,mid.y-u*21)):
            a,b=b,a
            u,v=-u,-v
            x,y=a
        def at(d,q=0):return x+u*d-v*q,y+v*d+u*q
        frontage=LineString((at(18,-20),at(W-18,-20)))
        back=LineString((at(18,39),at(W-18,39)))
        def amount(l):
            scope=self.paving.query(l,predicate='intersects')
            return 0 if len(scope)==0 else l.intersection(sh.union_all(self.paving.geometries[scope])).length/(W-36)
        # Keep genuine closures across roads, building passages and open
        # playing surfaces. Never grow vegetation across a paved lane.
        if amount(back)>.35 or amount(frontage)>.43:return False
        if s.chapter==15 and self.ref.distance(A)<950:
            # The last map needs the net at the athletics track.
            return False
        clear=LineString((at(min(W/4,80),20),at(max(.75*W,W-80),20)))
        if len(self.walls.query(clear,predicate='dwithin',distance=24)):return False
        if len(self.trunks.query(A,predicate='dwithin',distance=56)):return False
        if len(self.vehicles.query(back,predicate='dwithin',distance=41)):return False
        rng=Random(seed)
        texture='gv_yew' if s.chapter in (1,2,5,6,8,9,10,12,14,15) else 'gv_box'
        # Two short stone courses with an uneven top. Above this, use
        # several hedge crowns and underplanting. Never a gap under a rail.
        index=rng.randrange(5)
        z0=(25,39,31,29,34)[index]
        top=rng.randrange(90,103)
        clay=s.chapter in (3,4,5,11,13,14)
        heavy=kind in ('gate','solid')
        line=6.5 if heavy else 4.5
        # The dressed face is flush with the previous permitted player space.
        q=16-line
        brink=beam(s,at(0,q),at(W,q),32,0,top,extra=6)
        if brink is None:return False
        brink.bank=True
        # Retain the exact closing line for room and slope audits.
        stone='gv_found' if clay else 'rd_cast'
        def node(d,mid):
            h=top+4+4*cos(.018*d+.0021*x)+3*sin(.013*d+.005*y)
            f=rng.uniform(-3,3) if mid else 0.
            return [(*at(d,-line),-3),(*at(d,-line),z0),(*at(d,q+3),z0),
                    (*at(d,-line+2.4+f),h-16),(*at(d,6+f),h),(*at(d,30),h-3),
                    (*at(d,52),h-33),(*at(d,65),-4)]
        n=max(1,ceil(W/265))
        front=node(0,False)
        for idx in range(n):
            nxt=node((idx+1)*W/n,idx<n-1)
            for i,name in enumerate((stone,'rd_nose',texture,texture,'gv_sun','gv_box','rd_bed')):
                corners=(front[i],front[i+1],nxt[i+1],nxt[i])
                if 2<=i<=6:
                    s.facet(corners[:3],name)
                    s.facet((corners[0],corners[2],corners[3]),name)
                else:s.facet(corners,name)
            for ends,reverse in (([front] if not idx else [],True),([nxt] if idx==n-1 else [],False)):
                for e in ends:
                    for cut in ((0,1,2),(0,2,7),(2,3,4),(2,4,5),(2,5,6),(2,6,7)):
                        f=tuple(e[i] for i in cut)
                        s.facet(f[::-1] if reverse else f,stone if cut[0]==0 else texture)
            front=nxt
        # Sparse exposed branches. Leave a clear view over lower portions
        # of the hedge and allow taller trees on the real beds behind it.
        d=rng.uniform(74,191)
        while d<W-60:
            px,py=at(d,rng.uniform(8,27))
            if not len(self.walls.query(Point(px,py),predicate='dwithin',distance=82)):
                shrub=rng.choice(('shrub_small','tree_base_bushes01','tree_base_bushes02'))
                s.prop('understory','models/props_foliage/'+shrub+'.mdl',
                       round(px),round(py),top-rng.randrange(11,29),rng.randrange(360))
            d+=rng.uniform(196,413)
        s.planted['returns']+=1
        s.planted['hu']+=round(W)
        return True


def paints():
    # Evergreen beds, with drooping stems and small leaves drawn from
    # the centre out. A common wrap for lid, returns and longer runs.
    from PIL import Image,ImageDraw
    import numpy as np
    for j,(key,base) in enumerate([('gv_yew',(53,65,42)),('gv_box',(55,67,49)),
                                  ('gv_sun',(65,77,51)),('gv_found',(96,87,73))]):
        rng=Random(41933+j)
        im=Image.new('RGB',(512,512),base)
        d=ImageDraw.Draw(im)
        def shade(c,u):return tuple(round(min(238,max(5,v+u)))for v in c)
        if j==3:
            for y in range(0,512,32):
                for x in range(-32 if y%64 else 0,512,64):
                    c=shade(base,rng.randrange(-11,13))
                    d.rectangle((x,y,x+63,y+30),c)
                    d.line((x,y,x+63,y),shade(c,17),2)
                    d.line((x+62,y,x+62,y+30),shade(c,-29),2)
                    d.line((x,y+30,x+62,y+30),shade(c,-35))
        else:
            for layer in range(3):
                for _ in range(1340):
                    x,y=rng.randrange(512),rng.randrange(512)
                    steps=[0] if 40<=x<=472 else [0,512 if x<40 else -512]
                    rows=[0] if 58<=y<=454 else [0,512 if y<58 else -512]
                    c=shade(base,rng.uniform(-34,14)+layer*6)
                    theta=rng.uniform(-1.25,1.25)
                    dx,dy=sin(theta)*3,cos(theta)*3
                    for k in range(rng.randrange(4,10)):
                        step=1 if k%2 else -1
                        root=x+dx*k,y+dy*k
                        a=root[0]+dy*step*2+dx,root[1]+dy-dx*step*2
                        col=shade(c,rng.randrange(-10,13))
                        for sx in steps:
                            for sy in rows:
                                x0,y0=root[0]+sx,root[1]+sy
                                tx,ty=a[0]+sx,a[1]+sy
                                d.line((x0,y0,x0+dx,y0+dy),shade(c,-15),1)
                                d.polygon([(x0,y0),(tx-dx,ty-dy),(tx,ty),(x0+dx,y0+dy)],fill=col)
                                d.line((x0,y0,tx,ty),shade(col,9))
        out=np.asarray(im,dtype='float32')
        r=np.random.default_rng(315+j)
        field=r.normal(0,5.2,(512,512))
        for m,n,a in ((12,11,6.4),(41,46,5),(136,61,3.4)):
            small=Image.fromarray(np.pad(r.normal(0,a,(n,m)).astype('float32'),2,'wrap'))
            field+=np.asarray(small.resize((512,512),Image.Resampling.BICUBIC,box=(2,2,m+2,n+2)))
        yield key,Image.fromarray(np.uint8(np.clip(out+field[:,:,None],4,241)))


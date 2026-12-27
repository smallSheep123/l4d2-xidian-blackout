"""Garden footprints, planting, physical railings and tree wells.

The outer path of each bed is computed before dressing. Only geometric
tests are allowed to interrupt a railing. Story gates are a separate layer.
"""
from math import hypot,cos,sin,radians,atan2,degrees,floor,ceil
from random import Random
from dataclasses import dataclass
import numpy as np
from shapely import Polygon,box,LineString,Point
import shapely as geo
from .planar import join,parts,walk,beam,band,wall,floors
from .world import xy,uv,SCALE
from .plan import SITE,RING

def reserve(s,p):
    # Independent 3D features which already have their own ground or stairs.
    p.pit=box(502,481,568,547)
    p.no_fill=[p.pit]
    p.features=[
        # The two independent gate islands and the formal entrance.
        box(940,557,1009,641),box(858,551,940,640),
        # Interleaved strips, terraced steps, flags and low trees.
        box(467,671,602,833),RING.buffer(45,quad_segs=16),
        # The foot of the D/E and EF bridges is kept away from display beds.
        box(459,583,815,646),box(514,628,580,673),
        box(653,621,685,676),box(837,586,864,644),
        # A concentrated cluster of engineering facilities. The circle
        # inside the solar test track remains lawn, not a forest.
        Point(213,451).buffer(44,quad_segs=8),
        box(270,437,331,492),
        # Roofed bike park and the east courtyard.
        box(304,810,330,886),box(326,834,395,885),
        # Wide east approaches under the inclined roof of the arena.
        box(850,294,964,359),box(857,351,966,441),
        # The west courts have their own playing slab and perimeter.
        box(798,239,845,319),
        # Two entry roads with a formal green between them.
        box(510,830,555,1007),
        # Corners held open for the security huts, the station and bus bay.
        box(-13,970,13,1008),box(-11,693,26,712),
        box(115,-6,159,37),box(972,826,1008,856),
        box(781,-170,823,-117),box(612,-245,660,-179),
        # Forecourts that are not lawns.
        box(596,845,612,892),box(699,847,733,893),
        box(610,745,729,817),box(758,727,864,821),
        box(913,295,941,407),box(594,342,745,497),
        box(855,234,961,301),
        # The source road ends on a narrow apron at the edge of these service plots.
        box(2,18,126,181),box(18,548,98,616),
        box(139,581,191,662),box(308,519,461,584),
        box(859,934,963,983),box(900,975,956,1004),
        # Outside the old cinema, open-air pool and heated pool.
        box(3,713,115,777),box(-4,782,113,836),
    ]
    # Door-centre reservations alone missed exterior stairs, including the
    # landings along B and G. Keep the entire first flight and both approaches
    # free of both railings and vegetation before splitting the garden beds.
    for floor_plan in s.upper:
        for x,y,dx,dy,w,steps,run,rise in floor_plan['stairs']:
            if floor_plan['z']-steps*rise>24:continue
            half=w*.5+68
            tail=steps*run+96
            l=min(x-152*dx,x+tail*dx)-abs(dy)*half
            r=max(x-152*dx,x+tail*dx)+abs(dy)*half
            b=min(y-152*dy,y+tail*dy)-abs(dx)*half
            t=max(y-152*dy,y+tail*dy)+abs(dx)*half
            p.features.append(box(l/SCALE,b/SCALE,r/SCALE,t/SCALE))
    # Explicit protection added where a roof spans an unregistered path.
    for points in [[(348,551),(460,551)],[(394,569),(394,585)],
                   [(780,754),(780,764),(769.3,764)],[(789,773),(796.45,773),(796.45,760)],
                   [(534,642.5),(596,642.5)],[(596.5,514),(596.5,674)],
                   [(851,585),(851,549)],[(671,489),(673,470),(674,446)],
                   [(615,432),(641,428.5),(641,442)],[(733.75,428),(705.5,428.5),(705.5,442)]]:
        p.features.append(LineString(points).buffer(2.8,quad_segs=2))
    p.built=join([p.sites,p.aprons,*p.features])
    # VIP paths are not approximated by building-to-building straight chords.
    # These are the actual pavement polygons. Preserve margin at inside bends.
    ext=SITE.buffer(-.8,quad_segs=2)
    used=join([p.clearway,p.built])
    pockets=ext.difference(used.buffer(.42,quad_segs=1,join_style=2,mitre_limit=1.8))
    # Smooth sharp, unusable slivers without erasing alleys or the split roads.
    # Each patch has its own closed perimeter, including any interior ring.
    greens=[]
    for g in parts(pockets):
        if g.area<55:continue
        erode=1.65 if g.area<780 else 2.6
        h=g.buffer(-erode,quad_segs=1).buffer(erode-.32,quad_segs=2).intersection(g)
        for part in parts(h):
            if part.area<53:continue
            q=part.simplify(.68 if part.area<400 else .95)
            # West corner of the shelter on the Kindergarten approach.
            # GEOS can start a closed ring on either side of its chamfer
            # when a remote parcel changes. The built kerb and the posts
            # have a single, surveyed alignment along this particular bed.
            if q.contains(Point(382,78)) and q.contains(Point(442,64)):
                wall_line=[(391.38307051,87.52704285),(391.08,67.58),
                           (453.96406759,67.26),(455.55990643,66.60840363),
                           (456.26855197,63.79105121),(453.98901708,61.465),
                           (374.13279654,62.13279654),(374.05810113,86.00413977)]
                shelter_bed=Polygon(wall_line)
                assert q.hausdorff_distance(shelter_bed)<1.35
                q=shelter_bed
            if q.area<48:continue
            greens.append(q)
    p.parks=sorted(greens,key=lambda a:(round(a.centroid.x,2),round(a.centroid.y,2)))
    p.green=join(greens)
    geo.prepare(p.green)
    return p

def plot(p,path,*,rect=(-18,-254,1022,1022),scale=2,points=(),props=()):
    """North-up working diagram made from the editable geometry."""
    from PIL import Image,ImageDraw,ImageFont
    import math
    u,v,U,V=rect
    W,H=round((U-u)*scale),round((V-v)*scale)
    image=Image.new('RGB',(W,H),'#203041')
    d=ImageDraw.Draw(image)
    clip=box(*rect)
    def pt(x,y):
        return (round((x-u)*scale),round((V-y)*scale))
    def region(g,fill,line=None):
        mask=Image.new('L',image.size,0)
        inside=ImageDraw.Draw(mask)
        polys=sorted(parts(clip.intersection(g)),key=lambda f:-f.area)
        for f in polys:
            q=[pt(*p) for p in f.exterior.coords]
            if len(q)>=3:inside.polygon(q,fill=255)
            for hole in f.interiors:
                ps=[pt(*p) for p in hole.coords]
                if len(ps)>2:inside.polygon(ps,fill=0)
        image.paste(fill,(0,0,W,H),mask)
        if line:
            for f in polys:
                d.line([pt(*p) for p in f.exterior.coords],fill=line,width=1)
    region(SITE,'#989a8b')
    region(p.built,'#9c9a90')
    region(p.green,'#457156','#223f33')
    region(p.water,'#3b7184')
    region(p.foot,'#c7bba5')
    region(p.paving,'#d6c9b7')
    region(p.lanes,'#394455')
    region(p.pathbeds,'#eeddb6')
    region(p.sites,'#815651','#512f36')
    region(p.pit,'#678269')
    if hasattr(p,'belts'):
        for f in p.belts:
            if f.geom.intersects(clip):
                d.line([pt(X,Y) for X,Y in f.geom.coords],fill='#f2be77' if f.style=='mesh' else '#c8d981',width=max(1,round(.18*scale)))
    for pr in props:
        x,y,_=pr['origin']
        if u<=x/48<U and v<=y/48<V:
            c='#455635' if 'bush' in pr['kind'] else '#133e37'
            a,b=pt(x/48,y/48); r=round(1.6*scale)
            d.ellipse((a-r,b-r,a+r,b+r),fill=c)
    for e,_ in p.portals:
        a,b=pt(*uv(e.x,e.y))
        d.ellipse((a-2,b-2,a+2,b+2),fill='#40e1e3')
    f=ImageFont.truetype('consola.ttf',max(11,min(16,round(scale*6))))
    for x in range(math.ceil(u/50)*50,math.ceil(U),50):
        a,_=pt(x,v);d.text((a,6),str(x),font=f,fill='#f8f7d6',anchor='mt',stroke_width=1,stroke_fill='#313c42')
    for y in range(math.ceil(v/50)*50,math.ceil(V),50):
        _,b=pt(u,y);d.text((6,b),str(y),font=f,fill='#f8f7d6',anchor='lm',stroke_width=1,stroke_fill='#313c42')
    for x,y in points:
        a,b=pt(x,y);d.ellipse((a-4,b-4,a+4,b+4),fill='#f72d19')
    image.save(path)


@dataclass(frozen=True)
class Belt:
    geom:LineString
    style:str
    height:int
    closed:bool

def rails(s,p):
    p.belts=[]
    s.group='garden_edge';s.tier=0
    for i,park in enumerate(p.parks):
        # Large woods and backfill sites use the tall wire roll. Smaller beds
        # have a painted upright fence with a low stone base. Both stop a jump.
        big=park.area>465 or park.length>104
        style='mesh' if big else 'green'
        height=124 if big else 94
        material='scare_rd_wire' if big else 'scare_rd_park'
        for ring in [park.exterior,*park.interiors]:
            ln=LineString(ring.coords)
            if ln.length<4:continue
            p.belts.append(Belt(ln,style,height,True))
            segments=[]
            for x,y,X,Y,size,u,v in walk(list(ring.coords)):
                a=(round(x*48,3),round(y*48,3))
                b=(round(X*48,3),round(Y*48,3))
                if size<.017:continue
                col=beam(s,a,b,9,0,height,extra=4)
                if col:col.park=i
                # The UVs lay one panel every 164–214 HU, with posts drawn
                # at the actual meeting edge. The rear uses the same surface.
                wall(s,a,b,0,height+1,material)
                segments.append((a,b))
            # Corner posts for big changes in bearing have their own solids.
            # Small intermediate posts live in the rolled mesh material.
            s.tier=1
            for j,(a,b) in enumerate(segments):
                A,B=segments[j-1]
                if hypot(a[0]-A[0],a[1]-A[1])<122 or hypot(a[0]-b[0],a[1]-b[1])<140:continue
                d=(a[0]-A[0])*(b[0]-a[0])+(a[1]-A[1])*(b[1]-a[1])
                if d>hypot(a[0]-A[0],a[1]-A[1])*hypot(b[0]-a[0],b[1]-a[1])*.86:continue
                x,y=a
                s.box(x-3,y-3,0,x+3,y+3,height+6,'rd_post').visual_only=True
            s.tier=0
    s.group='site'

def tree(s,path,u,v,z,rng,yaw=None,*,kind='tree',solid=False,zone=None):
    x,y=xy(u,v)
    if solid:
        r=14 if 'pine' in path else 11
        s.box(x-r,y-r,z-2,x+r,y+r,z+123,'tools/toolsnodraw',structural=True).trunk=True
    s.prop(kind,'models/props_foliage/'+path+'.mdl',x,y,z,rng.randrange(360) if yaw is None else yaw)
    p=s.props[-1]
    # The material tints are multipliers, not a replacement tree texture.
    # Most species are deliberately muted. Planted crabapple trees mix
    # with the taller, darker trees, instead of appearing as pink spheres.
    factor=rng.randrange(0,13)
    if 'dry' in path:
        p['tint']=(216+factor,204+factor,189+factor)
    elif 'pine' in path:
        p['tint']=(180+factor,203+factor,208+factor)
    else:
        p['tint']=(199+factor,193+factor,169+factor)
    if zone is not None:p['_garden']=zone

def row(s,a,b,spacing=7.7,z=0,species='tree_city01',*,jitter=.25,solid=False,step=1,seed=771):
    x,y=a;X,Y=b
    rng=Random(seed+round(x*13+y*179+X*7+Y))
    n=max(1,round(hypot(X-x,Y-y)/spacing))
    for i in range(0,n+1,step):
        u=x+(X-x)*i/n+rng.uniform(-jitter,jitter)
        v=y+(Y-y)*i/n+rng.uniform(-jitter,jitter)
        tree(s,species if isinstance(species,str) else rng.choice(species),u,v,z,rng,
             kind='tree',solid=solid)

def forest(s,p):
    # A small number of clumps deep in each block provide a high canopy.
    # Independently sited trunks, street trees and shrubs do the close work.
    # Their footprint excludes every door, threshold and unroofed path.
    s.group='grove';s.tier=0
    p.clumps=[]
    occupied=set()
    for i,patch in enumerate(p.parks):
        rx,ry,RX,RY=patch.bounds
        rng=Random(round(7809+rx*10013+ry*41))
        cx,cy=patch.centroid.coords[0]
        urban=(cx<450 and cy>800) or (cx>565 and cy>850)
        garden=patch.area<280
        southwest=cy<206
        main='tree_city01' if urban else rng.choice(('tree_deciduous_01a','trees_small01','tree_pine04_efficient','tree_city01'))
        species=[main,main,main,'tree_deciduous_01a','trees_dryleaves01','tree_dry02','trees_small01','tree_city01']
        if not (urban or garden):species+=['tree_pine04_efficient','tree_pine04_tall','tree_poplar_01']
        if garden:species=['trees_small01','tree_apple01','tree_deciduous_01a','tree_city01']
        clumps=[]
        if patch.area>1290 and min(RX-rx,RY-ry)>22:
            safe=patch.buffer(-13.2,quad_segs=1)
            if not safe.is_empty:
                for x in np.arange(rx+13,RX-10,20):
                    for y in np.arange(ry+13,RY-10,21):
                        u=x+rng.uniform(-4.5,4.5);v=y+rng.uniform(-4.5,4.5)
                        if not geo.contains_xy(safe,u,v):continue
                        # Avoid visually repeated constellations of branches.
                        spec=rng.choice(['trees_cluster01','trees_cluster02','tree_pine04_tallcluster','tree_pine04_tencluster'])
                        tree(s,spec,u,v,0,rng,kind='woodline',zone=i)
                        clumps.append(Point(u,v).buffer(6.5,quad_segs=2))
                        p.clumps.append((u,v))
        field=patch.buffer(-1.55,quad_segs=1)
        if clumps:field=field.difference(join(clumps))
        geo.prepare(field)
        spacing=7.55 if southwest else 6.4 if not garden else 6.7
        fill=0
        for j,x in enumerate(np.arange(rx+2.6,RX,spacing*.89)):
            for y in np.arange(ry+1.3+spacing*.5*(j%2),RY,spacing):
                u=x+rng.uniform(-1.6,1.6);v=y+rng.uniform(-1.55,1.55)
                if not geo.contains_xy(field,u,v) or rng.random()<.11:continue
                spec=rng.choice(species)
                if patch.area>4500 and rng.random()<.089 and patch.contains(Point(u,v).buffer(6)):spec='tree_pine_large'
                s.tier=0 if fill%3==0 else 1
                tree(s,spec,u,v,0,rng,zone=i)
                if rng.random()<.27:
                    s.tier=1
                    tree(s,rng.choice(('tree_base_bushes01','tree_base_bushes02','shrub_small')),
                         u+.13,v-.1,0,rng,kind='understory',zone=i)
                s.tier=0
                fill+=1
        if not fill and not clumps and not field.is_empty:
            q=field.representative_point()
            tree(s,rng.choice(species),q.x,q.y,0,rng,zone=i)
        # Broken leaf line behind the fence. Avoid the ruler-straight hedges
        # of a sports ground in the woodland portions of campus.
        for ring in parts(patch.buffer(-1.35,quad_segs=1)):
            if ring.length<13:continue
            line=ring.exterior
            s.tier=1
            for d in np.arange(rng.uniform(0,13),line.length,15.6):
                A=line.interpolate(d)
                B=line.interpolate(min(d+.2,line.length))
                yaw=degrees(atan2(B.y-A.y,B.x-A.x))
                if rng.random()>.61:continue
                spec=rng.choice(('tree_base_bushes01','hedge_128','shrub_small','hedge_256','tree_base_bushes02'))
                tree(s,spec,A.x,A.y,0,rng,yaw,kind='understory',zone=i)
            s.tier=0
    s.group='site'


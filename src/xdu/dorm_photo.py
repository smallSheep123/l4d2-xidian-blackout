"""Seventh floor Haitang 18. Match the door-to-balcony photograph.

Rotate the furnished beds onto the two aisles. The upper room in the sketch is
entered through its long wall. The player faces the mascot on the opposite
wall. Looking towards the north balcony places that pair of beds on the left.
Local coordinates refer to the HT core and seventh-floor finish.
"""

ORIGINAL=(-794,343)
MID=-226
HALF=272
CENTRES=(MID-HALF,MID+HALF)   # Mascot room, second room
FLOOR=934
NORTH=1289
DOOR=1128
WALL=100
# The optional mail bonus rests on the small third case beside the gift.
# Local x,y,z offsets from the task origin, on a parcel across the two cases.
TOY=(-78,0,31)
DOSE=(-83,-20.4,27.04)


def turn(s,r):
    """Rotate the actual stations. Include rungs, loft frame, folded bedding,
    independently drawn curtain faces, model angles and collision hulls.
    Reproject legacy side UVs into the new wall-facing orientation.
    """
    X,Y,Z=r.base
    # Distinct from rearranging the first four unoccupied floors.
    def bay(x,y):
        for c in ORIGINAL:
            for side in (-1,1):
                l=c+132*side
                if abs(x-l)>41:continue
                for row in (-1,1):
                    v=1140+127*row
                    if abs(y-v)>36:continue
                    return c,side,row
    def at(x,y,z,p):
        c,k,t=p
        d=-k*t
        # Old inner wall normal is +/- Y, new inner wall faces the aisle.
        return (CENTRES[ORIGINAL.index(c)]+79*k-d*(y-1140-127*t),DOOR+82*t+d*(x-c-132*k),z)
    def world(q,p):
        x,y,z=q
        return r.world(at(x-X,y-Y,z-Z,p))

    def bound(x,y,z):
        return -1129<=x<679 and 987.9<=y<1396 and -.01<=z<141
    def keepouter(o):
        if o.group!='ht' or o.owner:return True
        l,b,z,u,v,h=(a-d for a,d in zip(o.b,r.base*2))
        if b==835 and z==-14 and h==0 and l==-1132:
            o.mats=list(o.mats)
            o.mats[5]='xdu/d7_stone'
            r.stats['floor']+=1
        # The original outer parapet, top rail and its uprights belong
        # to the common elevation. No original cubicle or jamb survives.
        if b>=1382 and (h==43 or (43<=z and h<=55)):return True
        if l<-1129 or u>681 or b<988 or z<0 or h>144 or b>=1396:return True
        return False
    old=list(s.boxes)
    counts={}
    saved=set()
    for o in old:
        if keepouter(o):
            saved.add(id(o))
            continue
        if hasattr(o,'quad'):continue
        l,b,z,u,v,h=(a-d for a,d in zip(o.b,r.base*2))
        if z<0 or h>128:continue
        p=bay((l+u)*.5,(b+v)*.5)
        if p is None:continue
        c,k,t=p
        if l<c+132*k-40 or u>c+132*k+40 or b<1140+127*t-24 or v>1140+127*t+24:continue
        saved.add(id(o))
        a,d,_=at(l,b,z,p)
        A,D,_=at(u,v,z,p)
        o.b=r.world((min(a,A),min(d,D),z,max(a,A),max(d,D),h))
        # For a positive quarter-turn the old -X appears on -Y, +Y on -X.
        indices=(3,2,0,1,4,5) if -k*t==1 else (2,3,1,0,4,5)
        o.mats=[o.mats[i] for i in indices]
        if getattr(o,'living_bed',False):
            counts[p]=counts.get(p,0)+1
            o.structural=True
        if 'xdu/lv_wardrobe' in o.mats:
            o.mats=['xdu/d7_oak' if mat=='xdu/wood' else mat for mat in o.mats]
    assert len(counts)==8 and set(counts.values())=={1},counts
    r.stats['lofts']=len(counts)
    s.boxes[:]=[o for o in old if id(o) in saved]
    facets=[]
    for grp,tier,q,m in s.surfaces:
        x,y,z=q[0]
        if grp=='ht' and bound(x-X,y-Y,z-Z):
            p=bay(x-X,y-Y)
            if p and all(bay(u-X,v-Y)==p for u,v,w in q):
                q=tuple(world(point,p) for point in q)
            else:continue
        facets.append((grp,tier,q,m))
    s.surfaces[:]=facets
    props=[]
    for prop in s.props:
        x,y,h=prop['origin']
        if prop.get('_group')=='ht' and bound(x-X,y-Y,h-Z):
            p=bay(x-X,y-Y)
            if not p or h>=1026:continue
            c,k,t=p
            prop['origin'][:]=world((x,y,h),p)
            prop['yaw']=(prop['yaw']-k*t*90)%360
            r.stats['desk_props']+=1
        props.append(prop)
    s.props[:]=props
    s.pools[:]=[p for p in s.pools if not bound(p[0]-X,p[1]-Y,p[2]-Z)]


class Joinery:
    def __init__(self,r):
        self.r=r
        self.s=r.s
        self.X,self.Y,self.Z=r.base

    def piece(self,b,m,sides=None,solid=False,fit=False):
        q=self.s.box(*self.r.world(b),m,structural=solid,sides=sides,mode='fit' if fit else 'tile')
        q.full=True
        q.visual_only=not solid
        q.scale_lip=False
        return q

    def prop(self,name,path,x,y,z,angle=0):
        self.s.prop(name,'models/props'+path+'.mdl',*self.r.world((x,y,z)),angle)

    def sheet(self,points,mat,normal):
        self.r.plate(tuple(points),mat,normal)

    def glow(self,x,y,z,col,radius):
        self.s.pools.append((*self.r.world((x,y,z)),col,radius))

    def frame(self,c,j):
        """Enter in the MIDDLE of the long wall. No door on either end.
        The axis through this opening points at the gap in the opposite pair
        of lofts. A quarter turn inside the room reveals the balcony.
        """
        box=self.piece
        k=1 if j==0 else -1
        def section(l,b,z,u,t,h,m='wc_lime934',side=None):
            a,A=sorted((c+l*k,c+u*k))
            return box((a,b,z,A,t,h),m,sides=side,solid=True)
        section(-112,988,0,-100,1382,140)
        section(100,988,0,112,1090,140)
        section(100,1166,0,112,1382,140)
        section(100,1090,109,112,1166,114,'d7_oak')
        section(102,1090,114,107,1166,122,'glazing')
        section(100,1090,122,112,1166,140,'wc_flat')
        for y in (1088,1164):
            section(98,y,0,114,y+4,110,'d7_oak')
            section(97,y-2,0,100,y+6,7,'wc_return')
        section(111,1086,108,115,1170,113,'wc_metal')
        # A real recessed brass strike, kick strip and porcelain rocker.
        section(100,1162,41,111,1164,48,'silver')
        section(113,1073,48,115,1081,58,'wc_sill')
        section(115,1075,50,116,1079,56,'d7_oak')
        section(-100,1289,116,100,1301,140,'wc_flat')
        for side in (-1,1):
            a,A=sorted((c+77*side,c+100*side))
            box((a,1289,0,A,1301,116),'lv_clay',solid=True)
            def slab(u,y,z,U,V,h,m,solid=False):
                a,A=sorted((c+side*u,c+side*U))
                return box((a,y,z,A,V,h),m,solid=solid)
            slab(36,1289,0,77,1301,39,'lv_clay',True)
            slab(36,1286,39,77,1302,42,'wc_sill',True)
            slab(34,1286,0,37,1301,116,'wc_metal',True)
            slab(37,1293,42,77,1296,116,'glazing',True)
            slab(37,1289,96,77,1301,99,'wc_metal')
            slab(31,1287,43,34,1290,54,'silver')
            slab(96,1000,0,100,1087,8,'wc_return')
            slab(96,1169,0,100,1289,8,'wc_return')
            # Low drawer returns at the balcony side, clear of its door.
            a,A=sorted((c+side*59,c+side*98))
            box((a,1254,0,A,1285,30),'d7_oak',{2:'lv_drawers'},True,True)
            box((a-1,1253,30,A+1,1286,32),'wc_sill',solid=True)
        self.prop('box','_junk/cardboard_box07',c-77*k,1270,36.04,90)
        self.prop('books','_interiors/books02',c+77*k,1268,32,88)
        box((c-34,1288,97,c+34,1300,100),'wc_metal',solid=True)
        box((c-34,1293,100,c+34,1296,116),'glazing',solid=True)
        box((c-35,1287,0,c+35,1302,2),'silver')
        self.r.stats['bedroom_doors']+=1
        self.r.stats['cabinets']+=2

    def finish(self,c,j):
        """Coated end boards, wardrobe returns, hanging clothes and bags."""
        from .fixtures import rod
        def tube(p,q,rad=.52,n=4,m='silver'):
            rod(self.s,self.r.world(p),self.r.world(q),rad,m,n)
        box=self.piece
        for k in (-1,1):
            def part(l,b,z,u,t,h,m,sides=None,solid=False,fit=False):
                a,A=sorted((c+k*l,c+k*u))
                return box((a,b,z,A,t,h),m,sides,solid,fit)
            # One full-height return between beds. At the foot end the
            # cabinets stop before the light switches. At the head, above
            # the window chest, each bed ends in a narrow protective panel.
            part(59,1004,0,99,1006,91,'d7_oak',{2:'d7_end'},True,True)
            part(59,1086,0,99,1090,95,'d7_oak',{3:'d7_end'},True,True)
            part(59,1166,0,99,1170,95,'d7_oak',{2:'d7_end'},True,True)
            part(59,1250,0,99,1252,86,'d7_oak')
            for row,y in enumerate((1006,1170)):
                # The vented enamel apron belongs to the bed frame.
                part(57,y,65,60,y+80,76,'wc_sill',{0 if k==1 else 1:'d7_vent'},fit=True)
                if row==0:
                    tube((c+k*43,y,64),(c+k*43,y+77,64),1.1,6)
                    for a in (y+1,y+76):
                        part(42,a-1,63,61,a+1,66,'wc_metal')
                if row==1 and not j:
                    # A fine steel rail to the upper walkway curtain.
                    tube((c+k*58,y-1,122),(c+k*58,y+80,122),.85,5)
            if j==1 and k>0:continue
            # Hangers reach in toward the aisle. Five-bend shoulders and
            # the hook are separate steel wire, not drawings on a cabinet.
            for m,y in enumerate((1014,1020,1026) if k>0 else (1019,1075)):
                if j and m:continue
                points=[(0,-2,62),(0,-1.6,65),(0,0,66),(0,1.7,65),
                        (0,1.3,62),(0,0,61),(0,0,59),
                        (-11,-.6,55),(-9,-.6,54),(10,.6,54),(11,.6,55),(0,0,59)]
                q=[(c+k*(43+a),y+b,h) for a,b,h in points]
                for a,b in zip(q,q[1:]):tube(a,b,.34,3,'iron' if m==1 else 'silver')
                self.r.stats['hangers']+=1
        # The silhouette changes with distance to the open door.
        self.garment(c+40,1020,1,'d7_stripe') if j==0 else self.garment(c-40,1019,-1,'d7_shirt')
        if not j:
            # Left and right of the aisle stay clear. Shoes miss the
            # threshold and the balcony door, even when two players pass.
            self.prop('box','_junk/cardboard_box07',c+43,1066,4.04,8)
            self.prop('shoe','_junk/shoe001a',c-25,1270,2.04,123)
            self.prop('shoe','_junk/shoe001a',c-19,1259,2.04,77)
            self.prop('can','_junk/garbage_sodacan01a',c+44,1081,3.1,111)
        else:
            self.prop('shoe','_junk/shoe001a',c-38,1033,2.04,37)
        from .suitcases import furnish
        furnish(self,c,j,tube)
        # Continuous ceiling lamp over the aisle, round smoke sensor,
        # a projecting curtain track and a wash of cold north light.
        box((c-10,1141,135,c+10,1219,140),'wc_metal')
        box((c-8,1142,134,c+8,1218,135),'wc_sill',{4:'tube' if not j else 'wc_sill'})
        from math import pi,sin,cos
        def roundel(y,r,h):
            return [(c+cos(i*pi/6)*r,y+sin(i*pi/6)*r,h) for i in range(12)]
        a,b=roundel(1106,8,140),roundel(1106,6.5,135)
        self.sheet(b,'wc_sill',(0,0,-1))
        for m in range(12):
            self.sheet((a[m-1],a[m],b[m],b[m-1]),'d7_oak',(0,0,-1))
        box((c-56,1283,124,c+56,1286,127),'wc_metal')
        box((c-56,1283,125,c-54,1286,140),'wc_metal')
        box((c+54,1283,125,c+56,1286,140),'wc_metal')
        for k in (-1,1):
            # A gathered curtain at each end, with the centre open so
            # players can see the full-height balcony doorway from the hall.
            for i in range(6):
                def pt(m,h):
                    return c+k*(38+2.8*m),1283+(1.4 if m%2 else -1.4),h
                hem=(49 if k<0 else 54)+i%3
                q=[pt(i,124),pt(i+1,124),pt(i+1,hem),pt(i,hem)]
                self.sheet(q,'nr_curtain',(0,-1,0))
                self.sheet([(x,y+1,h)for x,y,h in q],'nr_curtain',(0,1,0))
        self.glow(c,1178,123,(84,87,78) if j==0 else (32,51,56),207)
        self.glow(c,1324,82,(55,79,100),189)
        self.glow(c,1012,98,(54,42,29),172)

    def garment(self,x,y,k,key):
        # Folded cloth wraps both shoulders with an uneven hem and two
        # sleeve returns. Separate front, back and side faces avoid a plane.
        outline=((-4,59),(-12,56),(-16,49),(-12,47),(-9,50),(-10,31),
                 (-2,30),(9,31),(9,50),(12,46),(16,48),(12,56),(4,59),(0,57))
        # Sew the outline from front to back. The central panel is convex.
        def p(i,b):
            u,h=outline[i%len(outline)]
            return (x+k*u,y+b*2+u*.048,h)
        for f in (-1,1):
            for indices in ((1,4,8,11),(0,1,13),(1,11,13),(13,12,11),(1,2,3,4),(4,5,6,7,8),(8,9,10,11)):
                # Give each planar piece a coherent depth and slope.
                q=[p(i,f) for i in indices]
                self.sheet(q,key,(0,f,0))
        for i in range(len(outline)):
            a,b=outline[i]
            u,h=outline[(i+1)%len(outline)]
            q=[p(i,-1),p(i+1,-1),p(i+1,1),p(i,1)]
            self.sheet(q,key,(k*(h-b),0,a-u))
        self.r.stats['clothes']+=1


def refit(r):
    w=Joinery(r)
    turn(r.s,r)
    for j,c in enumerate(CENTRES):
        w.frame(c,j)
        w.finish(c,j)
    from . import wet707
    wet707.build(w)

def paints():
    import numpy as np
    from PIL import Image,ImageDraw
    rng=np.random.default_rng(18707)
    def fibre(col,n=256,amount=1.):
        # Streaks of wear follow the laminate, not the walls of the building.
        v=np.asarray(Image.fromarray(rng.normal(size=(24,n)).astype('f')).resize((n,n),3))
        a=amount*(3*v+rng.normal(size=v.shape)*2.2)
        return Image.fromarray(np.uint8(np.clip(a[:,:,None]+np.array(col),0,255)))
    from .suitcases import cloth
    yield from cloth(fibre)
    from .wet707 import finishes
    yield from finishes()
    white=(164,164,155)
    pale=fibre(white)
    d=ImageDraw.Draw(pale)
    for _ in range(22):
        x,y=rng.integers(0,256,size=2)
        d.line((x,y,x+1,y+rng.integers(0,16)),fill=(166,164,149))
    yield 'd7_oak',pale
    im=pale.resize((128,512));d=ImageDraw.Draw(im)
    d.rectangle((3,2,124,510),outline=(72,70,60),width=2)
    for (a,b) in ((27,201),(27,302)):
        d.ellipse((a-5,b-5,a+5,b+5),fill=(46,47,41))
    d.line((30,201,30,302),fill=(67,63,59),width=9)
    d.line((27,201,27,302),fill=(138,139,130),width=8)
    d.line((24,201,24,302),fill=(201,199,186),width=2)
    yield 'd7_handle',im
    im=pale.resize((256,512));d=ImageDraw.Draw(im)
    d.line((0,311,256,311),(106,102,86),2)
    d.line((0,313,256,313),(196,194,177),2)
    d.line((202,0,202,307),(127,121,109),2)
    yield 'd7_end',im
    im=fibre((169,168,156),512).crop((0,0,512,64));d=ImageDraw.Draw(im)
    d.line((1,61,510,61),(97,99,90),3)
    d.line((1,2,510,2),(213,209,195),2)
    for x in range(37,488,37):
        d.rounded_rectangle((x-6,13,x+6,50),5,(208,203,189))
        d.rounded_rectangle((x-6,12,x+6,48),5,(99,101,94))
        d.rounded_rectangle((x-4,12,x+5,46),4,(44,45,43))
    yield 'd7_vent',im
    for key,col in (('d7_stripe',(42,49,54)),('d7_shirt',(131,120,110))):
        im=fibre(col,256,2)
        if key=='d7_stripe':
            d=ImageDraw.Draw(im)
            for y in range(3,256,16):
                d.line((0,y,255,y),(115,123,117),2)
                d.line((0,y+4,255,y+4),(68,73,71),1)
        yield key,im
    # 10 x 10 joints in a single 256 HU repeat, approximately 650 mm.
    n=1024
    y,x=np.mgrid[:n,:n]
    p=(x*10//n)+(y*10//n)*10
    grad=np.asarray(Image.fromarray(rng.normal(size=(21,21)).astype('f')).resize((n,n),3))
    base=grad*3.7+rng.normal(size=p.shape)*4.9+rng.normal(size=100)[p]*3.3
    for q in (x,y):
        st=q*10%n
        base[st<17]-=48
        base[(st>=17)&(st<28)]+=13
    yield 'd7_stone',Image.fromarray(np.uint8(np.clip(base[:,:,None]+[131,132,126],0,255)))

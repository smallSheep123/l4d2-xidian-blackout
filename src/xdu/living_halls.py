"""Student courts. Old housing and new graduate towers have distinct bay depths.

OSM outlines and 2024 roof plan supply the bar positions, see docs/复核北区.md.
The intermediate openings, stairs and courtyard furniture are interpretations.
"""
from .living import Front,roof_box,visual,xy
from .world import ext
import math


def curved_corridor(s,x,y0,y1,levels,projection,*,openings=False):
    """Glazed ribbon on an east-facing inner court, above the existing passage.

    Keep the outer bearing wall and occupied floor flush. A series of curved
    sills in front leaves the upper apertures open on 18. Positive x looks
    into the court. The ground-level arch and all east/west routes stay clear.
    """
    n=10
    pts=[]
    for i in range(n+1):
        t=i/n
        # Ease off at both ends where the band meets the straight wings.
        bulge=math.sin(math.pi*t)**2
        a=x+15+round(projection*bulge)
        b=y0+round((y1-y0)*t)
        pts.append((a,b))
    def ribbon(p,q,lo,hi,mat,off=0):
        a,b=p
        c,d=q
        s.facet(((a+off,b,lo),(a+off,b,hi),(c+off,d,hi),(c+off,d,lo)),mat)
    def ledge(p,q,z,mat,up=True):
        a,b=p
        c,d=q
        points=((x,b,z),(x,d,z),(c+6,d,z),(a+6,b,z))
        s.facet(points if up else points[::-1],mat)
    high=levels*156-12
    for i,(p,q) in enumerate(zip(pts,pts[1:])):
        # The first free soffit is at 126 HU, above the old doorway head.
        ledge(p,q,126,'ceiling',False)
        ledge(p,q,high+39,'stone')
        ribbon(p,q,high,high+39,'lv_clay')
        for floor in range(1,levels):
            z=floor*156-2
            lo=z+53
            hi=z+122
            ribbon(p,q,126 if floor==1 else z-34,lo,'lv_clay')
            ribbon(p,q,lo-6,lo+2,'plaster',6)
            if openings and floor<=6:
                ledge(p,q,lo,'stone')
                ledge(p,q,hi,'ceiling',False)
            else:ribbon(p,q,lo,hi,'lv_wave')
            ribbon(p,q,lo+43,lo+47,'silver',3)
            if floor==levels-1:ribbon(p,q,hi,high,'lv_clay')
            # Short stiles keep the dark horizontal strip legible at eye level.
            if i or not openings:
                a,b=p
                ribbon((a,b),(a,b+4),lo,hi,'silver',3)
        ribbon(p,q,high+31,high+39,'stone',6)
    for a,b in (pts[0],pts[-1]):
        end=((x,b,126),(x,b,high+39),(a+6,b,high+39),(a+6,b,126))
        s.facet(end if b==y0 else end[::-1],'lv_clay')
    mid=(y0+y1)//2
    f=Front(s,x,mid,1)
    f.light(0,-projection//2,126)
    f.box(-105,-projection-12,118,105,-8,126,'iron',decor=True)


def second_phase(s):
    title=sign(s,21)[1]
    s.group,s.tier='lv_21',0
    s.labels.append((title,*xy(161.5,746.5)))
    # The second-phase project has six storeys. The parapet and risers
    # continue past the roof edge; there is no seventh residential bay.
    for b,t in ((720,732),(761,773)):
        bar(s,title,(136,b,187,t),6,(158.5,21) if b==720 else 0,'grad',roof=False)
        l,d,r,h=ext(136,b,187,t)
        v=(d+h)//2
        for y in (d,h):
            visual(s,l-7,y-8,948,r+7,y+8,993,'lv_clay')
            visual(s,l-10,y-12,993,r+11,y+12,998,'stone')
        f=Front(s,r,v,1)
        # The end wall is solid up to x=r. Nest each reveal in the
        # last 13 HU in front of it, including the recessed stair strip.
        f.box(-286,-7,0,286,0,991,'lv_clay',decor=True)
        f.box(-76,-12,0,68,-7,991,'plaster',decor=True)
        for i in range(6):
            f.skin(-49,-13,i*156+11,39,i*156+136,'lv_stair')
            for a,c in ((-286,-76),(68,286)):
                f.box(a,-13,i*156+147,c,-7,i*156+154,'stone',decor=True)
        f.skin(118,-8,820,208,894,'lv_end21')
        f.box(-288,-39,988,288,13,999,'stone',decor=True)
        roof_box(s,l+302,v,949,251,174,121)
    # No recess or diagonal on the west street side. The wave faces the court.
    l,b,r,t=ext(136,732,144.5,761)
    s.block(title,136,732,144.5,761,936,'lv_clay')
    bands(Front(s,l,(b+t)//2,0),-(t-b)//2,(t-b)//2,6,'grad')
    visual(s,l-9,b,936,r,t,952,'stone',sides={5:'roof'})
    visual(s,l-7,b,952,l+9,t,993,'lv_clay')
    curved_corridor(s,r,b,t,6,208)
    f=Front(s,r,(b+t)//2,1)
    for u in (-346,0,346):f.skin(u-109,-1,10,u+109,122,'lv_entry')
    s.tier=1
    for y in (736.5,756.5):planter(s,166,y,373)


def bands(f,l,r,storeys,style='old',start=0,projection=True):
    """A field of 4 bays spans about 19 m. Don't stretch one photo over 70 m."""
    n=max(1,round((r-l)/708))
    split=[round(l+(r-l)*j/n) for j in range(n+1)]
    for j,(a,b) in enumerate(zip(split,split[1:])):
        z=start
        while z<storeys:
            k=min(3,storeys-z)
            seed=((f.x//48)+(f.y//48)+j+z)%2 if style=='old' and k==3 else 0
            f.skin(a,-1,156*z,b,156*(z+k),'lv_'+style+str(k)+('b' if seed else ''))
            z+=k
        if projection and j:
            depth=10 if f.s.group in ('lv_21','lv_23') else 21
            f.box(a-11,-depth,156*start,a+11,0,156*storeys,'lv_clay' if style!='tower' else 'stone',decor=True)
            f.box(a-5,-depth-5,156*start+12,a,-depth,156*storeys-15,'silver',decor=True)
    if not projection:return
    for i in range(1+start,1+storeys):
        f.box(l,-23 if style=='tower' else -14,156*i-9,r,0,156*i,'plaster' if style!='old' else 'stone',decor=True)
    if not start:
        f.box(l,-9,2,r,0,26,'stone',decor=True)
        for j in range(n):
            a=split[j]+round((split[j+1]-split[j])*.74)
            if style=='old':
                f.box(a-19,-27,99,a+21,0,125,'silver','lv_ac',decor=True)
                f.box(a-20,-28,96,a+22,0,99,'iron',decor=True)


def ends(f,width,n,style,opening=False):
    sz=width//2
    mat='plaster' if style=='tower' else 'lv_clay'
    for j in (-1,1):
        a=j*(sz-17)
        f.box(a-17,-14,0,a+17,0,156*n,mat,decor=True)
    # A single narrow stair window stack is recessed between two masonry piers.
    offset=-sz//4
    span=min(83,sz//3)
    for z in range(1 if opening else 0,n):
        f.skin(offset-span,-2,156*z+14,offset+span,156*z+131,'lv_stair')
    for k in (-1,1):
        a=offset+span*k
        depth=13 if f.s.group in ('lv_21','lv_23') else 18
        f.box(a-8,-depth,156 if opening else 0,a+8,-2,156*n,mat,decor=True)
    if opening:
        for l,r in ((-sz,-121),(121,sz)):f.box(l,-6,1,r,0,30,'stone',decor=True)
    else:f.box(-sz,-5,1,sz,0,30,'stone',decor=True)


def sign(s,number):
    key='lv_hall'+str(number)
    district='竹园' if number<=4 or number==23 else ('丁香' if 11<=number<=15 else '海棠')
    return key,district+str(number)+'号楼'


def arch(f,number,large=False,plain=False):
    """A sheltered glass entrance. Keep both directions of the main aisle open."""
    key,title=sign(f.s,number)
    span=220 if large else 175
    depth=169 if large else 125
    for i in (-span,span):
        f.post(i,-depth+18,0,131,28 if large else 19,'lv_clay' if not large else 'stone')
    f.box(-span-18,-depth-9,126,span+18,4,142,'stone',decor=True)
    f.box(-span-18,-depth-13,121,span+18,-depth-8,145,'silver',decor=True)
    if not plain:
        f.box(-119,-depth-16,120,119,-depth-10,150,'iron',key,decor=True)
    f.light(0,-depth//2,126,not plain)
    f.entrance(title+('后门' if plain else '入口'),0,-depth-75)


def gallery(s,f,depth,number,opening=0):
    """Ground level traversable guard hall, 360 HU wide, two clear exits."""
    f.pavement(-180,-42,180,depth+42,'lv_terrazzo',6)
    f.box(-180,0,138,180,depth,156,'ceiling')
    for v in (6,depth-10):
        for l,r in ((-180,-86),(86,180)):
            f.box(l,v,6,r,v+9,116,'iron','lv_entry')
            f.skin(l,v+10,6,r,116,'lv_entry',True)
        f.box(-180,v,116,180,v+10,138,'silver')
        for u in (-87,87):
            f.box(u-3,v-2,6,u+3,v+12,116,'silver')
    for y in (80,depth//2,depth-80):
        f.light(0,y,138,y!=depth//2 or number==23)
    for u in (-180,174):
        if u*opening>0:
            f.box(u,0,6,u+6,depth//2-121,138,'inside')
            f.box(u,depth//2+121,6,u+6,depth,138,'inside')
        else:f.box(u,0,6,u+6,depth,138,'inside')
    service=number in (2,14) and f.f==3
    if service:
        f.box(113,95,6,168,201,101,'silver','vending')
        f.box(-174,98,6,-137,276,84,'iron','lv_boxes',side=0)
        f.s.prop('cart','models/props_equipment/cart_utility_01.mdl',*f.pt(132,depth-108),6,90)
    else:
        f.kiosk(115,105,half=55)
        f.box(-174,98,6,-137,207,84,'iron','lv_boxes',side=1 if f.f==2 else 0)
        f.box(-169,209,6,-136,246,54,'lv_clay')
        f.box(-164,214,54,-140,240,69,'wood')
    f.bench(-114,depth-60)
    f.skin(-171,depth-11,37,-98,90,'lv_notice')
    if opening!=1:f.box(112,depth//2+8,6,171,depth//2+32,102,'iron','lv_notice')
    for i in (-56,56):
        # Short card readers close to the side panels, free lane in between.
        f.box(i-4,37,6,i+4,69,46,'silver')
        f.box(i-4,37,46,i+4,69,48,'black',decor=True)
        f.box(i-3,39,48,i+3,46,49,'sage',decor=True)
    arch(f,number,number==23)
    back=Front(s,*f.pt(0,depth),f.f^1)
    arch(back,number,plain=True)


def street_hall(f,depth,number):
    """Connect the street, both courts and the existing reception desk."""
    key,title=sign(f.s,number)
    f.pavement(-121,-52,121,depth,'lv_terrazzo',6)
    f.box(-121,0,138,121,depth,156,'ceiling')
    for u in (-121,113):
        f.box(u,0,6,u+8,depth,138,'inside')
    for l,r in ((-113,-79),(79,113)):
        f.box(l,4,6,r,16,119,'silver','lv_entry')
        f.skin(l,17,6,r,119,'lv_entry',True)
    f.box(-113,4,119,113,16,138,'silver')
    for i in (-145,145):
        f.post(i,-139,0,131,28,'lv_clay')
        f.box(i-14,-139,120,i+14,2,141,'lv_clay',decor=True)
    for i in range(5):
        f.box(-130,-117+i*24,132,130,-103+i*24,142,'silver',decor=True)
    f.box(-161,-158,122,161,-129,154,'lv_clay',decor=True)
    f.skin(-111,-159,124,111,152,key)
    f.entrance(title+'临街门',0,-253)
    for i in range(158,depth-22,321):f.light(0,i,138,i!=479 or number%2==0)
    # Shift the waiting bench and notice case onto alternate walls so
    # survivors have short corners for cover without losing the central lane.
    f.box(-113,167,38,-106,318,108,'iron','lv_notice',side=3 if f.f==1 else 2)
    f.box(85,depth-305,6,111,depth-142,23,'wood')
    f.box(105,depth-305,23,111,depth-142,41,'wood')
    f.box(-113,depth-204,6,-84,depth-126,96,'silver','lv_boxes',side=3 if f.f==1 else 2)


def bar(s,title,rect,n=6,gate=0,style='old',north=False,roof=True,opening=0):
    """Horizontal dormitory bar, optionally with a through hall at gate=(u,number)."""
    l,b,r,t=ext(*rect)
    h=156*n
    length=t-b
    mid=(b+t)//2
    cx=(l+r)//2
    s.site(title,*rect,h)
    m='lv_clay'
    wall='plaster' if style=='tower' else m
    if gate:
        gx=round(gate[0]*48)
        for side,a,c in ((-1,l,gx-180),(1,gx+180,r)):
            if side==opening:
                s.box(a,b,0,c,mid-121,156,m,structural=True)
                s.box(a,mid+121,0,c,t,156,m,structural=True)
                street_hall(Front(s,l if side<0 else r,mid,0 if side<0 else 1),c-a,gate[1])
            else:s.box(a,b,0,c,t,156,m,structural=True)
        s.box(l,b,156,r,t,h,m,structural=True)
        gallery(s,Front(s,gx,t if north else b,3 if north else 2),length,gate[1],opening)
    else:
        s.box(l,b,0,r,t,h,m,structural=True)
    for side,y in ((2,b),(3,t)):
        f=Front(s,cx,y,side)
        width=(r-l)//2
        if gate:
            off=(gx-cx)*f.ux
            bands(f,-width,off-180,n,style)
            bands(f,off+180,width,n,style)
            for i in range(1,n):
                f.skin(off-150,-1,156*i+18,off+150,156*i+127,'refectory_strip')
            for u in (-175,175):
                f.box(off+u-8,-26,156,off+u+8,0,h,wall,decor=True)
        else:bands(f,-width,width,n,style)
    for a,side in ((l,0),(r,1)):
        # second_phase supplies the east elevation, including its own stair.
        if side==1 and s.group=='lv_21':continue
        ends(Front(s,a,mid,side),length,n,style,opening==2*side-1)
    visual(s,l-14,b-25,h,r+14,t+25,h+13,'stone',sides={5:'roof'})
    for j in (-1,1):
        y=mid+j*(length//2-5)
        visual(s,l,y-6,h+13,r,y+6,h+39,wall)
        if roof:roof_box(s,cx+j*round((r-l)*.31),mid,h+13,202 if style!='tower' else 280)
    if style=='tower':
        depth=12 if s.group=='lv_23' else 27
        for a in (l,r-146):
            for y in (b-depth,t):
                visual(s,a,y,0,a+146,y+depth,h+39,'plaster')
        for j in (-1,1):
            u=cx+j*round((r-l)*.31)
            visual(s,u-113,mid-177,h+13,u+113,mid-76,h+174,m,sides={2:'lv_vent'},mode='fit')
            visual(s,u-121,mid-180,h+174,u+121,mid-72,h+185,'stone')


def collector(s,centre,length=1270,width=224,h=950,pitched=False):
    """Bank of dark solar collectors or the pitched roof light over a hall."""
    x,y=xy(*centre)
    if pitched:
        for j in (-1,1):
            a,b=x-length//2,x+length//2
            corner=y+j*width//2
            p=((a,y,h+81),(a,corner,h+6),(b,corner,h+6),(b,y,h+81))
            s.facet(p if j==1 else p[::-1],'lv_pv')
        q=((a,y-width//2,h+6),(a,y,h+81),(a,y+width//2,h+6))
        s.facet(q[::-1],'glazing')
        s.facet(tuple((b,v,u) for _,v,u in q),'glazing')
        return
    for j in (-1,1):
        u=x+j*(length//4+41)
        a,b=u-length//4+15,u+length//4-15
        visual(s,a-9,y-width//2-9,h,b+9,y+width//2+9,h+16,'stone')
        for i in range(4):
            v=y-width//2+i*width//4
            p=((a,v,h+18),(a,v+width//4-2,h+39),(b,v+width//4-2,h+39),(b,v,h+18))
            s.facet(p,'lv_pv')
            s.facet(p[::-1],'iron')


def short_link(s,title,x,b,t):
    """The opposite ends of the older courts have a much lower covered walk."""
    link(s,title,(x,b,x+3.5,t),n=2,walk=156,light=True)


def link(s,title,rect,n=6,walk=0,light=False):
    """Stair or bridge between wings. walk leaves a real underpass at grade."""
    l,b,r,t=ext(*rect)
    h=n*156
    s.site(title,*rect,h,z=walk)
    s.box(l,b,walk,r,t,h,'lv_clay',structural=True)
    for side,x in ((0,l),(1,r)):
        f=Front(s,x,(b+t)//2,side)
        a=(t-b)//2
        if light:
            for j in range(1 if walk else 0,n):
                f.skin(-a+22,-1,j*156+19,a-22,j*156+125,'refectory_strip')
                f.box(-a,-14,j*156+125,a,0,j*156+134,'stone',decor=True)
        elif a>=170:bands(f,-a,a,n,'old',1 if walk else 0,False)
        else:ends(f,2*a,n,'old')
    if walk:
        for x in (l+13,r-13):
            for y in (b+34,t-34):
                s.box(x-12,y-12,0,x+12,y+12,walk,'stone',structural=True)
        visual(s,l+8,b+6,walk-3,r-8,t-6,walk,'ceiling')
    visual(s,l-15,b,h,r+15,t,h+21,'stone',sides={5:'roof'})


def planter(s,x,y,length=360):
    x,y=xy(x,y)
    a=length//2
    s.box(x-a,y-46,0,x+a,y+46,26,'lv_clay',structural=True)
    visual(s,x-a-3,y-49,26,x+a+3,y+49,31,'stone')
    visual(s,x-a+10,y-35,31,x+a-10,y+35,32,'bark')
    for i in range(length//73):
        s.prop('bush','models/props_foliage/urban_bush01.mdl',x-a+40+73*i,y+(-11 if i%2 else 10),31,(47*i+x)%360)


def new_block(s):
    s.group='lv_23'
    name='竹园 23'
    s.labels.append((name,*xy(919,875)))
    bar(s,name,(884.5,846,953.5,861),11,(919,23),'tower')
    bar(s,name,(884.5,889,953.5,904),11,(927,23),'tower',True)
    link(s,name,(884.5,880,900.5,889),11,light=True)
    link(s,name,(937.5,861,953.5,870),11,light=True)
    for x,y,side in ((892.5,880,2),(945.5,870,3)):
        f=Front(s,*xy(x,y),side)
        bands(f,-384,384,11,'tower')
    # The high wings remain separate. At the east end the map shows only a
    # one-storey covered walk, flanked by two open-sided gridded shelters.
    s.site(name,950,870,953,889,146,z=132)
    f=Front(s,*xy(953.5,879.5),1)
    f.box(-456,20,125,456,166,143,'stone',top='roof')
    for v in (31,151):
        for u in (-390,-136,136,390):f.post(u,v,0,125,14,'silver')
    for u in (-241,241):f.light(u,91,125,u>0)
    # Rows of narrow windows on the SE end, white blade and slot on the NE end.
    f=Front(s,*xy(953.5,858),1)
    for u in (-536,523):
        f.box(u-38,-25,0,u+38,0,1755,'plaster',decor=True)
    f.box(-497,-23,0,484,0,1732,'lv_limestone',decor=True)
    for i in range(11):
        for j in (-358,-119,120,359):
            f.skin(j-101,-24,156*i+11,j+101,156*i+141,'lv_stair')
    f=Front(s,*xy(953.5,896.5),1)
    f.box(-60,-27,0,354,0,1745,'plaster',decor=True)
    for i in range(11):f.skin(-56,-28,156*i+23,0,156*i+131,'lv_stair')
    for v in (853,897):
        f=Front(s,*xy(959.5,v),1)
        s.site(name,956.5,v-7.875,959.5,v+7.875,110,z=104)
        f.box(-378,0,104,378,140,110,'silver',top='lv_pv',decor=True)
        for u in (-370,-176,0,176,370):
            for d in (7,133):f.box(u-4,d-4,0,u+4,d+4,105,'silver')
        for z in (18,48,79):f.box(-373,131,z,374,136,z+4,'silver')
    s.tier=1
    for x,y in ((902,867),(934.5,882),(911,882),(929,868)):
        planter(s,x,y,498)
    for x,y,side in ((909,868,2),(915,883,3)):
        f=Front(s,*xy(x,y),side)
        f.bench(0,0,3)
    s.look('竹园 23 · 南翼',912,841,48)
    s.look('竹园 23 · 错位内庭',916,872,43)


def open_links(s,x,y,w,d):
    """Convert only the six east windows at the ends of the public stair halls.

    Sills at 466/622 are shared with the lintel below. Retain that lintel,
    the floor seam and all side walls. The sleeping rooms are farther inward.
    """
    def keep(o):
        if o.group!='dx' or not getattr(o,'legacy',False):return True
        l,b,z,r,t,h=o.b
        if not (y-594<=b<=y-493 or y+493<=t<=y+594):return True
        if l==x+427 and r==x+667:
            if o.part=='@frames' and z in (365,521,677):return False
            if o.part=='dx' and z==310 and h==365:return False
            if o.part=='dx' and z in (439,595) and h==z+82:
                o.b=(l,b,z,r,t,z+11)
        if o.part=='@facades' and l==x-685 and r==x+685 and z in (351,507,663):
            o.b=(l,b,z,x+427,t,h)
        return True
    s.boxes[:]=[o for o in s.boxes if keep(o)]


def gallery_link(s,title,direction,limit):
    """A real three-level covered passage, not a dark wall behind a window."""
    from navmesh import MARGIN,CELL
    x,y,w,d=s.cores['dx']
    cx=x+547
    f=Front(s,cx,y+direction*494,2 if direction>0 else 3)
    length=abs(round(limit*48)-f.y)
    a,b,_,r,t,_=f.bounds(-120,16,156,120,length,936)
    rect=(*s.uv(a,b),*s.uv(r,t))
    s.site(title,*rect,936,z=156)
    s.shell(title,*rect,936,'faculty',z=156)
    s.tier=2
    for base,top in ((156,294),(778,936)):
        f.box(-120,16,base,120,length,top,'lv_clay')
        for side in (-1,1):
            v=side*120
            sideface=Front(s,cx+v,(b+t)//2,1 if side>0 else 0)
            sideface.skin(-length//2+46,-2,base+21,length//2-46,top-16,'refectory_strip')
    for u in (-105,105):
        for v in (71,length-65):f.post(u,v,0,156,24,'stone')
    # The two rectangles must touch exactly after navmesh's cell rounding.
    first=y-494+MARGIN
    if direction>0:
        seam=first+((988-2*MARGIN)//CELL)*CELL
        nav=(cx-104,seam-MARGIN,cx+104,t-16)
    else:
        low=b+16
        low+=(first-low-MARGIN)%CELL
        nav=(cx-104,low,cx+104,first+MARGIN)
    for z in (310,466,622):
        f.box(-120,0,z-16,120,length,z,'tile')
        f.box(-120,length-14,z,120,length,z+140,'inside')
        f.box(-69,length-22,z,69,length-14,z+112,'iron','lv_firedoor')
        f.box(-107,length-107,z,-77,length-24,z+90,'silver','lv_boxes',side=1 if direction>0 else 0)
        f.box(79,92,z,106,192,z+83,'iron','lv_boxes',side=0 if direction>0 else 1)
        for k in (-1,1):
            u=112*k
            f.box(u-8,0,z,u+8,length-14,z+51,'lv_clay',top='stone')
            f.box(u-8,0,z+128,u+8,length-14,z+140,'stone')
            f.box(u-5,0,z+61,u+5,length-14,z+66,'iron')
            for v in (14,length//3,2*length//3,length-28):
                f.box(u-8,v-6,z+51,u+8,v+6,z+128,'silver',decor=True)
            f.box(u-8,0,z+51,u+8,23,z+128,'lv_clay')
        f.light(0,182,z+140,direction>0 or z==466)
        f.light(0,length-162,z+140,direction<0 or z==310)
        s.upper.append(dict(bounds=nav,z=z,stairs=[],_group='dx',_tier=2))
        label='丁香 14 · '+('北' if direction>0 else '南')+'侧连廊 '+str(3+(z-310)//156)+'F'
        s.look(label,*s.uv(*f.pt(0,135)),90*direction,z)
    f.box(-120,0,762,120,length,778,'tile')
    s.tier=0


def masonry(s,x,y,w,d):
    # The old general-purpose 64 HU blocks read as enormous bricks from
    # standing height. Replace just the exterior masonry, never room signage.
    key=s.group
    number={'ht':18,'dx':14,'zy':2}[key]
    for o in s.boxes:
        if not getattr(o,'legacy',False) or o.group!=key:continue
        if o.owner or o.part not in (key,'@facades','@haitang'):continue
        if o.mode=='tile':
            o.mats=['xdu/lv_clay' if m=='xdu/brick' else m for m in o.mats]
        elif 'xdu/name_'+key in o.mats or 'xdu/name_ht18' in o.mats:
            o.mats=[('xdu/lv_hall'+str(number)) if m in ('xdu/name_'+key,'xdu/name_ht18') else m for m in o.mats]
    a,c=w//2,d//2
    for side in (-1,1):
        # Leave the real upper balcony centered on the end wall.
        if not (key=='ht' and side==-1):
            f=Front(s,x+side*a,y,1 if side>0 else 0)
            for j in (-1,1):
                if key=='ht' and j>0:continue
                u=j*291
                for z in range(310,1084 if key=='ht' else 918,156):
                    f.skin(u-67,-2,z+16,u+67,z+126,'lv_stair')
                    f.box(u-69,-14,z+9,u+69,0,z+16,'stone',decor=True)
                for v in (-82,82):
                    f.box(u+v-7,-26,310,u+v+7,0,1084 if key=='ht' else 918,'lv_clay',decor=True)
        f=Front(s,x,y+side*(c+10),3 if side==1 else 2)
        for l,r in ((-a+59,-115),(115,a-59)):
            f.skin(l,-2,6,r,42,'lv_wainscot')
    if key=='ht':
        # Clad both exposed lift service walls without moving the lift, its
        # landing doors or its controls. Never cover the hall-facing side.
        for a,b,r,t in ((746,217,974,419),(698,804,926,1006)):
            for side,v in ((2,b),(3,t)):
                f=Front(s,x+(a+r)//2,y+v,side)
                f.box(-114,-4,6,114,0,1222,'lv_clay',decor=True)
                f.skin(-112,-6,6,112,44,'lv_wainscot')
                for z in range(148,1223,156):
                    f.box(-114,-11,z,114,-4,z+7,'stone',decor=True)
                    f.skin(-38,-5,z-83,39,z-34,'lv_vent')
            visual(s,x+a,y+b,1076,x+r,y+t,1221,'lv_clay')
            visual(s,x+a-10,y+b-9,1221,x+r+13,y+t+10,1231,'stone')


def focal_hall(s,key,num,title,rect):
    """Join both courts above the existing first floor. Keep *both* stair runs."""
    l,b,r,t=rect
    x,y,w,d=s.cores[key]
    a,c=w//2,d//2
    u,v=s.uv(x,y)
    s.shell(title,u-a/48,v-c/48,u+a/48,v+c/48,936,'residence')
    s.adjust(key,masonry)
    if key=='dx':s.adjust('dx',open_links)
    for direction in (-1,1):
        low,high=((b+14,v-c/48) if direction<0 else (v+c/48,t-14))
        for side in (-1,1):
            # Inset, lit bridge on one side; opposite stairs face an open court.
            if key=='dx':
                if side>0:gallery_link(s,title,direction,low if direction<0 else high)
                continue
            if side>0:link(s,title,(u+3.4,low,u+8.4,high),walk=156,light=True)
            else:short_link(s,title,u-14,low,high)
        planter(s,u-5,(low+high)*.5,288)
        f=Front(s,*xy(u-10,(low+high)*.5),2 if direction<0 else 3)
        f.bench(0,0,2)
    collector(s,(u,v),758,331,h=966,pitched=key=='dx')
    # The photographed pair of entrance portals looks across the east aisle.
    # Run alongside the actual second-floor staircase without lowering headroom.
    for side in (-1,1):
        sy=y-(226 if key=='dx' else side*226)
        outx=x+side*(a+210)
        f=Front(s,outx,sy,1 if side>0 else 0)
        f.entrance(sign(s,num)[1]+('东外梯' if side>0 else '西外梯'),0,-293)
        f.entrance(sign(s,num)[1]+('东门' if side>0 else '西门'),(y-sy)*f.uy,-311)
        # Pair of full-height piers at grade, a recessed portico and slatted eaves.
        for q in (-110,110):
            f.post(q,5,0,300,20,'lv_clay')
            f.box(q-9,13,277,q+9,207,300,'lv_clay',decor=True)
        f.box(-122,-10,272,122,13,303,'lv_clay',decor=True)
        f.skin(-84,-11,275,84,301,'lv_hall'+str(num))
        for j in range(6):
            f.box(-100,24+j*30,288,100,34+j*30,296,'silver',decor=True)
        f.light(0,139,288,side==1)
        # The clear centre of the ground-level passage is ±62 HU. No stiles.
        g=Front(s,x+side*(a+13),y,f.f)
        g.box(-87,-84,113,87,0,119,'silver',decor=True)
        g.light(0,-47,113,side<0)
    for side in (-1,1):
        s.entrance(sign(s,num)[1]+('北门' if side>0 else '南门'),u,v+side*(c+217)/48,-90*side)
    s.look(sign(s,num)[1]+' · 外梯',u+33,v-10,159)
    s.look(sign(s,num)[1]+' · 内院',u-1,v+23,-106)


def old_courts(s):
    # Bars, through halls, end returns. 2 and 14 retain the playable centres.
    for number,l,b,r,t,side in (
            (1,815,915,866,1002,-1),(2,747,914,798,1002,1),
            (3,679,913,728,1001,-1),(4,612,910,661,1000,1),
            (5,404,909,458,997,-1),(8,138,904,189,995,1),
            (9,140,795,190,883,1),(10,202,794,258,885,-1),
            (12,142,230,199,316,1),(14,289,232,346,316,1)):
        key={2:'zy',14:'dx'}.get(number)
        s.group,s.tier=key or 'lv_'+str(number),0
        title=sign(s,number)[1]
        u,v=(l+r)/2,(b+t)/2
        # The two GIS pins here belong to the north and south parts of one
        # complex. The south bar is NOT the detached Haitang 5 by the mall.
        lower='5号续建楼' if number==9 else title
        bar(s,lower,(l,b,r,b+14),gate=(u,number) if key else 0,roof=False)
        if number==9:
            s.labels.append((lower,*xy(u,b+7)))
            s.look('5号续建楼 · 海棠9南侧',171,787,110)
        if key:
            # The rear court must not dead-end against the north road.
            # A short service gallery differs from the staffed south foyer.
            bar(s,title,(l,t-14,r,t),gate=(u,number),north=True,roof=number>4)
        else:bar(s,title,(l,t-14,r,t),roof=number>4)
        if number<=4:
            collector(s,(u,b+7))
            collector(s,(u,t-7))
        if key:
            focal_hall(s,key,number,title,(l,b,r,t))
            continue
        s.labels.append((title,*xy(u,859 if number==9 else v)))
        inset=4 if number in (1,3,4) else 0
        facing=side if number<=4 or number==12 else -side
        bar(s,title,(l+inset,v-9,r-inset,v+9),gate=(u-side*4,number),roof=False,opening=facing)
        if number in (5,10):collector(s,(u,v),length=1572)
        elif number in (8,9,12):collector(s,(u,v),length=742,width=285,pitched=True)
        else:collector(s,(u,v),length=1154)
        for j,(start,end) in enumerate(((b+14,v-9),(v+9,t-14))):
            # Old plans show separate courts. Leave a ground-level opening
            # through one connector and add the short inward-facing returns.
            p=r-6-inset if side>0 else l+inset
            link(s,title,(p,start,p+6,end),walk=156 if j==number%2 else 0,light=number<=4)
            tx=l if side>0 else r-6
            if number<5:
                short_link(s,title,r-8 if side<0 else l+4,start,end)
            elif j:
                link(s,title,(tx,end-9,tx+6,end))
                if number in (5,10):short_link(s,title,tx+1,start,end-9)
            else:
                link(s,title,(tx,start,tx+6,start+9))
                if number in (5,10):short_link(s,title,tx+1,start+9,end)
            s.tier=1
            planter(s,u+side*7,(start+end)/2,346)
            s.tier=0
    for number,l,b,r,t,side in (
            (6,337,941,388,997,1),(7,205,938,255,994,-1),
            (11,140,332,199,386,1),(13,219,232,272,283,-1),
            (15,365,231,416,286,-1)):
        s.group,s.tier='lv_'+str(number),0
        title=sign(s,number)[1]
        u=(l+r)/2
        s.labels.append((title,*xy(u,(b+t)/2)))
        bar(s,title,(l,b,r,b+15),gate=(u-3,number),roof=False)
        bar(s,title,(l,t-15,r,t))
        p=r-10 if side>0 else l
        link(s,title,(p,b+15,p+10,t-15),light=number==11)
        tx=l if side>0 else r-7
        link(s,title,(tx,t-23,tx+7,t-15))
        if number in (11,13,15):
            link(s,title,(tx,b+15,tx+7,b+21))
        if number==7:short_link(s,title,tx+1,b+15,t-23)
        if number==6:collector(s,(u-3,b+7.5))
        s.tier=1
        planter(s,u+side*6,(b+t)/2,315)
    second_phase(s)
    # #22 has the short depth of a single wing of #21. Keep the long
    # east-west axis and the gap between its north wall and the lane to #9.
    for number,l,b,r,t in ((19,400.5,874,449.5,887),(20,400.5,840.5,440.5,853.5),(22,198,762.5,248,774.5)):
        s.group,s.tier='lv_'+str(number),0
        title=sign(s,number)[1]
        bar(s,title,(l,b,r,t),6 if number==22 else 8,((l+r)/2,number),'grad',number==20)
        s.labels.append((title,*xy((l+r)/2,(b+t)/2)))
    s.look('厚德路 · 研究生公寓21、22号楼前庭',253,738.5,146)


def ht_finish(s,x,y,w,d):
    # Legacy side strips around the real balcony openings used to squeeze eight
    # storeys into one. Fit each exact opening, without modifying any collision.
    for o in list(s.boxes):
        if o.group=='ht' and getattr(o,'part','')=='ht' and o.b[2]==1102:
            l,b,z,r,t,h=o.b
            o.b=(l,b,z+126,r,t,h+126)
        if o.group!='ht' or not getattr(o,'legacy',False) or 'xdu/ht_rows' not in o.mats:continue
        a,b,z,c,e,h=o.b
        side=o.mats.index('xdu/ht_rows')
        if side==3:f=Front(s,(a+c)//2,e,3)
        elif side==2:f=Front(s,(a+c)//2,b,2)
        else:f=Front(s,a,(b+e)//2,0)
        o.mats[side]='xdu/lv_clay'
        width=max(c-a,e-b)
        count=max(1,round(width/670))
        s.tier=2
        for j in range(count):
            l=round(width*(j/count-.5))
            r=round(width*((j+1)/count-.5))
            lo=z
            while lo<h:
                nr=min(3,max(1,round((h-lo)/156)))
                top=min(h,lo+nr*156)
                f.skin(l,-2,lo,r,top,'lv_grad'+str(nr))
                lo=top
        s.tier=0


def ht(s):
    from haitang import parts
    s.group,s.tier='ht',0
    x,y,w,d=s.cores['ht']
    title='海棠 18'
    for a,b,c,e in parts:
        rect=(*s.uv(x+a,y+b),*s.uv(x+c,y+e))
        s.site(title,*rect,1228)
        s.shell(title,*rect,1228,'lv_clay',sides={0:'ht_end' if e-b<790 else 'ht_rows',
                    1:'ht_end',2:'ht_rows',3:'ht_rows'},mode='fit')
    s.shell(title,*s.uv(x-730,y-495),*s.uv(x+730,y+495),1102,'residence')
    s.adjust('ht',ht_finish)
    s.adjust('ht',masonry)
    curved_corridor(s,x-1132,y+329,y+818,8,115,openings=True)
    # Raised roof frames, perforated parapets, and skyline equipment. Kept
    # clear of both the public balcony slots and the four lift wells.
    # Both sides read as eight storeys. The south roof above the seventh
    # floor and all the original lift landings stay intact under this shell.
    s.site(title,*s.uv(x-730,y-495),*s.uv(x+730,y+495),1228,z=1102)
    s.box(x-730,y-495,1102,x+730,y+495,1219,'lv_clay',structural=True)
    visual(s,x-743,y-513,1219,x+743,y+513,1228,'stone',sides={5:'roof'})
    for face,v in ((2,-495),(3,495)):
        f=Front(s,x,y+v,face)
        for l in (-720,0):f.skin(l,-1,1102,l+720,1219,'lv_grad1')
    for face,u in ((0,-730),(1,730)):
        f=Front(s,x+u,y,face)
        f.skin(-40,-1,1115,51,1202,'lv_stair')
    for left,right,yy,top,dep in ((-1674,698,1412,1228,592),(-726,726,-495,1228,986)):
        cy=y+yy
        dy=-1 if yy>0 else 1
        for j in (0,dep):
            v=cy+dy*j
            visual(s,x+left,v-6,top,x+right,v+6,top+16,'stone')
            visual(s,x+left,v-6,top+78,x+right,v+6,top+93,'lv_clay')
            count=round((right-left)/261)
            for i in range(count+1):
                u=x+round(left+(right-left)*i/count)
                visual(s,u-31,v-6,top+16,u+31,v+6,top+78,'lv_clay')
        roof_box(s,x+left+288,cy+dy*(dep//2),top,280,209,112)
    for i in range(1,8):
        z=i*156-5
        visual(s,x-1679,y+1412,z-8,x+700,y+1433,z,'plaster')
        visual(s,x-1691,y-338,z-8,x-1674,y+1412,z,'plaster')
    for a in (-1646,-1138,-467,0,676):
        visual(s,x+a-6,y+1412,14,x+a+6,y+1426,1228,'lv_clay')
    entrance=Front(s,x+730,y,1)
    entrance.box(-90,-99,114,90,0,120,'silver',decor=True)
    entrance.skin(-81,-100,113,81,137,'lv_hall18')
    # Service risers above the outside of the two eastern lift cores.
    for u,v in ((926,905),(974,318)):
        f=Front(s,x+u,y+v,1)
        for j in (-91,91):
            f.box(j-9,-7,0,j+9,0,1218,'lv_clay',decor=True)
        for i in range(7):f.skin(-58,-3,i*156+35,58,i*156+109,'lv_vent')
    for title,u,v,yaw in (('南门',0,-693,90),('东门',944,0,180),('天井',1060,591,180),
                           ('西连廊',-985,623,180),('北门',0,695,-90)):
        s.entrance('海棠 18 · '+title,*s.uv(x+u,y+v),yaw)
    s.look('海棠 18 · 东院口',391,863,176)
    s.look('海棠 18 · 北翼阳台',345,892,-41)
    s.look('海棠 18 · 连廊',355,864,186)


def build(s):
    ht(s)
    new_block(s)
    old_courts(s)
    s.tier=0

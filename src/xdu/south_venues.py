"""Invengo arena, training/exhibition annex, Zhongnan and the basketball park."""
from math import cos,sin,tau,sqrt,asin
from source import HIDE
from .world import xy,uv,ext
from .living import Front,visual
from .fixtures import rod
from . import arena_envelope
from .planar import beam,shaped

# Public gallery roof and bearing level, shared with the curtain-wall pass.
# Leave room for the 196-HU east deck and the public stand entrance below.
ARENA_SOFFIT=320
ARENA_RIM=376

def prop(s,kind,path,x,y,z=6,yaw=0):
    s.prop(kind,'models/props_'+path+'.mdl',x,y,z,yaw)

def ring(s,x,y,N=40):
    def p(i,r,z):
        a=tau*i/N
        return round(x+r*cos(a),4),round(y+r*sin(a),4),z
    def span(i,r,z,R,Z,m,*,end=None):
        # Increasing radius exposes the roof. Decreasing elevation exposes
        # the outside of a vertical ring. All four corners are coplanar.
        j=i+1 if end is None else end
        loop=[p(i,r,z),p(j,r,z),p(j,R,Z),p(i,R,Z)]
        s.facet(loop if r and R else loop[1:] if not r else loop[:-1],m)
    return p,span

def plaza(s,u,v,jet):
    """The southwest circle is dry. The NE fountain sits on the plaza axis."""
    x,y=xy(u,v)
    p,span=ring(s,x,y,32)
    for i in range(32):
        span(i,0,7,549,7,arena_envelope.STONE)
        span(i,549,7,568,7,'iron')
        span(i,568,7,1040,7,arena_envelope.STONE)
        span(i,1040,7,1110,7,'nic_siding')
        if jet or i%2==0:
            j=i+1 if jet else i+2
            span(i,0,20,187,20,'pond' if jet else 'stone',end=j)
            span(i,187,20,187,41,'iron',end=j)
            span(i,187,41,213,41,'stone',end=j)
            span(i,213,41,213,6,'so_pier',end=j)
    for a,b,W in [(-205,-121,116),(-121,121,195),(121,205,116)]:
        s.box(x-W,y+a,0,x+W,y+b,41,HIDE,structural=True)
    s.site('东北喷泉' if jet else '西南圆坪石台',u-4.4,v-4.4,u+4.4,v+4.4,41)
    if jet:
        for i in range(0,32,4):
            a,b,z=p(i,131,20)
            visual(s,a-5,b-5,z,a+5,b+5,33,'silver')
        for rad,z,h in [(43,19,37),(26,37,61),(7,61,77)]:
            visual(s,x-rad,y-rad,z,x+rad,y+rad,h,'silver')
    s.pools.append((x,y,122,(56,75,79),340))

def bowl(s,x,y):
    """The inclined bronze shell clears both galleries, including their stairs."""
    n=48
    p,span=ring(s,x,y,n)
    for i in range(n):
        def band(r,z,R,Z,m):span(i,r,z,R,Z,m)
        # The underside terminates at the solid rectangular acoustic wall.
        # Split its corners explicitly, keeping the canopy out of the hall.
        def corner(j):
            a=j*tau/n
            r=min(957/max(.0001,abs(cos(a))),739/max(.0001,abs(sin(a))))
            return p(j,r,ARENA_SOFFIT)
        # The old skin was a one-sided ceiling. From the podium the top
        # of the 250-HU glass was a 54-HU jump into the hollow roof.
        # Each bay now has two skins, an outer fascia and the very same
        # convex footprint in the compiled hull and physics collision.
        lower=(p(i,1507,ARENA_SOFFIT),p(i+1,1507,ARENA_SOFFIT),corner(i+1),corner(i))
        slab=shaped(s,[v[:2] for v in lower],ARENA_SOFFIT,ARENA_RIM)
        s.facet([(*pt,ARENA_SOFFIT) for pt in slab.quad],'ceiling')
        s.facet([(*pt,ARENA_RIM) for pt in reversed(slab.quad)],'so_pier')
        a,b,c,d=slab.quad
        s.facet(((*a,ARENA_RIM),(*b,ARENA_RIM),(*b,ARENA_SOFFIT),(*a,ARENA_SOFFIT)),'so_foyer')
        s.facet(((*c,ARENA_RIM),(*d,ARENA_RIM),(*d,ARENA_SOFFIT),(*c,ARENA_SOFFIT)),'iron')
        s.facet((p(i,1538,ARENA_RIM),p(i+1,1538,ARENA_RIM),(*b,ARENA_RIM),(*a,ARENA_RIM)),'iron')
        band(1992,825,1538,ARENA_RIM,'so_bowl')
        arena_envelope.seams(s,p,i,ARENA_RIM)
        band(1992,841,1992,825,'silver')
        band(875,857,1992,841,'so_rib')
        # Four bowed strips on each side of the diameter, separated by
        # broad gaps. Keep the smaller central cap on a separate kerb.
        band(492,874,875,857,'so_rib')
        band(492,902,492,874,'silver')
        band(0,902,492,902,'so_rib')
        if i%6:
            band(875,888,875,857,'iron')
            band(794,893,875,888,'glazing')
            band(794,860,794,893,'silver')
            if i%6 in (1,5):
                j=i+int(i%6==5)
                q=(p(j,875,857),p(j,875,888),p(j,794,893),p(j,794,860))
                s.facet(q if i%6==1 else q[::-1],'silver')
        # Curved glazed egress concourse beneath the shell. Four breaks lie
        # on the legacy doorway axes. The public route runs around the hall.
        if i%12 not in (0,11):
            band(1380,ARENA_SOFFIT,1380,0,'so_foyer')
            band(1380,0,1380,ARENA_SOFFIT,'so_foyer')
            beam(s,p(i,1380,0)[:2],p(i+1,1380,0)[:2],17,0,ARENA_SOFFIT,extra=1)
            s.tier=1
            band(1392,39,1392,5,'so_pier')
            band(1380,39,1392,39,'silver')
            band(1389,192,1389,178,'iron')
            s.tier=0
        if i%3==1 or i%12==11:
            X,Y,_=p(i,1380,0)
            s.box(X-24,Y-24,0,X+24,Y+24,ARENA_SOFFIT,'so_pier',sides={5:HIDE},structural=True)
            visual(s,X-26,Y-26,5,X+26,Y+26,26,'iron')
        if i%6==3:
            X,Y,_=p(i,1380,0)
            s.pools.append((X,Y,153,(66,78,86),463))
    # Steel letters follow the slope on the east side. Each panel is a
    # double-sided alpha cutout viewed from the back to orient the v-axis.
    arc=2*asin(128/1999)
    def letter(i,r,z):
        a=i*arc
        return round(x+r*cos(a),4),round(y+r*sin(a),4),z
    for i in range(-2,2):
        lower_r=1999-(822-632)*454/(825-ARENA_RIM)
        s.facet((letter(i,lower_r,632),letter(i+1,lower_r,632),
                 letter(i+1,1999,822),letter(i,1999,822)),
                'scare_so_arena'+str(i+2))
    for a,b in [(-41,-32),(-32,-22),(-22,22),(22,32),(32,41)]:
        r=sqrt(41.5**2-((a+b)/2)**2)
        s.site('远望谷主馆',911-r,392+a,911+r,392+b,940,z=ARENA_SOFFIT)
        s.site('远望谷主馆',911-r*.694,392+a*.694,911+r*.694,392+b*.694,ARENA_SOFFIT)
    s.shell('远望谷主馆',891,376.5,931,407.5,562,'so_foyer')

def _eastern_soffit(s):
    """Covered arcades under the podium. The public upper route is outside
    the coping. Return the edge to the circular wall, not across the court."""
    x,y=xy(911,392)
    ledge=938*48
    p,_=ring(s,x,y,48)
    cut=[(x,358*48)]
    for j in range(-12,10):
        X,Y,_=p(j,1380,0)
        for edge in (379*48,405*48,418*48):
            u,v=cut[-1]
            if v<edge<Y:cut.append((u+(X-u)*(edge-v)/(Y-v),edge))
        if Y>=418*48:break
        cut.append((X,Y))
    for (a,b),(c,d) in zip(cut,cut[1:]):
        R=ledge if d<=379*48 or b>=405*48 else 943*48
        if a>=R or c>=R:R=943*48
        # The south stand bridge runs to x+180 up to the first column.
        # End both its ceiling and its walking surface at that same joint.
        if a==x and b==y-1380:a=x+180
        # At the east entrance the glass spans the posts in a straight
        # line. Stop at the spandrel, without an arc through the lintel.
        if max(abs(b-y),abs(d-y))<=181:a=c=x+1378
        pts=((a,b),(R,b),(R,d),(c,d))
        shaped(s,pts,169,196)
        s.facet([(*p,169) for p in pts],'ceiling')
        s.facet([(*p,196) for p in pts[::-1]],'so_pier')
    for i in (0,-1):
        (a,b)=cut[i]
        q=((a,b,196),(ledge,b,196),(ledge,b,169),(a,b,169))
        s.facet(q if not i else q[::-1],'so_pier')
    for u,v in ((921,361),(932,365),(935,412),(936.5,376),(937,406)):
        A,B=xy(u,v)
        visual(s,A-39,B-11,164,A+39,B+11,169,'iron',sides={4:'tube',5:HIDE}).full=True
        s.pools.append((A,B,142,(72,80,85),409))
    # The cantilever ends on columns outside the four open approaches.
    for u,v in ((916,359),(934,361),(935,414)):
        A,B=xy(u,v)
        s.box(A-21,B-21,0,A+21,B+21,169,'so_pier',structural=True)

def podium(s):
    """Ground-level glass door, high east walkway and unequal end stairs.
    The flat bridge above the entrance is separate from its solid landings."""
    title='远望谷主馆'
    for u,v,w,t in [(943,347,952,382),(943,398,952,418),(931,418,952,424)]:
        L,B,R,T=ext(u,v,w,t)
        s.pave(L,B,0,R,T,196,'so_foyer',sides={5:'so_pier'})
        s.site(title,u,v,w,t,196)
    l,b,r,t=ext(943,382,952,398)
    s.box(l,b,169,r,t,196,'so_pier',sides={4:'ceiling'},structural=True)
    s.site(title,943,382,952,398,196,z=169)
    s.upper.append(dict(bounds=(l,b,r,t),z=196,stairs=[],_group='sport',_tier=0))
    for j in (-1,1):
        a,A=sorted((392*48+j*112,b if j<0 else t))
        s.box(r-23,a,0,r,A,169,'so_foyer',structural=True)
    f=Front(s,r,392*48,1)
    entrance_frame(f,'远望谷主馆东门',104,148,1,53)
    f.box(-2160,-11,161,1536,1,198,'so_pier',decor=True)
    f.pavement(-514,-96,514,414,'so_pier',5)
    for a in (-175,175):
        for v in (120,352):f.light(a,v,169)
    # Concrete rails protect the exterior and the inside lip of the arcade.
    for x0,a,A in ((952,347,424),(943,352,418),(931,418,424)):
        X,Y=xy(x0,a)
        T=A*48
        s.box(X-6,Y,196,X+6,T,234,'so_pier',structural=True)
        cap=s.box(X-9,Y,234,X+9,T,239,'silver')
        cap.visual_only=cap.full=True
        cap.scale_lip=False
    s.box(931*48,418*48-7,196,943*48,418*48+7,234,'so_pier',structural=True)
    # Landings between three flights. A 12-HU rise, 32-HU run and broader
    # treads at the intermediate landings fit the 13-cell descent.
    for j in (-1,1):
        x_start=943 if j<0 else 931
        y_start=334 if j<0 else 437
        X,Y=xy((x_start+952)/2,y_start)
        f=Front(s,X,Y,2 if j<0 else 3)
        W=(952-x_start)*24
        d=0
        flights=[]
        for k in range(16):
            h=16+k*12
            z=d+(88 if k in (4,10) else 32)
            s.pave(*f.bounds(-W,d,0,W,z,h),'so_pier',sides={5:'stone'})
            f.skin(-W,d-1,h-3,W,h,'silver')
            for i in (-W,W):
                f.box(i-7,d,0,i+7,z,h+32,'so_pier')
            if k in (0,5,11):run_start=(d,h)
            if k in (4,10,15):flights.append((*run_start,z,h))
            d=z
        assert d==624
        # Two central stainless railings divide the photographed southern
        # stairs into three lanes. Use sloping handrails over stepped hulls.
        for a in (-W//3,W//3):
            for v,h,V,H in flights:
                f.box(a-3,v,0,a+3,V,h+28,HIDE)
                end=V-56 if V<d else V
                for c in (0,21):
                    rod(s,(*f.pt(a,v),h+15+c),(*f.pt(a,end),H+15+c),2,'silver')
                    if end!=V:rod(s,(*f.pt(a,end),H+15+c),(*f.pt(a,V),H+27+c),2,'silver')
                for t,z in ((v+4,h),(end-6,H),((v+end)//2,(h+H)//2)):
                    f.box(a-2,t-2,z-8,a+2,t+2,z+36,'silver',decor=True)
        for i in (-1,1):
            a=W*i
            for v,h,V,H in flights:
                end=V-56 if V<d else V
                rod(s,(*f.pt(a,v),h+33),(*f.pt(a,end),H+33),12,'so_pier')
                rod(s,(*f.pt(a-i*7,v),h+49),(*f.pt(a-i*7,end),H+49),2,'silver')
                if end!=V:
                    rod(s,(*f.pt(a,end),H+33),(*f.pt(a,V),H+45),12,'so_pier')
                    rod(s,(*f.pt(a-i*7,end),H+49),(*f.pt(a-i*7,V),H+61),2,'silver')
        s.site(title,x_start,min(y_start,y_start-13*j),952,max(y_start,y_start-13*j),228)
        f.entrance('远望谷'+('东北宽阶' if j>0 else '东南侧阶'),0,-118)
        f.glow(0,212,184,470,(104,92,77))
    # Recessed lower wings under the overhang. Keep the connection to the
    # annex at X911 open. The roof walk does not cover either ground door.
    for u,v,w,t in [(882,347,905,358),(917,347,938,358),(938,352,943,358),
                    (938,358,943,379),(938,405,943,418)]:
        s.block(title,u,v,w,t,196,'so_foyer',roof='so_pier')
    # Flush corner onto the newly traced upper arcade over the museum.
    l,b,r,t=ext(938,347,943,352)
    s.pave(l,b,0,r,t,196,'so_foyer',sides={5:'so_pier'})
    s.site(title,938,347,943,352,196)
    # Continue west across the raised landing. The interior arcade below is open.
    s.box(l,b,196,l+10,b+32,239,'so_pier',structural=True)
    s.box(l,t-9,196,r,t,239,'so_pier',structural=True)
    _eastern_soffit(s)
    s.block(title,905,347,917,358,196,'so_pier',z=168,roof='so_pier',sides={4:'ceiling'})
    for i in (907,915):
        for v in (349,355):
            X,Y=xy(i,v)
            visual(s,X-38,Y-8,163,X+38,Y+8,168,'tube')
            s.pools.append((X,Y,139,(72,84,97),315))
    s.look('远望谷 · 东平台跨门厅',947,389,91,196)

def terraces(s,x,y):
    podium(s)
    for j in (1,-1):
        f=Front(s,x,y,1 if j==1 else 0)
        f.pavement(-1088,-1536 if j>0 else -1750,1100,-961,'stone',4)
        if j<0:
            # A dark event screen facing the southwest drop-off court.
            for u in (566,810):f.post(u,-1505,0,188,21,'silver')
            f.box(499,-1529,86,877,-1498,277,'so_pier')
            f.skin(509,-1530,96,867,267,'black')
            f.pavement(409,-1630,952,-1420,'stone',6)
            prop(s,'bench','urban/bench001',*f.pt(760,-1582),6,180)
            prop(s,'bin','street/trashbin01',*f.pt(487,-1551),6)
            f.entrance('远望谷主馆西门',0,-1807)
        # Two recessed glazed returns behind the outer doors. The canopy
        # soffit above the street is continuous with the ring walkway.
        interior=Front(s,*f.pt(0,-960),f.f)
        for a,A in [(-701,-96),(96,701)]:
            interior.box(a,-8,5,A,0,153,'so_foyer',decor=True)
            interior.box(a,-11,5,A,0,29,'so_pier',decor=True)
            interior.box(a,-7,152,A,0,184,'so_pier',decor=True)
        for a in (-678,-435,-231,231,435,678):
            interior.box(a-7,-13,4,a+7,-7,184,'silver',decor=True)
        for a in (-254,254):
            f.light(a,-1137,ARENA_SOFFIT,boxed=True)
            prop(s,'bench','urban/bench001',*f.pt(a,-1014),4,0 if j>0 else 180)
        if j>0:
            # The gallery is a bridge over the ground entrance. Return
            # the curved curtain across the upper level only. The lower
            # opening and its projecting jambs stay fully usable.
            f.box(-156,-1378,169,156,-1330,196,'silver',top='so_pier')
            f.box(-156,-1396,159,156,-1324,169,'iron')
            f.light(0,-1371,159,boxed=True)
            f.box(-156,-1378,196,156,-1358,ARENA_SOFFIT,'so_foyer')
            f.box(-156,-1383,196,156,-1378,215,'so_pier')
            for u in (-78,0,78):
                f.box(u-3,-1381,215,u+3,-1378,ARENA_SOFFIT,'silver',decor=True).full=True
        else:
            f.box(-157,-1390,178,157,-1330,205,'silver')
            f.box(-194,-1410,174,194,-1356,183,'iron')
            f.light(0,-1371,174,boxed=True)

def arena(s,x,y,w,d):
    bowl(s,x,y)
    terraces(s,x,y)
    from .arena_entry import public_deck
    public_deck(s,x,y)
    for f in (Front(s,x,y,2),Front(s,x,y,3)):
        f.pavement(-1015,-1436,1015,-743,'so_pier',5)
        for u in (-825,823):
            f.light(u,-925,ARENA_SOFFIT,boxed=True)
            prop(s,'bench','urban/bench002',*f.pt(u,-824),5,(f.yaw+180)%360)
            prop(s,'litter','fairgrounds/garbage_pile02',*f.pt(u-77,-807),5)
        f.entrance('远望谷主馆'+('南' if f.f==2 else '北')+'门',0,-1592)
    s.group='invengo_plaza'
    for row in arena_envelope.PLAZAS:plaza(s,*row)
    s.look('远望谷 · 东立面及台阶',964,422,220)
    s.look('远望谷 · 东北喷泉',955,474,-126)
    s.look('远望谷 · 西南圆坪',834,337,32)

def _clean_annex(s,x,y,w,d):
    def keep(o):
        if o.group!='mus' or not getattr(o,'legacy',False):return True
        l,b,z,r,t,h=o.b
        # Remove the old compressed connector and short skylights. Retain
        # the internal door from the new museum foyer into the exhibition.
        return not (b>=y+480 and t>y+529 or z>=429)
    s.boxes[:]=[o for o in s.boxes if keep(o)]

def entrance_frame(f,title,half=125,z=152,inside=0,canopy=104):
    for j in (-1,1):
        f.post(half*j,inside,0,z,19,'iron')
        f.post((half+77)*j,inside-2,0,z,18,'silver')
        a,b=sorted((half*j,(half+77)*j))
        f.box(a,inside+2,3,b,inside+8,z-10,'so_foyer')
        f.box(a,inside-4,32,b,inside+2,36,'silver',decor=True)
    f.box(-half,inside-5,z-33,half,inside+11,z,'so_foyer')
    f.box(-half-95,inside-canopy,z,half+95,inside+28,z+8,'iron')
    for j in (-1,1):f.light(112*j,inside-45,z)
    if title:f.entrance(title,0,inside-170)

def _lanterns(s,L,B,R,T):
    """Eight bowed strips with narrow sheet-metal ribs and opaque ends."""
    mid=(B+T)//2
    span=(T-B)//2-131
    for u in range(-7,8,2):
        X=(L+R)//2+u*167
        visual(s,X-64,mid-span-5,448,X+64,mid+span+5,453,'iron')
        def p(j,off,z=None):
            return X+off,mid+round(j*span/3),round(484-27*(j/3)**2) if z is None else z
        for j in range(-3,3):
            s.facet((p(j,-54),p(j+1,-54),p(j+1,54),p(j,54)),'glazing')
            for k in (-54,54):
                q=(p(j,k),p(j+1,k),p(j+1,k,453),p(j,k,453))
                s.facet(q if k>0 else q[::-1],'silver')
        for j in (-3,3):
            q=(p(j,-54),p(j,54),p(j,54,453),p(j,-54,453))
            s.facet(q if j<0 else q[::-1],'silver')
        for j in (-2,0,2):
            _,y,z=p(j,0)
            visual(s,X-58,y-3,453,X+58,y+3,z+4,'silver')

def annex(s,x,y,w,d):
    """Eight roof lanterns. The museum has a glazed eastern return with
    an offset visitor entrance and its own foyer before the old galleries."""
    s.adjust('mus',_clean_annex)
    name='远望谷副馆'
    L,B,R,T=ext(869,299,938,327)
    l,b,r,t=x-w//2,y-d//2,x+w//2,y+d//2
    s.site(name,869,299,938,327,488)
    s.site(name,900,327,938,347,386)
    s.shell(name,*uv(l,b),*uv(r,t),410,'so_foyer')
    # Open spaces to either side of the former facade are sheltered. Keep
    # one horizontal passage from the south door and a wider leg to the east.
    s.box(L,B,0,l-2,T,431,'so_fins',sides={0:'so_fold',1:'inside'},structural=True)
    for j in (-1,1):
        f=Front(s,x,T if j>0 else B,3 if j>0 else 2)
        lo,hi=(x-R,x-L) if j>0 else (L-x,R-x)
        f.pavement(lo,0,hi,192,'stone',5)
        if j>0:
            f.box(144,0,0,hi,22,410,'so_foyer')
            f.box(lo,0,155,hi,22,410,'so_fins')
        else:
            for a,A in [(lo,-129),(129,hi)]:
                f.box(a,0,0,A,20,174,'so_foyer')
            f.box(lo,0,174,hi,22,410,'so_fins')
            entrance_frame(f,'副馆南侧通道',122,146,0,62)
        f.box(lo,-7,147,hi,16,176,'so_pier')
        for u in (-827,-498,501,839):
            f.light(u,96,410,abs(u)>660)
    s.box(L-4,B-6,430,R+4,T+6,448,'so_pier',sides={4:'ceiling',5:'so_rib'})
    # Reuse the playable hall ceiling. Cover the narrow border around it.
    for a,c,A,C in [(l-2,B,R,b),(l-2,t,R,T),(r,b,R,t)]:
        s.box(a,c,410,A,C,430,'ceiling')
    _lanterns(s,L,B,R,T)
    # Through foyer. The north bridge lands east of centre on the main hall.
    U,V=xy(900,347)
    s.pave(U,T,0,R,V,5,'stone')
    s.pave(r,b,0,R,t,5,'tile')
    s.box(U,T,199,R,V,366,'so_fins',sides={4:'ceiling'})
    s.box(U-7,T-6,366,R+5,V+7,386,'so_pier',sides={5:'so_rib'})
    s.box(U,T,0,U+22,V,199,'so_foyer',structural=True)
    x_n=911*48
    for a,A in [(U,x_n-139),(x_n+139,R)]:
        s.box(a,V-20,0,A,V,199,'so_foyer',structural=True)
    entrance_frame(Front(s,x_n,V,3),'副馆北连廊',133,164)
    for a in (x_n-221,x_n+221,R-333):
        for c in (T+204,V-201):
            s.box(a-18,c-18,5,a+18,c+18,199,'so_pier',structural=True)
            visual(s,a-21,c-21,5,a+21,c+21,35,'iron')
    # Red lettering is mounted above the facade on a visible truss.
    # In the photograph the entry is right of the chequered window front.
    Y=329*48
    f=Front(s,R,Y,1)
    f.box(B-Y,0,186,T-Y,25,430,'so_foyer')
    for a,A in [(B-Y,-118),(118,V-Y)]:
        f.box(a,0,0,A,21,148,'so_foyer')
        f.skin(a,-1,11,A,144,'so_exhibit')
        f.box(a,-5,0,A,2,11,'so_pier',decor=True)
    f.box(B-Y,-8,148,V-Y,22,199,'so_pier')
    for a in (B-Y+63,V-Y-64):
        f.box(a-43,-12,0,a+43,36,184,'so_pier')
    for j in (-1,1):
        f.box(j*99-29,-37,0,j*99+29,39,148,'so_pier')
        f.box(j*69-3,-9,5,j*69+3,8,126,'iron')
    f.box(-74,-14,104,74,13,139,'iron')
    f.skin(-70,-15,108,70,138,'so_header')
    f.box(-149,-67,140,149,14,166,'so_pier')
    for a,b in [(91,91),(104,73),(90,55)]:
        f.box(a-10,-39,b-5,a+10,-37,b+5,'nic_bronze',decor=True)
    f.light(-43,-48,140)
    f.light(43,-48,140)
    f.entrance('西安电子科技大学博物馆',0,-169)
    f.skin(-1230,55,434,-143,701,'scare_so_museum')
    f.pavement(B-Y,-673,240,0,'so_walk',5)
    f.pavement(240,-230,V-Y,0,'so_walk',5)
    f.pavement(-156,-107,156,1,'so_pier',7)
    for a in (-1123,-832,-535,-183,168):
        f.box(a-3,-656,5,a+3,0,6,'iron',decor=True)
    for v in (-122,-478):
        f.box(B-Y,v,5,192,v+5,6,'stone',decor=True)
    for u in (-675,84):
        X,Y=f.pt(u,-286)
        s.skin(X-14,Y-14,5,X+14,Y+14,7,'so_cap',(5,),'fit')
    # Low handrail along the western return of the door recess.
    for u in (-349,-285,-221,-157):
        f.box(u-2,-87,5,u+2,-83,39,'silver')
    for h in (18,28,38):
        f.box(-349,-87,h,-157,-83,h+2,'silver',decor=True)
    for a in range(-1318,-134,76):
        f.box(a,-23,199,a+56,0,432,'so_fold','so_perforated',decor=True)
    for a in (-1138,-844,-479,-199):
        f.box(a,130,5,a+28,158,410,'so_pier')
        f.light(a+64,195,410)
    # Staff counter, ticket check and changing display cases in the new lobby.
    s.tier=2
    desk=Front(s,r+130,Y-244,1)
    desk.kiosk(0,0,5)
    desk.glow(0,-90,142,351,(103,81,56))
    for a in (-1148,-913,-606):
        f.box(a-76,26,5,a+76,49,58,'birch')
        f.box(a-74,31,58,a+74,48,142,'iron',decor=True)
        f.skin(a-69,49,63,a+69,138,'exh'+str((-a//300)%3),reverse=True)
    for a in (0,181,352):
        prop(s,'bench','urban/bench001',U+63,T+281+a,5)
    for a in (U+251,x_n,x_n+491,R-204):
        s.pools.append((a,V-352,142,(80,92,103),367))
    prop(s,'bin','street/trashbin01',r+286,b+68,5)
    prop(s,'opencase','waterfront/suitcase_open',r+117,t-164,5,24)
    s.tier=0
    s.look('副馆 · 展馆东入口',966,315,172)
    s.look('博物馆 · 东门与主馆阶梯',949,323,124)
    s.look('副馆 · 北连廊',912,352,-96)

def _quiet_pool(s,x,y,w,d):
    # Old exterior nameboards now face the changing rooms and inner corridor.
    old_basin=set()
    for o in s.boxes:
        if o.group=='swim' and getattr(o,'legacy',False):
            for j,m in enumerate(o.mats):
                if m in ('xdu/name_swim','xdu/side_swim'):o.mats[j]='xdu/so_foyer'
                if m=='xdu/gold':o.mats[j]='xdu/so_fold'
            # Replace only the old compressed basin, starting blocks and deck
            # furniture. Leave the stepped gallery and both stair flights intact.
            l,b,z,r,t,h=o.b
            if o.part=='swim' and (z,h) in ((6,7),(6,17),(17,19),(17,40),
                                             (40,46),(17,50),(17,134)):
                old_basin.add(id(o))
            if o.part=='@remnants' and (z,h)==(17,18):
                o.b=(l,b,7,r,t,8)
    s.boxes[:]=[o for o in s.boxes if id(o) not in old_basin]
    for p in s.props:
        if p.get('_group')=='swim' and p.get('_legacy') and p['kind']=='chair':
            if p['origin'][2]==17:p['origin'][1]=y+594
    for points,groups in ((s.points,s.point_groups),(s.waypoints,s.way_groups)):
        for i,q in enumerate(points):
            if groups.get(q)=='swim' and q[2]==y+431:
                new=q[:2]+(y+566,)+q[3:]
                if points is s.points and len(new)==4:new+= (17,)
                points[i]=new
                groups[new]=groups.pop(q)
    for key,goal in s.original_goals.values():
        if key=='swim' and goal['code']=='swimHall':
            for pos in ('pos','second'):goal[pos][1]=y+566
    s.tier=2
    south,north=y-404,y+521
    left,right=x-925,x+925
    s.box(left,south,6,right,north,7,'swimlanes',mode='fit',structural=True)
    for a,b,A,B in [(x-1210,south,left,north),(right,south,x+1210,north),
                    (x-1210,y-672,x+1210,south),(x-1210,north,x+1210,y+672)]:
        s.pave(a,b,6,A,B,17,'tile')
    for j in (-1,1):
        c=south-4 if j<0 else north+4
        visual(s,left,c-4,17,right,c+4,18,'silver')
        prop(s,'ladder','urban/pool_ladder001',x-j*681,c,17,90*j)
        a=x+j*701
        s.box(a-185,y+615,17,a+185,y+657,126,'iron',sides={2:'locker'},mode='fit').full=True
        for off in (-71,61):
            s.prop('bench','models/props/de_train/lockerbench.mdl',a+off,y+563,17,-90)
        for lane in range(10):
            u=x+j*956
            v=round(south+(lane+.5)*92.5)
            # Two dismounted lane-end pads keep the cross-aisle open.
            z=20 if abs(v-y)<120 else 40
            s.box(u-13,v-13,17,u+13,v+13,z,'silver',structural=True)
            s.box(u-22,v-21,z,u+22,v+21,z+5,'iron',structural=True)
    s.tier=0

def _pool_roof(s,L,B,R,T):
    """Low hip, valley fascia, clear north slice and shallow service penthouse."""
    z,h=626,744
    rect=[(L,B,z),(R,B,z),(R,T,z),(L,T,z)]
    small=[(L+633,B+601,h),(R-633,B+601,h),(R-633,T-601,h),(L+633,T-601,h)]
    for i in range(4):
        j=(i+1)%4
        s.facet((rect[i],small[i],small[j],rect[j]),'so_rib')
    s.facet(small[::-1],'so_rib')
    for j in (-1,1):
        x0=(L+R)//2+j*682
        visual(s,x0-182,T-231,614,x0+182,T-92,708,'so_pier',
               sides={3:'nic_screen',5:'so_rib'})

def _training(s,a,b):
    # 25 m training basin. The main pool is left clear of this new wing.
    s.box(a-456,b-456,5,a+456,b+456,7,'so_learn',mode='fit',structural=True)
    for j in (-1,1):
        for k in (0,1):
            f=Front(s,a,b,2*k+int(j>0))
            f.box(-463,-468,5,463,-451,11,'silver')
        # Flush training deck: the low-water reference shows uninterrupted
        # tile, recessed gutters and a return rail instead of launch plinths.
        for i in range(-2,3):
            v=b+j*554
            prop(s,'chair','interiors/foldingchair',a+i*98,v,5,-90*j+i*6)
        f=Front(s,a,b,2+int(j>0))
        for u in (-340,340):
            f.box(u-16,-525,6,u+16,-503,528,'so_pier')
            f.box(u-48,-517,186,u+48,-501,208,'silver',decor=True)
    for i in (-390,0,390):
        visual(s,a+i-14,b-694,488,a+i+14,b+694,538,'iron')
        for j in (-1,1):
            V=b+j*249
            visual(s,a+i-8,V-143,481,a+i+8,V+143,488,'tube')
            s.pools.append((a+i,V,319,(59,94,106),510))

def _changing(s,f):
    # Two offset rows of lockers, divided shower bays and a wet return lane.
    # f faces the outer wall, so its positive offsets point towards the pool.
    for a,b in [(-1196,-830),(-628,-312),(304,668),(858,1160)]:
        f.box(a,380,4,b,394,187,'tile')
        f.box(a,26,5,b,64,98,'iron','locker',side=f.f^1)
        if a in (-1196,858):
            for u in (a+95,a+227):
                s.prop('bench','models/props/de_train/lockerbench.mdl',*f.pt(u,143),5,-90)
            f.box(a+33,136,5,a+289,150,26,HIDE)
        else:f.box(a+33,126,5,b-36,159,25,'wood')
        f.light((a+b)//2,253,190)
    for a in (-798,808):
        f.box(a-12,206,5,a+12,412,191,'tile')
    for a in (-1229,-256,254,1200):
        f.box(a-7,32,5,a+7,201,179,'tile')
        f.box(a-8,25,179,a+8,213,190,'silver',decor=True)
    for a in (-506,430):
        for i in range(3):
            u=a+i*50
            f.box(u-3,367,28,u+3,379,104,'silver',decor=True)
            f.box(u-6,353,103,u+6,377,109,'iron',decor=True)
            f.box(u-4,345,99,u+4,355,105,'silver',decor=True)
    f.glow(61,249,141,439,(53,77,84))
    f.glow(-858,289,138,428,(63,89,93))
    prop(s,'opencase','waterfront/suitcase_open',*f.pt(450,186),5,55)
    prop(s,'luggage','unique/airport/luggage2',*f.pt(-1023,203),5,21)
    prop(s,'litter','fairgrounds/garbage_pile01',*f.pt(1047,341),5,77)

def _curtain(s,f,lo,hi):
    """High bronze screens project over a setback band of glass. Their
    folded soffits slope down to the mullions behind the outer edge."""
    west=f.f==0
    depth=62 if west else 42
    n=round((hi-lo)/(96 if west else 105))
    def pt(a,d,h):return (*f.pt(a,-d),h)
    for j in range(n):
        a=lo+round((hi-lo)*j/n)
        A=lo+round((hi-lo)*(j+1)/n)
        if f.f==3 and a<-182 and A>-537:continue
        l=a+13
        r=A-15
        # Hoods over the main lobby return reveal a deeper clerestory.
        # The 196-HU gallery turns the corner. Its diagonal north end
        # also passes under the first bay of the north folding screen.
        over_walk=f.f==1 or (f.f==3 and j==0)
        bottom=287 if over_walk else 179
        h=bottom+12+round(max(0,1-abs((l+r)/2)/(798 if west else 529))*(69 if west else 26))
        f.box(l,-depth,h,r,-3,620,'so_fold',decor=True)
        s.facet((pt(l,depth,h),pt(r,depth,h),pt(r,5,bottom),pt(l,5,bottom)),'so_pier')
        for u in (l,r):
            p=(pt(u,depth,h),pt(u,5,h),pt(u,5,bottom))
            s.facet(p if u==r else p[::-1],'silver')
        if west or f.f==1:
            s.tier=1
            f.box(l,-depth-6,h,r,-depth+3,h+10,'silver',decor=True)
            f.box(l,-depth-6,h+12,l+9,-depth+4,623,'nic_bronze',decor=True)
            s.tier=0
    f.box(lo,-depth-7,619,hi,-5,630,'so_rib',decor=True)
    f.box(lo,-depth-6,165,hi,-4,179,'so_pier',decor=True)
    if west:
        f.skin(-1125,-depth-11,418,-54,590,'scare_so_pool')
        for u in (-218,218):
            f.box(u-12,-143,119,u+12,-4,134,'silver',decor=True)
            rod(s,(*f.pt(u,-132),134),(*f.pt(u,-7),166),3,'iron')
        for u in (-745,-398,315,692):
            f.light(u,-30,165)
        f.pavement(-814,-186,752,-2,'so_walk',5)

def _gallery(s):
    """The campus GIS shows a narrow upper walk with a skew crossing.
    The lower passage on Y295.5 and the museum door remain unobstructed."""
    title='终南东廊'
    z=196
    def deck(l,b,r,t):
        A,B,C,D=ext(l,b,r,t)
        s.box(A,B,169,C,D,z,'so_fold',sides={4:'ceiling',5:'so_walk'},structural=True)
        s.site(title,l,b,r,t,z,z=169)
    def rail(l,b,r,t,m='so_pier'):
        a,b,c,d=ext(l,b,r,t)
        s.box(a-6,b-6,z,c+6,d+6,236,m,structural=True)
        visual(s,a-8,b-8,236,c+8,d+8,240,'silver')
    deck(944,280,954.5,285)
    deck(944,285,949,290)
    deck(938,300,943,347)
    rail(944,280,944,290)
    rail(944,280,949.9,280)
    rail(954.5,280,954.5,285)
    rail(949,285,954.5,285)
    rail(949,285,949,290)
    rail(938,300,938,347)
    rail(943,300,943,347)
    A,B,C,D=xy(944,290),xy(949,290),xy(943,300),xy(938,300)
    shaped(s,(A,B,C,D),169,z)
    s.facet([(*p,z) for p in (D,C,B,A)],'so_walk')
    s.facet([(*p,169) for p in (A,B,C,D)],'ceiling')
    s.site(title,938,290,949,300,z,z=169)
    voids=[ext(938,280,944,290),ext(949,285,954.5,290),ext(943,300,954.5,347)]
    for side in (0,1):
        x=(944+side*5)*48
        def P(i):return x-i*24,(290*48+i*40)
        for i in range(12):
            a,b=P(i)
            c,d=P(i+1)
            beam(s,(a,b),(c,d),12,z,236,extra=1)
            if side==0 and i<11:voids.append((938*48,b,a,d))
            if side==1:voids.append((c,b,954.5*48,d))
        for h,H,m in ((169,193,'so_fold'),(193,211,'nic_bronze'),
                      (211,236,'so_blueglass'),(236,240,'silver')):
            q=((*P(0),H),(*P(12),H),(*P(12),h),(*P(0),h))
            s.facet(q if side else q[::-1],m)
            if h>=193:s.facet(q[::-1] if side else q,m)
        rod(s,(*P(0),238),(*P(12),238),6,'silver')
    # The handrail fascia and canopy step out on the museum door axis.
    f=Front(s,*xy(943,329),1)
    f.box(-1440,-7,152,864,12,196,'so_pier')
    f.box(-149,-31,140,149,27,204,'so_pier')
    f.skin(-147,-32,141,147,203,'so_marquee')
    for a in (-1349,-608,405):
        f.box(a-19,7,5,a+19,35,169,'so_pier')
    for a in (-1206,-742,-286,0,178,623):
        f.light(a,116,169)
    for x,y in ((948,282),(946,288),(939,304)):
        X,Y=xy(x,y)
        s.box(X-14,Y-14,0,X+14,Y+14,169,'so_pier',structural=True)
    # Straight narrow external stair. Keep X947.5 at Y265 clear below it.
    x,b=xy(952,269.5)
    for i in range(14):
        y=b+i*36
        s.pave(x-96,y,0,x+96,y+36,(i+1)*14,'so_pier',sides={5:'stone'})
    for j in (-1,1):
        a=x+103*j
        for i in range(0,14,2):
            y=b+i*36
            s.box(a-7,y,0,a+7,y+72,14*(i+2)+24,'so_fold',structural=True)
        rod(s,(a,b,69),(a,b+504,252),5,'silver')
        rod(s,(a,b,43),(a,b+504,226),11,'so_pier')
        for i in range(5):
            y=b+i*125
            visual(s,a-3,y,34+i*46,a+3,y+5,69+i*46,'silver')
    s.site(title,949.7,269.5,954.3,280,z)
    s.upper.append(dict(bounds=ext(938,280,954.5,347),z=z,voids=voids,outdoor=True,
        stairs=[(x,b,0,1,192,14,36,14)],_group=s.group,_tier=0))
    s.entrance('终南游泳馆东阶',952,267.5,90)
    s.look('终南游泳馆 · 斜向过街连桥',946.75,288,111,z)

def natatorium(s,x,y,w,d):
    s.adjust('swim',_quiet_pool)
    name='终南游泳馆'
    L,B,R,T=ext(862,239,944,292)
    l,b,r,t=x-w//2,y-d//2,x+w//2,y+d//2
    s.site(name,862,239,944,292,744)
    s.shell(name,862.6,239.6,943.4,291.4,538,'so_foyer')
    _pool_roof(s,L,B,R,T)
    # Structural inner roof; deck around the old, separately accessible
    # competition hall. Keep the old upper stairs clear all the way to 3F.
    s.box(L,B,538,R,T,626,'so_fold',sides={4:'ceiling'})
    for a,c,A,C in [(L,B,r,b),(L,t,r,T),(L,b,l,t),(r,B,R,T)]:
        s.pave(a,c,0,A,C,5,'tile')
    for a,c,A,C in ((L,b,l,t),(L,B,r,b),(L,t,r,T)):
        s.box(a,c,190,A,C,535,'so_foyer',sides={4:'ceiling'})
    # Western wall: bronze folding screen over a recessed dark lobby.
    # Stair and changing rooms remain below the closely spaced vertical fins.
    for i,(u,v) in enumerate([(L,259*48),(R,y),(x,B),(x,T)]):
        f=Front(s,u,v,i)
        lo,hi=[(v-T,v-B),(B-v,T-v),(L-u,R-u),(u-R,u-L)][i]
        f.box(lo,-4,178,hi,25,624,'so_foyer')
        f.box(lo,-10,162,hi,21,179,'so_pier')
        for a,A in ((lo,-123),(123,hi)):
            f.box(a,0,0,A,24,164,'so_foyer')
            f.box(a,-4,0,A,3,18,'so_pier')
        _curtain(s,f,lo,hi)
        if i==3:
            f.box(-537,-36,169,-182,-4,631,'so_foyer',decor=True)
        if i in (0,1):
            f.box(299,-75,111,hi-11,-1,146,'so_pier')
            f.box(300,-43,88,hi-12,2,111,'so_foyer')
        entrance_frame(f,('终南游泳馆西厅','训练池东侧','泳馆南侧通道','泳馆北侧通道')[i],
                       107,134,0,125 if i==0 else 76)
        f.pavement(-237,-103,237,0,'so_pier',6)
    s.tier=2
    _training(s,931*48,y)
    for i in (2,3):_changing(s,Front(s,x,B if i==2 else T,i))
    F=Front(s,L,259*48,0)
    for a in (-554,-285,-54,236,466):
        F.light(a,101,190)
    F.kiosk(-631,55,5)
    F.glow(-421,124,115,303,(87,104,98))
    for a in (282,470):
        F.box(a-81,32,5,a+81,67,115,'iron','keybank',side=1)
        prop(s,'bench','urban/bench001',*F.pt(a,115),5)
    for j in (-1,1):
        for u in (-401,175,626):
            v=y+j*752
            s.box(r+573+u,v-18,5,r+613+u,v+18,538,'so_pier',structural=True)
        # Equipment rooms along the short ends. A broad path passes the wall.
        v=y+j*911
        s.box(r+117,v-41,5,R-124,v+41,199,'tile',sides={2:'locker',3:'locker'})
        for u in (r+326,r+968):
            prop(s,'bench','urban/bench001',u,v-j*111,5,-90*j)
    prop(s,'cart','equipment/cart_utility_01',r+118,y-448,5,64)
    prop(s,'fountain','interiors/drinking_fountain',r+16,y+221,5,0)
    for j in (-1,1):
        prop(s,'ladder','urban/pool_ladder001',931*48+j*314,y+j*457,9,90*j)
    s.tier=0
    _gallery(s)
    s.look('终南游泳馆 · 西侧入口',846,237,48)
    s.look('终南游泳馆 · 训练池',941,274,-136)
    s.look('终南游泳馆 · 南侧更衣间',886,243,12)

def _hoop(s,x,y,side,colour):
    f=Front(s,x,y,3 if side==1 else 2)
    f.box(-16,-20,5,16,21,19,'so_pier')
    f.box(-6,-5,17,6,5,101,colour)
    s.tier=1
    f.box(-4,3,96,4,28,108,colour,decor=True)
    f.box(-4,25,104,4,56,119,colour,decor=True)
    f.box(-34,55,112,34,59,152,'iron','so_board',side=f.f^1,decor=True)
    f.box(-4,55,114,4,64,118,'red',decor=True)
    a,b=f.pt(0,73)
    _,span=ring(s,a,b,8)
    for i in range(8):
        span(i,9.7,117,9.7,115,'red')
        span(i,8.1,117,9.7,117,'red')
    s.skin(a-9,b,100,a+9,b+1,115,'scare_so_net',(2,),'fit')
    s.skin(a,b-9,100,a+1,b+9,115,'scare_so_net',(1,),'fit')
    s.tier=0

def basketball(s):
    s.group='invengo_park'
    L,B,R,T=ext(799,240,844,318)
    s.pave(L,B,0,R,T,4,'so_court_base')
    for u in (808,822,836):
        X=u*48
        for a,b,m,shade in [(241,265,'so_blue','blue'),(269,279.5,'so_half','sage'),
                            (280,295,'so_court','sage'),(295.5,317.5,'so_court','sage')]:
            l,Y,r,V=ext(u-6.1,a,u+6.1,b)
            s.skin(l,Y,4,r,V,5,m,(5,),'fit')
            _hoop(s,X,V-7,1,shade)
            if m!='so_half':_hoop(s,X,Y+7,-1,shade)
    def fence(l,b,r,t):
        X,Y,U,V=ext(l,b,r,t)
        i=0 if X==U else 2
        s.box(X-3,Y-3,0,U+3,V+3,188,HIDE,sides={i:'scare_so_mesh'},structural=True)
        visual(s,X-3,Y-3,188,U+3,V+3,193,'sage')
        for a,b in ((X,Y),(U,V)):
            s.box(a-5,b-5,0,a+5,b+5,199,'sage',structural=True)
    for u in (799,844):
        for b,t in [(240,251),(255,278),(282,302),(306,318)]:fence(u,b,u,t)
    for v in (240,267,318):
        for l,r in [(799,812),(817,830),(834,844)]:fence(l,v,r,v)
    for u in (801,842):
        for v in (246,264,275,297,311):
            prop(s,'bench','urban/bench001',*xy(u,v),4,0 if u==801 else 180)
            if v==264:prop(s,'bin','street/trashbin01',*xy(u,v-2),4)
        for v in (242,269,315):
            a,b=xy(u,v)
            s.box(a-6,b-6,4,a+6,b+6,412,'silver',structural=True)
            for i in (-1,1):
                visual(s,a-8,b+14*i-13,400,a+8,b+14*i+13,413,'iron')
                visual(s,a-8,b+14*i-11,398,a+8,b+14*i+11,400,'tube')
            s.pools.append((a,b,356,(50,72,87),562))
    s.entrance('篮球公园东北口',846,304,180)
    s.entrance('篮球公园西侧',797,280,0)
    s.entrance('篮球公园北侧',814.5,321,-90)
    s.look('篮球公园 · 分色场地',844.5,254,153)

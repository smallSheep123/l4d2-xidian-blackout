"""Fragments of campus life seen through the fences on the two longest approaches.

Coordinates identify real fence ends in the uncut layout. The contents of
the closed yards and work lights are fictional. Each intervention replaces
only part of one panel and keeps the exact oblique barrier collision. At
the conference centre the reverse sides face newly walkable planting beds.
"""
from math import atan2, degrees, hypot, sin, tau
from .lakeside import _Frame
from .estate import _frame, _front, _cloth
from .planar import shaped

# Endpoint, panel length, centre along the run and width of the inset.
# The last two fields are the installation and which side carries its light.
PERIMETER = {
    3: {
        (37558,13552): (2801, 538, 904, 'blind', 1),
        (37619,16061): (2561, 633, 858, 'plant', -1),
        (37559,17325): (2090, 1718, 658, 'props', 1),
        (35935,16926): (4335, 1504, 1350, 'school', 1),
        (29467,16331): (5996, 283, 498, 'wash', -1),
    },
    4: {
        (21791,2950):  (3833, 2810, 652, 'waiting', 1),
    },
}


class _Yard(_Frame):
    """Use a common basis for the parallel sides of the iron bars.

    The compiler snaps every point to four decimal places. A shared 0.001
    tangent with 0.1-unit local positions keeps all these planes parallel at
    that precision, instead of producing an extra UV matrix per upright.
    The largest deviation at the two end posts is less than half a unit.
    """
    def __init__(self,s,x,y,angle):
        super().__init__(s,x,y,angle)
        self.u,self.v=round(self.u,3),round(self.v,3)

    def pt(self,u,v,z=0):
        return super().pt(round(u,1),round(v,1),z)


def _yard_equipment(f,key):
    """Cover the actual fittings from behind. Leave gaps under the clothes
    line, past the notice board and under the high roof unobstructed."""
    if f.s.chapter!=3:return
    def body(l,b,r,t,h):
        shaped(f.s,[f.pt(u,v)[:2] for u,v in ((l,b),(r,b),(r,t),(l,t))],0,h)
    if key=='blind':
        for x in (-208,212):body(x-4,-49,x+4,-41,151)
    elif key=='props':
        # The trestles have open ends and a cross-braced front.
        for x in (-139,0,139):body(x-4,-102,x+4,-25,219)
        body(-136,-37,136,-19,139)
    elif key=='school':
        body(-205,-101,205,-84,120)
    elif key=='plant':
        body(-113,-96,113,-39,127)
    elif key=='wash':
        body(-134,-98,134,-83,84)
        body(-131,-83,131,-38,44)


def _wall(f, w, key):
    """Inset masonry, parapets, alternating open sections and steel channels."""
    lo = key in ('waiting','shop','school','plant','wash')
    h = 23 if lo else 55 if key in ('chain','pipe') else 38
    base = ('brick' if key in ('school','wash','chain','shop') else
            'rd_cast' if key in ('pipe','plant','props') else 'rd_bed')
    bays=max(2,round(2*w/210))
    step=2*w/bays
    for j in range(bays):
        a,b=j*step-w,(j+1)*step-w
        f.box(a,-4.5,0,b,4.5,h,base)
        f.box(a,-5,h,b,5,h+3,'rd_nose','rd_granite')
        f.box(a,-2,119,b,2,124,'iron','wr_zinc')
        f.box(a,-1.8,h+10,b,1.8,h+13,'iron')
        t=a+6
        if key in ('pipe','props','chain') and (j==0 or j==bays-1):
            _front(f,t,0,h+3,b-6,119,'scare_rd_wire')
        else:
            n=max(7,round(step/(18 if not lo else 23)))
            for k in range(1,n):
                x=a+step*k/n
                f.box(x-1.27,-1.31,h+3,x+1.27,1.31,119,'iron')
            if key in ('wash','school','chain','blind'):
                f.box(a,-1.8,104,b,1.8,107,'wr_zinc')
    for j in range(bays+1):
        u=j*step-w
        big=j in (0,bays)
        d=8 if big else 4
        f.box(u-d,-5,h+3,u+d,5,126,base if big else 'iron')
        f.box(u-d-1,-5.4,126,u+d+1,5.4,130,'wr_zinc','rd_nose')


def _shelter(f,key):
    """A waiting bench, repair booth or boarded-up message rack."""
    school=key=='school'
    shop=key=='shop'
    w=202 if school else 167 if shop else 218
    # Sloping corrugated sheets, independent returns, ridge battens and braces.
    f.box(-w-10,-114,0,w+10,-16,6,'rd_cast','rd_walk')
    for x in (-w,0,w):
        f.box(x-7,-105,6,x+7,-91,16,'rd_nose')
        f.box(x-3,-101,16,x+3,-95,139,'wr_zinc')
        f.bar((x,-96,98),(x,-41,148),2.1,'iron')
        f.bar((x,-113,136),(x,-10,153),3.1,'iron')
    for y,z in ((-114,136),(-59,145),(-10,153)):
        f.box(-w-7,y-1.6,z-4,w+7,y+1.6,z,'wr_zinc')
    for i in range(6):
        x=-w-9+i*(2*w+18)/6
        e=x+(2*w+18)/6
        a,b=(-18,132) if i==1 and shop else (-8,156)
        p=[f.pt(x,-117,138),f.pt(x,a,b),f.pt(e,a,b),f.pt(e,-117,138)]
        t=[(x,y,z+2.8) for x,y,z in p]
        f.s.facet(t,'so_blue_roof' if not shop else 'wr_zinc')
        f.s.facet(p[::-1],'so_rib')
        for k in range(4):
            if k in (1,3) and not (i in (0,5) or (shop and i<3)):continue
            if (k==1 and i==5) or (k==3 and i==0):continue
            f.s.facet([p[k-1],p[k],t[k],t[k-1]],'wr_zinc')
    # Ceiling strip under one of the working sheets.
    x=w*.54
    f.box(x-42,-59,139,x+42,-49,143,'iron')
    f.box(x-38,-57,136,x+38,-51,139,'tube')
    f.s.pools.append((*f.pt(x,-42,127),(91,102,99) if school else (138,111,77),330))
    for j in (-1,1):
        x=j*w*.5
        e=w*.5-8
        if school:
            f.box(x-e,-94,46,x+e,-88,120,'iron')
            f.box(x-e+4,-88,50,x+e-4,-86,116,'ws_seagreen')
            f.box(x-e,-89,44,x+e,-77,47,'wr_zinc')
            for i in range(5):
                u=x+(i-2)*34+j*4
                lo=57+3*((i-j)%3)
                if (i==2 and j==1) or (i==0 and j==-1):continue
                f.box(u-14,-86,lo,u+14,-85.1,lo+42,'paper')
                _front(f,u-13,-84.92,lo+1,u+13,lo+41,'scare_cp_memo')
            if j==1:
                f.bar((x-e+2,-81,48),(x+e-4,-81,109),4.8,'wr_oak')
                f.bar((x-54,-76,108),(x+62,-76,44),3.7,'wr_oak')
        elif shop:
            f.box(x-e,-94,6,x+e,-89,116,'wr_skirt')
            f.box(x-e,-90,8,x+e,-87,105,'so_rib')
            f.box(x-e,-89,13,x+e,-84,17,'iron')
            for k in (0,1):
                u=x+j*(20+k*13)
                f.bar((u-22,-79,24),(u+13,-79,83),3.1,'wr_oak')
            if j<0:
                f.box(x-e,-88,39,x+e,-39,45,'iron','wr_oak')
                for u in (x-e+8,x+e-8):
                    f.box(u-3,-47,6,u+3,-41,39,'wr_zinc')
                for i in range(4):
                    v=x-e+11+29*i
                    f.box(v,-78,45,v+24,-53,56+(i%3)*5,'wr_oak','wc_metal')
            else:
                for i in range(3):
                    u=x+(i-1)*39
                    f.lathe(u,-48,6,[(0,16,'rb_gasket'),(3,17,'iron'),
                        (35,17,'ws_seagreen'),(39,17,'wr_zinc'),(40,15,'iron')],8,vertical=True)
        else:
            f.box(x-e,-97,28,x+e,-90,119,'ws_seagreen' if j==1 else 'so_rib')
            for u in (x-e+28,x+e-28):
                f.box(u-3,-84,6,u+3,-58,23,'rd_cast')
                f.bar((u,-81,20),(u,-89,53),2.6,'iron')
            for v in (-84,-76,-68,-60):
                f.box(x-e,v,23,x+e,v+7,26,'wr_oak')
            for z in (35,44):
                f.box(x-e,-88,z,x+e,-85,z+7,'wr_oak')
            if j<0:
                f.box(x+18,-79,26,x+50,-63,49,'rb_housing')
                for u in (x+23,x+43):f.box(u,-80,26,u+2,-62,49,'iron')
                f.bar((x+29,-72,51),(x+39,-72,51),1.6,'iron')

def _service(f,key):
    # Cross-braced steel cages, visible isolator boxes, or a row of taps.
    L=f.box
    L(-141,-105,0,141,-15,6,'rd_cast','rd_nose')
    if key=='plant':
        L(-121,-101,6,121,-35,15,'rd_bed','rd_cast')
        for j in (-1,1):
            x=j*58
            L(x-55,-96,15,x+55,-42,122,'wc_metal')
            L(x-55,-96,122,x+55,-39,127,'iron','wr_zinc')
            for i in (-1,1):
                u=x+26*i
                L(u-25,-42,19,u+25,-39,118,'ws_seagreen')
                for z in (26,34,93,101,109):
                    L(u-18,-39,z,u+18,-37,z+3,'iron')
                L(x+6*i-1,-39,56,x+6*i+1,-35,71,'wr_zinc')
        for v in (-81,-60):
            f.bar((-32,v,128),(78,v,128),2,'iron')
        for u in (-74,-37,0,37,74):
            f.bar((u,-67,127),(u,-67,149),3,'iron')
            for z in (131,137,143):
                L(u-5,-72,z,u+5,-62,z+3,'wr_zinc')
        f.bar((-74,-67,148),(74,-67,148),2,'iron')
    elif key=='pipe':
        for x in (-106,0,106):
            L(x-8,-79,6,x+8,-38,22,'rd_nose')
            L(x-3,-65,22,x+3,-58,150,'iron')
            for z in (81,123):
                L(x-3,-63,z-14,x+3,-29,z-10,'wr_zinc')
        for z in (81,123):
            f.bar((-132,-43,z),(132,-43,z),10,'wc_metal',10)
            for x in (-111,-65,47,105):
                f.bar((x,-43,z),(x+5,-43,z),12,'iron',8)
        for x in (-132,132):
            f.bar((x,-43,123),(x,-43,81),10,'wc_metal',10)
        L(-39,-76,12,39,-44,58,'wc_metal')
        for j in range(6):L(-30,-44,21+j*5,30,-42,23+j*5,'wr_zinc')
    else:
        L(-134,-98,6,134,-83,84,'rd_cast','rd_nose')
        for u in (-108,-36,36,108):
            L(u-6,-83,6,u+6,-40,32,'rd_bed')
        # Recessed communal wash trough with an actual wet ledge.
        L(-131,-83,32,131,-38,35,'rd_tile')
        L(-131,-42,35,131,-38,44,'rd_tile','rd_nose')
        for x in (-131,127):
            L(x,-83,35,x+4,-42,44,'rd_tile','rd_nose')
        for x in range(-96,97,48):
            f.bar((x,-83,58),(x,-67,58),2.3,'wr_zinc',6)
            f.bar((x,-67,58),(x,-67,53),2.2,'wr_zinc',6)
            L(x-3,-80,59,x+3,-74,65,'iron')
            L(x-1,-82,65,x+1,-72,67,'wr_zinc')
        for u in (-117,123):
            f.bar((u,-90,84),(u,-90,149),1.8,'wr_zinc',6)
        f.bar((-117,-90,148),(123,-90,148),1.9,'iron',6)
        _cloth(_frame(f,-47,-82),0,67,147,51,'ws_fabric',6)
        _cloth(_frame(f,40,-82),0,43,147,38,'lv_awning',18)


def _screen(f,key):
    L=f.box
    if key=='chain':
        # A temporary steel shoring frame against the retaining wall.
        for x in (-76,76):
            L(x-11,-109,0,x+11,-14,14,'rd_cast')
            f.bar((x,-97,14),(x,-19,144),4.2,'wr_zinc',5)
            f.bar((x,-19,14),(x,-19,157),4,'iron',5)
        f.bar((-78,-18,144),(78,-18,144),4,'wr_zinc',5)
        f.bar((-76,-82,33),(76,-24,133),3,'iron',5)
        f.bar((76,-82,33),(-76,-24,133),2.9,'wr_zinc',5)
        _cloth(_frame(f,0,-14),0,113,142,71,'lv_awning',3)
    elif key=='blind':
        # Towels hung across a slack line. Metal struts support both ends.
        for x in (-208,212):
            f.bar((x,-45,0),(x,-45,151),3,'iron',5)
            L(x-7,-52,0,x+7,-38,18,'rd_nose')
        p=None
        for i in range(13):
            v=(i*35-208,-45,150-17*sin(i*tau/24))
            if p:f.bar(p,v,1.04,'rb_gasket')
            p=v
        for x,w,h,i in ((-140,94,68,1),(-35,64,74,2),(82,99,86,3),(167,48,53,4)):
            a=_frame(f,x,-37)
            _cloth(a,0,w,150-17*sin((x+208)*tau/840),h,
                   'ws_fabric' if i%3 else 'lv_awning',i+12)
    elif key=='props':
        # Narrow maintenance scaffold. One upper deck plank is missing.
        for x in (-139,0,139):
            for y in (-98,-29):
                L(x-9,y-9,0,x+9,y+9,9,'rd_cast')
                f.bar((x,y,9),(x,y,219),3.2,'wr_zinc',5)
            for z in (49,137,199):
                f.bar((x,-105,z),(x,-20,z),2.1,'iron',5)
        for z in (48,137,200):
            f.bar((-148,-29,z),(148,-29,z),2.7,'wr_zinc',5)
        for x in (-139,0):
            f.bar((x,-35,51),(x+139,-35,134),2.1,'iron')
            f.bar((x,-21,134),(x+139,-21,51),2.1,'wr_zinc')
        for i in (0,1,3,4):
            L(-146,-99+14*i,140,147,-86+14*i,145,'wr_oak')
        _cloth(_frame(f,69,-24),0,121,199,71,'ws_fabric',11)
        for i in range(5):
            x=-116+13*i
            f.bar((x,-43,0),(x+20,-89,106-i*5),5.1,'wr_oak',4)


def _lamp(f,key,w,sign):
    # Side-lit junctions. Keep the lit edge away from the closed road.
    c=sign*(w-34)
    h=148 if key in ('waiting','school','shop') else 130
    cool=key in ('pipe','props','shop','chain','plant')
    f.box(c-7,-24,0,c+7,-10,22,'rd_cast','rd_nose')
    f.box(c-2.7,-20,22,c+2.7,-14,h+28,'iron',solid=f.s.chapter==3)
    f.box(c-2.6,-19,h+21,c+2.6,42,h+26,'wr_zinc')
    f.bar((c,-14,h-4),(c,19,h+21),1.52,'wc_metal')
    f.box(c-16,25,h+17,c+16,53,h+21,'iron')
    f.box(c-13,27,h+14,c+13,51,h+17,'tube')
    f.s.pools.append((*f.pt(c,70,118),(104,119,128) if cool else (147,110,77),421))
    if key not in ('waiting','school','shop'):
        # Reflected light on the room side of the mesh. Without it a
        # solid retaining wall under the lamp makes the whole bed black.
        f.s.pools.append((*f.pt(c*.26,-52,109),(58,70,76) if cool else (78,62,42),288))


# North faces on the diagonal streets. The first return replaces a
# distant flat entrance when its high-detail tier has been culled.
TIES = {1183390328:(276,370), 1183390336:(410,435),
        1434612374:(495,514), 1434612370:(1583,1673)}
NORTH = {1434612381:(0,), 1434612386:(0,)}


def _floors(s):
    done=[]
    for g,t,q,m in tuple(s.surfaces):
        if m!='so_diag_north' or not g.startswith('south_'):continue
        owner=int(g[6:])
        if owner not in NORTH:continue
        x,y,_=q[0]
        a,b,_=q[1]
        length=hypot(a-x,b-y)
        f=_Yard(s,x,y,degrees(atan2(y-b,x-a)))
        W=length/max(1,round(length/938))
        # Align reveals to the same 1024 HU pitch as the 7-window facade.
        pitch=1024/7
        for j in NORTH[owner]:
            # Clearance to the existing road barriers at the foot of the block.
            c=-(j+.5)*W
            if owner in (1183390336,1434612374):c=-649
            # Granite skirt, hood and a braced steel panel across a closed
            # stair entry. The door is behind the boundary of the garden.
            f.box(c-95,-1,0,c+95,5,18,'rd_bed','wc_sill')
            f.box(c-81,0,0,c+81,13,124,'so_stack')
            f.box(c-61,13,4,c+61,15,118,'wc_metal')
            f.box(c-1,15,5,c+1,18,115,'iron')
            f.box(c-86,-1,121,c+86,73,134,'rd_nose','so_pier')
            for u in (-64,64):
                f.box(c+u-2,13,63,c+u+2,21,121,'iron')
                f.bar((c+u,19,74),(c+u,59,121),2.4,'wr_zinc',4)
            if j==0:
                f.box(c-39,39,116,c+39,49,121,'iron')
                f.box(c-36,40,113,c+36,48,116,'tube')
                s.pools.append((*f.pt(c,62,93),(131,109,79),292))
            # Alternating window rails and the occasional laundry bar.
            for i in range(round(length/pitch)):
                u=-(i+.49)*pitch
                if int(-u/W)!=j:continue
                for k in range(3):
                    if not k and abs(u-c)<137:continue
                    if not k and owner in TIES:
                        lo,hi=TIES[owner]
                        if lo-55<-u<hi+55:continue
                    z=146.3*k+32
                    f.box(u-50,-1,z-5,u+50,12,z,'wc_sill','rd_nose')
                    f.box(u-49,-1,z+85,u+49,8,z+90,'so_pier')
                    if k>=2 or (i+j)%2:continue
                    for v in (-46,46):
                        f.box(u+v-2,-1,z,u+v+2,5,z+85,'so_pier')
                    if k==1 and i%4==0:
                        for v in (-45,45):
                            f.box(u+v-1,3,z+64,u+v+1,35,z+67,'iron')
                        f.box(u-48,32,z+66,u+48,35,z+69,'wr_zinc')
                    elif k==0:
                        for v in (-40,-20,0,20,40):
                            f.box(u+v-1,6,z,u+v+1,9,z+51,'iron')
                        f.box(u-47,5,z+51,u+47,10,z+54,'iron')
            u=-round((-c-W*.32)/pitch)*pitch
            # Rain water downpipe in a masonry seam, clipped to the wall.
            f.box(u-3,6,17,u+3,12,1609,'wr_zinc')
            for k in range(4):
                z=k*146.3+132
                f.box(u-5,0,z,u+5,13,z+4,'iron')
            done.append((owner,j))
    assert len(done)==sum(map(len,NORTH.values())),done
    s.side_entries=done


def _vegetation(s):
    # Hedge origins can be outside a roof while their long axis crosses a
    # bench. Clip the understory to the clear ground behind these enclosures.
    import shapely as geo
    from math import radians,sin,cos
    tree=geo.STRtree([geo.MultiPoint([p[:2] for p in q]).convex_hull
                      for g,_,q,m in s.surfaces if g=='sideyards'
                      and min(p[2] for p in q)<153])
    def keep(o):
        if o['kind'] in ('tree','cherry'):
            return not len(tree.query(geo.Point(*o['origin'][:2]),predicate='dwithin',distance=43))
        if o['kind']!='understory':return True
        x,y,_=o['origin']
        if 'hedge_' in o['model']:
            h=128 if '256' in o['model'] else 64
            a=radians(o['yaw'])
            dx=cos(a)*h
            dy=sin(a)*h
            area=geo.LineString([(x-dx,y-dy),(x+dx,y+dy)])
            rad=19
        else:
            area=geo.Point(x,y)
            rad=31
        return not len(tree.query(area,predicate='dwithin',distance=rad))
    old=len(s.props)
    s.props[:]=[o for o in s.props if keep(o)]
    s.side_trim=old-len(s.props)


def install(s):
    if s.chapter not in PERIMETER or hasattr(s,'sideyards'):return False
    entries=PERIMETER[s.chapter]
    ox,oy=s.campus_origin
    orig=s.group,s.tier
    saved=s.surfaces
    s.surfaces=[]
    seen=[]
    try:
        s.group,s.tier='sideyards',0
        for g,t,p,m in saved:
            x,y,_=p[0]
            pad=round(x+ox),round(y+oy)
            if g!='garden_edge' or m!='scare_rd_wire' or pad not in entries:
                s.surfaces.append((g,t,p,m))
                continue
            X,Y,_=p[2]
            span=hypot(X-x,Y-y)
            length,c,width,key,sign=entries[pad]
            assert abs(span-length)<.7 and 9<c-width/2<c+width/2<span-9,pad
            f=_Frame(s,x,y,degrees(atan2(Y-y,X-x)))
            # Retain texture alignment and the original face order on both sides.
            for l,r in ((0,c-width/2),(c+width/2,span)):
                q=tuple(f.pt(u,0,z) for u,z in ((l,0),(l,125),(r,125),(r,0)))
                s.surfaces.append((g,t,q,m))
            a=_Yard(s,*f.pt(c,0)[:2],degrees(atan2(Y-y,X-x)))
            _wall(a,width/2,key)
            if key in ('waiting','school','shop'):_shelter(a,key)
            elif key in ('wash','pipe','plant'):_service(a,key)
            else:_screen(a,key)
            _lamp(a,key,width/2,sign)
            _yard_equipment(a,key)
            seen.append((pad,key))
        assert len(seen)==len(entries),seen
        s.sideyards=seen
        if s.chapter==4:_floors(s)
        _vegetation(s)
    finally:
        s.group,s.tier=orig
    return True


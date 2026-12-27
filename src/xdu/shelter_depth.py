"""Small fixtures on checkpoint end walls. Never touch the moving door.

Place the same domestic details at both ends of the map transition. Only
the metalwork on the sealed opening switches ends with the roller.
"""
from .shelter import _Room
from .lakeside import _Frame


def _roller(room):
    # Look towards the closed side from inside. Across every yaw, local
    # x runs rightward along the original sh_roller UVs, negative y comes
    # into the room. Its backing is recessed by 5 HU from the plaster.
    side=1 if room.entering else -1
    x,y,z=room.point(229*side,0,0)
    f=_Frame(room.s,x,y,room.yaw-90*side,z)
    slab=f.box

    # A separate reveal strip inside each opening and a wider channel
    # landing on the masonry. Keep the rubber rebate visible in between.
    for d in (-1,1):
        a,b=sorted((30*d,35*d))
        slab(a,-5,6,b,0,118,'rb_gasket')
        a,b=sorted((32*d,41*d))
        slab(a,-9,6,b,-5,118,'wc_metal','wr_zinc')
    slab(-32,-5,6,32,0,9,'rb_gasket')
    slab(-32,-6,9,32,-.1,13,'iron','wr_zinc')
    slab(-32,-8,110,32,0,118,'wc_metal')
    # The slats and clasp are built on the surviving inside surface in
    # fittings.install for every layout, including the two legacy rooms.


def _glazing(room):
    # Keep a gap between the original surface of the glass and the new
    # inside mullions. The sill stays above even the tallest shelf items.
    for side in (-1,1):
        window=-36 if (side>0)==(room.variant in (1,3)) else 36
        finish=('wc_metal','wr_zinc','wc_metal','wr_oak')[room.variant]
        def bar(l,b,z,r,t,h,m):
            lo,hi=sorted((b*side,t*side))
            room.box(window+l,lo,z,window+r,hi,h,m,solid=False)
        bar(-95,184,101,95,192,103,'wc_sill')
        bar(-92,189,103,92,198,106,finish)
        bar(-92,189,140,92,198,143,finish)
        for u in (-90,-45.3,0,45.3,90):
            bar(u-1.5,189,106,u+1.5,198,140,finish)
        # A low section is mechanically fixed to the middle sash.
        u=(-1 if (side<0) else 1)*15
        bar(u-5,187,106,u+5,191,109,'wr_zinc')
        bar(u-1,184,106,u+1,187,108,'wc_metal')
        bar(u-4,182.5,106,u+6,184,108,finish)


def _fusebox(room):
    # Tiny tripped breakers on the two unpowered side boxes. The real
    # objective switches have larger buttons and sit outside the refuge.
    sign=1 if room.variant%2 else -1
    for side in (-1,1):
        x,y,z=room.point(215*side,69*sign,55)
        f=_Frame(room.s,x,y,room.yaw-90*side,z)
        part=f.box
        for u in (-16.3,16.3):
            part(u-.7,-1.4,0,u+.7,0,39,'wc_metal')
        part(-15.6,-1.4,37.6,15.6,0,39,'wr_zinc')
        part(-15.6,-1.4,0,15.6,0,1.4,'wc_metal')
        for i in range(6):
            u=(64+25*i-128)*34/256
            # Origin at the bottom edge of the inner plate.
            h=39-(79 if i in (0,2,3,5) else 68)*39/256
            part(u-1.43,-.81,24.05,u+1.43,0,32.45,'wc_sill')
            part(u-1.12,-1.95,h-.77,u+1.12,-.81,h+.77,'iron')
        part(11.3,-1.5,9,13.3,0,13,'wc_metal')


def _towel(room,mid,height):
    """One towel folded over a suspended rail, hem falling unevenly."""
    x,y,z=room.point(224,mid,height)
    f=_Frame(room.s,x,y,room.yaw-90,z)
    for u in (-19,19):
        f.box(u-1,-7,1,u+1,0,4,'wc_metal')
    f.box(-21,-8,2,21,-6,4,'iron','wr_zinc')
    # Both hems stay clear of the bed, shelf and storage cases.
    cloth=('sage','ws_fabric','seat','ws_seagreen')[(room.index+1)%4]
    drop=34+3*(room.index%3)
    last=None
    for j,a in enumerate((0,1.9,.23,1.35,.3,1.84,.5)):
        u=-13+4.3*j
        line=[f.pt(u,-4.2,-drop*.55),f.pt(u,-5.72,4.34),f.pt(u,-8.4,4.34),
              f.pt(1.07*u+a,-8.4-a,-drop+a+.18*u)]
        if last:
            for k in range(3):
                p=(last[k],line[k],line[k+1],last[k+1])
                # Triangulate both sides along the same seam.
                for q in (p[:3],(p[0],p[2],p[3])):
                    room.s.facet(q,cloth)
                    room.s.facet(q[::-1],cloth)
        last=line


def _stockroom(room):
    """A few records and taped cartons, leaving roughly half the rack bare."""
    side=room.supply_side()
    def shelf(a,b,z,r,t,h,m,sides=None):
        v,w=sorted(((b-142)*side,(t-142)*side))
        # Fractional trim must preserve the thickness of tape and the
        # offset of each folder from its neighbor. Source brushes on the
        # structural grid would round those dimensions to zero.
        ends=[(a,v),(r,v),(r,w),(a,w)]
        base=[room.point(x,y,z) for x,y in ends]
        top=[room.point(x,y,h) for x,y in ends]
        sides=sides or {}
        room.s.facet(top[::-1],sides.get(5,m))
        room.s.facet(base,m)
        for i,k in enumerate((0,2,1,3)):
            room.s.facet([base[i-1],top[i-1],top[i],base[i]],sides.get(k,m))
    # The usable shelf flats are narrower than the collision hull. The
    # top steel lip of the rack is higher than its last carrying surface.
    v=room.variant
    room.prop('mug','/cs_office/coffee_mug',-200,side*(21-4*v-142),49.76,41+v*67)
    # Files. Stagger the backs and mix the covers of the old binders.
    start=(-15,5,-25,-3)[v]
    colours=('sage','wc_metal','ws_seagreen','wr_oak','seat')
    for i in range(4 if v!=2 else 6):
        a=start+3*i
        front=(-195.4,-195.1,-196.3,-195.5)[i%4]
        h=72.7-.45*((i+v)%3)
        shelf(-206.8,a,62.37,front,a+2.8,h,colours[(i+room.index)%len(colours)],{5:'paper'})
        shelf(front,a+.5,66.65,front+.13,a+2.26,h-.8,'paper')
        if i!=1:shelf(front,a+1,64,front+.18,a+1.83,64.9,'rb_gasket')
    # Repeated loads have pushed the upper carton further back.
    for i,(z,d) in enumerate(((9.52,13),(22.39,-13))):
        y=d if v<2 else -d
        width=11+i+room.index%2
        f=-195.6-i*.91
        shelf(-207.7,y-width,z,f,y+width,z+9,'ms_carton')
        shelf(f,y-1.26,z,f+.21,y+1.26,z+9,'wr_oak')
        shelf(-207.7,y-1.26,z+9,f+.21,y+1.26,z+9.16,'wr_oak')
        shelf(f,y+4,z+3.15,f+.19,y+9,z+6.85,'paper')
    # One stack of journals on a different level in each variation.
    z=(36.34,75.45,36.34,75.45)[v]
    y=14 if v in (1,2) else -13
    for i in range(3):
        a=-206+(i%2)*.7
        u=y+i*.95
        shelf(a,u-9,z+1.48*i,a+11.7,u+9,z+1.48*(i+1),'paper',
              {1:colours[(room.index+3*i)%5],5:colours[(room.index+3*i)%5]})


def _furniture(room):
    # This is the head wall of the improvised laundry and ward.
    sign=1 if room.variant%2 else -1
    def shelf(l,y,z,r,t,h,key):
        b,B=sorted((sign*y,sign*t))
        room.box(l,b,z,r,B,h,key,solid=False)
    shelf(210,96,112,224,177,115,'wr_oak')
    for u in (101,171):
        shelf(219,u,99,224,u+3,112,'wc_metal')
        shelf(210,u,109,219,u+3,112,'iron')
    _towel(room,136*sign,105)
    # Native camping lantern, cup and books from this same room.
    # Stand them on the board with the small handle clear of the return.
    room.prop('lantern','_unique/spawn_apartment/lantern',216,110*sign,115,12*sign)
    room.prop('mug','/cs_office/coffee_mug',218,126*sign,115,69*sign)
    room.prop('books','_interiors/books01',211,150*sign,115,90)
    room.light(202,110*sign,126,(80,47,21),141)


def install(s):
    """After refuge.install, before route planning. Also supports trial cuts."""
    if hasattr(s,'shelter_depth'):
        return s.shelter_depth
    old=s.group,s.tier
    first=len(s.surfaces)
    report={}
    try:
        for i,r in s.rooms.items():
            if 'use' in r:continue
            room=_Room(s,r,r['entering'],r['variant'])
            s.group,s.tier=r['name'],0
            nf,nb=len(s.surfaces),len(s.boxes)
            _roller(room)
            _glazing(room)
            if i in (2,6,10):
                _fusebox(room)
            if room.plan.shelf:
                _stockroom(room)
            if i in (5,11):
                _furniture(room)
            vertices={p for _,_,q,_ in s.surfaces[nf:] for p in q}
            # Conservative upper bound, ignoring all faces shared with the shell.
            report[i]=len(vertices)+8*(len(s.boxes)-nb)
    finally:
        s.group,s.tier=old
    if hasattr(s,'geometry'):
        s.geometry.extend((q,k) for _,_,q,k in s.surfaces[first:])
    s.shelter_depth=report
    return report

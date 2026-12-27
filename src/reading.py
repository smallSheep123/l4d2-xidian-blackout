"""Non-interactive furniture for the library, D and G upper floors.

Library reference: https://map.xidian.cc/maps/building/lib/lib_f2.png
The northern stacks, southern study tables and cross aisle are based on
the old guide. Counts and the D / G work areas are campaign layouts.
"""
from source import HIDE
from interior_models import MODELS

STOCK = {
    'shelf': 'interiors/bookcase_64_96',
    'shelfbooks': 'interiors/books02',
    'folding': 'interiors/table_folding',
    'workdesk': 'office/desk_01',
    'printer': 'interiors/printer',
    'desklamp': 'interiors/lamp_table01',
    'clipboard': 'interiors/clipboard01',
    'filegroup': 'interiors/file_cabinet1_group',
    'speaker': 'fairgrounds/front_speaker',
    'sofa': 'interiors/sofa01',
    'cart': 'equipment/cart_utility_01',
}


def dress(s):
    centres={k:(x,y) for k,x,y,w,d in s.buildings}
    old=len(s.props),len(s.boxes)
    targets=[g[p] for st in s.route for g in st['goals'] for p in ('pos','second')]
    targets.extend((u,v,h[0] if h else 6) for _,u,v,*h in s.waypoints)
    targets.extend((p[1],p[2],p[4] if len(p)>4 else 6) for p in s.points)
    targets.extend(tuple(map(float,e['origin'].split())) for e in s.entities
                   if e['classname'].startswith('weapon_') and 'origin' in e)

    def place(tag,u,v,h=0,angle=0,variant=0):
        mdl=('models/props_'+STOCK[tag]+'.mdl') if tag in STOCK else MODELS[tag][variant]
        s.prop(tag,mdl,x+u,y+v,z+h,angle%360)

    def reserve(u,v,a,c,h):
        # Only hidden collision is added. A single hull follows each row.
        l,b,r,t=x+u-a,y+v-c,x+u+a,y+v+c
        if any(l-86<X<r+86 and b-86<Y<t+86 and z-15<=Z<z+108 for X,Y,Z in targets):
            return False
        for obj in s.boxes:
            L,B,H,R,T,Z=obj.b
            if L<r+12 and B<t+12 and R>l-12 and T>b-12 and H<z+h and Z>z+3:
                return False
        s.box(l,b,z,r,t,z+h,HIDE,structural=True)
        return True

    def bookcases(u,side,idx):
        v=298+(idx%2)*12
        if not reserve(u,v,9,96,96):return
        # In the actual model the shelves face +X. The browser shelf mesh
        # already includes books. The extra books are for the game only.
        facing=0 if side>0 else 180
        for j in (-1,0,1):
            line=v+j*64
            place('shelf',u,line,0,facing)
            tiers=(6.7,23.8,40.5,57.1,73.7)
            for n in range(3):
                row=(idx+side+2*j+n)%len(tiers)
                place('shelfbooks',u-5*side,line+12*(-1 if (n+j)%2 else 1),
                      tiers[row],facing+90)

    def reading_pair(u,v,sign):
        if not reserve(u,v,88,50,30):return
        for j in (-1,1):
            p=u+44*j
            place('folding',p,v,0,90)
            place('chair',p-20,v-35,0,83+8*j,2)
            place('chair',p+19,v+35,0,265-6*j,2)
            place('books',p-22,v+5,30,1,1)
            if j==sign:place('desklamp',p+24,v+4,29.2,90)
            else:place('clipboard',p+19,v-5,30,-7)

    def station(u,v,j,printout=False):
        if not reserve(u,v-14*j,52,36,32):return
        place('workdesk',u,v,0,-90*j)
        place('chair',u+3,v-j*35,0,j*87,1)
        if printout:
            place('printer',u-23,v,32,-90*j)
            place('clipboard',u+22,v-4*j,32,8)
            place('books',u+24,v+14*j,32,0 if j>0 else 180,1)
        else:
            place('monitor',u,v+7*j,32,-90*j)
            place('keyboard',u,v-9*j,32,-90*j)
            place('mouse',u+22*j,v-9*j,32,90*j)
            place('desklamp',u-34*j,v+4*j,31.2,70*j)

    def files(u,v,j):
        if not reserve(u,v,14,64,63):return
        for k in (-32,32):
            place('filegroup',u,v+k,0,180 if j>0 else 0)
        place('books',u-4,v+21*j,63,90)
        place('clipboard',u,v-36*j,63,5)

    x,y=centres['lib']
    z=206
    for j in (-1,1):
        for i,offset in enumerate((468,662,856)):
            bookcases(j*offset,j if i%2 else -j,i)
        reading_pair(j*507,-348,j)
        reading_pair(j*831,-264,-j)

    x,y=centres['d']
    for j in (-1,1):
        # Leave the middle uninterrupted from the exterior landings.
        z=206
        station(j*246,-235,-1,j<0)
        files(j*922,-302,j)
        z=414
        # Waiting seats and PA equipment outside the classroom partitions.
        for q in (-1,1):
            if reserve(j*886,q*406,22,55,39):
                place('sofa',j*886,q*406,0,180 if j>0 else 0)
        z=622
        station(j*438,-420,-1)
        if reserve(j*431,414,20,36,103):
            for v in (396,432):
                place('speaker',j*431,v,0,180 if j>0 else 0)

    x,y=centres['g']
    for j in (-1,1):
        for z in (206,622,830):
            sign=j if z==622 else -j
            station(j*739,sign*338,sign,z==830)
            files(j*755,-sign*340,j)
        z=1038 if j<0 else 1246
        station(j*740,-338,-1,True)
    assert len(s.props)-old[0]<=230 and len(s.boxes)-old[1]<=36

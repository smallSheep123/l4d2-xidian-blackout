"""Native rescue closets in the existing street frontage and occupied foyers.

These are single-leaf cupboard doors at intermediate stops, not checkpoints.
The axes are campus Hammer units, measured at the opening, never a chapter
or an autopath offset. A return is cut before the facade trim and door pass.
"""
from typing import NamedTuple
from copy import copy
from source import collision_brush
from shapely import box
from .room_bays import _split


class Bay(NamedTuple):
    host: str
    x: int
    y: int
    direction: int
    level: int
    soffit: int
    wall: str
    frame: str
    # Ends of the existing architectural module on this storey, as seen
    # from the room. These differ from the narrower opening cut behind it.
    returns: tuple = (-94,94)


BAYS={
    3:(Bay('hall',35032,17974,0,6,160,'so_pier','so_rib',(-108,108)),
       Bay('hall',30262,19400,3,6,162,'so_foyer','wr_zinc',(-109,119))),
    4:(Bay('south_1434612405',19382,5144,3,5,148,'so_pier','so_stack',(-117,114)),),
    5:(Bay('dx',14758,15160,1,5,147,'lv_clay','wc_sill',(-124,114)),),
    7:(Bay('a',11992,30694,0,7,154,'stone','wr_oak',(-115,115)),),
    8:(Bay('lib',21830,27128,3,6,152,'stone','silver',(-96,102)),),
    9:(Bay('e',25235,29478,0,7,156,'brick','stone',(-137,90)),
       Bay('e',29286,29400,3,7,160,'brick','wc_sill',(-112,105))),
    10:(Bay('xy1',37164,35510,0,7,162,'wc_flat','wr_oak',(-94,98)),),
    11:(Bay('lv_23',44006,42680,3,6,147,'lv_clay','lv_limestone',(-154,155)),),
    12:(Bay('zy',35864,44086,2,6,147,'lv_clay','stone',(-105,101)),),
    13:(Bay('zc',23968,44934,0,7,180,'wc_flat','wc_metal',(-99,107)),),
    14:(Bay('lv_10',12278,42472,1,7,147,'lv_clay','wc_sill',(-106,118)),)
}


def _shop_canopy(s,f):
    # Leave the original mounting rail on the brick pier. Raise the outer
    # gutter together with its end braces and refit the cut support under
    # the new jamb. Both halves of the fabric share the new slope.
    x,y=f.x,f.y
    seen=0
    for j,(group,tier,q,mat) in enumerate(s.surfaces):
        if group!='zc' or mat not in ('lv_shade','iron') or len(q)!=4:continue
        if {p[0] for p in q}!={x+10,x+94} or {p[2] for p in q}!={117,144}:continue
        if not min(p[1] for p in q)<y<max(p[1] for p in q):continue
        a,b=min(p[1] for p in q),max(p[1] for p in q)
        s.surfaces[j]=(group,tier,tuple((u,v,129 if u>x+10 else h) for u,v,h in q),mat)
        seen+=1
    if seen!=2:raise ValueError(('shop canopy changed',seen))
    pieces=0
    for o in s.boxes:
        if o.group!='zc' or o.owner:continue
        l,m,z,r,t,h=o.b
        if (l,m,z,r,t,h)==(x+91,a,108,x+95,b,117):
            o.b=(l,m,120,r,t,129)
        elif (m,t) in ((a+3,a+9),(b-9,b-3)) and (z,h)==(111,115) and r in (x+91,x+92):
            o.b=(x+(9 if m==a+3 else 8),m,123,x+91,t,127)
        else:continue
        pieces+=1
    if pieces!=3:raise ValueError(('shop struts changed',pieces))


def _recess(s,f,bay):
    # The room is 184 wide. The 8 HU gap beyond the door plane is a
    # reveal, the same section as the adjoining original wall. Carry the
    # texture frame across the cut, so upper storeys cannot float or slip.
    def volume(u,l,U,r,h):
        x,y,X,Y=f.rect(u,l,U,r)
        return (x,y,0,X,Y,h)
    slot=volume(-176,f.abut[1],8,f.abut[2],bay.soffit)
    detail=volume(-176,bay.returns[0],33,bay.returns[1],bay.soffit)
    boxes=[]
    hit=False
    for o in s.boxes:
        if (o.group!=bay.host or o.b[2]>=bay.soffit or o.b[5]<=0 or
                getattr(o,'pave',False) or getattr(o,'base',False)):
            boxes.append(o)
            continue
        # Refit the full braces together with their gutter below. Cutting
        # one along a jamb here would leave a one-unit sliver in the air.
        if (bay.host=='zc' and o.b[3]==f.x+92 and o.b[2::3]==(111,115)
                and f.y-110<o.b[1]<f.y+510):
            boxes.append(o)
            continue
        region=slot if collision_brush(o) else detail
        if bay.host=='lv_23' and o.b[5]<=26:region=detail
        if not all(region[j]<o.b[j+3] and o.b[j]<region[j+3] for j in range(3)):
            boxes.append(o)
            continue
        if region is slot:
            if o.b[5]>132:hit=True
            # Some older Xinyuan solid walls use implicit collision. Mark
            # the children explicitly so a 12 HU end pier stays masonry.
            if not o.structural:
                o=copy(o)
                o.structural=True
        boxes.extend(_split(o,region,bay.wall))
    if not hit:raise ValueError(('missing rescue wall',s.chapter,bay))
    s.boxes[:]=boxes
    if f.sector==13:_shop_canopy(s,f)


# Long chapters have more than one chance to rejoin. Keep the service
# doors in the frontage of each district, independent of checkpoint IDs.
# These three foyers have a full-height rear wall already.
FOYERS=(
    Bay('g',40902,30526,3,8,186,'wc_flat','stone'),
    Bay('mus',44117,16502,2,7,0,'wc_flat','stone'),
    Bay('act',3838,28294,2,8,318,'wc_flat','stone'),
)
STOPS={
    1:((1,FOYERS[0]),(2,FOYERS[1])),
    4:((3,BAYS[3][0]),(4,BAYS[4][0])),
    5:((5,BAYS[5][0]),(6,FOYERS[2])),
    9:((7,BAYS[7][0]),(8,BAYS[8][0]),(9,BAYS[9][0]),(9,BAYS[9][1])),
    11:((10,BAYS[10][0]),(11,BAYS[11][0]),(12,BAYS[12][0])),
    14:((13,BAYS[13][0]),(14,BAYS[14][0])),
}


def populate(scout,closet):
    s=scout.s
    if s.chapter not in STOPS:return False
    ox,oy=s.campus_origin
    for i,(sector,b) in enumerate(STOPS[s.chapter]):
        assert sector in s.ch.sectors
        f=scout._snap(b.x-ox,b.y-oy,b.direction)
        if (f.x+ox,f.y+oy)!=(b.x,b.y):
            raise ValueError(('misaligned rescue opening',s.chapter,i,f.x+ox,f.y+oy))
        f.z=b.level
        # Keep E's gallery column clear of a full NAV cell. The north
        # return is 10 HU thick, flush with the end of the building.
        f.abut=(-176,-92,min(92,b.returns[1]),b.host,b.wall)
        f.sector=sector
        if b not in FOYERS:f.bay=b
        where=box(*f.rect(-178,-94,98,94))
        if any(where.distance(p)<135 for p in scout.used):
            raise ValueError(('rescue opening already occupied',s.chapter,i))
        # Follow the west edge of the G lobby past the brochure stand.
        aim=f.pt(352,16) if b.host=='g' else f.pt(88,0)
        d,w,pt=scout.projection(aim)
        if d<1600 or d>scout.limit-1500 or w>760 or abs(pt[2]-f.z)>16:
            raise ValueError(('off-course rescue',s.chapter,d,w,pt))
        if b not in FOYERS:_recess(s,f,b)
        scout.used.append(where)
        closet(f,i,d)
        s.rescues[-1].update(recessed=b not in FOYERS,approach=tuple(map(float,pt)))
    return True


def finish(f,index):
    """Rebuild jambs and an inner wall light within the opaque return."""
    s=f.s
    b=f.bay
    L,R=b.returns
    H=b.soffit-f.z
    def part(u,v,z,U,V,h,k,face=None):
        if z>=h:return
        p=f.box(u,v,z,U,V,h,k,face=face,solid=False)
        p.full=True
    _apron(f)
    # Recessed reveals and a real hood. An existing pressed-metal door,
    # not a checkpoint house icon, distinguishes a possible rescue.
    for l,r in ((L,f.abut[1]),(f.abut[2],R)):
        if r>l:part(8,l,0,9 if f.sector==13 else 13,r,H,b.wall)
    for l,r in ((f.abut[1],-81),(81,f.abut[2])):
        part(4,l,0,8 if f.sector==13 else 14,r,H,b.frame)
    part(4,-81,116,8 if f.sector==13 else 12,81,H,b.wall)
    if f.sector in (4,5,11,12,14):
        part(4,41,29,7,72,64,'iron','ed_louvre')
        part(4,38,25,11,74,29,'stone')
    elif f.sector in (8,10):
        part(4,-76,47,8,-41,92,'iron','sh_breaker')
        part(4,-60,7,7,-57,47,'wr_zinc')
    elif f.sector in (3,9) and index:
        part(4,43,75,8,72,105,'iron','ed_louvre')
    if f.sector!=13:
        part(11,-49,127,22,49,131,b.frame)
        part(12,-26,124,20,26,127,'tube')


def _apron(f):
    # A door in a planted verge needs a footway of its own. Stop under
    # the existing kerb, which has the higher finished surface.
    widths={4:(357,47,'rd_granite'),5:(247,62,'so_walk'),
            11:(231,61,'lv_terrazzo'),12:(309,55,'rd_granite'),
            14:(329,45,'so_walk')}
    n=f.sector
    if n not in widths:return
    reach,w,tile=widths[n]
    f.box(16,-w,-f.z,reach,w,4-f.z,'stone',top=tile).pave=True
    if n in (5,11):
        f.box(16,-w-7,-f.z,reach,-w,4-f.z,'stone',top='nt_grate').pave=True
    elif n in (4,12):
        f.box(16,w,-f.z,reach,w+6,4-f.z,'stone',top='wc_sill').pave=True


def foyer(f,top):
    """Continue the wall up to a two-piece soffit or a pool locker bay."""
    s=f.s
    if s.chapter==2:
        # The swim hall is three storeys high. Its changing partition is
        # 199 high, with a band of tile under the high roof. Keep the
        # passage on the north side of the locker row clear all the way.
        f.box(4,43,14,8,123,83,'wc_metal',face='nt_keys13',solid=False).full=True
        f.box(4,39,84,10,126,88,'wr_zinc',solid=False)
        f.box(4,-92,143,8,126,top-f.z,'tile',face='nt_wall',solid=False).full=True
        f.box(8,-93,top-f.z-5,14,126,top-f.z,'stone',solid=False)
    elif f.abut[3]=='act':
        # The theatre ceiling crosses the join between two structural slabs.
        # Above the door is a return grille on a full-height acoustic pier.
        f.box(4,-92,139,11,92,top-f.z,'ws_actred',solid=False)
        f.box(11,-69,186,17,69,235,'iron',face='ed_louvre',solid=False).full=True
        f.box(11,-74,181,23,74,186,'wr_zinc',solid=False)
        for c in (-88,83):f.box(11,c,23,17,c+5,top-f.z,'wr_oak',solid=False)

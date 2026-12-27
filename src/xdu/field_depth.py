"""Chapter 15. Preserve the event, can homes and main paths.

The six canopy bays, red plinth, staggered low wings and court fence
openings follow the campus survey. The evacuation electrical equipment,
abandoned PA station, stored hurdles and temporary timing platform are
campaign dressing. All coordinates are in the cut's local HU.
"""
from math import cos, sin, radians

from source import HIDE, face
from .finale import sector_xy
from .fixtures import rod


def _solid_look(s,l,b,z,r,t,h,key):
    """Small finish with real edge returns, no new player obstacle."""
    return s.skin(l,b,z,r,t,h,key,(0,1,2,3,4,5))


def _landings(s):
    # Each isolated yellow stair initially has six 32 HU treads, the
    # last of which is only 14 HU beyond the centre of the nearest can.
    # Make room for a partner on the top tread. Preserve both ends,
    # row heights (19..99), both side aisles and every bench support.
    x,y = sector_xy(s,0,919)
    # Keep the last three courses aligned with the bench rows. The
    # previous 64-unit landing left a 32-unit diagonal lip at either
    # shoulder of the southern flight. A 48-unit landing clears the grid.
    widths = (48,24,24,32,32,32)
    limits = [x+174]
    for w in widths:limits.append(limits[-1]+w)
    for o in list(s.boxes):
        if o.group!='north_field':continue
        l,b,z,r,t,h = o.b
        if z!=3:continue
        if (b in (y-2096,y+2480) and t-b==116 and r-l==32 and
                'xdu/ws_step' in o.mats and 'xdu/ws_nose' in o.mats):
            i = (99-h)//16
            if 0<=i<6 and l==x+174+i*32:
                # Within 12 HU of the bench ends keep the original tread
                # line: a carrier cutting across from the adjoining row
                # should not clip two steps with one side of the hull.
                for u in (b,t-12):
                    s.pave(l,u,z,r,u+12,h,'ws_step',sides={5:'ws_nose'})
                o.b = limits[i],b+12,z,limits[i+1],t-12,h
                # Set a thin metal nosing flush into the upper riser.
                q = limits[i+1]
                s.skin(q,b+12,h-4,q+1,t-12,h-1,'ws_post',(1,))
        elif (b==y+2584 and t-b==12 and r-l==64 and
              h in (132,100,68) and 'xdu/stone' in o.mats):
            # This cheek was placed inside the last flight. Butt it to
            # the north edge instead of consuming the top 12 HU of tread.
            o.b = l,b+12,z,r,t+12,h
    for i in (3,4):
        a,b,_ = s.scavenge['cans'][i]
        s.pools.append((a+73,b,149,(78,92,88),221))


def _radio(s):
    x,y,_ = s.scavenge['radio']
    # In-game, with the switch at yaw 270 its panel faces south and
    # the door opens to the west. Keep the hinged leaf to the left of
    # the player. The thin backing sits behind the recessed handset.
    switch = next(e for e in s.entities if e.get('targetname')=='xd_radio')
    assert switch['angles']=='0 270 0'
    _solid_look(s,x-26,y+12,23,x+17,y+18,83,'wr_zinc')
    for i in (-30,25):
        _solid_look(s,x+i-2,y+12,11,x+i+2,y+17,86,'ws_metal')
    _solid_look(s,x-35,y+7,7,x+35,y+18,14,'iron')
    _solid_look(s,x-34,y+8,14,x+34,y+18,19,'wr_zinc')
    _solid_look(s,x-36,y-7,83,x+36,y+18,88,'iron')
    _solid_look(s,x-37,y-10,82,x+37,y-7,89,'ws_metal')
    _solid_look(s,x-20,y-6,81,x+17,y+1,83,'rd_ice')
    # Junction block, armoured feeds and the aerial are all behind the
    # button. Avoid fake lever props and protrusions across the USE ray.
    _solid_look(s,x-24,y+37,20,x+23,y+40,91,'wr_zinc')
    for z in range(55,85,5):
        _solid_look(s,x-18,y+40,z,x+18,y+43,z+2,'iron')
    rod(s,(x+23,y+27,108),(x+23,y+27,142),2.3,'silver',6)
    rod(s,(x+23,y+27,142),(x+17,y+27,187),1.1,'iron',5)
    for k in (-1,1):
        a = x+12*k
        rod(s,(a,y+42,34),(a,y+42,12),2.1,'bike_rubber',6)
        rod(s,(a,y+42,12),(a,y+48,8),2.1,'bike_rubber',6)
    s.pools.append((x,y-29,78,(99,114,102),178))


def _feeds(s):
    """Wire the rear of the installation, away from the southern filler."""
    x,y,_ = s.scavenge['generator']
    # The native generator can throw a can when the player is still
    # outside use distance. Centre this worn foot mat below the actual
    # south-facing filler, leaving the whole return aisle clear.
    a,b,_=s.scavenge['nozzle']
    _solid_look(s,a-27,b-66,6,a+27,b-9,7,'bike_rubber')
    for i in range(10):
        u=b-62+i*5
        _solid_look(s,a-21,u,7,a+21,u+2,8,'wc_metal' if i in (0,9) else 'rb_gasket')
    for sign in (-1,1):
        u=a+24*sign
        for v in (b-62,b-13):
            _solid_look(s,u-1,v-1,7,u+1,v+1,8,'wr_zinc')
        # Worn ochre corner strips with a chipped section on the left.
        for v,w in ((b-57,b-49 if sign<0 else b-40),(b-36,b-18)):
            _solid_look(s,u-1,v,7,u+1,w,8,'nt_flag')
    # Keep cords below the width of a dropped can. The strip across the
    # turf is a cable protector, not a painted stage or a path marker.
    for i in (-1,1):
        pts = [(x-202+i*12,y+106,8),(x-191+i*12,y+118-i*3,8),
               (x-158,y+119-i*3,8),(x-72,y+119-i*3,8),
               (x-38,y+116-i*3,8),(x-25+i*3,y+104,8),
               (x-19+i*4,y+72,8),(x-19+i*4,y+62,19)]
        for a,b in zip(pts,pts[1:]):
            rod(s,a,b,2,'bike_rubber',6)
    _solid_look(s,x-157,y+110,6,x-74,y+128,11,'iron')
    for j in range(7):
        a = x-154+j*12
        _solid_look(s,a,y+112,11,a+4,y+126,12,'wr_zinc')

    # The legs of each original folding table are inside +/-15.34 and
    # +/-34.80. Fit a field skirt outside the legs and below the top.
    # Extend only its old 4-HU tabletop hull down to the ground: players
    # still cannot occupy this footprint, but a loose can can no longer
    # disappear inside it. No item or support is displaced.
    for o in list(s.boxes):
        if o.group!='finale' or set(o.mats)!={HIDE}:continue
        l,b,z,r,t,h = o.b
        if (z,h)!=(32,36) or sorted((r-l,t-b))!=[36,86]:continue
        o.b = l,b,6,r,t,h
        m = 'ws_seagreen' if l<x else 'wr_zinc'
        for a in (l,r-1):
            s.skin(a,b,10,a+1,t,34,m,(int(a!=l),))
        for v in (b,t-1):
            s.skin(l,v,10,r,v+1,34,m,(2+int(v!=b),))
        for a in (l-1,r):
            s.skin(a,b,6,a+1,t,10,'iron',(int(a==r),5))
        for v in (b-1,t):
            s.skin(l-1,v,6,r+1,v+1,10,'iron',(2+int(v==t),0,1,5))
        if r-l==86:
            for a in (l+8,r-8):
                for v in (b-1,t):
                    _solid_look(s,a-1,v,10,a+2,v+1,33,'ws_metal')
        else:
            for a in (b+8,t-8):
                for v in (l-1,r):
                    _solid_look(s,v,a-1,10,v+1,a+2,33,'ws_metal')
    # Two narrow slots (13 and 19 HU) between the rear defences were
    # smaller than a survivor but could swallow a loose can edge-on.
    # Stop 2 units short of the water pallet solid where the plastic
    # wrap overhangs the outside of its frame by 2.1 units.
    for left,right,lo,hi in ((-8,5,139,171),(155,172,147,171)):
        s.box(x+left,y+lo,6,x+right,y+hi,52,'wr_oak',structural=True)
        for z in (12,44):
            s.skin(x+left,y+lo-1,z,x+right,y+hi+1,z+4,'wr_zinc',(2,3,4,5))


def _tribune(s):
    # A low green rail, paired metal lines, red steps and a field-facing
    # officials' table are visible on the university's sports day photo.
    # Keep the banner absent. The small cantilevers follow the existing
    # three projections, rather than pushing into either yellow stair.
    x,y = sector_xy(s,0,919)
    for face_x,half,z,h in ((310,210,115,175),(350,206,58,113),(385,138,4,56)):
        a = x+face_x
        for i in range(-half+10,half,66):
            _solid_look(s,a,y+i-1,z+2,a+2,y+i+1,h-5,'ws_backdrop')
        _solid_look(s,a,y-half,h-5,a+4,y+half,h,'ws_clay')
        _solid_look(s,a,y-half,h,a+6,y+half,h+2,'ws_metal')
    # Short rearward braces attach the handrail to the fascia rather
    # than leaving a floating bar in front of the chair platforms.
    for off in range(-192,193,48):
        v = y+off
        _solid_look(s,x+311,v-2,179,x+316,v+2,215,'ws_seagreen')
        rod(s,(x+311,v,180),(x+300,v,192),1.5,'silver')
    rod(s,(x+313,y-193,214),(x+313,y+193,214),2.7,'ws_seagreen',6)
    rod(s,(x+313,y-193,198),(x+313,y+193,198),1.3,'iron')
    # Table edge, recessed front panels and microphone stems. Remain
    # wholly within the existing long table's footprint at player height.
    _solid_look(s,x+204,y-172,232,x+242,y+172,235,'wr_oak')
    for off in (-133,-66,0,67,134):
        v = y+off
        s.skin(x+240,v-29,199,x+242,v+29,226,'ws_clay',(1,2,3,4,5))
        _solid_look(s,x+242,v-22,217,x+243,v+22,219,'nic_bronze')
    for off in (-68,68):
        v = y+off
        _solid_look(s,x+219,v-4,235,x+228,v+5,237,'iron')
        rod(s,(x+223,v,237),(x+222,v,246),.98,'wr_zinc',5)
        rod(s,(x+222,v,246),(x+208,v,251),.96,'iron',5)
        rod(s,(x+209,v,251),(x+203,v,253),2.1,'bike_rubber',6)
    _solid_look(s,x+208,y+11,235,x+226,y+33,236,'wr_zinc')
    s.skin(x+209,y+12,236,x+226,y+32,237,'paper',(5,),'fit')
    _solid_look(s,x+214,y+30,237,x+221,y+32,238,'silver')
    # The three original stadium lamps stop at +369, five units short
    # of the canopy tube. Clamp them by their flat (-X) rear mount.
    for off in (-760,152,760):
        v = y+off
        _solid_look(s,x+336,v-3,364,x+341,v+3,378,'iron')
        _solid_look(s,x+341,v-6,361,x+343,v+6,369,'wr_zinc')
    for sign in (-1,1):
        v = y+sign*152
        _solid_look(s,x+293,v-25,372,x+303,v+25,381,'iron')
        s.skin(x+295,v-22,370,x+301,v+22,372,'rd_ice',(4,),'fit')
        for j in (-18,18):
            rod(s,(x+298,v+j,380),(x+338,v+j,381),2,'silver')
        s.pools.extend([(x+269,v,291,(98,95,77),244),
                        (x+440,y+sign*202,130,(76,70,58),289)])
        # Lamps on the cheeks outside both main flights.
        for i in (0,2):
            q = x+27+96*i
            z = 233-48*i
            _solid_look(s,q-11,y+sign*963-5,z,q+11,y+sign*963+5,z+6,'iron')
            _solid_look(s,q-7,y+sign*963-4,z+6,q+7,y+sign*963+4,z+10,'rd_ice')
            s.pools.append((q,y+sign*904,z+36,(49,65,70),220))


def _timing(s):
    # Timekeepers' scaffold on the east straight. Both top approaches
    # remain full width. The high braces are fixed to the long sides of
    # the existing shuttered undercroft, outside the carrying surface.
    x,y,_ = s.scavenge['cans'][6]
    for sign in (-1,1):
        q = x+sign*157
        f = int(sign>0)
        for j in range(-3,4):
            v = y+j*120
            a,b = sorted((q,q+sign*5))
            _solid_look(s,a,v-4,5,b,v+4,147,'wr_zinc')
            if j==3:break
            u = q+sign*3
            rod(s,(u,v+4,23),(u,v+116,131),3.1,'silver')
            rod(s,(u,v+4,131),(u,v+116,23),3.1,'silver')
            for h in (19,131):
                a,b = sorted((q+sign,q+sign*7))
                _solid_look(s,a,v-6,h,b,v+6,h+8,'ws_metal')
        for lo in (7,140):
            a,b = sorted((q+sign,q+sign*8))
            _solid_look(s,a,y-365,lo,b,y+365,lo+6,'iron')
        for off in (-240,240):
            v = y+off
            a,b = sorted((q+sign*5,q+sign*8))
            s.skin(a,v-17,130,b,v+17,139,'rd_ice',(f,),'fit')
        # Keep the platform rails continuous and light the stair mouths.
        v = y+sign*361
        for i in (-1,1):
            a = x+i*128
            _solid_look(s,a-19,v-4,192,a+19,v+4,196,'silver')
            _solid_look(s,a-13,v-3,196,a+13,v+3,200,'rd_ice')
        s.pools.append((x,y+sign*402,209,(73,80,77),292))
    # A staggered pair of reed clamps on each real handrail head.
    for off in (-121,121):
        for sign in (-1,1):
            a = x+sign*154
            _solid_look(s,a-4,y+off-5,187,a+4,y+off+5,199,'wr_zinc')


def _equipment(s):
    # The hurdle rack uses the same rotated hull as the other covered stacks.
    if hasattr(s,'hurdle_cart'):
        x,y,yaw=s.hurdle_cart
        a = radians(yaw)
        c,t = cos(a),sin(a)
        def point(u,v,h):
            return (round(x+c*u-t*v,4),round(y+t*u+c*v,4),h)
        def section(l,b,z,r,T,h,m):
            bounds = l,b,z,r,T,h
            for i in range(6):
                s.facet(tuple(point(*v) for v in face(bounds,i)),m)
        section(-34,-31,10,34,31,15,'wr_zinc')
        # Four training hurdles pushed onto a wheeled storage dolly.
        for sign in (-1,1):
            u = sign*31
            for v in (-25,25):
                section(u-3,v-3,5,u+3,v+3,10,'bike_rubber')
                section(u-2,v-2,15,u+2,v+2,67,'ws_riser')
            section(u-3,-29,64,u+3,29,68,'ws_metal')
        for j,v in enumerate((-20,-8,6,19)):
            h = 52+j*3
            for u in (-22,22):
                section(u-2,v-2,15,u+2,v+2,h,'blue')
                section(u-3,v-3,26,u+3,v+3,30,'gold')
            for l,r,m in ((-24,-14,'ws_post'),(-14,-10,'ws_riser'),
                          (-10,9,'ws_post'),(9,13,'ws_riser'),(13,24,'ws_post')):
                section(l,v-2,h,r,v+2,h+4,m)
        s.pools.append((x-36,y-41,94,(79,87,78),195))

    # Blue uprights with yellow rails and sleeve joints match the sports
    # department photograph. Keep the blades and braces within the foot
    # of each pole instead of narrowing the adjacent exercise lane.
    for o in list(s.boxes):
        if o.group!='north_field' or 'xdu/blue' not in o.mats:continue
        l,b,z,r,t,h = o.b
        if (r-l,t-b,z,h)!=(6,6,4,103):continue
        s.skin(l-3,b-3,4,r+3,t+3,11,'ws_metal',(0,1,2,3,5))
        _solid_look(s,l-1,b-1,86,r+1,t+1,99,'blue')
        _solid_look(s,l-2,b-2,98,r+2,t+2,100,'wr_zinc')
        _solid_look(s,l-1,b-1,106,r+1,t+1,108,'blue')


def install(s):
    if s.chapter!=15 or any(o.group=='field_depth' for o in s.boxes):
        return
    old = s.group,s.tier
    s.group,s.tier = 'field_depth',0
    try:
        _landings(s)
        _radio(s)
        _feeds(s)
        _tribune(s)
        _timing(s)
        _equipment(s)
    finally:
        s.group,s.tier = old

"""First chapter, after the sector cut. All offsets below are in HU.

Keep the four entrances, the secondary opening in each office and both
museum doors. A punched-out window has a metal guard and a view through
the frame. No player clip is stretched across a window or a doorway.
"""
from source import HIDE, collision_brush


def _solid(o):
    o.structural = True
    o.visual_only = False
    o.scale_visual = False


def _wall(s, group, dims, material, **kw):
    o = s.box(*dims, material, structural=True, **kw)
    o.group, o.tier = group, 0
    return o


def _casement(s, o):
    """Recess a real three-light frame behind the old chipped paint mask."""
    l, b, z, r, t, h = o.b
    across = r-l > t-b
    a, A, y = (l, r, b) if across else (b, t, l)
    # The only painted face points towards the room.
    face = next(i for i, m in enumerate(o.mats)
                if m.startswith('xdu/scare_casement_'))
    direction = -1 if face % 2 else 1
    y += 1 if direction > 0 else 0

    def frame(u, v, U, V, depth=6, metal='iron'):
        d, D = sorted((y, y+direction*depth))
        dims = (u,d,v,U,D,V) if across else (d,u,v,D,U,V)
        _wall(s, o.group, dims, metal)

    for x in (a+round((A-a)/3), A-round((A-a)/3)):
        frame(x-2,z,x+2,h)
    transom = h-round((h-z)*.255)
    frame(a,transom-2,A,transom+2,8)
    # A continuous mid-height safety bar. Keep both sight lines and the
    # old chipped sash visible. The bar, not a hidden plane, stops a vault.
    guard = z+round((h-z)*.38)
    frame(a,guard-2,A,guard+3,10,'silver')


def _joints(s, key):
    """Close the short end gaps of the old cross-hall partition kit.

    Match only 14 HU cross walls against a perpendicular 16 HU return
    or 20 HU exterior wall at the same elevation. Never span a doorway.
    """
    walls = [o for o in s.boxes if o.group == key and
             getattr(o,'part',None) == key and not o.owner and
             'xdu/inside' in o.mats and o.b[5]-o.b[2] >= 96 and
             collision_brush(o)]
    posts = [o for o in walls if o.b[3]-o.b[0] in (16,20)]
    for o in walls:
        l,b,z,r,t,h = o.b
        if t-b != 14 or r-l < 96:
            continue
        for p in posts:
            x,y,w,X,Y,H = p.b
            if w > z or H < h or min(t,Y)-max(b,y) < 6:
                continue
            if 0 <= l-X <= 12:
                l = X
            elif 0 <= x-r <= 12:
                r = x
            else:
                continue
            if X-x == 16 and w == z and H == h:
                p.b = (x,min(y,b),w,X,max(Y,t),H)
        o.b = l,b,z,r,t,h


def _office(s):
    x,y,w,d = s.cores['admin']
    _joints(s,'admin')
    for o in list(s.boxes):
        if o.group != 'admin' or o.owner:
            continue
        l,b,z,r,t,h = o.b
        if any(m.startswith('xdu/scare_casement_') for m in o.mats):
            _casement(s,o)
        if getattr(o,'part',None) != 'admin':
            continue
        if h == 138 and z >= 112 and 'xdu/iron' in o.mats:
            # All four exterior window heads, entry heads, room headers.
            _solid(o)
        # The chalk tray extended across the window reveal and the clock
        # clipped the upper-left corner of the board.
        if l-x == 456 and b-y == 548 and z == 52 and r-l == 258:
            o.b = l-72,b,z,r-72,t,h
        if 'xdu/clock' in o.mats and z == 112:
            o.b = l-65,b,z-11,r-65,t,h-11
        if 'xdu/notice' in o.mats and (b-y,z) == (89,35):
            o.b = l,b,z,r,t+1,h
    # The second openings on the longitudinal aisle were full-height
    # cuts. Give them a header and reveals, without closing either exit.
    for side in (-1,1):
        cx = x+side*138
        for end in (-1,1):
            a,A = sorted((y+end*435,y+end*(d//2-10)))
            _wall(s,'admin',(cx-8,a,112,cx+8,A,138),'inside')
            _wall(s,'admin',(cx-10,a,108,cx+10,A,112),'iron')
            for v in (a,A-4):
                _wall(s,'admin',(cx-10,v,6,cx+10,v+4,108),'iron')
            # Match the 76 HU entrance on the transverse corridor.
            mx,my = x+side*(147+(w//2-168)//2),y+end*103
            for u in (mx-42,mx+38):
                _wall(s,'admin',(u,my-9,6,u+4,my+9,112),'iron')
    # The bench cushion extended into the north wall of the east portico.
    for p in s.props:
        if p['_group'] == 'admin' and p['kind']=='bench' and p['origin'][:2]==[x+1968,y+93]:
            p['origin'][1] -= 16
    for o in s.boxes:
        l,b,z,r,t,h = o.b
        if o.group=='admin' and (l-x,b-y,z,r-l,t-b,h)==(1909,72,6,118,42,36):
            o.b = l,b-16,z,r,t-16,h


def _arcades(s):
    # Museum and alumni reception. Derive the gallery limits from each
    # ground plate, not from a particular sector translation.
    for key, width, depth in (('g',432,1392), ('admin',269,1536)):
        plate = next(o for o in s.boxes if o.group==key and
                     (o.b[3]-o.b[0],o.b[4]-o.b[1],o.b[2],o.b[5]) == (width,depth,0,6)
                     and 'xdu/floor' in o.mats)
        x,y,_,X,Y,_ = plate.b
        for o in list(s.boxes):
            l,b,z,r,t,h = o.b
            if o.group != key or b < y or t > Y or l < x or r > X:
                continue
            if (l,r,b,t,z)==(x,x+18,y,Y,6):
                # Short exposed end faces beyond the two flat veneers.
                o.mats[2] = o.mats[3] = 'xdu/stone'
            if (r-l,t-b,z,h)==(67,5,7,136) and 'xdu/iron' in o.mats:
                _solid(o)  # folded-open metal door leaf
            if (l,r,z,h)==(X-14,X-3,115,119) and 'xdu/iron' in o.mats:
                _solid(o)
                # Do not close the clear, open-air windows with faux glass.
                _wall(s,key,(X-15,b,91,X-3,t,96),'silver')
            if (r-l,t-b,z,h)==(67,265,40,44) and 'xdu/silver' in o.mats:
                _solid(o)
            if key=='g' and (r-l,t-b,z,h)==(63,253,40,96) and set(o.mats)=={HIDE}:
                # Replace the broad invisible hull above the silver base by
                # its actual frame. The adjacent radios support themselves.
                s.boxes.remove(o)
                for u in (b,t-4):
                    _wall(s,key,(l,u,44,l+4,u+4,96),'silver')
                    _wall(s,key,(l+4,u,92,r-4,u+4,96),'silver')
                _wall(s,key,(l,b+4,92,l+4,t-4,96),'silver')
                _wall(s,key,(l,b+4,66,l+4,t-4,69),'silver')
            if key=='g' and ((r-l,t-b,z,h) in ((4,4,44,95),(4,253,93,96))
                              or (r-l,z,h)==(36,44,81) or (r-l,z,h)==(36,44,73)):
                _solid(o)
        for p in s.props:
            if p['_group'] != key:
                continue
            u,v,z = p['origin']
            if not (x < u < X and y < v < Y):
                continue
            # Only the models without an existing body, dimensions inset
            # from the stock bounds to leave chair arms and handles free.
            box = {'chair':(10,10,32), 'cooler':(8,7,65),
                   'luggage':(10,10,36), 'holdall':(10,8,17)}.get(p['kind'])
            if box:
                a,b,h = box
                _wall(s,key,(u-a,v-b,6,u+a,v+b,6+h),HIDE)


def _kiosks(s):
    # Kiosk side-light panels stop short of the next mullion. Seat the
    # silver sill and close only the little unframed strips. The deliberately
    # missing pane beside the north duty desk stays a visible service hatch.
    for o in list(s.boxes):
        if o.group != 'east_gate':
            continue
        l,b,z,r,t,h = o.b
        if (r-l,t-b,z,h) != (9,234,46,54):
            continue
        _solid(o)
        for a,A in ((8,58),(64,126),(132,180),(186,226)):
            u,U=b+a,b+A
            pane=next((q for q in s.boxes if q.group=='east_gate'
                       and l+3<=q.b[0]<=l+4 and q.b[1]==u and 'xdu/scare_rd_glass' in q.mats),None)
            if pane is None:
                _wall(s,'east_gate',(l,u,77,r,U,81),'silver')
                continue
            pane.b = pane.b[0],u,54,pane.b[3],U,106
        for a in (b,b+232):
            _wall(s,'east_gate',(l,a,51,r,a+2,136),'silver')
    for p in s.props:
        if p['_group']=='east_gate' and p['kind']=='chair':
            x,y,z=p['origin']
            _wall(s,'east_gate',(x-10,y-10,z,x+10,y+10,z+35),HIDE)


def install(s):
    if s.chapter != 1 or getattr(s,'first_interior_fixed',False):
        return
    _office(s)
    _arcades(s)
    _kiosks(s)
    for o in s.boxes:
        if o.group == 'xd_shelter_1' and o.b[2]==101 and o.b[5]==103 and 'xdu/iron' in o.mats:
            _solid(o)
    s.first_interior_fixed=True

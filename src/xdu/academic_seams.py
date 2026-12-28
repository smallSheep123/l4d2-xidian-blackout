"""Local joinery for the teaching precinct, after residents, before NAV.

Authored against routes94 cut coordinates. Exterior frames, doors, stairs and
light wells can be very close together. Only bridge the measured joints here,
never fill an opening just because it is narrow or lacks a collision brush.
"""
from source import HIDE

_REF = {7:(14560,31136), 9:(29696,30736), 10:(39616,34336)}
_GROUPS = {7:('a','b','c'), 9:('d','e','f'), 10:('g','xy1','xy2')}
_HEADS = {(112,138),(115,138),(116,138),(130,184),(132,184),
          (123,184),(266,294),(328,393),(419,450)}

# Actual clear runs between the end of the stair guard and the classroom
# corner. Keys are the group and original radiator centre, in cut HU.
_HEAT = {('b',-1780):(-1940,-1800), ('b',-1164):(-1144,-1012),
         ('d',741):(704,846), ('f',307):(177,233), ('f',813):(719,853),
         ('g',-3265):(-3418,-3276), ('g',-2623):(-2612,-2478)}
_BLINDS = {('b',-1780):(-1954,-1806), ('d',741):(705,921),
           ('f',307):(179,230), ('g',-3265):(-3455,-3278)}


class _Cut:
    def __init__(self,s,sector):
        self.s=s
        self.dx,self.dy=(v-w for v,w in zip(_REF[sector],s.campus_origin))
        self.delta=(self.dx,self.dy,0)*2
        self.parts={g:[] for g in _GROUPS[sector] if g in s.cores}
        for o in s.boxes:
            if o.group in self.parts and not o.owner and not hasattr(o,'quad'):
                b=tuple(v-w for v,w in zip(o.b,self.delta))
                # The north elevation of F belongs to the thesis sequence.
                if o.group=='f' and b[4]>=900:continue
                self.parts[o.group].append((o,b))

    def edit(self,o,b):
        assert all(b[j]<b[j+3] for j in range(3)),b
        o.b=tuple(v+w for v,w in zip(b,self.delta))

    def put(self,g,b,m,trim=False,**kw):
        self.s.group=g
        # A single-colour trim renders as one sheet. The contrasting top
        # keeps the profile of the brackets without making them obstacles.
        if trim:kw.setdefault('sides',{5:'silver' if m=='iron' else 'iron'})
        q=self.s.box(*(v+w for v,w in zip(b,self.delta)),m,structural=not trim,**kw)
        if trim:
            q.visual_only=True
            q.full=True
        return q


def _rim(c,g,L,B,R,T):
    # Slabs are inset by one wall thickness. The central stair notches have
    # to remain open, especially on D's two flights and B's exterior return.
    z,h=(393,414) if g=='d' else (294,310)
    runs=[(L,B,L+16,T),(R-16,B,R,T),(L+16,B,R-16,B+16),(L+16,T-16,R-16,T)]
    for l,b,r,t in runs:
        c.put(g,(l,b,z,r,t,h),'stone',sides={4:'ceiling',5:'floor'})


def _bay(c,g,x,y,box):
    # Two stiles on the 332 and 672 px mullions in contours.frames. Keep
    # the individual lights open, including every pane removed for B's ramp.
    l,b,z,r,t,h=box
    if r-l==240:
        v=b-2 if b<y else t+2
        for a in (l+80,l+160):
            c.put(g,(a-2,v-2,z,a+2,v+2,h),'iron')
    elif t-b==240:
        u=l-2 if l<x else r+2
        for a in (b+80,b+160):
            c.put(g,(u-2,a-2,z,u+2,a+2,h),'iron')


def _classrooms(c,g):
    x,y,w,d=c.s.cores[g]
    x-=c.dx
    y-=c.dy
    L,B,R,T=x-w//2,y-d//2,x+w//2,y+d//2
    if g in ('b','d','f','g'):_rim(c,g,L,B,R,T)
    for o,box in c.parts[g]:
        l,b,z,r,t,h=box
        if any(m.startswith('xdu/scare_casement_') for m in o.mats):
            _bay(c,g,x,y,box)
            continue
        if not getattr(o,'legacy',False):
            # Wing trim ran through the lateral casements at the ends of
            # the long hall. Slide it onto the opaque jamb, not the window.
            if (r-l,t-b)==(42,22) and 'xdu/silver' in o.mats:
                shift={('b',-1377,344):26,('f',419,335):-2,('g',-3085,354):-2}
                dy=shift.get((g,b,z),0)
                if dy and (l+r)//2 in (L,R):c.edit(o,(l,b+dy,z,r,t+dy,h))
            if g=='g' and box==(1426,-4939,148,1432,-4659,183):
                c.put(g,(1424,b,z,1431,t,h),'iron',True)
            if g=='e' and (z,h,r-l,t-b)==(139,212,15,122) and 'xdu/iron' in o.mats:
                # Set the opaque backing back from the glazed transom.
                c.edit(o,(l+1,b,z,r-1,t,h))
            continue
        if z==6 and h==(184 if g=='d' else 138) and b in (y-110,y+96) and t-b==14:
            if set(o.mats)=={'xdu/inside'}:
                # Interior partitions once ended 11 HU short of the facade
                # and occasionally one HU short of the central cross wall.
                if l==L+21:l=L+10
                if r==R-21:r=R-10
                if l==x+147:l=x+146
                if r==x-147:r=x-146
        elif ((z,h) in _HEADS and 80<=max(r-l,t-b)<=234 and
              set(o.mats)=={'xdu/iron'}):
            # Match the actual reveals. The nominal door trim extends into
            # both adjacent walls, which otherwise makes the faces flicker.
            if z in (112,123) and t-b==14:
                l+=2
                r-=2
            elif z in (116,132) and r-l==208:
                radius=101 if g=='d' else 70
                l,r=x-radius,x+radius
            elif z in (115,130) and t-b==182:
                radius=90 if g=='d' else 62
                b,t=y-radius,y+radius
            o.structural=True
        elif (max(r-l,t-b)==240 and h-z<=27 and 'xdu/windows' in o.mats):
            # Single-plane window headers lost their soffit in detail mode.
            o.structural=True
        elif (z,h,r-l,t-b)==(0,55,240,20) and 'xdu/iron' in o.mats:
            # Remove the double top surface under the full stone sill.
            o.mats=[*o.mats[:5],HIDE]
        elif (z,h,r-l,t-b)==(49,55,254,30) and 'xdu/stone' in o.mats:
            o.mats=[*o.mats[:4],'xdu/iron',o.mats[5]]
            o.full=True
        elif g=='b' and b==-1990 and r-l==64 and any(m.startswith('xdu/level') for m in o.mats):
            # Up onto the real head, out of the open top of the stair door.
            z+=12
            h+=12
        elif g=='b' and box==(-544,-1987,310,800,-1971,762):
            # The 3F turn from the west return stair clipped this corner.
            # Rebate the jamb by 12, then return to its old line at the head.
            l+=12
            c.put(g,(-544,b,439,l,t,h),'iron')
        elif g=='b' and (z,h)==(154,772) and l in (-399,-5,601):
            if b==-1987 and t==-1977:b-=1
            if b==-945 and t==-914:b=-957
        elif g=='b' and b==-2205 and t==-2191 and r-l==104 and h-z==55:
            # Seat each guard on its own tread. Preserve the full open
            # width beside it, including the inside of the switchback.
            z+=7
            o.structural=True
        elif g=='b' and box in ((261,-1791,310,446,-1153,313),
                                 (-76,-1791,310,108,-1153,318)) and 'xdu/deck' in o.mats:
            # Both low platforms cross the side aisles and support the
            # fixed seats. Preserve their actual 3 and 8 HU rises in NAV.
            o.structural=True
        elif g=='b' and box==(-788,-2205,140,-548,-1987,154):
            t=-2005
        elif z==15 and h==58 and 'xdu/radiator' in o.mats:
            if 0<l-L-10<=4:l=L+10
            if 0<R-r-10<=4:r=R-10
            mid=(t+b)//2
            if (l>x)==(mid<y):
                b,t=_HEAT.get((g,mid),(b,t))
                if (g,mid)==('f',813):
                    # Against the flat face below the landing, not through it.
                    l,r=1350,1364
        elif z in (62,68) and ('xdu/birch' in o.mats or 'xdu/blind' in o.mats):
            mid=(t+b)//2
            if (l>x)==(mid<y) and (g,mid) in _BLINDS:
                b,t=_BLINDS[g,mid]
                if z==62:
                    b-=5
                    t+=5
        elif g=='d' and box==(-5404,900,6,-5352,972,160):
            # Keep the open cabinet clear of the lecture platform blackboard.
            b-=22
            t-=22
        elif z<138 and any(m.startswith(('xdu/blackboard','xdu/motto')) for m in o.mats):
            if 0<b-B-10<=4:b=B+10
            if 0<T-t-10<=4:t=T-10
        elif z==133 and h in (135,136) and ('xdu/tube' in o.mats or 'xdu/iron' in o.mats):
            h=138
            o.full=True
        if box!=(l,b,z,r,t,h):c.edit(o,(l,b,z,r,t,h))


def computer_desks(s):
    # F 3F–5F. These are low tables, not trim. Keep the open kneehole
    # and both real supports, including the wider uprights on 5F.
    if s.chapter!=9 or 'f' not in s.cores:return
    _,y,_,_=s.cores['f']
    desks=set()
    for o in s.boxes:
        if o.group!='f' or o.owner or not getattr(o,'legacy',False):continue
        l,b,z,r,t,h=o.b
        v=(b+t)//2-y
        if abs(v)!=142:continue
        if ((r-l,t-b,h-z)==(152,52,5) and z in (344,500,656)
                and o.mats[5]=='xdu/birch' and not o.structural):
            o.structural=True
            desks.add(((l+r)//2,y+(95 if v>0 else -95),z-34))
        elif (r-l in (6,8) and (t-b,h-z)==(44,34)
              and z in (310,466,622) and o.mats[0]=='xdu/iron'):
            o.structural=True
    # Bound only the chair paired with each table. Do not bridge the
    # aisle. Folding chairs on 3F are narrower than the office chairs.
    for p in s.props:
        if p.get('_group')!='f' or p['kind']!='chair':continue
        x,v,z=p['origin']
        if (x,v,z) not in desks:continue
        w=11 if z==310 else 13
        seat=s.box(x-w,v-w,z,x+w,v+w,z+33,HIDE,structural=True)
        seat.group,seat.tier='f',p['_tier']


def _fittings(c):
    # 15 HU stand-off at the electrical units. The stock breaker extends
    # about 8 HU behind its origin. Attach the cable, breaker and fire rack
    # to the wall rather than moving their models into the plaster.
    for p in c.s.props:
        g=p.get('_group')
        if g not in c.parts or p['kind']!='breaker' or p['yaw'] not in (-90,90):continue
        x,y,z=p['origin']
        x-=c.dx
        y-=c.dy
        if z!=70:continue
        sign=1 if p['yaw']==-90 else -1
        wall=y+15*sign
        if not any(l<=x-13 and r>=x+48 and z0==0 and h==162 and
                   (b if sign>0 else t)==wall for o,(l,b,z0,r,t,h) in c.parts[g]):
            continue
        for a,A,lo,hi,back in ((-13,13,52,88,7),(-7,7,88,156,1),(25,47,16,57,3)):
            b,t=sorted((wall,y+sign*back))
            c.put(g,(x+a,b,lo,x+A,t,hi),'iron',True)
    # Notice boards sit against the rear of three E duty desks. One board
    # originally went around the corner and into the longitudinal passage.
    for o,box in c.parts.get('e',()):
        l,b,z,r,t,h=box
        if (z,h,t-b)!=(69,142,139) or not any(m.startswith('xdu/notice__') for m in o.mats):continue
        if l==-3177:
            b+=14
            t+=14
            c.edit(o,(l,b,z,r,t,h))
        backs={-4808:(-4811,-4808),-3177:(-3176,-3173),-220:(-219,-216)}
        if l not in backs:continue
        a,A=backs[l]
        c.put('e',(a,b-2,z-2,A,t+2,h+2),'silver',True)


def _xinyuan(c):
    g='xy1'
    if g in c.parts:
        for o,box in c.parts[g]:
            l,b,z,r,t,h=box
            if not getattr(o,'legacy',False):continue
            if box==(-2943,967,6,-2444,1282,184):
                l,b=-2946,966
            elif box==(-1289,1475,6,-1024,1669,184):
                r=-1023
            elif b==1687 and t==1723 and z==0 and h==1044:
                b=1686
            elif (z,h)==(137,184) and t-b in (17,19) and set(o.mats)=={'xdu/silver'}:
                o.structural=True
            elif (z,h)==(179,183) and 'xdu/tube' in o.mats:
                h=184
                o.full=True
            elif (z,h)==(141,172) and 'xdu/deadmonitor' in o.mats:
                c.put(g,(l+7,b+5,h,r-7,t-5,179),'iron',True)
            elif (z,h)==(92,160) and 'xdu/deadmonitor' in o.mats:
                l=-2241
            elif (z,h)==(105,142) and 'xdu/deadmonitor' in o.mats:
                if b==982:c.put(g,(l+17,966,114,r-17,b,133),'iron',True)
                if t==1270:t=1271
            elif (z,h)==(25,174) and 'xdu/drpblue' in o.mats:
                z=57  # hem above the radiator
            elif l in (-2115,-2075,-2035,-1995,-1955) and any(
                    m.startswith('xdu/scare_panel_ivory') for m in o.mats):
                r+=1  # separate the desk apron and the seat back
            elif (z,h)==(6,184) and (b,t) in ((947,966),(1669,1686),(2218,2237)):
                if l==-2964:l=-2946
                if r==-1004:r=-1023
                if (r,t)==(-2407,2237):r=-2426
            elif (z,h,b)==(16,53,974) and 'xdu/radiator' in o.mats:
                b=966
            elif (z,h)==(65,94) and 'xdu/notice__1' in o.mats:
                if b==1285:b=1282
                if t==1460:t=1462
                if l==-2775:l=-2777
                if r==-2595:r=-2593
            if box!=(l,b,z,r,t,h):c.edit(o,(l,b,z,r,t,h))
        for a,A in ((-2227,-1875),(-1716,-1364)):
            c.put(g,(a,966,174,A,978,184),'iron',True)
        # The north canopy over the file stack had no landing below it.
        for a,A,end in ((-2240,-2070,1770),(-1456,-1316,1712)):
            c.put(g,(a,1686,0,A,end,6),'tile').pave=True
    g='xy2'
    if g in c.parts:
        # Tie the link into the L. Preserve the 193-HU undercroft on the
        # west, the roof overhangs and both doors in the south facade.
        for box in ((-99,4016,193,-81,4760,772),(-99,4016,790,-81,4760,1029),
                    (992,3332,0,1429,3344,138),(1429,3332,0,1485,3337,138),
                    (1485,3332,0,1488,3344,138),(992,3332,138,1489,3336,154),
                    (992,3332,154,1394,3354,772),(992,3332,790,1489,3354,1029)):
            c.put(g,box,'brick')
        c.put(g,(992,3332,772,1394,3336,790),'stone')


def _forecourts(s):
    if s.chapter==1:
        # The narrow stone apron at G is the intermediate landing
        # between the outside grade (0) and the foyer (6).
        for o in s.boxes:
            if o.group=='g' and o.b==(-528,2656,1,-288,4048,3):
                o.b=(-528,2656,0,-288,4048,3)
                o.structural=o.pave=True
                o.visual_only=False
    if 10 in s.ch.sectors:
        # Inlaid bands in the Xinyuan I plaza used to continue beyond
        # the deck, ending inside the walls of Xinyuan II. Cut at the
        # joint, just above the actual 3-HU paving.
        import shapely as geo
        x,y=(a-b for a,b in zip(_REF[10],s.campus_origin))
        deck=geo.box(x-1840,y+1712,x-784,y+4016)
        rows=[]
        for g,t,p,k in s.surfaces:
            if g!='xy1' or k!='iron' or not all(v[2]==6 for v in p):
                rows.append((g,t,p,k))
                continue
            face=geo.Polygon([v[:2] for v in p]).intersection(deck)
            if face.area<.1:continue
            edge=geo.orient_polygons(face,exterior_cw=True).exterior
            rows.append((g,t,tuple((x,y,3.35) for x,y in edge.coords[:-1]),k))
        s.surfaces=rows


def install(s):
    _forecourts(s)
    old=s.group,s.tier
    try:
        s.tier=0
        for sector in s.ch.sectors:
            if sector not in _REF:continue
            c=_Cut(s,sector)
            for g in c.parts:
                if g!='xy1':_classrooms(c,g)
            _fittings(c)
            if sector==10:_xinyuan(c)
    finally:
        s.group,s.tier=old

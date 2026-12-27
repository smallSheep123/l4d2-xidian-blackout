"""Court equipment and north-aisle spectator seats in the playable cuts.

Install on the scene after the model pass. Do not move the uprights, rails,
stair solids, pickup counters or playable court surfaces.
"""
from math import cos, sin, tau
from source import HIDE, collision_brush
from .fixtures import rod
from .south_venues import ring


def _facing(s,q,key):
    # Nylon ribbons are thinner than one HU. Unlike the old single front
    # card, each strand has its own position around and below the rim.
    s.facet(q,key)
    s.facet(q[::-1],key)


def _basket(s,x,y,h,n,knots):
    """A rolled red rim and crossed, tapered nylon drops, all in world HU."""
    _,span=ring(s,x,y,n)
    for i in range(n):
        span(i,8.1,h+.7,9.65,h+.7,'red')
        span(i,9.65,h+.7,9,h-.92,'red')
        span(i,9,h-.92,8.1,h+.7,'red')
    if not knots:return
    def row(r,z,phase,sway):
        result=[]
        for i in range(knots):
            a=(i+phase)*tau/knots
            c,t=cos(a),sin(a)
            result.append(tuple((x+r*c+sway,y+r*t,z+w) for w in (-.67,.67)))
        return result
    rings=(row(9,h-.43,0,0),row(6.65,h-6.9,.5,.33),row(4.85,h-16.2,0,.8))
    for j,(a,b) in enumerate(zip(rings,rings[1:])):
        for i,(l,r) in enumerate(a):
            for k in (i,(i+(1 if j else -1))%knots):
                u,v=b[k]
                _facing(s,(l,r,v,u),'ws_post')
    # The final row of knots is tied off around the throat, which stays
    # open. Share all hem vertices with the ends of the nylon strands.
    for i,(l,r) in enumerate(rings[-1]):
        u,v=rings[-1][i-1]
        _facing(s,(l,r,v,u),'ws_post')


def _seats(s,o,count):
    # Retain the original pedestal as a low steel rail. Each pan rests on
    # the same tread as before, projecting towards the pitch (-Y). The row
    # immediately north of the aisle retains the occasional folded pan.
    l,b,z,r,t,h=o.b
    pitch=(r-l)/count
    v=(t+b)/2
    o.b=l,b+1,z,r,t-1,z+9
    o.mats=['xdu/iron']*6
    o.full=o.visual_only=True
    for j in range(count):
        u=l+(j+.5)*pitch
        edge=pitch/2-1
        lifted=(j+int(r))%13==6
        sections=((-2,6,edge-.5),(-4,23,edge-.6),(-1,25,edge-2),
                  (1.8,11,edge),(9 if lifted else 16,18 if lifted else 10,edge-1),
                  (11 if lifted else 17,15.8 if lifted else 7.8,edge-1.4))
        left,right=[[(u+side*w,v-d,z+h) for d,h,w in sections] for side in (-1,1)]
        for i,key in enumerate(('silver','ws_post','ws_post','ws_post','silver','iron')):
            k=(i+1)%6
            s.facet((left[i],right[i],right[k],left[k]),key)
        for a in (4,5,0,1):
            k=(a+1)%6
            s.facet((left[3],left[a],left[k]),'silver')
            s.facet((right[3],right[k],right[a]),'silver')


def _offstage(s):
    """Reserve detail for the courts when the team can reach the court.

    Cuts 7 and 14 include only a sliver of the far west table yard, with
    unmatched pedestals or tops. Keep the terrace, perimeter and floodlights.
    Keep all four rows in the field and lake cuts. Do not trim active streets.
    """
    if s.chapter not in (7,14):return
    from shapely import box
    def keep(o):
        l,b,z,r,t,h=o.b
        if o.group=='west_sports' and (o.mats[0],z,h) in (
            ('xdu/blue',29,33),('xdu/stone',2,29),('xdu/ws_post',33,39)):
            assert s.cordon_zone.distance(box(l,b,r,t))>550, (s.chapter,o.b)
            return False
        # Small repeated roof and sill trims on background apartment
        # elevations. No load-bearing walls, glazing, thresholds or lights.
        if s.chapter==14 and o.group.startswith('lv_') and not o.owner and not collision_brush(o):
            if len(set(o.mats))==1 and ((h-z<=11 and o.mats[0] in ('xdu/plaster','xdu/stone')) or
                                       (h-z==909 and o.mats[0]=='xdu/silver')):
                if s.cordon_zone.distance(box(l,b,r,t))>640:return False
        if (s.chapter==14 and (o.group.startswith('lv_') or o.group=='zc')
                and getattr(o,'visual_only',False) and not o.owner and not collision_brush(o)
                and len(set(o.mats))==1 and s.cordon_zone.distance(box(l,b,r,t))>640):
            # Thin reveals, the rear shelf lips and the underside fluorescent
            # tubes are modelled at full detail where the shops are playable.
            # Shop worktops under the surviving screens and cups are only
            # 4 HU thick. Keep these supports with the counter bases.
            if o.group=='zc' and (z,h,o.mats[0])==(49,53,'xdu/wood'):return True
            if o.group=='zc' and h-z<=16 and o.mats[0] in (
                    'xdu/iron','xdu/tube','xdu/plaster','xdu/silver','xdu/paper','xdu/wood'):return False
            if o.group.startswith('lv_') and h-z<=26 and o.mats[0] in (
                    'xdu/stone','xdu/iron','xdu/tube','xdu/silver','xdu/ceiling'):return False
        return True
    s.boxes=[o for o in s.boxes if keep(o)]
    if s.chapter==14:
        # #21 is across the fenced court. Keep the entire curved glass and
        # matching masonry, omit only its 4–8 HU applied bars in the distance.
        def fine_bar(g,t,p,m):
            if g!='lv_21' or m not in ('plaster','silver'):return False
            return (min(v[2] for v in p)>=180 and max(v[2] for v in p)<920
                    and s.cordon_zone.distance(box(*p[0][:2],*p[2][:2]))>950)
        s.surfaces=[f for f in s.surfaces if not fine_bar(*f)]


def _backstay(s,x,y,d):
    # Padded frame, twin triangulated steel stays and caster brackets.
    # Positive d points from the backboard towards the counterweight.
    from .lakeside import _Frame
    f=_Frame(s,x,y,0 if d==1 else 180)
    for v in (-1,1):
        # A stocky telescopic tube laps over both mounting lugs.
        f.bar((692,v*8,86),(594,v*6,134),3.42,'wr_zinc',6)
        f.bar((692,v*8,86),(647,v*7,108),4.35,'iron',6)
        f.box(690,v*8-5,78,696,v*8+5,97,'rb_gasket')
        f.box(583,v*6-3,130,604,v*6+3,134,'iron')
        for u in (684,768):
            f.box(u-6,33.4*v-1.2,8,u+6,33.4*v+1.2,19,'iron')
            f.lathe(u,34*v,12,sorted([(0,4.6,'rb_gasket'),(v*2.36,4.6,'rb_gasket'),
                              (v*2.46,2.1,'silver'),(v*2.77,2.1,'silver')]),8)
    for x0 in (688,753):
        f.box(x0-1.3,-34.4,7,x0+1.3,34.4,35.3,'rb_gasket')
    f.box(706,-25,85,715,25,88,'rb_gasket')
    # Lugs at the back of the board. Do not cover its scoring side.
    for v in (-23,23):
        f.bar((522,v,128),(573,0,142),2.4,'wr_zinc',6)
        f.box(515,v-7,122,523,v+7,134,'wr_zinc')


def _indoor(s,items,out):
    if 'sport' not in s.cores:return
    x,y,_,_=s.cores['sport']
    s.group='sport'
    for d in (-1,1):_backstay(s,x,y,d)
    for o in items:
        if o.group!=s.group or o.owner:continue
        l,b,z,r,t,h=o.b
        if (r-l,t-b,z,h) in ((186,14,134,146),(1280,4,194,199),(1280,3,178,181),
                              (1280,10,152,162),(4,4,162,194)):
            o.full=True
        if 'xdu/hoop' in o.mats and z==112 and h==166:
            # Pick up the red toe of each existing cantilever.
            side=1 if l<x else -1
            _basket(s,(l+r)/2+15*side,(b+t)/2,125.5,12,8)
            out['baskets']+=1
        if collision_brush(o):continue
        for key,offset,n in (('arena_row9',511,9),('arena_row16',679,16),('arena_row16',711,16)):
            if 'xdu/'+key in o.mats and (b+t)/2==y+offset:
                _seats(s,o,n)
                out['seats']+=n


def _park(s,items,out):
    s.group='invengo_park'
    # The structural foot and padded mast survive the sector cut further
    # than tier 1 decorative boards. Recover exactly the matching heads.
    boards={((o.b[0]+o.b[3])/2,(o.b[1]+o.b[4])/2) for o in items
            if o.group==s.group and 'xdu/so_board' in o.mats}
    for o in items:
        if o.group!=s.group or o.owner:continue
        l,b,z,r,t,h=o.b
        if (r-l,t-b,z,h)!=(12,10,17,101):continue
        x,y=(l+r)/2,(b+t)/2
        # Local Y terminus of the painted strips in south_venues.basketball.
        v=y+s.campus_origin[1]
        sign=1 if v in (241*48+7,280*48+7,295.5*48+7) else -1
        centre=y+sign*57
        if (x,centre) not in boards:
            face=3 if sign>0 else 2
            p=s.box(x-34,centre-2,112,x+34,centre+2,152,'iron',
                    sides={face:'so_board'},mode='fit')
            p.full=p.visual_only=True
            rod(s,(x,y,96),(x,y+sign*65,116),4.3,o.mats[0][4:],3)
            out['heads']+=1
        _basket(s,x,y+sign*73,116,10,6)
        out['baskets']+=1


def _racquet(s,o,out):
    l,b,z,r,t,h=o.b
    y=(b+t)/2
    tennis=z==4
    # Maintain the established playable boundary, with a small dip in
    # the top tape and a centre strap instead of a rigid horizontal bar.
    drop=6 if tennis else 2
    def point(i):
        a=i/3-1
        sag=1-a*a
        return (l+(r-l)*i/6,y+1.38*sag,h+3-drop*sag)
    o.mats=[HIDE]*6
    for i in range(6):
        x,v,p=point(i)
        X,V,P=point(i+1)
        s.facet(((x,y,z),(x,v,p-3),(X,V,P-3),(X,y,z)),'scare_goalnet')
        # Four faces of the webbing, with a dark shadow below the seam.
        for a,A,m in ((-1.24,1.24,'ws_post'),(1.24,-1.24,'silver')):
            u=p if a<0 else p-3.6
            U=P if a<0 else P-3.6
            s.facet(((x,v+a,u),(x,v+A,u),(X,V+A,U),(X,V+a,U)),m)
            q=((x,v+a,p),(X,V+a,P),(X,V+a,P-3.6),(x,v+a,p-3.6))
            s.facet(q if a<0 else q[::-1],'ws_post')
        bb=(round(x),b,z,round(X),t,round((p+P)*.5))
        if i==0:o.b=bb
        else:s.box(*bb,HIDE,structural=True)
    if tennis:
        m=(l+r)/2
        q=s.box(m-2,y-2,z,m+2,y+4,h-3,'ws_post')
        q.full=q.visual_only=True
    for x,side in ((l,-1),(r,1)):
        rod(s,(x,y,h-12),(x+side*8,y,h-12),3.7,'iron',6)
        rod(s,(x+side*7,y,h-12),(x+side*7,y+1,h-5),1.25,'silver')
    out['nets']+=1


def _courts(s,items,out):
    for o in items:
        if o.group not in ('south_courts','west_sports') or o.owner:continue
        s.group=o.group
        l,b,z,r,t,h=o.b
        if 'xdu/scare_basket_net' in o.mats:
            x=(l+r)/2
            if s.chapter==14:
                # At the far boundary the nylon strands are sub-pixel. Keep
                # the rolled rim, its thickness, the post and backboard.
                from shapely import Point
                far=s.cordon_zone.distance(Point(x,b))>940
                _basket(s,x,b,115,7,0 if far else 4)
            elif s.chapter==5:
                _basket(s,x,b,115,8,5)
            else:
                _basket(s,x,b,115,10,7)
            out['baskets']+=1
        if 'xdu/scare_goalnet' in o.mats and t-b==4 and r-l>=300:
            _racquet(s,o,out)


def install(s):
    if hasattr(s,'sports_depth'):return
    _offstage(s)
    if s.chapter not in (2,3,5,6,14,15):return
    old=s.group,s.tier
    s.tier=0
    out=dict(baskets=0,heads=0,seats=0,nets=0)
    try:
        groups={'west_sports','south_courts','invengo_park'}
        def old_display(o):
            if o.group not in groups or o.owner or collision_brush(o):return False
            if any(m in o.mats for m in ('xdu/scare_so_net','xdu/scare_basket_net','xdu/scare_hoop')):
                return True
            return (o.b[2] in (43,61) and o.b[3]-o.b[0]>300 and o.b[4]-o.b[1]==4
                    and 'xdu/ws_post' in o.mats)
        # Existing flat rim ribbons are separate geometry, even on cuts
        # where their support has already been culled.
        s.surfaces=[row for row in s.surfaces if not (
            row[0] in groups and row[3]=='red' and all(114<=pt[2]<=117 for pt in row[2]))]
        items=s.boxes
        s.boxes=[o for o in items if not old_display(o)]
        if s.chapter==2:_indoor(s,items,out)
        if s.chapter in (2,3):_park(s,items,out)
        else:_courts(s,items,out)
        s.sports_depth=out
    finally:
        s.group,s.tier=old

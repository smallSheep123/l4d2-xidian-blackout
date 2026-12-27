"""A small accessible water-treatment service loop within the natatorium.

The partial basement and circulation plant are documented separately. The
stairs, room positions and service route below the training wing are inferred.
The two physical stair flights share their exact dimensions with the NAV data.
"""
from math import cos,sin,tau
from source import HIDE
from .fixtures import prop,rod

L,B,R,T=44208,11504,45168,13984
LOW,HIGH=-175,-18
HOLES=((L,B+8,L+480,B+152),(L+480,T-160,R,T-16))
STAIRS=((L,B+80,1,0,144,15,32,-12),(R,T-88,-1,0,144,15,32,-12))


def _minus(rects,hole):
    """Disjoint top and underside surfaces, including narrow returns."""
    a,b,A,Q=hole
    for l,v,r,t in rects:
        x,y,X,Y=max(l,a),max(v,b),min(r,A),min(t,Q)
        if x>=X or y>=Y:
            yield l,v,r,t
            continue
        for u,w,U,W in ((l,v,r,y),(l,Y,r,t),(l,y,x,Y),(X,y,r,Y)):
            if u<U and w<W:yield u,w,U,W


def _cut(bounds):
    spans=[bounds]
    for hole in HOLES:spans=list(_minus(spans,hole))
    return spans


def _wall(s,l,b,r,t,m='uc_ceramic',*,z=LOW,h=HIGH,sides=None):
    o=s.box(L+l,B+b,z,L+r,B+t,h,m,sides=sides,structural=True)
    o.under='wall'
    return o


def _skin(s,l,b,z,r,t,h,m,faces=(0,1,2,3,4,5),mode='tile'):
    return s.skin(L+l,B+b,z,L+r,B+t,h,m,faces,mode)


def _light(s,u,v,z=HIGH,*,across=False,c=(79,104,112),radius=364):
    x,y=L+u,B+v
    a,b=(9,54) if across else (54,9)
    s.skin(x-a-3,y-b-3,z-6,x+a+3,y+b+3,z,'iron',(0,1,2,3,4))
    if c:
        s.skin(x-a,y-b,z-8,x+a,y+b,z-6,'tube',(4,))
        s.pools.append((x,y,z-35,c,radius))


def _route(s):
    # Preserve every ground-level feature outside these two openings. Only
    # split the 5-HU-high paving of the training wing, never the old pool.
    tile,=[o for o in s.boxes if o.group=='swim' and
           o.b==(44026,11472,0,45312,14016,5) and getattr(o,'pave',False)]
    s.boxes.remove(tile)
    s.tier=tile.tier
    for a,v,A,V in _cut((44026,11472,45312,14016)):
        s.pave(a,v,0,A,V,5,'tile').under='top'
    s.tier=2
    for a,v,A,V in _cut((L,B,R,T)):
        s.box(a,v,HIGH,A,V,0,'stone',sides={4:'ceiling'},structural=True).under='slab'
        s.pave(a,v,-180,A,V,LOW,'uc_floor').under='floor'
    for i,(x,y,dx,_,w,n,d,h) in enumerate(STAIRS):
        for j in range(n):
            a,A=sorted((x+j*d*dx,x+(j+1)*d*dx))
            H=5+h*(j+1)
            s.pave(a,y-w//2,-180,A,y+w//2,H,'stone',sides={5:'deck'}).under='stair'
            k=a if dx>0 else A-5
            s.skin(k,y-w//2,H,k+5,y+w//2,H+1,'silver',(5,))
        # The rail guards only the drop, never the open top of the stair.
        # A low kick plate and two steel tubes leave the lower flight visible.
        lo,hi=sorted((x,x+dx*n*d))
        q=y+dx*(w//2+5)
        end=x+dx*(n*d+5)
        for a,v,A,V in ((lo,q-5,hi,q+5),(end-5,y-72,end+5,y+72)):
            s.box(a,v,5,A,V,56,HIDE,structural=True).under='rail'
            s.skin(a,v,5,A,V,13,'stone',(0,1,2,3,5))
            for z in (31,53):
                s.skin(a,v,z,A,V,z+4,'silver',(0,1,2,3,4,5))
        for j in range(5):
            k=x+dx*(j*118+4)
            s.skin(k-3,q-3,13,k+3,q+3,54,'iron',(0,1,2,3))
        for Y in (y-68,y+68):
            s.skin(end-3,Y-3,13,end+3,Y+3,54,'iron',(0,1,2,3))
        # Handrail follows each run, avoiding both side-by-side egress paths.
        for Y in (y-65,y+65):
            rod(s,(x+dx*6,Y,33),(x+dx*472,Y,-141),2.8,'silver',6)
            for k in (16,240,464):
                z=5-12*(1+k//32)
                u=x+dx*k
                s.skin(u-2,Y-2,z,u+2,Y+2,z+35,'iron',(0,1,2,3))
        s.pools.append((x+dx*282,y,-24,(55,99,86),238))
    # North and south side returns are flush with the exposed stair edges.
    for span in ((0,0,960,8),(0,2464,960,2480),
                 (0,152,16,2464),(944,8,960,2320),
                 (16,152,480,164),(480,2308,944,2320)):
        _wall(s,*span)
    _skin(s,286,7,-94,377,11,-71,'uc_way',(3,),'fit')
    _skin(s,582,2461,-94,673,2466,-71,'uc_way',(2,),'fit')
    _light(s,691,86,c=(85,102,73))
    _light(s,261,2392,c=(62,107,93))


def _plant(s):
    # Service doors on opposite sides force a change of direction without
    # slowing progress with an interaction or requiring a key.
    for span in ((16,274,525,290),(765,274,944,290),
                 (16,2165,150,2183),(366,2165,944,2183)):
        _wall(s,*span,'plaster')
    for a,b,A in ((525,274,765),(150,2165,366)):
        _wall(s,a,b,A,b+16,'iron',z=-48)
        # A narrow reveal stands proud of the plaster on both sides.
        # It is visual only. Keep width and headroom of the portal.
        for X in (a-7,A-1):
            _skin(s,X,b-6,LOW,X+8,b+24,-51,'iron')
        _skin(s,a-12,b-6,-51,A+12,b+24,-45,'silver')
    # A lowered pool soffit gives 123 HU at the lowest passable point.
    # No pipe, cabinet or hanging fixture occupies this headroom.
    # basins.slab later cuts the central tray to the slab line. Close the
    # structural returns at both ends, down to the underside of the bed.
    # The northeast plant pier already closes the final 172 units.
    _wall(s,16,760,944,1672,'stone',z=-52)
    _wall(s,16,752,944,760,'stone',z=-52)
    _wall(s,16,1672,772,1680,'stone',z=-52)
    _wall(s,308,864,694,1456,'uc_ceramic',h=-52)
    for a in (58,890):
        _skin(s,a-8,906,-175,a+8,1574,-174,'uc_grate',(5,),'fit')
    for v,a in ((907,17),(1368,927)):
        _skin(s,a,v,-107,a+16,v+73,-96,'tube',(0,1,2,3,5))
        s.pools.append((L+a+(59 if a<200 else -59),B+v+39,-94,(38,80,83),267))
    for a in (308,694):
        for v in (864,1386):
            _skin(s,a-9,v,-174,a+9,v+70,-52,'stone',(0,1,2,3))
    _wall(s,22,1115,104,1296,'iron',h=-93,sides={1:'locker'})
    _wall(s,772,1649,944,1788,'plaster',h=-52)
    _wall(s,772,1672,944,1788,'plaster',z=-52)
    _skin(s,813,1788,-143,887,1791,-70,'uc_record',(3,),'fit')
    _light(s,193,441)
    _light(s,721,424,c=(70,102,133))
    _light(s,510,761,c=None)
    _light(s,391,1857,c=(115,83,51))
    _light(s,751,1998,c=None)


def _pipe(s,a,b,r,m='iron',n=8):
    x,y,z=a;u,v,h=b
    rod(s,(x+L,y+B,z),(u+L,v+B,h),r,m,n)


def _vessel(s,x,y,live):
    # The field photograph shows a flanged lid, two sight glasses, controls
    # mounted directly on the cylinder and a separate front valve manifold.
    def at(r,z,i):
        a=tau*i/16
        return (round(L+x+r*cos(a),4),round(B+y+r*sin(a),4),z)
    profile=[(19,-161),(41,-153),(43,-146),(43,-73),(46,-73),
             (46,-70),(43,-70),(38,-63),(23,-59),(9,-57)]
    for k,((r,z),(R,Z)) in enumerate(zip(profile,profile[1:])):
        m='silver' if k in (3,4,5) else 'iron'
        for i in range(16):
            s.facet((at(r,z,i),at(R,Z,i),at(R,Z,i+1),at(r,z,i+1)),m)
    for u in (-29,29):
        _skin(s,x+u-3,y-27,LOW,x+u+3,y-20,-150,'iron')
    for k in (-128,-90):
        _skin(s,x-30,y-42,k-7,x-15,y-34,k+7,'iron')
        _skin(s,x-29,y-43,k-6,x-16,y-41,k+6,'uc_dial',(2,),'fit')
    _skin(s,x-6,y-54,-138,x+27,y-35,-76,'silver')
    _skin(s,x-6,y-55,-138,x+27,y-54,-76,'uc_control',(2,),'fit')
    if live:
        _skin(s,x+2,y-56,-100,x+19,y-55,-91,'tube',(2,))
        s.pools.append((L+x+10,B+y-78,-99,(33,69,86),146))
    _pipe(s,(x,y,-58),(x,y,-28),9)
    _pipe(s,(x-41,y,-105),(x-61,y,-105),7)
    _pipe(s,(x-61,y,-105),(x-61,y,-142),7)
    _pipe(s,(x-61,y,-142),(x-61,y-75,-142),7)
    _pipe(s,(x-60,y-73,-145),(x-60,y-73,-109),4,'silver',6)
    # Open-spoke valve wheels rather than square handles.
    def rim(i,r):
        a=tau*i/12
        return (round(L+x-60+r*cos(a),3),B+y-74,round(-103+r*sin(a),3))
    for i in range(12):
        face=(rim(i,14),rim(i,11),rim(i+1,11),rim(i+1,14))
        s.facet(face,'iron');s.facet(face[::-1],'iron')
    for dx,dz in ((11,0),(0,11)):
        _pipe(s,(x-60-dx,y-74,-103-dz),(x-60+dx,y-74,-103+dz),1.6,'iron',4)


def _filters(s):
    # One hull under the bank. The two gaps between the vessels contain the
    # manifold, blue frame and wet return pipes, not a player-sized passage.
    _wall(s,153,539,669,703,HIDE,h=-52)
    _skin(s,153,539,LOW,669,703,LOW+7,'stone')
    for x in (236,418,600):
        _vessel(s,x,626,x==418)
    for x in (171,647):
        _skin(s,x-5,682,-168,x+5,692,-22,'uc_steel')
        _skin(s,x-5,497,-36,x+5,715,-29,'uc_steel')
        _pipe(s,(x,551,-142),(x,551,-168),7,'silver')
    _skin(s,43,677,-39,921,687,-27,'uc_steel')
    _pipe(s,(153,551,-142),(669,551,-142),12,'iron',10)
    for x in (160,225,339,504,567,659):
        _pipe(s,(x-3,551,-142),(x+3,551,-142),14,'silver')
    _pipe(s,(16,626,-27),(944,626,-27),10,'iron',10)
    for k in (44,80,862):
        _pipe(s,(k,290,-34),(k,752,-34),10,'silver')
        _pipe(s,(k,475,-34),(k,487,-34),14,'uc_steel')
    for x in (302,564,781):
        _skin(s,x,319,-175,x+11,527,-174,'uc_grate',(5,),'fit')
    # Lower-course insets and equipment doors in the concrete pool shell.
    for x,right in ((308,False),(694,True)):
        u=x+1 if right else x-2
        _skin(s,u,1081,-174,u+1,1266,-62,'ed_louvre',(int(right),),'fit')
        for k in (1076,1169,1263):
            _skin(s,x-6,k,-174,x+6,k+9,-59,'iron',(0,1,2,3))
        _skin(s,x-7,876,-145,x+7,1456,-140,'uc_steel',(0,1))
    for x in (58,141,808):
        _pipe(s,(x,1672,-36),(x,2165,-36),8)
        _pipe(s,(x,1811,-36),(x,1819,-36),11,'silver')


def _service(s):
    # One dry inspection point with an abandoned shift desk. The spare jug
    # remains on the floor beside it, not balanced on the narrow desk.
    _wall(s,430,1997,632,2165,'iron')
    # The short central starter sits between two taller, vented panels.
    _skin(s,502,1992,-153,562,1997,-37,'uc_control',(2,),'fit')
    for x in (435,568):
        _skin(s,x,1991,-171,x+59,1997,-26,'silver',(0,1,2))
        _skin(s,x+4,1989,-162,x+55,1991,-137,'ed_louvre',(2,),'fit')
        _skin(s,x+9,1989,-70,x+47,1991,-41,'iron',(2,))
        _skin(s,x+14,1988,-67,x+42,1989,-44,'uc_dial',(2,),'fit')
        _skin(s,x+48,1986,-112,x+52,1991,-86,'iron')
    _skin(s,430,1982,-30,632,1997,-24,'iron')
    _skin(s,38,164,-174,277,168,-43,'ed_louvre',(3,),'fit')
    for x in (41,273):_skin(s,x-4,164,LOW,x+4,174,-38,'iron')
    _wall(s,771,1794,923,1843,'wood',h=-140)
    _skin(s,768,1792,-143,926,1846,-137,'stone')
    for x in (788,831,875):
        _skin(s,x,1843,-163,x+22,1847,-157,'silver')
    prop(s,'landline','interiors/phone',L+795,B+1816,-137,106)
    prop(s,'clipboard','interiors/clipboard01',L+849,B+1819,-137,-16)
    prop(s,'desklamp','interiors/lamp_table01',L+902,B+1810,-137,140)
    prop(s,'foldingChair','interiors/foldingchair',L+801,B+1880,LOW,-66)
    prop(s,'flask','interiors/waterbottle',L+935,B+1826,LOW,0)
    _wall(s,18,344,84,417,HIDE,h=-131)
    prop(s,'cart','equipment/cart_utility_01',L+51,B+379,LOW,90)
    prop(s,'opencase','waterfront/suitcase_open',L+902,B+1961,LOW,-87)
    prop(s,'mop','unique/mopbucket01',L+67,B+2105,LOW,19)
    # Fix the exit plates to the lintels facing back into the room.
    _skin(s,215,2161,-46,301,2165,-24,'uc_way',(2,),'fit')
    _skin(s,597,290,-46,683,294,-24,'uc_way',(3,),'fit')
    _skin(s,134,2160,-54,375,2188,-49,'uc_steel')
    _skin(s,557,265,-54,734,293,-49,'uc_steel')
    _light(s,108,1830,c=(64,86,93),radius=280,across=True)
    s.pools.append((L+737,B+1839,-89,(110,74,40),280))


def build(s,p):
    """Run once at the end of landscape(), after the plaza depression."""
    old=s.group,s.tier
    s.group='swim'
    if not hasattr(s,'underpasses'):s.underpasses=[]
    if not hasattr(s,'depressions'):s.depressions=[]
    assert not any(r['group']=='swim' for r in s.underpasses)
    s.depressions.append((L,B,R,T,-180))
    s.underpasses.append(dict(group='swim',bounds=(L,B,R,T),floor=LOW,
                             ceiling=HIGH,top=5,holes=list(HOLES),stairs=list(STAIRS)))
    _route(s)
    _plant(s)
    _filters(s)
    _service(s)
    s.look('终南游泳馆 · 南侧检修梯',(L-91)/48,(B+80)/48,0,5)
    s.look('终南游泳馆 · 水处理设备间',(L+732)/48,(B+388)/48,144,LOW)
    s.look('终南游泳馆 · 夜班巡检台',(L+682)/48,(B+2045)/48,-48,LOW)
    s.group,s.tier=old

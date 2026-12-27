"""Open steelwork and workshop doors on the approach to the solar mast."""
from math import atan2,degrees
from source import HIDE
from .lakeside import _Frame
from .fixtures import rod


def _rings(s):
    # The two narrow galleries retain their oblique skins, original curves
    # and soffits. The mesh between rails is replaced with actual bracing.
    keep=[]
    frames=[]
    for item in s.surfaces:
        g,t,p,m=item
        if g=='solar' and m=='scare_tower':frames.append(p)
        else:keep.append(item)
    assert len(frames)==48
    s.surfaces[:]=keep
    for i,q in enumerate(frames):
        a,b,c,d=q
        rod(s,a,b,3.2,'wr_zinc')
        rod(s,b,d,2.65,'iron')
        if i%3==1:rod(s,a,c,2.65,'wr_zinc')


def _leg(s,o,n):
    l,b,z,r,t,h=o.b
    x=(l+r)/2
    y=(b+t)/2
    # The lower protection cabinet is opaque to players and bullets.
    # Clear the hollow upper part between the four continuous steel uprights.
    o.b=(l,b,z,r,t,144)
    o.mats=['xdu/so_rib']*4+[HIDE,'xdu/iron']
    f=_Frame(s,x,y,0)
    for j in (-1,1):
        for i in (-1,1):
            u,v=63*j,63*i
            f.box(u-6,v-6,51,u+6,v+6,64,'wr_zinc')
            f.box(u-6,v-6,135,u+6,v+6,150,'iron')
    f.box(-66,-66,143,66,66,150,'wc_metal','wr_zinc')
    marks=[148,295,446,607,769,932,1095,1295,1495,1695,1902,2110,
           2317,2516,2718]
    # From the previous district keep all the bracing and rungs but use
    # a triangular cross-section for ironwork thinner than five units.
    beam=3 if s.chapter==5 else 4
    for j in range(4):
        a=_Frame(s,x,y,90*j)
        # Steel access door, lock rail and vent fins. Back and flanks
        # are maintenance panels, never a walk-through door.
        if j==n:
            a.box(-51,64,54,51,65.3,131,'iron')
            for u in (-49,1):
                a.box(u,65.3,56,u+48,66.7,129,'wc_metal')
                for z in (62,69,76,83,90):
                    a.box(u+5,66.7,z,u+43,68,z+2,'iron')
            a.box(-13,66.7,100,13,69,104,'wr_zinc')
            a.box(-4,69,94,4,71,102,'iron')
            a.box(-27,65,134,27,76,140,'iron')
            a.box(-23,66,131,23,75,134,'tube')
            s.pools.append((*a.pt(0,122,114),(76,91,95),239))
        for k,(lo,hi) in enumerate(zip(marks,marks[1:])):
            if lo not in (148,446,1095,1695,2317):
                a.box(-62,58,lo-2,62,66,lo+2,'wr_zinc')
            # Offset diagonals lie on opposite flanges of the column.
            e=1 if (k+j)%2 else -1
            a.bar((-62*e,65,lo),(62*e,65,hi),4.6,'wr_zinc',beam)
            if k<3 or k%3==1:
                a.bar((62*e,61,lo),(-62*e,61,hi),3.4,'iron',beam)
    for x1 in (-14,14):
        f.bar((x1,-46,150),(x1,-46,1095),2.4,'iron')
    for i in range(168,1090,18):f.bar((-14,-46,i),(14,-46,i),1.9,'wr_zinc',beam)


def _doors(s,o):
    l,b,z,r,t,h=o.b
    east=o.mats[1]=='xdu/ws_hangar'
    if east:
        f=_Frame(s,r,(b+t)/2,-90)
        width=t-b
    else:
        f=_Frame(s,(l+r)/2,b,180)
        width=r-l
    # The workshop remains shut. Recess all trim within the jambs.
    o.structural=True
    def u(px):return (512-px)*width/1024
    def v(px):return h-px*(h-z)/256
    for k in range(9):
        x=u(6+126*k)
        if k==1:
            f.box(x-2,0,v(84),x+2,4,h-3,'iron')
        else:
            f.box(x-2,0,z,x+2,4,h-3,'iron')
        if k%2==0:
            f.box(x-5,1,154,x+5,6,169,'wr_zinc')
    for px in (57,163):
        a=u(px)
        f.box(a-2,0,z,a+2,4,v(86),'wc_metal')
    f.box(u(163),0,v(86),u(57),5,v(86)+4,'wr_zinc')
    for px in (69,150):
        a=u(px)
        f.box(a-1.3,0,v(163),a+1.3,2.8,v(104),'iron')
    for px in (104,163):
        f.box(u(150),0,v(px)-1,u(69),3.4,v(px)+1,'wr_zinc')
    for px in (89,109,129):
        f.box(u(px)-.7,.1,v(163),u(px)+.7,2.7,v(104),'iron')
    f.box(u(156),0,v(189),u(135),4,v(182),'wr_zinc')
    for p in (498,516):
        x=u(p)
        f.box(x-1.6,4,v(155),x+1.6,8,v(115),'silver')
        for h in (v(155),v(115)):
            f.box(x-1.7,0,h-1.8,x+1.7,7,h+1.8,'iron')
    for y in (16,99,146):
        for i in range(2,8):
            x=u(6+126*i)
            f.box(x-6,4,y-1.7,x+6,5.5,y+1.7,'wc_metal')
    s.pools.append((*f.pt(width/2-56,33,112),(61,72,77),315))


def _posts(s):
    # Keep the actual lamp positions when opening up the planting strips.
    from .commons import PATH_LAMPS as positions
    done=[]
    spans=list(getattr(s,'wood_lamps',()))
    for g,t,q,m in tuple(s.surfaces):
        if g!='garden_edge' or m!='scare_rd_wire':continue
        x,y,_=q[0]
        key=round(x+s.campus_origin[0]),round(y+s.campus_origin[1])
        if key in positions:spans.append(((x,y),q[2][:2],positions[key],key))
    for (x,y),(a,b),c,key in spans:
        f=_Frame(s,x,y,degrees(atan2(b-y,a-x)))
        # Park rails no longer shield these posts. Use the shaft's own
        # rotated footprint, leaving the cantilever above head height.
        f.box(c-4,-10,0,c+4,-2,159,'iron',solid=True)
        for h in (42,111):
            f.box(c-7,-11,h,c+7,3,h+5,'wr_zinc')
        f.box(c-2,-8,152,c+2,28,157,'wr_zinc')
        f.bar((c,-7,128),(c,22,152),1.53,'iron')
        f.box(c-14,18,148,c+14,38,152,'iron')
        f.box(c-11,20,146,c+11,36,148,'tube')
        s.pools.append((*f.pt(c,59,122),(124,95,65) if c!=270 else (65,86,103),393))
        done.append(key)
    assert set(done)<=set(positions) and len(done)==len(set(done)),done
    s.path_lights=done


def install(s):
    if s.chapter not in (5,6) or hasattr(s,'open_towers'):return
    old=s.group,s.tier
    try:
        s.group,s.tier='solar',0
        legs=[]
        doors=[]
        for o in s.boxes:
            if o.group!='solar':continue
            if 'xdu/scare_tower' in o.mats:legs.append(o)
            if 'xdu/ws_hangar' in o.mats:doors.append(o)
            if o.b[2]==30 and o.b[5]==2733:
                o.visual_only=False
                o.structural=True
        assert len(legs)==3 and len(doors)==2
        _rings(s)
        for i,o in enumerate(legs):_leg(s,o,(1,2,0)[i])
        for o in doors:_doors(s,o)
        s.open_towers=len(legs)
        if s.chapter==6:
            s.group='path_lights'
            _posts(s)
    finally:
        s.group,s.tier=old


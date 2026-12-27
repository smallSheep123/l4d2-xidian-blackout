"""East gate approach, chapter one. Apply in local HU after lakeside.

Keep vehicles on the tiled apron and the crossing open. The waiting area
and inspection station are set back on separate patches of empty turf.
"""
from math import cos, sin, tau

from source import HIDE
from . import bikes, traffic
from .lakeside import _Frame, _prism
from .planar import shaped


def _solid(s, *bounds):
    return s.box(*bounds, HIDE, structural=True)


def _van(s):
    """An ordinary parked van. Leave the two scripted alarm cars alone."""
    x,y,z,a = 5228,3532,2.44,187
    body = traffic.CARS['van']
    for k,suffix in (('car',''),('glass','_glass')):
        s.prop(k,traffic.VEHICLE+body.name+suffix+'.mdl',x,y,z,a-body.axis)
        if k == 'car':
            s.props[-1]['tint'] = (157,164,158)
    for l,r,w,h in body.pieces:
        shaped(s,traffic.frame(x,y,a,l,r,-w,w),2,2+h)
    # Keep two cones on the shoulder, with a crate on the loading side.
    for u,v,yaw in ((5078,3460,71),(5376,3450,18)):
        s.prop('cone',traffic.CONE,u,v,1.7,yaw)
    s.prop('case','models/props_fairgrounds/anvil_case_casters_32.mdl',
           5390,3544,1.7,-6)
    _solid(s,5375,3529,2,5405,3559,36)
    f = _Frame(s,5390,3544,0,36.7)
    f.box(-12,-10,0,11,10,10,'wood','ws_shade')
    f.box(-3,-10.1,.1,1,10.1,10.18,'sheet')
    f.box(-10,-8,10.15,-5,3,10.31,'paper')
    _solid(s,5378,3534,37,5401,3554,47)


def _tent(s):
    f = _Frame(s,3260,3500,0,2)
    s.pave(3178,3418,0,3342,3582,2,'rd_rough')
    # Pitched cloth, a folded edge and a gathered rear curtain. Two
    # separate long sections put a slight sag between successive rafters.
    for sign in (-1,1):
        for j in range(4):
            l,r = -80+j*40,-40+j*40
            e = 105 if j%2 == 0 else 102
            E = 105 if j%2 else 102
            roof = (f.pt(l,0,141),f.pt(r,0,141),
                    f.pt(r,sign*81,E),f.pt(l,sign*81,e))
            # The eaves dip but the ridge stays horizontal. Split at
            # the sewn diagonal so each side is genuinely planar.
            for tri in ((roof[0],roof[1],roof[2]),(roof[0],roof[2],roof[3])):
                q = tri[::-1] if sign>0 else tri
                s.facet(q,'nt_pad')
                s.facet(q[::-1],'ws_metal')
            hem = [f.pt(l,sign*81,e-9),f.pt(r,sign*81,E-9),roof[2],roof[3]]
            s.facet(hem,'blue')
            s.facet(hem[::-1],'blue')
            f.bar((l,sign*81,e-8),(r,sign*81,E-8),1.1,'nt_rim')
        f.bar((-80,sign*67,105),(80,sign*67,105),1.6,'silver')
        f.bar((-69,sign*67,105),(-69,0,139),1.55,'wr_zinc')
        f.bar((69,sign*67,105),(69,0,139),1.55,'wr_zinc')
        # Both end triangles are closed. Keep the long sides open below.
        tri = (f.pt(80*sign,-81,105),f.pt(80*sign,81,105),f.pt(80*sign,0,141))
        s.facet(tri,'nt_pad')
        s.facet(tri[::-1],'nt_pad')
        for x in (-69,69):
            y = sign*67
            f.box(x-6,y-6,0,x+6,y+6,6,'rd_cast')
            f.box(x-2,y-2,6,x+2,y+2,106,'silver',solid=True)
            f.box(x-3,y-3,63,x+3,y+3,69,'iron')
            f.bar((x,y,80),(x*.65,y,105),1.3,'wr_zinc')
            f.bar((x,y,79),(x,y*.65,117),1.2,'wr_zinc')
    f.bar((-81,0,139),(81,0,139),2,'iron')
    # Rear fabric is drawn to the corner post. It is not a closed wall.
    for i in range(6):
        a = f.pt(-68+6*i,64+4*(i%2),106)
        b = f.pt(-62+6*i,68-4*(i%2),106)
        c = f.pt(-66+3*(i+1),66-3*(i%2),57)
        d = f.pt(-66+3*i,63+3*(i%2),57)
        for q in ((a,b,c),(a,c,d)):
            s.facet(q,'ws_seagreen')
            s.facet(q[::-1],'ws_seagreen')
    f.box(-67,62,54,-47,68,59,'iron')
    # A suspended work light over the table.
    for u in (-17,17):
        f.bar((u,0,139),(u,-8,94),.72,'iron')
    f.box(-21,-12,92,21,-4,95,'iron')
    f.box(-19,-11,90,19,-5,92,'rd_ice')
    s.pools.append((3260,3474,87,(54,65,65),228))
    s.prop('table','models/props_interiors/table_folding.mdl',3271,3473,2,90)
    _solid(s,3228,3456,2,3314,3490,32)
    s.prop('chair','models/props_interiors/foldingchair.mdl',3261,3523,2.08,-98)
    _solid(s,3250,3513,2,3272,3536,38)
    s.prop('case','models/props_fairgrounds/anvil_case_casters_32.mdl',3309,3530,2,0)
    _solid(s,3293,3514,2,3325,3546,37)
    # Pedal bin with a closed liner and contrasting lid on the far side.
    f.box(-60,-15,0,-37,7,31,'sage',solid=True)
    f.box(-61,-16,29,-36,8,32,'rb_gasket')
    f.box(-62,-17,32,-35,9,35,'nt_flag')
    f.box(-54,-20,1,-43,-15,4,'iron')
    f.bar((-60,10,32),(-37,10,32),1.25,'iron',6)
    _desk(s)


def _desk(s):
    """Small supplies with no labels, pickup glows or scripted behaviour."""
    f = _Frame(s,3271,3473,0,31.96)
    # A clipboard, fan of intake sheets, spring and pencil.
    f.box(-16,-10,0,1,10,.62,'wood')
    for i in range(3):
        g = _Frame(s,3263,3473,-3+i*5,32.59+i*.18)
        g.box(-6.5,-8.5,0,6.5,8.5,.16,'paper')
    f.box(-12,7,1.12,-4,10,1.6,'silver')
    f.bar((3,-6,.43),(7,4,.43),.36,'iron')
    # A small stack of soft packets in a shallow, open supply tray.
    f.box(-39,-11,0,-21,12,2,'ws_metal')
    for u in (-39,-22):
        f.box(u,-11,2,u+1,12,6,'ws_metal')
    for v in (-11,11):
        f.box(-38,v,2,-22,v+1,6,'ws_metal')
    for i in range(3):
        f.box(-37,-8+i*.6,2+i*1.5,-24,7+i*.6,3.4+i*1.5,
              'nt_rim' if i==1 else 'ws_seagreen')
    # Two different pump bottles, including their narrow neck and spout.
    for u,v,h,r,key in ((33,-10,11,2.8,'deskwhite'),(25,-5,8,2.35,'sage')):
        f.lathe(u,v,0,((0,r*.9,key),(.7,r,key),(h-3,r,key),
                       (h-2,r*.46,key),(h,r*.46,'nt_pad')),8,vertical=True)
        f.bar((u,v,h),(u+2.9,v,h),.58,'nt_pad')
    s.prop('mug','models/props/cs_office/coffee_mug.mdl',3307,3483,31.97,22)


def _cycles(s):
    # Use the project's actual bicycle frame profiles and spokes. The
    # sidewalk remains open on the east side of this small, roofless rack.
    s.group = 'bike_arrival'
    x = 2868
    body = _solid(s,2838,3326,2,2898,3452,34)
    body.bike_row = True
    for y,style,side in ((3337,1,2),(3372,4,3),(3406,0,2),(3441,2,2)):
        bikes.vehicle(s,x,y,3,side,style)
    f = _Frame(s,x,3389,90,2.18)
    for u in (-69,-34,0,34,69):
        f.box(u-4,12,0,u+4,30,2,'iron')
        f.bar((u,14,2),(u,14,20),1.3,'silver',5)
        f.bar((u,14,20),(u,27,20),1.3,'silver',5)
        f.bar((u,27,20),(u,27,2),1.3,'silver',5)
    f.bar((-69,26,4),(69,26,4),1.5,'iron')


def _trees(s):
    # Cast rings are annuli. Keep the original trunks exposed through the
    # centre, with slotted drain grilles instead of a flat square decal.
    for x,z in ((3168,2.2),(3456,4.84)):
        f = _Frame(s,x,3328,0,z)
        for i in range(16):
            a,b = i*tau/16,(i+1)*tau/16
            def p(t,r):
                return f.pt(cos(t)*r,sin(t)*r)[:2]
            _prism(s,[p(a,21),p(a,24),p(b,24),p(b,21)],0,z+2,'rd_curb','rd_cast')
            _prism(s,[p(a+.035,14),p(a+.035,21),p(b-.035,21),p(b-.035,14)],
                   0,z+1,'wr_zinc','iron')
    # Recessed turf and a low sill at the opposite side of the crossing.
    # Do not cut across the entry to the inscribed stone or its steps.
    f = _Frame(s,3256,2760,0)
    s.pave(3174,2680,0,3338,2840,5,'rd_cast',sides={5:'rd_verge'})
    for u in (-81,75):
        f.box(u,-80,5,u+6,80,12,'rd_cast','rd_nose')
    for v in (-80,74):
        f.box(-75,v,5,75,v+6,12,'rd_cast','rd_nose')
    for u,v,a in ((-37,34,21),(26,21,145),(-18,-34,111)):
        s.prop('understory','models/props_foliage/shrub_small.mdl',3256+u,2760+v,5,a)
    s.prop('understory','models/props_foliage/urban_fern01.mdl',3244,3314,0,108)
    s.prop('understory','models/props_foliage/shrub_small.mdl',3309,3348,0,192)
    # Fewer, smaller plants on the museum side of the square.
    for x,y,a in ((2642,3390,36),(2220,3444,140),(1878,3358,289),(726,3411,89)):
        s.prop('understory','models/props_foliage/shrub_small.mdl',x,y,14,a)


def _kerb(s):
    # The western ramp is level with rd_path at 2.18. These pairs of low
    # warning tiles sit entirely on the pavement, behind the curb opening.
    # Interrupt the tactile ribs before both corners. No painted direction.
    f = _Frame(s,3453,2992,90,2.18)
    for i in range(8):
        x = -78+22*i
        f.box(x-10.5,-9.5,0,x+10.5,9.5,.31,'rd_curb','nt_flag')
        for y in (-6,-2,2,6):
            f.box(x-8.6,y-.9,.31,x+8.6,y+.9,.79,'nt_flag')
    # Slots and a recessed removable inspection grate at the ends of the
    # existing curb. Stay outside the road and both original tree wells.
    for y in (2768,3194):
        f = _Frame(s,3463,y,90,4.82)
        f.box(-24,-6,0,24,6,.45,'iron')
        for v in (-5,5):
            f.box(-24,v-.8,.45,24,v+.8,1.07,'wr_zinc')
        for i in range(-5,6):
            u = 4.25*i
            f.box(u-.85,-4.3,.45,u+.85,4.3,1.02,'wr_zinc')


def _refuges(s):
    """Two dressed stone beds in the median below the eastern crossing.

    Keep the sidewalk and all three approaches to the gate clear. At least
    176 HU separate the cut ends. The outer faces stop thrown debris. Low
    crowns and tree trunks have separate, measured solid footprints.
    """
    for i,(x,y,w,d,h) in enumerate(((445,2774,153,76,51),(902,2788,118,64,46))):
        def ring(offset):
            u=w+offset;v=d+offset;c=24+offset*.5
            return [(x+a,y+b) for a,b in ((-u+c,-v),(u-c,-v),(u,-v+c),
                    (u,v-c),(u-c,v),(-u+c,v),(-u,v-c),(-u,-v+c))]
        # Both supports and the finished coping follow the same eight
        # edges. Three convex brushes replace the overhanging square box.
        q=ring(0)
        for indices in ((0,1,4,5),(1,2,3,4),(6,7,0,5)):
            shaped(s,[q[j] for j in indices],0,h)
        bands=[(0,0,'rd_cast'),(0,6,'rd_grey'),(-2,8,'rd_cast'),
               (-2,h-9,'lv_limestone'),(-3,h-8,'rd_cast'),(-3,h-6,'iron'),
               (1,h-5,'rd_nose'),(1,h-1,'rd_cast'),(0,h,'rd_nose'),(-11,h,'rd_slab')]
        prev=None
        for off,z,mat in bands:
            loop=[(*p,z) for p in ring(off)]
            if prev:
                for j in range(8):
                    s.facet((prev[j-1],loop[j-1],loop[j],prev[j]),mat)
            prev=loop
        s.facet(prev[::-1],'rd_verge')
        for sign in (-1,1):
            v=y+sign*d
            for u in range(x-w+39,x+w-23,58):
                a,b=sorted((v-sign*11,v))
                _Frame(s,u,a,0,h).box(0,0,.01,1,b-a,.17,'iron')
                y0=v-sign*1.92
                aa,bb=(u+1,u) if sign>0 else (u,u+1)
                s.facet([(aa,y0,h-9),(bb,y0,h-9),(bb,y0,8),(aa,y0,8)],'rd_grey')
        x0,y0=x+(-28 if i==0 else 15),y-4
        s.prop('tree','models/props_foliage/'+('tree_city01' if not i else 'urban_tree01')+'.mdl',
               x0,y0,h,31 if i else 117)
        _solid(s,x0-9,y0-9,h,x0+9,y0+9,h+137)
        for j,(u,v) in enumerate([(-w+45,8),(w-45,-5),(29,25)][:3-i]):
            s.prop('understory','models/props_foliage/'+('urban_fern01' if j==i else 'shrub_small')+'.mdl',
                   x+u,y+v,h,38+72*j+133*i)
        # Recessed path lights in the long face. No floating sign, no
        # artificial glow on the plants and no collision in the aisle.
        for u in (x-w+56,x+w-56):
            v=y+d-2
            f=_Frame(s,u,v,0,h-25)
            f.box(-12,0,-4,12,1,4,'iron')
            for j in (-1,1):
                f.box(-9,1,j*1.6-0.70,9,1.5,j*1.6+0.65,'rd_ice')
            s.pools.append((u,v+30,h-29,(73,67,49),131))


def _waiting(s):
    # Outside the G-wing colonnade: a backed bench on a stone apron,
    # one abandoned travel bag and loose newspaper on the same footing.
    s.pave(998,3355,0,1150,3414,3,'rd_slab')
    s.prop('bench','models/props_urban/bench001.mdl',1050,3384,3,180)
    _solid(s,1013,3370,3,1087,3398,42)
    s.prop('luggage','models/props_unique/airport/luggage2.mdl',1117,3390,3,81)
    _solid(s,1101,3384,3,1133,3396,27)
    s.prop('papers','models/props_junk/garbage_newspaper001a.mdl',1124,3370,4.68,26)


def install(s):
    if s.chapter != 1:
        return {}
    if hasattr(s,'arrival_report'):
        return s.arrival_report
    previous = s.group,s.tier
    start = len(s.props),len(s.boxes),len(s.surfaces)
    try:
        s.tier = 0
        for key, fn in (('van',_van),('screening',_tent),('trees',_trees),('kerb',_kerb),
                        ('seat',_waiting),('cycles',_cycles),('median',_refuges)):
            s.group = 'arrival_'+key
            fn(s)
        s.arrival_report = dict(props=len(s.props)-start[0],boxes=len(s.boxes)-start[1],
                                surfaces=len(s.surfaces)-start[2])
        return s.arrival_report
    finally:
        s.group,s.tier = previous

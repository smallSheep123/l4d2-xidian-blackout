"""Two existing outdoor frontages, in cut-local Hammer units.

The campus envelope and all door and route positions come from the cut.
The particular service fittings are environmental reconstructions.
The exposed hose reel retains its own footprint on the opened lawn.
"""
from .campus_pipes import _Rig
from .fixtures import hull,rod


def _slope(f, l,b,z,r,t,h, rise, mat):
    # Closed folded sheet with constant vertical thickness and a pitched top.
    from source import face
    for k in range(6):
        f.s.facet(tuple(f.at(u,v,w+(rise if v==t else 0))
                        for u,v,w in face((l,b,z,r,t,h),k)),mat)


def _wall(s):
    # The original north-facing curtain wall is two 1008 HU faces. Its
    # bronze upright cluster ends at x=-4052 and the chalk at x=-2814.
    # Keep the second half of the corner clear. The rendered lobby tile
    # is 256 HU wide with 8 bays, hence the world-aligned 32 HU joints.
    f=_Rig(s,0,9184)
    slab=f.slab
    l,r=-3840,-2816
    for z,h,d,m in ((1.68,15,7,'rd_cast'),(15,18,8,'wr_zinc'),
                    (63,65,3,'wc_metal'),(127,129,3,'wr_zinc'),
                    (190,204,9,'nic_bronze')):
        slab(l,0,z,r,d,h,m,(0,1,3,4,5))
    for seam in range(l,r+1,128):
        x=seam-4 if seam==r else seam  # return before the corner chalk
        slab(x-3,0,18,x+3,7,190,'wr_zinc',(0,1,3))
        slab(x-2,7,18,x+2,9,190,'nic_bronze',(0,1,3))
    # One shadow box with individual angled ventilation blades. A return
    # against the glass lets the grille read edge-on from the plaza.
    a,b=-3315,-3213
    slab(a,0,21,b,4,61,'black')
    for x in (a,b-3):
        slab(x,4,21,x+3,10,61,'wr_zinc')
    for z in (21,58):
        slab(a+3,4,z,b-3,10,z+3,'wc_metal')
    for z in range(28,58,6):
        _slope(f,a+3,4,z,b-3,11,z+1.45,-3,'pv_zinc')
    # Shallow projecting sunshade on four real mullions. Leave the view
    # below the soffit open and keep all lower trim within 11 HU of glass.
    a,b=-3600,-3184
    _slope(f,a,0,164,b,60,168,-4,'so_rib')
    slab(a,60,156,b,65,165,'nic_bronze')
    slab(a,60,165,b,65,166.8,'wr_zinc')
    for x in (-3584,-3456,-3328,-3200):
        _slope(f,x-2.4,9,156,x+2.4,60,163.4,-3.4,'wc_metal')
        rod(s,f.at(x,9,185),f.at(x,53,164.1),1.55,'silver',6)
    # Two recessed housings. Only the west ballast is still live.
    for x,lit in ((-3520,True),(-3264,False)):
        slab(x-25,22,157,x+25,36,162.55,'wc_metal')
        slab(x-22,24,154,x+22,34,157,'tube' if lit else 'glazing')
        for i in (-18,-6,6,18):
            slab(x+i-0.7,24,153.1,x+i+0.7,34,154,'iron')
        if lit:s.pools.append((*f.at(x,49,144),(115,96,73),355))
    # Flush, framed drain below the outer edge. The original granite apron
    # is at +1.68. Keep the whole grate below the height of a shoe sole.
    slab(a,52,1.95,b,69,2.11,'black',(5,))
    for y in (52,67):
        slab(a,y,2.10,b,y+2,2.84,'wr_zinc',(0,1,2,3,5))
    for i in range(32):
        x=a+i*13
        slab(x,54,2.10,x+6,67,2.78,'rd_cast' if i%8 else 'pv_oxide',(0,1,5))


def _reel(s):
    # The opened verge lets players pass behind the cabinet. The back
    # frame, the drum and the switch enclosure have different depths.
    f=_Rig(s,4228,9565)
    hull(s,4177,9479,0,4279,9493,119)
    hull(s,4204,9493,0,4270,9524,97)
    slab=f.slab
    # Minimise new cut planes in this chapter. The folded eaves carry
    # a light and the service frame uses two posts shared by both fittings.
    slab(-55,-92,-1,55,-31,14,'rd_cast',(0,1,2,3,5))
    for u in (-46,46):
        slab(u-5,-86,14,u+5,-74,18,'pv_oxide')
        slab(u-3,-83,18,u+3,-77,119,'wr_zinc')
        _slope(f,u-3,-91,115,u+3,-26,121,8,'wc_metal')
    _slope(f,-59,-91,121,59,-26,124,8,'so_rib')
    slab(-59,-26,125,59,-23,132,'wr_zinc')
    for z in (34,86):
        slab(-49,-77,z,49,-72,z+8,'wc_metal')
    _slope(f,-24,-51,121,24,-37,126,1.7,'iron')
    _slope(f,-21,-48,118.35,21,-40,121.35,.97,'tube')
    s.pools.append((*f.at(12,-33,110),(138,113,81),396))
    # Reel core, a rolled flange and a capped hub on the outside. The
    # supply drops through the plinth and the hose sits on the steel axle.
    slab(-21,-72,34,-15,-67,94,'wr_zinc')
    f.lathe(1,64,-18,[(-67,5,'iron'),(-63,5,'iron'),(-63,23,'sage'),
                       (-60,23,'wr_zinc'),(-60,19,'iron'),(-44,19,'rb_gasket'),
                       (-44,23,'sage'),(-41,23,'wc_metal'),(-41,5,'sage'),
                       (-37,5,'pv_zinc')],8)
    slab(-38,-55,14,-34,-51,64,'ws_seagreen')
    slab(14,-72,34,39,-49,94,'sage')
    slab(12,-72,94,41,-46,97,'wr_zinc')
    slab(17,-49,37,36,-47,91,'ws_metal')
    for z in (43,48,53,58):
        slab(20,-47,z,33,-45,z+1.8,'wc_metal',(0,1,3,4,5))
    slab(32,-47,65,34,-44,73,'iron')
    slab(25,-66,14,29,-62,34,'pv_zinc')


def install(s):
    if s.chapter not in (3,4):
        return
    prev=s.group,s.tier
    s.group,s.tier='road_depth',0
    try:
        (_wall if s.chapter==3 else _reel)(s)
    finally:
        s.group,s.tier=prev

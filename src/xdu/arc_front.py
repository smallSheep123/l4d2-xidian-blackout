"""Chapter 03 only. Small outdoor scenes in the cut's local HU coordinates.

The research yard, north portico and red wing are already in the survey.
The temporary equipment and the waiting shelter are environmental fiction.
No script events, new textures, map labels or extra barriers on a street.
"""
from math import cos, sin, radians

from source import HIDE
from .fixtures import rod
from .rigging import patch_lead,timber_stack
from .living import visual
from .planar import shaped


# Describe what carries a load and what is attached. A spotlight on the
# truss is suspended, while the work light on the pad has its own feet.
_KIND = {
    'vehicles/deliveryvan': 'van',
    'vehicles/deliveryvan_glass': 'glass',
    'lab/powerbox01a': 'breaker',
    'fairgrounds/single_light': 'flood',
    'interiors/table_folding': 'folding',
    'industrial/pallet01': 'crate',
    'fairgrounds/anvil_case_casters_64': 'case',
    'fairgrounds/anvil_case_32': 'case',
    'foliage/urban_streettree01': 'tree',
    'foliage/fallentree_dry02': 'woodline',
    'foliage/flower_barrel': 'planter',
}


def _prop(s, path, x, y, z, yaw=0, hull=None):
    """Use the mounted MDL. Trim a hull to the rigid part of large objects."""
    kind = _KIND.get(path, 'understory' if path.startswith('foliage/') else 'arc_set')
    s.prop(kind, 'models/props_'+path+'.mdl', x, y, z, yaw)
    if hull:
        l,b,r,t,h = hull
        a = radians(yaw)
        u,v = cos(a),sin(a)
        shaped(s,[(x+i*u-j*v,y+i*v+j*u) for i,j in ((l,b),(r,b),(r,t),(l,t))],
               z,z+h)


def _light(s, x, y, z, color, rad):
    s.pools.append((x,y,z,color,rad))


def _box(s, l,b,z,r,t,h, material='iron'):
    return s.box(l,b,z,r,t,h,material,structural=True)


def _research(s):
    # The east return of the future technology building is a 1.24-HU
    # rough apron at the foot of the old facade. Follow its service edge,
    # not the middle of the grass strip cut across by the walking route.
    x = 8176
    _box(s,x,-6232,0,x+48,-5968,8,'rd_curb')
    _box(s,x,-6220,8,x+31,-6086,118,'wr_zinc')
    for y in (-6209,-6151):
        visual(s,x+31,y,16,x+33,y+54,113,'iron')
        for z in range(28,92,8):
            visual(s,x+33,y+3,z,x+37,y+51,z+3,'nic_bronze')
    for y in (-6052,-6002):
        visual(s,x,y-19,27,x+2,y+19,86,'wr_zinc')
        _prop(s,'lab/powerbox01a',8190.94,y,57)
        for j in (-6,6):
            rod(s,(8189,y+j,8),(8189,y+j,32),2,'silver',6)
        rod(s,(8187,y,80.5),(8187,y,120),2.6,'wr_zinc',6)
    visual(s,8176,-6237,118,8236,-5964,125,'nic_bronze')
    visual(s,8234,-6237,114,8238,-5964,123,'silver')
    for y in (-6230,-5970):
        rod(s,(8178,y,90),(8221,y,118),2.1,'iron')
    visual(s,8213,-6080,113,8220,-5988,118,'iron')
    s.skin(8214,-6076,112,8219,-5992,113,'tube',(4,),'fit')
    _light(s,8250,-6041,93,(58,79,81),253)

    # A stopped delivery on the *granite* forecourt. The original stock
    # cab and its window mesh share their pivot, paint and heading. No
    # wheels or glass are approximated with a visible brush.
    x,y,z,yaw = 6284,-7640,1.50,98
    _prop(s,'vehicles/deliveryvan',x,y,z,yaw,(-152,-51,81,51,111))
    _prop(s,'vehicles/deliveryvan_glass',x,y,z,yaw)
    a = radians(yaw)
    shaped(s,[(x+i*cos(a)-j*sin(a),y+i*sin(a)+j*cos(a))
              for i,j in ((81,-49),(127,-49),(127,49),(81,49))],2,59)
    _prop(s,'industrial/pallet_barrels_water01_docks',6167,-7747,1.68,12,
          (-27,-29,27,29,51))
    # 6.548 HU from the bottom of the pallet to the slats. The barrel's
    # bottom ring sits 0.027 HU above its own origin.
    _prop(s,'industrial/pallet01',6160,-7650,1.68,-7)
    _prop(s,'industrial/pallet_barrels_water01_single',6159,-7654,8.20,-75,
          (-13,-13,13,13,42))
    _prop(s,'equipment/cart_utility_01',6402,-7790,1.73,-19,(-10,-15,10,18,38))
    for x,y in ((6380,-7497),(6462,-7714),(6245,-7844)):
        _prop(s,'fortifications/orange_cone001_reference',x,y,1.68,27)
    _prop(s,'junk/garbage_newspaper001a',6346,-7812,3.37,-42)
    _prop(s,'urban/plastic_water_jug001',6202,-7798,1.68,122)
    _light(s,6367,-7720,118,(40,54,64),345)


def _branch(s):
    # On the closed spur, well behind the west kerb. The two covered
    # stretchers are low, with no cues, USE targets or fake supplies.
    _prop(s,'misc/bodybag_01/bodybag_01',-502,-4602,3.64,4)
    _prop(s,'misc/bodybag_04/bodybag_04',-485,-4660,5.82,169)
    _prop(s,'lighting/light_battery_rigged_01',-357,-4695,2.26,-2)
    _prop(s,'interiors/clipboard01',-397,-4639,2.15,119)
    _prop(s,'fairgrounds/traffic_barrel',-588,-4605,2.13,-19,(-16,-16,16,16,53))
    s.skin(-384,-4668,2,-302,-4610,3,'scare_drag',(5,),'fit')
    _light(s,-370,-4666,29,(103,73,45),230)
    # The triangular median is outside the walkable enclosure. Lower
    # understory flares out under the deadwood just before the fork.
    _prop(s,'foliage/fallentree_dry02',-554,1178,24,173)
    _prop(s,'foliage/urban_tree_base_bushes01',-370,1553,9,-64)
    _prop(s,'foliage/urban_fern01',-295,1677,6,110)
    _prop(s,'foliage/urban_grass_bush01',-237,1777,4,117)


def _shelter(s):
    # East of the tall wing, completely inside the 430 HU grass margin.
    # An open arched roof, dry seat, slotted rear windbreak and one failed
    # fluorescent strip. The path into the rescue room is further north.
    x,y = -2396,4272
    s.pave(x-96,y-191,0,x+104,y+191,5,'rd_granite')
    _box(s,x-84,y-167,5,x-66,y+167,32,'rd_curb')
    for off in (-158,-47,47,158):
        v = y+off
        _box(s,x-79,v-4,32,x-71,v+4,133,'iron')
        rod(s,(x-73,v,91),(x+29,v,143),3.6,'silver')
    for n in range(-144,152,16):
        visual(s,x-78,y+n,33,x-73,y+n+6,124,'wr_oak')
    visual(s,x-82,y-162,122,x-68,y+162,128,'iron')
    # Longitudinal metal roof, with real depth at both exposed ends.
    pts = [(-94,126),(-68,135),(-39,142),(0,146),
           (34,146),(69,143),(98,137),(113,132)]
    for (u,h),(v,H) in zip(pts,pts[1:]):
        a,b = x+u,x+v
        lo,hi = y-187,y+187
        s.facet(((a,lo,h),(a,hi,h),(b,hi,H),(b,lo,H)),'nic_siding')
        s.facet(((a,lo,h-5),(b,lo,H-5),(b,hi,H-5),(a,hi,h-5)),'so_pier')
        for w in (lo,hi):
            q = ((a,w,h-5),(a,w,h),(b,w,H),(b,w,H-5))
            s.facet(q if w==lo else q[::-1],'nic_bronze')
        for w in (y-158,y+158):
            rod(s,(a,w,h-6),(b,w,H-6),2,'iron')
    visual(s,x+112,y-187,125,x+116,y+187,133,'nic_bronze')
    visual(s,x-96,y-187,118,x-93,y+187,127,'iron')
    for off in (-83,83):
        visual(s,x+18,y+off-61,134,x+28,y+off+61,141,'silver')
        s.skin(x+20,y+off-59,133,x+26,y+off+59,134,
               'tube' if off<0 else 'wr_zinc',(4,),'fit')
    _light(s,x+24,y-86,118,(85,93,83),305)
    _prop(s,'urban/bench001',x-34,y-70,5,-90,(-36,-14,36,14,40))
    _prop(s,'unique/airport/luggage3',x-45,y+8,5.28,9,(-6,-17,5,17,23))
    _prop(s,'waterfront/suitcase_open',x+16,y+65,4.74,17)
    _prop(s,'junk/garbage_newspaper001a',x+44,y+21,6.69,69)
    _prop(s,'fairgrounds/garbage_pile01',x-24,y+119,5,90)
    # Leave a trace on the stone, outside the open suitcase.
    s.skin(x+47,y+65,5,x+85,y+109,6,'scare_shoe',(5,),'fit')


def _island(s, x, y, z, length, trees=False):
    """Segmented precast coping and inset soil. Not a hedge on a pavement."""
    a,b = y-length//2,y+length//2
    _box(s,x-40,a,z,x+40,b,z+24,'rd_curb')
    for side in (-1,1):
        u = x+side*37
        visual(s,u-4,a,z+24,u+4,b,z+30,'so_pier')
    for v in (a,b-7):
        visual(s,x-33,v,z+24,x+33,v+7,z+30,'so_pier')
    s.skin(x-33,a+7,z+24,x+33,b-7,z+25,'grass',(5,))
    if trees:
        _prop(s,'foliage/urban_streettree01',x-7,y-27,z+25,106,(-5,-5,5,5,172))
    for i,v in enumerate(range(a+37,b-16,68)):
        _prop(s,('foliage/shrub_small','foliage/urban_fern01','foliage/urban_grass_bush01')[i%3],
              x+(i%2)*8-4,v,z+25,(i*197+y)%360)


def _east(s):
    # Flank the existing east entrance, keeping its full cross-axis open.
    _island(s,-2620,6064,5,152)
    _island(s,-2620,6616,5,130)
    _island(s,-2442,7698,0,280,True)
    for y in (6177,6516):
        _box(s,-2631,y-9,5,-2613,y+9,47,'wr_zinc')
        visual(s,-2628,y-6,47,-2616,y+6,55,'tube')
        visual(s,-2632,y-10,55,-2612,y+10,58,'iron')
        _light(s,-2575,y,61,(83,70,46),184)
    # A real, shallow side recess under the north bridge. Keep the east
    # walk by the bench, transfer table and the central arch at full width.
    _island(s,-6017,8663,5,192)
    _island(s,-5102,4204,5,234)
    _prop(s,'foliage/flower_barrel',-5041,3903,5,68,(-17,-17,17,17,31))


def _portico(s):
    # On the *faces* of the two existing through-columns. As seen past
    # the bench on approach, the lit pier marks the way into the court.
    for x in (-4757,-6251):
        lit = x==-4757
        visual(s,x-19,8514,68,x+19,8518,175,'wr_zinc')
        for z in (75,161):
            visual(s,x-19,8518,z,x+19,8531,z+7,'nic_bronze')
        visual(s,x-15,8518,82,x+15,8524,161,'tube' if lit else 'glazing')
        for dx in (-15,-5,5,15):
            visual(s,x+dx-1,8524,82,x+dx+1,8529,161,'iron')
        visual(s,x-15,8524,130,x+15,8529,133,'nic_bronze')
        if lit:
            _light(s,x-55,8560,112,(121,90,58),294)
    # Keep the existing 1632 HU opening. Narrow flush bronze joints in
    # the paving stop at the stone column feet, away from the tables.
    for y in (8528,8542):
        s.skin(-6222,y,5,-4786,y+3,6,'nic_bronze',(5,))


def _soundcheck(s):
    # An interrupted check-in desk under the north span. The metal gantry
    # carries the floodlights, there is no painted backdrop or false door.
    x,y = -5376,8756
    for side in (-1,1):
        u = x+side*174
        _box(s,u-17,y-24,5,u+17,y+24,12,'iron')
        for dx in (-8,8):
            visual(s,u+dx-2,y-2,12,u+dx+2,y+2,144,'silver')
        for i in range(5):
            h = 13+i*26
            rod(s,(u-8,y,h),(u+8,y,h+13),1.3,'wr_zinc')
            rod(s,(u+8,y,h+13),(u-8,y,h+26),1.3,'wr_zinc')
        _box(s,u-9,y-2,12,u+9,y+2,144,HIDE)
        for v in (-19,19):
            rod(s,(u,y+v,12),(u,y,50),2,'iron')
    for h in (143,158):
        visual(s,x-185,y-2,h,x+185,y+2,h+4,'silver')
    for i in range(12):
        u = x-180+i*30
        rod(s,(u,y,146),(u+15,y,159),1.25,'silver')
        rod(s,(u+15,y,159),(u+30,y,146),1.25,'silver')
    for offset in (-91,0,91):
        # At yaw 90 the clamp lies 2.38..3.38 HU north of the pivot.
        _prop(s,'fairgrounds/single_light',x+offset,y-3,143,90)
    # Keep 77 HU over the pavement and clear the central light at z120.
    for u in (-54,54):
        rod(s,(x+u,y,114),(x+u,y,144),1.1,'iron')
    visual(s,x-70,y-2,82,x+70,y+2,117,'iron',sides={3:'nic_meeting'},mode='fit')
    for h in (82,115):
        visual(s,x-70,y+2,h,x+70,y+3,h+2,'nic_bronze')
    _light(s,x-82,y+56,112,(112,95,61),321)
    _prop(s,'interiors/table_folding',x,y+90,5,90,(-18,-43,18,43,30))
    _prop(s,'interiors/foldingchair',x-13,y+46,5,68,(-12,-9,9,9,34))
    _prop(s,'interiors/foldingchair',x+65,y+52,5,123,(-12,-9,9,9,34))
    # Measured top at 34.939. Offset each object's underside separately.
    _prop(s,'interiors/computer_monitor',x-22,y+98,34.94,-90)
    _prop(s,'c17/computer01_keyboard',x-22,y+82,34.93,-86)
    _prop(s,'interiors/clipboard01',x+20,y+84,34.91,-17)
    _prop(s,'urban/plastic_water_jug001',x+30,y+99,34.94,22)
    _prop(s,'fairgrounds/front_speaker',x+126,y+57,5,76,(-16,-14,16,14,100))
    _prop(s,'fairgrounds/anvil_case_casters_64',x-121,y+113,5,66,(-14,-30,14,30,35))
    _prop(s,'fairgrounds/anvil_case_32',x-121,y+113,40,-24,(-15,-15,15,15,32))
    _prop(s,'fairgrounds/mic_stand',x-94,y+65,5,98)
    patch_lead(s,x+105,y+14,5,(x+126,y+43))
    _prop(s,'junk/garbage_newspaper001a',x+77,y+158,6.69,-16)
    _prop(s,'fairgrounds/anvil_case_casters_64',x-277,y+38,5,41,(-16,-32,16,32,35))
    _prop(s,'fairgrounds/monitor_speaker',x-214,y+77,5,83)
    _prop(s,'interiors/table_folding_folded_new',-6222,8491,5,0,(-1,-42,1,42,35))


def _west(s):
    # At the foot of the west stair the real opening is in the left wall,
    # 6262..6442. Keep the map and its sightline completely unobstructed.
    for o in s.boxes:
        if o.group=='hall' and 'xdu/side_hall' in o.mats and o.b[0]==-6741:
            o.b = (-6741,6286,138,-6735,6418,173)
            o.mats = ['xdu/nic_meeting' if m=='xdu/side_hall' else m for m in o.mats]
            break
    visual(s,-6869,6227,176,-6735,6477,184,'nic_bronze')
    visual(s,-6873,6224,174,-6869,6480,186,'wr_zinc')
    for y in (6238,6466):
        rod(s,(-6738,y,128),(-6845,y,176),3.8,'nic_bronze')
    for y in range(6246,6460,19):
        visual(s,-6865,y,172,-6741,y+3,176,'wr_oak')
    for y in (6281,6423):
        visual(s,-6852,y-4,168,-6814,y+4,172,'iron')
        s.skin(-6850,y-3,167,-6816,y+3,168,'tube',(4,),'fit')
        _light(s,-6822,y,118,(89,70,43),225)
    s.skin(-6839,6267,5,-6745,6437,6,'wr_zinc',(5,))
    for v in range(6280,6436,9):
        visual(s,-6836,v,6,-6747,v+2,7,'iron')
    # Vertical fins give the red stage return a shadow at each mullion.
    for x in range(-7470,-7020,38):
        visual(s,x-3,6112,199,x+3,6138,454,'nic_bronze')
    visual(s,-7491,6112,192,-6993,6142,199,'nic_ceramic')
    visual(s,-7491,6112,454,-6993,6142,460,'nic_bronze')
    _island(s,-7274,6308,5,144)
    _prop(s,'urban/bench001',-7429,6280,5,78,(-36,-14,36,14,40))
    _prop(s,'unique/airport/luggage3',-7406,6349,5.28,-26,(-6,-17,5,17,22))
    _prop(s,'junk/garbage_newspaper001a',-7342,6388,6.69,-17)
    s.skin(-7395,6211,5,-7283,6280,6,'scare_drag',(5,),'fit')
    _light(s,-7165,6220,168,(65,58,52),314)


def _boundary(s):
    # Interrupt the long mesh runs from the planted side. Keep the green
    # bank intact. Broad leaves can come through the wire, trunks cannot.
    for x,y,z,yaw,path in (
        (-848,-2290,7,71,'urban_bush01'),(-822,-2192,4,165,'urban_fern01'),
        (-856,-2118,7,86,'urban_tree_base_bushes01'),(-845,-2040,6,156,'urban_grass_bush01'),
        (-8175,1341,3,9,'urban_bush01'),(-8170,1423,4,119,'urban_fern01'),
        (-8178,1502,3,84,'urban_grass_bush01'),(-8154,1582,10.4,15,'tree_base_bushes01'),
        (-8952,573,2,74,'urban_bush01'),(-8953,648,2,11,'urban_fern01')):
        _prop(s,'foliage/'+path,x,y,z,yaw)
    # A utility crew left a generator behind the western hoarding. Keep
    # it entirely behind the existing fence, on a level hardstanding.
    s.pave(-9138,702,0,-8920,921,14,'rd_curb')
    _prop(s,'vehicles/generatortrailer01',-8990,774,14,96,(-44,-27,28,27,61))
    _prop(s,'equipment/light_floodlight',-8960,858,13.61,-18,(-13,-13,13,15,75))
    a=radians(11)
    shaped(s,[(-9073+u*cos(a)-v*sin(a),850+u*sin(a)+v*cos(a))
              for u,v in ((-30,-28),(30,-28),(30,27),(-30,27))],14,75)
    timber_stack(s,-9073,850,14,11,field=False)
    _light(s,-8924,890,106,(66,68,54),314)


def install(s):
    if s.chapter!=3:
        return
    old = s.group,s.tier
    s.group,s.tier = 'arc_front',0
    try:
        _research(s)
        _branch(s)
        _shelter(s)
        _east(s)
        _portico(s)
        _soundcheck(s)
        _west(s)
        _boundary(s)
    finally:
        s.group,s.tier = old

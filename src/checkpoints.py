"""Four L4D2 chapters sharing three pairs of landmark-aligned safe rooms."""
from source import HIDE

MAPS = ('xd_signal', 'xd_signal2', 'xd_signal3', 'xd_signal4')
STOPS = [(9264, -672), (-960, -6216), (576, 8544)]
APPROACH = [(x + 400, y) for x, y in STOPS]


def _bounds(i):
    x, y = STOPS[i]
    return x - 224, y - 192, x + 224, y + 192


def route(chapter, finale, escape):
    """Return navmesh.generate's campaign parameter for this chapter."""
    if chapter not in range(len(MAPS)):
        raise ValueError('Unknown chapter')
    result = {}
    if chapter:
        result['start_bounds'] = _bounds(chapter - 1)
    if chapter < len(STOPS):
        result.update(end=STOPS[chapter], end_bounds=_bounds(chapter),
                      approach=APPROACH[chapter])
    else:
        result.update(finale=finale, escape=escape)
    return result


def add(s, chapter):
    """Build only the two halves used here. The game supplies the door MDLs."""
    if chapter not in range(len(MAPS)):
        raise ValueError('Unknown chapter')
    if chapter:
        _room(s, chapter - 1, entering=False)
    if chapter < len(STOPS):
        _room(s, chapter, entering=True)


def _room(s, i, entering):
    x, y = STOPS[i]
    index = i + 1
    trace = f'scare_watch_{index}'
    memo = f'safe_memo_{index}'
    for key in (trace,'safe_lintel','safe_roller','scare_way_left','scare_way_right'):
        s.styles[key] = ('', '')
    s.styles[memo] = (('轻点关门','留两包药','灯别关')[i], '')
    s.points.append((['体育馆值班室','南区中转站','广场物资站'][i],x+106,y-44,131))

    def box(a, b, c, d, e, f, mat, **kwargs):
        s.box(x+a, y+b, c, x+d, y+e, f, mat, **kwargs)

    # Keep the interior, floor, spawn clearance and landmark identical in
    # both maps. The eastern entrance closes permanently on the next map.
    box(-224, -192, 0, 224, 192, 4, 'floor')
    box(-238, -206, 164, 238, 206, 180, 'iron')
    for a in (-192, 176):
        box(-224, a, 4, 224, a+16, 164, 'brick', sides={2 if a > 0 else 3: 'inside'})
    for a in (-224, 208):
        if (a > 0) == entering:
            box(a, -176, 4, a+16, -35, 164, 'inside')
            box(a, 35, 4, a+16, 176, 164, 'inside')
            box(a, -35, 115, a+16, 35, 164, 'iron')
        else:
            box(a, -176, 4, a+16, 176, 164, 'inside')
    for a in (-226, 206):
        for b in (-194, 174):
            box(a, b, 5, a+20, b+20, 164, 'red')
    for a in (-108, 80):
        box(a, -57, 158, a+28, 57, 164, 'tube')
    # Paint on the brick itself. On departure the accessible door switches
    # sides, so the route marks must reverse too.
    for face,b in ((2,-193),(3,192)):
        direction = 'right' if (face==2)==entering else 'left'
        box(-115,b,40,115,b+1,144,HIDE,sides={face:'scare_way_'+direction},mode='fit')
    a = 203 if entering else -208
    box(a,-47,124,a+5,47,148,'iron',sides={0:'safe_lintel',1:'safe_lintel'},mode='fit')

    # The stock frame and leaf share their hinge pivot, 26.56 HU off centre.
    # The frame is decorative. Brush jambs and leaf provide the collision.
    hinge = (x + (216 if entering else -216), y + 26.56, 56.5)
    version = '02' if entering else '01'
    s.prop('checkpoint', f'models/props_doors/checkpoint_doorframe_{version}.mdl', *hinge, 180)
    s.ent('prop_door_rotating_checkpoint', *hinge,
          targetname='checkpoint_entrance' if entering else 'checkpoint_exit',
          model=f'models/props_doors/checkpoint_door_{version}.mdl',
          angles='0 180 0', spawnpos=int(entering), spawnflags=8192, speed=200,
          returndelay=-1, distance=90, opendir=0, hardware=1, body=1,
          skin=0, forceclosed=0, disableshadows=1)
    landmark = f'xd_landmark_{index}'
    s.ent('info_landmark', x, y, 68, targetname=landmark)
    s.control('info_changelevel', (x-208, y-176, 4, x+208, y+176, 164),
              f'xd_changelevel_{index}', 'tools/toolstrigger', [],
              map=MAPS[i + int(entering)], landmark=landmark, spawnflags=0 if entering else 2)

    # A separate mission-controlled shutter leaves space for the checkpoint
    # door's swing. The vestibule cannot be entered around either side.
    if entering:
        for b in (-81, 65):
            box(224, b, 0, 320, b+16, 125, 'iron')
        box(224, -84, 125, 325, 84, 136, 'iron')
        box(321,-108,136,331,108,184,'iron',sides={1:'safe_lintel'},mode='fit')
        box(331,-47,143,338,47,151,'signal')
        s.gallery_lights.append((x+344,y,135,(186,81,28),326))
        s.control('func_door', (x+308, y-65, 0, x+320, y+65, 125),
                  'xd_seal', 'shutters', [], movedir='-90 0 0', speed=150,
                  wait=-1, lip=2, spawnflags=0, forceclosed=0, dmg=0)
        # The painted front moves with the leaf. Keep the side material
        # used by the local viewer to identify this sliding door.
        s.boxes[-1].mats[1]='xdu/safe_roller'

    # A normal transition carries the remaining items across the landmark.
    # Matching spawns also equip players who select the chapter directly.
    # Keep the full centre and both door swings clear in both versions.
    # Small kit lamps, sealed cases, wall notes and functional supply tables.
    def model(kind, path, a, b, z, yaw=0):
        s.prop(kind,'models/props_'+path+'.mdl',x+a,y+b,z,yaw)
    for side, width in ((1,130),(-1,90)):
        for a in (-width+8,width-8):
            for b in (122,165):
                box(a-3,b*side-3,4,a+3,b*side+3,39,'iron')
            box(a-3,114 if side==1 else -173,11,a+3,173 if side==1 else -114,15,'iron')
        box(-width-4,114 if side==1 else -176,39,width+4,176 if side==1 else -114,44,'wood' if i==0 else 'silver')
        box(-width,169 if side==1 else -175,44,width,175 if side==1 else -169,50,'iron')
    box(-71,173,68,61,176,136,'wood',sides={2:('notice','lab','blackboard')[i]},mode='fit')
    box(78,174,83,138,176,115,'plaster',sides={2:memo},mode='fit')
    box(-118,-176,65,-41,-172,111,'iron',sides={3:'power'},mode='fit')
    box(7,-176,61,165,-175,141,HIDE,sides={3:trace},mode='fit')
    box(-36,-176,53,-31,-171,164,'silver')
    box(-27,-176,53,-24,-171,164,'iron')
    # Gear varies from a caretaker's booth to a treatment room and a depot.
    box(-195,-161,4,-145,-77,109,'silver',sides={1:('locker','med','rack')[i]},mode='fit')
    box(-196,-162,109,-144,-76,112,'iron')
    model('luggage','unique/airport/luggage2',-169,-126,114,7)
    model('books','interiors/books01',-165,-91,112,19)
    model('case','fairgrounds/anvil_case_casters_64',169,129,4,-6)
    model('lantern','unique/spawn_apartment/lantern',170,124,40,-13)
    model('flask','interiors/waterbottle',171,146,40,30)
    model('chair','interiors/foldingchair',-165,123,4,-27)
    model('case','fairgrounds/anvil_case_32',-168,76,4,6)
    s.prop('mug','models/props/cs_office/coffee_mug.mdl',x-171,y+75,37,83)
    if i==0:
        model('luggage','unique/airport/luggage1',153,-141,4,27)
        model('luggage','unique/airport/luggage4',119,-131,5,15)
    if i==1:
        model('case','c17/hospital_cart01',148,-113,23,14)
        model('case','c17/hospital_cart01',176,-138,23,-6)
    if i==2:
        model('case','fairgrounds/anvil_case_64',163,-125,4,-7)
        model('case','fairgrounds/anvil_case_32',163,-125,36,2)
    model('flask','interiors/waterbottle',45,144,45)
    model('books','interiors/books01',-112,-136,4,24)
    model('flask','interiors/waterbottle',-137,152,4,-12)
    s.prop('mug','models/props/cs_office/coffee_mug.mdl',x-116,y-110,4,-59)
    s.gallery_lights.extend([(x+169,y+122,57,(133,77,27),240),
                              (x-108,y,144,(38,55,58),310)])
    s.ent('infodecal',x+127,y-45,5,texture='decals/bloodstain_002')
    for a in (-145,144):
        box(a-7,-191,155,a+7,190,164,'iron')
    for a in (-210,194):
        box(a,-175,13,a+14,-72,20,'wood')
        box(a,72,13,a+14,175,20,'wood')
    for dx in (-106, -64, -22, 20):
        s.ent('weapon_first_aid_kit_spawn', x+dx, y+143, 55, spawnflags=2,
              solid=6, angles='0 90 90', count=1)
    s.ent('weapon_ammo_spawn', x+88, y+143, 46, spawnflags=2, solid=6,
          model='models/props_unique/spawn_apartment/coffeeammo.mdl', angles='0 0 0')
    for dx, weapon in ((-45, ('rifle','rifle_ak47','sniper_military')[i]), (45, ('autoshotgun','shotgun_spas','rifle')[i])):
        s.ent('weapon_'+weapon+'_spawn', x+dx, y-146, 55, spawnflags=2,
              solid=6, angles='0 0 90', count=4)

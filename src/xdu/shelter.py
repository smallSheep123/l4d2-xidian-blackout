"""Paired campaign checkpoints. Coordinates are absolute HU in the caller's scene.

Both halves use the same index, yaw and variant. Only translate between maps.
The campaign owns spawn entities, the surrounding path, NAV and optional events.
"""
from source import HIDE
from . import refuge_rooms,room_profiles,room_life


# Each safe room is furnished identically in the outgoing and incoming
# map. Early scavenging uses tier 1 guns, then one weapon in each useful
# range. No special ammo, explosive guns or extra healing duplicated here.
ARSENAL=(
    ('smg','pumpshotgun','smg_silenced','pistol','crowbar'),
    ('smg_silenced','shotgun_chrome','hunting_rifle','pistol','tonfa'),
    ('rifle','autoshotgun','hunting_rifle','pistol','fireaxe'),
    ('rifle_ak47','shotgun_spas','sniper_military','pistol_magnum','machete'),
    ('rifle_desert','autoshotgun','hunting_rifle','pistol','cricket_bat'),
    ('rifle','shotgun_spas','sniper_scout','pistol_magnum','frying_pan'),
    ('rifle_sg552','autoshotgun','sniper_military','pistol','katana'),
    ('rifle_ak47','shotgun_spas','hunting_rifle','pistol_magnum','crowbar'),
    ('rifle','autoshotgun','sniper_awp','pistol','fireaxe'),
    ('rifle_desert','shotgun_spas','sniper_military','pistol_magnum','tonfa'),
    ('rifle_ak47','autoshotgun','hunting_rifle','pistol','machete'),
    ('rifle_sg552','shotgun_spas','sniper_scout','pistol_magnum','golfclub'),
    ('rifle','autoshotgun','sniper_military','pistol','frying_pan'),
    ('rifle_ak47','shotgun_spas','sniper_military','pistol_magnum','katana')
)
REST={'smg':2.25,'smg_silenced':2.25,'shotgun_chrome':1.75,'pumpshotgun':1.75,
      'rifle':2.25,'rifle_sg552':1.4,'rifle_desert':1.95,'rifle_ak47':2.25,
      'autoshotgun':1.35,'shotgun_spas':4.95,'sniper_scout':1.9,'sniper_awp':1.3,
      'hunting_rifle':2.,'sniper_military':2.,'pistol':1.25,'pistol_magnum':1.25}
MELEE={'tonfa':1.35,'crowbar':2.1,'katana':2.,'frying_pan':.7,'fireaxe':1.45,
       'machete':.95,'golfclub':3.4,'cricket_bat':2.}
def equip(s,index,pt,yaw,side):
    guns=ARSENAL[index-1]
    items=[]
    # The muzzle points along local X and the negative model Y rests on
    # the table. Mirror the pivot when a bench faces the opposite wall.
    for j,gun in enumerate(guns[:4]):
        a,y=((-58,129),(0,129),(58,129),(-50,157))[j]
        yaw0=(yaw+(180 if side<0 else 0))%360
        pivot=5 if gun.startswith(('smg','pistol')) else 14 if gun=='shotgun_spas' else 10
        items.append(s.ent(f'weapon_{gun}_spawn',*pt(a-pivot*side,-y*side,43+REST[gun]),
                   spawnflags=2,solid=6,count=4,angles=f'0 {yaw0} 90'))
    melee=guns[-1]
    # Turn the upright melee weapon along the bench. Roll 90 uses
    # its thin axis for depth, with the handle clear of the pistol.
    items.append(s.ent('weapon_melee_spawn',*pt(17,-154*side,43+MELEE[melee]),
                  spawnflags=2,solid=6,count=1,angles=f'0 {(yaw+90)%360} 90',melee_weapon=melee))
    return items


class _Frame:
    """All local artwork, brushes, hinges and equipment face the same way."""
    def __init__(self, x, y, yaw, z):
        if yaw not in (0, 90, 180, 270):
            raise ValueError('checkpoint yaw must be a quarter turn')
        self.x, self.y, self.z = round(x), round(y), round(z)
        self.yaw = int(yaw)
        self.c, self.d = ((1, 0), (0, 1), (-1, 0), (0, -1))[self.yaw // 90]
        order = (1, 3, 0, 2)
        self.face = tuple(order[(order.index(i)+self.yaw//90) % 4] for i in range(4)) + (4, 5)

    def xy(self, a, b):
        return self.x+a*self.c-b*self.d, self.y+a*self.d+b*self.c

    def point(self, a, b, h):
        return *self.xy(a, b), self.z+h

    def rect(self, l, b, r, t):
        a, c = self.xy(l, b)
        u, v = self.xy(r, t)
        return min(a, u), min(c, v), max(a, u), max(c, v)

    def volume(self, l, b, z, r, t, h):
        l, b, r, t = self.rect(l, b, r, t)
        return l, b, self.z+z, r, t, self.z+h


def layout(index, x, y, yaw=0, z=0):
    """Reserve the room and both approaches before dressing any map.

    bounds is the outside rectangle. Use inside for the CHECKPOINT NAV zone.
    z is the walking surface. Input z is the exterior grade below that floor.
    """
    if index not in range(1, 15):
        raise ValueError('expected a checkpoint pair numbered 1 through 14')
    f = _Frame(x, y, yaw, z)
    spec=dict(index=index, name=f'xd_shelter_{index}', landmark=f'xd_landmark_{index}',
                center=f.xy(0, 0), yaw=f.yaw, z=f.z+6,
                bounds=f.rect(-240, -208, 240, 208), inside=f.rect(-224, -192, 224, 192),
                approach=f.xy(-350, 0), departure=f.xy(350, 0),
                vestibule=f.rect(-336, -84, -240, 84),
                spawns=[f.point(a, b, 10) for a in (54, -54) for b in (-46, 46)])
    return room_profiles.set_layout(spec,f)


class _Room(_Frame):
    def __init__(self, s, spec, entering, variant):
        super().__init__(*spec['center'], spec['yaw'], spec['z']-6)
        self.s, self.spec = s, spec
        self.entering, self.variant = entering, variant
        self.index = spec['index']
        self.plan = refuge_rooms.PLANS[self.index]

    def box(self, l, b, z, r, t, h, mat, *, sides=None, fit=False, solid=True):
        painted = {self.face[k]: v for k, v in (sides or {}).items()}
        o = self.s.box(*self.volume(l, b, z, r, t, h), mat, structural=solid,
                       sides=painted, mode='fit' if fit else 'tile')
        if not solid:
            o.visual_only = o.full = True
            o.scale_lip = False
        return o

    def skin(self, l, b, z, r, t, h, face, mat):
        self.box(l, b, z, r, t, h, HIDE, sides={face: mat}, fit=True, solid=False)

    def prop(self, kind, path, a, b, h, yaw=0):
        self.s.prop(kind, 'models/props'+path+'.mdl', *self.point(a, b, h), (self.yaw+yaw) % 360)

    def light(self, a, b, h, tint, radius):
        self.s.pools.append((*self.point(a, b, h), tint, radius))

    def shell(self):
        box = self.box
        v = self.variant
        facade = ('ws_brick', 'plaster', 'lv_limestone', 'stone')[v]
        base = ('stone', 'lv_limestone', 'ws_brick', 'stone')[v]
        trim = ('iron', 'silver', 'iron', 'wood')[v]
        floor = ('in_lecture', 'in_clinic', 'in_dorm', 'in_stacks')[v]
        paint = 'wc_lime_sh'+str(v)
        box(-240, -208, 0, 240, 208, 6, 'stone', sides={5: floor}).pave = True
        box(-240, -208, 162, 240, 208, 180, 'stone', sides={4: 'ceiling', 5: 'roof'})
        # Deep-set privacy glass, coping, rainwater return and service hatch.
        for side in (-1, 1):
            outward = 3 if side > 0 else 2
            wall = {5-outward: paint}
            b, t = sorted((192*side, 208*side))
            box(-240, b, 6, 240, t, 32, base, sides=wall)
            box(-240, b, 32, 240, t, 101, facade, sides=wall)
            box(-240, b, 143, 240, t, 162, facade, sides=wall)
            # The adjacent masonry protects the cabinet end and gives
            # every interior a deliberate dark corner on one side.
            window = -36 if (side > 0) == (v in (1, 3)) else 36
            for l, r in ((-240, window-92), (window+92, 240)):
                box(l, b, 101, r, t, 143, facade, sides=wall)
            box(window-92, b+6, 103, window+92, t-6, 143, 'iron',
                sides={2: 'sh_privacy', 3: 'sh_privacy'}, fit=True)
            box(window-92, b, 101, window+92, t, 103, trim, solid=False)
            bb, tt = sorted((189*side, 192*side))
            box(-224, bb, 6, 224, tt, 14, trim, solid=False)
            bb, tt = sorted((196*side, 208*side))
            box(-240, bb, 180, 240, tt, 196, trim, sides={5: 'silver'}, solid=False)
            ll, rr = sorted((228*side, 240*side))
            box(ll, -196, 180, rr, 196, 196, trim, sides={5: 'silver'}, solid=False)
            l, r = sorted((224*side, 240*side))
            out = int(side > 0)
            wl, wr = sorted((224*side, 237*side))
            for b, t in ((-192, -35), (35, 192)):
                box(l, b, 6, r, t, 32, base, sides={1-out: paint})
                box(wl, b, 32, wr, t, 162, facade, sides={1-out: paint})
            box(wl, -35, 118, wr, 35, 162, facade, sides={1-out: paint})
            # Recess the facade, keeping all the hardware within the site.
            ll, rr = sorted((237*side, 240*side))
            for yy in (-185, 185):
                box(ll, yy-7, 32, rr, yy+7, 162, base, solid=False)
            box(ll, -49, 118, rr, 49, 124, trim, solid=False)
            box(ll, -23, 132, rr, 23, 140, trim, sides={out: 'tube'}, solid=False)
            box(ll, -192, 156, rr, 192, 162, trim, solid=False)
            # Opposite end sealed by a backed, visibly padlocked roller.
            # Do not give the dummy leaf the checkpoint classname.
            if (side > 0) == self.entering:
                box(l+5, -35, 6, r-5, 35, 118, trim,
                    sides={0: 'sh_roller', 1: 'sh_roller'}, fit=True)
            ll, rr = sorted((218*side, 224*side))
            box(ll, -46, 121, rr, 46, 129, trim, sides={4: 'tube'}, solid=False)
            # Pipe chase inside one jamb and a small electrical panel.
            sign = 1 if (v & 1) else -1
            for yy in (66, 73):
                box(ll, yy*sign-2, 14, rr, yy*sign+2, 162, 'iron', solid=False)
            ll, rr = sorted((215*side, 224*side))
            box(ll, 69*sign-17, 55, rr, 69*sign+17, 94, 'silver',
                sides={1-out: 'sh_breaker'}, fit=True, solid=False)
        # Roof plant stays within the footprint even when the yaw changes.
        xx = 128 if self.index % 3 else -128
        box(xx-45, 67, 180, xx+45, 130, 203, 'silver',
            sides={1: 'ed_louvre', 2: 'ed_louvre', 3: 'ed_louvre'}, fit=True, solid=False)
        box(xx-48, 64, 203, xx+48, 133, 206, trim, solid=False)
        for a in (-104, -70) if v in (0, 2) else (78,):
            # The generic vent proxy hangs from a ceiling. Build the small
            # upright stacks here so the standalone view agrees with the BSP.
            box(a-7, -122, 180, a+7, -108, 221, 'iron', solid=False)
            box(a-10, -125, 221, a+10, -105, 225, 'silver', solid=False)
        # Embedded white chalk mark on the approach side. Keep paint off
        # the door leaf, using the same mark around a corner for oblique views.
        self.skin(-238, 83, 43, -237, 175, 135, 0, 'scare_sh_refuge')
        side = -1 if v < 2 else 1
        b, t = sorted((208*side, 209*side))
        self.skin(-218, b, 38, -161, t, 95, 2 if side < 0 else 3, 'scare_sh_refuge')
        refuge_rooms.ceiling(self)
        self.light(-277, 72, 112, (95, 76, 45), 218)

    def gate(self, locked):
        s, spec = self.s, self.spec
        part = '02' if self.entering else '01'
        x,y,yaw=spec['ports'][int(not self.entering)]
        f=_Frame(x,y,yaw,self.z)
        # Both stock MDLs use the same off-centre hinge. Frame hull extends
        # -8.44..61.56 laterally and -53.37..58.63 vertically from the pivot.
        hinge = f.point(0, -26.56, 59.37)
        name = 'checkpoint_entrance' if self.entering else 'checkpoint_exit'
        s.prop('checkpoint', f'models/props_doors/checkpoint_doorframe_{part}.mdl',
               *hinge, yaw)
        # Swing into the room. An outward leaf across the street caught
        # players turning onto the sill beside the hinge in 09 and 12.
        s.ent('prop_door_rotating_checkpoint', *hinge, targetname=name,
              model=f'models/props_doors/checkpoint_door_{part}.mdl',
              angles=f'0 {yaw} 0', spawnpos=1 if self.entering else 0,
              spawnflags=8192, speed=200, returndelay=-1, distance=90,
              opendir=0, hardware=1, body=1, skin=0, forceclosed=0, disableshadows=1)
        s.ent('info_landmark', *self.point(0, 0, 70), targetname=spec['landmark'])
        change = f'xd_changelevel_{self.index}'
        # Standalone artwork previews also construct individual, unpaired rooms.
        next_map=s.ch.following if hasattr(s,'ch') else self.index+1
        previous=s.ch.previous if hasattr(s,'ch') else self.index
        destination = f'xd_signal{next_map if self.entering else previous}'
        l,b,x,y=spec['inside']
        s.control('info_changelevel', (l,b,self.z+6,x,y,self.z+spec.get('clearance',162)),
                  change, 'tools/toolstrigger', [], map=destination,
                  landmark=spec['landmark'], spawnflags=0 if self.entering else 2)
        spec.update(door=name, hinge=hinge, change=change, destination=destination, seal=None)
        if locked:
            raise ValueError("Checkpoint access must not be obstructed by an extra door.")

    def supply_side(self):
        return (1, -1, -1, 1)[self.variant]

    def stores(self):
        box = self.box
        v = self.variant
        side = self.supply_side()
        # A pair uses the same register whether entering or leaving.
        # Numbers are the bench centreline and signed front edge from
        # the door axis. A shared wall needs the gun muzzle reversed.
        mx, my = self.plan.med
        gx, gy = self.plan.guns
        for x, front, width in ((mx, my, 123), (gx, gy, 91)):
            d = side if front > 0 else -side
            b, t = sorted((side*front, side*front+d*64))
            l, r = x-width, x+width
            top = 'wk_surface'+str(4 if width == 123 else v)
            box(l,b,38,r,t,43,'wk_nosing',sides={5:top,4:'iron'}).mode='bench'
            for y in (b+6,t-9):
                box(l+13,y,31,r-13,y+3,38,'wc_metal',solid=False)
                box(l+13,y+.5,30,r-13,y+2.5,31,'wr_zinc',solid=False)
            for a in (l+10, r-10):
                box(a-3,b+5,6,a+3,t-5,38,'iron')
            low, high = sorted((side*front+d*56, side*front+d*61))
            box(l,low,43,r,high,49,'iron',solid=False)
            box(l+13,low,18,r-13,high,23,'iron',solid=False)
            if abs(front) < 102:
                # An inset service counter returns to the wall. No
                # inaccessible player-width channel behind the bench.
                lo, hi = sorted((side*front+d*64, 189*d))
                box(l,lo,6,r,hi,41,'wc_metal',sides={5:'wr_zinc'})
        gear = []
        for a, rot in zip((-102, -65, -28, 9), (88, 103, 79, 91)):
            gear.append(self.s.ent('weapon_first_aid_kit_spawn', *self.point(mx+a,(my+23)*side,49.5),
                                   spawnflags=2, solid=6, count=1,
                                   angles=f'0 {(self.yaw+rot*side)%360} 90'))
        turn = (self.yaw+(180 if side < 0 else 0)) % 360
        gear.append(self.s.ent('weapon_ammo_spawn', *self.point(mx+81,(my+33)*side,43.1),
                               spawnflags=2, solid=6, count=5,
                               model='models/props_unique/spawn_apartment/coffeeammo.mdl',
                               angles=f'0 {turn} 0'))
        bank = side if gy < 0 else -side
        def gun_point(a, b, h):
            return self.point(gx+a, b+(114-abs(gy))*bank, h)
        gear.extend(equip(self.s,self.index,gun_point,self.yaw,bank))
        self.spec['guns']=ARSENAL[self.index-1]
        self.light(mx,(my+30)*side,107,(49,66,74),204)
        self.light(gx,-(abs(gy)+17)*bank,105,(96,102,90),180)
        self.spec['pickups'] = [o['classname'] for o in gear]
        # A cork board at eye level. Each shift leaves a different note.
        b, t = sorted((188*side, 192*side))
        box(-75, b, 54, 65, t, 97, 'wood',
            sides={2 if side > 0 else 3: f'sh_notes_{v}'}, fit=True, solid=False)
        # The survivors used the space between the privacy glass and
        # the bench. Vertical clearance leaves both the gun silhouettes
        # and the window sill free. The same writing persists on re-entry.
        b, t = sorted((-191*side, -192*side))
        self.skin(-94, b, 52, 94, t, 99, 3 if side > 0 else 2, f'scare_story{self.index:02d}')


def build(s, chapter, index, x, y, yaw=0, *, variant=None, z=0, locked=False):
    """Add one half of a pair. Only the native checkpoint leaf controls access."""
    spec = layout(index, x, y, yaw, z)
    if chapter!=index and index!=getattr(getattr(s,'ch',None),'inlet',chapter-1):
        raise ValueError(f'checkpoint {index} does not belong to chapter {chapter}')
    if variant is None:
        variant = (index-1) % 4
    if variant not in range(4):
        raise ValueError('checkpoint variant must be 0..3')
    spec.update(variant=variant, entering=chapter == index)
    room = _Room(s, spec, spec['entering'], variant)
    group, tier = s.group, s.tier
    try:
        s.group, s.tier = spec['name'], 0
        if index in room_profiles.USES:
            room_profiles.build(room,locked)
        else:
            room.shell()
            room.gate(locked)
            room.stores()
            refuge_rooms.fit(room)
        room_life.install(room)
    finally:
        s.group, s.tier = group, tier
    return spec

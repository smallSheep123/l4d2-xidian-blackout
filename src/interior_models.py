"""Dress ground-floor rooms with static models supplied by the game.

Coordinates are matched to complete furniture assemblies, so the upstairs
radio console and other custom set pieces retain their own geometry.
"""

import random


MODELS = {
    "chair": ("models/props_interiors/foldingchair.mdl",
              "models/props_interiors/chair_office2.mdl",
              "models/props_interiors/chair_cafeteria_atrium.mdl"),
    "monitor": ("models/props_interiors/computer_monitor.mdl",),
    "keyboard": ("models/props_c17/computer01_keyboard.mdl",),
    "mouse": ("models/props/cs_office/computer_mouse.mdl",),
    "bed": ("models/props_unique/hospital/hospital_bed.mdl",),
    "sofa": ("models/props_interiors/sofa.mdl", "models/props_interiors/sofa01.mdl",
             "models/props_interiors/sofa02.mdl"),
    "mug": ("models/props/cs_office/coffee_mug.mdl",),
    "books": ("models/props_interiors/books01.mdl", "models/props_interiors/books02.mdl"),
}


def _collision(brush, x, y, z, a, c, h):
    # Reuse an existing brush, staying within the old floor footprint.
    brush.b = (x-a, y-c, z, x+a, y+c, z+h)
    brush.mats = ["tools/toolsnodraw"]*6


def workstation(s,x,y,z,side=1,pc=False,paired=False,reading=False):
    """Bound the usable tabletop and chairs as one cover object. Z is the floor."""
    rng=random.Random(int(x)*179+int(y)*571+int(z))
    yaw=-90*side
    if pc:
        table='office/desk_01'
        span,depth,height=52,21,32
        kind='workdesk'
    else:
        table='interiors/table_folding'
        span,depth,height=44,18,30
        kind='folding'
    s.prop(kind,'models/props_'+table+'.mdl',x,y,z,yaw)
    low,high=sorted((y-47*side,y+(47 if paired else depth)*side))
    s.box(x-span,low,z,x+span,high,z+height,'tools/toolsnodraw')
    def prop(k,dx,dy,ang,idx=0,t=height):
        s.prop(k,MODELS[k][idx],x+dx,y+side*dy,z+t,ang)
    for q in ((1,-1) if paired else (1,)):
        for dx in ((0,) if pc else (-22,22)):
            prop('chair',dx,-35*q,-yaw*q+rng.randint(-7,7),1 if pc else 2,0)
    if pc:
        prop('monitor',0,7,yaw)
        prop('keyboard',0,-9,yaw)
        prop('mouse',21*side,-9,-yaw)
        if rng.random()<.27:prop('mug',-32,1,rng.randrange(360))
    elif reading or (not paired and rng.random()<.73):
        prop('books',-24,7,0 if side>0 else 180,rng.randrange(2))
        if rng.random()<.33:prop('mug',20,-6,rng.randrange(360))
    elif rng.random()<.35:
        prop('mug',-27,4,34)

def dress(s):
    rng = random.Random(2026031)
    removed = set()
    couches, beds, mattresses, pillows = [], [], [], []
    for o in s.boxes:
        x, y, z, X, Y, Z = o.b
        if o.owner or z > 46 or z < 6:
            continue
        w, d = X-x, Y-y
        m = o.mats[0]
        row = ((x+X)//2, (y+Y)//2, o)
        if "xdu/lounge" in o.mats and z == 6 and w in (142, 170, 172):
            couches.append(row)
        elif m == "xdu/iron" and (z, Z, d) == (6, 36, 68) and w in (162, 164):
            beds.append(row)
        elif m == "xdu/plaster" and (z, Z, d) == (36, 46, 68) and w in (162, 164):
            mattresses.append(row)
        elif m == "xdu/tile" and (z, Z) == (46, 55) and w in (32, 34):
            pillows.append(row)
    def prop(kind, x, y, z, yaw, index=0):
        s.prop(kind, MODELS[kind][index], x, y, z, yaw % 360)

    for x, y, o in couches:
        center_y = next((cy for _,cx,cy,w,d in s.buildings
                         if abs(x-cx)<w/2 and abs(y-cy)<d/2), None)
        if center_y is not None:
            prop("sofa", x, y, 6, 90 if y < center_y else 270, rng.randrange(3))
            _collision(o, x, y, 6, 51, 19, 29)
    for x, y, bed in beds:
        pad = next((o for u,v,o in mattresses if (x,y) == (u,v)), None)
        head = next(((u,o) for u,v,o in pillows if abs(u-x) == 58 and y == v), None)
        if pad is not None and head is not None:
            removed.update((id(pad), id(head[1])))
            prop("bed", x, y, 6, 90 if head[0] > x else 270)
            _collision(bed, x, y, 6, 47, 22, 24)
    s.boxes[:] = [o for o in s.boxes if id(o) not in removed]

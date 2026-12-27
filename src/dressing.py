"""Outdoor set dressing for the campaign. Only references stock L4D2 models.

All of these MDLs have STUDIOHDR_FLAGS_STATIC_PROP. The plant and litter
meshes are decorative. Cars have separate glass models at the same pivot.
"""

import math
import random
from collections import defaultdict


def _models(folder, names):
    return tuple("models/props_"+folder+"/"+name+".mdl" for name in names.split())


MODELS = {
    "tree": _models("foliage", "tree_deciduous_01a urban_streettree01 urban_tree01 mall_tree_medium01"),
    "pine": _models("foliage", "tree_pine04_tall tree_pine04_efficient"),
    # Compact orchard crowns and small urban trees on the flowering avenues.
    "cherry": _models("foliage", "tree_apple01 urban_tree01"),
    "bush": _models("foliage", "urban_bush01 shrub_small urban_tree_base_bushes01"),
    "van": _models("vehicles", "bus01 bus01_2"),
    "lamp": _models("c17", "lamppost03a_on"),
    "bench": _models("urban", "bench001"),
    "bin": _models("street", "trashbin01"),
    "pot": _models("foliage", "flower_barrel urban_pot_fancy01"),
    "rock": _models("foliage", "forestrock_cluster01 forestrock_cluster02"),
    "grass": _models("foliage", "urban_grass_bush01 urban_fern01"),
    "litter": (_models("plants", "pottedplant_tall01_leaves")
               + _models("fairgrounds", "garbage_pile01 garbage_pile02 garbage_pile03")),
    "car": _models("vehicles", "cara_82hatchback cara_95sedan ambulance"),
    "glass": _models("vehicles", "cara_82hatchback_glass cara_95sedan_glass"),
    "cone": _models("fortifications", "orange_cone001_reference"),
    "barrier": _models("c17", "concrete_barrier001a"),
    "luggage": _models("unique/airport", "luggage1 luggage2 luggage4"),
    "opencase": _models("waterfront", "suitcase_open"),
    "rubble": _models("debris", "concrete_debris128pile001a concrete_debris128pile001b"),
}


def _cells(l, b, r, t):
    for i in range(math.floor(l/256), math.floor(r/256)+1):
        for j in range(math.floor(b/256), math.floor(t/256)+1):
            yield i, j


def _extent(w, d, yaw):
    c, s = abs(math.cos(math.radians(yaw))), abs(math.sin(math.radians(yaw)))
    return math.ceil(c*w + s*d), math.ceil(s*w + c*d)


def dress(s):
    """Place scenery, preserving playable entrances, approaches and test points."""
    rng = random.Random(193101)
    busy = defaultdict(list)
    paving = []
    planted, buses = [], []
    ground = max((o.b for o in s.boxes if o.structural and o.b[5] == 0),
                 key=lambda b: (b[3]-b[0])*(b[4]-b[1]))
    xmin, ymin, _, xmax, ymax, _ = ground

    # Survey coordinates must not stretch with the southern map boundary.
    from campus import xy

    def reserve(l, b, r, t):
        for cell in _cells(l, b, r, t):
            busy[cell].append((l, b, r, t))

    def free(x, y, a, c):
        l, b, r, t = x-a, y-c, x+a, y+c
        if l < xmin+32 or b < ymin+32 or r > xmax-32 or t > ymax-32:
            return False
        for cell in _cells(l, b, r, t):
            for X, Y, U, V in busy.get(cell, ()):
                if l < U and r > X and b < V and t > Y:
                    return False
        return True

    for brush in s.boxes:
        l, b, z, r, t, Z = brush.b
        if z == 0 and 0 < Z <= 6:
            if brush.mats[0] in ("xdu/field", "xdu/pool", "xdu/pond"):
                reserve(l, b, r, t)
            elif brush.mats[0] != "xdu/paint":
                paving.append((l, b, r, t, Z))
        elif z < 130 and Z > 15:
            reserve(l-6, b-6, r+6, t+6)
    for _, x, y, w, d in s.buildings:
        a, c = w/2, d/2
        reserve(x-a-50, y-c-50, x+a+50, y+c+50)
        reserve(x-a-270, y-132, x+a+270, y+132)
        reserve(x-155, y-c-270, x+155, y+c+270)
    for _, x, y, *_ in [*s.waypoints, *s.points]:
        reserve(x-100, y-100, x+100, y+100)
    for x, y in (xy(948, 580), xy(29, 970)):
        reserve(x-710, y-710, x+710, y+710)
    for x, y, dx, dy, width, n, step, _ in getattr(s, "ramps", ()):
        length = 2*n*step + 360
        X, Y = x+dx*length, y+dy*length
        m = width/2 + 70
        reserve(min(x,X)-m, min(y,Y)-m, max(x,X)+m, max(y,Y)+m)

    def surface(x, y):
        return max((z for l, b, r, t, z in paving if l <= x <= r and b <= y <= t), default=0)

    def put(category, x, y, yaw, a, c, index=0, *, z=None, sink=0, gap=5):
        x, y, yaw = round(x), round(y), round(yaw) % 360
        a, c = _extent(a, c, yaw)
        if not free(x, y, a+gap, c+gap):
            return False
        z = (surface(x, y) if z is None else z) - sink
        s.prop(category, MODELS[category][index], x, y, z, yaw)
        if category == "car" and index < len(MODELS["glass"]):
            s.prop("glass", MODELS["glass"][index], x, y, z, yaw)
        if category in ("tree", "pine", "car", "van"):
            # The quick BSP uses world brushes for navigation and physics.
            # Keep boxes just inside the trunk or vehicle body, not the foliage.
            if category == "tree":
                u = v = (8, 8, 10, 7)[index]
                height = 138
            elif category == "pine":
                u = v = 17
                height = 151
            else:
                u, v, height = ((231, 53, 129) if category == "van" else
                                [(78, 34, 53), (103, 41, 57), (53, 110, 98)][index])
                if 45 <= yaw % 180 < 135:
                    u, v = v, u
            s.box(x-u, y-v, z, x+u, y+v, z+height, "tools/toolsnodraw")
        reserve(x-a, y-c, x+a, y+c)
        return True

    # Primary sites are given in Hammer units. The lamps extend in local +Y.
    # Keep the original sight lines even where the crown overlaps the pavement.
    for kind, x, y, z, yaw in s.sites:
        variant = rng.randrange(len(MODELS[kind]))
        if kind == "van":
            # Pull over towards the curb; the centre of the street stays open.
            for delta in (-145, 145):
                u = x - delta*math.sin(math.radians(yaw))
                v = y + delta*math.cos(math.radians(yaw))
                if put(kind, u, v, yaw, 245, 63, variant, z=max(z, surface(u,v))):
                    buses.append((u, v, yaw, 1 if delta > 0 else -1))
                    break
        elif kind == "lamp":
            # The lamp reaches 106 units from the pole at a height of 450.
            # Check the projections of sills and overhangs as well as the base.
            side = 1 if yaw == 0 else -1
            for shift in (0, 32, 65):
                v = y+side*shift
                lo, hi = sorted((v-12*side,v+108*side))
                if any(l < x+12 and r > x-12 and b < hi and t > lo and H > 140 and h < 455
                       for l,b,h,r,t,H in (q.b for q in s.boxes)):
                    continue
                if put(kind, x, v, yaw, 13, 13):
                    break
        elif kind == "bush":
            # The plaza's raised planters are intentionally solid below the bushes.
            if z >= 15:
                s.prop(kind, MODELS[kind][0], x, y, z, yaw)
                for dx in (-116, 116):
                    s.prop("grass", MODELS["grass"][0], x+dx, y, z, (yaw+dx)%360)
            else:
                radius = (62,36,67)[variant]
                put(kind, x, y, yaw, radius, radius, variant, gap=0)
        elif kind in ("tree", "pine", "cherry"):
            # Clearance here is for the stem. Branches can overlap each other.
            if not free(x, y, 55, 55):
                continue
            if not free(x, y, 145, 145):
                kind, variant = "cherry", 1
            put(kind, x, y, yaw, 25, 25, variant, z=max(z, surface(x,y)))
            planted.append((x, y))

    # The first vista is a double avenue. Keep the central entry, supplies and
    # sign clear, and leave a gap in front of both north and south buildings.
    for side in (-1, 1):
        for i, site in enumerate((815, 832, 877, 895, 911, 925)):
            x, y = xy(site, 580+side*(24 if site == 925 else 20))
            # Planted street varieties near the eaves, broader crowns by the gate.
            if put("tree", x, y, rng.randrange(360), 33, 33, (1,2,1,2,3,2)[i], gap=40):
                planted.append((x,y))
                put("grass", x+79, y, rng.randrange(360), 37, 35, gap=0)

    # Reserve at least 136 HU for through traffic along every street before
    # distributing small props. The four-way crossing also stays clear.
    for brush in s.boxes:
        if brush.mats[0] != "xdu/asphalt":
            continue
        l, b, z, r, t, Z = brush.b
        if r-l > t-b:
            reserve(l, (b+t)/2-68, r, (b+t)/2+68)
        else:
            reserve((l+r)/2-68, b, (l+r)/2+68, t)

    # Emergency vehicles at the clinic, abandoned pickups by the student housing,
    # and a sparse row of cars parallel to the curb, leaving the through lane open.
    for i, j, angle, model in [
        (873, 931, 2, 2), (875, 908, 84, 1), (185, 169, 182, 0),
        (181, 807, 3, 1), (194, 807, 354, 0), (358, 819, 180, 1),
        (515, 877, 89, 0), (550, 880, 265, 1), (578, 818, 175, 1),
        (678, 807, 183, 0), (695, 807, 171, 1), (814, 942, 92, 0),
        (863, 807, 180, 1), (873, 660, 350, 0), (918, 671, 162, 1),
        (931, 549, 88, 0), (942, 522, 93, 1), (779, 503, 80, 0),
        (769, 478, 191, 1), (588, 460, 94, 0), (498, 477, 2, 1),
        (187, 489, 8, 0), (93, 709, 178, 0), (288, 721, 351, 1),
        (341, 366, 182, 1), (530, 276, 2, 0), (727, 175, 346, 1),
        (862, 445, 337, 0), (932, 442, 84, 1),
    ]:
        x, y = xy(i, j)
        a, c = [(90, 42), (118, 51), (92, 180)][model]
        if put("car", x, y, angle, a, c, model, gap=22) and model == 2:
            for dx in (-77, 0, 77):
                put("cone", x+dx, y-207, dx, 12, 12)

    # Stranded commuters left luggage near the pavement. Use the local frame
    # of the vehicle so rotating a bus also rotates the surrounding cluster.
    for x, y, yaw, side in buses:
        cs, sn = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        for k, a, c, kind in [(0, -167, 96, "luggage"), (1, -118, 108, "luggage"),
                             (2, -80, 91, "luggage"), (0, 279, 30, "cone"),
                             (0, 298, -36, "cone"), (1, 62, 105, "litter")]:
            c *= side
            radius = 12 if kind == "cone" else 39 if kind == "litter" else 18
            # luggage1's model origin is six units below its wheels.
            drop = 6 if kind == "luggage" and k == 0 else 0
            put(kind, x+a*cs-c*sn, y+c*cs+a*sn, yaw+rng.randrange(-9, 10),
                radius, radius, k, gap=2, sink=drop)

    for i, j, angle in [(26, 674, 7), (95, 976, 2), (457, 809, 15),
                        (938, 727, -22), (931, 568, 2), (955, 301, 80),
                        (796, 488, 7), (510, 377, -3), (156, 170, 3)]:
        x, y = xy(i, j)
        if put("barrier", x, y, angle, 12, 58):
            for dx in (-37, 37):
                put("cone", x+dx, y+93, dx+angle, 12, 12)

    # Seating is biased towards classroom entrances, the plaza and canteens.
    for key, x, y, w, d in s.buildings:
        for side in (-1, 1):
            put("pot", x+side*267, y+d/2+128, side*16, 31, 34, int(key in ("lib", "admin", "hall")))
        if key in ("ht", "zy", "dx", "hc", "dxc", "zcant", "lib", "act", "sport", "xy1"):
            u, v = x+w/2-159, y-d/2-102
            if put("bin", u, v, 90, 19, 19):
                put("litter", u-53, v-23, 10, 30, 25, rng.randint(1, 3), gap=0)
    for i, j, angle in [
        (482, 696, -90), (587, 696, 90), (482, 746, -90), (587, 746, 90),
        (507, 814, -90), (558, 825, 90), (507, 874, -90), (558, 886, 90),
        (231, 795, 0), (293, 798, 0), (790, 831, 180), (752, 798, 0),
        (342, 676, 180), (270, 675, 180), (617, 677, 180), (737, 679, 180),
        (136, 864, 90), (134, 420, 90), (38, 262, -90), (117, 636, 180),
        (372, 563, 0), (417, 568, 0), (515, 504, 16), (556, 504, -16),
        (884, 558, 0), (935, 415, 0), (649, 446, 0), (324, 392, 0),
    ]:
        x, y = xy(i, j)
        if put("bench", x, y, angle, 40, 18):
            put("bin", x+84*math.cos(math.radians(angle)), y+84*math.sin(math.radians(angle)),
                angle, 19, 19)

    # Low outcrops around the lake, trees and flower beds. Keep roads unobstructed.
    for i, j in [(34, 537), (64, 512), (96, 513), (120, 539), (123, 603),
                 (44, 620), (92, 637), (302, 454), (526, 531), (552, 528),
                 (838, 179), (741, 296), (282, 734), (215, 512)]:
        x, y = xy(i, j)
        if not surface(x,y):
            put("rock", x, y, rng.randrange(360), 145, 115, rng.randrange(2), sink=8)
    for i, (x, y) in enumerate(planted):
        angle = rng.randrange(360)
        dx, dy = math.cos(math.radians(angle)), math.sin(math.radians(angle))
        if i % 3 == 0 and not surface(x+105*dx, y+105*dy):
            put("grass", x+105*dx, y+105*dy, angle, 40, 44, rng.randrange(2), gap=0)
        if i % 4 == 0:
            put("litter", x-85*dy, y+85*dx, angle+85, 32, 26, gap=0)

    # Isolated clusters at building corners and the abandoned eastbound bus.
    # The concrete scraps crest at 16 HU and stop short of the central lane.
    for i, j, angle in [(901,562,17), (877,660,115), (212,689,132), (357,489,47),
                        (402,757,80), (565,800,28), (133,223,9), (46,698,50)]:
        x, y = xy(i, j)
        if put("rubble", x, y, angle, 64, 64, angle%2):
            put("litter", x+94, y-34, angle+65, 41, 28, 2, gap=0)
    for i, j, angle in [(831,571,31), (789,740,61), (237,819,12), (52,959,148),
                        (711,897,-12), (279,220,55), (540,961,24)]:
        x, y = xy(i, j)
        if put("opencase", x, y, angle, 17, 25):
            put("luggage", x+54, y-26, angle-38, 9, 17, 2)

"""The walk between G and the offices, the training gate and Xinyuan.

The museum and alumni reception use two previously opaque ground-floor bays.
They are outside the optional G/office cores. Their public arcades remain open.
Interior precedents, not blueprints:
  https://see.xidian.edu.cn/info/1051/105541.htm
  https://sme.xidian.edu.cn/html/xyxw/xg/2023/1023/2200.html
  https://xyzh.xidian.edu.cn/xyzh/xyzj.htm
  https://jgrsrc.xidian.edu.cn/info/1126/16678.htm
"""
from source import HIDE
from .world import ext


class _Bay:
    """Local U increases north. Depth increases west from the arcade wall."""
    def __init__(self, s, key, title, footprint, h):
        l, b, r, t = ext(*footprint)
        self.s, self.x, self.y, self.w, self.d = s, r, b, t-b, r-l
        self.h = h
        s.group, s.tier = key, 0
        # Only replace the named ground solid and its two flat east-facing
        # veneers. The outside elevations, arcade, columns and upper storeys
        # come from teaching.gateways and stay in their surveyed positions.
        solid = (l, b, 0, r, t, h)
        def replaced(o):
            if o.group != key:
                return False
            if getattr(o, 'building', None) == title and o.b == solid:
                return True
            a, v, z, A, V, H = o.b
            return ((a, z, A, H) == (r+1, 4, r+2, h) and b <= v < V <= t
                    and o.mats[1] == 'xdu/ed_front')
        remove = {id(o) for o in s.boxes if replaced(o)}
        if len(remove) != 3:
            raise ValueError(f'{title}: check ground floor before cutting the gallery')
        s.boxes[:] = [o for o in s.boxes if id(o) not in remove]
        s.pave(l, b, 0, r, t, 6, 'floor')
        self.wall(0, self.d-18, 6, self.w, self.d, h, 'inside', (0, 1))
        for u in (0, self.w-18):
            self.wall(u, 0, 6, u+18, self.d-18, h, 'inside', (1, 2, 3))
        self.skin(18, 16, h-2, self.w-18, self.d-18, h-1, 'ceiling', (4,))

    def dims(self, u, d, z, U, D, h):
        return self.x-D, self.y+u, z, self.x-d, self.y+U, h

    def wall(self, u, d, z, U, D, h, mat, faces):
        self.s.box(*self.dims(u, d, z, U, D, h), HIDE,
                   sides={f: mat for f in faces}, structural=True)

    def skin(self, u, d, z, U, D, h, mat, faces=(1,), fit=False):
        self.s.skin(*self.dims(u, d, z, U, D, h), mat, faces, 'fit' if fit else 'tile')

    def prop(self, u, d, z, yaw, kind, path):
        self.s.prop(kind, 'models/props'+path+'.mdl', self.x-d, self.y+u, z, yaw)

    def lamp(self, u, d, z, colour, radius):
        self.s.pools.append((self.x-d, self.y+u, z, colour, radius))

    def arcade(self, cuts, trim):
        """Real openings, with a continuous head and a high sill only at windows."""
        last = 18
        self.wall(18, 0, 140, self.w-18, 18, self.h, 'stone', (0, 1, 4))
        for u, U, door in cuts:
            self.wall(last, 0, 6, u, 18, 140, 'stone', (0, 1, 2, 3))
            if door:
                # Two folded-back leaves read as an open door, even edge-on.
                for a in (u-19, U+2):
                    self.wall(a+6, 18, 7, a+11, 85, 136, 'iron', (0, 2, 3, 5))
                    self.skin(a+5, 23, 35, a+12, 80, 125, 'east_doorpane', (2, 3), True)
                    self.skin(a+3, 67, 49, a+14, 71, 83, 'silver', (0, 1, 2, 3))
                self.skin(u, 0, 6, U, 19, 7, 'silver', (5,))
            else:
                self.wall(u, 0, 6, U, 18, 64, 'stone', (0, 1, 5))
                self.skin(u-7, -5, 63, U+7, 24, 67, trim, (0, 1, 5))
                mid = (u+U)//2
                self.wall(mid-3, 4, 64, mid+3, 13, 140, 'iron', (0, 1, 2, 3))
                self.skin(u, 3, 115, U, 14, 119, 'iron', (0, 1, 4, 5))
                # A short blind above eye level, never a solid fake window.
                self.skin(u+2, 15, 120, U-2, 17, 139, 'east_blind', (0, 1), True)
            for a in (u-9, U-1):
                self.skin(a, -5, 6, a+10, 19, 141, trim, (0, 1, 2, 3))
            last = U
        self.wall(last, 0, 6, self.w-18, 18, 140, 'stone', (0, 1, 2, 3))
        self.skin(11, -7, 138, self.w-11, 0, 146, trim, (1, 4, 5))

    def overhead(self, u, depth, cool=False):
        h = self.h
        self.skin(u-53, depth-13, h-17, u+53, depth+13, h-9, 'iron', (0, 1, 2, 3, 4))
        self.skin(u-50, depth-10, h-19, u+50, depth+10, h-17, 'tube', (4,))
        self.lamp(u, depth, h-46, (55, 72, 80) if cool else (97, 74, 51), 334)


def _museum(s):
    a = _Bay(s, 'g', 'G 楼校史馆门厅', (846, 611, 855, 640), 188)
    a.arcade(((125, 293, True), (400, 662, False),
              (771, 939, True), (1048, 1300, False)), 'iron')
    a.skin(69, -8, 148, 349, -2, 183, 'east_history', fit=True)
    a.skin(756, -8, 149, 951, -2, 180, 'east_hours', fit=True)
    # Lower footings and a continuous soffit tie the five actual columns
    # together. The clear public route stays at X857.5.
    a.skin(0, -240, 1, 1392, 0, 3, 'stone', (5,))
    a.skin(0, -227, 161, 1392, -181, 188, 'stone', (0, 1, 4))
    for u in (48, 370, 692, 1014, 1336):
        a.skin(u-19, -228, 0, u+19, -188, 28, 'iron', (0, 1, 2, 3, 5))
    for u in (209, 855):
        a.skin(u-55, -118, 176, u+55, -97, 188, 'iron', (2, 3, 4))
        a.skin(u-50, -116, 175, u+50, -99, 176, 'tube', (4,))
        a.lamp(u, -110, 142, (69, 63, 52), 310)
    for u in (364, 1015):
        a.wall(u, 191, 6, u+17, 414, 188, 'inside', (1, 2, 3))
        a.skin(u-1, 189, 6, u+18, 202, 175, 'iron', (1, 2, 3))
    # Luggage counter and sign-in desk. Leave the centres of both doors,
    # the corridor and space behind the desk available to common infected.
    a.prop(176, 275, 8.2, 0, 'workdesk', '_office/desk_01')
    a.wall(122, 253, 6, 230, 297, 40, HIDE, ())
    a.prop(160, 321, 7.6, 177, 'chair', '_interiors/chair_office2')
    a.prop(142, 276, 40, 178, 'desklamp', '_interiors/lamp_table01')
    a.prop(180, 275, 42, 12, 'clipboard', '_interiors/clipboard01')
    a.prop(214, 277, 41, -13, 'books', '_interiors/books02')
    a.lamp(142, 266, 65, (174, 101, 42), 194)
    a.skin(38, 412, 14, 307, 414, 146, 'east_bags', fit=True)
    a.skin(311, -3, 54, 378, -2, 102, 'east_notice', fit=True)
    a.prop(308, 377, 6, 21, 'luggage', '_unique/airport/luggage1')
    a.prop(335, 372, 7, 51, 'holdall', '_unique/airport/luggage4')
    a.prop(50, 294, 7, -6, 'cooler', '_interiors/water_cooler')
    # Continuous red rail, suspended black track and a period radio case.
    # The illustrations are original abstractions, not photographs of objects.
    a.skin(383, 409, 15, 1013, 414, 173, 'east_timeline', fit=True)
    a.skin(383, 394, 16, 1013, 409, 24, 'iron', (1, 5))
    a.skin(382, 287, 163, 1013, 295, 174, 'iron', (0, 1, 4))
    for u in (445, 688, 929):
        a.skin(u-12, 280, 146, u+12, 303, 163, 'iron', (0, 1, 2, 3))
        a.skin(u-10, 282, 145, u+10, 301, 146, 'tube', (4,))
        a.lamp(u, 325, 124, (114, 78, 47), 247)
    a.wall(494, 293, 6, 751, 356, 40, 'iron', (0, 1, 2, 3, 5))
    a.wall(496, 294, 40, 749, 357, 96, HIDE, ())
    a.skin(490, 291, 40, 755, 358, 44, 'silver', (0, 1, 2, 3, 5))
    for u, width, h, key in ((521, 73, 81, 'east_receiver'), (652, 61, 73, 'east_dial')):
        a.skin(u, 309, 44, u+width, 345, h, 'wood', (0, 2, 3, 5))
        a.skin(u, 308, 44, u+width, 309, h, key, fit=True)
    a.skin(580, 293, 44, 667, 307, 45, 'east_label', (5,), True)
    for u in (496, 745):
        a.skin(u, 294, 44, u+4, 298, 95, 'silver', (0, 1, 2, 3))
    a.skin(496, 294, 93, 749, 298, 96, 'silver', (1, 4, 5))
    # The rear study is quieter and darker than the gallery.
    a.prop(1180, 381, 6.3, 0, 'sofa', '_interiors/sofa02')
    a.wall(1126, 361, 6, 1234, 402, 45, HIDE, ())
    a.prop(1180, 314, 6.2, 0, 'coffee', '/cs_office/table_coffee')
    a.wall(1148, 298, 6, 1212, 330, 30, HIDE, ())
    a.prop(1170, 313, 32, 12, 'books', '_interiors/books02')
    a.prop(1198, 320, 32, -14, 'mug', '/cs_office/coffee_mug')
    a.prop(1316, 384, 6.2, 0, 'filegroup', '_office/filecabinet01group')
    a.wall(1284, 370, 6, 1348, 398, 70, HIDE, ())
    a.skin(1061, 407, 67, 1263, 413, 137, 'east_archive', fit=True)
    a.overhead(205, 174, True)
    a.overhead(843, 134)
    a.overhead(1188, 254, True)
    s.look('校史馆一侧 · 展墙与收音机', (a.x-122)/48, (a.y+846)/48, 217, 6)


def _alumni(s):
    a = _Bay(s, 'admin', '校友之家首层', (846, 553, 851.6, 585), 181)
    # Keep offices on both ends closed. The central reception faces the
    # arcade and is shallow enough to see the projection wall from outside.
    a.arcade(((387, 612, False), (682, 854, True), (930, 1150, False)), 'silver')
    for u, U in ((18, 345), (1190, 1518)):
        a.wall(u, 18, 6, U, 251, 181, 'inside', (2, 3))
        a.skin(u+11, -5, 31, U-11, 0, 130, 'east_blind', fit=True)
    a.skin(627, -5, 146, 909, 0, 177, 'east_alumni', fit=True)
    for u, key in ((354, 'east_archive'), (912, 'east_album')):
        a.skin(u, 244, 40, u+266, 251, 142, key, fit=True)
    a.skin(635, 240, 131, 900, 250, 145, 'iron', (1, 2, 3, 4))
    a.skin(646, 242, 33, 889, 248, 131, 'east_screen', fit=True)
    a.skin(640, 240, 27, 895, 251, 33, 'silver', (1, 2, 3, 4, 5))
    for u in (469, 1054):
        a.prop(u, 216, 6.3, 0, 'sofa', '_interiors/sofa02')
        a.wall(u-54, 196, 6, u+54, 237, 45, HIDE, ())
        a.prop(u, 153, 6.2, 0, 'coffee', '/cs_office/table_coffee')
        a.wall(u-32, 137, 6, u+32, 169, 30, HIDE, ())
        a.prop(u-12, 152, 32, 9, 'books', '_interiors/books01')
        a.prop(u+22, 153, 32, -16, 'mug', '/cs_office/coffee_mug')
        a.prop(u+85, 212, 7, 27, 'plant', '_plants/pottedplant_tall01')
    a.prop(597, 216, 6.3, -13, 'chair', '_interiors/foldingchair')
    a.prop(938, 198, 6.3, 20, 'chair', '_interiors/foldingchair')
    for d in (48, 82):
        a.skin(346, d, 153, 1189, d+6, 161, 'silver', (0, 1, 4))
    a.overhead(516, 147, True)
    a.overhead(993, 147)
    s.look('办公楼Ⅱ区 · 校友会客区', (a.x-68)/48, (a.y+810)/48, 194, 6)


def _works(s):
    """Inward faces of the existing high east entrance. No new road solids."""
    s.group, s.tier = 'eng_train', 1
    x, y, X, Y = ext(714, 766, 725, 779)
    mid = (x+X)//2
    for side, sign, wall in ((3, 1, y+12), (2, -1, Y-12)):
        def panel(a, b, z, A, B, h, key, faces=(side,), fit=True):
            low, high = sorted((wall+sign*b, wall+sign*B))
            s.skin(mid+a, low, z, mid+A, high, h, key, faces, 'fit' if fit else 'tile')
        panel(-264, 0, 5, 264, 2, 281, 'ws_brick', fit=False)
        panel(-264, 2, 5, 264, 5, 45, 'stone', fit=False)
        panel(-232, 2, 182, 232, 7, 258, 'east_shopglass')
        panel(-237, 7, 175, 237, 14, 183, 'stone', (side, 4, 5), False)
        panel(-114, 5, 6, 114, 7, 141, 'east_shopdoor' if side == 3 else 'east_gate')
        for a in (-122, 114):
            panel(a, 5, 6, a+8, 18, 145, 'iron', (0, 1, side), False)
        panel(-123, 6, 141, 123, 22, 156, 'silver', (side, 4, 5), False)
        panel(150, 2, 53, 240, 8, 116, 'east_workboard')
        panel(-202, 2, 45, -167, 12, 91, 'east_switch')
        for a in (-189, -181):
            panel(a, 4, 91, a+3, 8, 277, 'iron', (0, 1, side), False)
        s.pools.append((mid+71, wall+sign*57, 128, (47, 58, 69), 277))
    for a in (x+64, X-64):
        s.skin(a, y+17, 258, a+17, Y-17, 286, 'iron', (0, 1, 4))
    s.skin(X+18, y+155, 298, X+21, Y-155, 345, 'east_workshop', (1,), 'fit')


def _xy(s):
    # Facing west and facing south respectively. Keep the full 170/140 HU
    # clear openings of the imported shells, including both upper lintels.
    s.group, s.tier = 'xy1', 2
    x, y, w, _ = s.cores['xy1']
    x -= w//2
    y -= 214
    for a in (y-103, y+84):
        s.skin(x-14, a, 6, x+16, a+19, 141, 'stone', (0, 2, 3))
        s.skin(x-17, a+4, 6, x-14, a+13, 141, 'iron', (0, 2, 3))
    s.skin(x-11, y-85, 142, x+18, y+85, 155, 'iron', (0, 4))
    s.skin(x-87, y-129, 156, x-86, y+129, 173, 'east_xy1', (0,), 'fit')
    s.skin(x-9, y+125, 55, x-3, y+206, 113, 'east_xyplan', (0,), 'fit')
    s.group, s.tier = 'xy2', 2
    x, y, _, d = s.cores['xy2']
    y -= d//2+10
    s.skin(x-154, y-121, 127, x+154, y-117, 152, 'east_xy2', (2,), 'fit')
    for a in (x-103, x+79):
        s.skin(a-1, y-31, 6, a+25, y-29, 115, 'silver', (2,))
        s.skin(a+8, y-32, 7, a+15, y-31, 114, 'iron', (2,))
    for a in (x-305, x+143):
        s.skin(a, y-5, 47, a+162, y, 113, 'east_blind', (2,), 'fit')
        s.skin(a-4, y-15, 40, a+166, y, 47, 'stone', (2, 4, 5))


def build(s, p):
    """Run once on the whole campus, after streets, before sector slicing."""
    old = s.group, s.tier
    try:
        _museum(s)
        _alumni(s)
        _works(s)
        _xy(s)
    finally:
        s.group, s.tier = old

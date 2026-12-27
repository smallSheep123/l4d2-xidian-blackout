"""Relief and roof silhouettes for the campus buildings, in Hammer units.

The existing shell encloses the rooms. At ground level, inset display windows
extend just nine units beyond solid walls. All other projections are above
head height. On stair elevations the upper work starts above the gallery.
"""


def _intersects(a, b):
    return (a[0] < b[3] and a[1] < b[4] and a[2] < b[5] and
            b[0] < a[3] and b[1] < a[4] and b[2] < a[5])


class Building:
    def __init__(self, scene, spec):
        self.s = scene
        self.key, self.x, self.y, w, d = spec
        self.a, self.c = w//2, d//2
        left, bottom = self.x-self.a, self.y-self.c
        right, top = self.x+self.a, self.y+self.c
        zone = left-325, bottom-325, 128, right+325, top+325, 1700
        self.near = [o.b for o in scene.boxes if _intersects(zone, o.b)]
        # Follow the actual top storey rather than a duplicate height schedule.
        self.h = next(o.b[5] for o in scene.boxes if o.structural and
                      o.b[:2] == (left, bottom) and o.b[3:5] == (right, top))
        self.stairs = any(f['bounds'][0:2] == (left+16, bottom+16) for f in scene.upper)

    def box(self, x, y, z, X, Y, Z, finish, label=None, side=None):
        bounds = (self.x+x, self.y+y, z, self.x+X, self.y+Y, Z)
        if any(_intersects(b, bounds) for b in self.near):
            return
        self.s.box(*bounds, finish, sides={side:label} if label else None,
                   mode='fit' if label else 'tile')
        self.near.append(bounds)

    def elevation(self, sign, end=False):
        """u along the wall, v outward from its structural face."""
        def panel(u, U, v, V, z, Z, finish, label=None):
            if V <= v or U <= u or Z <= z:
                return
            c = self.a if end else self.c
            p, q = (c+v, c+V) if sign > 0 else (-c-V, -c-v)
            if end:
                self.box(p, u, z, q, U, Z, finish, label, int(sign > 0))
            else:
                self.box(u, p, z, U, q, Z, finish, label, 2+int(sign > 0))
        return panel

    def canopy(self, sign, a, metal, posts):
        """Reveal a thin illuminated edge below the existing sign's lower lip."""
        p = self.elevation(sign)
        for j in (-1, 1):
            u, U = sorted((j*199, j*a))
            p(u,U, 16,144, 147,159, metal)
            p(u+9,U-9, 29,130, 142,147, 'tube')
            for i in range(posts):
                k = j*(213+i*44)
                p(k-5,k+5, 18,151, 159,175, 'silver')
        p(-199,199, 129,144, 147,159, metal)
        p(-a-8,a+8, 144,154, 146,159, 'silver')

    def frontage(self, sign, count, trim, ribs, shade, projection, base=206):
        p = self.elevation(sign)
        a, h = self.a, self.h
        reveal = 12 if self.stairs else 0
        for j in (-1, 1):
            # Paired jamb and edge pier support the cantilevered sills. The
            # central glass and the four corner posts are part of the shell.
            p(j*160-23,j*160+23, reveal,32, base,h, trim)
            p(j*(a-46)-44,j*(a-46)+44, 23,32, base,h, trim)
            for i in range(count):
                offset = 172+(a-245)*(i+1)/(count+1)
                u = round((self.x+j*offset)/128)*128-self.x
                thick = 9 if i%2 else 16
                p(u-thick,u+thick, reveal,32, base,h, ribs)
            u, U = sorted((j*147, j*(a-11)))
            if base == 206:
                p(u,U, 18,54, 184,206, trim)
                p(u,U, 18,48, 175,184, shade)
        # Window courses are aligned to the shared 128 unit exterior UV grid.
        for z in range(384, h-28, 128):
            if z >= base+20:
                over = projection if z%256 else (32+projection)//2
                p(-a+16,a-16, 32,over, z-7,z+6, shade)
        p(-a-46,a+46, 32,projection+27, h-16,h+8, trim)
        p(-a+96,a-96, 18,32, h,h+8, trim)
        p(-a-44,a+44, 34,projection+21, h+8,h+19, 'iron')

    def endwall(self, sign, finish, width, fins, tall=False):
        """Project the stair core as a glazed bay with recessed metal brise-soleil."""
        c, h = self.c, self.h
        p = self.elevation(sign, True)
        low = 486 if self.stairs or not tall else 206
        if not self.stairs:
            for j in (-1, 1):
                u, U = sorted((j*132, j*(c-82)))
                p(u,U, 10,19, 51,145, 'glazing')
                p(u-7,U+7, 10,41, 145,155, 'silver')
            p(-188,188, 18,150, 190,206, 'iron')
            p(-189,189, 150,157, 189,207, 'silver')
            p(-80,80, 61,102, 185,190, 'tube')
        if not self.stairs:p(-width,width, 0,24, low,h, 'glazing')
        for j in (-1, 1):
            k = j*(width+32)
            p(k-32,k+32, 0,66, low,h, finish)
            k = j*(c-33)
            p(k-23,k+23, 0,48, low,h, finish)
        for i in range(fins):
            u = round(-width+2*width*(i+1)/(fins+1))
            p(u-6,u+6, 24,61, low+18,h-16, 'silver')
        p(-width,width, 24,66, low,low+18, 'iron')
        p(-width,width, 24,66, h-16,h, 'silver')
        p(-c-27,c+27, 18,94, h,h+20, finish)
        for z in range(384, h-29, 128):
            if z < low+20:
                continue
            for j in (-1,1):
                u, U = sorted((j*(width+64), j*(c-56)))
                p(u,U, 0,34, z-6,z+6, 'silver')

    def teaching_g(self):
        a, c, h = self.a, self.c, self.h
        for j in (-1, 1):
            self.frontage(j, 4, 'plaster', 'brick', 'silver', 79)
            self.endwall(j, 'brick', 188, 6, tall=j>0)
            self.canopy(j, 332, 'iron', 2)
            p = self.elevation(j)
            for side in (-1, 1):
                # The two glazed upper pavilions carry a projecting white
                # crown and a darker band of aluminium blades on each side.
                u = side*(a-183)
                p(u-214,u+214, 28,104, h+217,h+234, 'plaster')
                for k in (-156,-105,105,156):
                    p(u+k-7,u+k+7, 0,57, h+26,h+217, 'silver')
                p(u-182,u+182, 57,73, h+41,h+55, 'iron')
            # Fins in front of the stair glazing, separated from the sills.
            for k in (-99,-33,33,99):
                p(k-6,k+6, 29,32, 238,h, 'silver')
            upper = self.elevation(j, True)
            upper(-c-28,c+28, 20,96, h+217,h+234, 'plaster')
            for level in (h+59,h+116,h+174):
                upper(-c,c, -1,52, level,level+7, 'silver')

    def administration(self):
        h = self.h
        for j in (-1,1):
            self.frontage(j, 3, 'stone', 'brick', 'stone', 54)
            self.endwall(j, 'stone', 164, 4, tall=True)
            self.canopy(j, 369, 'stone', 3)
            p = self.elevation(j)
            # Stone pilasters framing the glazed central tower.
            for side in (-1,1):
                k = side*175
                p(k-32,k+32, 55,114, 237,h-16, 'stone')
                p(k-10,k+10, 114,119, 247,h-23, 'gold')
            p(-208,208, 55,114, h+19,h+63, 'stone')
            p(-221,221, 53,127, h+63,h+78, 'iron')
            p(-140,140, 55,108, h-229,h-16, 'brick')
            p(-96,96, 108,121, h-217,h-25, 'glazing')
            for z in range(270,h-248,96):
                p(-143,143, 55,112, z,z+10, 'silver')
        # Set-back mechanical penthouse, ventilated parapet and light mast.
        self.box(-307,-282,h+20, 307,282,h+128, 'glazing')
        self.box(-335,-304,h+128, 335,304,h+146, 'stone')
        for j in (-1,1):
            for i in range(4):
                k = j*(42+i*74)
                self.box(k-9,282,h+20, k+9,314,h+128, 'stone')
        self.box(-7,-7,h+146, 7,7,h+335,'silver')
        self.box(-10,-10,h+335, 10,10,h+346,'red')

    def teaching_e(self):
        h = self.h
        for j in (-1,1):
            self.frontage(j, 5, 'plaster', 'silver', 'iron', 73)
            self.endwall(j, 'plaster', 131, 4, tall=j>0)
            p = self.elevation(j)
            # Express two offset lecture bays beyond the outer columns.
            for side in (-1,1):
                k = side*1064
                p(k-155,k+155, 74,113, 248,h-16, 'glazing')
                for i in (-168,168):
                    p(k+i-13,k+i+13, 74,144, 248,h-16, 'brick')
                p(k-181,k+181, 32,144, 237,248, 'stone')
                for z in (384,512,640):
                    p(k-155,k+155, 113,141, z-7,z+6, 'silver')
        # Thin, staggered roof monitors echo the lecture bays.
        for k in (-1170,-201,1070):
            self.box(k-184,-217,h+20, k+184,217,h+114, 'glazing')
            self.box(k-218,-243,h+114, k+218,243,h+129, 'silver')

    def broadcasting(self):
        for j in (-1,1):
            self.frontage(j, 5, 'stone', 'stone', 'silver', 79, base=278 if j>0 else 206)
            self.endwall(j, 'stone', 171, 5)
            p = self.elevation(j)
            if j > 0:
                # The forecourt's original portico supports these shadow lips.
                for side in (-1,1):
                    k = side*684
                    p(k-499,k+499, 191,222, 259,278, 'silver')
                    p(k-492,k+492, 190,211, 246,259, 'iron')
                    for i in range(5):
                        u = side*(362+168*i)
                        p(u-46,u+46, 135,151, 236,260, 'silver')
            else:
                self.canopy(j, 321, 'stone', 1)
            # Flanking screens stop below the separate vaulted clerestory.
            for i in (-3,-2,-1,1,2,3):
                k = i*38
                p(k-6,k+6, 79,122, 282,self.h-16, 'gold')

    def library(self):
        h = self.h
        for j in (-1,1):
            p = self.elevation(j)
            self.endwall(j, 'brick', 284, 7)
            if j < 0:
                self.frontage(j, 4, 'stone', 'brick', 'silver', 65)
            else:
                # Retain the original stone piers and extend their side
                # returns toward the quad to form a deep reading loggia.
                for side in (-1,1):
                    for i in range(5):
                        u = side*(316+150*i)
                        p(u-21,u+21, 46,109, 206,h+28, 'stone')
                        p(u-7,u+7, 109,118, 213,h+28, 'gold')
                for z in (256,384,512,640):
                    p(-994,994, 118,144, z-6,z+8, 'iron')
                p(-1107,1107, 43,164, h+28,h+53, 'stone')
                p(-1090,1090, 48,151, h+53,h+62, 'iron')
        for side in (-1,1):
            u = side*786
            self.box(u-256,-544,h+147, u+256,544,h+168,'stone')
            for j in (-1,1):
                self.box(u-222,j*520-14,h+168, u+222,j*520+14,h+187,'iron')

    def arcade(self):
        """Long shop eaves on both sides of the two north-south bars."""
        accent = 'brick' if self.key == 'zc' else 'stone'
        for j in (-1,1):
            p = self.elevation(j, end=True)
            p(-self.c-24,self.c+24,12,105,156,178,'iron')
            p(-self.c-24,self.c+24,0,56,self.h-29,self.h,'silver')
            for u in (-1380,-920,-460,460,920,1380):
                p(u-29,u+29,0,45,184,self.h-29,accent)
            p(-146,146,0,57,184,self.h,'glazing')
            p(-136,136,57,70,223,279,'stone','name_'+self.key)
            q = self.elevation(j)
            q(-150,150,0,54,217,self.h,'glazing')

    def secondary(self):
        """Lower-cost details for the remaining eighteen walk-in buildings."""
        k, a, h = self.key, self.a, self.h
        dorm = k in ('ht','dx','zy','community')
        food = k in ('hc','zcant','dxc')
        if food:
            import dining_faces
            return dining_faces.dress(self)
        glazed = k in ('hall','act','mus','xy1','xy2')
        finish = 'brick' if dorm else 'gold' if k in ('mus','hall') else 'stone'
        for j in (-1,1):
            p = self.elevation(j)
            for side in (-1,1):
                u = side*(a//2 if not glazed else 194)
                p(u-27,u+27, 12 if self.stairs else 0,43, 206,h, finish)
            p(-a-19,a+19, 43,89, h-18,h, 'silver')
            p(-a+96,a-96, 18,75, h,h+15, 'iron')
            if dorm:
                for z in range(256,h-49,208):
                    p(-a+70,a-70, 43,82, z-9,z+9,'plaster')
            elif glazed:
                for i in (-99,-33,33,99):
                    p(i-8,i+8, 29,68, 240,h-18,'silver')
            else:
                for z in range(384,h-35,208):
                    p(-a+59,a-59, 43,67, z-7,z+6,'silver')


def dress(s):
    first = len(s.boxes)
    main = {'g':Building.teaching_g, 'admin':Building.administration,
            'e':Building.teaching_e, 'd':Building.broadcasting, 'lib':Building.library,
            'dc':Building.arcade, 'zc':Building.arcade}
    for spec in s.buildings:
        if spec[0] in ('sport','swim','mus','xy1','hall'):
            continue
        building = Building(s, spec)
        main.get(building.key, Building.secondary)(building)
    assert len(s.boxes)-first <= 1020, 'Exceeded exterior brush budget'

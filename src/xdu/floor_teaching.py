"""Upper-floor interiors on the chapter cuts, in building-local HU.

The clinic's 24 rooms and 64 beds and the existing teaching functions are
retained. The joinery, distribution of workspaces and uses of the landing
recesses are design interpretations, not a surveyed floor plan. No new
department names, prompts or door triggers. Can be applied to a saved cut.
"""
from source import mat


class _Bay:
    """Mirror a bay about its building centre, keeping material faces local."""

    def __init__(self,s,key,z,sx=1,sy=1):
        self.s=s
        self.x,self.y=s.cores[key][:2]
        self.z,self.sx,self.sy=z,sx,sy

    def part(self,l,b,z,r,t,h,m,*,solid=False,face=None):
        a,c=sorted((self.x+l*self.sx,self.x+r*self.sx))
        u,v=sorted((self.y+b*self.sy,self.y+t*self.sy))
        sides=None
        if face:
            i,k=face
            sides={i^int((self.sx if i<2 else self.sy)<0):k}
        o=self.s.box(a,u,self.z+z,c,v,self.z+h,m,structural=solid,
                     sides=sides,mode='fit' if sides else 'tile')
        o.full=True
        o.visual_only=not solid
        # Wall heads are real, shootable solid brushes. Leave the clear
        # space directly underneath them available to the walking graph.
        if solid and z>=100:o.nav_skip=True
        return o

    def wall(self,l,b,z,r,t,h,m):
        return self.part(l,b,z,r,t,h,m,solid=True)


def _doors(s):
    # The clinic already has a reveal and metal stops at every opening.
    # The wide hospital door's working leaf lies flat against the *inside*
    # wall. Keep the entire aperture and the call buttons in the corridor.
    for z in (154,310,466):
        clinic=z==154
        xs=range(-560,561,280) if clinic else range(-580,581,232)
        for side in (1,-1):
            f=_Bay(s,'hospital',z,sy=side)
            f.y+=(-582 if side==1 else 582) if clinic else (-6 if side==1 else 654)
            v=(540 if side==1 else 379) if clinic else 238
            for j,x in enumerate(xs):
                # On 2F the jamb is offset 20 HU. The cabinet side of
                # a ward is kept clear for the cabinet drawers.
                d=-1 if clinic or (j+side+(z==310))%2 else 1
                a=x+(20 if clinic else 0)+d*(50 if clinic else 47)
                w=66 if clinic else 52
                l,r=sorted((a,a+d*w))
                f.part(l,v-4,1,r,v,106,'wc_sill' if z!=310 else 'sage',solid=True)
                # Narrow vision light and pull; both backed by the leaf.
                p=a+d*19
                f.part(p-8,v-5,54,p+8,v-4,93,'wc_metal',face=(2,'wc_smoke'))
                p=a+d*(w-9)
                f.part(p-1,v-8,36,p+2,v-4,52,'wr_zinc')
                if z==154:f.part(l,v-5,5,r,v-4,12,'wc_metal')


def _basin(f,x,b):
    """A hand-washing return. The dark recess is below the moulded rim."""
    p=f.part
    f.wall(x,b,0,x+118,b+35,36,'wc_return')
    p(x,b,36,x+118,b+35,37,'wc_metal')
    p(x,b-1,37,x+30,b+35,41,'wc_sill')
    p(x+84,b-1,37,x+119,b+35,41,'wc_sill')
    for v in (b-1,b+30):p(x+30,v,37,x+84,v+5,41,'wc_sill')
    p(x,b+33,41,x+118,b+35,57,'wc_return')
    p(x+56,b+26,37,x+60,b+30,53,'wr_zinc')
    p(x+56,b+17,50,x+60,b+26,53,'wr_zinc')
    p(x+56,b+17,47,x+60,b+20,50,'wr_zinc')
    for a in (x+28,x+81):p(a,b-2,29,a+10,b,31,'wc_metal')
    p(x+94,b+18,41,x+107,b+28,57,'sage')
    p(x+98,b+18,57,x+103,b+23,61,'wc_sill')
    p(x+98,b+12,59,x+103,b+18,61,'wc_sill')


def _clinic(s):
    _doors(s)
    # 2F: screened wash recess in the open eastern waiting wing. The end
    # of the wall lands between the two existing sets of exterior blinds.
    f=_Bay(s,'hospital',154,sy=-1)
    f.wall(952,199,0,1157,209,142,'wc_lime154')
    f.wall(952,209,0,962,297,104,'wc_return')
    f.part(950,209,104,964,298,107,'wc_metal')
    f.part(951,197,34,994,199,42,'sage')
    f.part(1113,197,34,1157,199,42,'sage')
    _basin(f,994,164)
    # 3F: supply cupboard for the bed linen, inside the north-east recess.
    # A low serving hatch with a post, open end and several actual shelves.
    f=_Bay(s,'hospital',310)
    f.wall(881,474,0,1023,485,44,'wc_return')
    f.wall(881,474,104,1023,485,142,'wc_lime310')
    for u in (881,1017):f.wall(u,474,47,u+6,485,104,'wc_metal')
    f.part(880,464,44,1024,494,47,'wr_oak')
    f.wall(879,616,0,1024,654,115,'wc_metal')
    for h in (7,37,67,97):
        for a in (883,953):f.wall(a,582,h,a+66,616,h+3,'wr_zinc')
    for a in (879,949,1020):
        f.wall(a,582,0,a+4,616,100,'wc_metal')
    for j,(a,h,n) in enumerate(((890,10,3),(962,10,2),(891,40,2),(961,70,3))):
        for k in range(n):
            u=a+((j+k)%3)-1
            f.part(u,586+k,h+7*k,u+48,614,h+7*k+7,'sage' if (k+j)%4==0 else 'wc_sill')
    # 4F: a clean work surface recessed into the south-west landing.
    # Do not enter the arrival line of either flight or the reserve cabinet.
    f=_Bay(s,'hospital',466,sx=-1,sy=-1)
    _basin(f,828,-29)
    f.wall(947,-31,0,1005,6,41,'wc_return')
    f.part(947,-33,41,1007,6,44,'wc_sill')
    f.part(947,2,44,1005,6,97,'wc_metal')
    for z in (57,92):f.part(947,-18,z,1005,2,z+3,'wr_zinc')
    for x in (951,971,988):f.part(x,-15,60,x+12,-1,75,'sage' if x==971 else 'wc_sill')
    # Long tracks in the three-bed bays. The pulled-back curtain occupies
    # the narrow gap between two bed heads, clear of the IVs on the left.
    for d in (1,-1):
        f=_Bay(s,'hospital',466,sy=d)
        f.y+=-6 if d==1 else 654
        for j in ((1,2,3,5) if d==1 else (0,1,3,4)):
            x=-580+232*j+37
            f.part(x-2,12,137,x+2,148,143,'wc_metal')
            length=55+j*11 if d==1 else 80-j*9
            f.part(x-2,14,14,x+2,length,56,'nr_curtain')
            f.part(x-2,14,63,x+2,length,137,'nr_curtain')
            f.part(x-4,14,56,x+4,length,63,'sage')


def _panel(f,l,b,r,t,skin,kind):
    """Long side of a room. Use a solid dado with a real open upper light."""
    if kind=='wall':
        f.wall(l,b,0,r,t,140,skin)
        f.part(l+12,b-1,0,r-16,b,8,'wc_plinth')
    else:
        sill=52 if kind=='slot' else 67
        head=87 if kind=='slot' else 102
        f.wall(l,b,0,r,t,sill,skin)
        f.wall(l,b,sill,r,t+2,sill+3,'wr_oak' if kind=='slot' else 'wc_metal')
        f.wall(l,b,head,r,t,140,skin)
        # Stiles physically divide the openings. A player cannot duck
        # through the slot. No invisible pane over the sight line.
        for u in (l,(l+r)//2-3,r-6):
            f.wall(u,b,sill+3,u+6,t,head,'wc_metal')


def _portal(f,l,b,r,t,skin,hinge):
    """Open door between two wall ends, running in the Y direction."""
    f.wall(l,b,105,r,t,140,skin)
    f.part(l-1,b,102,r+1,t,105,'wc_metal')
    for v in (b,t-3):f.wall(l-1,v,0,r+1,v+3,102,'wc_metal')
    # Door folds back onto the wall. The lever is on the classroom side.
    a=b-53 if hinge<0 else t
    f.wall(r,a,1,r+3,a+53,101,'wr_oak')
    f.part(r+3,a+13,54,r+4,a+39,87,'wc_metal',face=(1,'wc_smoke'))
    p=a+7 if hinge<0 else a+44
    f.part(r+3,p-2,35,r+7,p+3,39,'silver')


def _lecture(s):
    # B2: the paired rooms open on to the existing east and west landings.
    # B4: enclosed teaching bays with a centre aisle. B5: short pin-up
    # walls facing the seminar desks; taller side windows bring light in.
    for z in (154,466,622):
        skin='ei_studio_'+str(z)
        for j in (-1,1):
            f=_Bay(s,'b',z,sx=j)
            b=70 if z==154 else 58
            end=308 if z!=622 else 288
            l=150 if z!=622 else 137
            for k in (-1,1):
                g=_Bay(s,'b',z,sx=j,sy=k)
                _panel(g,l,end,688 if z!=622 else 557,end+10,skin,
                       'wall' if z==466 else 'slot' if z==154 else 'light')
                g.wall(l,b,0,l+10,end,140,skin)
                if z!=622:
                    # Open front entry to either side of the teaching board.
                    g.wall(672,155,0,688,176,140,skin)
                    g.wall(672,end-15,0,688,end,140,skin)
                    if z==154:
                        # Two pendant strips abut the inner side of the head.
                        g.wall(682,176,110,688,end-15,140,skin)
                        g.wall(672,176,110,682,end-15,137,skin)
                    else:g.wall(672,176,110,688,end-15,140,skin)
                    g.part(671,176,107,689,end-15,110,'wc_metal')
                    for v in (176,end-18):
                        g.wall(671,v,0,689,v+3,107,'wc_metal')
                    g.wall(688,116,1,692,176,106,'wr_oak')
                    g.part(692,134,51,693,165,87,'wc_metal',face=(1,'wc_smoke'))
                    g.part(692,121,37,696,133,40,'silver')
                else:
                    g.part(l+10,120,45,l+14,267,109,'wr_oak')
                    g.part(l+14,124,49,l+15,263,105,'wc_return')
                    for u in (133,172,225):
                        g.part(l+15,u,64-(u%3)*3,l+16,u+29,98-u%7,'paper')
            _portal(f,l,-b,l+10,b,skin,j)
            # The old fifth-floor writing surface is the same flat scope
            # texture used on 7F test equipment. Reuse a genuine board face
            # from the classroom below, on the existing brush.
            if z==622:
                for o in s.boxes:
                    if o.group!='b' or o.b[2]!=z+56 or o.b[5]!=z+120:continue
                    if (o.b[0]+o.b[3])/2!=f.x+j*670:continue
                    face=int(j<0)
                    if o.mats[face].startswith('xdu/lab'):
                        o.mats[face]=mat('blackboard__2')
            f.part(659,-96,53,672,96,56,'wr_zinc')
            f.part(659,-96,56,661,96,58,'wc_metal')
            if z==466:
                # Sliding projection cloth on one side leaves room to write.
                f.part(654,-102,122,672,47,131,'iron')
                f.part(661,-97,64,663,42,122,'paper')
                f.part(659,-100,62,665,45,64,'wc_metal')


def _labs(s):
    # The discussion suites on 3F already have enclosed rooms. In upper
    # labs keep x=0, y=+/-293 and the route to the 7F cabinet unobstructed.
    for j in (-1,1):
        for z in (154,466,622,778,934):
            skin='ei_mineral_'+str(z)
            f=_Bay(s,'g',z,sx=j)
            l=216 if z==154 else 158
            for k in (-1,1):
                g=_Bay(s,'g',z,sx=j,sy=k)
                if z in (154,466):
                    _panel(g,l,218,650,228,skin,
                           'wall' if z==154 and k==j else 'light')
                    g.wall(l,66,0,l+10,218,140,skin)
                elif z==622:
                    # Rack row: two short returns frame the cable aisle.
                    # The row remains accessible at both ends.
                    _panel(g,817,216,979,226,'wc_metal','slot')
                    g.wall(674,216,0,704,226,140,'wc_metal')
                    g.wall(704,216,106,817,226,140,'wc_metal')
                    g.part(704,215,103,817,227,106,'wr_zinc')
                elif z==778:
                    _panel(g,257,221,619,232,skin,'wall' if k==1 else 'slot')
                    g.wall(607,154,0,619,221,140,skin)
                else:
                    # Service risers behind the instrument benches and a
                    # grounded work rail. Nothing obscures their controls.
                    g.wall(454,211,0,646,221,54,'wc_return')
                    g.part(452,209,54,648,223,57,'wc_metal')
                    for a in (454,639):g.wall(a,211,57,a+7,221,140,'wc_metal')
                    g.wall(454,191,121,646,211,126,'wc_metal')
                    g.part(470,192,119,631,200,121,'wc_sill')
                    g.part(461,212,112,639,219,121,'iron')
                    for a in (486,519,589,604):
                        g.part(a,209,57,a+3,212,121,'wr_zinc')
            if z in (154,466):_portal(f,l,-66,l+10,66,skin,-j)


def install(s):
    """Run once near the end of assembly. No new materials or model paths."""
    if hasattr(s,'floor_teaching'):return s.floor_teaching
    job={7:_lecture,10:_labs,11:_clinic}.get(s.chapter)
    if job is None:return {}
    old=s.group,s.tier
    first=len(s.boxes)
    try:
        s.group,s.tier='floor_teaching',2
        job(s)
    finally:
        s.group,s.tier=old
    extra=s.boxes[first:]
    s.floor_teaching={'pieces':len(extra),'solids':sum(o.structural for o in extra)}
    return s.floor_teaching

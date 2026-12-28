"""Close the service opening against its real frontage or planted verge.

Only the moving leaf crosses the route. Ends are short, grounded, capped
building elements. The earthen returns meet the park boundary behind them.
"""
from collections import Counter
from shapely import LineString
from .commons import _rise


def install(s):
    if 2 in s.rooms and not s.rooms[2]['entering']:
        from . import pool_room
        pool_room.apron(s)
    for k in s.ch.sectors:_posts(s,k)

def _posts(s,k):
    if k not in (1,2,9,14):return
    from .sector import delta
    dx,dy=delta(s,k)
    old=s.group,s.tier
    s.group,s.tier='gate_post',0
    def mass(l,b,z,r,t,h,m,face=None,tag=1,solid=False):
        o=s.box(l+dx,b+dy,z,r+dx,t+dy,h,m,structural=solid,sides={tag:face} if face else {},
                mode='fit' if face else 'tile')
        if not solid:o.visual_only=o.full=True
        return o
    def bank(*points):
        _rise(s,LineString(points),310+k,Counter(),two_sided=True)
    def post(x,y,h):
        mass(x-13,y-13,0,x+13,y+13,h,'so_pier',solid=True)
        mass(x-17,y-17,2,x+17,y+17,19,'rd_cast')
        mass(x-16,y-16,h,x+16,y+16,h+6,'wc_sill')
    if k==1:
        # Ginkgo avenue. Walk between the two stone cheeks of a verge.
        # Pull the line back on the east to leave the tree in the bed.
        # Join the west retaining bank all the way to its diagonal
        # return. The old end met the previous detached guard room.
        bank((2254,-2764),(2610,-2714),(2832,-2672),(2974,-2555))
        bank((3804,-2555),(3945,-2417),(4181,-2428),(4330,-2424))
        post(2973,-2555,134);post(3805,-2555,146)
    elif k==2:
        # Pump access below Zhongnan's south windows. One return of the
        # wet equipment room makes an L, with a recessed slatted store
        # opposite the windows and an overhang on poured concrete piers.
        mass(1246,-5296,0,1680,-5245,158,'lv_limestone',solid=True)
        mass(1241,-5300,158,1680,-5220,169,'wr_zinc')
        mass(1244,-5245,0,1680,-5238,24,'stone')
        for x in (1285,1412,1540):
            mass(x,-5245,41,x+98,-5240,125,'iron','ed_louvre',3)
            mass(x-4,-5240,36,x+102,-5234,41,'silver')
            for u in (x+2,x+94):mass(u,-5240,41,u+3,-5236,124,'wc_metal')
        for x in (1328,1608):
            mass(x,-5236,154,x+64,-5223,158,'iron')
            mass(x+5,-5235,152,x+59,-5225,154,'tube')
        s.pools.append((1450+dx,-5182+dy,118,(72,101,104),232))
        from . import pool_room
        pool_room.apron(s)
    elif k==9:
        # North side of the road by F. Tie the planting to the last
        # column so there is no second unmetred route behind the trees.
        bank((3844,1992),(3890,2126),(3961,2227),(3978,2389))
        post(3844,1994,148)
    elif k==14:
        # Side entry between the facing dormitory walls. The two existing
        # wings frame a porter window and a short run of rolling shutters.
        for lo,hi,style in ((-304,-127,0),(300,704,1)):
            mass(-5114,lo,0,-5024,hi,153,'lv_clay',solid=True)
            mass(-5122,lo,153,-4986,hi,165,'wr_zinc')
            mass(-5024,lo,0,-5016,hi,23,'rd_cast')
            for j in range(1+style*2):
                a=lo+(hi-lo)*j//(1+style*2)+13
                b=lo+(hi-lo)*(j+1)//(1+style*2)-13
                base=27 if style else 46
                mass(-5024,a,base,-5020,b,122,'iron','sh_roller' if style else 'ws_eastglass')
                mass(-5020,a-5,base-4,-5012,b+5,base,'wc_sill')
                if not style:mass(-5020,(a+b)//2-2,base,-5017,(a+b)//2+2,122,'silver')
        s.pools.append((-4948,-206,121,(124,83,54),264))
    s.group,s.tier=old


"""Chang'an sports grounds. Coordinates relative to the painted track centres."""
from source import HIDE
from west_blocks import COURTS


def _centres():
    from campus import xy
    for name, cx, cy, *_ in COURTS:
        if name in ('北操场','南操场'):
            yield name=='北操场', *xy(cx,cy)


def facets():
    # Six tensioned bays. A common section keeps every face a planar quad
    # in both the BSP and the browser's four-corner surface renderer.
    _, x, y = next(p for p in _centres() if p[0])
    for n in range(6):
        for j in range(4):
            u=y-576+192*n+48*j
            def point(t,side):
                return (x+(-1256 if side==0 else -932),u+48*t,
                        294+14*side+(54,18,0,18,54)[j+t])
            a,b,c,d=point(0,0),point(0,1),point(1,1),point(1,0)
            yield (a,b,c,d),'stone'
            yield (d,c,b,a),'stone'
    for v in range(-576,577,192):
        # Exposed front edge of each support and the upper stay.
        for u,p,w,z in [(-944,292,-944,362),(-1242,398,-944,362)]:
            a,b=(x+u,y+v-3,p),(x+u,y+v+3,p)
            c,d=(x+w,y+v+3,z),(x+w,y+v-3,z)
            yield (a,b,c,d),'silver'
            yield (d,c,b,a),'silver'


def dress(s):
    import scavenge
    from campus import ESCAPE
    cfg=scavenge.config()
    keep=[ESCAPE]+[p[:2] for p in cfg['cans']+[cfg[k] for k in ('tank','radio','generator','nozzle')]]
    keep.extend((p[1],p[2]) for p in s.waypoints+s.points)
    keep.extend(g[k][:2] for st in s.route for g in st['goals'] for k in ('pos','second'))
    for north,x,y in _centres():
        # Retire only the four placeholder rows and the duplicate solid rear
        # block. The old southern seating was offset from the track paint.
        yy=y+(0 if north else 48)
        xx=x+(0 if north else 48)
        def old(o):
            l,b,z,r,t,h=o.b
            return ((b,t,z)==(yy-575,yy+575,0) and 38<=r-l<=40
                and xx-1050<=l<=xx-920 and h in (104,80,56,32)
                or north and o.b==(x-1200,y-516,0,x-960,y+516,284))
        s.boxes[:]=[o for o in s.boxes if not old(o)]
        if not north:
            # The legacy south goals shared the offset of the old seating.
            for o in s.boxes:
                l,b,z,r,t,h=o.b
                if (abs((b+t)/2-yy)==975 and t-b==8 and
                    abs((l+r)/2-xx)<=134 and o.mats[0]=='xdu/silver'):
                    o.b=(l-48,b-48,z,r-48,t-48,h)
        def box(l,b,z,r,t,h,m):
            s.box(x+l,y+b,z,x+r,y+t,h,m,structural=m==HIDE)
        def prop(tag,path,u,v,z,angle=0):
            s.prop(tag,'models/props_'+path+'.mdl',x+u,y+v,z,angle)
        # Rows are spaced 32 HU apart and rise 16 HU on Valve's 6-row unit.
        # The middle remains a free ascending aisle at the south ground.
        back=-1196 if north else -1120
        front=back+192
        for side in (-1,1):
            width=384 if north else 256
            mid=side*(width//2+(192 if north else 96))
            low,high=mid-width//2,mid+width//2
            for j in range(6):
                l=back+j*32
                box(l,low,0,l+32,high,96-j*16,'blue' if j<3 else 'sage')
            for v in range(low+64,high,128):
                prop('stands','fairgrounds/stadium_bench6',back+16,v,96,90)
                prop('rail','mill/mill_railing_128',back+2,v,96,90)
            box(back,low,96,back+4,high,139,HIDE)
            if north:
                # A separate yellow stair on each side of the red rostrum.
                for j in range(6):
                    v=side*144
                    box(back+j*32,v-48,0,back+j*32+32,v+48,96-j*16,'gold')
        if north:
            box(back,-96,0,front,96,96,'red')
            box(back,-96,96,front,96,100,'deck')
            box(back,-94,100,back+10,94,224,'iron')
            for j in (-1,1):
                prop('speaker','fairgrounds/front_speaker',front-30,j*69,100)
            for v in range(-576,577,192):
                box(-1248,v-6,0,-1236,v+6,406,'silver')
                prop('truss320','c17/truss02d',-1084,v,276,90)
                prop('flood','urban/flood_light001_02',-949,v,257,180)
            box(-1236,-576,0,back,576,96,'iron')
            for v in range(-448,449,128):
                prop('rail','mill/mill_railing_128',-1225,v,96,90)
            box(-1227,-512,96,-1223,512,139,HIDE)
        # The stock fence is 512 x 128 with its pivot on the ground line.
        # Breaks are deliberate at the entrance, can returns and NW exit.
        def line(axis,lo,hi,across=False):
            assert (hi-lo)%64==0 and hi>lo
            def pos(v):
                return (v,axis) if across else (axis,v)
            l,b=pos(lo)
            r,t=pos(hi)
            if across:b,t=b-4,t+4
            else:l,r=l-4,r+4
            # One hull per continuous run, irrespective of infill lengths.
            for X,Y in keep:
                assert not (l-96<X-x<r+96 and b-96<Y-y<t+96), (north,l,b,r,t,X-x,Y-y)
            while hi>lo:
                length=512 if hi-lo>=512 else 64
                prop('trackwire'+str(length),'exteriors/roadsidefence_'+str(length),
                     *pos(lo+length//2),0,90 if across else 0)
                lo+=length
            box(l,b,0,r,t,128,HIDE)
        line(-1344,-1536,-896)
        line(-1344,-640,1536)
        line(-1536,-1344,-320 if north else -192,True)
        line(-1536,192,960,True)
        if north:
            # Keep the diagonal from the radio to the northwest gate clear,
            # and a second double gate around can 2 (943,747).
            line(1536,-1344,-1152,True)
            line(1536,-384,960,True)
            line(960,-1536,-384)
            line(960,-64,512)
            line(960,960,1536)
        else:
            line(1536,-1344,-192,True)
            line(1536,192,960,True)
            line(960,-1536,-128)
            line(960,128,1536)
        # A low plinth and taps face the track, inside the fence.
        v=1064 if north else 820
        box(-1332,v-50,0,-1292,v+50,42,'stone')
        for k in (-1,1):
            prop('drinking','interiors/drinking_fountain',-1292,v+k*25,8)
        prop('bench','urban/bench002',-1295,v-142,0,90)
        box(-1333,v-206,0,-1257,v-78,32,HIDE)
        s.points.append(('北操场 · 西看台' if north else '南操场 · 场边围网',
                         x-380,y+391 if north else y+594,210 if north else 217,6))

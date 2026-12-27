"""Original moving leaves. One sealed Source hull carries an open welded
frame or a ribbed shop shutter. Every surface is local to its moving parent.
Dimensions and mounting direction are shared by BSP and walk-through.
"""
from .handgoods import block

def geometry(station):
    from .lane_gate import FRAMES
    axis,_,_,_,front,_,ht,_,half=FRAMES[station]
    def orient(x,d,z):
        # A pure rotation keeps winding consistent on the east/west gates.
        if axis:return x,d,z-ht/2
        return d,-x,z-ht/2
    def piece(l,d,z,r,t,h,key,ends=None,sides=None):
        for poly,m in block(l,d,z,r,t,h,key,sides=sides,only=ends):
            yield tuple(orient(*p) for p in poly),m

    # Folded end caps at the jambs. Each rail sits against the tube behind it.
    trim={1:'wr_zinc',2:'silver',4:'iron',5:'wr_zinc',9:'wc_metal',
          11:'wc_metal',13:'wr_zinc',14:'iron'}[station]
    p=half-4
    for a in (-half,p):
        yield from piece(a,-3,0,a+4,3,ht,trim)
    if station in (2,9,13):
        # Pool plant access, a steel fire shutter and the mall's punched
        # rolling shutter. Thin reveals between pressed ribs catch the torch.
        count={2:10,9:13,13:15}[station]
        yield from piece(-p,-2.8,0,p,2.8,6,'rb_gasket')
        openings={2:{6,7},9:{6},13:{5,6,7,8,9,10,11}}[station]
        for i in range(count):
            low=6+round(i*(ht-6)/count)
            high=6+round((i+1)*(ht-6)/count)
            if i in openings:
                yield from piece(-p,-1.95,low,p,1.95,low+1.8,trim)
                step={2:25,9:18,13:31}[station]
                for u in range(-p+10+(i%2)*8,p-1,step):
                    yield from piece(u-1,-1.2,low+1.8,u+1,1.2,high,trim,(0,1,2,3))
            else:
                mat={2:'sage',9:'iron',13:'wc_metal'}[station]
                yield from piece(-p,-1.6,low,p,1.6,high,mat,(2,3,4,5))
                yield from piece(-p,-2.7,low,p,2.7,low+1.25,trim,(2,3,5))
                if station==9 and i in (3,9):
                    yield from piece(-p+5,-1.9,low+1.51,p-5,1.9,high-.75,'red',(2,3,4,5))
        return

    # The upper floor dorm cut still fits the 16-bit Source vertex table.
    # Use the same number of rails on both faces by sharing one square tube.
    foot={1:12,4:20,5:8,11:9,14:16}[station]
    coat={1:'iron',4:'nic_bronze',5:'iron',11:'sage',14:'wr_zinc'}[station]
    yield from piece(-p,-2.6,0,p,2.6,foot,coat,(2,3,4,5))
    yield from piece(-p,-2.5,ht-5,p,2.5,ht,trim,(2,3,4,5))
    n={1:16,4:17,5:14,11:13,14:10}[station]
    for i in range(1,n+1):
        pos=round(-p+i*2*p/(n+1),2)
        radius=1.9 if station==14 else 1.4
        yield from piece(pos-radius,-1.2,foot,pos+radius,1.2,ht-5,coat,
                         (0,1,2,3),{0:trim if station!=14 else coat})
    if station==14:
        yield from piece(-p,1.2,44,p,2.5,49,'iron',(2,3,4,5))
        yield from piece(-p,-2.6,98,p,-1.2,102,'iron',(2,3,4,5))
        return
    rows={1:(36,89),4:(26,90,104),5:(37,82),11:(28,66,100)}[station]
    for i,z in enumerate(rows):
        d,t=(-2.85,-1.2) if i%2 else (1.2,2.85)
        yield from piece(-p,d,z,p,t,z+4,trim,(2,3,4,5))
    # Flush wear strips, shallow reflective tabs and a lower folded edge.
    yield from piece(-p,-2.99,foot-2,p,2.99,foot,trim,(2,3,4))
    for i in (-1,1):
        l,r=sorted((i*(p-8),i*(p-27)))
        d,t=sorted((front*2.63,front*2.98))
        yield from piece(l,d,2,r,t,foot-3,'red' if station in (4,11) else 'lock_brass')
    if station==4:
        # Dark bronze centre panel on the residential entrance.
        yield from piece(-22,-2.91,50,22,-1.21,74,'nic_bronze')
        yield from piece(-19,-2.98,52,19,-2.92,72,'iron')
    if station==5:
        # Keeper is welded to the moving leaf opposite the fixed hasp.
        yield from piece(-p,-2.7,56,-p+27,-1.22,70,'wr_zinc')
        yield from piece(-p+15,-2.98,58,-p+26,-2.72,67,'iron')

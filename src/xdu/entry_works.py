"""Replace the repeated rectangular porch supports on occupied buildings.

The original footprint is the plinth. Each shaft steps back and meets the
actual underside of the canopy. No light or surface projects into the lanes.
"""
from source import mat

# Plinth height, post width, depth, facing, shoe and soffit finishes.
PROFILES={
    'admin':(23,16,22,'ep_flute','ep_granite','ep_rib'),
    'community':(32,19,26,'ep_glaze','ep_granite','wc_flat'),
    'hospital':(17,22,19,'ep_med','wc_metal','ep_slab'),
    'lib':(19,21,25,'ep_book','ep_basalt','ep_rib'),
    'a':(28,19,25,'ep_ceramic','ep_granite','ep_slab'),
    'b':(21,18,24,'ep_flute','ep_basalt','ep_rib'),
    'c':(14,15,17,'ep_reed','ep_granite','ep_stripe'),
    'e':(19,19,21,'ep_ceramic','ep_basalt','ep_rib'),
    'f':(18,20,18,'ep_reed','ep_basalt','ep_stripe'),
    'g':(24,16,23,'ep_stone','ep_granite','ep_slab'),
    'xy2':(18,14,24,'ep_book','ep_granite','ep_rib'),
    'zy':(26,20,24,'ep_glaze','ep_granite','ep_stripe'),
    'ht':(18,20,22,'ep_ceramic','ep_basalt','ep_slab'),
    'dx':(23,18,26,'ep_stone','ep_basalt','ep_rib'),
}


def install(s):
    if hasattr(s,'porch_posts'):return
    s.porch_posts=[]
    seen={}
    for o in s.boxes:
        if o.group not in PROFILES:continue
        l,b,z,r,t,h=o.b
        if (r-l,t-b,z,h) not in ((24,38,0,123),(398,128,122,127),(198,20,120,122)):continue
        seen[o.group,o.b]=o
    old=s.group,s.tier
    try:
        for (k,(L,B,_,R,T,h)),cap in seen.items():
            if h!=127:continue
            x=(L+R)//2
            floor,width,depth,facing,shoe,soffit=PROFILES[k]
            for f,y in ((1,B-1),(-1,T+1)):
                def strip(l,b,z,r,t,h):
                    b,t=sorted((y+b*f,y+t*f))
                    return (x+l,b,z,x+r,t,h)
                def add(l,b,z,r,t,h,m,solid=False,skin=None):
                    o=s.box(*strip(l,b,z,r,t,h),m,mode='fit',structural=solid,
                            sides={3 if f>0 else 2:skin} if skin else None)
                    o.full=True
                    if not solid:o.visual_only=True
                    return o
                posts=[seen.get((k,strip(j*91-12,1,0,j*91+12,39,123))) for j in (-1,1)]
                if not all(posts):continue
                s.group,s.tier=k,cap.tier
                cap.full=True
                cap.mode='fit'
                cap.mats=[mat(shoe)]*4+[mat(soffit),mat('wr_zinc')]
                lamp=seen.get((k,strip(-99,51,120,99,71,122)))
                if lamp:
                    lamp.full=True
                    # Compact light housings let the beam and the recess
                    # read against the reflected light from the paving.
                    length={'hospital':54,'community':36,'lib':65,'b':78,
                            'ht':62,'admin':57,'dx':52,'g':60}.get(k,72)
                    lamp.b=strip(-length,54,119,length,68,122)
                    lamp.mats=[mat('dw_alu')]*4+[mat('tube'),mat('wr_zinc')]
                    if k in ('hospital','lib','a','c','f','g'):
                        for j in (-1,1):
                            span=length+24 if k=='hospital' else length+13
                            add(span*j-3,32,119,span*j+3,91,122,'wc_metal')
                # No cross-head through the original sign or the fire door.
                if k in ('admin','community','hospital','lib','b','g','xy2'):
                    add(-101,12,113,101,34,122,shoe)
                for j,part in zip((-1,1),posts):
                    u=91*j
                    part.b=strip(u-12,10,0,u+12,39,floor)
                    part.mats=[mat(shoe)]*6
                    part.mode='fit';part.structural=part.full=True
                    lo=u-width//2;hi=lo+width
                    head=113 if k in ('admin','community','hospital','lib','b','g','xy2') else 122
                    front=10+depth
                    add(lo,10,floor,hi,front,head,facing,True)
                    if k=='ht':continue
                    if k in ('hospital','lib','admin','xy2'):
                        # Waist-level band and stainless kick return.
                        if k=='hospital':
                            add(lo-1,10,43,hi+1,front+1,51,'ep_jade')
                        add(lo-1,10,floor,hi+1,front+1,floor+3,'wr_zinc')
                    if k in ('admin','b','lib','xy2','c','f'):
                        for du in (lo+1,hi-3):
                            add(du,front,floor+4,du+2,front+2,head-2,
                                'dw_bronze' if k in ('b','lib','admin') else 'wr_zinc')
                    if k in ('a','b','c','e','f','g') and j==f:
                        add(u-7,front+2,57,u+7,front+4,78,'dw_alu',skin='ep_letter_'+k)
                        for dz in (60,74):
                            add(u-3,front,dz,u+3,front+2,dz+1,'iron')
                    if k=='hospital' and j==f:
                        add(lo+3,front,61,hi-3,front+2,77,'wc_flat',skin='ep_cross')
                    if k in ('community','dx','zy','admin') and j==-f:
                        add(u-5,front,46,u+5,front+3,67,'iron',skin='ep_bell')
                        add(u-6,front,67,u+6,front+5,68,'wc_metal')
                s.porch_posts.append((k,x,y,f))
    finally:
        s.group,s.tier=old

def paints():
    from materials import canvas,age,font
    from random import Random
    from math import sin
    rng=Random(54126)
    slabs={'ceramic':(133,72,52),'glaze':(152,137,103),'med':(179,196,186),
           'stone':(181,161,128),'granite':(99,95,88),'basalt':(64,65,65),
           'jade':(55,102,96),'flute':(133,110,78),'book':(104,86,63),'reed':(119,133,135)}
    for k,base in slabs.items():
        def colour(d):return tuple(max(0,min(255,u+int(d))) for u in base)
        post=k not in ('granite','basalt','jade')
        h=512 if post else 128
        im,d=canvas(base,128,h)
        if k in ('flute','book','reed'):
            width={'flute':16,'book':26,'reed':11}[k]
            for x in range(128):
                a=x%width
                v=18*sin(a*5.18/width)-4*(a==0)
                if a<2:v-=37
                if a==2:v+=52
                d.line((x,0,x,h),fill=colour(v))
            for y in ([48,447] if k!='book' else [39,288,471]):
                d.line((0,y,127,y),fill=colour(-44),width=3)
                d.line((0,y+2,127,y+2),fill=colour(12))
        else:
            w,H={'ceramic':(64,25),'stone':(128,96),'med':(43,41),'glaze':(64,48)}.get(k,(128,h))
            for j,y in enumerate(range(0,h,H)):
                for x in range(-w//2 if k=='ceramic' and j%2==1 else 0,128,w):
                    tint=rng.uniform(-9,9)
                    d.rectangle((x,y,x+w-1,y+H-1),fill=colour(tint),outline=colour(-38))
                    d.line((x+1,y+2,x+1,y+H-2,x+w-3,y+H-2),fill=colour(12+tint))
                    if k in ('med','glaze'):
                        d.line((x+3,y+1,x+w-3,y+1),fill=colour(27+tint))
            if k in ('granite','basalt','stone'):
                for i in range(1040*(2 if post else 1)):
                    x=rng.randrange(128);y=rng.randrange(h)
                    d.line((x,y,x+rng.randrange(1,4),y-1),fill=colour(rng.uniform(-32,30)))
        for x in (2,124):
            d.line((x,0,x,h),fill=colour(-41),width=3)
            d.line((x+2,0,x+2,h),fill=colour(21))
        for _ in range(49):
            x,y=rng.randrange(126),rng.randrange(h)
            d.line((x,y,x+rng.uniform(-1,2),y+rng.uniform(1,17)),fill=colour(-22))
        yield 'ep_'+k,age(im,1.07)
    for name,base,W in [('rib',(88,74,62),15),('slab',(133,137,134),84),('stripe',(103,110,117),32)]:
        im,d=canvas(base,512,256)
        for i in range(0,512,W):
            d.line((i,0,i,255),fill=tuple(k-44 for k in base),width=3)
            d.line((i+2,0,i+2,255),fill=tuple(k+19 for k in base))
        for i in (22,226) if name!='slab' else (53,116,180):
            d.line((0,i,511,i),fill=(46,44,41),width=2)
            d.line((0,i+2,511,i+2),fill=(132,129,125))
        yield 'ep_'+name,age(im,1.22)
    for k in 'abcefg':
        hues=dict(a='#663935',b='#554537',c='#394957',e='#514037',f='#464f49',g='#3e4952')
        im,d=canvas(hues[k],128,256)
        d.rectangle((3,4,124,251),outline='#b1a18b',width=2)
        d.line((19,188,109,188),fill='#938770',width=3)
        d.text((64,112),k.upper(),font=font(119),anchor='mm',fill='#dfd6b9')
        d.text((64,213),'1F',font=font(24),anchor='mm',fill='#bdb59e')
        for a in (11,116):
            for b in (17,236):d.ellipse((a-2,b-2,a+2,b+2),fill='#4c504e',outline='#a39883')
        yield 'ep_letter_'+k,age(im,.87)
    im,d=canvas('#dad7ca',128,128)
    d.rectangle((4,4,123,123),outline='#566766',width=2)
    for p in ((49,21,78,106),(21,49,106,78)):d.rectangle(p,fill='#843836')
    yield 'ep_cross',age(im)
    im,d=canvas('#737575',128,256)
    d.rectangle((5,5,122,249),outline='#424548',width=3)
    for a in (15,112):
        for b in (15,237):d.ellipse((a-3,b-3,a+3,b+3),fill='#383536',outline='#b6b0a8')
    for y in range(34,88,7):d.rounded_rectangle((23,y,104,y+3),2,fill='#242722')
    d.rectangle((24,106,104,131),fill='#2d3633')
    for x in (35,63,91):
        for y in (155,176,197,218):
            d.rectangle((x-10,y-7,x+9,y+7),fill='#b6b4a5',outline='#4c4a45')
            d.ellipse((x-2,y-2,x+1,y+1),fill='#656356')
    yield 'ep_bell',age(im,1.33)


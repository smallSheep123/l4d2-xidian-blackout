"""Distant teaching skyline at the same global coordinates as chapters 7-9."""
from .world import xy
from source import HIDE


def paints():
    """North windows, as seen from over 200 m away. Each lit room spans
    several bays; the darker ones retain reflected strips and upper vents.
    Use the same unlit shader as the watch face, only in this distant view.
    """
    from PIL import Image,ImageDraw
    from random import Random
    for k,n in enumerate((12,14,18,16,13)):
        r=Random(140701+k)
        im=Image.new('RGB',(1024,512),(20,23,26))
        d=ImageDraw.Draw(im)
        for i in range(5):
            y=6+i*101
            d.rectangle((0,y,1023,y+4),fill=(39,40,39))
            d.line((0,y+5,1023,y+5),fill=(8,11,15),width=3)
            for j in range(n):
                u=round((j+.14)*1024/n)
                U=round((j+.86)*1024/n)
                if not j%2:
                    occupied=r.random()<( .62 if i in (0,1,2) else .29 )
                    light=r.choice(((186,188,177),(158,179,193),(210,183,135),(169,177,170),(211,214,196)))
                lit=occupied and r.random()>.17
                rgb=light if lit else (15,22,30)
                d.rectangle((u-4,y+14,U+4,y+86),fill=(8,12,17))
                d.rectangle((u,y+18,U,y+82),fill=rgb)
                for sub in range(3):
                    a=u+sub*(U-u)//3
                    end=u+(sub+1)*(U-u)//3
                    depth=r.randrange(44,61) if r.random()<.2 else r.randrange(1,11)
                    d.rectangle((a,y+33,end,y+33+depth),tuple(int(.32*v) for v in rgb))
                    d.line((a,y+18,a,y+82),fill=(31,31,32),width=4)
                    if lit and r.random()<.43:
                        d.rectangle((a,y+68,end,y+82),fill=(44,48,48))
                d.line((u,y+33,U,y+33),fill=(29,34,36),width=4)
                d.rectangle((u-4,y+87,U+4,y+90),fill=(51,50,47))
                if j%4==1:
                    d.rectangle((U+4,y+7,U+9,y+98),fill=(30,32,34))
        yield 'rd_ice__study'+str(k),im

def install(s):
    if s.chapter!=14 or hasattr(s,'tower_view'):return
    from . import south_court
    south_court.install(s)
    old=s.group,s.tier
    s.group,s.tier='south_view',2
    x,y=[a-b for a,b in zip(xy(521,629.5),s.campus_origin)]
    def mass(l,b,z,r,t,h,material,faces=None,fit=False):
        assert s.sky_frame[0]<l<r<s.sky_frame[2] and s.sky_frame[1]<b<t<s.sky_frame[3]
        o=s.box(l,b,z,r,t,h,material,mode='fit' if fit else 'tile',sides=faces)
        o.full=o.visual_only=True
        o.scale_lip=False
        return o
    def piece(a,b,z,c,d,h,m,faces=None,fit=False):
        return mass(x+a,y+b,z,x+c,y+d,h,m,faces,fit)
    try:
        # Match teaching_center and dial_depth, including the asymmetric
        # glass machine room and taper (the spire is not on the central axis).
        for a,c,z,h in ((-126,126,165,1585),(-126,126,1810,2037),
                        (-109,110,2042,2257),(-80,78,2264,2418)):
            b=124+a-c
            piece(a,b,z,c,124,h,'ed_tower',{5:'wr_zinc'},True)
            for i in (a,c):piece(i-6,b-4,z,i+6,132,h,'iron')
            piece(a-12,b-12,h-1,c+12,136,h+7,'silver')
        piece(-126,-124,0,126,124,165,'stone')
        piece(-40,99,2418,-29,110,2648,'silver')
        piece(-148,-138,156,-126,134,1585,'iron')
        piece(-148,-138,1810,-126,134,2029,'iron')
        for z in (1585,1796):piece(-208,-201,z,296,306,z+14,'silver')
        piece(-195,-188,1599,280,293,1796,'ed_glass',fit=True)
        piece(-26,293,1599,170,305,1796,'iron')
        piece(-24,305,1601,168,311,1793,HIDE,{3:'rd_ice__dial'},True)
        for j in (-173,-119,-65,-11,43,97,151,205,259):
            piece(-200,j,1600,-195,j+6,1795,'wr_zinc')
        s.pools.extend([(x-225,y+178,1667,(95,113,125),502),
                        (x+45,y+389,1706,(120,133,129),508),
                        (x-172,y+223,2224,(106,117,126),536)])
        # Top silhouettes from the atlas. Only the north facades and
        # setbacks visible above the trees need relief from this distance.
        def block(u,v,U,V,z,skin,side=0,short=False):
            a,b=[i-j for i,j in zip(xy(u,v),s.campus_origin)]
            A,B=[i-j for i,j in zip(xy(U,V),s.campus_origin)]
            north='rd_ice__study'+str(side)
            mass(a,b,1,A,B,z-14,skin,{3:north,5:'roof'},True)
            if short:
                # Only the roofline of the background wings is above the trees.
                mass(a-6,b-6,z-14,A+6,B+6,z,'wc_sill',{5:'roof'})
                return
            mass(a-9,b-8,z-14,A+9,B+8,z,'wc_sill',{5:'roof'})
            for h in range(151,z-24,154):
                mass(a,B,h,A,B+12,h+11,'wr_zinc')
        for a,b,c,d,k in ((141.7,634.7,179.3,657.3,1),(182.8,636.5,213.2,657.5,4),
                          (216.7,636.7,250.3,659.3,0),(234.7,599.7,274.3,615.3,1),
                          (285.2,607.3,326.8,628.7,3),(337.7,600.7,383.3,616.3,2)):
            block(a,b,c,d,789,'ed_labs',k,True)
        block(350.52,636.73,384.27,659.27,789,'ed_labs',0)
        block(387.6,638.21,422.4,659.79,790,'ed_archive',1)
        block(425.73,637.73,461.77,660.27,789,'ed_labs',4)
        block(475.4,634.19,527.6,661.81,816,'ed_front',2)
        block(507.88,600.88,550,616.27,803,'ed_studio_upper',3)
        # A local Source fog volume preserves the denser visibility on
        # the street and other chapters. It never clips a survivor.
        mist=next(e for e in s.entities if e.get('targetname')=='mist')
        s.ent('env_fog_controller',4198,-2152,1015,targetname='xd_seventh_mist',
              fogstart=370,fogend=18200,farz=35500,fogmaxdensity=.81,fogenable=1,
              fogdir='1 0 0',fogcolor=mist['fogcolor'],fogcolor2=mist['fogcolor2'],
              fogblend=0,foglerptime=1,spawnflags=0)
        s.control('fog_volume',(3520,-2360,928,4350,-1915,1076),'xd_south_view',
                  'tools/toolstrigger',[],StartDisabled=0,FogName='xd_seventh_mist')
        s.boxes[-1].nav_skip=True
        s.tower_view=dict(tip=(x-34,y+105,2648),dial=(x+72,y+311,1697),
                          balcony=(*s.south_707['rail'][:2],998))
    finally:
        s.group,s.tier=old

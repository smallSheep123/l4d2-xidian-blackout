"""Photo-study of the alcove in Haitang 18 / 707.

All pieces live between facing bed end panels. The parcel under the toy
spans two separate zipped rollers. Coarse inset hulls leave the handles,
bags, cleaning equipment and luggage wheels out of the playable lane.
"""

def furnish(w,c,j,tube):
    from .dorm_photo import TOY,DOSE
    def part(x,y,z,X,Y,Z,m,side=None,solid=False):
        return w.piece((c+x,y,z,c+X,Y,Z),m,side,solid,True)
    # The entry side is open between the two bed ends. Only the far
    # wall opposite each door receives luggage or a chest of drawers.
    if j:
        part(60,1100,0,99,1154,29,'d7_oak',{0:'lv_drawers'},True)
        part(59,1099,29,99,1155,31,'wc_sill',solid=True)
        w.prop('books','_interiors/books02',c+79,1142,31,74)
        w.prop('mug','/cs_office/coffee_mug',c+67,1107,31,126)
        return
    assert (TOY,DOSE)==((-78,0,31),(-83,-20.4,27.04))
    # One smooth return behind the luggage, dark where the skirting has
    # been scuffed. No luminous back plate or photo baked onto the wall.
    part(-100,1099,6,-99,1155,106,'d7_lime')
    # Low stretched shadow below each roller. The wheels carry the cases.
    part(-93,1115,0,-64,1141,30,'tools/toolsnodraw',solid=True)
    def luggage(x,y,l,b,H,m):
        # Mitred corners and curved shoulder. UVs on the broad panels stay
        # aligned with the teeth of the zipper.
        q=[(-l,-b+1),(-l+1,-b),(l-1,-b),(l,-b+1),
           (l,b-1),(l-1,b),(-l+1,b),(-l,b-1)]
        def band(z,r=1):return [(c+x+a*r,y+d*r,z) for a,d in q]
        def belt(a,b,key):
            for k in range(8):
                dx=q[k][0]-q[k-1][0];dy=q[k][1]-q[k-1][1]
                w.sheet((a[k-1],a[k],b[k],b[k-1]),key,(dy,-dx,0))
        A=band(2,.91);B=band(3);C=band(H-1.15);D=band(H,.91)
        belt(A,B,'d7_tread')
        belt(B,C,m)
        belt(C,D,'d7_tread')
        w.sheet(A,'iron',(0,0,-1))
        w.sheet(D,'d7_tread',(0,0,1))
        for u in (-1,1):
            for v in (-1,1):
                a=c+x+u*(l-2)
                d=y+v*(b-1.84)
                tube((a-.77,d,1.1),(a+.77,d,1.1),1.2,6,'d7_tread')
        # Steel latch and dark carrying strap across the narrow front.
        part(x+l,y-1,18,x+l+1,y+1,21,'wc_metal')
        part(x+l+1,y-.75,11,x+l+2,y+.75,19,'d7_tread')
        part(x+l,y-1,10,x+l+1,y+1,12,'iron')
    luggage(-78,1121.8,14,6,29,'d7_zip')
    luggage(-78,1134.2,14,6,29,'d7_zip')
    luggage(-84,1107.6,11.8,6,26,'d7_warp')
    part(-93,1115,29,-63,1141,31,'paper',{5:'d7_wrapper'})
    # Red twine falls across the two cases, clear of the feet.
    def line(points,r,mat):
        for a,b in zip(points,points[1:]):
            tube((c+a[0],*a[1:]),(c+b[0],*b[1:]),r,3,mat)
    line([(-69,1115,30),(-62,1114,28),(-61.6,1118,24),
          (-61,1123,23),(-61.4,1129,24),(-62,1139,28),(-66,1141,30)],.33,'d7_twist')
    # Cardboard mailer, shallow parts box and a long-handled dustpan.
    part(-72,1100,0,-53,1104.6,20,'d7_card',
         {0:'d7_wrapper',1:'d7_spine',2:'d7_mailer',3:'d7_mailer'})
    part(-72,1105,0,-54,1108.2,9,'wc_sill',{3:'d7_sleeve'})
    # The narrow edge faces the aisle. A folded paper handle comes out of
    # two slots in the lid, as on a flat pack of stationery.
    line([(-67,1102,19.5),(-66,1102,21.4),(-64,1102.2,22.1),
          (-61,1102.1,22.1),(-59,1102,21.3),(-58,1102,19.5)],.42,'d7_card')
    part(-90,1143,0,-79,1153,1,'wc_metal')
    part(-90,1143,1,-88,1153,5.5,'d7_lime')
    for y in (1143,1152):part(-89,y,1,-80,y+1,4,'wc_metal')
    line([(-89,1148,4),(-94,1153,42)],.72,'silver')
    line([(-94,1153,42),(-94.7,1153,48)],1.15,'wc_sill')
    line([(-81,1149,4),(-89,1152,29)],.68,'wc_metal')
    part(-82,1144,1,-80,1152,5,'d7_tread')
    def strap(path,width,mat):
        # Flattened webbing. Use the bisector at each bend so even the
        # slack loop has a continuous front, back and two narrow edges.
        from math import hypot
        rows=[]
        for i,(x,y,z) in enumerate(path):
            _,u,v=path[max(0,i-1)]
            _,U,V=path[min(len(path)-1,i+1)]
            k=.5*width/hypot(U-u,V-v)
            rows.append([(c+x+a,y+b*(v-V)*k,z+b*(U-u)*k)
                         for a,b in ((-.21,-1),(.21,-1),(.21,1),(-.21,1))])
        for a,b in zip(rows,rows[1:]):
            for i in range(4):
                q=[a[i-1],a[i],b[i],b[i-1]]
                normal=tuple(q[0][j]-a[(i+1)%4][j]+q[1][j]-a[(i+2)%4][j] for j in range(3))
                w.sheet(q,mat,normal)

    def pocket(y,h):
        # Bellows and rolled corners stand proud of the dark nylon. The
        # broad face stays planar so the short zip reads even at a distance.
        outline=((-4.8,0),(4.8,0),(5.5,.75),(5.5,6.2),(4.6,7),(-4.6,7),
                 (-5.5,6.2),(-5.5,.75))
        def row(d):
            return [(c-49-.9*(z+1)/13+d,y+t,h+z+4) for t,z in outline]
        back,face=row(-.12),row(1.24)
        for i,(t,z) in enumerate(outline):
            a,b=outline[i-1]
            w.sheet((back[i-1],back[i],face[i],face[i-1]),'d7_tread',(0,z-b,a-t))
        w.sheet(face,'d7_pocket',(1,0,0))
        # Small metal slider and a doubled length of knotted pull cord.
        line([(-48.4,y-3,h+10),(-47.5,y-3,h+10),(-47.4,y-3.5,h+9.3)],.26,'silver')
        line([(-47.4,y-3.5,h+9.3),(-47.2,y-4,h+7.8),(-46.8,y-3.6,h+7.2),
              (-47.4,y-3.5,h+9.3)],.22,'wc_metal')

    def bag(y,sy,shade,depth,base):
        def ring(a,b,d,z):
            return [(c-58+u,y+v*sy,z) for u,v in
                    [(0,-b),(d*.57,-a),(d,-b+.9),(d,b-.9),(d*.62,a),(0,b)]]
        rows=[ring(6,5,depth*.7,base),ring(8,7,depth,base+3),
              ring(7.5,7,depth*.9,base+16),ring(6.3,5,depth*.5,base+19)]
        for row,(a,b) in enumerate(zip(rows,rows[1:])):
            for i in range(len(a)):
                x0,y0,_=a[i-1];x1,y1,_=a[i]
                front='d7_ruck' if sy<0 else 'd7_tote'
                key=front if row==1 and i==3 else shade
                w.sheet([a[i-1],a[i],b[i],b[i-1]],key,(sy*(y1-y0),sy*(x0-x1),0))
        w.sheet(rows[0],shade,(0,0,-1))
        if sy<0:w.sheet(rows[-1],shade,(0,0,1))
        else:
            # Recess the tote lining to make an open hem below its straps.
            a=rows[-1];inner=ring(5.6,4.5,depth*.37,base+17.4)
            for i in range(len(a)):
                w.sheet((a[i-1],a[i],inner[i],inner[i-1]),shade,(0,0,1))
            w.sheet(inner,'d7_tread',(0,0,1))
        # The molded hooks touch each board. Loose handles connect to the
        # upper corners of the cloth, and hang lower on the left backpack.
        part(-59,y-.8,base+28,-56,y+.8,base+30,'wc_metal')
        strap([(-56.25 if h==29 else -55.8,y+a,base+h) for a,h in
               ((-5,18),(-2,27),(-1,29),(1,29),(2.3,27),(5,18))],1.24,shade)
        if sy<0:
            pocket(y,base)
            strap([(-54,y-6,base+2),(-52,y-6,base-4),(-52,y-3,base-6.5),
                   (-53,y+.5,base-7),(-54,y+4,base-6),(-55,y+6,base-3),
                   (-56,y+6,base+3)],1.35,shade)
            strap([(-53,y-5,base+1),(-51,y-4,base-2),(-51,y-1,base-3),
                   (-51,y+3,base-2),(-53,y+5,base+1)],1.04,shade)
        else:
            strap([(-57,y+a,base+h) for a,h in
                   ((-4.6,18),(-2.9,26),(-1.2,29),(.5,29),(2.1,26),(4.4,18))],1.,shade)
    bag(1087.8,-1,'d7_tread',9,32)
    bag(1167.9,1,'d7_canvas',5,37)
    w.glow(c-39,1128,74,(24,27,29),77)
    w.r.stats['suitcases']=3
    w.r.stats['bags']=2


def cloth(fibre):
    from PIL import ImageDraw
    for name,pal in (('tread',(42,44,45)),('twist',(118,56,41)),
                     ('card',(123,101,78)),('canvas',(146,143,127)),
                     ('lime',(141,141,132))):
        yield 'd7_'+name,fibre(pal,128,1.32)
    for key,hue in [('zip',(51,51,53)),('warp',(48,53,57))]:
        im=fibre(hue,256,1.2)
        d=ImageDraw.Draw(im)
        for i in range(20,255,44 if key=='zip' else 56):
            d.line((i,0,i,256),fill=(27,28,30),width=7)
            d.line((i-4,0,i-4,256),fill=(69,71,72),width=3)
            d.line((i+4,0,i+4,256),fill=(57,58,61),width=2)
        for i in range(0,256,5):
            d.line((2,i,8,i),fill=(94,92,87),width=2)
            d.line((6,i+2,12,i+2),fill=(36,36,40),width=2)
        yield 'd7_'+key,im
    im=fibre((132,114,92),256,2)
    d=ImageDraw.Draw(im)
    for x in (30,166):
        d.rectangle((x,0,x+25,256),(120,93,62))
        d.line((x+2,0,x+2,256),(159,126,96),2)
    d.polygon([(66,31),(140,41),(132,156),(53,133)],fill=(166,157,135))
    for y in (60,68,79,81,99,113,120):
        d.line((70,y,127,y+6),(94,90,80),2)
    d.line((0,6,256,8),(80,66,53),3)
    yield 'd7_wrapper',im
    yield from _belongings()


def _belongings():
    """The worn faces use a private noise stream. Other fabric, the toy
    and the room finish keep the same seed and colour as before."""
    import numpy as np
    from PIL import Image,ImageDraw
    rng=np.random.default_rng(70731)

    def surface(size,hue):
        im=Image.new('RGB',size,hue)
        return im,ImageDraw.Draw(im)

    def wear(im,cloth=False):
        w,h=im.size
        def noise(a,b):
            return np.asarray(Image.fromarray(rng.standard_normal((b,a)).astype('f')).resize((w,h),3))
        y,x=np.mgrid[:h,:w]
        colour=np.asarray(im,dtype=float)
        # Deep hems, puckering on the bias and individual uneven fibres.
        u=x+2.4*np.sin(y*.042+x*.02)+noise(6,4)
        v=y+1.9*np.sin(x*.047+y*.018)
        edge=np.minimum.reduce([x,y,w-1-x,h-1-y])
        relief=3*noise(8,9)+3.4*noise(w,h)-15*np.exp(-edge/6.)
        if cloth:
            colour=colour[np.clip(v.astype(int),0,h-1),np.clip(u.astype(int),0,w-1)]
            relief+=3.3*np.sin(2.2*u)+3.1*np.sin(1.68*v)
            relief+=3.2*noise(w,6)+1.9*noise(5,h)
            for centre,lean,r in ((27,.21,8),(98,-.18,12),(174,.17,11),(238,-.08,7)):
                a=(u-centre-lean*(v-h/2)+5*np.sin(v*.019))/r
                relief+=26*a*np.exp(-a*a)
            relief-=10*np.exp(-((y-h+9)/6)**2)
        else:
            relief+=2*noise(w,3)+2*noise(4,h)
        return Image.fromarray(np.clip(colour+relief[:,:,None],0,255).astype('uint8'))

    def stitch(d,y,x,X,tone):
        for u in range(x,X-4,7):d.line((u,y,u+4,y),tone,width=2)

    # Charcoal backpack. A few runs of worn thread, a stitched yoke and
    # a patch of replacement webbing above the external pocket.
    im,d=surface((256,256),(42,44,45))
    for dx in (0,225):
        d.rectangle((dx,0,dx+30,255),(31,33,34))
        for x in (dx+6,dx+24):
            d.line((x,1,x,255),(19,21,22),4)
            for y in range(2,252,7):d.line((x+2,y,x+2,y+4),(84,85,79),2)
    d.arc((10,-162,246,64),10,170,(21,22,23),8)
    d.arc((10,-160,246,66),10,170,(79,81,80),2)
    d.rounded_rectangle((92,36,165,88),6,(20,23,24),outline=(89,88,81),width=3)
    d.polygon([(104,72),(121,50),(131,64),(142,55),(155,72)],(102,105,95))
    stitch(d,81,102,157,(87,88,78))
    yield 'd7_ruck',wear(im,True)
    im,d=surface((256,128),(47,49,50))
    d.rounded_rectangle((4,3,251,124),17,outline=(26,28,29),width=5)
    d.rounded_rectangle((9,5,246,119),15,outline=(76,78,76),width=2)
    d.rounded_rectangle((14,12,242,35),7,(21,23,25))
    for i in range(20,238,5):
        d.line((i,18,i+2,24),(119,120,112),3)
        d.line((i+2,25,i+4,29),(87,90,88),3)
    d.rectangle((44,14,64,30),(97,101,96),outline=(33,37,37),width=3)
    stitch(d,41,19,238,(93,94,86))
    stitch(d,110,21,234,(81,83,76))
    d.polygon([(189,77),(233,75),(233,96),(189,99)],(109,111,99))
    d.line((196,86,222,85),(52,55,53),4)
    yield 'd7_pocket',wear(im,True)

    # One-colour screen print, loosely drawn hills, a mast and two radio
    # waves. The same biased creases distort the old ink and the linen.
    im,d=surface((256,256),(146,143,127))
    for x in (7,248):
        d.line((x,0,x,255),(103,100,86),3)
        d.line((x+2,0,x+2,255),(180,175,152),2)
    d.line((0,24,255,24),(108,105,92),3)
    stitch(d,19,3,255,(185,179,158))
    stitch(d,236,3,255,(113,111,96))
    for u in (36,201):
        d.rectangle((u,0,u+21,36),(140,136,117),outline=(109,108,92),width=2)
        d.line((u,4,u+20,35,u,35,u+20,4),(174,169,149),2)
    mask=Image.new('L',(256,256))
    a=ImageDraw.Draw(mask)
    a.arc((37,42,217,222),209,333,225,5)
    a.arc((37,42,217,222),28,153,225,5)
    a.line([(30,142),(65,115),(84,134),(103,124),(148,163),(184,119),(225,144)],225,6,'curve')
    a.line([(38,161),(77,146),(90,157),(129,163),(160,148),(183,140),(214,161)],195,4,'curve')
    a.line([(112,177),(135,91),(158,177)],240,7,'curve')
    for dy in (120,143,163):
        t=round((dy-91)*.27)
        a.line((134-t,dy,136+t,dy),230,4)
    a.ellipse((128,83,142,97),246)
    for r in (18,31):
        for ang in (144,324):a.arc((135-r,90-r,135+r,90+r),ang,ang+72,239,5)
    a.line((63,178,196,178),253,6)
    a.line((95,191,165,191),168,3)
    ink=np.asarray(mask,dtype=float)*np.clip(rng.normal(.88,.24,(256,256)),0,1)
    im.paste((44,66,57),(0,0,256,256),Image.fromarray(ink.astype('uint8')))
    yield 'd7_tote',wear(im,True)

    # Exposed end of a flat corrugated box. No legible address or logo.
    im,d=surface((64,256),(126,103,79))
    for y in range(0,255,12):
        for x in (0,32):
            d.line([(x,y),(x+12,y+6),(x+22,y),(x+32,y+5)],(155,129,96),3)
    for y in (22,188):
        d.rectangle((0,y,63,y+15),(111,89,64))
        d.line((0,y+3,63,y+3),(146,122,96),2)
    d.rectangle((5,111,57,174),(176,170,144),outline=(93,78,58))
    for k in range(10,53,4):d.line((k,118,k,144),(58,57,53),int(rng.integers(1,4)))
    for y in (151,157,163):d.line((10,y,43,y),(99,94,82),2)
    yield 'd7_spine',wear(im)
    im,d=surface((256,256),(123,101,78))
    for y in (21,211):d.rectangle((0,y,255,y+20),(111,89,64))
    d.rectangle((10,7,248,249),outline=(92,74,57),width=3)
    d.line((128,0,128,255),(78,65,49),2)
    d.rounded_rectangle((89,13,167,29),7,(52,45,39))
    d.polygon([(37,95),(98,88),(109,171),(48,178)],(166,158,135))
    for y in (105,114,132,138,145,150):d.line((51,y,93,y-5),(110,99,84),3)
    yield 'd7_mailer',wear(im)
    im,d=surface((256,128),(153,152,144))
    d.rectangle((0,5,255,26),(138,138,131))
    d.line((0,26,255,26),(70,71,69),3)
    d.rounded_rectangle((104,30,152,48),8,(66,67,64))
    yield 'd7_sleeve',wear(im)


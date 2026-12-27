"""A small stitched yellow plush for room 707. Local Z is up, gaze toward -Y.

The mesh, fabric and card are authored here. No photographic texture, outside
models or other image files are used. A loft carries its own UV registration,
so moving the finished model does not move the pile or the stitches.
"""
from functools import lru_cache
from math import cos, sin, pi, sqrt, atan2

TAU=2*pi


def add(p,q):
    return tuple(a+b for a,b in zip(p,q))


def scale(p,d):
    return tuple(a*d for a in p)


def dot(p,q):
    return sum(a*b for a,b in zip(p,q))


def cross(p,q):
    return (p[1]*q[2]-p[2]*q[1],p[2]*q[0]-p[0]*q[2],p[0]*q[1]-p[1]*q[0])


def unit(p):
    return scale(p,1/max(1e-9,sqrt(dot(p,p))))


def soft(v,k):
    return (-1 if v<0 else 1)*abs(v)**k


def point(p):
    return tuple(round(x,4) for x in p)


@lru_cache(maxsize=1)
def _make():
    patches=[]
    lookup={}

    def patch(name,vertices,uv,flip=False):
        key='roo_'+name
        q=tuple(point(v) for v in vertices)
        for p,st in zip(q,uv):
            lookup[key,p]=st
        patches.append((q[::-1] if flip else q,key))

    def loft(name,rows,n,flip=False):
        # Sections run pole-to-pole. The front of a vertical section lies at
        # theta = 0. Reverse the usual CCW winding for Source brush faces.
        before=None
        for t,fn in rows:
            pts=[fn(TAU*(i/n-.5)) for i in range(n)] if callable(fn) else [fn]
            if before is not None:
                for i in range(n):
                    j=(i+1)%n
                    a,b=(i/n,last),(j/n,last)
                    c,d=(i/n,t),(j/n,t)
                    if len(before)==1:
                        patch(name,[before[0],pts[i],pts[j]],[(None,last),c,d],flip)
                    elif len(pts)==1:
                        patch(name,[before[i],pts[0],before[j]],[a,(None,t),b],flip)
                    else:
                        patch(name,[before[i],pts[i],pts[j],before[j]],[a,c,d,b],flip)
            last=t
            before=pts

    def pillows(name,n,sections,k=1):
        rows=[]
        h=sections[-1][2]-sections[0][2]
        for x,y,z,w,d in sections:
            # Reserve a short strip of the pattern for the flat underside.
            # Even coplanar rings need two independent texture directions.
            margin=.25 if name=='body' and (w or z) else 0
            t=1-(z-sections[0][2]+margin)/(h+margin)
            if not w:rows.append((t,(x,y,z)));continue
            def ring(a,x=x,y=y,z=z,w=w,d=d):
                return (x+w*soft(sin(a),k),y-d*soft(cos(a),k),z)
            rows.append((t,ring))
        loft(name,rows,n)

    # The underside sits flat. The front balloons out, then draws in under
    # the chin. The upper half is slightly off-centre from stuffing pressure.
    pillows('body',32,[
        (0,.25,0,0,0),(0,.25,0,4.45,3.95),(0,.26,.24,5.8,4.86),
        (0,.24,.86,6.86,5.44),(0,.19,1.9,7.57,5.98),
        (0,.12,3.55,8.07,6.56),(-.03,.08,4.42,8.15,6.77),
        (-.06,.06,5.62,8.15,6.86),(-.08,.06,6.67,8.04,6.83),
        (-.1,.07,7.52,7.91,6.72),(-.12,.11,9.66,7.45,6.32),
        (-.08,.11,11.55,6.9,5.8),(-.04,.05,13.12,6.43,5.28),
        (.06,-.01,14.51,5.86,4.75),(.1,-.05,15.73,4.95,4.16),
        (.18,-.17,16.56,3.83,3.61),(.2,-.25,17.1,2.23,2.04),
        (.2,-.26,17.37,0,0)],.93)
    pillows('head',32,[
        (0,-.84,13.72,0,0),(0,-.92,14.22,2.56,2.51),
        (.03,-.94,14.93,3.95,3.93),(.07,-.97,15.83,4.91,4.63),
        (.1,-.93,17.24,5.68,5.23),(.11,-.88,18.1,5.93,5.49),
        (.13,-.85,18.9,6.07,5.65),
        (.14,-.82,20.61,6.19,5.81),(.13,-.83,22.22,6.08,5.74),
        (.13,-.85,23.76,5.77,5.44),(.08,-.83,25.16,5.29,4.95),
        (.03,-.71,26.4,4.58,4.24),(-.06,-.6,27.35,3.56,3.31),
        (-.14,-.5,28.05,2.42,2.15),(-.18,-.46,28.33,1.57,1.48),
        (-.2,-.43,28.53,0,0)],.94)
    # A rounded projecting snout. The change in colour follows the actual
    # horizontal seam under the nose, with the underside caught in shade.
    pillows('muzzle',28,[
        (.46,-5.85,15.66,0,0),(.47,-5.91,15.88,1.91,1.55),
        (.46,-6.02,16.32,3.04,2.26),(.47,-6.11,16.65,3.63,2.65),
        (.47,-6.16,17.05,4.08,2.94),
        (.48,-6.21,17.79,4.72,3.33),(.5,-6.19,18.32,5,3.56),
        (.52,-6.16,18.82,5.11,3.76),(.53,-6.1,19.75,5.17,3.96),
        (.54,-6.02,20.8,4.93,3.83),(.52,-5.98,21.82,4.39,3.28),
        (.49,-5.88,22.61,3.64,2.58),(.47,-5.74,23.2,2.54,1.88),
        (.45,-5.63,23.54,1.75,1.35),(.42,-5.62,23.65,0,0)],.9)
    pillows('nose',16,[
        (.66,-9.95,19.85,0,0),(.64,-9.95,20.23,1.21,.89),
        (.62,-9.93,20.69,1.93,1.07),(.62,-9.77,21.4,2.49,1.43),
        (.61,-9.47,22.12,2.64,1.59),(.59,-9.21,22.73,2.36,1.5),
        (.58,-8.98,23.13,1.74,1.19),(.58,-8.79,23.42,0,0)],.92)

    # Tufted white eye appliques, slightly canted around the upper cheeks.
    # A central planar patch keeps the pupil and its catchlight continuous.
    for side in (-1,1):
        normal=unit((side*.395,-1,.37))
        u=unit((1,side*.395,0))
        v=cross(normal,u)
        centre=(.29+side*2.44,-5.40+side*.09,24.36-side*.09)
        rings=[]
        for r,depth in ((1.08,-.37),(1.04,.105),(.69,.455)):
            row=[]
            for j in range(12):
                a=j*TAU/12
                s,t=r*cos(a),r*sin(a)
                p=add(add(add(centre,scale(u,.94*s)),scale(v,t)),scale(normal,depth))
                row.append((p,(.5+s/2.2,.5-t/2.2)))
            if rings:
                for i in range(12):
                    j=(i+1)%12
                    p=[rings[-1][i],row[i],row[j],rings[-1][j]]
                    patch('eye',*zip(*p))
            rings.append(row)
        patch('eye',*zip(*rings[-1]),True)

    # Concave ears made as continuous padded loops. The tagged ear rises,
    # while the untethered ear rolls over itself toward the muzzle.
    for side in (-1,1):
        folded=side>0
        centre=(5.04,-1.89,27.94) if folded else (-4.54,-1.23,30.52)
        rows=[]
        rings=[(0,0,1.12),(.08,.49,1.01),(.17,.83,.68),(.26,.98,.21),
               (.32,1,-.41),(.40,.91,-.97),(.47,.75,-1.26),
               (.55,.62,-1.09),(.64,.55,-.55),(.74,.48,-.04),(1,0,.3)]
        for t,r,d in rings:
            def rim(a,d=d,r=r):
                u,w=soft(sin(a),.87)*r,-soft(cos(a),.86)*r
                if folded:
                    # Pull one corner down against the head. The upper
                    # roll projects over the recessed crease underneath.
                    x=2.74*u+.79*w+.39*w*w+.29*u*w
                    z=2.04*w-1.09*u+.17*u*u-.44*max(0,-w)*(1-u*u)
                    z-=.8*max(0,w)*max(0,-u+.14)
                    y=d-.36*w-.93*max(0,w)*(-d+.42)+.52*max(0,-u)*w
                else:
                    x=2.38*u-1.13*w+.14*u*w+.37*max(0,-w)
                    z=3.36*w+.65*u-.29*u*u-.65*max(0,-w)
                    y=d+.53*w+.23*u
                return add(centre,(x,y,z))
            rows.append((t,rim if r else rim(0)))
        loft('ear',rows,18)

    # Tapered radial sections perpendicular to a limb's local axis. Keep
    # the lower foot pads level rather than balancing on a pair of points.
    def limb(name,n,path,axis,flat=False):
        u=unit(cross((0,0,1),axis))
        v=unit(cross(axis,u))
        rows=[]
        for j,(x,y,z,w,d) in enumerate(path):
            t=j/(len(path)-1)
            def around(a,x=x,y=y,z=z,w=w,d=d):
                p=add((x,y,z),add(scale(u,w*sin(a)),scale(v,-d*cos(a))))
                return (*p[:2],max(0,p[2])) if flat else p
            rows.append((t,around if w else around(0)))
        loft(name,rows,n)
    for side in [-1,1]:
        left=side<0
        axis=unit((side,-.82 if left else -.48,-.34))
        path=[]
        for x,y,z,r,h in [(4.84,.12,13.16,0,0),(5.46,-.21,13,1.38,1.24),
             (6.65,-.69,12.84,1.97,1.79),(7.83,-1.25,12.64,2.09,1.96),
             (8.87,-1.98,12.27,2.18,1.98),(9.78,-2.78,11.83,2.19,1.86),
             (10.54,-3.49,11.52,1.96,1.57),(11.15,-4.11,11.39,1.51,1.16),
             (11.53,-4.53,11.35,1.09,1.03),(11.77,-4.82,11.37,0,0)]:
            path.append((side*(x-.75 if left else x),y if left else y*.63,z+(.46 if left else -.2),r,h))
        limb('arm',14,path,axis)
        axis=unit((side*.61,-1,-.41))
        path=[]
        for x,y,z,r,h in [(4.81,1.23,4.68,0,0),(5.79,.46,4.3,1.84,2.04),
             (6.32,-.48,3.88,2.51,2.57),(6.95,-1.69,3.48,2.81,2.8),
             (7.51,-2.97,2.94,2.98,2.99),(8.04,-4.27,2.54,3.06,2.85),
             (8.53,-5.39,2.2,3.1,2.56),(8.98,-6.44,1.98,2.79,2.19),
             (9.32,-7.27,1.84,2.06,1.55),(9.49,-7.8,1.84,1.33,1.07),
             (9.55,-8.07,1.86,0,0)]:
            path.append((side*x,y*(.91 if left else 1),z,r,h))
        limb('foot',18,path,axis,True)
    # Low, stuffed balancing tail on the unseen side.
    limb('tail',14,[(0,3.88,3.81,0,0),(-.06,4.46,3.37,1.93,1.94),
        (-.14,5.43,2.92,2.72,2.51),(-.37,6.64,2.45,2.53,2.36),
        (-.74,7.85,2.17,2.16,2.06),(-1.1,9.05,1.76,1.73,1.7),
        (-1.32,10.31,1.39,1.3,1.31),(-1.56,11.15,1.25,1,1.02),
        (-1.63,11.68,1.2,0,0)],unit((-.26,1,-.31)),True)

    def card(name,centre,u,v):
        corners=[(0,0),(1,0),(1,1),(0,1)]
        pts=[add(centre,add(scale(u,s-.5),scale(v,t-.5))) for s,t in corners]
        patch(name,pts,corners)
        if name=='tag':
            back=[add(p,scale(unit(cross(u,v)),.086)) for p in pts]
            patch(name,back,corners,True)
            for i in range(4):
                j=(i+1)%4
                patch('cord',[pts[i],back[i],back[j],pts[j]],
                      [(i/4,0),(i/4,1),(j/4,1),(j/4,0)])
        else:
            patch(name,pts,corners,True)
    # The first UV axis runs left to right; the second runs down the card.
    card('tag',(-5.86,-5.82,26.97),(4.99,-.55,1.26),(1.62,-1.27,-6.52))
    card('cord',(-6.35,-3.08,31.21),(.145,0,0),(-.63,-4.57,-2.82))
    card('hem',(8.72,.35,6.29),(2.59,.08,.26),(-.15,.19,-1.49))
    return tuple(patches),lookup


def faces(east=False):
    # Turn only the suitcase version to face the aisle. Reuse the same
    # cloth coordinates on the transported version at the rescue bus.
    for q,key in _make()[0]:
        yield (tuple((y,-x,z) for x,y,z in q) if east==-1 else tuple((-y,x,z) for x,y,z in q) if east else q),key


def project(q,key,n,dims,east=False):
    """Fit the continuous stitch coordinates to Source's two planar axes.

    Use actual piece vertices, including the triangle split on a rolled ear.
    A texel at the back seam wraps once. A polar vertex adopts the mean of
    the two adjoining longitudes, avoiding a line across the whole fabric.
    """
    key=key.removeprefix('xdu/')
    lookup=_make()[1]
    st=[lookup[key,point((-y,x,z) if east==-1 else (y,-x,z) if east else (x,y,z))] for x,y,z in q]
    if key in ('roo_tag','roo_hem') and (n[0] if east==-1 else -n[0] if east else n[1])>0:st=[(1-u,t) for u,t in st]
    us=[u for u,v in st if u is not None]
    wrap=key not in ('roo_eye','roo_tag','roo_hem','roo_cord') and max(us)-min(us)>.5
    def unwrap(u):
        return u+1 if wrap and u<.5 else u
    avg=sum(map(unwrap,us))/len(us)
    a=unit(add(q[1],scale(q[0],-1)))
    b=unit(cross(a,n))
    centre=tuple(sum(axis)/len(q) for axis in zip(*q))
    x=[dot(a,p)-dot(a,centre) for p in q]
    y=[dot(b,p)-dot(b,centre) for p in q]
    xx,xy,yy=sum(t*t for t in x),sum(t*r for t,r in zip(x,y)),sum(t*t for t in y)
    det=xx*yy-xy*xy
    result=[]
    for size,values in zip(dims,([unwrap(u) if u is not None else avg for u,v in st],[v for u,v in st])):
        dx=sum(u*t for u,t in zip(values,x))
        dy=sum(u*t for u,t in zip(values,y))
        axis=add(scale(a,size*(dx*yy-dy*xy)/det),scale(b,size*(dy*xx-dx*xy)/det))
        off=(size*sum(values)/len(values)-dot(axis,centre))%size
        result.append((*axis,off))
    return result


def _pile(key,size,seed):
    import numpy as np
    from PIL import Image
    rng=np.random.default_rng(seed)
    t,u=np.mgrid[:size,:size].astype('f')/size+.5/size
    s=u-.5
    def g(d,width):
        return np.exp(-np.square(d/width))
    def inside(d,width=.006):
        return np.clip(.5-d/width,0,1)
    def mix(a,b,f):
        a=np.asarray(a,dtype='f');b=np.asarray(b,dtype='f')
        return a+(b-a)*f[...,None]
    def stitch(d,v,freq,depth=1):
        # The folded edges compress the nap. Alternate the dark needle
        # puncture and slightly brighter loops along the crease.
        thread=np.cos(TAU*freq*v)
        return depth*(-.13*g(d,.009)-.14*g(d,.0025)
                      +.079*g(d-.009,.005)+(.135+.105*thread)*g(d-.002,.002))
    def grain(base):
        noise=rng.standard_normal((base,base)).astype('f')
        return np.asarray(Image.fromarray(noise).resize((size,size),Image.Resampling.BICUBIC))
    field=grain(38)
    nap=rng.standard_normal(u.shape).astype('f')
    nap=nap*.54+np.roll(nap,-1,0)*.29+np.roll(nap,1,0)*.27+np.roll(nap,1,1)*.18
    nap+=grain(110)*.27+field*.16
    colour=(247,207,100)
    light=1.+.044*nap+.017*grain(9)
    if key=='body':
        # The apron covers a much wider portion of the lower chest.
        w=(s+.003*np.sin(4*t))/(.199+.045*(t-.41))
        v=(t-.583)/.422
        d=(abs(w)**2.55+abs(v)**2.18)**.44-1+.004*field
        colour=mix((248,210,111),(244,234,204),inside(d,.035))
        light+=stitch(d*.226,np.arctan2(v,w)/TAU,152,.94)
        light+=stitch(s,t,48,.88)*inside(.804-t,.044)
        light+=stitch(.5-abs(s),t,56,.69)
        light-=.14*g(s,.122)*g(t-.155,.09)+.075*g(abs(s)-.208,.046)*g(t-.332,.16)
        light-=.092*g(abs(s)-.178,.046)*g(t-.825,.14)
        light-=.082*g(t-.999,.07)
    elif key=='head':
        colour=(251,217,122)
        light+=stitch(abs(s)-.287,t,45,.7)
        light-=.21*g(t-.666,.24)*g(s,.164)
        light-=.16*g(abs(s)-.07,.026)*g(t-.278,.079)
        light-=.12*g(abs(s)-.173,.057)*g(t-.088,.095)
        light+=.054*g(s,.099)*g(t-.142,.13)
    elif key=='muzzle':
        # The snout has a line of lockstitch just above the lower panel.
        d=t-.690+.80*s*s-.003*np.sin(18*s)-.0015*field
        colour=mix((255,232,155),(241,224,173),inside(-d,.017))
        light+=stitch(d,u,99,1.16)+stitch(s+.002,t,37,.88)*inside(d)
        light-=.156*g(t-.245,.185)*g(s,.087)+.058*g(t-.987,.17)
    elif key=='nose':
        colour=(83,52,37)
        light+=.115*nap-.16*t+.19*g(s+.07,.082)*g(t-.29,.2)
        light+=stitch(s,t,41,.68)+stitch(abs(s)-.26,t,39,.48)
    elif key=='eye':
        # Embroidered outer ring. The inner dark thread and catchlight are
        # slightly off-centre, as on the photographed appliques.
        d=np.hypot(s,t-.5)
        iris=np.hypot(s-.083,t-.48)
        angle=np.arctan2(t-.5,s)
        colour=mix((243,238,213),(174,148,109),inside(.413-d,.06))
        colour=mix(colour,(45,33,26),inside(iris-.296,.016))
        colour=mix(colour,(238,228,197),inside(np.hypot(s-.178,t-.381)-.073,.012))
        light+=.093*np.cos(99*angle+36*d)*g(d-.418,.041)+.07*g(d-.385,.003)
        light-=.19*g(d-.465,.041)+.125*g(iris-.294,.012)
    elif key=='ear':
        w=t+.020*np.cos(u*TAU)
        colour=mix((247,205,99),(181,108,47),inside(.675-w,.31))
        light+=.135*g(w-.463,.063)-.15*g(w-.722,.11)
        light-=.32*g(abs(s)-.29,.047)*inside(.532-t,.09)
        light-=.37*g(s,.032)*inside(.598-t,.12)
        light-=.18*g(w-.76,.066)*g(s,.22)
        light+=stitch(w-.345,u,73,.83)
    elif key=='arm':
        colour=mix((247,209,109),(255,224,134),inside(.83-t,.34))
        light+=stitch(abs(s)-.244,t,30,.74)
        light-=.14*g(t-.14,.18)+.064*g(abs(s)-.29,.051)*g(t-.85,.16)
        light+=.036*g(t-.68,.12)
    elif key=='foot':
        d=t-.74+.086*np.cos(TAU*s)
        colour=mix((246,199,82),(255,221,125),inside(-d,.10))
        light+=stitch(d,u,58,.89)+stitch(abs(s)-.258,t,36,.8)
        light-=.106*g(t-.24,.15)
    elif key=='tail':
        light+=stitch(s,t,44,.9)
    elif key=='cord':
        colour=(245,226,179)
        light+=.115*np.sin(TAU*9*t+3*u)
    return Image.fromarray((np.asarray(colour)*light[...,None]).clip(0,255).astype('uint8'))


def _card():
    # A miniature, locally printed 707 tag with our own colourful mascots.
    from PIL import Image,ImageDraw
    im=Image.new('RGB',(512,512),(252,208,56))
    d=ImageDraw.Draw(im)
    def circle(x,y,r,col):
        d.ellipse((x-r,y-.78*r,x+r,y+.78*r),fill=col)
    def line(points,tone,w):
        d.line(points,fill=tone,width=w,joint='curve')
    navy='#342b34'
    cream='#fff6d7'
    for x,y,r,col in [(21,226,93,'#f6ad35'),(481,306,96,'#ee8b56'),(349,456,104,'#f4b431')]:
        circle(x,y,r,col)
    for x in range(24,510,64):
        for y in range(16,500,80):
            if abs(x-250)<136 and y<192:continue
            line([(x,y+15),(x+9,y+6),(x+3,y),(x+17,y-7)],'#d59832',4)
    # Ears, crest and smile of the little green profile on the header.
    for x,y in [(339,69),(131,104)]:
        circle(x,y,43,'#d97138')
        for i in range(7):circle(x+10*i-29,y-6+(i%2)*8,3.7,navy)
    d.polygon([(139,128),(185,77),(266,72),(291,196),(223,208),(209,164),(158,168)],fill='#267976')
    circle(156,142,35,'#267976')
    circle(211,110,24,cream)
    circle(218,109,17,navy)
    d.arc((131,123,181,158),0,160,fill=cream,width=6)
    for x,y,c in [(23,418,'#408cc0'),(157,471,'#7868bc'),(443,452,'#ad67b2')]:
        for a in [-.6,-.1,.4]:
            d.polygon([(x-45+98*a,y-64),(x-20+98*a,y-94),(x-6+98*a,y-62)],fill=c)
        circle(x,y,100,c)
        circle(x+27,y-26,23,cream)
        circle(x+34,y-26,13,navy)
        d.arc((x+24,y-19,x+84,y+24),20,163,fill=navy,width=5)
    # Rounded lettering is hand drawn to avoid machine-specific fonts.
    for colour,w in [('#ad5728',62),(navy,54),(cream,26)]:
        off=8 if colour=='#ad5728' else 0
        for x in (58,335):
            pts=[(x,230+off),(x+110,230+off),(x+42,346+off)]
            line(pts,colour,w)
            for u,v in pts:circle(u,v,w*.5,colour)
        d.rounded_rectangle((254-48-w/2,226+off-w/2,254+48+w/2,348+off+w/2),
                            46+w*.5,outline=colour,width=w)
    d.rectangle((0,0,511,511),outline='#da9635',width=5)
    circle(251,28,18,'#b97e31');circle(251,28,13,'#fbda87');circle(251,28,8,'#714b36')
    return im


def paints():
    from PIL import ImageDraw
    for i,(key,size) in enumerate([('body',512),('head',512),('muzzle',512),
        ('arm',256),('foot',256),('tail',256),('ear',256),('nose',256),
        ('eye',256),('cord',64)]):
        yield 'roo_'+key,_pile(key,size,3257+i)
    yield 'roo_tag',_card()
    im=_pile('cord',128,9)
    d=ImageDraw.Draw(im)
    d.rectangle((8,7,120,121),outline='#a8b4b3',width=2)
    for j in range(3):
        x=24+31*j
        d.rectangle((x,26,x+20,52),outline='#648994',width=3)
        d.line((x+4,47,x+17,32),fill='#648994',width=2)
    for j,w in enumerate([87,62,84,55]):
        d.line((24,67+10*j,24+w,67+10*j),fill='#718d97',width=3)
    yield 'roo_hem',im

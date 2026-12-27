"""Deterministic paper, offset printing and edge wear for game route sheets.

The emulsion is computed in texture space, independently of the permanent
world coordinates of the routes. Thus folds never skew a player's position.
"""
import numpy as np
from PIL import Image, ImageOps


def ink(region):
    # Old two-ink xerox. Pale streets, thin roof linework and dense off-black
    # type survive the darkened paper. Keep the base shared with the GIS view.
    luma=region.convert('L')
    return ImageOps.colorize(luma.point(lambda v:max(0,min(255,255-(v-18)*1.03))),
                            '#171916','#b5b1a0',blackpoint=18,whitepoint=249)


def weather(plate,number,outdoor):
    rng=np.random.default_rng(915703+number+(408 if outdoor else 0))
    n=1024
    lum=np.asarray(plate,dtype='f')
    y,x=np.mgrid[:n,:n].astype('f')
    def noise(w,h=None):
        field=rng.standard_normal((h or w,w),dtype=np.float32)
        return np.asarray(Image.fromarray(field).resize((n,n),Image.Resampling.BICUBIC))
    def bump(q,w):
        return np.exp(-np.square(q/w))
    coarse=noise(11)
    pulp=noise(166,256)
    fleck=noise(n)
    broad=noise(6)
    wool=noise(43)
    d=np.minimum.reduce([x,y,n-1-x,n-1-y])
    # Actual torn silhouette. A pinched fold can lose a tiny triangular
    # sliver without cutting through the map key, title or the map rectangle.
    edge=d-11-2.9*coarse-1.8*wool-1.03*pulp-.96*fleck
    for a,b,r in [(0,0,46),(n,0,43),(0,n,47),(n,n,49)]:
        edge=np.minimum(edge,np.abs(x-a)+np.abs(y-b)-r-coarse*4-pulp*2)
    for u in range(13 if outdoor else 8):
        a=rng.integers(55,960)
        base,rim=[(x,y),(y,n-1-x),(x,n-1-y),(y,x)][u%4]
        edge=np.minimum(edge,rim+np.abs(base-a)*rng.uniform(.27,2.8)+pulp*1.8-rng.uniform(14,29))
    for a,k in ((x,1),(y,0)):
        for p in ((342,685) if k else (508,)):
            t=a-p-.79*wool-.28*pulp
            edge=np.minimum(edge,d+np.abs(t)*7+fleck*1.1-rng.uniform(31,57))
    shade=1+.037*broad+.029*coarse+.018*wool+.022*pulp+.024*fleck
    scuff=np.maximum(fleck+.45*pulp-2.07,0)
    shade-=scuff*.21
    stain=np.clip(.45+.25*coarse+.11*pulp+.09*fleck,0,1)*np.exp(-np.maximum(edge,0)/37)
    stain+=bump(edge-3,3)*.18
    # Uneven capillary run down the left, quarter seal and a blurred cup mark.
    cx,cy=(120,648) if outdoor else (rng.integers(780,985),rng.integers(538,866))
    rr=np.hypot(x-cx,(y-cy)*1.13)+coarse*2+.67*pulp
    stain+=np.maximum(0,.25+.13*coarse+.126*wool+.076*fleck)*(bump(rr-110,3.9)+.34*bump(rr-104,10)+.21*bump(rr,89))
    streak=x-48-wool*3-coarse*16
    stain+=np.maximum(.13*pulp+.24*coarse+.31*wool,0)*bump(streak,52)*.71
    fade=np.zeros_like(d)
    for i in range(2):
        a,b=(x,y) if i==0 else (y,x)
        for j,p in enumerate((342,685) if i==0 else (508,)):
            # A fine white broken ridge and a soft shadow on the opposite leaf.
            t=(a-p-.46*coarse-.24*pulp-.07*fleck)*(-1 if j else 1)
            shade+=.078*bump(t-12,9)-.102*bump(t+7,8)-.12*bump(t+2,1.9)
            fade+=np.clip(.46+.23*fleck+.14*coarse,0,1)*bump(t,1.4)
            fade+=np.clip(wool-.46,0,.9)*bump(t-2,4)*.15
            stain+=.063*bump(t,9.3)
    # Old adhesive traps soil at two edges of the outdoor copy.
    if outdoor:
        shade-=.035*noise(77,7)
        for a,b,q in ((56,47,1),(961,970,-1)):
            z=np.abs((x-a)+(y-b)*.48)
            t=np.abs((y-b)-(x-a)*.48)+fleck
            tape=(z<115+fleck*2)&(t<24)
            stain+=.4*tape
            shade-=.19*((z<116)&(t>23)&(t<26))
    shade+=.27*bump(edge,1.9)
    dry=np.clip(stain,0,.97)[:,:,None]
    faded=np.clip(fade,0,1)[:,:,None]
    lum=lum*(1-faded)+np.array((205,195,171),dtype='f')*faded
    lum*=1-dry*np.array((.48,.61,.73),dtype='f')
    lum*=shade[:,:,None]*(1.03 if outdoor else .827)
    out=Image.fromarray(np.uint8(np.clip(lum,0,226)))
    out.putalpha(Image.fromarray(np.uint8(np.clip((edge+.4)*240,0,255))))
    return out


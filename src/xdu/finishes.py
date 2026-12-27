"""Local, repeating physical finishes shared by the atlas, BSP and WebGL.
One image covers 256 Hammer units. Grout, edge wear and stone chips share
the world's texture origin. Do not redraw a tiny tile for each floor slab.
"""
from functools import lru_cache
from collections import Counter
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates, gaussian_filter

def _paving(seed,base,n,stone=0,edge=1,trim=False):
    size=1024
    rng=np.random.default_rng(seed)
    y,x=np.mgrid[0:size,0:size].astype('f')
    def cloud(k,amount=1.0):
        v=rng.normal(size=(k,k)).astype('f')
        return map_coordinates(v,(y*(k/size),x*(k/size)),order=1,mode='grid-wrap')*amount
    # Uneven cleaning, chips in the grout and diffuse mottling in the glaze.
    mist=cloud(5,5.4)+cloud(13,3.7)+cloud(37,2.9)+cloud(92,2.)
    grain=rng.normal(size=x.shape).astype('f')
    D=size/n
    X=(x+.35+cloud(97,.27))/D;Y=(y+.15+cloud(102,.24))/D
    A=X%1;B=Y%1
    i=(X.astype('i')%n);j=(Y.astype('i')%n)
    jolt=rng.normal(size=(n,n,3)).astype('f')
    tile_tint=jolt[:,:,0][i,j]*3.8
    face=mist+grain*4.2+tile_tint
    # A sparse flecked finish, no baked cast shadows or glossy white grid.
    if stone:
        for k,amount,threshold in ((270,12,.97),(408,20,1.15),(670,29,.91)):
            v=cloud(k)
            fleck=np.clip((np.abs(v)-threshold)*5,0,1)*np.sign(v)
            face+=amount*stone*fleck
    dx=np.minimum(A,1-A)*D;dy=np.minimum(B,1-B)*D
    nearest=np.minimum(dx,dy)
    stains=np.maximum(-cloud(8,1.4)-.75,0)*np.maximum(.3,1-nearest/18)
    face-=stains*8
    face-=np.exp(-nearest/4.)*9
    side=np.where(dx<dy,A<.5,B<.5)
    depth=nearest-np.clip(cloud(232,.45),-.5,.75)
    face+=np.where(side,14,-7)*np.exp(-(depth-1.72)**2/1.08)
    face-=np.clip((1.58-depth),0,1)*edge*(42+cloud(173,7.5))
    # Small rubber heel arcs and trolley scrapes, continuous at the tile seam.
    smudge=np.zeros_like(x)
    for _ in range(57):
        u,v=rng.uniform(0,size,2);a=rng.uniform(0,6.28)
        R=rng.uniform(6,48)
        ids=np.arange(-64,65)
        b,c=np.meshgrid(ids,ids)
        l=b*np.cos(a)+c*np.sin(a);w=b*np.sin(a)-c*np.cos(a)
        r=np.exp(-((w+.004*l*l)/rng.uniform(1.2,2.6))**2-(l/R)**2*2)
        smudge[(int(v)+c)%size,(int(u)+b)%size]+=r*rng.uniform(10,34)
    face-=smudge*np.clip(.77+grain*.46,0,1)
    rgb=np.array(base,'f')+face[:,:,None]+jolt[i,j]*1.2
    if trim:
        joint=(np.minimum(dx,dy)<2.)&(np.minimum(dx,dy)>.4)
        rgb[joint]*=(.95,1.,.97)
    return Image.fromarray(np.clip(rgb,18,222).astype('uint8'))

def _laminate():
    r=np.random.default_rng(5508)
    v=r.normal(size=(256,256))
    a=gaussian_filter(v,(1.15,18.),mode='wrap')
    b=gaussian_filter(v,(12.,9.),mode='wrap')
    raw=v*3+a*35+b*124
    return Image.fromarray(np.clip(np.array([124,135,125])+raw[:,:,None],50,180).astype('uint8'))

@lru_cache(None)
def _paints():
    return (('in_dorm',_paving(2005,(140,137,125),9,.26,.84)),
            ('in_lecture',_paving(2021,(126,128,125),8,1.,.55,True)),
            ('in_stacks',_paving(2047,(129,119,105),7,.64,.72)),
            ('in_clinic',_paving(2043,(145,156,148),10,.1,.85)),
            ('in_laminate',_laminate()))

def paints():yield from _paints()

def install(s):
    from roomlife import stall_bank
    for o in s.boxes:
        if o.group not in ('hc','zcant','dxc'):continue
        for side,m in enumerate(o.mats):
            if m.startswith('xdu/stall_'):
                o.mats[side]='xdu/stall_'+stall_bank(o.group,o.b[2],side,m[10:])
    select={**dict.fromkeys(('zy','ht','dx'),'in_dorm'),
            **dict.fromkeys(('a','b','c','d','e','f','g','admin','xy1','xy2'),'in_lecture'),
            'lib':'in_stacks','hospital':'in_clinic'}
    cnt=Counter()
    for o in s.boxes:
        if o.group not in select or o.owner or o.mats[5]!='xdu/floor':continue
        l,b,z,r,t,h=o.b
        if h<3 or h-z>45 or min(r-l,t-b)<44:continue
        # Avoid a single large, stretched square on thin entrance slabs.
        if o.mode!='tile':continue
        o.mats=list(o.mats)
        o.mats[5]='xdu/'+select[o.group]
        cnt[o.group]+=1
    s.finish_count=dict(cnt)
    return cnt


"""Bake a night exterior with storey-local lighting, soft shadows and contact.

Each sector is independent. A wall on 7F must neither block a strip light on
2F nor receive the street light under the entrance. Tight indoor lights are
traced against the opaque mid-section of their own floor. The larger moon
shadow uses a directional scan of a height field including tree crowns.
"""
from math import floor,ceil,sin,cos,radians,sqrt
import numpy as np
from numba import njit
from source import decoration,normal,SKY,HIDE
from .uv import dot

@njit(cache=True)
def cast_lights(light,block,pitch,lamps):
    slots,H,W=block.shape
    for row in lamps:
        x,y,z,r,g,b,rad=row
        u=int(round(x));v=int(round(y))
        if not (0<=v<H and 0<=u<W):continue
        k=min(slots-1,max(0,1+int(floor((z+2)/pitch[v,u]))))
        # Soft bounce left in shadow. A fixture may intersect a beam.
        for j in range(max(0,int(y-rad)),min(H,int(y+rad)+2)):
            for i in range(max(0,int(x-rad)),min(W,int(x+rad)+2)):
                dx=i-x;dy=j-y
                ds=dx*dx+dy*dy
                if ds>rad*rad:continue
                t=1.-ds/(rad*rad)
                power=(.69+.31*t)*t*t
                steps=max(1,int(max(abs(dx),abs(dy))))
                occl=0
                for step in range(2,steps):
                    q=int(round(y+step*dy/steps))
                    p=int(round(x+step*dx/steps))
                    if 0<=p<W and 0<=q<H and block[k,q,p]:
                        power*=.24 if occl==0 else .65
                        occl+=1
                        if occl==4:break
                light[k,j,i,0]+=r*power
                light[k,j,i,1]+=g*power
                light[k,j,i,2]+=b*power

@njit(cache=True)
def moon(top):
    H,W=top.shape
    shadow=top.copy()
    # Low southern light. Sweep 13 HU downward for each sample in XY.
    for j in range(1,H):
        for i in range(1,W):
            shadow[j,i]=max(top[j,i],shadow[j-1,i-1]-13.)
    return shadow

@njit(cache=True)
def expose(rows,light,contact,pitch,shadow,ox,oy,sky,total):
    result=np.empty((total,4),dtype=np.uint8)
    H,W=shadow.shape
    cursor=0
    for row in rows:
        w=int(row[0]);h=int(row[1])
        nx,ny,nz=row[2:5]
        diffuse=max(0.,-.60*nx-.60*ny+.54*nz)
        moon=diffuse*sky
        side=.884+.105*nz-.048*nx-.055*ny
        inside=row[23]
        # Four bytes immediately before lightofs hold this face's average.
        first=cursor
        cursor+=1
        rs=0.;gs=0.;bs=0.
        for v in range(h):
            for u in range(w):
                a=row[5]+row[8]*u+row[11]*v
                b=row[6]+row[9]*u+row[12]*v
                c=row[7]+row[10]*u+row[13]*v
                x=(min(row[18],max(row[15],a))+nx*10)/16-ox
                y=(min(row[19],max(row[16],b))+ny*10)/16-oy
                z=min(row[20],max(row[17],c))+nz*9
                x=max(0.,min(x,W-1.01));y=max(0.,min(y,H-1.01))
                i=int(x);j=int(y);fx=x-i;fy=y-j
                height=pitch[int(round(y)),int(round(x))]
                k=min(contact.shape[0]-1,max(0,1+int(floor((z+2)/height))))
                dz=z-(k-1)*height
                if k==0:dz=z+175
                attenuation=max(.24,1.-abs(dz*195./height-100.)/224.)
                if inside==1:attenuation*=1.11
                skyview=0.;ao=0.;rl=0.;gl=0.;bl=0.
                for dj in range(2):
                    for di in range(2):
                        factor=(fy if dj else 1.-fy)*(fx if di else 1.-fx)
                        skyview+=min(1.,max(0.,(z+22.-shadow[j+dj,i+di])/32.))*factor
                        ao+=contact[k,j+dj,i+di]*factor
                        rl+=light[k,j+dj,i+di,0]*factor
                        gl+=light[k,j+dj,i+di,1]*factor
                        bl+=light[k,j+dj,i+di,2]*factor
                scale=side
                if nz>.48:
                    scale*=1.-min(.71,ao/182.)*max(0.,1.-abs(dz-8.)/56.)
                if abs(nz)<.17 and inside:
                    scale*=.68+.32*min(1.,max(0.,min(dz-2.,height-13.-dz)/46.))
                br=moon*skyview
                if inside==2:scale=max(.91,scale)
                if inside==4:
                    angle=.81+.38*max(0.,-.51*nx-.72*ny+.47*nz)+nz*.15
                    angle*=.72+.28*min(1.,max(0.,z/12.))
                    r=86.*angle;g=84.*angle;b=78.*angle
                elif inside==3:
                    r=42.;g=49.;b=54.
                else:
                    r=scale*(row[21]+19.*br+rl*attenuation)
                    g=scale*(row[22]+30.*br+gl*attenuation)
                    b=scale*(row[24]+41.*br+bl*attenuation)
                # Allow a little headroom in amber highlights.
                r=min(208.,r);g=min(211.,g);b=min(219.,b)
                rs+=r;gs+=g;bs+=b
                result[cursor,0]=r;result[cursor,1]=g;result[cursor,2]=b;result[cursor,3]=255
                cursor+=1
        result[first,0]=rs/(w*h)
        result[first,1]=gs/(w*h)
        result[first,2]=bs/(w*h)
        result[first,3]=255
    return result

CHAIRS={'chair':(11,12),'folding':(16,40),'bed':(24,42),'workdesk':(17,39),
    'car':(90,36),'van':(133,46),'hatchback':(65,29),'luggage':(12,10),
    'cart':(18,26),'pot':(10,10),'bench':(15,47),'tree':(19,19),'pine':(15,15),
    'cherry':(22,22),'opencase':(18,12),'filebox':(9,10),'cooler':(9,9),
    'cabinet':(18,32),'lamp':(12,12),'bin':(15,15),'bush':(30,30),
    'understory':(19,19),'hydrant':(12,12),'skipbin':(26,36),'stands':(72,96)}
INDOOR=set('iron silver inside floor books bunk lab menu blackboard notice locker pc counter plaster ceiling tile carpet birch wood rack'.split())

class Bake:
    def __init__(self,s):
        self.rows=[]
        x,y,z,X,Y,Z=s.boxes[0].b
        self.ox=ox=floor(x/16)-6; self.oy=oy=floor(y/16)-6
        W=ceil(X/16)-ox+8;H=ceil(Y/16)-oy+8
        self.sky=.89+.095*sin(getattr(s,'chapter',0)*.48)
        levels=8
        self.pitch=pitch=np.full((H,W),208,dtype=np.uint8)
        self.contact=contact=np.zeros((levels,H,W),dtype=np.uint8)
        block=np.zeros_like(contact)
        top=np.zeros((H,W),dtype=np.float32)
        def rect(a,b,c,d,e=0):
            return (slice(max(0,round((b-e)/16)-oy),max(0,round((d+e)/16)-oy+1)),
                    slice(max(0,round((a-e)/16)-ox),max(0,round((c+e)/16)-ox+1)))
        for l,b,r,t,low in getattr(s,'depressions',()):
            top[rect(l,b,r,t)]=low
        for f in s.upper:
            if (f['z']+2)%156:continue
            a,b,c,d=f['bounds']
            pitch[rect(a,b-(234 if f.get('gallery') else 0),c,d,64)]=156
        for o in s.boxes:
            if getattr(o,'base',False) or SKY in o.mats or o.owner or decoration(o):continue
            x,y,z,X,Y,Z=o.b
            if Z<4 and z>-120:continue
            if getattr(o,'no_shadow',False):continue
            sx=min(W-1,max(0,round((x+X)/32)-ox))
            sy=min(H-1,max(0,round((y+Y)/32)-oy))
            dz=int(pitch[sy,sx])
            k=max(0,1+int((z+4)//dz))
            # Transparent barriers have a narrow footprint and cannot throw
            # long, opaque wall shadows. Test diagonal footprints in place.
            fence=o.group in ('garden_edge','fence_line','berm','grove')
            quad=getattr(o,'quad',None)
            at=rect(x,y,X,Y)
            mask=True
            if quad:
                v,u=np.ogrid[at]
                u=(u+ox)*16;v=(v+oy)*16
                for (a,b),(c,d) in zip(quad,quad[1:]+quad[:1]):
                    mask=mask&((u-a)*(d-b)-(v-b)*(c-a)<=7*(abs(d-b)+abs(c-a)))
            if not fence:np.maximum(top[at],Z,out=top[at],where=mask)
            if Z-z<22:continue
            if not fence:
                for k2 in range(k,min(levels,2+int(Z//dz))):
                    base=-175 if not k2 else dz*(k2-1)
                    if z<base+104 and Z>base+74:
                        q=block[k2][at]
                        np.maximum(q,1,out=q,where=mask)
            if k>=levels or abs(z-(-175 if not k else dz*(k-1)))>22:continue
            if quad or fence:
                arr=contact[k][at]
                np.maximum(arr,51,out=arr,where=mask)
            else:
                for pad,weight in ((34,18),(14,48),(0,87)):
                    arr=contact[k][rect(x,y,X,Y,pad)]
                    np.maximum(arr,weight,out=arr)
        for item in s.props:
            kind=item['kind']
            if kind not in CHAIRS:continue
            x,y,z=item['origin']
            u=round(x/16)-ox;v=round(y/16)-oy
            if not(0<=u<W and 0<=v<H):continue
            dz=int(pitch[v,u])
            k=max(0,min(levels-1,round(z/dz)+1))
            if abs(z-(-175 if not k else dz*(k-1)))>64:continue
            a,b=CHAIRS[kind]
            sn=abs(sin(radians(item['yaw'])))
            cs=abs(cos(radians(item['yaw'])))
            a,b=a*cs+b*sn,a*sn+b*cs
            for pad,weight in ((23,24),(10,66),(0,122)):
                q=contact[k][rect(x-a,y-b,x+a,y+b,pad)]
                np.maximum(q,weight,out=q)
            if kind in ('cherry','pine','tree'):
                # A broken rim and direction-dependent light under the canopy.
                R=7+int((x*5+y*13)%6)
                at=rect(x,y,x,y,16*R)
                v0,u0=np.ogrid[at]
                ds=(v0-v)**2+(u0-u)**2
                cut=((v0+3*u0)**2+u0*11+v0)%17
                mask=(ds<.48*R*R)|((ds<R*R)&(cut<10))
                np.maximum(top[at],z+200+cut*6-ds*.48,out=top[at],where=mask)
        self.shadow=moon(top)
        self.light=light=np.zeros((levels,H,W,3),dtype=np.float32)
        lamps=np.asarray([(x/16-ox,y/16-oy,z,*c,r/16) for x,y,z,c,r in s.pools],dtype='float32').reshape(-1,7)
        cast_lights(light,block,pitch,lamps)
        self.total=0
    def luxels(self,d,verts,uv,mn,sz,m,local,axial=None):
        n=normal(d) if isinstance(d,int) else d
        dist=dot(n,verts[0])
        o=[dist*v for v in n]
        basis=[]
        for a,lo in zip(uv,mn):
            inv=1./dot(a,a)
            vec=[a[j]*inv for j in range(3)]
            for i in range(3):o[i]+=(lo-a[3])*vec[i]
            basis.extend(vec)
        if axial is not None:
            # Solve the omitted coordinate from the true oblique plane.
            # The two stored lightmap axes are already axis-aligned.
            rest=[i for i in range(3) if i!=axial]
            assert abs(n[axial])>.57
            for k in rest:o[k]-=dist*n[k]
            o[axial]=(dist-sum(n[j]*o[j] for j in rest))/n[axial]
            for offset in (0,3):
                basis[offset+axial]=-sum(n[j]*basis[offset+j] for j in rest)/n[axial]
        key=m[4:].split('__',1)[0] if m.startswith('xdu/') else m
        inside=int(key in INDOOR or key.startswith(('ei_','in_','uc_','wc_lime','wc_flat','wc_blind','wc_plinth')))
        r,g,b=(21,25,29) if inside else (13,20,28)
        if key.startswith(('scare_story','scare_echo','scare_hush','scare_cp_whisper')):
            r,g,b=(29,32,35)
        if key.startswith(('name_','side_','room_','supply','gate','entrance','level','uc_way')):
            r,g,b=48,54,57
            inside=2
        if key.startswith('innerpane'):
            r,g,b=(83,101,118) if m.endswith('cold') else (117,95,77)
            inside=2
        if local:inside=4 if key.startswith('roo_') else 3
        w,h=sz[0]+1,sz[1]+1
        assert 0<w<=33 and 0<h<=33,(w,h,m)
        coords=tuple(zip(*verts))
        self.rows.append((w,h,*n,*o,*basis,0,*map(min,coords),*map(max,coords),r,g,inside,b))
        k=w*h+1
        self.total+=k
        return bytes(4*k)
    def finish(self):
        table=np.asarray(self.rows,dtype=np.float64)
        assert table.shape[1]==25
        return bytearray(expose(table,self.light,self.contact,self.pitch,self.shadow,
                               self.ox,self.oy,self.sky,self.total))


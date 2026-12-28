"""Narrow preview compiler for this level's axis-aligned brushes (L4D2 BSP v21).

The spatial tree indexes detail surfaces and convex collision brushes. It doesn't
perform portal flow, CSG or radiosity. Use the supplied Hammer build for those.
"""
from collections import defaultdict
import math,struct
from struct import pack
from source import shade_lip,decoration,face,axes,normal,vec,pair,SKY,HIDE,Brush
import phy
import numpy as np

from source import engine_property,sheet_axis,step_mode,riser_side

def worldtext(s,model_ids,bounds):
    data=[]
    for i,entity in enumerate([s.world]+s.entities):
        data.append('{')
        if not i:
            data.extend((pair("world_mins",vec(bounds[:3])),pair("world_maxs",vec(bounds[3:]))))
        if id(entity) in model_ids:data.append(pair('model','*'+str(model_ids[id(entity)])))
        for k,v in entity.items():
            if engine_property(k):data.append(pair(k,v))
        data.append(pair('hammerid',i+1))
        for k,v in entity.get('_io',[]):data.append(pair(k,v))
        data.append('}')
    return ('\n'.join(data)+'\n\0').encode('utf8')

def bounds_of(boxes):
    cols=list(zip(*boxes))
    return tuple(math.floor(min(c)) for c in cols[:3])+tuple(math.ceil(max(c)) for c in cols[3:])

class Bake:
    """Directional light, contact shading and a uniform diffuse sky component."""
    LEVELS=7
    def __init__(self,s):
        # Height raster sampled every 16 HU. A diagonal sweep projects afternoon shadows.
        # Short ground shadows for tables, cabinet bases and wall returns.
        # Use the cover volumes for stock props as their MDLs live outside the mod.
        # Keep independent 208-HU galleries (pool, dining halls) on their
        # original light slices. Rasterise the 156-HU blocks only once.
        self.pitch=np.full((2048,2048),208,dtype=np.uint8)
        for floor in s.upper:
            if (floor['z']+2)%156:continue
            l,b,r,t=floor['bounds']
            if floor.get('gallery'):b-=234
            self.pitch[(b-64)//16+1024:(t+64)//16+1025,
                       (l-64)//16+1024:(r+64)//16+1025]=156
        self.contact=np.zeros((self.LEVELS,2048,2048),dtype=np.uint8)
        self.top=np.zeros((2048,2048),dtype=np.float32)
        for o in s.boxes:
            if SKY in o.mats:continue
            x,y,z,X,Y,Z=o.b
            if 0<=z<self.LEVELS*208 and Z-z>=27 and X-x<2900 and Y-y<2400 and not decoration(o):
                pitch=int(self.pitch[(y+Y)//32+1024,(x+X)//32+1024])
                storey=(z+2)//pitch
                if storey<self.LEVELS and abs(z-storey*pitch)<12:
                    for pad,weight in [(35,20),(14,50),(0,88)]:
                        sample=self.contact[storey,(y-pad+8)//16+1024:(Y+pad+8)//16+1025,
                                             (x-pad+8)//16+1024:(X+pad+8)//16+1025]
                        np.maximum(sample,weight,out=sample)
            arr=self.top[(y+8)//16+1024:(Y+8)//16+1024,(x+8)//16+1024:(X+8)//16+1024]
            if arr.size:np.maximum(arr,Z,out=arr)
        # Shaded contact under furniture legs and vehicles, independent of
        # gameplay collision. Upper floors use their own height slice.
        footprints={'chair':(11,12),'folding':(16,40),'bed':(24,42),'workdesk':(17,39),
            'car':(90,36),'van':(204,46),'hatchback':(65,29),'luggage':(12,10),
            'cart':(18,26),'pot':(10,10),'bench':(15,47),'tree':(19,19),'pine':(15,15),
            'opencase':(18,12),'filebox':(9,10),'cooler':(9,9),'cabinet':(18,32)}
        for p in s.props:
            if p['kind'] not in footprints:continue
            x,y,z=p['origin']
            pitch=int(self.pitch[int(y//16)+1024,int(x//16)+1024])
            floor=min(self.LEVELS-1,max(0,round(z/pitch)))
            if abs(z-pitch*floor)>23:continue
            a,b=footprints[p['kind']]
            if abs(math.sin(math.radians(p['yaw'])))>.7:a,b=b,a
            for pad,strength in [(23,28),(10,70),(0,129)]:
                q=self.contact[floor,1024+int((y-b-pad+8)//16):1025+int((y+b+pad+8)//16),
                     1024+int((x-a-pad+8)//16):1025+int((x+a+pad+8)//16)]
                np.maximum(q,strength,out=q)
        self.light=np.zeros((self.LEVELS,2048,2048,3),dtype=np.float32)
        for x,y,z,col,reach in s.pools:
            l=max(0,int((x-reach)/16)+1023); r=min(2048,int((x+reach)/16)+1026)
            b=max(0,int((y-reach)/16)+1023); t=min(2048,int((y+reach)/16)+1026)
            v,u=np.ogrid[b:t,l:r]
            power=np.maximum(0,1.-(((u-1024)*16-x)**2+((v-1024)*16-y)**2)/(reach**2))**2
            pitch=int(self.pitch[int(y//16)+1024,int(x//16)+1024])
            self.light[min(self.LEVELS-1,max(0,int((z+2)//pitch))),b:t,l:r,:]+=power[:,:,None]*np.array(col)[None,None,:]
        self.sky=(1.06,.86,.73,.95)[s.chapter]
        self.shadow=self.top.copy()
        for i in range(1,2048):
            np.maximum(self.shadow[i,1:],self.shadow[i-1,:-1]-14,out=self.shadow[i,1:])
    def luxels(self,d,verts,uv,mn,sz,m,local):
        if m==SKY:return b''
        w,h=sz[0]+1,sz[1]+1
        sun=(.88,.24,.66,.19,.06,1)[d]*self.sky
        interior=m.split('__',1)[0] in ('xdu/iron','xdu/silver','xdu/inside','xdu/floor','xdu/books','xdu/bunk','xdu/lab','xdu/menu',
                       'xdu/blackboard','xdu/notice','xdu/locker','xdu/pc','xdu/counter','xdu/plaster',
                       'xdu/ceiling','xdu/tile','xdu/carpet','xdu/birch','xdu/wood','xdu/rack')
        ambient=(22,27,30) if interior else (16,21,29)
        if m.startswith(('xdu/name_','xdu/side_','xdu/road','xdu/room_','xdu/supply','xdu/gate','xdu/safe','xdu/entrance')):ambient=(58,64,65)
        if m.startswith('xdu/innerpane'):ambient=(83,101,118) if m.endswith('cold') else (117,95,77)
        if local:
            return pack('4B',43,51,59,0)*(1+w*h)
        n=normal(d);p=list(verts[0])
        p[d//2]+=n[d//2]*12
        samples=[]
        for v in range(h):
            for u in range(w):
                for j,t in enumerate((u,v)):
                    idx=next(i for i,k in enumerate(uv[j][:3]) if k)
                    lo,hi=sorted((verts[0][idx],verts[2][idx]))
                    p[idx]=max(lo,min(hi,(t+mn[j]-uv[j][3])/uv[j][idx]))
                y=int(p[1]//16)+1024; x=int(p[0]//16)+1024
                val=self.shadow[y,x]
                moon=sun if val<p[2]+20 or p[2]>430 else 0.0
                # Each slab has independent light pools. Sample its underside from below.
                pitch=int(self.pitch[y,x])
                storey=min(self.LEVELS-1,max(0,int((p[2]+2)//pitch)))
                dz=p[2]-storey*pitch
                falloff=max(0,1.-abs(dz*208./pitch-95)/222.)
                rr,gg,bb=self.light[storey,y,x]
                if p[2]<-14:
                    dx=abs(p[0]-(8568 if p[1]>0 else 936))
                    warm=max(0,1-abs(dx-510)/285.)
                    cold=max(0,1-dx/405.)
                    rr,gg,bb=warm*104+cold*22, warm*48+cold*70, warm*18+cold*98
                    falloff=max(.18,1-abs(p[2]+68)/212)
                    moon=0.
                # Directional shading and corner dirt. Height differences are
                # relative to this storey, never to a building's roof.
                dim=(.91,.83,.94,.86,.79,1.)[d]
                if d==5 and -8<=dz<38:
                    dim*=1-int(self.contact[storey,y,x])/184.
                elif d<4 and interior:
                    dim*=.68+.32*min(1.,max(0.,min(dz-3,pitch-16-dz)/46.))
                if interior and val>p[2]+80:
                    falloff*=1.14
                if m.startswith(('xdu/room_', 'xdu/side_', 'xdu/level','xdu/scare_')):
                    dim=max(.92,dim)
                samples.append(pack('4B',min(170,int(dim*(ambient[0]+14*moon+float(rr)*falloff))),
                      min(170,int(dim*(ambient[1]+23*moon+float(gg)*falloff))),
                      min(170,int(dim*(ambient[2]+33*moon+float(bb)*falloff))),0))
        return samples[len(samples)//2]+b''.join(samples)

def worldlights(s):
    data=bytearray()
    def make(pos,power,normal,kind,radius=0):
        data.extend(pack('<12f3i7f3i',*pos,*power,*normal,0,0,0,0,kind,0,0,0,0,radius,0,0,
                         1 if kind==1 else 0,2 if kind==1 else 0,0,0))
    make((*s.start,1024),(.021,.039,.064),(.36,.48,-.8),3)
    make((*s.start,980),(.004,.006,.010),(0,0,0),5)
    for x,y,z,color,radius in s.pools:
        make((x,y,z),[v*.84 for v in color],(0,0,-1),1,radius)
    # A high mast illuminates the actual vehicles in addition to the
    # baked paving. Flux is scaled for the inverse-square world light.
    for x,y,z,col in getattr(s,'street_emitters',()):
        make((x,y,z),[v*215 for v in col],(0,0,-1),1,875)
    return data

def inline_contents(o):
    return {'func_water_analog':32,'func_simpleladder':0x30000008}.get(o.owner.get('classname'),1)

def build(s,dims,path):
    L=defaultdict(bytearray)
    def emit(i,fmt,*values):
        try:L[i].extend(pack('<'+fmt,*values))
        except struct.error as error:
            raise ValueError(('BSP lump overflow',i,fmt,values[:15],{k:len(v) for k,v in maps.items()},
                              len(L[7])//56,len(L[16])//2)) from error
    maps={i:{} for i in [1,2,3,6,12]}
    def unique(i,key,fmt):
        tab=maps[i]
        if key in tab:return tab[key]
        idx=len(tab);tab[key]=idx
        emit(i,fmt,*key)
        return idx
    # Planes are 32-bit floats in lump 1. Key plane pairs at exactly that
    # precision. Independent cuts of the same sloping pavement can otherwise
    # use multiple indices for byte-identical planes and exhaust the map.
    plane_record=struct.Struct('<4fi')
    def indexed_plane(nx,ny,nz,d,kind):
        key=plane_record.unpack(plane_record.pack(nx,ny,nz,d,kind))
        tab=maps[1]
        if key in tab:return tab[key]
        a,b,c,d,t=key
        first=unique(1,key,'4fi')
        other=unique(1,(-a,-b,-c,-d,t),'4fi')
        assert first%2==0 and other==first+1
        return first
    def plane(axis,pos,rev=False):
        p=[0,0,0];p[axis]=1
        return indexed_plane(*p,pos,axis)+int(rev)
    def texture(m):
        if m not in maps[2]:
            w,h=dims.get(m,(256,256))
            idx=len(maps[2]);maps[2][m]=idx
            emit(2,'3f5i',.35,.35,.35,idx,w,h,w,h)
            emit(44,'i',len(L[43]));L[43].extend(m.encode('ascii')+b'\0')
        return maps[2][m]
    def texinfo(b,i,m,mode,org):
        # Clip/return faces are never drawn or lit. Use one tiled frame
        # per normal instead of a different fitted material at every size.
        if m==HIDE:mode='tile'
        dim=dims.get(m,(256,256))
        info=[]
        for light in [False,True]:
            for ax,off,sc in axes(b,i,dim,mode,light):
                info.extend([*(round(t/sc,8) for t in ax),round(off,5)])
        flags={SKY:0x404,HIDE:0x480,'tools/toolstrigger':0x480,'xdu/skyline':0x400,'xdu/cloudcover':0x400}.get(m,0)
        return unique(6,(*info,flags,texture(m)),'16fii'),(info[8:12],info[12:16])
    def vertex(v):return unique(3,tuple(v),'3f')
    def edge(a,b):
        if (b,a) in maps[12]:return -maps[12][b,a]
        return unique(12,(a,b),'2H')
    vertex((0,0,0));edge(0,0)
    for i in range(6):emit(30,'3f',*normal(i))
    survey=hasattr(s,'campus_origin')
    batches=None
    if survey and getattr(s,'site_offset',None):
        from xdu.trim_models import Batches
        batches=Batches(s,dims)
    if survey:
        from xdu.light import Bake as Night
        bake=Night(s)
    else:bake=Bake(s)
    visual=[o for o in s.boxes if decoration(o)]
    models=[[o for o in s.boxes if not o.owner and not decoration(o)]]
    model_ids={}
    for o in s.boxes:
        if o.owner:
            org=tuple(map(float,o.owner['origin'].split()))
            local=tuple(v-org[i%3] for i,v in enumerate(o.b))
            model_ids[id(o.owner)]=len(models)
            models.append([Brush(local,o.mats,o.mode,False,o.owner)])
    wb=bounds_of([o.b for o in models[0]])
    L[0]=bytearray(worldtext(s,model_ids,wb))
    def mesh_faces(extra=None):
        """Write the measured, often oblique facade and street polygons.
        Axial planes share the brush table; distant triangles share normals.
        """
        import curves
        from xdu import uv as proj
        normals={normal(i):i for i in range(6)}
        if extra is None:
            from xdu.surface_join import mesh_pieces
            pieces=mesh_pieces(curves.facets(s),panels)
        else:
            pieces=((q,n,d,A,q,key) for poly,key in extra
                    for q,n,d,A in proj.pieces(proj.clean(poly)))
        for q,n,dist,area,whole,key in pieces:
            m='xdu/'+key
            dim=dims[m]
            if batches and extra is None and key in batches.finishes:
                if batches.submit(key,q,n,proj.project(whole,key,n,dim,s.campus_origin)):continue
            axis=max(range(3),key=lambda k:abs(n[k]))
            axial=abs(n[axis])==1. and sum(map(abs,n))==1.
            if axial:
                p=plane(axis,q[0][axis],n[axis]<0)
            else:
                kind=axis+3
                dist=round(dist,5)
                p=indexed_plane(*n,dist,kind)
            if n not in normals:
                normals[n]=len(L[30])//12
                emit(30,'3f',*n)
            normal_index=normals[n]
            # Tiny fasteners, cages, lamp lenses and switch bevels
            # share axial texture frames. The collision, actual plane,
            # face normal and position of the light samples stay oblique.
            flat=(getattr(s,'chapter',0)==4 and not axial and area<48.0 and
                  (key in ('iron','wr_zinc','silver','red') or key.startswith('rb_')))
            # All shards use the same aggregate in world space. Dominant-axis
            # projections keep the grain continuous across the angled lip and
            # share texture records. The angular geometry and normals stay put.
            # The irregular, densely planted yew banks have no lettering
            # or directional grain. Tile them continuously in the dominant
            # plane, retaining the actual slope for the lighting normal.
            if not axial and (key.startswith('rift_') or
                    (batches and key in ('gv_yew','gv_box','gv_found','gv_sun'))):
                flat=True
            mapping=normal(2*axis+int(n[axis]>0)) if flat else n
            if key.startswith('roo_'):
                from xdu import plush
                uv=plush.project(q,key,n,dim,east=-1 if s.chapter==14 else 0)
            else:uv=proj.project(whole,key,mapping,dim,s.campus_origin)
            lm=proj.light(whole,mapping,key)
            mn,sz=proj.extents(q,lm)
            ti=unique(6,(*uv[0],*uv[1],*lm[0],*lm[1],0,texture(m)),'16fii')
            ef=len(L[13])//4
            inds=list(map(vertex,q))
            for j,a in enumerate(inds):
                emit(13,'i',edge(a,inds[(j+1)%len(inds)]))
                emit(31,'H',normal_index)
            fn=len(L[7])//56
            offset=len(L[8])+4
            if flat:L[8]+=bake.luxels(n,q,lm,mn,sz,m,extra is not None,axis)
            else:L[8]+=bake.luxels(n,q,lm,mn,sz,m,extra is not None)
            emit(7,'HBBihhhh4Bif2i2iiHHI',p,p%2,int(extra is not None),ef,len(q),ti,-1,-1,0,255,255,255,offset,
                 area,*mn,*sz,-1,0,0,0)
            emit(11,'H',fn+1);emit(47,'H',65535)
            yield fn,bounds_of([v+v for v in q])
    def curved_faces():
        import curves
        for poly,key in curves.facets(s):
            m='xdu/'+key
            q=np.array(poly,dtype=float)
            direction=q[1]-q[0]
            n=np.cross(q[2]-q[0],direction)
            area=np.linalg.norm(n)*.5
            if len(q)==4:area+=np.linalg.norm(np.cross(q[2]-q[0],q[3]-q[0]))*.5
            if area<1:continue
            n=n/np.linalg.norm(n)
            u=direction/np.linalg.norm(direction)
            v=np.cross(n,u)
            dist=np.dot(n,q[0])
            kind=int(np.argmax(np.abs(n)))+3
            p=indexed_plane(*n,dist,kind)
            normal_index=len(L[30])//12
            emit(30,'3f',*n)
            uv=[]
            for r in (u,v):
                uv.extend([*r,-np.dot(r,q[0])])
            mn=[];sz=[]
            for r in (u,v):
                vals=(q-q[0])@r/128
                uv.extend([*(r/128),-np.dot(r,q[0])/128])
                mn.append(math.floor(min(vals)))
                sz.append(math.ceil(max(vals))-mn[-1])
            tex=unique(6,(*uv,0,texture(m)),'16fii')
            ef=len(L[13])//4
            inds=list(map(vertex,poly))
            for j,a in enumerate(inds):
                emit(13,'i',edge(a,inds[(j+1)%len(inds)]))
                emit(31,'H',normal_index)
            fn=len(L[7])//56
            br=max(0,np.dot(n,[-.50,-.42,.74]))
            col=pack('4B',int(26+26*br),int(32+34*br),int(44+36*br),0)
            offset=len(L[8])+4
            L[8]+=col*((sz[0]+1)*(sz[1]+1)+1)
            emit(7,'HBBihhhh4Bif2i2iiHHI',p,p%2,0,ef,len(poly),tex,-1,-1,0,255,255,255,offset,
                 area,*mn,*sz,-1,0,0,0)
            emit(11,'H',fn+1);emit(47,'H',65535)
            yield (fn,bounds_of([v+v for v in poly]))
    # Remove only faces completely buried inside solid, opaque world geometry.
    occluders=defaultdict(list)
    for obj in models[0]:
        if HIDE in obj.mats or SKY in obj.mats or obj.b[5]<=0:continue
        u,v,z,U,V,Z=obj.b
        for ix in range(u//192,U//192+1):
            for iy in range(v//192,V//192+1):
                occluders[ix,iy].append(obj.b)
    def buried(b,i):
        a=i//2
        d=b[a+(i%2)*3]
        ix=(b[0]+b[3])//384 if a else d//192
        iy=(b[1]+b[4])//384 if a!=1 else d//192
        p,q=(a+1)%3,(a+2)%3
        for o in occluders[ix,iy]:
            if not (o[a]<=d<o[a+3] if i%2 else o[a]<d<=o[a+3]):continue
            if o[p]<=b[p] and o[p+3]>=b[p+3] and o[q]<=b[q] and o[q+3]>=b[q+3]:return True
        return False
    panels=[]
    def add_brush(o,number,world):
        b=o.b
        lip=number is None and shade_lip(o)
        thin_axis=sheet_axis(o) if world else None
        if number is not None and hasattr(o,'quad'):
            assert world and set(o.mats)=={HIDE}
            # Axial bounds for fast rejection and hull bevels. The four
            # actual XY faces follow these six just like a VBSP prism.
            tex=texinfo(b,0,HIDE,'tile',None)[0]
            actual=[]
            for (x,y),(X,Y) in zip(o.quad,o.quad[1:]+o.quad[:1]):
                length=math.hypot(X-x,Y-y)
                nx,ny=(Y-y)/length,(x-X)/length
                dist=nx*x+ny*y
                axis=0 if abs(nx)>=abs(ny) else 1
                if min(abs(nx),abs(ny))<1.e-8:
                    p=plane(axis,round((x if axis==0 else y),6),(nx,ny)[axis]<0)
                else:
                    p=indexed_plane(nx,ny,0,dist,axis+3)
                actual.append(p)
            axial=[plane(i//2,b[i//2+(i%2)*3],i%2==0) for i in range(6)]
            extra=[p for p in actual if p not in axial]
            emit(18,'3i',len(L[19])//8,6+len(extra),1)
            for k,p in enumerate(axial+extra):
                emit(19,'Hhhh',p,tex,0,int(k<4 and p not in actual))
            return []
        contents=inline_contents(o) if not world else 1
        water=contents==32
        if number is not None:emit(18,'3i',len(L[19])//8,6,contents)
        surfaces=[]
        for i,m in enumerate(o.mats):
            a=i//2
            p=plane(a,b[a+(i%2)*3],i%2==0)
            # Fit only the decorated panel on furniture with plain edge trims.
            use=step_mode(o,i,o.mode)
            if use=='fit' and m.startswith('xdu/em_'):use='tile'
            if use=='fit' and m in ('xdu/iron','xdu/wood','xdu/black','xdu/silver','xdu/brick','xdu/stone','xdu/glazing'):
                use='tile'
            # A baked distant skyline also renders correctly on machines that display
            # the editor sky grid on non-portal detail faces.
            if m==SKY:
                backdrop='xdu/skyline' if i<4 else 'xdu/cloudcover'
                tex,uv=texinfo(b,i,backdrop,'fit',None)
            else:tex,uv=texinfo(getattr(o,'fitted_bounds',b) if use=='fit' else b,i,m,use,None)
            if number is not None:emit(19,'Hhhh',p,tex,0,0)
            if m==HIDE:
                # Inline models need their collision plane even when an
                # individual side must not be submitted to the renderer.
                if not world:surfaces.append(None)
                continue
            if lip and i<4:continue
            if thin_axis is not None and a!=thin_axis:continue
            if world and getattr(o,'slope',False):continue
            if world and hasattr(o,'tread_direction') and i not in (5,riser_side(o)):
                continue
            if world and not survey and (b[0]+b[3]==18960 and b[2] in (224,382,562,599,629,661) and b[1]>-4200 and b[4]<-1200):continue
            if world and not survey and (b[2]==816 and b[1]==2907 and b[4]==4197 or b[2]==410 and b[1]==-4245 and b[4]==-2091):continue
            if m==SKY and (i!=[1,0,3,2,4][number-1]):continue
            if number==0 and i!=5:continue
            if getattr(o,'base',False) and m!=SKY and i!=5 and not getattr(o,'cut_reveal',False):continue
            if world and b[2]==0 and b[5]<=3 and o.mode=='atlas' and i!=5:continue
            if world and i==4 and b[2]==0:continue
            if number is None and not getattr(o,'full',False):
                if any(v.startswith('xdu/tube') for v in o.mats) and i!=4:continue
                if o.mode=='fit' and len(set(o.mats))>1 and o.mats.count(m)>=4:continue
                if b[5]-b[2]<=6 and b[3]-b[0]>50 and b[4]-b[1]>12 and i==4 and b[2]<70:continue
            if world and m!=SKY and buried(b,i):continue
            # A free-standing two-sided sign needs four vertices total. Keep
            # its two normals and materials, with no artificial thickness.
            if thin_axis is not None:
                pos=(b[a]+b[a+3])/2
                thin=list(b)
                thin[a]=thin[a+3]=pos
                verts=face(thin,i)
                p=plane(a,pos,i%2==0)
            elif lip:
                pos=(b[2]+b[5])/2
                thin=list(b)
                thin[2]=thin[5]=pos
                verts=face(thin,i)
                p=plane(2,pos,i==4)
            elif (number is None and not getattr(o,'full',False) and o.mode=='fit'
                and o.mats[i^1]==m and o.mats.count(m)==2 and len(set(o.mats))==2
                and HIDE not in o.mats and b[a+3]-b[a]<=8 and not buried(b,i^1)):
                pos=(b[a]+b[a+3])/2
                thin=list(b)
                thin[a]=thin[a+3]=pos
                verts=face(thin,i)
                p=plane(a,pos,i%2==0)
            else:verts=face(b,i)
            if survey and world and m!=SKY:
                panels.append((verts,i,m,p,tex,uv))
            else:
                surfaces.append(draw_quad(verts,i,m,p,tex,uv,world))
        return surfaces
    def draw_quad(verts,i,m,p,tex,uv,world):
        indices=list(map(vertex,verts))
        ef=len(L[13])//4
        for k,v in enumerate(indices):
            emit(13,'i',edge(v,indices[(k+1)%4]))
            emit(31,'H',i)
        fn=len(L[7])//56
        area=math.prod(abs(verts[0][a]-verts[2][a]) for a in range(3) if a!=i//2)
        assert area>0,('degenerate quad',m,i,verts)
        mins=[];sz=[]
        for row in uv:
            vals=[sum(v[k]*row[k] for k in range(3))+row[3] for v in (verts[0],verts[2])]
            mins.append(math.floor(min(vals)))
            sz.append(math.ceil(max(vals))-mins[-1])
        assert max(sz)<=32
        lit=m not in (SKY,HIDE,'tools/toolstrigger')
        styles=(0 if lit else 255,255,255,255)
        offset=len(L[8])+4 if lit else -1
        if lit:L[8]+=bake.luxels(i,verts,uv,mins,sz,m,not world)
        emit(7,'HBBihhhh4Bif2i2iiHHI',p,p%2,int(not world),ef,4,tex,-1,-1,*styles,offset,
             area,*mins,*sz,-1,0,0,0)
        emit(11,'H',fn+1);emit(47,'H',65535)
        return fn,bounds_of([v+v for v in verts])
    skyfaces=set()
    leaves=[]
    def leaf(bb,brushes,faces,world,solid=False):
        foff,boff=len(L[16])//2,len(L[17])//2
        idx=len(L[10])//32
        if world:leaves.append((idx,bb))
        for i in brushes:emit(17,'H',i)
        for i in faces:emit(16,'H',i)
        emit(10,'ihH6h4Hhh',int(solid),len(leaves)-1 if world else -1,1537 if world else 0,*bb,
             foff,len(faces),boff,len(brushes),-1,0)
        emit(46,'H',65535)
        emit(52,'HH',1,idx)
        L[56]+=bytes([32,39,48,0,19,26,35,0,24,34,46,0,36,39,43,0,53,66,81,0,13,14,18,0,128,128,64,0])
        return -1-idx
    def newnode():
        i=len(L[5])//32
        L[5]+=bytes(32)
        return i
    def store_node(idx,p,front,back,bb,f=0,n=0):
        struct.pack_into('<3i6h2Hhh',L[5],idx*32,p,front,back,*bb,f,n,0,0)
        return idx
    leaf((0,)*6,[],[],False,True)
    # The Source water mover handles the moving interface and floating
    # objects. The standing layer below it needs its own actual world
    # contents so player movement gets wading and splashes at foot height.
    wells=[]
    for obj in s.boxes:
        if obj.owner and obj.owner.get('classname')=='func_water_analog':
            x,y,z,X,Y,Z=obj.b
            wells.append((x,y,z,X,Y,z+(9 if obj.owner['targetname']=='xd_pool_main' else 7)))
    def split_water(bb,items,visible):
        liquid=False
        for well in wells:
            if any(well[k]>=bb[k+3] or well[k+3]<=bb[k] for k in range(3)):continue
            for k,mid in enumerate(well):
                a=k%3
                if not bb[a]<mid<bb[a+3]:continue
                idx=newnode();sub=[]
                for pos in (True,False):
                    child=list(bb);child[a if pos else a+3]=mid
                    boxes=[r for r in items if (r[1][a+3]>=mid if pos else r[1][a]<=mid)]
                    faces=[r for r in visible if r[0] in skyfaces or (r[1][a+3]>=mid if pos else r[1][a]<=mid)]
                    sub.append(split_water(child,boxes,faces))
                return store_node(idx,plane(a,mid),*sub,bb)
            liquid=True
            break
        return leaf(bb,[j for j,b,fs in items],[f for f,fb in visible],True,32 if liquid else 0)
    def partition(bb,items,depth,visible):
        # A combined chapter cannot share a single cluster across a
        # kilometre of empty sky and a busy campus block. Bound the coarse
        # cells too, especially along the paper courier's visible corridor.
        sparse=len(items)<14 and (not batches or max(bb[3]-bb[0],bb[4]-bb[1])<=2060)
        if not depth or sparse:
            return split_water(bb,items,visible)
        a=0 if bb[3]-bb[0]>=bb[4]-bb[1] else 1
        mid=(bb[a]+bb[a+3])//2
        idx=newnode();sub=[]
        for positive in (True,False):
            bounds=list(bb);bounds[a if positive else a+3]=mid
            group=[item for item in items if (item[1][a+3]>=mid if positive else item[1][a]<=mid)]
            faces=[item for item in visible if item[0] in skyfaces or
                   (item[1][a+3]>=mid if positive else item[1][a]<=mid)]
            sub.append(partition(bounds,group,depth-1,faces))
        return store_node(idx,plane(a,mid),*sub,bb)
    def submodel(bb,b,brush_index,faces,contents=1):
        # Six axis planes lead to one solid interior with its collision reference.
        def node(i):
            if i==6:return leaf(bb,[brush_index],[],False,contents)
            idx=newnode()
            visible=[] if faces[i] is None else [faces[i][0]]
            outside=leaf(bb,[],visible,False)
            inside=node(i+1)
            p=plane(i//2,b[i//2+3*(i%2)])
            children=(outside,inside) if i%2 else (inside,outside)
            return store_node(idx,p,*children,bb,visible[0] if visible else 0,len(visible))
        return node(0)
    for j,model in enumerate(models):
        start=len(L[7])//56
        things=[]
        for o in model:
            i=len(L[18])//12
            faces=add_brush(o,i,j==0)
            if j==0 and SKY in o.mats:skyfaces.update(fn for fn,_ in faces)
            things.append((i,o.b,faces))
        if j==0:
            for obj in visual:things[0][2].extend(add_brush(obj,None,True))
            if survey:
                from xdu.surface_join import partitions,coalesce
                panels=coalesce(panels)
                cuts=partitions(panels)
                if getattr(s,'bay_props',None):
                    from xdu.windows import trim_to_rendered
                    trim_to_rendered(s,panels,cuts)
                for serial,(verts,i,m,p,tex,uv) in enumerate(panels):
                    for quad in cuts.get(serial,(verts,)):
                        if batches and m[4:] in batches.finishes:
                            mapping=struct.unpack_from('<8f',L[6],tex*72)
                            if batches.submit(m[4:],quad,normal(i),(mapping[:4],mapping[4:])):continue
                        things[0][2].append(draw_quad(quad,i,m,p,tex,uv,True))
            things[0][2].extend(mesh_faces() if survey else curved_faces())
        bb=bounds_of(o.b for o in model)
        if not j:
            visible=[pair for _,_,surfaces in things for pair in surfaces]
            head=partition(bb,things,getattr(s,'bsp_depth',11 if batches else 9),visible)
        else:
            head=submodel(bb,things[0][1],things[0][0],things[0][2],inline_contents(model[0]))
            if model[0].owner.get('_detail')=='grille':
                from xdu.security_grilles import geometry
                for fn,bound in mesh_faces(geometry(model[0].owner['_station'])):
                    assert all(bound[k]>=bb[k] and bound[k+3]<=bb[k+3] for k in range(3)),(fn,bound,bb)
            if model[0].owner.get('_detail')=='plush':
                from xdu import plush
                # Preserve the original closed brush for model bounds and
                # attach local mesh faces to its dmodel, never to worldspawn.
                l,h=model[0].owner['_faces']
                for fn,bound in mesh_faces(list(plush.faces(east=-1 if s.chapter==14 else 0))[l:h]):
                    assert all(bound[k]>=bb[k] and bound[k+3]<=bb[k+3] for k in range(3)),(fn,bound,bb)
            if model[0].owner.get('_detail')=='floats':
                from xdu import basins
                for fn,bound in mesh_faces(basins.moving_faces(model[0].owner)):
                    assert all(bound[k]>=bb[k] and bound[k+3]<=bb[k+3] for k in range(3)),(fn,bound,bb)
            if model[0].owner.get('_detail') in ('handgoods','aidbox'):
                from xdu.handgoods import faces as small_item
                for fn,bound in mesh_faces(small_item(model[0].owner['targetname'])):
                    assert all(bound[k]>=bb[k] and bound[k+3]<=bb[k+3] for k in range(3)),(fn,bound,bb)
            if model[0].owner.get('_detail')=='plunger':
                from xdu import switchgear
                for fn,bound in mesh_faces(switchgear.moving(model[0].owner)):
                    assert all(bound[k]>=bb[k] and bound[k+3]<=bb[k+3] for k in range(3)),(fn,bound,bb)
        emit(14,'9f3i',*bb,0,0,0,head,start,len(L[7])//56-start)
    # One cluster per outdoor leaf. Never cull through a visible section of the
    # map, even at the longest fog setting. Keep the sky and all audio available.
    count=len(leaves)
    size=(count+7)//8
    def rle(row):
        result=bytearray()
        pos=0
        while pos<size:
            byte=row[pos]
            pos+=1
            result.append(byte)
            if byte:continue
            run=1
            while pos<size and row[pos]==0 and run<255:
                pos+=1
                run+=1
            result.append(run)
        return result
    pool=bytearray()
    offsets=[]
    # Source draws an outline only when its entity is in the viewer's PVS.
    # Include the cells of the fixed interactive items, plus the fuel field
    # where a can can roll. Don't make the campus visible in its entirety.
    objective_cells=set()
    if getattr(s,'chapter',0)==15 and hasattr(s,'scavenge'):
        l,b,r,t=s.scavenge['limits']
        objective_cells={j for j,(_,bb) in enumerate(leaves)
                   if bb[0]<=r+48 and bb[3]>=l-48 and bb[1]<=t+48 and bb[4]>=b-48}
    for key,radius in [('focus_points',64),('focus_walk',384)]:
        for x,y,_ in getattr(s,key,()):
            objective_cells.update(j for j,(_,bb) in enumerate(leaves)
                                   if bb[0]<=x+radius and bb[3]>=x-radius and
                                      bb[1]<=y+radius and bb[4]>=y-radius)
    # Only the upper dormitory needs the long view over the teaching
    # district. Use the compiled leaves of the genuine distant volumes.
    balconies=set()
    far_campus=set()
    if getattr(s,'south_707',None):
        sx,sy=s.site_offset
        for j,(_,bb) in enumerate(leaves):
            if bb[0]<=4870+sx and bb[3]>=3420+sx and bb[1]<=-1640+sy and bb[4]>=-2418+sy:
                balconies.add(j)
            if bb[0]<=12944+sx and bb[3]>=-7640+sx and bb[1]<=-6850+sy:
                far_campus.add(j)
    view=5376
    if batches:
        # Cells touching the visible side of the fog plane stay in view,
        # with a margin for the camera and small props at the cell edge.
        from xdu.scenario import sky
        view=sky(s)[2]+128
    for i,(_,a) in enumerate(leaves):
        row=bytearray(size)
        for j,(_,b) in enumerate(leaves):
            dx=max(0,b[0]-a[3],a[0]-b[3])
            dy=max(0,b[1]-a[4],a[1]-b[4])
            if j in objective_cells or dx*dx+dy*dy<=view**2 or (i in balconies and j in far_campus):row[j>>3]|=1<<(j&7)
        assert row[i>>3]&(1<<(i&7))
        offsets.append(4+8*count+len(pool))
        pool+=rle(row)
    audible=4+8*count+len(pool)
    emit(4,'i',count)
    for off in offsets:emit(4,'ii',off,audible)
    L[4]+=pool+b'\xff'*size
    emit(9,'iii',0,0,0)
    emit(20,'4i',0,0,0,0)
    # L4D2 sprp v9 holds references to stock models in the player's VPKs.
    from source import prop_stream
    statics=[p for p in s.props if prop_stream(p)=='prop_static']
    from xdu import window_frames as glazing
    statics.extend(glazing.batches(s))
    statics.extend(getattr(s,'fitting_props',()))
    if batches:statics.extend(batches.models())
    small=[p for p in s.props if prop_stream(p)=='near']
    assert len(statics)<=4096,(len(statics),path)
    if statics:
        models_used=list(dict.fromkeys(p['model'] for p in statics))
        refs=[]; records=bytearray()
        for p in statics:
            x,y,z=p['origin']
            r=255 if p['kind'] in ('van','tree','pine','cherry','car','glass','hatchback','hedge256','yardbox','skipbin','screen256','wire512','wire256','trackwire64','razorwire','woodline','trackwire512','lamp','flood','trackwire256','stands','truss320') else 80
            if p['kind'] in ('fascia','fitting'):
                cage=glazing.bounds(p['frame'])
                r=max(abs(cage[0]),abs(cage[3]))+26
            if p['kind']=='trim':r=p['radius']
            ids=[idx for idx,box in leaves if box[0]-r<=x<=box[3]+r and box[1]-r<=y<=box[4]+r]
            assert ids,p
            low,high=(3650,4950) if r>100 else (1850,2580)
            if p['kind'] in ('keyboard','mouse','mug','books','flask','desklamp'):low,high=1024,1536
            if p.get('_group')=='ht_trees_far':low,high=7940,9590
            colour=p.get('tint',(255,255,255))
            origin_z=z+({'van':152,'glass':78,'car':126 if 'ambulance' in p['model'] else 78,'hatchback':78,
                         'yardbox':143,'hedge256':152,'skipbin':110,'screen256':151}.get(p['kind'],16))
            lx,ly=x,y
            flags=2
            if p['kind']=='trim':
                flags=0x02|0x10
                origin_z=z
            # Chapter 8 packs 2,074 book-row props into one library.
            # Explicitly enable distance fade and suppress each row's
            # projected shadow. Keep the shelves and solid hulls intact.
            if p['kind']=='shelfbooks':
                low,high=260,445
                flags=0x01|0x02|0x10
            if p['kind']=='fitting':
                low,high=(1110,1560) if p['frame'][1]=='sh_roller' else (750,1210)
                flags=glazing.FLAGS
                phi=math.radians(p['yaw'])
                lx=x+math.sin(phi)*12
                ly=y-math.cos(phi)*12
                origin_z=z
            if p['kind']=='fascia':
                low,high=glazing.FADE
                flags=glazing.FLAGS
                # Place the light sample just outside the return.
                dx,dy=((-1,0),(1,0),(0,-1),(0,1))[p['side']]
                lx=x+dx*25
                ly=y+dy*25
                origin_z=z
            records.extend(pack('<6f3H2Bi6f8BI',x,y,z,0,p['yaw'],0,models_used.index(p['model']),
                                len(refs),len(ids),0,flags,0,low,high,lx,ly,origin_z,1,0,0,0,0,*colour,255,0))
            refs.extend(ids)
        assert len(refs)<=65535
        # v9 static placements and a v4 detail-prop table. Vegetation is
        # explicit geometry, so all three detail dictionaries are empty.
        emit(35,'i4sHHii',2,b'prps',0,9,0,0)
        emit(35,'4sHHii',b'prpd',0,4,0,12)
        emit(35,'i',len(models_used))
        for name in models_used:emit(35,'128s',name.encode('ascii'))
        emit(35,'i'+'H'*len(refs),len(refs),*refs)
        emit(35,'i',len(statics))
        L[35]+=records
        emit(35,'iii',0,0,0)
    else:emit(35,'i',0)
    emit(59,'i',0)
    # Explicit indoor reflection probe for stock model materials.
    emit(42,'3iB3x',0,0,64,6)
    quads={i:o.quad for i,o in enumerate(models[0]) if hasattr(o,'quad')}
    fluids={i for i,model in enumerate(models) if i and model[0].owner.get('classname')=='func_water_analog'}
    L[29]=bytearray(phy.generate([[o.b for o in model] for model in models],quads,fluids))
    phy.verify(L[29])
    L[15]=worldlights(s);L[54]=L[15]
    if survey:
        lights=bake.finish()
        assert len(lights)==len(L[8])
        L[8]=lights
        del bake
    if batches:
        # The clipping and finish passes run after brush projection. Some
        # surfaces are completely hidden or have moved to static models.
        # Compact only unused projection records. The two signed references
        # are dface_t.texinfo and dbrushside_t.texinfo. HDR aliases L[7].
        refs=[(lump,k,struct.unpack_from('<h',lump,k)[0])
              for lump,offset,stride in ((L[7],10,56),(L[19],2,8))
              for k in range(offset,len(lump),stride)]
        live=sorted({v for _,_,v in refs if v>=0})
        assert live and live[-1]<len(L[6])//72
        relabel={old:new for new,old in enumerate(live)}
        L[6]=bytearray().join(L[6][72*i:72*i+72] for i in live)
        for lump,k,v in refs:
            if v>=0:struct.pack_into('<h',lump,k,relabel[v])
    L[51]=L[52];L[53]=L[8];L[55]=L[56];L[58]=L[7]
    # RGBExp32 exponents control the actual intensity in the engine.
    for key in (8,):
        L[key][3::4]=bytes([255])*(len(L[key])//4)
    for i in range(0,len(L[56]),28):
        for j in range(6):L[56][i+4*j+3]=246
    import dictionary
    L[40]=bytearray(dictionary.pak(s,path,maps[2],batches.files if batches else None))
    versions={7:1,8:1,9:2,10:1,15:1,53:1,54:1,55:1,56:1,58:1}
    buf=bytearray(1036)
    struct.pack_into('<4si',buf,0,b'VBSP',21)
    struct.pack_into('<i',buf,1032,60)
    for i in [k for k in range(64) if k!=40]+[40]:
        if not L[i]:continue
        buf+=bytes((-len(buf))%4)
        struct.pack_into('<4I',buf,8+16*i,versions.get(i,0),len(buf),len(L[i]),0)
        if i==35 and statics:
            struct.pack_into('<ii',L[i],12,len(buf)+36,len(L[i])-48)
            struct.pack_into('<i',L[i],28,len(buf)+len(L[i])-12)
        buf+=L[i]
    stats=dict(clusters=count,static_props=len(statics),nearby_instances=len(small),dynamic_overrides=sum(e['classname']=='prop_dynamic_override' for e in s.entities),brushes=len(L[18])//12,faces=len(L[7])//56,planes=len(maps[1]),textures=len(maps[2]),
               texinfo=len(L[6])//72,verts=len(maps[3]),edges=len(maps[12]),nodes=len(L[5])//32,
               leaf_faces=len(L[16])//2,leaf_brushes=len(L[17])//2,brush_models=len(models)-1,
               physics_bytes=len(L[29]),bsp_bytes=len(buf),lightmap_bytes=len(L[8]))
    assert stats['brushes']<8192,stats
    assert stats['verts']<65536 and stats['planes']<65536 and stats['faces']<65536,stats
    assert stats['leaf_faces']<65536 and stats['texinfo']<=12288,stats
    path.parent.mkdir(exist_ok=True,parents=True)
    path.write_bytes(buf)
    return stats




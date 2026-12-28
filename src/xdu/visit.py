"""Export the whole surveyed campus, with one overlay per playable chapter, as a
self-contained WebGL walkthrough. Only project art goes in this file.
"""
import json,math,re,time,gzip,struct,base64,hashlib,array
from pathlib import Path
from collections import defaultdict,Counter
from functools import cache
from itertools import product
from math import hypot,dist
import numpy as np
from PIL import Image,ImageOps
from io import BytesIO
import source,curves
from . import assets,uv,propview,campus_chart,chapters
from .world import xy
ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).parent
WORK=ROOT/'build'/'walk'
LAYERS={'alarm','closures','detour','scenario','wayfinding','resupply','finale','shelter'}
HEIGHT=64
CHUNK=1536
def compact(v):
    return json.dumps(v,ensure_ascii=False,separators=(',',':'),default=lambda a:a.item() if hasattr(a,'item') else list(a))
def en(b):
    return base64.b64encode(b).decode('ascii')
def raw(b):
    return gzip.compress(b,compresslevel=5,mtime=0)
def imagebytes(b):
    return 'data:image/webp;base64,'+en(b)
def short(n):
    return round(float(n),2)
def shifted(a,b):
    return [short(c+d) for c,d in zip(a,b)]

@cache
def survey_art():
    # The free walk still visits the upper wards and offices. Their signs
    # are absent from the playable ground-floor cuts and from the VPK.
    from . import clinic_floors, office_floors
    shared=assets.read()
    return {'xdu/'+key:im.convert('RGB') for module in (clinic_floors,office_floors)
            for key,im in module.paints() if 'xdu/'+key not in shared}

def textures():
    # Keep layers within WebGL2's 256-layer minimum. Add a small array
    # for spillover rather than upscaling low-resolution art or reducing
    # the chart resolution. Each populated array occupies one sampler.
    # Held maps are VScript-only. The renderer skips their mobile brushes.
    meta={m:r for m,r in assets.read().items() if not m.startswith('xdu/scare_chart_')}
    meta.update({key:dict(size=im.size) for key,im in survey_art().items()})
    def priority(m):
        w,h=meta[m]['size']
        return math.log2(w*h)+1.25*(m.startswith(('xdu/scare_story','xdu/shift_','xdu/scare_echo','xdu/room','xdu/entrance','xdu/name_','xdu/lv_','xdu/ed_','xdu/er_','xdu/ea_','xdu/so_','xdu/east_','xdu/nt_keys')))
    charts=sorted(m for m in meta if m in ('xdu/scare_eastmap','xdu/so_concentric'))
    keys=sorted(set(meta)-set(charts),key=lambda a:(-priority(a),a))
    order={};images=[]
    for j,(w,h,cap) in enumerate([(512,256,236),(256,256,255),(256,128,255),(128,128,256),(128,128,256),(128,128,256),(128,128,256)]):
        if not keys:break
        names=keys[:cap];keys=keys[cap:]
        images.append([w,h,names])
        for idx,m in enumerate(names):
            n=m.split('/')[1].split('__')[0]
            flag=0
            if n in ('tube','rd_ice','lift_lamp','signal','radio','power','pc','menu','score'):flag=1
            if n in ('glazing','ed_glass','innerpane','glass','lv_glass','so_blueglass','nic_screen','wc_smoke'):flag=2
            if n in ('rd_asphalt','rd_lane','asphalt','rd_cast','rd_flag','rd_grey','rd_tile','rd_slab','rd_granite','rd_path','rd_walk','rd_court','ws_hard','rd_stage','so_walk','rd_paving','ws_step'):flag=3
            if n.startswith('scare_'):flag=4
            if n in ('nt_ripple','nt_ripple_train'):flag=8
            if n.startswith(('room_','level_','name_','entrance','gate','side_','cp_panel','sign_','road_')):flag=5
            if n.startswith(('iron','metal','silver','lift_','nic_bronze','shutters')) and flag==0:flag=6
            if n.startswith(('shift_deck','ei_','in_','inside','plaster','ceiling','carpet','tile','floor','desk','locker','nt_keys','birch','wood')):flag=7
            order[m]=(j*256+idx,flag)
    assert not keys,len(keys)
    if charts:
        offset=len(images)*256
        assert len(charts)<=256
        images.append([1024,1024,charts])
        for idx,m in enumerate(charts):order[m]=(offset+idx,3 if m=='xdu/so_concentric' else 4)
    assert len(images)<=8 and len(order)==len(meta)
    return order,images

def texture_archive(images):
    # Store original WebPs to retain fine lettering. createImageBitmap fits
    # them to a layer during upload and discards each CPU surface at once.
    streams=[];table=[]
    for w,h,names in images:
        sizes=[]
        for m in names:
            data=(assets.variant(m,survey_art()[m]) if m in survey_art() else
                  (assets.CACHE/m).with_suffix('.webp').read_bytes())
            streams.append(data);sizes.append(len(data))
        table.append([w,h,sizes])
    return table,b''.join(streams)

def is_extra(group):
    return group in LAYERS or str(group).startswith('xd_shelter_')
def outside(o):
    return o.tier!=-1 and not getattr(o,'base',False) and source.SKY not in o.mats and 'tools/toolstrigger' not in o.mats
def grass(s):
    pieces=[(-2304,-13440,49920,50688)]
    for L,B,R,T,h in s.depressions:
        new=[]
        for x,y,X,Y in pieces:
            if x>=R or X<=L or y>=T or Y<=B:new.append((x,y,X,Y));continue
            l,b,r,t=max(x,L),max(y,B),min(X,R),min(Y,T)
            new.extend([(x,y,l,Y),(r,y,X,Y),(l,y,r,b),(l,t,r,Y)])
        pieces=new
    for l,b,r,t in pieces:
        for x in range(l,r,1536):
            for y in range(b,t,1536):
                X=min(x+1536,r);Y=min(y+1536,t)
                yield ((x,y,0),(x,Y,0),(X,Y,0),(X,y,0)),'grass'

def dyn(o):
    if not o.owner:return ''
    name=o.owner.get('targetname','')
    if name.startswith('xd_pool_'):return name
    if o.owner.get('_detail')=='floats':return 'lane_'+o.owner['parentname'][8:]
    if name.startswith('ht18_'):
        if name.endswith('_car'):return name
        if name.endswith('_inner'):return name+('a' if o.owner['movedir']=='0 270 0' else 'b')
        if o.owner.get('parentname','').endswith('_car'):return o.owner['parentname']
        if '_gate' in name:return name+('a' if o.owner['movedir']=='0 270 0' else 'b')
    if name in ('xd_lane_gate','xd_first_gate','xd_lock','xd_aidbox','xd_print_stub','xd_reserve_door','xd_plush','xd_paper','xd_packet','xd_accepted','egg_slip','egg_reader','xd_express','xd_rescue_roo'):return name
    return ''

TILED={'xdu/'+m for m in ('iron','wood','black','silver','brick','stone','glazing')}
def box_faces(o):
    if getattr(o,'slope',False):return
    b=o.b;info=o.mats
    hidden=source.HIDE
    if not any(m!=hidden for m in info):return
    v=[b[k+3]-b[k] for k in range(3)]
    thin=source.sheet_axis(o)
    for i,m in enumerate(info):
        if m.startswith('tools/'):continue
        if thin is not None and i//2!=thin:continue
        if i==4 and b[2]==0:continue
        if hasattr(o,'tread_direction') and i not in (5,source.riser_side(o)):continue
        p=source.face(b,i)
        fit=o.mode in ('fit','bench') and m not in TILED and not m.startswith('xdu/em_')
        yield p,source.normal(i),m,fit

def poskey(p):
    return ','.join(str(round(v)) for v in p[:2])
class Mesh:
    """Interleaved XYZ, UV, normal, contact, texture key and material class.
    Shared polygon vertices use an index buffer. Batches support frustum and
    distance culling. Clocked lift doors are their own batches.
    """
    def __init__(self,materials):
        self.data=defaultdict(lambda:(array.array('f'),array.array('I')))
        self.materials=materials
        self.dims=assets.dimensions()
        self.dims.update({key:im.size for key,im in survey_art().items()})
        self.collision=[]
        self.props=[]
        self.moving={}
        self.count=0
    def face(self,p,n,m,uvs,lift='',extra=0):
        if not m.startswith('xdu/'):m='xdu/'+m
        texture,kind=self.materials[m]
        xs,ys,zs=zip(*p)
        a,b=min(xs),min(ys);dx,dy=max(xs)-a,max(ys)-b
        h=min(zs)
        tiny=max(dx,dy,max(zs)-h)<53
        key=(int((a+dx*.5)//CHUNK),int((b+dy*.5)//CHUNK),tiny,lift)
        verts,inds=self.data[key];start=len(verts)//11
        for v,t in zip(p,uvs):
            verts.extend((*v,*t,*n,min(v[2]-h,60) if abs(n[2])<.45 and max(zs)-h>=62 else 60,texture,kind))
        for i in range(1,len(p)-1):inds.extend((start,start+i+1,start+i))
        self.count+=1
    def box(self,o,off):
        if o.owner and o.owner.get('_handheld'):return
        shift=off+off
        move=dyn(o)
        if o.owner and o.owner.get('_detail')=='floats':
            from . import basins
            pos=shifted(tuple(map(float,o.owner['origin'].split())),off)
            for poly,key in basins.moving_faces(o.owner):
                self.facet([tuple(a+b for a,b in zip(p,pos)) for p in poly],key,(0,0,0),move)
            return
        if o.owner and o.owner.get('_detail') in ('handgoods','aidbox'):
            # Carry webbing is only enabled on the survivor. There is no
            # third-person carrier in this walk-through.
            if o.owner.get('StartDisabled') and not move:return
            from . import handgoods
            pos=shifted(tuple(map(float,o.owner['origin'].split())),off)
            for poly,key in handgoods.faces(o.owner['targetname']):
                self.facet([tuple(a+b for a,b in zip(p,pos)) for p in poly],key,(0,0,0),move)
            return
        if o.owner and o.owner.get('_detail')=='plunger':
            from . import switchgear
            pos=shifted(tuple(map(float,o.owner['origin'].split())),off)
            for poly,key in switchgear.moving(o.owner):self.facet([tuple(a+b for a,b in zip(p,pos)) for p in poly],key,(0,0,0))
        if o.owner and o.owner.get('_detail')=='plush':
            if o.owner.get('parentname'):return
            from . import plush
            pos=shifted(tuple(map(float,o.owner['origin'].split())),off)
            east=o.owner.get('_east',False)
            for poly,key in plush.faces(east=east):
                for q,n,_,_ in uv.pieces(uv.clean(poly)):
                    axes=plush.project(q,key,n,(1,1),east=east)
                    tex=[[(uv.dot(a,v)+a[3]) for a in axes] for v in q]
                    self.face([tuple(u+v for u,v in zip(p,pos)) for p in q],n,key,tex,move)
            return
        if o.owner and o.owner.get('StartDisabled') and not move:return
        if source.collision_brush(o):
            quad=getattr(o,'quad',())
            self.collision.append([*shifted(o.b,shift),move,
                [shifted(p,off) for p in quad] if quad else None])
        if o.owner and o.owner.get('_detail')=='grille':
            from .security_grilles import geometry
            pos=shifted(tuple(map(float,o.owner['origin'].split())),off)
            for poly,key in geometry(o.owner['_station']):
                self.facet([tuple(a+b for a,b in zip(p,pos)) for p in poly],key,(0,0,0),move)
            return
        for p,n,m,fit in box_faces(o):
            uvs=((0,0),(1,0),(1,1),(0,1)) if fit else [
                (uv.dot(a,q)*.00390625,uv.dot(b,q)*.00390625) for q in p for a,b in
                [uv.basis(n)]]
            if fit and hasattr(o,'fitted_bounds'):
                i=next(j for j in range(6) if source.normal(j)==n)
                frames=list(source.axes(o.fitted_bounds,i,(1,1),'fit'))
                uvs=[tuple(uv.dot(axis,q)/scale+base for axis,base,scale in frames) for q in p]
            if m in ('xdu/arena_riser','xdu/arena_tread','xdu/scare_access_wing') or (o.mode=='channel' and n[2]>.9):
                i=o.mats.index(m)
                frames=list(source.axes(o.b,i,(1,1),source.step_mode(o,i,o.mode)))
                uvs=[tuple(uv.dot(axis,q)/scale+base for axis,base,scale in frames) for q in p]
            if o.mode=='bench' and n[2]>.9 and o.b[4]-o.b[1]>o.b[3]-o.b[0]:
                uvs=((1,0),(1,1),(0,1),(0,0))
            self.face([tuple(a+b for a,b in zip(v,off)) for v in p],n,m,uvs,move)
    def facet(self,q,k,off,move=''):
        key=source.mat(k)
        if key.startswith('tools/'):return
        poly=tuple((x+off[0],y+off[1],z) for x,y,z in q)
        for p,n,_,_ in uv.pieces(uv.clean(poly)):
            # The Source material is projected in pixels, including fixed
            # pixel strides on diagonal apartment wings and stadium sheets.
            # Only convert to normalized coordinates after that projection.
            dims=self.dims[key]
            axes=uv.project(p,key[4:],n,dims)
            tex=[[(uv.dot(a,v)+a[3])/size for a,size in zip(axes,dims)] for v in p]
            self.face(p,n,key,tex,move)
    def toilet_door(self,name,origin,off,yaw):
        # Original preview geometry, dimensions in the same hinge frame
        # as the in-game leaf. Collision rotates separately in walk.js.
        x,y,z=shifted(origin,off)
        self.wcDoors.append([name,x,y,z,-1 if name.endswith('_left') else 1,yaw])
        def stile(a,b,c,A,B,C,key,front=None):
            mats=[source.mat(key)]*6
            if front:mats[0]=mats[1]=source.mat(front)
            block=source.Brush((x+a,y+b,z+c,x+A,y+B,z+C),mats,'fit',False)
            for i,m in enumerate(mats):
                self.face(source.face(block.b,i),source.normal(i),m,
                          ((0,0),(1,0),(1,1),(0,1)),name)
        stile(-1.05,.52,.1,1.05,55.52,111.62,'wc_metal','d7_stall')
        for sign in (-1,1):
            def side(a,b,c,A,B,C,key):
                a,A=sorted((sign*a,sign*A))
                stile(a,b,c,A,B,C,key)
            side(1.05,45,39,1.55,50,52,'wc_metal')
            side(1.55,46,44,4.2,49,47,'iron')
            side(3.15,37,44.5,4.25,48,46.5,'silver')
            side(1.05,3,3,1.16,53,10,'wc_metal')
            for h in (10,54,98):side(1.05,.58,h,1.7,2.25,h+5,'iron')
    def campus_door(self,row,off):
        # A small original, articulated stand-in. Game model data is never
        # serialized into the walk-through. Widths and pivot are in world HU.
        name,X,Y,z,yaw,sign,w,h,style,opened=row
        x,y,z=shifted((X,Y,z),off)
        self.campusDoors.append([name,x,y,z,yaw,sign,w,h,style,opened])
        c,s=((1,0),(0,1),(-1,0),(0,-1))[yaw//90]
        def panel(a,b,k,A,B,K,mat,front=''):
            for i in range(6):
                n,u,v=source.normal(i)
                pts=source.face((a,b,k,A,B,K),i)
                self.face([(x+c*dx-s*dy,y+s*dx+c*dy,z+dz) for dx,dy,dz in pts],
                          (c*n-s*u,s*n+c*u,v),front if i<2 and front else mat,
                          ((0,0),(1,0),(1,1),(0,1)),name)
        cut=style in ('glass','vision')
        edge={'glass':'dw_alu','vision':'wc_metal','service':'iron','oak':'wr_oak'}[style]
        top=h-.45
        if cut:
            left,right,base,high=(4,w-6,17,top-6) if style=='glass' else (w-23,w-8,57,top-10)
            panel(-1.15,.5,.35,1.15,left,top,edge)
            panel(-1.15,right,.35,1.15,w-.48,top,edge)
            panel(-1.15,left,.35,1.15,right,base,edge)
            panel(-1.15,left,high,1.15,right,top,edge)
            panel(-.38,left,base,.38,right,high,'wc_smoke')
            for signface in (-1,1):
                a,A=sorted((.38*signface,1.13*signface))
                for u,U in ((left,left+1.0),(right-1.0,right)):
                    panel(a,u,base,A,U,high,'iron')
                for k in (base,high-1):
                    panel(a,left+1,k,A,right-1,k+1,'iron')
            if style=='glass':
                for d in (-1,1):
                    a,A=sorted((.38*d,1.15*d))
                    panel(a,left,43,A,right,48,edge)
        else:
            panel(-1.15,.5,.35,1.15,w-.48,top,edge,'wr_oak' if style=='oak' else 'wr_zinc')
        for side in (-1,1):
            def fitting(a,b,T,A,B,U,m):
                a,A=sorted((side*a,side*A))
                panel(a,b,T,A,B,U,m)
            if style=='oak':
                for L,H in [(14,39),(55,top-8)]:
                    fitting(1.15,6,L,1.4,w-6,H,'dw_bronze')
                    fitting(1.4,7,L+1,1.55,w-7,H-1,'wr_oak')
                    fitting(1.55,9,L+3,1.94,w-9,H-3,'wr_oak')
            fitting(1.15,2,2,1.31,w-2,9,'wc_metal')
            if style=='glass':
                for k in (33,63):fitting(1.15,w-5,k,4,w-3,k+2,'silver')
                fitting(3.88,w-5,32,5,w-3,66,'silver')
            else:
                fitting(1.15,w-10,39,1.6,w-5,53,'iron')
                fitting(1.6,w-9,44,4,w-6,47,'wc_metal')
                fitting(3.4,w-17,44,4.3,w-7,46,'silver')
            for height in (12,top-15):
                fitting(1.15,.5,height,1.67,2.8,height+6,'iron')
    def prepare(self,s,addon=False):
        # Draw the same cut and collision field we compiled. Free survey mode
        # still uses the uninterrupted master atlas. Mixing these two worlds
        # caused mismatched windows, ghost furniture, and duplicate alarms.
        ox,oy=s.campus_origin if addon else (0,0)
        self.water={} if addon else getattr(s,'survey_water',{})
        off=(ox,oy,0)
        self.wcDoors=[]
        self.campusDoors=[]
        self.rescueDoors=[]
        self.checkpointDoors=[]
        for row in getattr(s,'campus_doors',()):
            self.campus_door(row,off)
        for name,hinge,yaw in getattr(s,'wc707',()):
            assert yaw in (0,180)
            self.toilet_door(name,hinge,off,yaw)
        for o in s.boxes:
            if outside(o):self.box(o,off)
        for group,tier,q,m in s.surfaces:
            if tier!=-1:self.facet(q,m,off)
        for q,m in curves.steps(s):self.facet(q,m,off)
        if not addon:
            for q,m in grass(s):self.facet(q,m,off)
        for p in (*getattr(s,'bay_props',()),*getattr(s,'fitting_props',())):
            x,y,z=p['origin']
            self.props.append([Path(p['model']).stem,short(x+ox),short(y+oy),short(z),p['yaw'],1])
        for p in s.props:
            if p.get('_tier')==-1:continue
            row=propview.instance(p)
            if row and row[0]!='glass':
                row[1]+=ox;row[2]+=oy
                self.props.append([row[0],*map(short,row[1:])])
        if addon:
            if hasattr(s,'reading_risk'):
                from .encounters import optics_preview
                for poly,key in optics_preview(s):self.facet(poly,key,off)
            from . import preview_supply
            for poly,key in preview_supply.faces(s):self.facet(poly,key,off)
            if hasattr(s,'reserve_box'):
                from .emergency_kit import display_items
                for poly,key in display_items(s):self.facet(poly,key,off)
            for bounds in s.car_hulls:self.collision.append([*shifted(bounds,off+off),'',None])
            for x,y,z,yaw in s.alarm_slots.values():
                self.props.append(['alarmcar',*shifted((x,y,z),off),yaw,1])
            from . import preview_doors
            preview_doors.install(self,s,off)
            if s.chapter==15:
                # The game's closing shot lifts the truck as a dynamic
                # entity. Keep it parked as the meeting point in the tour.
                self.props.append(['supplyhumvee',*shifted(s.scavenge['truck'],off),s.scavenge['truck_yaw'],1])
                self.props.append(['generator',*shifted(s.scavenge['generator'],off),0,1])
                self.props.append(['fieldRelay',*shifted(s.scavenge['radio'],off),0,1])
        return self
    def bytes(self):
        blocks=[];ivert=idx=0
        va=array.array('f');ia=array.array('I')
        for key,(verts,inds) in sorted(self.data.items()):
            mat=np.asarray(verts).reshape(-1,11)[:,:3]
            lo=mat.min(axis=0);hi=mat.max(axis=0)
            p=0.5*(lo+hi);radius=math.ceil(np.linalg.norm(p-lo))
            blocks.append([*map(short,p),radius,idx,len(inds),int(key[2]),key[3]])
            va.extend(verts);ia.frombytes((np.asarray(inds)+ivert).astype(np.uint32).tobytes())
            idx+=len(inds);ivert+=len(verts)//11
        info=compact(dict(parts=blocks,collide=self.collision,props=self.props,faces=self.count,
                          wcDoors=getattr(self,'wcDoors',[]),campusDoors=getattr(self,'campusDoors',[]),
                          rescueDoors=getattr(self,'rescueDoors',[]),
                          checkpointDoors=getattr(self,'checkpointDoors',[]),
                          **getattr(self,'water',{}))).encode('utf8')
        return raw(struct.pack('<III',len(va),len(ia),len(info))+va.tobytes()+ia.tobytes()+info)

def cpoint(p,offset):
    if len(p)==2:p=(*p,0)
    return shifted(p,offset)
def overlay(s):
    offset=(*s.campus_origin,0)
    p=lambda point:cpoint(point,offset)
    tasks=[dict(text=t['label'],hint=t['hint'],pos=p(t['pos']),radius=t['radius'],act=t['act'],
                panel=p(t['panel']) if t['panel'] else None) for t in s.tasks]
    for t,a in zip(tasks,s.anchors[1:]):t['step']=int(a)
    out=dict(index=s.chapter,number=s.ch.number,sectors=list(s.ch.sectors),
          name=s.ch.title,start=p(s.course[0]),end=p(s.course[-1]),
          angle=s.incoming['ports'][1][2] if s.incoming else 173,
          tasks=tasks,route=[p(pt) for pt in s.course],anchors=list(map(int,s.anchors)),length=sum(s.distances),
          alarms=[p((x,y,z)) for x,y,z,yaw in s.alarm_slots.values()],
          stores=[p(t['pos']) for t in s.stores if not t.get('discovery')],rescues=[p(d['entry']) for d in s.rescues],
          shelters=[[*p(port[:2])[:2],port[2],r['entering']] for r in s.rooms.values()
                    for port in (r['ports'][int(not r['entering'])],)],
          lights=[[*p((x,y,z)),*c,r] for x,y,z,c,r in s.pools if any(hypot(x-t['pos'][0],y-t['pos'][1])<98 for t in s.tasks)])
    from .scenario import REQUIRED
    from . import encounters,mission_focus,room_tour
    out['roomViews']=room_tour.views(s)
    out['objectives']={k:v for (n,k),v in mission_focus.OBJECTIVES.items() if n==s.chapter}
    out['required']=[j for j,t in enumerate(tasks) if t['act'] in REQUIRED]
    from . import direct, signchart
    out['guidance']=signchart._NOTES[s.chapter]
    out['optional']=s.optional
    if hasattr(s,'location'):
        titles,zones=s.location
        out['areas']=titles
        out['zones']=[[*p((x,y))[:2],*p((u,v))[:2],lo,hi,i] for x,y,u,v,lo,hi,i in zones]
        out['framePoints']=s.print_limits
    if getattr(s,'mural',None):out['mural']={k:p(s.mural[k]) for k in ('wall','view')}
    if s.chapter==11:out['aidbox']={k:p(v) for k,v in s.aidbox.items()}
    for attr,tag in (('access','access'),('first_gate','firstGate')):
        d=getattr(s,attr,None)
        if d:out[tag]=dict(pos=p(d['pos']),stand=p(d['stand']),lane=p(d['lane']))
    if s.chapter==9:
        from . import clock_cut
        epicentres={e['targetname']:p(tuple(map(float,e['origin'].split())))
                    for e in s.entities if e.get('targetname','').startswith('xd_boom')}
        shot=lambda q:cpoint(q,(*[a+b for a,b in zip(s.campus_origin,s.site_offset)],0))
        out['cut']=dict(shots=[[start,duration,fov,shot(a),shot(b),shot(c),shot(d)]
                    for start,duration,fov,(a,b),(c,d) in clock_cut.SHOTS],
                    blasts=[[t,epicentres['xd_boom'+str(i)],size] for i,(t,size) in
                            enumerate(zip(clock_cut.BLASTS,(83,94,96,59)))],
                    burn=clock_cut.BURN,duration=clock_cut.DEFEAT)
    for key in ('mail','roo','paper'):
        if hasattr(s,key):out[key]=p(getattr(s,key))
    out['boards']=[dict(at=p(r['at']),face=r['face']) for r in getattr(s,'boards',())]
    bonus=[]
    for obj in s.boxes:
        if not obj.owner:continue
        tag=obj.owner.get('targetname')
        if tag in ('egg_reader','egg_bell'):
            bonus.append(dict(tag=tag,pos=p(tuple(map(float,obj.owner['origin'].split())))))
    out['bonus']=bonus
    if hasattr(s,'street_alarm'):
        a=s.street_alarm
        def shifted_rect(key):
            x,y,u,v=a[key]
            return [x+offset[0],y+offset[1],u+offset[0],v+offset[1]]
        out['street']=dict(pos=p(a['pos']),stand=p(a['stand']),duration=encounters.LIMIT,
                           **{k:shifted_rect(k) for k in ('entry','bend','out')})
    if hasattr(s,'reading_risk'):
        out['stacks']={k:p(v) for k,v in s.reading_risk.items()}
    if hasattr(s,'reprint'):
        out['printer']=dict(pos=p(s.reprint['button']),at=p(s.reprint['stand']))
    if hasattr(s,'reserve_box'):
        a=s.reserve_box
        out['cabinet']=dict(pos=p(a['switch']),at=p(a['stand']),note=p(a['note']))
    out['basement']=[[l+offset[0],b+offset[1],r+offset[0],t+offset[1],z] for l,b,r,t,z in s.depressions]
    if getattr(s,'swim_ladders',None):
        from .basins import MAIN,CLASS
        out['ladders']=[[x+offset[0],y+offset[1],k,b,d] for x,y,k,b,d in s.swim_ladders]
        out['wet']=[[*q[:4],q[5],q[6],'xd_pool_'+name] for q,name in ((MAIN,'main'),(CLASS,'practice'))]
    if getattr(s,'west_ladders',None):
        out['ladders']=[[x+offset[0],y+offset[1],k,b,d,1] for x,y,k,b,d in s.west_ladders]
        out['wet']=[]
    out['bounds']=[n+offset[i%2] for i,n in enumerate(s.bounds)]
    if s.chapter==15:
        f=s.scavenge
        out['fuel']=dict(receiver=p(f['radio']),port=p(f['nozzle']),exit=p(s.end),
                    boarding=[[*p(box[:3]),*p(box[3:])] for box in f['boarding']],
                    homes=[p(v) for v in f['cans']],labels=f['labels'],need=f['need'],pour=f['pour'])
    return out

def lightmap(a):
    # Sparse volume. Distinct light values for underground spaces and high
    # floors. No visible light sources have to be baked into the texture.
    vol=np.zeros((11,540,450,3),dtype='float32')
    steps=128
    base=-4096,-15360
    for x,y,z,c,r in a.pools:
        i=(x-base[0])/steps-.5;j=(y-base[1])/steps-.5;k=(z+95)/158+.5
        ax=int(math.ceil(r/steps))+1
        b=max(0,int(j)-ax);t=min(vol.shape[1],int(j)+ax+1)
        l=max(0,int(i)-ax);u=min(vol.shape[2],int(i)+ax+1)
        if b>=t or l>=u:continue
        ds=(np.arange(b,t)[:,None]-j)**2+(np.arange(l,u)[None,:]-i)**2
        w=np.maximum(1-np.sqrt(ds)*steps/(r+54),0)**1.7
        for floor in (int(k)-1,int(k),int(k)+1):
            if floor<0 or floor>=len(vol):continue
            vol[floor,b:t,l:u]+=np.asarray(c)*w[:,:,None]*max(.0,1-abs(k-floor)*.85)
    return raw(np.minimum(vol*1.66,255).astype('uint8').tobytes())

def survey_pools(s):
    """Refit the four wells for free walking, without importing chapter props.

    Locker fronts, lights and the lifeguard chair share the indoor hall's
    original authoring frame. Work on detached copies of just these two
    groups. Animated water and lane floats stay on the original atlas.
    """
    if hasattr(s,'survey_water'):return
    from . import basins,swim_depth,outdoor_pool
    from .legacy import shifted as move_box,shifted_poly,shifted_prop
    from .world import Atlas
    local=Atlas()
    x,y=s.cores['swim'][:2]
    ox,oy=local.campus_origin=(x-1040,y+3648)
    local.cores['swim']=(x-ox,y-oy,*s.cores['swim'][2:])
    groups={'swim','twin_pools'}
    def include(o):return o.group in groups and not o.owner
    local.boxes=[move_box(o,-ox,-oy) for o in s.boxes if include(o)]
    local.props=[shifted_prop(p,-ox,-oy) for p in s.props if p.get('_group') in groups]
    from .chapters import SECTORS
    local.chapter=2
    local.ch=SECTORS[1]
    swim_depth.install(local)
    local.chapter=15
    local.ch=SECTORS[14]
    swim_depth.install(local)
    outdoor_pool.install(local)
    assert len(local.swim_ladders)==4 and len(local.west_ladders)==8
    s.boxes[:]=[o for o in s.boxes if not include(o)]
    # The viewer climbs using the ladder coordinates, not invisible
    # func_simpleladder brushes. Do not export any scripted entities.
    s.boxes.extend(move_box(o,ox,oy) for o in local.boxes if not o.owner)
    s.props[:]=[p for p in s.props if p.get('_group') not in groups]
    s.props.extend(shifted_prop(p,ox,oy) for p in local.props)
    s.surfaces.extend((g,k,shifted_poly(q,ox,oy),m) for g,k,q,m in local.surfaces)
    s.pools.extend((a+ox,b+oy,*rest) for a,b,*rest in local.pools)
    s.survey_water=dict(
        ladders=[[a+ox,b+oy,*rest] for a,b,*rest in local.swim_ladders]+
                [[a+ox,b+oy,*rest,1] for a,b,*rest in local.west_ladders],
        wet=[[*q[:4],q[5],q[6],'xd_pool_'+name] for q,name in
             ((basins.MAIN,'main'),(basins.CLASS,'practice'))])

def survey_details(s):
    """The uncut scene has no chapter number, quest or release triggers."""
    if hasattr(s,'chapter'):return
    from . import room707_depth,entry_works,ht_passage,dial_depth
    dial_depth.install(s)
    ht_passage.install(s)
    room707_depth.install(s,survey=True)
    from . import south707
    south707.install(s,survey=True)
    from . import south_court
    south_court.install(s,survey=True)
    entry_works.install(s)
    survey_pools(s)

def survey_doors(s,layers):
    """Copy registered, usable openings into the uncut preview.

    A shutter that exists solely to close off the back of a particular
    chapter has no place on the survey. The survey also retains a handful
    of older walls, so require an actual, unobstructed cut at the doorway.
    """
    if hasattr(s,'campus_doors') or not layers:return
    import shapely
    from .legacy import shifted
    occupied=[o.b for o in s.boxes if source.SKY not in o.mats and o.tier!=-1
              and source.collision_brush(o) and not o.owner]
    tree=shapely.STRtree([shapely.box(a,b,c,d) for a,b,_,c,d,_ in occupied])
    s.campus_doors=[]
    registered=set()
    for ox,oy,openings,parts,doors in layers:
        valid=set()
        for name,(_,x,y,base),role,kind,walk,v,cut in openings:
            if kind=='shutter':continue
            x+=ox;y+=oy
            a,b,m,z,h,l,r,H=cut
            u=(l+r)*.5
            X,Y=(x+m,y+u) if v else (x+u,y+m)
            if (x,y,z) in registered:continue
            if any(occupied[j][5]>z+17 and occupied[j][2]<z+75
                   for j in tree.query(shapely.box(X-15.9,Y-15.9,X+15.9,Y+15.9))):continue
            registered.add((x,y,z))
            valid.add(name)
        s.boxes.extend(shifted(o,ox,oy) for o in parts if o.portal in valid)
        s.campus_doors.extend((name,x+ox,y+oy,*rest) for name,x,y,*rest in doors if name[:-1] in valid)


def prepare(s,small=False,layers=None):
    WORK.mkdir(exist_ok=True,parents=True)
    survey_details(s)
    survey_doors(s,layers)
    if not small:
        from . import windows,fittings
        windows.install(s,free=True)
        fittings.install(s,free=True)
    keys,images=textures()
    header=compact(images)
    if small and (WORK/'texture.json').exists():assert header==(WORK/'texture.json').read_text('utf8')
    if not small:
        (WORK/'texture.json').write_text(header,'utf8')
        table,buf=texture_archive(images)
        (WORK/'art').write_bytes(buf)
        (WORK/'tex').write_text(compact(table),'utf8')
        (WORK/'light').write_bytes(lightmap(s))
        begin=time.time()
        v=Mesh(keys).prepare(s)
        (WORK/'scene0').write_bytes(v.bytes())
        print('campus',len(v.props),len(v.collision),v.count,round(time.time()-begin,1),flush=True)
        if not (WORK/'chart.webp').exists() or (WORK/'chart.webp').stat().st_mtime<Path(campus_chart.__file__).stat().st_mtime:
            info=campus_chart.render(s,WORK/'chart.webp')
            (WORK/'chart_info').write_text(compact(info),'utf8')
        del v
    return keys

def write(s,scenes,small=False):
    from . import clinic_floors
    clinic_floors.install(s)
    from . import office_floors
    office_floors.install(s)
    keys,_=textures()
    overview=[];layers=[];shapes=set();hardware=set()
    for a in scenes:
        if not small and hasattr(a,'portal_results'):
            layers.append((*a.campus_origin,a.portal_results,[o for o in a.boxes if hasattr(o,'portal')],a.campus_doors))
        overview.append(overlay(a))
        shapes.update(p['frame'] for p in getattr(a,'bay_props',()))
        hardware.update(p['frame'] for p in getattr(a,'fitting_props',()))
        buf=Mesh(keys).prepare(a,True)
        (WORK/f'scene{a.chapter}').write_bytes(buf.bytes())
    prepare(s,small,layers)
    from . import window_frames as frames
    shapes.update(p['frame'] for p in getattr(s,'bay_props',()))
    catalog={frames.key(t):frames.parts(t) for t in sorted(shapes)}
    hardware.update(p['frame'] for p in getattr(s,'fitting_props',()))
    for spec in sorted(hardware):
        catalog[frames.key(spec)]=[[c,*[round(v*1000) for point in q for v in point]]
                                   for q,c in frames.quads(spec)]
    if small and (WORK/'window_set').is_file():
        catalog.update(json.loads((WORK/'window_set').read_text('utf8')))
    (WORK/'window_set').write_text(compact(catalog),'utf8')
    (WORK/'route').write_text(compact(overview),'utf8')
    from .names import display,SEARCH
    places=[(display(p[0]),*p[1:],*([0] if len(p)==4 else [])) for p in s.points]
    (WORK/'aliases').write_text(compact(SEARCH),'utf8')
    (WORK/'places').write_text(compact(places),'utf8')
    (WORK/'basement').write_text(compact(s.depressions),'utf8')
    print('ready',len(overview),flush=True)

def player_code():
    from . import watch
    return ((HERE/'walk.js').read_text('utf8')
            .replace('Number("@@PAPER_SECONDS@@")', str(watch.DURATION))
            .replace('@@PAPER_TIME@@',watch.DURATION_TEXT))

def page(dest):
    template=(HERE/'walk.html').read_text('utf8')
    im=Image.open(assets.KEY_ART).convert('RGB')
    img=BytesIO();im.save(img,format='WEBP',quality=92)
    data=[('art',(WORK/'art').read_bytes()),('light',(WORK/'light').read_bytes())]+[
           ('scene'+str(i),(WORK/('scene'+str(i))).read_bytes()) for i in (0,*chapters.IDS)]
    info={k:json.loads((WORK/k).read_text('utf8')) for k in ('chart_info','route','places','aliases','basement','tex')}
    from . import window_frames as frames
    info['joinery']=json.loads((WORK/'window_set').read_text('utf8'))
    from . import ironwork
    info['finishes']=[(r<<16)+(g<<8)+b for r,g,b in ironwork.PAINTS]
    info['vistas']=json.loads((HERE/'vistas.json').read_text('utf8'))
    # All site bookmarks are part of the free survey. Chapter coordinates
    # are intentionally not used here, even for compulsory objectives.
    registry=json.loads((ROOT/'docs'/'校图楼位.json').read_text('utf8'))['places']
    assert [p['id'] for p in registry] == list(range(len(registry)))
    info['survey']=[[p['name'], *xy(*p['xy'])] for p in registry]
    values=dict(CONTENT=compact(info),
                CHART=imagebytes((WORK/'chart.webp').read_bytes()),COVER=imagebytes(img.getvalue()),
                PROPS=(HERE.parent/'preview_props.js').read_text('utf8'),ENGINE=(HERE/'renderer.js').read_text('utf8')+'\n'+(HERE/'clock_view.js').read_text('utf8'),
                APP=player_code(),CSS=(HERE/'walk.css').read_text('utf8'))
    values['DATA']='\n'.join(f'<script type="application/octet-stream" id="{id}">{en(blob)}</script>' for id,blob in data)
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(re.sub(r'@@([A-Z]+)@@',lambda m:values[m.group(1)],template),encoding='utf8')
    print(dest,dest.stat().st_size,flush=True)


def routebook(dest,version=None):
    """A read-only chart for players who have the game running. No GPU scene."""
    from .missions import VERSION
    if version is None:version=VERSION
    template=(HERE/'walk.html').read_text('utf8')
    app=player_code()
    js=(HERE/'renderer.js').read_text('utf8').split('function bytes(')[0]
    js+=app[:app.index('function start()')-6]
    js+="""
    function beginBook(){
      mapOnly=true;
      document.title='战役路线  """+version+"""　|　西电 · 失联';
      $("loading").hidden=$("hud").hidden=$("world").hidden=$("shade").hidden=true;
      mapControls();openMap();$("centre").hidden=true;
      $("tips").textContent="点击站点查看说明　·　滚轮缩放　·　拖动平移";
      $("headTag").textContent="西电 · 失联　/　"""+version+"""";
      $("query").placeholder="搜索楼名、房间或楼层";
      window.addEventListener("resize",()=>{mapSize();mapDraw();});
      window.addEventListener("keydown",e=>{
        if(e.target===$("query"))return;
        if(e.key==='Escape')fitAll();
        if(!mapState.tab)return;
        if(["ArrowLeft","ArrowRight"].includes(e.key)){
          const i=routeByIndex.get(mapState.select).number-1;
          selectSite(db.route[clamp(i+(e.key==="ArrowLeft"?-1:1),0,db.route.length-1)].index);
          $("choices").querySelector(".active")?.scrollIntoView({block:"nearest"});
        }
      });
      function jump(){
        const [n,m]=location.hash.slice(1).split("-").map(Number);
        const ch=routeByIndex.get(n);
        if(ch){
          mapState.tab=1;catalog();selectSite(ch.index);
          $("choices").querySelector(".active")?.scrollIntoView({block:"nearest"});
          const key=location.hash.split("-")[1];
          if(ch.fuel&&/^(radio|pour|out|can(?:[1-9]|1[0-3]))$/.test(key))fuelFocus(ch,key);
          else if(m&&ch.tasks[m-1])showDetail(m-1);
        }
      }
      window.addEventListener("hashchange",jump);jump();
    }
    $("guideImage").decode().then(beginBook);
    """
    src=template.replace('<small>西电 · 失联　 /　长安校区','<small id="headTag">西电 · 失联　 /　长安校区')
    values=dict(CONTENT=compact({k:json.loads((WORK/k).read_text('utf8')) for k in ('chart_info','route','places','aliases')}),
                CHART=imagebytes((WORK/'chart.webp').read_bytes()),COVER='',PROPS='',DATA='',
                ENGINE='',APP=js,CSS=(HERE/'walk.css').read_text('utf8'))
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(re.sub(r'@@([A-Z]+)@@',lambda m:values[m.group(1)],src),encoding='utf8')
    print(dest,dest.stat().st_size,flush=True)


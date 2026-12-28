"""Register separate hardware models on the same surface used by the BSP.

Keep all interaction, bullet collision and moving leaves on the authored
entities. Bookcases, intercoms and shutters are architectural dressing.
"""
from collections import Counter
import math
import shapely as geo
import numpy as np
from source import normal,SKY
from . import uv,ironwork,window_frames as win
from . import fitting_doors,fitting_controls,fitting_rollers

RECIPES={}
for book in (fitting_doors,fitting_controls,fitting_rollers):
    for key,size in book.SHAPES.items():
        assert key not in RECIPES
        RECIPES[key]=size,book.draw

ANGLE=(-90,90,0,180)


def _screens(s):
    return [(m,x,y,z,h) for _,m,x,y,z,h,rich in getattr(s,'frontage_report',{}).get('openings',())
            if rich and m in RECIPES]


def _axial(s,free):
    screens=_screens(s)
    solids=np.asarray([o.b for o in s.boxes if not hasattr(o,'quad')
                       and not (o.owner and o.owner.get('classname','').startswith('trigger'))
                       and not (free and o.tier==-1) and any(k.startswith('xdu/') for k in o.mats)],float)
    tree=geo.STRtree(geo.box(*solids[:,[0,1,3,4]].T))
    for wi,o in enumerate(s.boxes):
        if (o.mode!='fit' or o.owner or (free and o.tier==-1)
                or (o.group=='scenario' and 'xdu/sh_breaker' not in o.mats)
                or hasattr(o,'quad') or SKY in o.mats):continue
        for i,mat in enumerate(o.mats[:4]):
            m=mat.removeprefix('xdu/')
            if m not in RECIPES:continue
            zero=i//2
            a=1-zero
            base=getattr(o,'fitted_bounds',o.b)
            start,end=base[a],base[a+3]
            z,h=base[2],base[5]
            plane=o.b[zero+3*(i%2)]
            w,H=round(end-start,4),round(h-z,4)
            if w<6 or H<7:continue
            if (plane!=base[zero+3*(i%2)] or o.b[a]>start+.01 or o.b[a+3]<end-.01 or
                    o.b[2]>z+.01 or o.b[5]<h-.01):continue
            centre=(start+end)/2
            x,y=(centre,plane) if zero else (plane,centre)
            nx,ny,_=normal(i)
            px,py=x+nx*1.5,y+ny*1.5
            lo=min(plane,plane+(nx+ny)*1.6);hi=max(plane,plane+(nx+ny)*1.6)
            near=tree.query(geo.box(px-4-abs(ny)*w/2,py-4-abs(nx)*w/2,
                                    px+4+abs(ny)*w/2,py+4+abs(nx)*w/2))
            covered=False
            for j in near:
                q=solids[j]
                if q[zero]>=hi-.03 or q[zero+3]<=lo+.03:continue
                span=min(q[a+3],end)-max(q[a],start)
                depth=min(q[5],h)-max(q[2],z)
                if span>.9*w and depth>.87*H:
                    covered=True;break
                if (m.startswith('lv_cubby') and span>.72*w and 0<q[5]-q[2]<=3.1
                    and q[zero+3]-q[zero]>=4.8 and 6.8<=h-q[5]<=15.3):
                    covered=True;break
            if covered:continue
            lined=any(m==k and abs(x-X)<=4 and abs(y-Y)<=4 and z<=low<h
                      for k,X,Y,low,_ in screens)
            if lined and m in ('so_unit','ws_hangar','ws_recess'):continue
            variant=0
            if m=='sh_roller' and (w,H)==(70,112) and o.group.startswith('xd_shelter_'):
                idx=int(o.group.split('_')[-1])
                room=s.rooms[idx]
                X,Y=room['center']
                if (X-x)*nx+(Y-y)*ny>0:variant=1+(idx-1)%3
            if m=='shutters' and (lined or o.group=='door_joinery' or getattr(o,'wing',False)):variant=1
            if m.startswith('nt_keys') and i==2 and abs(plane+3033)<=2:variant=1
            yield m,w,H,variant,(x,y,(h+z)/2),ANGLE[i],wi,i


def _diagonal(s,free):
    # On the perimeter the residential retail fronts rotate with the
    # surveyed road. Respect the projected UV repeat across each segment.
    for k,(g,t,q,m) in enumerate(s.surfaces):
        if m not in RECIPES or not m.startswith('rs_') or (free and t==-1) or len(q)!=4:continue
        geom=uv.frame(q)
        if geom is None:continue
        n,d,area=geom
        if abs(n[2])>1.e-6:continue
        u,_=uv.basis(n)
        pts=[uv.dot(p,u) for p in q]
        l,r=min(pts),max(pts)
        z,h=min(p[2] for p in q),max(p[2] for p in q)
        if h-z<24 or r-l<20 or abs((r-l)*(h-z)-area)>1:continue
        num=max(1,round((r-l)/uv.PANELS[m]))
        w=(r-l)/num
        if w<37:continue
        yaw=math.degrees(math.atan2(u[1],u[0]))
        for j in range(num):
            pos=l+(j+.5)*w
            c=(pos*u[0]+n[0]*d,pos*u[1]+n[1]*d,(z+h)/2)
            yield m,round(w,3),round(h-z,3),0,c,yaw,-k-1,-1


def install(s,free=False):
    if hasattr(s,'fitting_props'):return
    rows=s.fitting_props=[]
    seen=set()
    for source in (_axial,_diagonal):
        for m,w,h,v,at,yaw,wi,side in source(s,free):
            spec=('mount',m,float(w),float(h),int(v))
            if not free and win.key(spec) not in win.available():continue
            box=ironwork.bounds(spec)
            if box is None:continue
            mark=(*[round(q,3) for q in at],round(yaw,3))
            if mark in seen:continue
            seen.add(mark)
            rows.append(dict(kind='fitting',origin=at,frame=spec,model=win.DIR+win.key(spec)+'.mdl',
                             yaw=yaw,side=side,wall=wi))
    s.fitting_report=dict(placed=len(rows),types=dict(Counter(p['frame'][1] for p in rows)),
                          checkpoint_locks=sum(p['frame'][1]=='sh_roller' and p['frame'][4]>0 for p in rows))

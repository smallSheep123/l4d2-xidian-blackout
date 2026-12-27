"""Refit Haitang dining hall between its two neighbours.

The old local +X axis becomes campus north. Apply after Haitang 18 has
positioned the courtyard camera and before props are sorted into streams.
"""
from source import HIDE, vec


def apply(s):
    from campus import xy
    slot=next(i for i,b in enumerate(s.buildings) if b[0]=='hc')
    _,ox,oy,w,d=s.buildings[slot]
    x,y=xy(296,952)
    length=1344
    if (ox,oy,w,d)==(x,y,947,length):
        return
    assert (ox,oy)==xy(296,947) and (w,d)==(1690,947)
    # Includes both entrance canopies and the north-side supply tables.
    # The separate water room and the new north wing are outside this box.
    def local(a,b):
        return abs(a-ox)<=870 and -645<=b-oy<=665

    def longitudinal(u):
        return round(u*length/w)

    def turn(a,b):
        return x-(b-oy),y+longitudinal(a-ox)

    def rect(a,b,c,e):
        l,v=turn(a,e)
        r,t=turn(c,b)
        return l,v,r,t

    def furniture(u):
        # Fixed-size stock folding tables are joined end to end. Move the
        # rows as units so their tops, chairs and collision hulls stay aligned.
        if abs(u)<450:
            return u
        return u+(longitudinal(697)-697)*(1 if u>0 else -1)

    for o in s.boxes:
        l,b,z,r,t,h=o.b
        if not (local(l,b) and local(r,t)) or z<0:
            continue
        a,v,c,e=rect(l,b,r,t)
        # The two middle ceiling runners previously sat inside the outer
        # edges of the stair wells. Put them above the central landing.
        if (z,h,b-oy,t-oy)==(173,181,-358,443) and abs(l+r-2*ox)==418:
            mid=y+(123 if l>ox else -123)
            v,e=mid-3,mid+3
        if z==206 and h==236 and o.mats[0]==HIDE and 60<b-oy<80:
            v,e=y+furniture(l-ox),y+furniture(r-ox)
        if v==e:e+=1
        o.b=(a,v,z,c,e,h)
        # -X,+X,-Y,+Y face order. Floor and ceiling normals stay vertical.
        o.mats=[o.mats[i] for i in (3,2,0,1,4,5)]
        for i in (4,5):
            if o.mats[i]=='xdu/tube':o.mats[i]='xdu/tube__v'
            elif o.mats[i]=='xdu/tube__v':o.mats[i]='xdu/tube'

    for p in s.props:
        a,b,z=p['origin']
        if not local(a,b):
            continue
        A,B=turn(a,b)
        if 206<=z<=241 and 45<=b-oy<=177:
            B=y+furniture(a-ox)
        p['origin']=[A,B,z]
        p['yaw']=(p['yaw']+90)%360
    for e in s.entities:
        a,b,z=map(float,e.get('origin','0 0 0').split())
        if not local(a,b):
            continue
        e['origin']=vec((*turn(a,b),z))
        if 'angles' in e:
            pitch,yaw,roll=map(float,e['angles'].split())
            e['angles']=vec((pitch,(yaw+90)%360,roll))

    for pool in (s.pools,s.gallery_lights):
        for i,(a,b,*other) in enumerate(pool):
            if local(a,b):pool[i]=(*turn(a,b),*other)
    for data in (s.waypoints,s.labels,s.points):
        for i,(name,a,b,*other) in enumerate(data):
            if not name.startswith('海棠餐厅'):
                continue
            if data is s.points:
                other[0]=(other[0]+90)%360
                name=name.replace('南侧门廊','东侧门廊').replace('一层横向通道','一层南北通道')
            data[i]=(name,*turn(a,b),*other)

    floor=next(f for f in s.upper if f['z']==206 and local(*f['bounds'][:2]))
    floor['bounds']=rect(*floor['bounds'])
    # Both flights keep their full run and rise. Compute clear width at
    # the riser edges rather than shrinking the physical tread length.
    for i,(a,b,dx,dy,width,n,run,rise) in enumerate(floor['stairs']):
        assert (dx,dy)==(0,1)
        width=longitudinal(a-ox+width//2)-longitudinal(a-ox-width//2)
        floor['stairs'][i]=(*turn(a,b),-dy,dx,width,n,run,rise)
    # active is a slice of route and shares the same goal objects. The
    # chapter starts, exits, finale and escape in navconfig are elsewhere.
    for stage in s.route:
        for goal in stage['goals']:
            if goal['code']=='hc4':
                for kind in ('pos','second'):
                    a,b,z=goal[kind]
                    goal[kind]=[*turn(a,b),z]
    s.buildings[slot]=('hc',x,y,d,length)

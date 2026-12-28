"""One continuous drawn itinerary, with separate inbound/outbound flights.

The table contains advice on which corridor reaches each floor. No listed
portal, staircase tread or lift is a trigger. Official Director flow uses
the full, bidirectional walkable graph, including both staircases.
"""
from math import dist
import numpy as np
from scipy.spatial import cKDTree
from .world import xy

# Each landmark has a true position in the scene (for free exploration,
# room tone and the 3D preview). A shortcut can take us past it at grade.
# Never move a use target to a nearby hall or make the detour a prerequisite.
# Values replace the walk to this *optional* landmark, not its map position.
BYPASS={
 2:{0:((911,392,6),),3:((919.79,249.96,5),)},
 3:{0:((708.8,433.6,5),)},
 4:{0:(),2:()},
 6:{1:((96,512,4),(104,531,5),(42,576,5),(85,583,6))},
 7:{1:((214.29,647,6),(306,618,6)),2:()},
 8:{0:((198,647,6),(214.29,647,6),(306,618,6),(394,551,6),),1:((435.5,551,4),)},
 9:{0:((499,660,5),)},
 10:{0:((776.44,735.25,6),(794.0,752.65,3))},
 14:{1:('sw',),2:()}
}
# x,y in survey coordinates; z in Source units. The last leg leads to
# the checkpoint. These breadcrumbs are never server-side triggers.
VIA={
 1:{0:((962,614,0),(944,610,5),(917,608,5),(908,610,5))},
 2:{2:((891.9583,280.0833,5),(920.5417,279.3333,5),(937.9583,278.125,5),(939,280,-175))},
 3:{0:((914.375,226,5),(891.9,226,5),(780.75,230.04,5),(733,428,5)),1:((668.479,427.958,6),(668.479,439.271,6)),2:((673.99,416.95,6),(673.99,412.5,5))},
 5:{3:((317.5,306,6),)},
 9:{1:((499,722,4),(499,764,3),(523,764,3)),2:((537,742,4),(538,720,4),(567,679,4)),6:((711.625,676.625,5),)},
 11:{0:((776.44,735.25,6),(794.0,752.65,3),(800.5,775,3),(830.229,799.958,6)),1:((927,911,5),(929.7,937.2,5)),2:((939.771,954.042,6),)},
 12:{1:((746.2,958,5),(737,949,5),(737,904,5),(720,870.5,5),(700.4,870.5,5))},
 13:{0:((585,838,5),(575,849,0))},
 14:{0:((391,864.4,5),'se')}
}

def cabin(s,name):
    tag='ht18_'+name+'_car'
    o=next(t for t in s.boxes if t.owner and t.owner.get('targetname')==tag)
    l,b,z,r,t,h=o.b
    return (l+r)//2,(b+t)//2,(1 if name[1]=='w' else -1)

def walk(s,g,goals):
    origin=s.campus_origin
    via={}
    bypass={}
    for i,t in enumerate(s.tasks):
        key=t['sector']
        if not i or key!=s.tasks[i-1]['sector']:
            for j,points in VIA.get(key,{}).items():via[i+j]=via.get(i+j,())+points
            for j,points in BYPASS.get(key,{}).items():bypass[i+j]=points
    s.optional=list(bypass)
    for n in bypass:
        if s.tasks[n]['act'] not in ('pass',):
            raise ValueError(('Cannot bypass an objective',s.chapter,n))
    virtual=[]
    anchors=[0]
    near=list(map(g.snap,goals))
    path=[near[0][2]]
    lifts=[]
    def go(p):
        route,_,_,_=g.walk([path[-1],p])
        if len(route)==2 and dist(route[0],route[-1])<.05:return
        # Adjacent rectangles can sometimes have the same portal point.
        for q in route[1:]:
            if dist(q,path[-1])>.025:path.append(q)
    def threshold(door,side):
        # Draw right through the clear centre of the real checkpoint
        # doors. A rectangular NAV portal can hug the hinge. Keep the
        # turn outside the swept leaf, with room for a survivor behind.
        x,y,yaw=door['ports'][int(side>0)]
        u,v=((1,0),(0,1),(-1,0),(0,-1))[yaw//90]
        seq=[]
        for along in (-88,-30,0,31,111):
            want=x+side*u*along-3*v,y+side*v*along+3*u
            _,d,p=g.snap(want)
            if d>8:raise ValueError(('room centreline',s.chapter,want,d))
            seq.append(p)
        return seq
    if s.incoming:
        path.extend(threshold(s.incoming,1))
    for j,dest in enumerate(goals[1:]):
        for hint in via.get(j,())+bypass.get(j,()):
            if isinstance(hint,str):
                x,y,d=cabin(s,hint)
                lower,upper=(6,934) if hint=='se' else (934,6)
                setback=192 if hint=='se' else 152
                p=x+setback*d,y,lower
                q=x+setback*d,y,upper
                if max(g.snap(p)[1],g.snap(q)[1])>1:raise ValueError(('lift landing',hint))
                go(p)
                lifts.append((len(path),hint,lower,upper))
                path.extend([(x,y,lower+8),(x,y,upper+8),q])
            else:
                u,v,z=hint
                x,y=xy(u,v)
                p=(x-origin[0],y-origin[1],z)
                node,offset,snapped=g.snap(p)
                if offset>120:raise ValueError(('via offset',s.chapter,j,p,snapped))
                go(p)
                virtual.append((j,hint,round(offset,1)))
        if j==len(goals)-2 and s.outgoing:
            entry=threshold(s.outgoing,-1)[::-1]
            go(entry[0])
            path.extend(entry[1:])
            path.append(near[-1][2])
        elif j not in bypass:go(dest)
        anchors.append(len(path)-1)
    # A bypass without a prescribed turn simply passes the nearest point
    # on this leg. Preserve nondecreasing indices for all UI and script users.
    for i in sorted(bypass):
        if bypass[i]:continue
        start=anchors[i]
        stop=next(anchors[n+1] for n in range(i+1,len(anchors)-1) if n not in bypass or bypass[n])
        anchors[i+1]=min(range(start,stop+1),key=lambda n:dist(path[n],near[i+1][2]))
    # The narrow canopy leg at the entrance of Zhuyuan 23 splits the
    # navigation grid. Follow the apron of the rescue recess, leaving the
    # approach on the open paving west of the post and its raised foot.
    if s.chapter==11:
        for i,p in enumerate(path):
            if dist(p,(-258,1742,0))<2:
                alt=(-320.,1742.,0.)
                if g.snap(alt)[1]<1:path[i]=alt
    s.draw_via=virtual
    s.draw_lifts=lifts
    return path,anchors,None,near

def audit(path):
    """Count near-reuse at walking height. Different floors don't overlap.
    A sample is tagged once, no matter how many neighbours were nearby.
    """
    z=np.asarray(path)
    D=np.r_[0,np.linalg.norm(np.diff(z,axis=0),axis=1).cumsum()]
    samples=np.arange(0,int(D[-1]),40)
    cloud=np.array([np.interp(samples,D,c) for c in z.T]).T
    hits=set()
    for i,j in cKDTree(cloud).query_pairs(118):
        if j-i>20 and abs(cloud[i,2]-cloud[j,2])<60:hits.add(j)
    segments=[]
    for j in sorted(hits):
        start=int(samples[j])
        if not segments or segments[-1][1]!=start:segments.append([start,start+40])
        else:segments[-1][1]=start+40
    return dict(length_hu=round(D[-1]),repeated_hu=len(hits)*40,
                percent=round(100*len(hits)/len(samples),2),repeated_sections=segments)


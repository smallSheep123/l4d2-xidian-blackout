"""Shared, dimensioned exterior furnishings. The game supplies its own models."""
from math import atan2, degrees, hypot, sqrt, sin, cos, pi
from source import HIDE

def prop(s,kind,path,x,y,z,yaw=0):
    s.prop(kind,'models/props_'+path+'.mdl',x,y,z,yaw)

def hull(s,l,b,z,r,t,h):
    return s.box(l,b,z,r,t,h,HIDE,structural=True)

def strip(s,a,b,width,m,reverse=False):
    """An exposed strip following a 3D chord. Width is horizontal."""
    x,y,z=a;u,v,h=b
    d=hypot(u-x,v-y)
    if d<.01: return
    a=(v-y)*width/(2*d);b=(x-u)*width/(2*d)
    f=[(x-a,y-b,z),(u-a,v-b,h),(u+a,v+b,h),(x+a,y+b,z)]
    s.facet(f,m)
    if reverse:s.facet(f[::-1],m)

def rod(s,p,q,r,m='iron',n=4):
    """Open-ended round or box-section supports. No player collision."""
    x,y,z=p;u,v,h=q;dx=u-x;dy=v-y;dz=h-z
    d=hypot(dx,dy);D=hypot(d,dz)
    if D<.5:return
    a,b=(-dy/d,dx/d) if d else (1,0)
    e=(-b*dz/D,a*dz/D,(dx*b-dy*a)/D)
    ring=[]
    for k in range(n):
        t=2*pi*(k+.5)/n
        A=r*cos(t);B=r*sin(t)
        ring.append((A*a+B*e[0],A*b+B*e[1],B*e[2]))
    def pt(o,k):return tuple(round(c+t,4) for c,t in zip(o,ring[k]))
    for k in range(n):s.facet([pt(p,k-1),pt(q,k-1),pt(q,k),pt(p,k)],m)

def fence(s,fixed,lo,hi,across=False,*,z=0,top=False,style='sports'):
    """Mesh panels with a continuous, matching thin collision hull. Ends never overrun a gate."""
    lo,hi,fixed=round(lo),round(hi),round(fixed)
    if hi-lo<30:return
    def pos(t):return (t,fixed) if across else (fixed,t)
    l,b=pos(lo);r,t=pos(hi)
    if across:b,t=b-4,t+4
    else:l,r=l-4,r+4
    hull(s,l,b,z,r,t,z+(154 if top else 128))
    if style=='screen':
        s.skin(l,b,z,r,t,z+128,'scare_net',faces=(2,) if across else (0,))
        for x in range(lo+3,hi,162):
            A,B=pos(x)
            s.box(A-3,B-3,z,A+3,B+3,z+134,'sage').visual_only=True
        s.box(l,b,z+125,r,t,z+133,'sage').visual_only=True
        return
    # Keep one axis and pivot convention for 512, 256 and 64-unit panels.
    span=hi-lo
    if span<64:
        s.box(l,b,z,r,t,z+128,'iron').visual_only=True
        return
    runs=span//512
    rest=span%512
    lengths=[512]*runs
    if rest:
        if span>=512 and rest>384:lengths.append(512)
        elif rest>=227 and span>=256:
            lengths.append(256);lengths.extend([64]*max(0,((rest-256+63)//64)))
        else:lengths.extend([64]*((rest+63)//64))
    pos0=lo
    for j,length in enumerate(lengths):
        pos0=min(pos0,hi-length)
        x,y=pos(pos0+length//2)
        if length==256:
            prop(s,'wire256','urban/fence001_256',x,y,z,90 if across else 0)
        else:prop(s,'trackwire'+str(length),'exteriors/roadsidefence_'+str(length),x,y,z,90 if across else 0)
        pos0+=length
    if top and span>=128:
        q=lo
        while q<hi:
            n=512 if hi-q>=512 else 128
            q=min(q,hi-n)
            prop(s,'razorwire','street/concertinawire'+str(n)+'_rusty',*pos(q+n/2),z+138,90 if across else 0)
            q+=n

def wall_with_gaps(s,fixed,lo,hi,gaps=(),across=False,**kw):
    cursor=lo
    for c,d in sorted(gaps):
        if c-d/2>cursor:fence(s,fixed,cursor,min(hi,c-d/2),across,**kw)
        cursor=max(cursor,c+d/2)
    if cursor<hi:fence(s,fixed,cursor,hi,across,**kw)

def gate_frame(s,fixed,centre,opening,across=False,z=0,*,m='iron',arch=True):
    def post(u,v,w,d,l,h,skin):
        x,y=(u,v) if across else (v,u)
        if not across:w,d=d,w
        s.box(x-w/2,y-d/2,z+l,x+w/2,y+d/2,z+h,skin,structural=l<92)
    for k in (-1,1):
        x=centre+k*(opening/2+7)
        post(x,fixed,24,24,0,24,'stone')
        post(x,fixed,12,12,24,149,m)
        post(x,fixed,16,16,149,158,'silver')
        post(x,fixed,15,15,104,111,'gold')
    if arch:
        post(centre,fixed,opening+41,10,135,147,m)
        post(centre,fixed,136,14,130,135,'tube')
        x,y=(centre,fixed) if across else (fixed,centre)
        s.pools.append((x,y,z+116,(42,63,72),288))

def bench(s,x,y,z=4,yaw=90):
    prop(s,'bench','urban/bench002',x,y,z,yaw)
    w,d=(21,59) if yaw%180==90 else (59,21)
    hull(s,x-w,y-d,z,x+w,y+d,z+30)

def lamp(s,x,y,z,angle,tint=(80,60,34)):
    prop(s,'lamp','c17/lamppost03a_on',x,y,z,angle)
    hull(s,x-6,y-6,z,x+6,y+6,z+156)
    if tint:
        a=angle*pi/180
        s.pools.append((round(x-97*sin(a)),round(y+97*cos(a)),z+162,tint,472))

def gapline(s,u,v,u2,v2,gaps,**kwargs):
    """Campus-grid version. Gap centres and full clear widths are in grid coordinates."""
    x,y=s.xy(u,v);X,Y=s.xy(u2,v2)
    assert x==X or y==Y
    across=y==Y
    c,d=(x,X) if across else (y,Y)
    wall_with_gaps(s,y if across else x,min(c,d),max(c,d),[(round(a*48),round(b*48)) for a,b in gaps],across,**kwargs)


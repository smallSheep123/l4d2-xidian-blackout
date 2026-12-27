"""Optional hand-painted clues. No story gates, player damage or progress changes."""
from source import HIDE

def dress(s):
    def paint(key,face,x,y,z,w,h):
        # One-unit skin directly against the structural face. The unpainted
        # pixels and all five remaining sides are invisible.
        if face<2:
            l=x-int(face==0)
            bounds=(l,y-w//2,z,l+1,y+w//2,z+h)
        else:
            b=y-int(face==2)
            bounds=(x-w//2,b,z,x+w//2,b+1,z+h)
        # Reject lettering without backing, including panels across an opening.
        axis=face//2
        edge=bounds[axis+3*(1-face%2)]
        assert any(o.b[axis+3*(face%2)]==edge and
                   all(o.b[k]<=bounds[k] and o.b[k+3]>=bounds[k+3] for k in (0,1,2) if k!=axis)
                   for o in s.boxes), (key,face,bounds)
        s.box(*bounds,HIDE,sides={face:'scare_'+key},mode='fit')

    campus={k:(x,y,w//2,d//2) for k,x,y,w,d in s.buildings}
    x,y,a,c=campus['b']
    # Marks on the classroom side of the teaching spine.
    paint('roll',0,x+642,y+24,489,186,55)
    x,y,a,c=campus['f']
    paint('name',2,x,y+c-16-173,682,194,58)
    paint('steps',2,x+9,y+c-16,888,67,105)
    # The uppermost landing has a sound above it, once per chapter.
    s.ent('ambient_generic',x+46,y+c-202,1008,message='ambient/atmosphere/hole_hit2.wav',
          health=5,radius=486,spawnflags=48,targetname='xd_upstairs')
    x,y,a,c=campus['zy']
    paint('count',2,x+12,y+c-16-173,893,154,77)
    # One accommodation log by the exit, fixed to the inside of the west wall.
    import checkpoints
    for i in range(3):
        if s.chapter not in (i,i+1):continue
        xx,yy=checkpoints.STOPS[i]
        if i==0:paint('time',1,xx-208,yy+95,65,45,47)
        elif i==1:paint('door',0,xx+208,yy+103,69,108,31)
        elif i==2:paint('count',1,xx-208,yy+100,63,115,57)
    # A quiet corner in the clinic, in reach of players following the route.
    x,y,a,c=campus['hospital']
    paint('door',3,x-310,y+110,58,130,37)
    paint('time',2,x+164,y+c-10,78,48,51)


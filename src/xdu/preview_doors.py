"""Original WebGL leaves for native checkpoint and survivor-rescue frames.

The retail models are neither read nor packed here. The separate frame props
are already drawn by propview. Work in each *live* leaf's entity coordinates:
local +Y runs to the latch and X is normal to a closed door.
"""
from math import sin, cos, tau
from source import face


class _Leaf:
    def __init__(self, mesh, entity, offset, room=None):
        self.mesh=mesh
        x,y,z=map(float,entity['origin'].split())
        self.yaw=int(float(entity['angles'].split()[1]))
        self.x,self.y=x+offset[0],y+offset[1]
        self.z=room['z'] if room else z
        self.c,self.s=((1,0),(0,1),(-1,0),(0,-1))[self.yaw//90]
        self.name=entity['targetname']

    def point(self,x,y,z):
        return self.x+self.c*x-self.s*y,self.y+self.s*x+self.c*y,self.z+z

    def facet(self,points,key):
        self.mesh.facet([self.point(*v) for v in points],key,(0,0,0),self.name)

    def box(self,x,y,z,X,Y,Z,key,omit=()):
        for j in range(6):
            if j not in omit:self.facet(face((x,y,z,X,Y,Z),j),key)

    def side(self,sign):
        def plate(a,y,z,b,Y,Z,key,backed=True):
            lo,hi=sorted((sign*a,sign*b))
            boxback=(0 if sign==1 else 1,) if backed else ()
            self.box(lo,y,z,hi,Y,Z,key,boxback)
        return plate

    def knuckle(self,z,depth):
        # Narrow hinge tongue inside the jamb rebate. The thicker red
        # sheet starts beyond the frame, whose two versions differ in depth.
        self.box(-.46,.2,z,.46,depth,z+6,'wc_metal')
        ring=[(.84*cos(tau*i/8),.84*sin(tau*i/8)) for i in range(8)]
        for (a,b),(u,v) in zip(ring,ring[1:]+ring[:1]):
            self.facet(((a,b,z-1),(a,b,z+7),(u,v,z+7),(u,v,z-1)),'iron')
        self.facet([(a,b,z+7) for a,b in reversed(ring)],'silver')
        self.facet([(a,b,z-1) for a,b in ring],'wc_metal')


def _checkpoint(leaf,room,offset):
    entry=room['entering']
    l,b,r,t=room['inside']
    ox,oy,_=offset
    inside=[l+ox,b+oy,r+ox,t+oy,room['z'],room['z']-6+room.get('clearance',162)]
    # Always emit in the closed frame. Walk.js rotates each visible leaf,
    # the handle and the player hull together, starting at the open pose.
    leaf.mesh.checkpointDoors.append([leaf.name,leaf.x,leaf.y,leaf.z+1.9,leaf.yaw,
                                      1 if entry else -1,55.03,102.45,'checkpoint',True,inside])
    box=leaf.box
    depth=3.05 if entry else 7.1
    end=54.55
    # Welded, painted plate around a real see-through grille. Keep clear
    # of both the raised sill and the underside of the independent lintel.
    box(-1.8,depth,1.9,1.8,end,52,'nt_rust')
    box(-1.8,depth,85,1.8,end,103.9,'nt_rust')
    for a,b in ((depth,12),(46,end)):
        box(-1.8,a,52,1.8,b,85,'rb_red',(4,5))
    for y in (16,23,30,37,44):
        box(-1,y-1.05,52,1,y+1.05,85,'wc_metal',(4,5))
    for y in (12,45):
        box(-1.55,y,52,1.55,y+1,85,'iron',(4,5))
    box(-.35,.52,1.9,.35,depth,103.9,'rb_red',(3,))
    for h in (11,48,91):leaf.knuckle(h,depth)
    for sign in (-1,1):
        plate=leaf.side(sign)
        # Folded seam, heavier kick strip, two welded grille crosspieces.
        plate(1.8,depth+.35,2.5,2.35,end-.3,9.25,'dw_bronze')
        plate(1.8,depth+.4,11,2.2,depth+2.2,101,'ws_actred')
        for z in (21,48,85,94):
            plate(1.8,depth,z,2.75,end,z+3.9,'wc_metal')
            for y in (depth+3,49.5):
                plate(2.75,y,z+1.25,3.15,y+1.3,z+2.55,'iron')
        for z in (61,74):
            plate(1,13,z,1.65,45,z+1.7,'iron',backed=False)
        # Recessed lower field, battered slide bolt and short return lever.
        plate(1.8,depth+5,27,2.13,40,45,'rb_red')
        plate(1.8,42,31,2.58,53,46,'oa_rust')
        plate(2.58,44,33,3.24,52,45,'wc_metal')
        plate(3.24,47,39,5.3,50,42,'iron')
        plate(5.3,37.5,39.4,6.3,50,41.5,'silver',backed=False)
        plate(3.24,46.7,34,3.68,48,36.2,'black')
        for y,z,w in ((43,32.1,4),(50,33.8,2.5),(47,44,4.4),(44,42.6,2.5)):
            plate(3.24 if z>33 else 2.58,y,z,3.39 if z>33 else 2.73,
                  y+w,z+.32,'wr_zinc')
    box(-1.1,end,37,1.1,end+.36,42,'iron',(2,))


def _rescue(leaf,entity):
    # A plain plant-room access leaf. The stepped hinge edge stays inside
    # the metal frame in both poses. Walking and E use the actual pivot.
    leaf.mesh.rescueDoors.append([leaf.name,leaf.x,leaf.y,leaf.z,leaf.yaw,
                                  -1,56,112,'rescue',False])
    key={'116 133 123':'sage','142 126 112':'wc_sill'}.get(entity.get('rendercolor'),'wr_zinc')
    box=leaf.box
    box(.2,.52,.35,1.15,5.15,111.55,'wc_metal',(3,))
    box(-1.15,5.15,.35,1.15,55.5,111.55,key)
    for sign in (-1,1):
        plate=leaf.side(sign)
        plate(1.15,5.2,2,1.54,55,10.5,'wc_metal')
        plate(1.15,13,72,1.54,43,88,'wc_metal')
        for z in (74,77,80,83,86):
            plate(1.54,14,z,2.22,42,z+1.2,'iron')
        plate(1.15,46,39,1.62,52,51,'iron')
        plate(1.62,48,44,4,51,47,'wc_metal')
        plate(4,39,44.5,5.1,51,46.5,'silver',backed=False)


def install(mesh,s,off):
    """Never infer leaves from door holes: the other port is shuttered."""
    closets={room['door'] for room in s.rescues}
    rooms={room['door']:room for room in s.rooms.values()}
    for e in s.entities:
        if e['classname']=='prop_door_rotating_checkpoint':
            room=rooms[e['targetname']]
            _checkpoint(_Leaf(mesh,e,off,room),room,off)
        elif e['classname']=='prop_door_rotating' and e.get('targetname') in closets:
            _rescue(_Leaf(mesh,e,off),e)

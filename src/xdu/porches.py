"""Convert bays of the surveyed wings into through-checkpoints.

In both neighbouring sectors the porch faces the same campus street.
Only static AABB masonry inside a measured bay is removed. In particular
the little back wall of the shallow southern wing must stay in place.
"""
from copy import copy
from .shelter import _Frame
from source import HIDE

# host, clear half frontage, fascia height, reveals, trim
BAYS={
    4:('south_1434612396',478,204,'so_pier','so_stack'),
    5:('lv_11',526,210,'lv_clay','lv_limestone'),
    11:('lv_1',496,198,'lv_clay','iron'),
    14:('lv_9',478,196,'lv_clay','stone')
}

def _cut(b,slot):
    a=list(b)
    if any(a[k]>=slot[k+3] or a[k+3]<=slot[k] for k in range(3)):
        yield b
        return
    # Top first. This leaves a continuous, full-span upper elevation.
    for k in (2,1,0):
        if a[k]<slot[k]:
            p=a.copy();p[k+3]=slot[k]
            yield tuple(p)
            a[k]=slot[k]
        if a[k+3]>slot[k+3]:
            p=a.copy();p[k]=slot[k+3]
            yield tuple(p)
            a[k+3]=slot[k+3]

def _west_exit(s,r,f,box):
    """Use the west stair-window bay for the team-room exit.

    The opening and stonework register in both chapters. In the last cut
    the overhead shutter is rolled up, revealing the walk to the track.
    This is a campaign passage, not a surveyed opening.
    """
    from .room_bays import _split
    # In the local frame X looks west and Y south. Match the two 16 HU
    # masonry mullions around the window. Cut the bottom light only.
    assert f.yaw==180
    gap=f.volume(478,-31,-1,838,119,154)
    fixed=f.volume(817,-39,14,818,127,131)
    cut=[]
    struck=lights=0
    for o in s.boxes:
        if o.group!='lv_9':
            cut.append(o)
        elif o.b==fixed and 'xdu/lv_stair' in o.mats:
            lights+=1
        elif r['entering']:
            # Before changelevel this side is closed. Keep the original
            # masonry itself as the stop behind the lowered shutter.
            cut.append(o)
        else:
            parts=list(_split(o,gap,'wc_lime_sh1'))
            if o.structural and (not parts or parts[0] is not o):
                struck+=1
            cut.extend(parts)
    assert (struck or r['entering']) and lights==1,(s.chapter,struck,lights)
    s.boxes[:]=cut
    if r['entering']:
        box(821,-31,5,826,119,132,'iron',sides={1:'sh_roller'},fit=True)
        box(817,-31,132,836,119,154,'wc_metal')
        return
    box(478,-31,0,838,119,5,'stone',sides={5:'lv_terrazzo'},solid=True).pave=True
    # One external landing between the dormitory plinth and the road.
    box(838,-39,0,954,127,4,'stone',sides={5:'rd_granite'},solid=True).pave=True
    box(803,-31,135,836,119,154,'wc_metal')
    box(806,-31,131,819,119,135,'iron')
    for a in (-31,112):
        box(806,a,5,832,a+7,135,'wc_metal')
    box(800,-25,127,816,113,131,'iron')
    # The name is over the passage, on the face visible from the
    # checkpoint. It identifies the destination without a HUD arrow.
    box(467,-12,136,478,102,164,'wc_metal',sides={0:'shift_track'},fit=True)
    box(461,-16,163,478,106,167,'stone')
    box(463,6,160,467,84,163,'tube')
    for y in (-42,119):
        box(470,y,5,478,y+11,157,'wc_sill')
        box(465,y-2,5,478,y+13,26,'stone')
    box(466,-42,133,478,-12,144,'wc_sill')
    box(466,102,133,478,130,144,'wc_sill')
    # Raised kick plates and a changing bench recessed to the side,
    # clear of both the checkpoint door swing and sight of the west walk.
    for x in (287,413):
        box(x,-152,5,x+10,-119,26,'wc_metal',solid=True)
    box(273,-155,26,441,-116,31,'wr_oak',solid=True)
    box(277,-161,32,438,-155,58,'wood')
    for x in (285,426):box(x,-161,21,x+6,-145,42,'wc_metal')
    s.prop('holdall','models/props_unique/airport/luggage4.mdl',*f.point(330,-136,31),171)
    s.prop('bottle','models/props_junk/garbage_glassbottle003a.mdl',*f.point(415,-139,37.4),18)
    for x in (303,334,365,396):
        box(x,-167,101,x+4,-158,104,'iron')
        box(x,-160,104,x+4,-158,108,'wr_zinc')
    box(285,-167,98,419,-163,111,'wr_oak')
    box(761,-13,149,778,101,154,'iron')
    box(763,-7,146,776,94,149,'tube')
    # One continuous wall base and a dark handrail on the long run.
    for y,j in ((-31,3),(119,-3)):
        a,b=sorted((y,y+j))
        box(478,a,5,806,b,20,'stone')
        box(478,a,20,806,b,57,'ws_seagreen')
        box(478,a,57,806,b,60,'wc_metal')
        for x in (496,750):
            box(x,a,107,x+7,b,154,'wc_sill')
    box(501,112,71,724,119,125,'wr_oak',sides={2:'hl_board'},fit=True)
    for j,x in enumerate((512,551,683)):
        z=75+(j%2)*6
        box(x,111,z,x+28,112,z+39,'paper',sides={2:'hl_paper'+str(j)},fit=True)
    box(598,110,75,669,112,122,'iron',sides={2:'hl_paper0'},fit=True)
    box(497,106,65,728,119,71,'wc_sill')
    box(528,-31,74,613,-26,132,'wc_metal',sides={3:'hl_fire'},fit=True)
    box(526,-27,70,616,-20,74,'svc_oxide')
    for z in (87,105):
        box(599,-26,z,604,-19,z+3,'silver')
    box(600,-21,90,603,-19,105,'silver')
    # Metal drain, not an additional checkpoint leaf.
    box(795,-23,5,805,111,6,'wc_metal')
    for y in range(-18,110,8):box(796,y,6,804,y+4,7,'iron')
    for x,y,z,c,a in ((446,43,122,(78,73,53),268),
                      (759,39,118,(61,78,81),264),(883,29,130,(78,76,59),256)):
        s.pools.append((*f.point(x,y,z),c,a))


def _setback(s,i,r):
    host,W,H,m,trim=BAYS[i]
    f=_Frame(*r['center'],r['yaw'],0)
    assert r['yaw']==180
    slot=f.volume(-W,-318,-1,W,208,H)
    new=[]
    floor=False
    for o in s.boxes:
        if o.group==r['name'] and o.b[2]>=180:continue
        if o.group!=host:
            new.append(o)
            continue
        parts=list(_cut(o.b,slot))
        if parts==[o.b]:
            new.append(o);continue
        assert not o.owner and not hasattr(o,'quad')
        if o.structural and o.b[2]==0 and o.b[5]>=H and o.b[4]==slot[4]-110:
            floor=True
        for b in parts:
            q=copy(o);q.b=b
            # Cut returns are real solid masonry, not stretched fenestration.
            if o.structural:
                q.mats=list(o.mats)
                for j,face in enumerate((0,2,4,1,3,5)):
                    if b[j]!=o.b[j]:q.mats[face]='xdu/'+('ceiling' if j==2 else m)
            new.append(q)
    assert floor,(i,host,slot,'ground floor missing')
    s.boxes[:]=new
    s.group='xd_porch_'+str(i)
    def box(l,b,z,x,y,t,mat,*,solid=False,sides=None,fit=False):
        q=s.box(*f.volume(l,b,z,x,y,t),mat,structural=solid,mode='fit' if fit else 'tile',
                sides={f.face[k]:v for k,v in (sides or {}).items()})
        if not solid:q.visual_only=q.full=True
        return q
    # A low head beam runs under the real first floor. Recessed porch
    # returns are deep enough for a teammate to pass a swinging leaf.
    box(-240,-208,180,240,208,H,m,solid=True)
    box(-W,-233,168,W,-208,H,trim,solid=True,sides={4:'ceiling'})
    box(-W-6,-238,H-6,W+6,-233,H+2,'iron')
    for side in (-1,1):
        a,b=sorted((240*side,side*W))
        box(a,-232,0,b,208,5,'stone',solid=True,sides={5:'lv_terrazzo'}).pave=True
        # Concrete jambs sit outboard of the turning space, never
        # between the street and the centre of a checkpoint leaf.
        u=(W-13)*side
        box(u-13,-235,5,u+13,-180,168,m,solid=True)
        box(u-16,-238,4,u+16,-178,27,trim)
        box(a,198,5,b,208,H,'wc_lime_sh1',solid=True)
        box(a,193,5,b,198,29,trim)
        if i!=14 or side>0:
            mid=side*(W+240)//2
            box(mid-54,194,65,mid+54,198,147,'iron')
            box(mid-50,192,69,mid+50,194,143,'sh_privacy',fit=True)
            box(mid-57,181,60,mid+57,198,65,trim)
            box(mid-2,190,69,mid+2,192,143,trim)
            box(mid-4,-181,157,mid+4,-106,H,'iron')
            box(mid-3,-178,154,mid+3,-109,157,'tube')
        x,y=f.xy((W+240)*side//2,-126)
        s.pools.append((x,y,136,(80,75,58) if side<0 else (41,54,61),204))
    # A small bracketed refuge mark is visible from the street before
    # turning into the recess. The hinge and door handle are never painted.
    if 'use' not in r:
        box(-228,-220,41,-146,-208,123,'iron')
        box(-224,-221,45,-150,-220,119,HIDE,sides={2:'scare_sh_refuge'},fit=True)
    if i==14:
        # Occupy the east storage recess under the existing canopy.
        # No second open corridor competing with the team-room entrance.
        box(-452,-173,5,-242,-130,168,m,solid=True)
        box(-450,-182,41,-250,-173,137,'iron',sides={2:'sh_privacy'},fit=True)
        box(-452,-188,35,-250,-173,41,trim)
        for a in (-392,-321):box(a,-186,41,a+4,-182,137,'wc_metal')
        box(-451,-184,104,-250,-182,109,'wc_metal')
        _west_exit(s,r,f,box)
    r['host']=host
    r['arcade']=slot
    s.group='shelter'

def install(s):
    old=s.group,s.tier
    for i,r in s.rooms.items():
        if i in BAYS:_setback(s,i,r)
        else:
            if i==2:from . import pool_room as builder
            elif i==3:from . import south_room as builder
            elif i==10:from . import lab_room as builder
            else:from . import room_bays as builder
            builder.install(s,r)
    s.group,s.tier=old

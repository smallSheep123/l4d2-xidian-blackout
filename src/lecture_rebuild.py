"""Large halls. Local u follows a row, positive v looks towards the lecturer."""
from source import HIDE
from roomlife import _Room


def _bench(a,u,v,n,width,color,base,compact=False):
    # Share the far edge of the writing surface and the top of its apron.
    # One invisible collision hull. Four individual surfaces preserve legroom.
    d=40 if compact else 44
    a.solid(u,v+10-d/2,width,d,32,HIDE,base)
    desk='ivory' if color=='ivory' else 'oak'
    def visual(*args,**kw):
        a.solid(*args,**kw).visual_only=True
    visual(u,v+11,width,2,30,HIDE,base,'scare_panel_'+desk+str(n))
    visual(u,v,width,20,3,'silver',base+27,top='deskwhite' if desk=='ivory' else 'deskoak')
    visual(u,v+11-d,width,2,40,HIDE,base,'scare_bank_'+color+str(n))
    visual(u,v+20-d,width,18,1,HIDE,base+16,top='scare_cush_'+color+str(n))
    if a.rng.random()<.24:
        offset=a.rng.randrange(13-width//2,width//2-12)
        a.prop('clipboard',u+offset,v,base+30,a.rng.randint(-23,23),path='interiors/clipboard01')
    elif a.rng.random()<.13:
        a.prop('books',u-5,v,base+30,a.rng.randint(-19,19),a.rng.randrange(2))


def seminar(a,ivory):
    # The south-facing room has two corridor doors. Keep the north edge at
    # u=144 and both rear approaches open independently of room depth.
    for row in range(6 if ivory else 5):
        v=114+row*40 if ivory else 118+row*42
        rise=(row//2)*4 if ivory else 0
        if ivory and row in (2,4):
            a.solid(0,-v-30,288,80,rise,'deck')
        # Align both aisle strips with the NAV grid after the 18 HU margin.
        for u in ((-128,0,126) if ivory else (-118,0,126)):
            color='ivory' if ivory else ('green' if u else 'red')
            _bench(a,-4 if ivory and not u else u,-v,2 if u else (6 if ivory else 4),
                   36 if u else (108 if ivory else 84),color,rise,True)


def b3(s,x,y,z,A,inside):
    s.waypoints[-1]=(s.waypoints[-1][0],x,y,z)
    s.points[-1]=(s.points[-1][0],x-508,y-8,0,z+17)
    a=_Room(s,x,y,z,1,True)
    b=a.solid
    b(0,664,658,16,inside,'inside')
    b(0,649,466,14,100,'iron',53,'blackboard')
    b(0,639,470,10,5,'silver',48)
    b(-268,651,41,7,41,'iron',111,'clock')
    b(0,579,524,154,11,'deck')
    b(-112,568,120,62,44,'wood',11,'podium',top='birch')
    a.prop('books',-132,572,55,11)
    s.ent('weapon_adrenaline_spawn',x+561,y-92,z+61,spawnflags=2,count=1,solid=6,angles='0 20 0')
    b(0,-602,658,16,inside,'inside')
    b(0,-592,462,4,87,HIDE,64,'innerpane_cold',1)
    for j in (-1,1):
        b(j*257,-587,63,14,146,'drpgray',25)
        for lo,hi in [(-594,-557),(-402,493),(638,656)]:
            b(j*324,(lo+hi)/2,10,hi-lo,inside,'inside')
        for lo,hi in [(-557,-402),(493,638)]:
            b(j*324,(lo+hi)/2,10,hi-lo,inside-119,'iron',119)
        b(0,j*(A-17),252,16,41,'iron',6,'radiator',int(j<0))
        b(j*255,-628,120,36,111,'silver',0,'locker',0)
    # The landing outside each end door is at the original z. The maximum
    # change in elevation at a door must fit one 18 HU navigation step.
    for lo,hi,rise in [(133,318,3),(-204,-20,8),(-296,-204,13),(-594,-296,17)]:
        b(0,(lo+hi)/2,638,hi-lo,rise,'deck')
    for row,(v,rise) in enumerate([(456,0),(364,0),(272,3),(180,3),
                                   (-67,8),(-159,8),(-251,13),(-343,17)]):
        for u in (-250,0,250):
            _bench(a,u,v,6 if u else 12,120 if u else 248,'blue',rise)
        if row%2==0:
            for j in (-1,1):
                b(j*155,v,171,17,6,'tube',inside-7)
        s.gallery_lights.append((x+v,y,z+inside-51,(51,66,76) if row!=2 else (78,47,23),325))
    for u in (-224,0,224):
        b(u,224,5,6,inside-154,'silver',154)
        b(u,224,86,16,40,'iron',114,'deadmonitor')

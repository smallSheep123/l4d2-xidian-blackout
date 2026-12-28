"""Sites reached only on side visits, checked against each compiled cut.
Coordinates are local feet positions, never player route requirements.
"""
# All approach points are in side passages on open ground floors. Avoid
# leaving an idle spawn behind a closed stair or on a removed chapter.
SITES={
    1: (
        ((-1129, -904, 6), 38, (-1450, -1190, 6)),  # 行政楼西南办公室
    ),
    8: (
        ((-922, 6953, 6), 42, (-362, 6723, 6)),    # C楼东南室
    ),
    11: (
        ((-469, 5448, 6), 36, (-720, 5738, 6)),   # 校医院北侧诊室
    ),
}

def install(s):
    from .sector import site
    s.side_visits=[]
    stops=[(site(s,n,*a),r,site(s,n,*b))
           for n in s.ch.sectors for a,r,b in SITES.get(n,())]
    for i,(entrance,distance,place) in enumerate(stops):
        tag=f'xd_room_guest_{i}'
        x,y,z=place
        # A dedicated, idle common. The server and Director still decide
        # whether the spawn request succeeds. No spawns on map load.
        s.ent('info_zombie_spawn',x,y,z+7,targetname=tag,population='default',
              AttackOnSpawn=0,angles=f'0 {(i*119+s.chapter*89)%360} 0')
        s.side_visits.append((entrance,distance,place,tag))

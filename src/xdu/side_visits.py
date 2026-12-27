"""Sites reached only on side visits, checked against each compiled cut.
Coordinates are local feet positions, never player route requirements.
"""
SITES={
    1: (
        ((233, -848, 154), 58, (136, -473, 154)),  # 行政楼2层东北办公室
        ((-1230, -848, 466), 60, (-1278, -1314, 466)),  # 行政楼4层西南会议室
    ),
    5: (
        ((5420, 1120, 310), 48, (5334, 1484, 310)),  # 丁香14号楼3层东北翼内侧
        ((4728, 1120, 466), 48, (4684, 775, 466)),  # 丁香14号楼4层西南翼内侧
    ),
    7: (
        ((5030, -23, 6), 42, (5590, -253, 6)),  # C楼1层东南室
        ((287, -1055, 310), 52, (186, -1473, 310)),  # B楼3层阶梯教室
    ),
    8: (
        ((-1246, 2288, 466), 51, (-706, 2296, 466)),  # 图书馆4层东侧阅览隔间
    ),
    9: (
        ((1790, 553, 310), 52, (1452, 553, 310)),  # F楼3层西侧研究间
    ),
    10: (
        ((1222, -2944, 466), 60, (1588, -2944, 466)),  # G楼4层东侧机房隔间
    ),
    11: (
        ((222, 5490, 154), 52, (511, 5832, 154)),  # 校医院2层东北单间
    ),
    12: (
        ((1472, 4320, 310), 44, (1472, 3984, 310)),  # 竹园2号楼3层西南翼内侧
    ),
}

def install(s):
    s.side_visits=[]
    for i,(entrance,distance,place) in enumerate(SITES.get(s.chapter,())):
        tag=f'xd_room_guest_{i}'
        x,y,z=place
        # A dedicated, idle common. The server and Director still decide
        # whether the spawn request succeeds. No spawns on map load.
        s.ent('info_zombie_spawn',x,y,z+7,targetname=tag,population='default',
              AttackOnSpawn=0,angles=f'0 {(i*119+s.chapter*89)%360} 0')
        s.side_visits.append((entrance,distance,place,tag))

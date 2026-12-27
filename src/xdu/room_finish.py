"""Tie checkpoint and rescue surfaces to the host. No extra solid geometry."""
# Upper render tint relative to old plaster, lower course, height, material.
COATS={
    1:((-14,-8,4),(101,116,122),42,'cement'),
    2:((-12,-3,8),(69,105,120),49,'glaze'),
    3:((-5,-4,0),(125,124,114),37,'cement'),
    4:((1,-3,-3),(103,125,113),44,'paint'),
    5:((-7,-3,7),(110,132,144),46,'glaze'),
    6:((-10,-7,0),(116,119,106),37,'cement'),
    7:((-2,-2,1),(94,126,120),44,'paint'),
    8:((3,-4,-3),(120,101,85),42,'timber'),
    9:((-6,-3,2),(115,129,128),36,'paint'),
    10:((-7,-5,0),(104,113,116),46,'cement'),
    11:((-5,0,6),(106,133,140),46,'glaze'),
    12:((2,-4,-3),(132,119,100),42,'cement'),
    13:((-4,-6,-3),(129,112,91),39,'timber'),
    14:((-5,-6,1),(105,122,119),43,'paint'),
}
EXTERIOR={1:'so_pier',2:'wc_lime_bay02',3:'so_pier',4:'so_pier',
          5:'wc_lime_sh1',6:'lv_clay',7:'wc_lime_bay07',8:'brick',
          9:'wc_flat',10:'ei_slate_6',11:'wc_lime_sh1',12:'lv_limestone',
          13:'lv_clay',14:'lv_clay'}
# Each room is repeated on both BSPs. The index is the junction, never
# the map the survivors are currently on.
BAY={1:9,2:2,3:3,4:4,5:5,6:3,7:7,8:8,9:8,10:10,11:11,12:5,13:13,14:14}
FLOORS={1:'in_lecture',2:'tile',3:'in_clinic',4:'tile',5:'in_dorm',
        6:'tile',7:'in_lecture',8:'in_stacks',9:'in_lecture',10:'in_lecture',
        11:'in_dorm',12:'in_dorm',13:'tile',14:'in_dorm'}

# A few quiet details visible behind the actual swinging rescue doors.
# These are deliberately independent of progress and of the rescue markers.
BACK={
    1:('研一的大群里','七个人发了同一条语音'),
    2:('我听见他在水下说话','每个字都听得清'),
    3:('网安楼的门禁照片','七张都是同一张脸'),
    4:('我隔着门喊他小周','整层楼都应了'),
    5:('她说忘了带宿舍钥匙','钥匙在她遗物袋里'),
    7:('我给全班发了停课通知','失踪的七个人都回了'),
    8:('考研那年我们坐这排','他走后这位置天天有人占'),
    9:('我拨了导师的号','封死的楼梯间响了'),
    11:('他咬我之前一直在哭','说他听得见  就是停不下'),
    13:('快递放门口了','我没告诉他我躲在哪'),
    14:('敲门的是隔壁寝室的','隔壁昨晚就封了'),
}

def notes():
    from .mural import Pen,INK,WINE
    for i,(a,b) in BACK.items():
        p=Pen(8072+i,512,128)
        if i in (3,9,13):
            from .mural import slip
            slip(p,15,8,478,108,3)
        p.row(12+7*(i%5),36,a,53,INK,i%2,1.3 if i%3 else -.54,448)
        p.row(22+11*(i%4),92,b,49,WINE if i in (2,3,8,11) else '#333e40',0 if i%3 else 1,-.78 if i%2 else .91,448)
        yield f'scare_hush{i:02}',p.age(drips=4)

def rescue(f,index,back,left,right,wall):
    """The wall visible down the street stays the material of the jamb.
    Turn only the room-facing planes into service plaster and dado."""
    from .mural import attach
    i=f.s.chapter
    u,v=(1,3,0,2)[f.k],(3,0,2,1)[f.k]
    inner='xdu/wc_lime_bay%02d'%BAY[i]
    def paint(o,face):
        o.mats[face]=inner
    f.box(back,left,-12,16,right,0,'stone',top=FLOORS[i])
    paint(f.box(back,left,0,-164,right,139,wall),u)
    for a,b,face in ((left,-80,v),(80,right,v^1)):
        paint(f.box(-164,a,0,4,b,139,wall),face)
    for a,b in ((-80,-28),(28,80)):
        paint(f.box(-5,a,0,4,b,139,wall),u^1)
    paint(f.box(-5,-28,112,4,28,139,wall),u^1)
    if index==0 and i in BACK:
        attach(f.s,*f.pt(-164,0,85),u,62,16,'scare_hush%02d'%i)

def trim_porch(s,i):
    if i not in (5,11):return
    for o in s.boxes:
        if o.group=='xd_porch_'+str(i) and o.b[2]==180:
            o.mats[:4]=['xdu/wc_flat' if m=='xdu/lv_clay' else m for m in o.mats[:4]]

def install(s):
    from . import room_ceiling,room_mounts
    room_ceiling.install(s)
    room_mounts.install(s)
    for i,r in s.rooms.items():
        trim_porch(s,i)
        outer='xdu/'+EXTERIOR[i]
        for o in s.boxes:
            if o.group!=r['name'] or o.owner or getattr(o,'mode','')!='tile':continue
            # Keep the cut lines, stored UV projection and all collision faces.
            wall=any(m.startswith('xdu/wc_lime_sh') for m in o.mats)
            if wall:
                for f,m in enumerate(o.mats):
                    if m.startswith('xdu/wc_lime_sh'):
                        o.mats[f]='xdu/wc_lime_bay%02d'%i
                    elif f<4 and m.startswith('xdu/'):
                        o.mats[f]=outer
            elif i in (5,11) and 'xdu/ws_brick' in o.mats[:4] and o.b[2]>=32:
                o.mats[:4]=['xdu/wc_sill' if m=='xdu/ws_brick' else m for m in o.mats[:4]]
            elif o.b[2]>=136 and o.b[5]-o.b[2]==18 and o.mats[5]=='xdu/roof':
                o.mats[:4]=[outer]*4
            elif o.b[2]==6 and o.b[5] in (24,32) and i in (1,2,5,7,10,11):
                o.mats[:4]=['xdu/wc_sill' if m in ('xdu/stone','xdu/ws_brick') else m for m in o.mats[:4]]
            elif i in (1,5,10,11) and o.b[5]>103 and o.b[2]>=6:
                o.mats[:4]=['xdu/wc_metal' if m=='xdu/wr_oak' else m for m in o.mats[:4]]

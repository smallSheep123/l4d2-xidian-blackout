"""Entrance landmarks. Reference imagery is listed in docs/入校实景.md."""
from source import HIDE
def art():
    from furniture import Face
    from PIL import Image,ImageDraw
    import random
    f=Face(512,832,'#b1a393')
    r=random.Random(284)
    for i in range(4350):
        u=r.randrange(512);v=r.randrange(832)
        f.line((u,v,u+r.randrange(-3,5),v+r.randrange(1,14)),r.choice(('#b6a795','#c6baa7','#968a7e')),r.randrange(1,5))
    for i in range(31):
        x=r.randrange(512);y=r.randrange(832)
        for j in range(r.randrange(4,21)):
            dx=r.randint(-12,13);dy=r.randint(2,17)
            f.line((x,y,x+dx,y+dy),'#928679',1)
            x+=dx;y+=dy
    for x,y,msg,size in [(321,119,'全心全意为人',97),(194,217,'民服务',97),(126,519,'毛泽东',46)]:
        for i,c in enumerate(msg):
            u=x+r.randint(-5,5);v=y+(size+8)*i
            f.label(u+2,v+3,c,size,'#e1cab4','hand')
            f.label(u,v,c,size,'#862e20','hand')
    im=f.result((512,832),9).convert('RGBA')
    mask=Image.new('L',im.size)
    ImageDraw.Draw(mask).polygon([(10,831),(47,644),(48,394),(68,302),(101,289),(125,112),(192,81),(270,68),(342,24),(387,38),(425,103),(435,213),(463,246),(462,486),(503,826)],fill=255)
    im.putalpha(mask)
    out={'scare_inscription':im.resize((512,1024))}
    f=Face(1024,1024,'#1b2f36')
    for i in range(8):
        x=128*i
        for j in range(5):
            y=j*204
            c=r.choice(['#20434f','#244450','#254354','#2b4e5b','#34515b'])
            f.fade((x+5,y+3,x+127,y+193),c,'#142631')
            f.line((x+70,y+7,x+70,y+197),'#121b1c',5)
            for yy in [y+44,y+137,y+188]:f.line((x+6,yy,x+126,yy),'#0e1c24',5)
            if r.random()<.23:
                for v in range(y+49,y+r.randint(71,129),6):f.line((x+10,v,x+65,v),'#666558',3)
            f.fade((x,y,x+27,y+204),'#a88262','#573e30',True)
            f.fade((x,y+181,x+127,y+201),'#826650','#432d25')
    out['eastcurtain']=f.result((1024,1024),5)
    return out

def dress(s):
    b=s.box
    # The two high end walls flank the forecourt. The G and office connections
    # go over service lanes instead of replacing either ground-level doorway.
    for title in ('校史馆','校友之家'):
        i=next(i for i,q in enumerate(s.survey_blocks) if q[0]==title)
        name,x,y,w,d,k,n=s.survey_blocks[i]
        s.survey_blocks[i]=(name,x,y,w,d,k,5)
        l,r=x-w//2,x+w//2
        v,t=y-d//2,y+d//2
        z=n*142
        s.boxes[:]=[o for o in s.boxes if not (abs(o.b[0]-l)<11 and o.b[1]==v-9 and o.b[2]==z and o.b[5]==z+16)]
        top=1032 if title=='校史馆' else 988
        b(l,v,z,r,t,top,'nic_siding',sides={1:'eastcurtain',5:'roof'},mode='fit',structural=True)
        b(l-14,v-12,top,r+15,t+12,top+21,'iron')
        for V in (v+35,t-35):
            b(r-8,V-18,221,r+21,V+18,top,'nic_siding').visual_only=True
        if title=='校史馆':
            b(9419,3210,435,l,3528,top,'eastcurtain',sides={5:'roof'},mode='fit',structural=True)
            b(l,v-9,221,r,v,top,'eastcurtain',mode='fit').visual_only=True
        else:
            b(9601,965,418,l,1579,top,'eastcurtain',sides={5:'roof'},mode='fit',structural=True)
            b(l,t,221,r,t+9,top,'eastcurtain',mode='fit').visual_only=True
    # The roadside name stone remains outside. A second, upright relief
    # stands inside, set back from the alarm car and the stair lip.
    x,y=9742,2520
    b(x-77,y-152,3,x+61,y+152,60,'stone',sides={5:'deck'},structural=True)
    for i in range(7):b(x+61+12*i,y-94,3,x+73+12*i,y+94,59-i*8,'stone',structural=True)
    for j in (-1,1):
        u=y+j*125
        for i in range(3):
            b(x+61+i*28,u-31,3,x+89+i*28,u+31,66-i*16,'stone',sides={5:'grass'})
            s.prop('grass','models/props_foliage/urban_fern01.mdl',x+76+i*28,u,65-i*16,j*63)
        for i in range(4):
            u=y+j*(376+142*i)
            X=9683-i*41
            b(X-19,u-18,0,X+19,u+18,296,'stone',sides={1:'nic_ceramic'})
            b(X-22,u-20,52,X+22,u+20,141,'nic_siding').visual_only=True
    b(x-31,y-70,60,x+32,y+69,275,'stone',structural=True)
    b(x-26,y-47,275,x+27,y+60,319,'stone',structural=True)
    b(x-37,y-93,60,x+36,y+89,347,HIDE,sides={1:'scare_inscription'},mode='fit').visual_only=True
    s.pools.append((x+145,y-10,138,(102,79,46),354))
    s.points.extend([('东门内 · 题词石与教学楼端翼',10972,2518,180,4),
                     ('北门 · 两综与绿岛',770,12288,-90,4),
                     ('西门内 · 向东看厚德路',-11603,5360,-4,4),
                     ('东南门 · 场馆一侧',11445,-4232,184,4)])
    # A staggered avenue. Loose sightlines between trunks preserve the
    # centre crossing and the two actual circulation lanes.
    tree=next(p['model'] for p in s.props if p['kind']=='tree')
    for j in (-1,1):
        for i in range(8):
            u=818+j*207+(i%3-1)*35
            v=8660+405*i+j*74
            if abs(v-10145)<160:continue
            if any(l-70<u<r+70 and d-70<v<t+70 and h>12 and z<148 for o in s.boxes for l,d,z,r,t,h in (o.b,)):continue
            s.prop('tree',tree,u,v,3,i*121)
            b(u-10,v-10,3,u+10,v+10,116,HIDE,structural=True)
            s.prop('grass','models/props_foliage/urban_fern01.mdl',u-19,v-6,3,i*28)


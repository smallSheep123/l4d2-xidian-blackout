"""Paired steel-frame seats with real tabletops, linked seating and a clear aisle."""
from source import HIDE
from PIL import Image
from furniture import Face

def art():
    import lecture_art,random
    src=lecture_art.materials()
    out={}
    for n in (2,4,6,8,12):
        for color in ('ivory','blue','green','red'):
            if (color=='ivory' and n>6) or (n==12 and color in ('green','red')):continue
            w=256*n
            def strip(name,m,part):
                img=Image.new('RGBA',(w,384))
                for i in range(m):img.paste(src[name].resize((w//m,384)),(w*i//m,0))
                out[part]=img.resize((1024 if n<8 else 2048,256))
            strip('scare_seat_'+color,n,'scare_bank_'+color+str(n))
            desk='ivory' if color=='ivory' else 'oak'
            if 'scare_panel_'+desk+str(n) not in out:
                strip('scare_desk_'+desk,n//2,'scare_panel_'+desk+str(n))
            seat=Image.new('RGBA',(1024,128))
            from PIL import ImageDraw
            d=ImageDraw.Draw(seat)
            for i in range(n):
                l,r=i*1024//n+5,(i+1)*1024//n-5
                d.rounded_rectangle((l,7,r,121),12,fill=lecture_art.PALETTES[color],outline='#3b3c39',width=4)
                d.line((l+8,13,r-8,13),'#958971',3)
                d.line((l+8,112,r-8,112),'#333430',4)
            out['scare_cush_'+color+str(n)]=seat
    # Three materials for the stepped lecture hall.
    for key,base in [('deskwhite','#c3c3b2'),('deskoak','#c19861')]:
        f=Face(1024,128,base)
        for i in range(350):
            u=f.rng.randrange(930);v=f.rng.randrange(5,121)
            f.line((u,v,u+f.rng.randrange(20,175),v+1),(65,49,38,f.rng.randint(8,33)),1)
        for y in (3,124):f.line((0,y,1023,y),'#5f5548',4)
        for x in [340,681]:
            f.line((x,3,x,124),'#958e7f',2)
        out[key]=f.result((1024,128),4)
    f=Face(1024,512,'#121517')
    for y in range(3):
        for x in range(3):
            l=x*341;v=y*170
            f.fade((l+3,v+3,l+338,v+167),'#2d383d' if x+y!=2 else '#263135','#141c20')
    f.line((110,400,914,101),(90,131,144,26),19)
    f.line((340,509,992,146),(90,131,144,20),47)
    out['videowall']=f.result((1024,512),3)
    for key,c1,c2 in [('audslat','#342820','#917153'),('drpgray','#3b434a','#adb0ab'),('drpblue','#202f46','#4c708c')]:
        f=Face(512,512,c1)
        for i in range(0,512,32):
            if key=='audslat':f.panel((0,i,511,i+25),c2,4)
            else:
                f.fade((i,0,i+21,512),c1,c2,True)
                f.fade((i+21,0,i+31,512),c2,c1,True)
        out[key]=f.result((512,512),4)
    return out

def bank(a,u,v,n,w,color,base=0):
    # The row has a load-bearing collision envelope. Table, front panel,
    # seat and backrest occupy separate planes at their measured heights.
    a.solid(u,v-12,w,44,32,HIDE,base)
    desk='ivory' if color=='ivory' else 'oak'
    def visual(*args,**kw):
        obj=a.solid(*args,**kw)
        obj.visual_only=True
    visual(u,v+6,w,2,30,HIDE,base,'scare_panel_'+desk+str(n))
    visual(u,v-33,w,2,40,HIDE,base,'scare_bank_'+color+str(n))
    visual(u,v-24,w,18,1,HIDE,base+16,top='scare_cush_'+color+str(n))
    visual(u,v,w,20,3,'silver',base+27,top='deskwhite' if color=='ivory' else 'deskoak')
    if a.rng.random()<.14:
        offset=a.rng.randrange(-w//2+13,w//2-12)
        if a.rng.random()<.35:a.prop('books',u+offset,v,base+30,a.rng.randint(-24,24),a.rng.randint(0,1))
        else:a.prop('clipboard',u+offset,v,base+30,a.rng.randint(-18,18),path='interiors/clipboard01')
    elif a.rng.random()<.11:a.prop('mug',u-13,v,base+30,a.rng.randrange(95))

def general_row(a,v,n,gap):
    for j in (-1,1):
        color='blue' if a.turn or n==3 else ('green' if (a.x+a.y)%3 else 'red')
        bank(a,j*(gap+46*n),v,n*4,92*n,color)

def xinyuan(s,x,y,l,r,n):
    from roomlife import _Room
    # Facing the west teaching wall. Two longitudinal aisles between the
    # outboard paired seats and the central teaching block.
    ivory=n==111
    a=_Room(s,x+l,y-466,6,-1,True)
    def b(u,v,w,d,h,m,z=0,front=None,face=None):
        return a.solid(u,-v,w,d,h,m,z,front,face)
    W=r-l
    b(0,14,305,4,171,'audslat' if ivory else 'inside',3)
    if ivory:
        b(0,18,186,6,99,'iron',48,'videowall')
        for i in (-1,1):b(121*i,19,51,7,68,'silver',86,'deadmonitor')
        b(124,19,31,5,31,'iron',43,'clock')
    else:
        b(0,18,247,6,84,'iron',53,'blackboard')
        b(0,22,248,6,4,'silver',50)
        b(0,18,200,3,18,'inside',143,'motto')
    b(0,59,282,84,8,'deck')
    q=0 if ivory else -77
    b(q,71,77,38,44,'wood' if ivory else 'silver',8,'podium')
    a.prop('clipboard',q,-71,52,9,path='interiors/clipboard01')
    from lecture_rebuild import seminar
    seminar(a,ivory)
    for u in (-102,0,102):
        b(u,W//2,32 if ivory else 21,W-43,4,'tube',173)
    for v in (56,174,288,356):
        b(-153,v,8,44,149,'drpgray' if ivory else 'drpblue',19)
    for v in (112,205,293):
        b(141,v,5,56,33,'iron',137,'glazing',2)
    b(0,192,5,5,26,'silver',149)
    b(0,192,31,23,11,'silver',139)
    for u in (-105,105):
        b(u,39,19,22,31,'black',135,'deadmonitor')
    if ivory:
        b(138,189,11,67,37,'iron',99,'deadmonitor',2)
        b(-138,189,11,67,37,'iron',99,'deadmonitor',3)
    else:b(-145,190,13,154,37,'silver',10,'radiator',3)
    s.gallery_lights.append((x+l+114,y-469,133,(77,81,81),270))
    s.waypoints.append((f'信远Ⅰ区{n}教室',x+l+195,y-392))


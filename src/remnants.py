"""Original campaign wear. Do not supply prices or guessed full signs."""
import random, math
from PIL import Image,ImageDraw
from source import HIDE

def strip(d,l,t,r,b,seed):
    rng=random.Random(seed)
    w,h=r-l,b-t
    points=[rng.uniform(-.09,.20) for _ in range(5)]
    edge=[]
    for i in range(60):
        a=i*4/60;j=int(a)
        warp=points[j]+(points[j+1]-points[j])*(a-j)
        edge.append((l+int(w*warp)+rng.randint(-2,2),t+h*i/59))
    d.polygon(edge+[(r,b),(r,t)],'#524e46')
    d.line(edge,'#aa9377',2)
    for i in range(25):
        u,v=rng.randint(l,r),rng.randrange(t,b)
        d.line((u,v,min(r,u+13),v-2),rng.choice(['#706353','#2c302f','#868474']),1)

def apply(textures):
    import traces
    textures.update(traces.materials())
    for index,(key,img) in enumerate(sorted(textures.items())):
        if not (key.startswith(('stall_','diner_','arcade','room_shop_')) or key in ('pickupname','ricechicken')):continue
        w,h=img.size
        d=ImageDraw.Draw(img)
        rng=random.Random(27+index)
        # Stall rails and torn slips are built once, at their original
        # resolution. Keep only the common dirt and scratch pass here.
        if key.startswith('diner_'):
            strip(d,335,9,498,119,index)
            if index%2:strip(d,87,9,143,80,index+43)
        elif key.startswith('arcade'):
            x=256*rng.randrange(4)
            strip(d,x+93,11,x+241,44,index)
        elif key.startswith('room_shop_') and 'service' not in key:
            strip(d,int(w*.80),2,w-3,h-1,index)
        elif key=='ricechicken':strip(d,w-368,0,w-11,h-2,index)
        for i in range(max(8,w//10)):
            u,v=rng.randrange(w),rng.randrange(h)
            d.line((u,v,u+rng.randint(0,13),v-rng.randint(0,4)),rng.choice(['#494239','#837564','#7c7463']),1)
        for i in range(max(2,w//355)):
            u=rng.randrange(w)
            for k in range(13):
                v=rng.randrange(h//3)
                d.line((u+k,1,u+k-2,v),rng.choice(['#514937','#76654d','#362d28']),1)
    for i in range(3):
        r=random.Random(937+i)
        f=Image.new('RGBA',(512,512));d=ImageDraw.Draw(f)
        for u in range(512):
            k=math.sin(u*.073)*20+math.sin(u*.024)*9+r.uniform(-7,7)
            h=110+int(280*(1-u/512 if i%2 else u/512)+19*math.sin(u*.09)+r.randint(0,14))
            if any(0<=(u-p)<r.randrange(3,8) for p in [48,83,191,214,373,401]):h=int(h*.47)
            d.line((u,0,u,h),(int(100+k),int(87+k),int(70+k),255))
            d.line((u,h,u,h+r.randrange(23)),(60,48,41,255))
        for j in range(30):
            u=r.randrange(512);v=r.randrange(97)
            d.line((u,v,u+4,v+r.randrange(11,50)),(0,0,0,0),r.randrange(1,4))
        out='scare_rag'+str(i)
        textures[out]=f

def dress(s):
    rng=random.Random(641)
    def film(l,t,z,r,b,h,mat,side):
        o=s.box(l,t,z,r,b,h,HIDE,sides={side:mat},mode='fit')
        o.visual_only=True
    def stain(x,y,z,k,w,h):
        film(x-w//2,y-h//2,z,x+w//2,y+h//2,z+1,'scare_'+k,5)
    def trail(x,y,z,j=1):
        stain(x,y,z,'drag',118,74)
        for step in range(4):
            stain(x+j*(step*23+68),y+9*((step%2)*2-1)+step*6,z,'shoe',18,21)
    def curtain(key,u,left,right,bottom,top,rag):
        # The two service banks round in opposite directions. Take the
        # actual menu face, not the forward edge of the overhead valance.
        menu='xdu/stall_'+key
        face=next((o.b[1] for o in s.boxes if o.mats[2]==menu and
                   o.b[0]<=u<=o.b[3] and o.b[2]<top<o.b[5]),None)
        if face is None:return
        l,r=u+left,u+right
        film(l,face-1,bottom,r,face,top,rag,2)
        # A narrow clamp bites the top edge of the torn blind. Two dark
        # fixing heads sit on its front. None changes the pass geometry.
        rail=s.box(l-2,face-4,top,r+2,face,top+5,'iron',sides={2:'silver'})
        rail.visual_only=rail.full=True
        for a in (l+3,r-6):
            screw=s.box(a,face-5,top+1,a+3,face-4,top+4,'iron')
            screw.visual_only=screw.full=True
    for key,x,y,w,d in s.buildings:
        if key in ('hc','zcant','dxc'):
            u=x+147+(w//2-168)//2
            v=y+d//2-121
            if key=='dxc':trail(u-40,y+212,6)
            if key=='hc':stain(u+110,y+248,6,'drag',82,47)
            if key=='dxc':
                curtain(key,u,-236,-126,63,164,'scare_rag2')
                # Lower metal door, below the proud green band and ledge.
                film(u+28,v-4,9,u+52,v-3,35,'scare_drip',2)
            if key=='zcant':curtain(key,u,127,221,81,151,'scare_rag1')
        if key in ('dc','zc'):
            j=1 if key=='dc' else -1
            trail(x-249,y+14,6,j)
            film(x-462,y-86,47,x-359,y-84,162,'scare_rag1',3)
            film(x-258,y+89,27,x-212,y+91,81,'scare_drip',2)
            film(x+290,y+83,51,x+458,y+85,164,'scare_rag2',2)
            if key=='dc':trail(x+277,y+736,206)
        if key in ('b','g','a','e','hospital','zy','ht','dx','lib','hall','admin','xy2'):
            q=rng.choice([-1,1])
            trail(x+q*(w//2-202),y-36,6,-q)
        if key=='xy1':
            trail(x-293,y-239,6)
            film(x-126,y-307,24,x-80,y-305,82,'scare_drip',3)
            stain(x-97,y-393,6,'drag',72,49)
            film(x-260,y-575,43,x-258,y-533,99,'scare_drip',1)
            film(x+256,y-400,53,x+258,y-330,144,'scare_rag2',1)
    for x,y in [(10280,2450),(8620,5200),(-5200,2530),(-6270,-3570),(-1866,8043),(3958,-4874),(9350,-6703)]:
        stain(x,y,17 if y==-6703 else 3,'drag',136,83)


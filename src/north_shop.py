"""Old commercial building. North second-floor pickup hall and small diner.
Store allocation is based on 2023 descriptions. Aisles & stairs are adapted."""
from source import HIDE

def build(s):
    _,x,y,w,d=next(p for p in s.buildings if p[0]=='dc')
    a,c=w//2,d//2
    cap=next(o for o in s.boxes if o.b[:5]==(x-a,y-c,184,x+a,y+c))
    h=cap.b[5]
    s.boxes.remove(cap)
    def b(l,r,u,v,z,Z,m,**kw):return s.box(x+l,y+r,z,x+u,y+v,Z,m,**kw)
    def sign(u,v,z,width,height,name,face=2):
        w,h=(width//2,1) if face>=2 else (1,width//2)
        return b(u-w,v-h,u+w,v+h,z,z+height,HIDE,sides={face:name},mode='fit')
    # Two runs rising from the main shopping street. The shop ceilings on
    # either side remain intact. Openings are confined to the stair width.
    b(-a,-c,a,280,184,h,'faculty',sides={4:'ceiling'},structural=True)
    b(-a,1352,a,c,184,h,'faculty',sides={4:'ceiling'},structural=True)
    b(-a,280,a,1352,394,h,'faculty',sides={4:'ceiling'},structural=True)
    for lo,hi in ((280,592),(1040,1352)):
        for L,R in [(-a,-72),(72,a)]:
            b(L,lo,R,hi,184,394,'faculty',sides={4:'ceiling'},structural=True)
    b(-a,592,a,1040,184,206,'tile',sides={4:'ceiling'},structural=True)
    for i in (-1,1):
        u=i*(a-15)
        b(u-15,592,u+15,1040,206,394,'faculty',sides={int(i<0):'glazing'},mode='fit',structural=True)
    stairs=[]
    s.upper.append(dict(bounds=(x-a+30,y+592,x+a-30,y+1040),z=206,stairs=stairs))
    for start,direction in [(280,1),(1352,-1)]:
        stairs.append((x,y+start,0,direction,144,13,24,16))
        for n in range(13):
            l,r=sorted([start+direction*n*24,start+direction*(n+1)*24])
            b(-72,l,72,r,6,min(206,16*(n+1)),'stone',sides={5:'arena_tread',2 if direction>0 else 3:'arena_riser'},mode='fit',structural=True)
        sign(0,start-direction*3,135,158,36,'pickupstairs',2 if direction>0 else 3)
        for i in (-1,1):
            u,U=sorted((i*72,i*620))
            v=start+direction*312
            b(u,v-6,U,v+6,206,394,'inside')
            a1=i*76
            b(a1-4,min(start,v),a1+4,max(start,v),6,210,'tile')
        for off in (116,255):
            s.pools.append((x,y+start+direction*off,130+off//2,(81,73,54),247))
    # North pickup annex. Consecutive shelving runs have legible aisle tabs.
    for k,v in enumerate((624,824,1002)):
        a=b(231,v-26,574,v+26,206,316,'iron',sides={2:'pickup_rack'+str(k),3:'pickup_rack'+str(k)},mode='fit')
        sign(228,v,269,47,41,'pickup_num'+str(k),0)
    for u,v in [(109,691),(109,947)]:
        b(u-24,v-68,u+24,v+68,206,247,'wood',sides={0:'pickupdesk'},mode='fit')
    sign(109,816,328,339,51,'pickupname',0)
    s.prop('monitor','models/props_interiors/computer_monitor.mdl',x+110,y+696,247,180)
    s.prop('clipboard','models/props_interiors/clipboard01.mdl',x+115,y+972,247,2)
    # Keep the other side active rather than treating a whole floor as storage.
    b(-573,628,-155,690,206,251,'silver',sides={3:'counter',5:'trays'},mode='fit')
    b(-590,600,-152,620,299,357,'iron',sides={3:'ricechicken'},mode='fit')
    b(-573,612,-155,620,209,298,'silver',sides={3:'backkitchen'},mode='fit')
    for u in (-475,-222):
        for v in (812,945):
            s.prop('folding','models/props_interiors/table_folding.mdl',x+u,y+v,206,90)
            b(u-46,v-39,u+46,v+39,206,236,HIDE)
            for i in (-1,1):
                from interior_models import MODELS
                s.prop('chair',MODELS['chair'][2],x+u+i*14,y+v+i*31,206,-90*i)
            s.prop('mealbox','models/props_junk/garbage_fastfoodcontainer01a.mdl',x+u+12,y+v,236,u%180)
    for u in (-444,-202,0,313,523):
        for v in (710,924):
            b(u-65,v-8,u+65,v+8,387,394,'tube')
        s.pools.append((x+u,y+815,341,(78,67,57) if u<0 else (62,73,75),315))
    s.waypoints.extend([('老综北二层平台',x,y+812,206),('老综北二层取件架间',x+399,y+721,206),('老综北二层餐馆',x-340,y+823,206)])
    s.points.extend([('老综 · 北二楼菜鸟驿站',x-73,y+813,0,206),('老综 · 北二楼黄焖鸡',x-341,y+977,-90,206)])

def art():
    from furniture import Face
    import random
    out={}
    for key,t,c in [('pickupname','菜鸟驿站    校园取件处','#166487'),('pickupstairs','取件请上二楼   ↑','#264956'),
                    ('pickupdesk','取件','#395d6a'),('ricechicken','黄 焖 鸡 米 饭','#973924')]:
        w,h=(512,175) if key=='pickupdesk' else (1024,160 if key!='pickupstairs' else 224)
        f=Face(w,h,c)
        f.box((0,h-14,w,h),'#c49e59')
        f.label(w//2,h//2,t,min(91,int(w*.85/len(t))),'#f8f2df','bold')
        out[key]=f.result((512,128) if key=='pickupdesk' else (1024,256),6)
    for i in range(3):
        f=Face(256,256,'#384852')
        f.label(127,126,('A','B','C')[i]+'区',98)
        out['pickup_num'+str(i)]=f.result((128,128),6)
        f=Face(1024,344,'#20272b')
        r=random.Random(157+i)
        for level in range(4):
            y=83+84*level
            x=8
            while x<950:
                d=r.randint(37,99)
                Z=r.randint(33,74)
                if r.random()>.16:
                    f.panel((x,y-Z,x+d,y-2),r.choice(('#825538','#b08a5b','#b5b1a4','#9d6941','#6a4a39')),3)
                    f.box((x+d//2-5,y-Z+3,x+d//2+5,y-4),(176,157,111,98))
                    f.box((x+7,y-28,x+31,y-10),'#ded9c6')
                    for a in range(x+9,x+26,3):f.line((a,y-23,a,y-16),'#363736',r.choice([1,2]))
                x+=d+5
            f.panel((0,y-1,1023,y+6),'#856649',2)
        for x in range(0,1020,254):f.panel((x,0,x+10,344),'#455966',2)
        out['pickup_rack'+str(i)]=f.result((1024,512),5)
    return out


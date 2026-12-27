"""An optional upstairs route through the south hospital building.

The four floors, set-back upper block and the separate older wing follow
the university's site and completion references. Hallway partitions, the two
stair cores, room positions and the distribution of beds are reconstructions.
Nothing here is a gate or changes the ground-floor power release.
"""
from source import HIDE,mat
from .floor_tools import Frame


class Clinic(Frame):
    def __init__(self,s):
        super().__init__(s,'hospital')


def _open(f):
    """Remove full-height stand-ins, keeping parapets and actual window frames."""
    def local(b):
        l,a,z,r,c,h=b.b
        return (l-f.x,a-f.y,z,r-f.x,c-f.y,h)
    old={(-1176,-600,154,1176,600,313),(-1190,-610,304,1190,610,327),
         (-1056,-24,313,1056,672,621)}
    for sign in (-1,1):
        def remove(l,b,z,r,t,h):
            x,X=sorted((l*sign,r*sign))
            old.add((x,b,z,X,t,h))
        remove(870,107,0,1176,592,154)
        remove(1032,-469,327,1181,243,413)
        remove(1026,-474,413,1187,247,439)
        remove(1028,174,313,1185,603,621)
    found=set()
    def drop(o):
        if o.group=='hospital':
            a=local(o)
            # These end windows used to be embedded in the solid shaft.
            # Transfer them to the actual outer wall before opening the stair.
            if (abs(a[0]+a[3])==2113 and a[2] in (333,482)
                    and a[4]-a[1]==58 and mat('lv_stair') in o.mats):
                p=1 if a[0]>0 else -1
                b=183 if a[1]<250 else 430
                u,v=sorted((p*1185,p*1186))
                o.b=(*f.at(u,b,a[2]),*f.at(v,b+58,a[5]))
            if a==(-878,-548,138,878,548,154) or (a[1:3]==(-590,0) and a[4:]==(-107,154)):
                o.mats[5]=mat('in_clinic')
        if o.group=='hospital' and local(o) in old:
            found.add(local(o))
            return True
        return False
    f.s.boxes[:]=[o for o in f.s.boxes if not drop(o)]
    assert old==found,old-found


def _outside(f):
    """Use the outline of the existing long base and short upper wings."""
    S=f.solid
    B=f.box
    f.s.tier=0
    for side in (-1,1):
        def mirror(l,b,z,r,t,h,m='lv_clay',trim=False):
            a,c=sorted((l*side,r*side))
            return (B if trim else S)(a,b,z,c,t,h,m)
        # Existing north stair towers step back above the planted terrace.
        mirror(1157,107,0,1176,592,154)
        mirror(870,575,0,1157,592,140)
        mirror(870,107,0,885,575,140)
        mirror(878,-600,140,1176,-590,154,'in_clinic')
        mirror(1157,-600,154,1176,600,304,'plaster')
        mirror(1032,-469,327,1181,-5,413)
        mirror(1038,-24,310,1176,-5,327)
        mirror(1161,-5,310,1181,174,413)
        mirror(1026,-474,413,1187,174,439,'lv_limestone')
        mirror(1161,174,310,1185,603,621)
        mirror(1032,583,310,1161,603,621)
        mirror(1038,603,310,1056,672,621)
        mirror(1038,-24,310,1056,-5,621)
        mirror(1038,-5,439,1056,174,621)
        mirror(1038,174,439,1161,192,621)
        mirror(1028,174,609,1161,603,621,'ceiling')
        for z in (333,482):
            for b in (183,430):
                # Small wired-glass lights at the stair landings.
                mirror(1159,b,z,1161,b+58,z+94,'wc_smoke',True)
                mirror(1153,b-3,z-5,1161,b+61,z,'wc_sill',True)
                mirror(1156,b+27,z,1159,b+30,z+94,'wc_metal',True)
                mirror(1156,b,z+60,1159,b+58,z+64,'wc_metal',True)
        # Edge of the upper roof, above the low landing where the two
        # opposed flights meet. Do not fill the stairwell with solid roof.
        mirror(1176,-610,304,1190,610,327,'lv_limestone',True)
    for y in (-600,582):
        S(-1157,y,154,1157,y+18,304,'plaster')
    # The face of the planter is above floor level on the setback.
    S(-1038,-24,310,1038,-6,621,'lv_clay')
    S(-1038,654,310,1038,672,621,'lv_clay')
    S(-1056,-24,609,1056,672,621,'ceiling')
    S(-1176,-600,304,1176,-24,327,'lv_limestone',{4:'ceiling',5:'roof'})
    S(-1056,654,296,1056,672,310,'lv_limestone',{4:'ceiling',5:'in_clinic'})
    B(-1176,-610,304,1176,-600,327,'lv_limestone',{5:'roof'})
    for j in (-1,1):
        l,r=sorted((1056*j,1176*j))
        B(l,603,304,r,610,327,'lv_limestone',{5:'roof'})


def _slabs(f):
    S=f.solid
    f.s.tier=2
    # Central first-floor ceiling, below 154 HU, already exists.
    for b,t in ((-600,-548),(548,600)):
        S(-878,b,138,878,t,154,'stone',{4:'ceiling',5:'in_clinic'})
    for z,l,r,b,t in ((154,878,1176,165,429),(310,0,1176,168,428),
                       (466,0,1161,168,428)):
        outer=(1028,1152) if z==310 else (884,1008)
        base=-600 if z==154 else -24
        end=600 if z==154 else 654
        for sign in (-1,1):
            def slab(a,b,c,d):
                if c<=a or d<=b:return
                a,c=sorted((a*sign,c*sign))
                S(a,b,z-14,c,d,z,'wc_lime6',{4:'ceiling',5:'in_clinic'})
            if z==154:
                # Existing end pavilions fill the area south of the through aisle.
                slab(l,-107,r,b)
                slab(l,592,r,end)
                slab(l,t,r,592)
            else:
                slab(l,base,1038,b)
                slab(1038,base if z==310 else 192,r,b)
                slab(l,t,1038,end)
                slab(1038,t,r,583)
            slab(l,b,outer[0],t)
            if z==466:
                slab(outer[1],b,1038,t)
                slab(1038,192,r,t)
            else:slab(outer[1],b,r,t)


def _stairs(f):
    S=f.solid
    B=f.box
    s=f.s
    bounds=f.bounds(-1170,-592,1170,666)
    for k,(base,z,n,step,rise,start,direction,centre) in enumerate((
            (0,154,11,24,14,165,1,946),
            (154,310,13,20,12,428,-1,1090),
            (310,466,13,20,12,168,1,946))):
        stairs=[]
        for sign in (-1,1):
            mid=centre*sign
            l,r=mid-62,mid+62
            stairs.append((*f.at(mid,start,0)[:2],0,direction,124,n,step,rise))
            for j in range(n):
                a=start+direction*j*step
                b=min(a,a+step*direction)
                h=base+rise*(j+1)
                o=S(l,b,base,r,b+step,h,'wc_sill',{5:'lv_terrazzo'})
                o.nav_skip=True
                edge=a+2*direction
                B(l+1,edge-1,h,r-1,edge+1,h+1,'wc_metal')
            # A solid central spine prevents jumping through to the other
            # flight at half-height. Narrow steel rails follow the slope.
            for hand in (-1,1):
                x=mid+hand*57
                f.rail((x,start,base+rise+34),(x,start+(n-1)*step*direction,z+34),2.1)
                for j in (0,n//2,n-1):
                    a=start+j*step*direction
                    h=base+(j+1)*rise
                    f.rail((x,a,h),(x,a,h+34),1.65,'iron')
                    f.rail((x,a,h+25),(x+8*hand,a,h+25),1.45,'iron')
            # Block the drop at the low end from the new upper landing.
            a=start-9 if direction>0 else start
            S(l,a,z,r,a+9,z+44,'wc_lime6',{5:'wc_sill'})
            B(l-1,a-1,z+44,r+1,a+10,z+47,'wr_oak')
        voids=[]
        if k==0:voids.append(f.bounds(-1170,582,1170,666))
        else:
            voids.append(f.bounds(-1170,-592,1170,-6))
            for j in (-1,1):
                l,r=sorted((1038*j,1170*j))
                voids.append(f.bounds(l,583,r,666))
                if k==2:voids.append(f.bounds(l,-6,r,192))
        s.upper.append(dict(bounds=bounds,z=z,from_z=base,stairs=stairs,voids=voids,
                            _group='hospital',_tier=2))
    for sign in (-1,1):
        def wall(a,b,z,c,d,h):
            a,c=sorted((a*sign,c*sign))
            S(a,b,z,c,d,h)
        wall(1008,158,0,1028,438,609)
        wall(868,156,138,884,438,609)
        # Low ground-floor entrance from the existing side lobby.
        wall(1028,107,0,1157,158,140)
        wall(1008,120,0,1028,158,140)
        wall(884,107,117,1028,120,140)
        for z,h in ((0,140),(154,296),(310,452),(466,609)):
            f.lamp(945*sign,69,h,(86,107,109),221,True)
            if z:
                f.lamp(1038*sign,502,h,(112,97,68),224)


SIGNS=(
    ('weigh','215','体重管理门诊'),('eyes','','眼科'),('sono','','B 超室'),
    ('skin','','皮肤科'),('ob','','妇科'),('teeth','','口腔科'),('ent','','耳鼻喉科'),
    ('care','','传染病防治室'),('office','241','休复学手续办理'),('store','','库房'),
    ('rest','','请保持安静'),('reception','','护士站'),('pharmacy','','西药房'),
    ('deposit','','医保自助投递'),('cash','','挂号收费'),('out','','外科门诊'),
    ('exam','','检验科'),('inside','','急诊内科'),('obs','','观察室'),
    ('second','2','门诊'),('third','3','住院'),('fourth','4','住院'),
    ('low','1','门诊'),('call','','病房呼叫'),
)


def paints():
    from furniture import Face
    for key,num,txt in SIGNS:
        a=Face(512,164,'#585e5b')
        a.panel((3,3,508,160),'#d1d2c6',4)
        a.box((6,9,506,29),'#30615d')
        if num:
            a.box((6,24,134,157),'#305b59')
            a.label(71,89,num,58 if len(num)>1 else 81,'#dddaca','mono')
        start=135 if num else 8
        a.label((start+504)//2,87,txt,min(75,(476-start)//len(txt)),'#264444')
        for x in (16,496):
            a.oval((x-4,12,x+4,20),'#90978d')
        yield 'hp_'+key,a.result((256,128),3)
    a=Face(384,704,'#d7d7c6')
    a.label(192,43,'视  力  表',37,'#252a2a')
    for j,sz in enumerate((67,54,45,37,32,26,22,18,16,13,12)):
        y=116+j*53 if j<2 else 139+j*49
        for i in range(min(9,2+j)):
            step=min(90,280//(j+2))
            x=192+(i-(min(9,2+j)-1)*.5)*step
            dx,dy=((1,0),(0,1),(-1,0),(0,-1))[(i*3+j+i*j*7+j*j//3)%4]
            def v(m,n):return round(x+sz*(m*dx-n*dy)),round(y+sz*(m*dy+n*dx))
            def stroke(m,n,u,w):
                a.line((*v(m,n),*v(u,w)),'#1c2729',max(2,sz//5))
            stroke(-.41,-.5,-.41,.5)
            for k in (-.4,0,.4):stroke(-.44,k,.45,k)
    a.line((22,665,361,665),'#586260',2)
    yield 'hp_vision',a.result((256,512),4)
    a=Face(384,688,'#7b8782')
    a.panel((5,5,378,683),'#a2ada4',5)
    a.panel((46,47,336,158),'#293432',8,True)
    a.label(190,100,'投递凭证',46,'#afb8ac')
    a.panel((55,212,328,255),'#2a3133',8,True)
    a.line((5,298,377,298),'#4d5c59',6)
    a.panel((22,317,362,662),'#97a39a',4)
    a.oval((307,449,339,481),'#465351','#898e8a',3)
    a.line((323,456,323,474),'#242929',4)
    yield 'hp_chute',a.result((256,512),5)
    a=Face(448,136,'#254641')
    for i in range(2):
        for j in range(12):
            x,y=13+j*35,14+i*55
            a.panel((x,y,x+29,y+47),'#8b8e7d',3)
            a.oval((x+6,y+9,x+24,y+29),'#692c24' if i==0 and j in (3,11) else '#4b5950')
            a.box((x+5,y+34,x+24,y+39),'#b2afa2')
    yield 'hp_annunciator',a.result((256,64),4)
    a=Face(90,664,'#b7c0b4')
    for j in range(60):
        y=28+j*10
        a.line((8,y,42 if j%10==0 else (27 if j%5==0 else 19),y),'#284039',2)
        if j%10==0:a.label(62,y,str(200-j),20,'#284039','mono')
    yield 'hp_ruler',a.result((64,512),2)


class Bay:
    """Local u follows the facade, v points to the corridor."""
    def __init__(self,clinic,x,y,z,direction,depth,width,height):
        self.f=clinic
        self.x,self.y,self.z=x,y,z
        self.d,self.length,self.w,self.h=direction,depth,width,height
        self.face=3 if direction==1 else 2

    def rect(self,l,b,z,r,t,h,mat='wc_sill',side=None,top=None,solid=False):
        b,t=sorted((b*self.d+self.y,t*self.d+self.y))
        sides={}
        if side:sides[self.face]=side
        if top:sides[5]=top
        fn=self.f.solid if solid else self.f.box
        kw={} if solid else dict(fit=bool(side))
        out=fn(l+self.x,b,z+self.z,r+self.x,t,h+self.z,mat,sides,**kw)
        if solid and side:out.mode='fit'
        return out

    def prop(self,kind,model,u,v,z,yaw=0):
        self.f.prop(kind,model,self.x+u,self.y+v*self.d,self.z+z,
                    (yaw*self.d)%360)

    def light(self,x,y,col=(97,107,105),r=184,along=False):
        self.f.lamp(x+self.x,self.y+self.d*y,self.z+self.h,col,r,along)

    def door(self,key=None,offset=0,span=94):
        r=self.rect
        d=self.length
        a,b=offset-span//2,offset+span//2
        w=self.w//2-6
        col='wc_lime'+str(self.z)
        r(-w,d,0,a,d+14,self.h,col,solid=True)
        r(b,d,0,w,d+14,self.h,col,solid=True)
        r(a,d,108,b,d+14,self.h,col,solid=True)
        # Deep jambs and brass kick plates. An open leaf rests on one side
        # of the opening, allowing the full player hull through on either side.
        for l,h in ((a,a+3),(b-3,b)):
            r(l,d-2,0,h,d+16,107,'wc_metal')
        r(a,d-2,106,b,d+16,108,'wc_metal')
        for l,h in ((-w,a),(b,w)):
            r(l,d+14,4,h,d+16,12,'wc_plinth')
            r(l,d+14,36,h,d+17,42,'sage')
            r(l,d+17,40,h,d+18,42,'wr_zinc')
        if key:
            l,h=(-w,a) if offset>=0 else (b,w)
            half=min(39,(h-l-6)//2)
            x=(l+h)//2
            r(x-half,d+14,65,x+half,d+17,88,'iron','hp_'+key)
        else:
            x=-72 if offset>=0 else 72
            r(x-11,d+14,60,x+11,d+17,76,'wr_zinc','hp_call')
            r(x-5,d+17,56,x+5,d+18,60,'sage')

    def window(self,u=0,width=80,blind=0):
        # Existing mullions outside are backed by dark, dusty hospital blinds.
        # Build a secondary sash, jambs and a projecting sill on the inside.
        a=u-width//2
        b=a+width
        r=self.rect
        r(a,0,37,b,2,120,'iron','wc_blind'+str(blind))
        for x in (a,u-2,b-3):
            r(x,2,37,x+3,7,120,'wc_metal')
        r(a,2,97,b,8,101,'wc_sill')
        r(a-4,0,33,b+4,13,37,'wc_sill')
        r(a-3,0,120,b+3,7,124,'wc_return')

    def bed(self,x,v,rail=True,iv=0):
        self.prop('bed','_unique/hospital/hospital_bed',x,v,0,0 if self.d==1 else 180)
        self.rect(x-22,v-47,0,x+22,v+47,24,HIDE,solid=True)
        if rail:
            self.rect(x-27,0,43,x+27,4,57,'wc_metal','nr_oxygen')
            self.rect(x-28,0,57,x+28,6,59,'wc_sill')
        if iv:
            self.prop('iv','_unique/hospital/iv_pole',x+iv*36,v+28,0,13*(x%14))
            # The foot of an IV pole is a small, low wheel base.

    def cart(self,x,v,angle=0,clip=True):
        self.prop('medcart','_c17/hospital_cart01',x,v,17,angle)
        if clip:self.prop('clipboard','_interiors/clipboard01',x,v,34.13,angle)

    def desk(self,x,v,turn=0):
        self.prop('workdesk','_office/desk_01',x,v,0,90)
        self.rect(x-51,v-21,0,x+51,v+21,31,HIDE,solid=True)
        self.prop('chair','_interiors/chair_office2',x+3,v+40,0,-90+turn)
        self.rect(x-9,v+28,0,x+14,v+50,32,HIDE,solid=True)
        self.prop('monitor','_interiors/computer_monitor',x,v-8,32,90)
        self.prop('keyboard','_c17/computer01_keyboard',x,v+10,32,92)
        self.prop('clipboard','_interiors/clipboard01',x+34,v,32,17)
        self.prop('mug','/cs_office/coffee_mug',x-25,v-9,32,-23)

    def privacy(self,x,v,l=63):
        self.rect(x-2,v,self.h-12,x+2,v+l+40,self.h-8,'wc_metal')
        for u in (v+3,v+l-2,v+l+36):
            self.rect(x-1,u,self.h-8,x+1,u+2,self.h,'silver')
        # Two folded lengths, held back at the wall rather than in a doorway.
        self.rect(x-2,v+2,14,x+2,v+l,self.h-16,'nr_curtain')
        self.rect(x-4,v+2,58,x+4,v+l,65,'sage')
        for a in (v+4,v+l-5):
            self.rect(x-1,a,self.h-16,x+1,a+2,self.h-12,'silver')


def _wards(f):
    # There are 24 rooms and 64 beds in the design brief. Ward floors, door
    # positions and the mix of two- and three-bed rooms are interpretive.
    for z in (310,466):
        h=452 if z==310 else 609
        for d,y in ((1,-6),(-1,654)):
            b,t=sorted((y,y+252*d))
            for x in range(-696,697,232):
                f.solid(x-6,b,z,x+6,t,h,'wc_lime'+str(z))
            for j,x in enumerate(range(-580,581,232)):
                w=Bay(f,x,y,z,d,238,232,h-z)
                m=j+(6 if d<0 else 0)+(12 if z==466 else 0)
                w.door('rest' if j==(1 if z==310 else 4) else None)
                w.window(round(x/132)*132-x,76,m%2)
                w.light(0,160,None if m in (2,3,7,10,16,20) else
                        ((108,99,75) if m%3==1 else (78,99,104)),218)
                twin=j in ((0,4) if d>0 else (2,5))
                for u in ((-70,70) if twin else (-75,0,75)):
                    w.bed(u,73+(m%3)*4,True,1 if u<0 and m%3 else 0)
                a=1 if m%2==1 else -1
                if twin:
                    w.privacy(-a*26,12,76)
                    w.prop('chair','_interiors/chair_office2',-a*71,161,0,-64+(m%4)*40)
                    w.rect(-a*71-12,149,0,-a*71+12,173,30,HIDE,solid=True)
                if m in (1,4,8,11,14,17,20,22):
                    w.cart(76*a,163,-12+2*m%17,m%3!=0)
                elif m in (3,6,12,13,16,23):
                    w.prop('filebox','/cs_office/file_box',76*a,172,0,5*m%28)
                    w.prop('clipboard','_interiors/clipboard01',68*a,148,0,9*m)
                else:
                    w.rect(76*a-16,172,0,76*a+16,211,37,'wc_sill','lv_drawers',solid=True)
                    w.rect(76*a-17,171,37,76*a+17,212,39,'wr_zinc')
                    w.prop('mug','/cs_office/coffee_mug',76*a,185,39,-9*m)
        # Twin guard rails and repeated ceiling fixtures give the corridor
        # enough visual continuity to read both stair exits without waypoints.
        for j,x in enumerate(range(-780,781,156)):
            f.lamp(x,324,h,None if j in ((3,8) if z==310 else (1,4,5)) else
                   ((94,118,105) if j%3 else (108,93,74)),218)
        for side in (-1,1):
            x=side*790
            f.lamp(x,91,h,(103,108,94),186,True)
            f.lamp(x,539,h,(84,93,106),189,True)
            f.sign(x,(-6 if side<0 else 654),z+60,66,22,3 if side<0 else 2,
                   'hp_third' if z==310 else 'hp_fourth')
        # A desk and bed-call board at the western stair. Opposite side is
        # kept free for the emergency supply cabinet and stretcher access.
        f.prop('workdesk','_office/desk_01',-844,324,z,0)
        f.solid(-865,273,z,-823,375,z+32,HIDE)
        f.prop('chair','_interiors/chair_office2',-800,328,z,173)
        f.solid(-811,316,z,-788,340,z+34,HIDE)
        f.prop('monitor','_interiors/computer_monitor',-851,329,z+32,0)
        f.prop('keyboard','_c17/computer01_keyboard',-835,329,z+32,-3)
        f.prop('clipboard','_interiors/clipboard01',-842,289,z+32,62)
        f.prop('mug','/cs_office/coffee_mug',-853,356,z+32,17)
        f.sign(-868,324,z+70,96,22,1,'hp_annunciator')
        f.sign(-868,324,z+100,72,24,1,'hp_reception')
        f.prop('cooler','_interiors/water_cooler',-856,235,z,0)
        f.prop('bin','_interiors/trashcan01',-846,400,z,21)
        if z==310:
            f.prop('sofa','_interiors/sofa02',841,324,z,180)
            f.solid(822,273,z,860,375,z+32,HIDE)
            f.sign(868,324,z+74,80,25,0,'hp_rest')


def _weigh(w):
    # Platform and column, measuring head and telescoping rail.
    r=w.rect
    x=59
    r(x-20,10,0,x+20,50,6,'wr_zinc',solid=True)
    r(x-17,21,6,x+17,48,7,'wc_smoke')
    r(x-4,11,6,x+4,19,98,'wc_sill','hp_ruler')
    r(x-4,13,88,x+4,41,91,'wc_metal')
    r(x-13,11,39,x+13,20,51,'wc_return','wc_smoke')
    for a in (-9,-6,5,8):
        r(x+a,20,41,x+a+2,21,43,'wc_sill')
    # A stowed measuring tape hanging from a hook by the platform.
    r(x+35,0,65,x+38,5,68,'wr_zinc')
    r(x+33,4,24,x+40,5,67,'paper','hp_ruler')
    w.desk(-47,118,14)
    w.prop('cooler','_interiors/water_cooler',-117,54,0,0)


def _eyes(w):
    r=w.rect
    r(48,0,33,111,6,127,'wc_metal','hp_vision')
    r(46,0,127,113,15,131,'wc_return')
    r(49,7,125,110,14,127,'tube')
    w.desk(-61,109,-8)
    for j in range(4):
        r(46+j*20,400,0,59+j*20,403,1,'sage')
    w.prop('chair','_interiors/chair_office2',81,382,0,-96)
    r(69,370,0,93,394,31,HIDE,solid=True)


def _chair_light(w):
    # Jointed examination light, shade, grip and instrument tray.
    r=w.rect
    r(-114,55,0,-86,84,7,'wc_metal')
    r(-105,65,7,-97,73,103,'wc_return')
    r(-110,58,89,-91,79,99,'sage')
    r(-104,66,103,-62,72,108,'wc_metal')
    r(-68,65,107,-60,117,113,'wc_sill')
    r(-67,109,86,-61,115,108,'wc_metal')
    r(-79,102,81,-49,122,88,'sage')
    r(-76,104,78,-52,120,81,'wc_sill')
    for x in (-72,-63):
        r(x,105,77,x+7,119,78,'tube')
    r(-83,112,74,-79,115,85,'iron')
    r(-98,54,45,-81,61,51,'wc_metal')
    r(-106,46,51,-78,69,55,'wc_sill')


def _specialty(w,key,j):
    r=w.rect
    if key=='weigh':_weigh(w)
    elif key=='eyes':_eyes(w)
    elif key in ('office','care'):
        w.desk(53,116,18)
        for i in (-104,-65,-26):
            w.prop('drawers','/cs_office/file_cabinet1',i,16,0,90)
            r(i-10,2,0,i+10,29,61,HIDE,solid=True)
        w.prop('filebox','/cs_office/file_box',-103,57,0,15)
        w.prop('filebox','/cs_office/file_box',-99,83,0,7)
        w.prop('clipboard','_interiors/clipboard01',-63,80,0,122)
        # service window, angled offer of a form, raised side panels
        r(-133,219,0,-4,245,40,'wc_sill',solid=True)
        r(-133,218,40,-2,246,43,'wr_oak')
        r(-133,221,43,-125,235,142,'wc_metal')
        r(-14,221,43,-6,235,142,'wc_metal')
        r(-125,221,101,-14,235,142,'wc_lime154')
        w.prop('clipboard','_interiors/clipboard01',-73,235,43,12)
    elif key=='store':
        for x in (-83,83):
            r(x-35,5,0,x+35,116,100,'wr_zinc','lv_boxes',solid=True)
            for i in range(2):
                w.prop('filebox','/cs_office/file_box',x-19+38*i,83,100,5*i)
        w.cart(-15,207,-8)
        w.prop('mop','_unique/mopbucket01',49,241,0,26)
    else:
        w.bed(-55,82,True,1 if key in ('ob','sono') else 0)
        if key in ('teeth','ent'):_chair_light(w)
        w.privacy(-1,39,93)
        w.cart(-92,156,-7)
        w.desk(68,113,12-j*3)
        # End of the exam area is screened by a fixed return. A full
        # second opening on the right lets players pass the working desk.
        r(-134,208,0,23,222,142,'wc_lime154',solid=True)
        r(-134,222,2,23,225,10,'wc_return')
        r(-110,222,61,-9,225,86,'wr_zinc','nr_oxygen')
    if key=='eyes':
        for x in (-108,-73):
            w.prop('drawers','/cs_office/file_cabinet1',x,255,0,90)
            r(x-10,241,0,x+10,268,61,HIDE,solid=True)
    elif key!='store':
        # One waiting bank per bay, away from both the doorway and beds.
        v=w.length-70
        w.prop('sofa','_interiors/sofa02',-108,v,0,0)
        r(-128,v-51,0,-88,v+51,32,HIDE,solid=True)
        if j%2:
            w.prop('bin','_interiors/trashcan01',110,w.length-37,0,13)
        else:
            w.prop('filebox','/cs_office/file_box',104,w.length-36,0,7)
    if w.length>440 and key!='eyes':
        # The front range extends to the lower terrace.
        w.prop('chair','_interiors/chair_office2',103,351,0,165)
        r(91,339,0,115,363,34,HIDE,solid=True)
        r(74,239,0,134,302,38,'wc_sill','lv_drawers',solid=True)
        r(72,238,38,134,304,41,'wr_zinc')
        w.prop('filebox','/cs_office/file_box',98,265,41,16)


def _consulting(f):
    z,h=154,296
    for d,y,depth,names in ((1,-582,540,('eyes','teeth','weigh','skin','ent')),
                            (-1,582,379,('care','ob','sono','office','store'))):
        b,t=sorted((y,y+(depth+14)*d))
        for x in range(-700,701,280):
            f.solid(x-6,b,z,x+6,t,h,'wc_lime154')
        for j,(x,key) in enumerate(zip(range(-560,561,280),names)):
            w=Bay(f,x,y,z,d,depth,280,h-z)
            w.door(key,20,100)
            w.window(-39,115,(j+1)%2)
            w.light(18,90,((116,116,105) if j%2 else (87,109,104)),224)
            w.light(9,depth-76,None if key in ('ent','store','skin') else (84,97,102),198)
            if d==1:w.light(-46,280,(74,79,73),175,True)
            _specialty(w,key,j)
    # A long double-loaded patient hall. The interrupted seats and lighting
    # leave a continuous lane even when two players pass a group of infected.
    for j,x in enumerate(range(-750,751,150)):
        f.lamp(x,84,296,None if j in (2,8) else (99,121,107),237)
    for sign in (-1,1):
        for y in (-417,-222):
            f.lamp(921*sign,y,h,(105,114,100),196,True)
            f.prop('sofa','_interiors/sofa02',735*sign,y,z,0 if sign==1 else 180)
            x=735*sign
            f.solid(x-20,y-51,z,x+20,y+51,z+31,HIDE)
        # Wall-mounted room strip; no arrows into closed wings.
        f.sign(706*sign,-321,z+65,74,23,1 if sign==1 else 0,'hp_second')
        f.sign(706*sign,330,z+62,74,23,1 if sign==1 else 0,'hp_second')
        f.lamp(782*sign,416,h,(102,93,75),204,True)
        f.prop('mop','_unique/mopbucket01',1105*sign,-393,z,154 if sign==1 else 22)
        f.prop('cooler','_interiors/water_cooler',723*sign,-326,z,0 if sign==1 else 180)
        f.prop('bin','_interiors/trashcan01',732*sign,-520,z,16)
        for v in (-465,-291,-117):
            a=1157*sign
            f.sign(a,v,z+39,131,82,0 if sign>0 else 1,'wc_blind1')
            l,r=sorted((1145*sign,1157*sign))
            f.box(l,v-70,z+35,r,v+70,z+39,'wc_sill')
            l,r=sorted((1149*sign,1155*sign))
            f.box(l,v-2,z+39,r,v+2,z+121,'wc_metal')



def _foyer(f):
    # Put the receipt slot on the lobby wall, outside the initial sight line
    # through the door. The existing switch is mounted on a different wall.
    S=f.solid
    B=f.box
    S(96,-303,6,130,-262,75,'wc_metal')
    B(94,-305,75,130,-260,79,'wc_sill')
    f.sign(96,-282,10,38,62,0,'hp_chute')
    f.sign(130,-282,84,72,22,0,'hp_deposit')
    B(88,-296,49,94,-269,51,'wr_zinc')
    for x,y,k,side in ((324,-96,'cash',3),(639,-96,'pharmacy',3),
                       (-348,-96,'inside',3),(-319,96,'obs',2)):
        f.sign(x,y,70,86,24,side,'hp_'+k)
    for sign in (-1,1):
        f.sign(955*sign,107,118,70,19,2,'hp_low')
        for z,key,b in ((154,'second',582),(310,'third',-5),(466,'fourth',654)):
            f.sign((1091 if z==310 else 947)*sign,b,z+58,70,23,2 if b>0 else 3,'hp_'+key)


def install(s):
    if hasattr(s,'clinic_decks'):return
    if hasattr(s,'chapter') and s.chapter!=11:return
    old=s.group,s.tier
    try:
        s.group,s.tier='hospital',0
        f=Clinic(s)
        _open(f)
        _outside(f)
        _slabs(f)
        _stairs(f)
        _foyer(f)
        _consulting(f)
        _wards(f)
        for title,a,b,z,yaw in (('校医院 · 二楼门诊',15,-135,154,267),
                                ('校医院 · 四楼护士站',-684,323,466,180)):
            s.points.append((title,f.x+a,f.y+b,yaw,z))
        s.clinic_decks=(154,310,466)
    finally:
        s.group,s.tier=old


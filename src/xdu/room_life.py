"""Occupied, non-interactive interiors made in the room's local frame.

The native pickups remain at their old supports. Large floor models have a
matching clipped core. Small stationery, hems, keys and handwheels have no
player clip. Both maps at a transition build the same detail in campus space.
"""
from math import cos, sin, tau
from source import HIDE
from .fixtures import rod
from .lakeside import _Frame


class Furnish:
    def __init__(self,r):
        self.r=r
        self.prop=r.prop
        self.light=r.light

    def part(self,*dims,face=None,solid=False):
        side={face[0]:face[1]} if face else None
        return self.r.box(*dims,solid=solid,sides=side,fit=bool(side))

    def bar(self,p,q,r=1.2,key='iron',n=4):
        rod(self.r.s,self.r.point(*p),self.r.point(*q),r,key,n)

    def floor(self,kind,model,x,y,angle,width,depth,height,offset=0):
        # Width and depth refer to the oriented footprint. Use the base,
        # never the sometimes much higher pivot, for the collision box.
        self.prop(kind,model,x,y,6+offset,angle)
        self.r.box(x-width,y-depth,6,x+width,y+depth,6+height,HIDE)

    def enamel(self,box,side,key):
        self.part(*box,'wc_metal',face=(side,'shift_'+key))

    def cloth(self,x,y,z,dx,dy,drop,key):
        # Two different hems folded over the return of a support. Wrinkles
        # follow the rail, with a separate silhouette on each side.
        def pt(u,v,w):
            return self.r.point(x+dx*u-dy*v,y+dy*u+dx*v,z+w)
        last=None
        for i,ripple in enumerate((0,1.2,-.2,.75,1.94,.2,1.1,0)):
            u=-12.25+i*3.5
            line=(pt(u,-1.6,-drop*.51),pt(u,-1.84,1.54),pt(u,1.95,1.61),
                  pt(u+.5,2.1+ripple,-drop+.22*u+ripple))
            if last:
                for j in range(3):
                    q=(last[j],line[j],line[j+1],last[j+1])
                    for t in (q[:3],(q[0],q[2],q[3])):
                        self.r.s.facet(t,key)
                        self.r.s.facet(t[::-1],key)
            last=line

    def office(self):
        # Swipe-key board in the booth, a five-by-two grid of hooks. Three
        # empty ones. The register and the owner's phone sit on the return.
        b=self.part
        b(204,31,58,210,127,122,'wr_oak',face=(0,'shift_keys'))
        for j,h in enumerate((103,79)):
            for k in range(5):
                y=111-16*k
                b(198,y-1,h,204,y+1,h+2,'iron')
                if (k+j*3)%4==0:continue
                self.bar((200,y,h),(200,y,h-10),1,'wr_zinc')
                b(198,y-2,h-15,201,y+2,h-8,('ws_seagreen','wr_oak','ms_olive')[k%3])
        self.floor('drawers','/cs_office/file_cabinet1',187,57,180,12,10,60)
        self.prop('landline','_interiors/phone',45,-138,42,104)
        self.prop('clipboard','_interiors/clipboard01',84,-119,42,18)
        self.prop('desklamp','_interiors/lamp_table01',17,-142,41.4,38)
        self.light(16,-136,66,(114,80,45),132)
        self.floor('cooler','_interiors/water_cooler',-188,-54,0,8,7,64)
        # A desk clock at the end of the upper counter, not a floating decal.
        b(-210,-105,81,-204,-63,123,'iron',face=(1,'oa_clock'))
        b(-209,102,48,-204,150,112,'wood',face=(1,'hl_paper0'))
        self.bar((-206,101,115),(-206,151,115),1.9,'wr_zinc')

    def swim(self):
        b=self.part
        # Run a continuous splashback above the fixed bench. Two towels
        # hang on a real rail, with uneven folds and their back hems visible.
        b(205,-126,59,208,92,133,'nt_wall')
        for y in (-111,-7,77):b(191,y-2,109,205,y+2,114,'wr_zinc')
        self.bar((192,-120,112),(192,90,112),1.5,'iron',6)
        self.cloth(192,-72,112,0,1,40,'nt_towel')
        self.cloth(192,21,112,0,1,48,'nt_fold')
        self.prop('towel','_interiors/towel_rack',205,55,65,180)
        # The cubby between the two door arcs is a wet return, with a
        # grate, folded towel and a pair of sandals left on the floor.
        b(-43,-146,6,43,-116,38,'wc_metal',face=(3,'ed_louvre'),solid=True)
        b(-46,-147,38,46,-111,42,'wr_zinc')
        b(-35,-148,83,35,-144,102,'iron',face=(3,'nt_returns'))
        for j in range(3):
            b(-27+j,-141,42+4*j,9,-117+j,46+4*j,('nt_towel','nt_fold')[j%2])
        self.prop('crate','_junk/plasticcrate01a',27,-128,49.5,0)
        for x,y,a in ((-20,-97,27),(-6,-99,5)):
            self.prop('shoe','_junk/shoe001a',x,y,8,a)
        for x in (-20,14,48,82,116,150):
            b(x-6,98,76,x+6,99,81,'wc_sill')
        b(-86,84,6,157,95,7,'iron',face=(5,'shift_trench'))
        self.light(196,-11,134,(47,76,76),166)

    def stage(self):
        b=self.part
        # Repair cases and a return rail inside C24. Nothing sticks out
        # behind the gun counter or in front of the 90 degree exit turn.
        self.floor('case','_fairgrounds/anvil_case_casters_64',126,-16,0,15,30,34)
        self.floor('case','_fairgrounds/anvil_case_32',124,40,-6,14,14,31)
        self.prop('case','_fairgrounds/anvil_case_32',126,-19,41)
        self.prop('cone','_fortifications/orange_cone001_reference',121,79,6,-8)
        self.prop('clipboard','_interiors/clipboard01',124,41,38,5)
        self.floor('mop','_unique/mopbucket01',-118,81,13,11,10,27)
        self.enamel((140,-48,99,144,46,122),0,'kit')
        b(136,52,70,144,112,114,'wood',face=(0,'hl_board'))
        b(135,75,76,136,97,108,'paper',face=(0,'hl_paper1'))
        self.bar((139,-137,103),(139,-52,103),1.42,'wr_zinc')
        for y in (-130,-67):b(139,y,100,144,y+2,105,'iron')
        self.cloth(139,-99,103,0,1,45,'sage')
        self.prop('extinguisher','/cs_office/fire_extinguisher',-143,37,31)
        self.light(101,2,116,(99,70,39),161)

    def night_desk(self):
        b=self.part
        # Fixed ticket window and small wall of pressed-steel mailboxes.
        b(-185,91,64,-115,94,118,'iron',face=(2,'sh_privacy'))
        for a in (-178,-149,-120):b(a,88,64,a+3,91,118,'wr_zinc')
        b(-185,87,61,-115,96,64,'wr_oak')
        self.enamel((-105,85,123,-15,90,146),2,'evening')
        self.prop('landline','_interiors/phone',-169,106,49,-36)
        self.prop('clipboard','_interiors/clipboard01',-135,149,49,20)
        self.floor('chair','_interiors/chair_office2',-181,49,120,11,11,30)
        b(-224,-168,34,-207,11,121,'iron',solid=True)
        for j in range(5):
            y=-163+j*34
            for k in range(4):
                h=39+19*k
                colour=('wc_metal','wr_zinc','wc_metal','iron')[(j+2*k)%4]
                b(-207,y,h,-204,y+32,h+18,colour)
                b(-204,y+4,h+11,-202,y+28,h+13,'iron')
                if (j+k)%4:
                    b(-202,y+9,h+3,-201,y+22,h+8,'paper')
        self.floor('filegroup','_interiors/file_cabinet1_group',200,102,180,12,30,61)
        self.prop('filebox','/cs_office/file_box',199,109,69,90)
        self.floor('bin','_interiors/trashcan01',-38,-160,0,11,11,51)
        b(199,69,93,224,136,97,'wr_oak')
        self.prop('coffeemaker','_interiors/coffee_maker',211,96,97,180)
        self.prop('mug','/cs_office/coffee_mug',206,120,97,42)
        self.light(-149,68,120,(66,80,71),219)

    def laundry(self):
        b=self.part
        # The drain and the return of the north partition leave a service
        # gap for the hoses. Each machine has a separate collision core.
        for x in (128,166):
            self.floor('washer','_interiors/washer',x,-169,90,15,15,52)
            self.bar((x,-188,78),(x,-188,37),1.55,'wr_zinc')
            self.bar((x,-188,78),(x,-175,78),1.5,'wr_zinc')
            b(x-1,-178,75,x+2,-173,81,'iron')
        b(103,-190,87,188,-146,91,'wc_flat')
        b(104,-150,84,186,-147,87,'iron')
        for x in (106,181):b(x,-188,62,x+3,-185,87,'iron')
        self.prop('crate','_junk/plasticcrate01a',124,-168,98.5,9)
        for j in range(2):b(145+j*2,-182,91+j*4,175,-157,95+j*4,('nt_fold','nt_towel')[j])
        self.enamel((98,-147,103,180,-143,124),3,'wash')
        for x in (105,168):b(x,-151,91,x+2,-148,120,'iron')
        b(87,-147,6,199,-136,7,'iron',face=(5,'shift_sump'))
        self.floor('mop','_unique/mopbucket01',-171,-123,30,10,11,26)
        self.prop('shoe','_junk/shoe001a',-169,-150,8,58)
        self.floor('bin','_interiors/trashcan01',-93,146,0,11,11,50)
        self.bar((-174,-173,139),(-174,-71,139),1.5,'wr_zinc')
        for y in (-170,-79):self.bar((-174,y,139),(-174,y,162),1,'wc_metal')
        self.cloth(-174,-96,139,0,1,64,'nt_fold')
        self.cloth(-174,-145,139,0,1,72,'ws_fabric')
        self.light(103,-98,106,(55,73,90),181)

    def pump(self):
        # Straps follow the actual circumference of the pressure vessels.
        b=self.part
        for y in (66,-17):
            f=_Frame(self.r.s,*self.r.xy(146,y),self.r.yaw,self.r.z)
            for h in (27,84):
                f.lathe(0,0,0,[(h-1,30,'iron'),(h,31,'iron'),(h+3,31,'wc_metal'),
                               (h+4,30,'iron')],12,vertical=True,ends=False)
            # Recess the fittings into the side of the pressure tank.
            # The door centreline runs at local x=86. Keep the visible
            # handwheel beyond the full standing hull at that line.
            self.bar((115,y,69),(121,y,69),4,'wr_zinc',8)
            b(111,y-9,60,115,y+9,78,'iron',face=(0,'shift_dial'))
            self.bar((110,y,37),(121,y,37),4,'wc_metal',6)
            rim=[(111,y+13*cos(tau*i/12),37+13*sin(tau*i/12)) for i in range(12)]
            for i,p in enumerate(rim):
                self.bar(rim[i-1],p,1.43,'rb_red')
                if not i%4:self.bar((111,y,37),p,1.2,'rb_red')
            self.r.box(110,y-13,24,114,y+13,50,HIDE)
        b(-77,185,97,51,189,161,'wr_oak',face=(2,'shift_water'))
        b(74,174,28,124,189,117,'wc_metal',face=(2,'sh_breaker'),solid=True)
        for x in (84,108):
            self.bar((x,181,117),(x,181,153),2.3,'iron',5)
            self.bar((x,181,153),(x,189,153),2.3,'iron',5)
        b(78,170,100,119,174,106,'wr_zinc')
        self.prop('extinguisher','/cs_office/fire_extinguisher',-180,133,31)
        self.floor('crate','_industrial/pallet_barrels_water01_single',-161,-99,0,12,12,44)
        self.prop('lantern','_unique/spawn_apartment/lantern',-161,-99,51,12)
        self.light(-161,-99,66,(118,74,36),198)

    def seminar(self):
        b=self.part
        # A real chalk trough accumulated small broken pieces and two erasers.
        b(217,-94,37,223,99,133,'wr_oak')
        b(215,-90,41,217,95,129,'iron',face=(0,'blackboard'))
        b(208,-92,37,217,97,40,'wr_zinc')
        b(207,-93,37,209,97,42,'iron')
        for y in (-29,15):
            b(210,y,40,215,y+9,42,'sage')
            b(210,y,42,215,y+9,44,'wr_oak')
        for y,x in ((-5,212),(-12,211),(30,213),(61,210)):
            self.bar((x,y,40.6),(x+.6,y+4,40.6),.67,'paper',5)
        self.light(165,10,117,(91,87,64),138)
        # Deep sides, recessed back and individual shelves around openings.
        b(-194,82,6,-186,163,123,'wood')
        for y in (82,160):b(-186,y,6,-146,y+3,123,'wood')
        for h in (6,34,62,90,119):
            b(-186,85,h,-146,160,h+4,'wr_oak')
            b(-146,82,h,-144,163,h+4,'wood')
        self.r.box(-194,82,6,-146,163,123,HIDE)
        for j,y in enumerate((99,125,148)):
            for k,h in enumerate((10,38,66,94)):
                if (j+k)%4==1:continue
                if not j and not k:
                    self.prop('filebox','/cs_office/file_box',-162,98,h,0)
                else:
                    self.prop('books','_interiors/books0'+str(1+(j+k)%2),-166,y,h,90)
        self.prop('books','_interiors/books01',-116,122,6,36)
        self.floor('chair','_interiors/foldingchair',189,-131,12,9,9,33)
        self.floor('chair','_interiors/chair_cafeteria_atrium',115,80,11,10,10,33)
        self.floor('chair','_interiors/chair_cafeteria_atrium',50,81,-19,9,10,33)
        b(-108,164,59,1,171,129,'wood',face=(2,'hl_board'))
        for i,x in enumerate((-98,-64,-32)):
            b(x,163,66+5*i,x+24,164,104+5*i,'paper',face=(2,f'hl_paper{i}'))
        self.prop('extinguisher','/cs_office/fire_extinguisher',-222,-62,27)

    def archive(self):
        b=self.part
        # Freestanding return stacks, with shelving visible down both sides.
        for j,x in enumerate((114,165)):
            self.r.box(x-21,-174,6,x+21,-93,125,HIDE)
            for a in (x-22,x+19):b(a,-174,6,a+3,-90,125,'wood')
            b(x-19,-174,6,x+19,-170,125,'iron')
            for k,z in enumerate((6,35,64,93,122)):
                b(x-19,-170,z,x+19,-88,z+3,'wr_oak')
                if k==4:continue
                if (j+k)%2:
                    self.prop('books','_interiors/books02',x-6,-94,z+3,0)
                    b(x+9,-124,z+3,x+17,-96,z+25,'svc_sage',face=(3,'oa_file'))
                else:
                    self.prop('filebox','/cs_office/file_box',x+1,-101,z+3,0)
            self.prop('filebox','/cs_office/file_box',x,-142,125,2+3*j)
        self.floor('filegroup','_office/filecabinet01group',-241,-111,0,12,30,59)
        self.prop('filebox','/cs_office/file_box',-243,-126,69,0)
        self.floor('drawers','/cs_office/file_cabinet1',-241,-154,0,12,10,58)
        self.enamel((-272,-163,98,-267,-78,119),1,'return')
        self.floor('papers','/cs_militia/newspaperstack01',207,130,13,10,10,22)
        self.floor('papers','/cs_militia/newspaperstack01',236,137,0,11,10,22)
        self.prop('papers','/cs_militia/newspaperstack01',238,137,30.6,2)
        self.light(113,-92,125,(92,74,47),172)

    def printshop(self):
        b=self.part
        self.prop('printer','_interiors/printer',147,122,45,-90)
        # A multi-function copier with a recessed tray and raised scanner lid.
        b(-187,38,6,-141,111,53,'wc_flat',solid=True)
        b(-189,37,53,-139,112,57,'wc_metal')
        b(-186,46,57,-169,104,68,'wc_flat')
        b(-169,46,57,-141,72,68,'wr_zinc')
        b(-168,77,57,-148,102,60,'paper')
        b(-185,39,68,-143,110,72,'wc_metal')
        b(-181,44,72,-147,105,78,'wc_flat')
        for h in (11,25,39):
            b(-141,41,h,-139,108,h+11,'wr_zinc')
            b(-139,65,h+5,-137,84,h+8,'iron')
        b(-143,48,68,-137,68,74,'iron',face=(1,'oa_blue'))
        self.enamel((-189,20,110,-185,129,137),1,'copy')
        self.floor('papers','/cs_militia/newspaperstack01',-153,131,10,12,12,23)
        self.prop('papers','/cs_militia/newspaperstack01',-153,131,30.6,4)
        self.prop('clipboard','_interiors/clipboard01',-166,71,78,-26)
        self.floor('bin','_interiors/trashcankitchen01',165,-108,0,9,9,36)
        self.prop('papers','_junk/garbage_newspaper001a',136,-66,7.7,28)
        self.light(-139,72,94,(49,71,75),169)


    def workshop(self):
        b=self.part
        # A shadow board with real projecting hooks. One holder is empty.
        b(13,164,57,169,170,133,'wc_metal',face=(2,'shift_peg'))
        for i,x in enumerate((27,42,57,72,87,102,117,132,147)):
            h=118-5*(i%2)
            b(x-1,157,h,x+1,164,h+2,'wr_zinc')
            if i==3:continue
            d=h-23-3*(i%3)
            self.bar((x,159,d),(x,159,h),1.4,'wr_zinc')
            if i<5:
                self.bar((x,159,d-10),(x,159,d+6),3.3,('iron','svc_oxide','sage')[i%3],6)
            else:
                b(x-4,157,d-3,x+4,161,d+1,'wr_zinc')
                for k in (-4,2):b(x+k,157,d-8,x+k+2,161,d-3,'wr_zinc')
        # Reels of cable, an old vice and the return of the shop counter.
        b(-35,105,6,43,153,42,'svc_steel',solid=True)
        b(-38,103,42,45,156,48,'wr_oak')
        b(-15,111,48,25,139,53,'iron')
        for y in (113,132):
            b(-10,y,53,20,y+5,68,'so_blue')
            b(-13,y-1,68,23,y+6,71,'wr_zinc')
        self.bar((5,99,59),(5,142,59),2.7,'wr_zinc',6)
        self.bar((8,100,54),(-4,100,77),1.4,'iron')
        self.prop('clipboard','_interiors/clipboard01',-27,123,48,43)
        self.floor('case','_fairgrounds/anvil_case_casters_32',-166,-102,8,14,14,34)
        self.prop('breaker','_lab/powerbox02b',-191,-127,87)
        self.bar((-194,-127,99),(-194,-127,136),1.4,'wc_metal')
        self.floor('crate','_junk/plasticcrate01a',163,82,15,7,11,12,7.5)
        self.light(61,112,109,(112,81,44),172)

    def ward(self):
        b=self.part
        # Leave the wheeled cart visible in the gap between the curtains.
        self.floor('iv','_unique/hospital/iv_pole',125,106,0,7,7,55)
        self.prop('monitor','_interiors/computer_monitor',122,142,40.1,-116)
        self.bar((124,143,51),(128,155,47),.9,'iron')
        self.bar((128,155,47),(126,159,17),.9,'iron')
        self.bar((126,159,17),(157,158,11),.9,'iron')
        self.enamel((105,182,67,193,188,89),2,'rest')
        for x in (109,182):b(x,188,71,x+4,192,86,'iron')
        for j in (0,1,2):
            self.bar((86+j*7,85,128),(86+j*7,85,134),1,'wr_zinc')
        self.cloth(92,85,128,1,0,74,'ws_fabric')
        self.prop('clipboard','_interiors/clipboard01',66,153,50,84)
        self.floor('bin','_interiors/trashcankitchen01',166,-137,0,9,9,36)
        self.floor('cooler','_interiors/water_cooler',-199,-124,0,8,7,62)
        self.floor('chair','_interiors/foldingchair',-157,-137,64,9,9,33)
        b(-224,-182,68,-220,-100,127,'wc_metal',face=(1,'hl_board'))
        b(-220,-171,73,-218,-144,116,'paper',face=(1,'hl_paper1'))
        b(-220,-134,82,-218,-108,121,'paper',face=(1,'hl_paper2'))
        self.light(111,125,105,(54,75,79),161)

    def dining(self):
        b=self.part
        # The temporary serving corner at the training centre. Staff fold
        # down the metal shutter after service. No imaginary campus shop name.
        self.enamel((-91,108,107,0,113,130),2,'food')
        self.prop('register','_interiors/cashregister01',19,-142,40,98)
        self.prop('pot','_c17/metalpot001a',-1,-157,46.8,0)
        self.prop('plate','_fairgrounds/garbage_paper_plate',-21,-160,40,0)
        self.prop('mealbox','_junk/garbage_fastfoodcontainer01a',1,-131,41,59)
        self.prop('mealbox','_junk/garbage_fastfoodcontainer01a',0,-130,43,61)
        self.prop('vent','_furniture/kitchen_vent1',0,-177,146,90)
        self.floor('bin','_interiors/trashcankitchen01',-163,-133,0,9,9,37)
        # Stack several steel canteen trays on a narrow, braced trolley.
        b(-198,-92,6,-156,42,14,'iron',solid=True)
        for x in (-194,-164):
            for y in (-89,34):b(x,y,14,x+4,y+4,60,'wc_metal')
        for h in (29,57):b(-198,-92,h,-156,42,h+4,'wr_zinc',solid=True)
        for k,y in enumerate((-86,-50)):
            for j in range((6,3)[k]):
                b(-189,y,61+j*2,-161,y+29,63+j*2,('wc_metal','silver')[j%2],face=(5,'trays'))
        self.prop('crate','_junk/plasticcrate01a',-176,12,68.5,0)
        self.prop('bottle','_junk/garbage_glassbottle003a',-171,-33,73.4,40)
        self.floor('chair','_interiors/chair_cafeteria_atrium',168,31,174,11,10,33)
        self.floor('chair','_interiors/chair_cafeteria_atrium',163,-15,137,11,10,33)
        self.light(-50,83,114,(116,68,38),167)

    def parcels(self):
        b=self.part
        # A loaded cage trolley at the end of the aisle; an offset stack
        # staggered away from the rail, leaving room to see its wheels.
        self.floor('trolley','_fairgrounds/metal_cart',196,-31,0,13,54,73)
        self.enamel((219,-83,93,223,8,116),0,'post')
        self.floor('box','/cs_office/cardboard_box01',158,-7,8,10,10,18)
        self.prop('parcel','/cs_office/cardboard_box01',158,-6,25.3,-4)
        self.floor('box','_junk/cardboard_box04',38,120,0,17,19,24,13.1)
        self.prop('box','_junk/cardboard_box07',42,125,36.2,31)
        self.prop('box','_junk/cardboard_box07',35,109,36.2,-2)
        self.floor('bin','_interiors/trashcankitchen01',-200,-121,0,10,10,36)
        self.prop('clipboard','_interiors/clipboard01',-42,107,92,20)
        b(-150,159,66,-74,163,122,'wc_metal',face=(2,'hl_board'))
        for k,x in enumerate((-142,-111)):
            b(x,157,72+4*k,x+24,159,110+4*k,'paper',face=(2,'hl_paper'+str(k)))
        self.light(141,-15,95,(99,75,51),143)

    def team(self):
        b=self.part
        b(-224,-59,28,-219,55,103,'wr_oak')
        b(-219,-55,31,-217,51,100,'sage',face=(1,'shift_play'))
        b(-219,-56,27,-212,55,31,'wr_zinc')
        for x in (-10,74,157):b(x,-192,100,x+4,-176,105,'wc_metal')
        self.bar((-12,-176,103),(163,-176,103),1.5,'wr_zinc',6)
        self.cloth(43,-176,103,1,0,52,'ws_fabric')
        self.cloth(94,-176,103,1,0,56,'d7_shirt')
        self.prop('holdall','_unique/airport/luggage4',14,-151,28,15)
        for x,a in ((40,30),(49,3)):
            self.prop('shoe','_junk/shoe001a',x,-119,8,a)
        self.prop('bottle','_junk/garbage_glassbottle003a',89,-149,34.4)
        self.prop('clipboard','_interiors/clipboard01',156,-152,28,24)
        self.floor('cooler','_interiors/water_cooler',-189,82,0,8,7,63)
        for x,y in ((-200,-113),(-183,-138),(-171,-109)):
            self.prop('cone','_fortifications/orange_cone001_reference',x,y,6,x%37)
        self.light(67,-121,116,(73,77,66),179)


def install(r):
    start=len(r.s.boxes),len(r.s.surfaces),len(r.s.props)
    use=(
        'office','swim','stage','night_desk','laundry','pump','seminar',
        'archive','printshop','workshop','ward','dining','parcels','team'
    )[r.index-1]
    t=Furnish(r)
    getattr(t,use)()
    from . import room_floor, room_front
    room_floor.finish(r)
    room_front.fit(r)
    r.spec['furnishing']=(use,len(r.s.boxes)-start[0],len(r.s.surfaces)-start[1],len(r.s.props)-start[2])

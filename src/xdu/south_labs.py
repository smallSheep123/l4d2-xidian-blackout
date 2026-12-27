"""The innovation courtyard, eastern laboratory buildings and office annex."""
from .world import xy,ext,uv
from .living import Front,visual
from .south_venues import prop,entrance_frame
from .south_arcade import gallery,auditorium

def face(f,width,z,h,m,pitch=921):
    """Keep window bay widths consistent across differently sized returns."""
    n=max(1,round(width/pitch))
    for j in range(n):
        f.skin(j*width/n,-1,z,(j+1)*width/n,h,m)

def wing(s,title,rect,z,height,mat,*,pitch=967,roof='roof'):
    L,B,R,T=ext(*rect)
    o=s.block(title,*rect,height,'so_pier',z=z,roof=roof)
    for i,(x,y,w) in enumerate(((L,T,T-B),(R,B,T-B),(L,B,R-L),(R,T,R-L))):
        f=Front(s,x,y,i)
        face(f,w,z,height,mat,pitch)
    return o

def deck(s,box,h,m='so_pier'):
    l,b,r,t=ext(*box)
    visual(s,l-9,b-9,h,r+9,t+9,h+15,m,sides={5:'roof'})

def _reveals(s,z):
    """Blue-grey stair slots interrupt the cream window grid on the GIS model."""
    for side,u,v,width,start,top in [(1,730,419,209,3,9),
                                      (2,641,367,126,0,8),
                                      (0,619,466,146,3,10),
                                      (3,648,487,125,2,8),
                                      (2,645,471,137,3,8),
                                      (0,709,411,147,4,10)]:
        f=Front(s,*xy(u,v),side)
        f.box(-width,-21,z(start),width,-1,z(top),'so_blueglass',decor=True)
        for j in (-1,1):
            a=j*width
            f.box(a-7,-30,z(start),a+7,-8,z(top),'nic_bronze',decor=True)
        for h in range(start,top):
            f.box(-width,-23,z(h)+19,width,-10,z(h)+28,'iron',decor=True)
    # Border strips along the high roof, set back from the street cornices.
    for a,b,c,d in [(619,441,620,487),(620,486,730,487),
                    (729,367,730,442),(619,367,687,368),(693,367,729,368),
                    (709,368,710,442),(619,387,687,388),(619,470,709,471),
                    (633,441,634,470),(709,441,729,442),(709,471,729,472)]:
        l,B,r,t=ext(a,b,c,d)
        visual(s,l,B,z(11)+15,r,t,z(11)+77,'so_blueglass',sides={5:'so_pier'})
    # Roof plant follows the two long high arms, leaving the two low
    # notches at the south and east elevations free of lift overruns.
    for a,b in ((628,445),(627,481),(665,481),(700,481),(723,477),
                (716,436),(716,408),(718,378),(669,380),(646,380),(628,380)):
        x,y=xy(a,b)
        visual(s,x-114,y-86,z(11)+15,x+114,y+86,z(11)+133,'so_pier',sides={3:'nic_screen'})
        visual(s,x-118,y-89,z(11)+133,x+118,y+89,z(11)+141,'so_pier',sides={5:'roof'})
    s.tier=1
    for side,x,y,start,end in ((1,730,367,1,11),(2,619,367,1,11),(0,619,487,1,11)):
        f=Front(s,*xy(x,y),side)
        for level in range(start,end):
            h=z(level)
            if side==1:
                pairs=[(0,14),(32,75),(104,120)] if 1<level<8 else [(0,75),(104,120)]
                if level<=3:pairs=[(0,14),(32,120)]
            elif side==2:
                pairs=[(0,43),(65,68),(74,111)] if level<8 else [(0,68),(74,111)]
            else:pairs=[(0,46)]
            for a,b in pairs:
                f.box(a*48,-14,h-4,b*48,0,h+5,'nic_ceramic',decor=True)
    s.tier=0

def innovation(s,x,y,w,d):
    title='网安大楼'
    # The highest wings have a raised lobby and eleven courses above it.
    # The east face has a lower void near the south, a separate entrance
    # opposite the courtyard and a roof-height cut near the north end.
    base=206
    rise=168
    z=lambda i:base+rise*i
    def pier(l,b,r,t,n=11):
        rect=l,b,r,t
        s.block(title,*rect,base,'so_foyer')
        wing(s,title,rect,base,z(n),'nic_'+str(n))
        deck(s,rect,z(n),'nic_ceramic')
        if n>3:
            a,c,A,C=ext(*rect)
            visual(s,a-11,c-11,z(3)-17,A+11,C+11,z(3)+18,'glazing')
        return rect
    for rect in [(619,471,654,487,8),(688,471,709,487,8),
                 (619,441,634,471),(709,471,730,487),(709,367,730,381),
                 (709,399,730,419),(709,437,730,442),(709,442,730,471,3),
                 (619,367,662,388),(684,367,687,388),
                 (687,367,693,388,3),(693,367,709,388)]:
        pier(*rect)
    for rect in [(619,471,709,487),(709,381,730,399),(662,367,684,388)]:
        wing(s,title,rect,z(8)+12,z(11),'nic_3')
        deck(s,rect,z(11),'nic_ceramic')
        a,c,A,C=ext(*rect)
        visual(s,a-15,c-16,z(8)-34,A+14,C+17,z(8)+12,'glazing')
    wing(s,title,(709,419,730,437),base,z(11),'nic_11')
    deck(s,(709,419,730,437),z(11))
    s.block(title,709,381,730,399,z(1),'so_foyer')
    deck(s,(709,381,730,399),z(1))
    for u in (709,730):
        f=Front(s,*xy(u,389),1 if u==730 else 0)
        f.box(-391,-11,z(1)-25,391,0,z(1),'nic_bronze',decor=True)
    # Dark recessed east garage opening at the northeast corner. No
    # basement floor is inferred behind the shallow, closed shutter.
    g=Front(s,*xy(730,473),1)
    g.box(-126,-27,0,126,-4,155,'iron')
    g.skin(-111,-29,4,111,132,'shutters')
    g.box(-146,-90,138,146,0,163,'so_pier')
    for j in (-1,1):
        g.box(j*135-9,-246,0,j*135+9,-6,44,'so_pier')
        g.box(j*135-9,-91,44,j*135+9,-6,139,'so_pier')
    g.pavement(-125,-277,125,0,'asphalt',4)
    _reveals(s,z)
    auditorium(s)
    gallery(s)
    l,b,r,t=x-w//2,y-d//2,x+w//2,y+d//2
    s.shell(title,*uv(l,b),*uv(r,t),206,'so_foyer')
    s.box(l-10,b-9,206,r+10,t+12,224,'nic_ceramic',sides={5:'so_rib'})
    # The central lecture hall has a low lantern. The red stage stands west,
    # across the open cut through the high wings.
    s.box(l+539,b+132,224,r-392,t-168,339,'so_blueglass',sides={5:'so_rib'})
    for a in (x-512,x+333):
        for v in (t+112,t+336):
            s.box(a-21,v-21,0,a+21,v+21,218,'so_pier',structural=True)
            visual(s,a-26,v-26,4,a+26,v+26,29,'iron')
    s.box(x-764,t,197,x+528,t+407,218,'nic_bronze',sides={4:'ceiling',5:'so_pier'})
    # North and eastern cut-throughs stand on deep structural mullions.
    for i,u,v,span,D,label in [(3,671,487,816,768,'网安北侧连跨'),
                                (1,730,428,432,1008,'网安东区通道'),
                                (2,673,367,528,1008,'网安南庭')]:
        f=Front(s,*xy(u,v),i)
        f.entrance(label,0,-180)
        f.pavement(-span,-103,span,D+84,'so_pier',5)
        high=206 if i==1 else z(8)-34
        for j in (-1,1):
            a=span*j
            for off in (44,D-74):f.post(a-j*69,off,5,high,49,'nic_bronze')
            for off in range(35,650,98):
                q=a+j*off
                if not (i==1 and q>174):
                    f.box(q-6,-12,9,q+7,0,z(8)-26,'nic_bronze',decor=True)
                    f.box(q-13,-14,4,q+13,2,44,'so_pier',decor=True)
            f.glow(a-j*89,90,151,415,(103,84,61))
            prop(s,'bench','urban/bench001',*f.pt(a-j*172,236),5,(f.yaw+90)%360)
        if i==1:
            f.skin(-192,-9,219,192,288,'nic_east')
            for p in (-211,0,211):
                for v0 in (128,429,853):f.light(p,v0,206)
    s.entrance('网安西侧通道',615.25,432,0)
    L,B,R,T=ext(609,425,645.5,436)
    s.pave(L,B,0,R,T,5,'so_walk')
    # Opposite-facing signs are at the doors. No room numbers on the street.
    front=Front(s,x,t,3)
    front.box(-284,-180,160,284,0,191,'nic_bronze')
    front.skin(-160,-181,152,160,195,'nic_meeting')
    front.pavement(-366,-1384,366,0,'so_pier',5)
    for j in (-1,1):
        front.box(j*355-16,-1360,5,j*355+16,-89,28,'so_pier')
        for a in (-441,-681,-891,-1193):
            prop(s,'bush','foliage/urban_bush01',*front.pt(j*408,a),4)
        front.glow(j*277,-327,129,472,(125,96,60))
    for a in (-149,149):front.light(a,-94,160)
    front.entrance('会议中心北入口',0,-273)
    f=Front(s,r,y,1)
    f.box(-187,-173,140,187,6,162,'iron')
    f.skin(-166,-174,135,166,180,'nic_east')
    f.pavement(-220,-311,220,0,'so_pier',5)
    f.entrance('东区进楼口',0,-198)
    for j in (-1,1):f.post(j*158,-72,5,140,19)
    # Gallery overlooks a narrow planted court. Keep all old doors clear.
    for u in (640,699):
        for v in (396,):
            A,C=xy(u,v)
            s.box(A-186,C-102,0,A+186,C+102,26,'so_pier',sides={5:'grass'},structural=True)
            for off in (-127,44):
                prop(s,'bush','foliage/shrub_small',A+off,C-14,26)
            prop(s,'tree','foliage/urban_streettree01',A-43,C+32,26,44)
            prop(s,'bench','urban/bench001',A,C-151,0,-90)
    s.look('网安大楼 · 北侧连跨',671,506,-88)
    s.look('网安大楼 · 会议中心入场',673,463,-89)
    s.look('网安大楼 · B 区东廊',738,429,179)

def offices(s):
    s.group='admin_annex'
    title='数学与统计学院'
    # GIS identifies survey 159349113 as the School of Mathematics.
    # Three-storey side wings surround a lower east-facing entrance.
    for box in [(758,481,790,493),(758,454,790,465)]:
        wing(s,title,box,0,461,'so_semi')
        deck(s,box,461)
        l,b,r,t=ext(*box)
        for side,x in ((0,l),(1,r)):
            f=Front(s,x,(b+t)//2,side)
            f.box(-(t-b)//2,-4,0,(t-b)//2,0,461,'so_pier','so_maths',decor=True)
        for y in (b,t):
            visual(s,r-56,y-6,0,r+5,y+6,461,'so_pier')
    central=(756,465,770,481)
    s.site(title,*central,319)
    lab_foyer(s,central,1,168)
    wing(s,title,central,168,319,'so_anx_header')
    deck(s,central,319)
    f=Front(s,*xy(770,473),1)
    f.pavement(-355,-1056,355,0,'stone',5)
    for j in (-1,1):
        f.box(j*189-76,-861,5,j*189+76,-69,9,'grass',decor=True)
        prop(s,'bush','foliage/shrub_small',*f.pt(j*189,-336),9)
    f.entrance(title+'内院',0,-144)
    for u in (-254,254):
        prop(s,'bench','urban/bench001',*f.pt(u,-257),5)
        f.glow(u,-164,97,312,(69,88,92))
    s.look('数学与统计学院 · 东院',794,472,179)

def lab_foyer(s,box,side,high):
    """A short interior sightline from the court to the closed lift hall.
    The upper research floors stay outside the playable buildings."""
    L,B,R,T=ext(*box)
    a,b=((L,(B+T)//2),(R,(B+T)//2),((L+R)//2,B),((L+R)//2,T))[side]
    w,d=(T-B,R-L) if side<2 else (R-L,T-B)
    f=Front(s,a,b,side)
    f.pavement(-w//2,0,w//2,d,'tile',6)
    f.box(-w//2,0,0,-146,24,high,'so_foyer')
    f.box(146,0,0,w//2,24,high,'so_foyer')
    f.box(-156,0,141,156,28,high,'so_pier')
    f.box(-w//2,d-40,0,w//2,d,high,'so_pier')
    f.box(-w//2,0,0,-w//2+26,d,high,'so_foyer')
    f.box(w//2-26,0,0,w//2,d,high,'so_foyer')
    entrance_frame(f,None)
    f.light(-256,d*.48,high)
    f.light(256,d*.48,high)
    for j in (-1,1):
        u=j*132
        f.box(u-54,d-57,6,u+54,d-41,125,'iron')
        f.skin(u-45,d-58,6,u+45,117,'lift_leaf0')
        f.box(u-2,d-61,7,u+2,d-57,117,'iron',decor=True)
    f.kiosk(-w*.32,d*.54)
    prop(s,'bench','urban/bench002',*f.pt(w*.33,d-103),6,(f.yaw+180)%360)
    f.glow(0,d*.43,134,457,(73,94,103))

def research(s):
    s.group='semi'
    title='半导体国工实验大楼'
    # Four-storey ring with a central roof opening.
    for rect in [(829,148,883,159),(829,174,883,184),(829,159,848,174),(864,159,883,174)]:
        l,b,r,t=rect
        if b==148:
            s.block(title,l,b,843,t,179,'so_foyer')
            s.block(title,861,b,r,t,179,'so_foyer')
            s.site(title,843,b,861,t,179)
            lab_foyer(s,(843,b,861,t),2,179)
        else:s.block(title,*rect,179,'so_foyer')
        wing(s,title,rect,179,657,'so_engineering')
        deck(s,rect,657)
    f=Front(s,*xy(852,148),2)
    f.box(-573,-22,158,-304,0,657,'so_foyer',decor=True)
    f.box(-423,-109,160,321,0,177,'so_foyer',top='glazing')
    for a in range(-423,329,106):
        f.box(a-4,-112,160,a+4,0,179,'silver',decor=True)
    f.pavement(-425,-251,373,0,'stone',5)
    f.entrance('半导体国工楼南厅',0,-226)
    # Rectangular glazed lantern, with the short side in the campus north.
    L,B,R,T=ext(848,159,864,174)
    s.box(L,B,622,R,T,737,'so_foyer',sides={5:'glazing'})
    for i in range(8):
        u=L+i*(R-L)/7
        visual(s,u-4,B,737,u+4,T,745,'silver')
    for i in range(7):
        v=B+i*(T-B)/6
        visual(s,L,v-4,737,R,v+4,745,'silver')
    for u,v in ((835,181),(875,152),(875,180)):
        X,Y=xy(u,v)
        visual(s,X-171,Y-80,672,X+171,Y+80,807,'so_pier',sides={3:'nic_screen',5:'roof'})
    for i,(u,v,W) in enumerate(((829,166,864),(883,166,864),(856,148,1296),(856,184,1296))):
        f=Front(s,*xy(u,v),i)
        f.box(-W,-15,627,W,0,678,'iron',decor=True)
        f.box(-W,-7,678,W,0,694,'so_pier',decor=True)
        if i in (0,1):
            for a in range(-790,828,186):
                f.box(a-6,-19,131,a+6,0,626,'nic_bronze',decor=True)
    s.look('半导体国工实验大楼 · 南面',842,136,52)
    _future(s)
    _analysis(s)

def _future(s):
    """U opening south, all three wings flush at the top. A dark, recessed
    band runs unbroken around the outside just above the second floor."""
    s.group='future'
    title='未来信息科技创新研究大楼'
    for rect in ((902,141,914,164),(944,141,956,164),(902,164,956,177)):
        l,b,r,t=ext(*rect)
        if rect[1]==164:
            lab_foyer(s,(914,164,944,177),2,169)
            s.site(title,914,164,944,177,169)
            s.block(title,902,164,914,177,169,'so_foyer')
            s.block(title,944,164,956,177,169,'so_foyer')
            wing(s,title,rect,169,321,'so_anx_header')
        else:wing(s,title,rect,0,321,'so_lab_base')
        visual(s,l-5,b-6,319,r+5,t+6,405,'so_blueglass')
        wing(s,title,rect,321,1776,'so_network_tall',pitch=948)
        deck(s,rect,1776)
        for v in (b,t):
            visual(s,l-4,v-5,407,l+26,v+5,1776,'so_pier')
            visual(s,r-26,v-5,407,r+4,v+5,1776,'so_pier')
        # Edge trim and a narrow projecting stack separate the tall window banks.
        if rect[1]==141:
            f=Front(s,(l+r)//2,b,2)
            for a in (-248,248):
                f.box(a-13,-15,407,a+13,-1,1776,'so_pier',decor=True)
    f=Front(s,*xy(929,164),2)
    f.box(-321,-143,153,321,0,165,'so_pier',decor=True)
    f.pavement(-383,-276,383,0,'so_pier',5)
    f.entrance(title+'内庭',0,-144)
    for u in (-524,524):
        f.box(u-97,-661,0,u+97,-177,17,'so_pier',top='grass')
        prop(s,'bush','foliage/urban_bush01',*f.pt(u,-296),20)
        prop(s,'tree','foliage/urban_tree01',*f.pt(u,-486),17)
    s.look(title+' · 内院',924,136,79)

def _analysis(s):
    """The H runs east-west. Its east garden is between two white piers.
    The GIS labels the building under construction. Only a lobby is inferred."""
    s.group='analysis'
    title='测试分析中心'
    for rect in ((903,61,951,72),(903,102,951,113)):
        l,b,r,t=ext(*rect)
        s.block(title,*rect,1776,'so_pier')
        deck(s,rect,1776)
        # White, narrow ends with four columns of window lights. Long walls
        # use broad, nearly blank screening interrupted only at the returns.
        for k in (0,1):
            f=Front(s,r if k else l,(t+b)//2,k)
            f.skin(-255,-3,0,255,1776,'so_labs_end')
            for a in (-256,256):
                f.box(a-10,-18,0,a+10,24,1793,'so_pier',decor=True)
        for side in (2,3):
            f=Front(s,(l+r)//2,b if side==2 else t,side)
            f.box(-1129,-4,0,1129,0,178,'so_foyer',decor=True)
            f.box(-1134,-14,178,1134,0,247,'so_blueglass',decor=True)
            f.skin(-1116,-5,247,1116,1775,'so_labs_rib')
            for p in range(-1100,1101,440):
                f.box(p-12,-12,3,p+12,0,1776,'so_pier',decor=True)
    center=(920,72,934,102)
    lab_foyer(s,center,1,179)
    s.site(title,*center,179)
    s.block(title,*center,1480,'so_pier',z=179)
    deck(s,center,1480)
    for k,u in enumerate((920,934)):
        f=Front(s,*xy(u,87),k)
        f.box(-496,-38,196,496,0,1481,'so_pier','so_labs_screen',decor=True)
        for a in (-590,590):
            f.box(a-77,-26,179,a+77,0,1439,'so_foyer',decor=True)
        for a in (-512,512):
            f.box(a-22,-49,188,a+22,0,1481,'so_pier',decor=True)
    f=Front(s,*xy(934,87),1)
    f.box(-502,-124,161,502,2,196,'so_pier',decor=True)
    f.pavement(-519,-184,519,0,'so_walk',5)
    f.entrance(title+'内庭',0,-240)
    for a in (-432,432):
        f.box(a-176,-772,0,a+176,-216,12,'grass')
        prop(s,'bush','foliage/urban_bush01',*f.pt(a,-286),12)
        prop(s,'tree','foliage/urban_tree01',*f.pt(a,-536),12)
    s.look(title+' · 东庭',961,84,172)

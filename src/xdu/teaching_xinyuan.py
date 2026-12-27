"""Two L-shaped returns around Xinyuan's court, plus the separate workshop.

The campus GIS identifies Xinyuan I in the southwest and II in the northeast
of the *same* plot. The barrel-vaulted hall is on the other side of the road.
Footprint dimensions are estimated from OSM ways 291295729 and 290847631.
"""
from .world import xy,ext
from .teaching_forms import wing,hall,trim,side,lit,colonnade
from .teaching_center import vault,_band


def workshop(s):
    s.group='eng_train'
    # The long south wing is taller at the west end. A sunny strip in front
    # and the alley behind it both reach the opening in the east elevation.
    hall(s,'工程训练中心 · 西南翼',615,749,671,765,'workshop',588,axis=757)
    hall(s,'工程训练中心 · 东南翼',671,749.5,714,765,'workshop',508,axis=757)
    for v,V in ((765,781),(809,814)):
        wing(s,'工程训练中心 · 西翼',615,v,624,V,'workshop',588,fronts=(0,1),ends=(3,))
    wing(s,'工程训练中心 · 西柱廊',615,781,624,809,'workshop',588,z=165,par=False,ends=())
    a,b,A,B=ext(615,781,624,809)
    for y in range(b+31,B-20,204):
        s.box(a+44,y-14,0,a+69,y+14,165,'stone',structural=True)
        trim(s,a+42,y-15,0,a+71,y+15,23,'iron')
    # The tall east doorway aligns with the passage between the two schools.
    wing(s,'工程训练中心 · 东门南侧',714,749.5,725,766,'workshop',508,fronts=(0,1),ends=(2,))
    wing(s,'工程训练中心 · 东门北侧',714,779,725,815,'workshop',508,fronts=(0,1),ends=(3,))
    wing(s,'工程训练中心 · 东门',714,766,725,779,'workshop',508,z=286,par=False,
         fronts=(0,1),ends=())
    for x in (714*48,725*48):
        trim(s,x-18,766*48,283,x+18,779*48,306,'stone',(0,1,4))
    for v in (766,779):
        trim(s,*xy(714,v-.24),0,*xy(725,v+.24),295,'iron')
    s.pave(*xy(713,766),0,*xy(726,779),5,'tile')
    for k in (769,775):lit(s,*xy(719,k),286)
    a,v,A,V=hall(s,'工程训练中心 · 拱顶实训厅',624,790,714,814,'workshop',413,open_side=2)
    vault(s,a+17,v+9,A-19,V-8,422,143,roof='stone',rib='glazing',count=13)
    # The low glazed link over the garden is open underneath.
    wing(s,'工训中心院内天桥',692,765,696,790,'glass',352,z=180,par=False,
         fronts=(0,1),ends=())
    for x in (692*48,696*48):
        for y in range(766*48,790*48,144):
            trim(s,x-8,y-6,180,x+8,y+6,351,'stone',(0,1,2,3))
    # Recessed glazing along the workshop facade overlooking the garden.
    for z in (172,286):
        side(s,2,v,a+96,A-54,z,z+85,'ed_cold',width=716,offset=12)
        trim(s,a+91,v-29,z-9,A-50,v,z,'stone',(0,1,2,4,5))
    for k in (768,786):lit(s,*xy(694,k),180,cross=True)
    # Flush stone fins at the step in the south wing.
    for k in (652,655,658):
        trim(s,*xy(k-.45,748.75),6,*xy(k+.45,749),572,'stone')
    s.entrance('工程训练中心 · 东穿堂',727,772.5,180)
    s.entrance('工程训练中心 · 南廊西口',613,757,0)
    s.entrance('工程训练中心 · 西门',613,792.25,0)
    s.look('工程训练中心 · 内院拱顶实训厅',708,769,148)
    s.look('工训院与信远之间 · 望向求真路',738,782,-89)


def _lightwell(s,u,v,U,V,h):
    x,y,X,Y=ext(u,v,U,V)
    s.skin(x,y,h,X,Y,h+21,'ed_tower',(0,1,2,3,5),'fit')
    for k in (x,X):
        trim(s,k-5,y-5,h,k+5,Y+5,h+25,'silver',(0,1,5))
    n=max(1,round((Y-y)/85))
    for i in range(n+1):
        k=round(y+(Y-y)*i/n)
        trim(s,x,k-4,h+21,X,k+4,h+25,'silver',(2,3,5))


def _court(s):
    """Dark annular paving in the central court and a row of low planters."""
    x,y=xy(800.5,775)
    s.pave(*xy(787,751),0,*xy(809,799),3,'deck')
    for rad in (386,532,610):
        _band(s,x,y,rad,6,rad-25,6,'iron',28)
    for u in (791,795,799,803):
        for v in (762,788):
            a,b=xy(u,v)
            s.pave(a-43,b-39,3,a+43,b+39,14,'stone')
            s.skin(a-37,b-33,14,a+37,b+33,15,'grass',(5,))
    s.look('信远楼 · 内院环形铺装',800.5,775,-20,3)


def west(s,bounds,landing):
    """Extend the angled 111/105 floor plan without crossing either doorway."""
    l,b,r,t=bounds
    x,y=(l+r)//2,(b+t)//2
    # The core is an L with its re-entrant corner at (-423,+94). Its solid
    # east end is a wall. The extra south wing opens into the court instead.
    for f,q,u,U in ((2,b,l,r),(3,y+94,x-423,r),(3,t,l,x-423),
                    (0,l,b,t),(1,x-423,y+94,t),(1,r,b,y+94)):
        side(s,f,q,u,U,185,1029,'ed_xy_upper',width=1050,offset=4)
    # Door jambs follow the two south, two courtyard and single west openings
    # of the imported XY I shell. The north exit is under the return.
    for f,q,u,U in ((2,b,l,x-451),(2,b,x-275,x+648),(2,b,x+796,r),
                    (3,y+94,x-423,x-256),(3,y+94,x-86,x+528),(3,y+94,x+668,r),
                    (0,l,b,y-299),(0,l,y-129,t),(1,x-423,y+95,t)):
        side(s,f,q,u,U,10,180,'ed_cold' if f%2 else 'ed_front',width=618)
    for u in (-171,598):
        lit(s,x+u,y+135,157,cold=u<0)
    for u in (-363,722):
        lit(s,x+u,b-49,154,cold=u>0)
    trim(s,l-86,y-342,156,l,y-84,173,'silver')
    lit(s,l-45,y-218,156,cross=True)
    _lightwell(s,768,757,772,763,1049)
    trim(s,*xy(768,761.95),1028,*xy(772,763),1049,'brick',(0,1,3))
    a,q,A,Q=hall(s,'信远Ⅰ区 · 西翼北端',763.6,765,786.9,781,'xy',1031,axis=773,
                 south_cut=(766.8,771.8))
    wing(s,'信远Ⅰ区 · 西翼过廊',763.6,t/48,775.15,765,'glass',1028,z=201,par=False)
    _lightwell(s,768,769,772,776,1040)
    # A short raised shaft at the northwest corner and long, inset glass
    # strips on the courtyard side distinguish I from the opposite L.
    x0,y0,X,Y=ext(764.3,776.6,768.4,780.6)
    s.skin(x0,y0,1042,X,Y,1046,'iron',(5,))
    for u in (x0,X-12):
        s.skin(u,y0,1039,u+12,Y,1112,'brick',(0,1,5))
    for v in (y0,Y-12):
        s.skin(x0,v,1039,X,v+12,1112,'brick',(2,3,5))
    for z in (204,418,632,846):
        side(s,1,A,q+54,Q-151,z,z+126,'ed_cold',offset=9)
        trim(s,A+4,q+51,z-12,A+28,Q-148,z,'brick',(1,2,3,4,5))
    for y0 in (q+39,Q-137):
        trim(s,A,y0-11,172,A+33,y0+11,1014,'brick',(1,2,3,4))
    wing(s,'信远Ⅰ区 · 南翼东端',807,735,827,750,'xy',1032)
    wing(s,'信远Ⅰ区 · 南翼门廊',r/48,735.5,807,750,'glass',1030,z=193,par=False)
    for u in (808,819,825):
        a,q=xy(u,735)
        trim(s,a-12,q-12,14,a+12,q+5,998,'stone')
    a,q=xy(827,743)
    side(s,1,a,q-148,q+148,13,1020,'ed_tower',offset=7)
    trim(s,a-97,q-155,1039,a+12,q+155,1080,'iron')
    _court(s)
    landing(s,'信远Ⅰ区 · 111 旁南门',(x-363)/48,733,90)
    landing(s,'信远Ⅰ区 · 105 旁南门',(x+722)/48,733,90)
    landing(s,'信远Ⅰ区 · 短翼北门',(x-705)/48,763.4,-90)
    landing(s,'信远Ⅰ区 · 主廊西门',761.6,(y-218)/48,0)
    landing(s,'信远Ⅰ区 · 主廊北门',(x-171)/48,754.5,-90)
    landing(s,'信远Ⅰ区 · 内院出口',789,773,180)
    s.look('信远Ⅰ区 · 从内院看 111 侧入口',792,760,-129)
    s.look('信远Ⅰ区 · 从南路看长廊',783,724,84)


def east(s,bounds,landing):
    """East return with a recessed portal, parallel court wing and north bar."""
    l,b,r,t=bounds
    x,y=(l+r)//2,(b+t)//2
    hall(s,'信远Ⅱ区 · 北翼',762,799,820,815,'xy',1029,axis=805)
    wing(s,'信远Ⅱ区 · 北翼连廊',820,799,(l-18)/48,814.5,'glass',1029,z=193,par=False)
    for q in (762,767,772):
        for v in (799,804,809,814):
            trim(s,*xy(q-.14,v-.14),1038,*xy(q+.14,v+.14),1128,'stone')
    for v in (799,804,809,814):
        trim(s,*xy(762,v-.15),1128,*xy(772,v+.15),1142,'stone')
    for q in (762,767,772):
        trim(s,*xy(q-.15,799),1128,*xy(q+.15,814),1142,'stone')
    hall(s,'信远Ⅱ区 · 内院短翼',809,769.5,834,781,'xy',1019,axis=775)
    # A thin glazed link crosses the eastern approach. Its level and section
    # are estimated, so keep it as an overhead volume and leave the path open.
    wing(s,'信远院内东侧连廊',820,750,825,769.5,'glass',361,z=189,
         fronts=(0,1),ends=(),par=False)
    for x0 in (820,825):
        for z in (188,348):
            trim(s,*xy(x0-.23,750),z,*xy(x0+.23,769.5),z+15,'brick',(0,1,4,5))
    for y0 in (755,765):
        lit(s,*xy(822.5,y0),189,cross=True,cold=y0==755)
    wing(s,'信远Ⅱ区 · 短翼东廊',834,769.5,846,781,'glass',1019,z=195,par=False)
    wing(s,'信远Ⅱ区 · 东翼',846,768,858,(b-22)/48,'xy',1029,fronts=(0,1),ends=(2,))
    # Entrance canopy as seen from the walk between Xinyuan and G. Its three
    # open bays look completely through to the courtyard. No solid backdrop.
    a,q,A,Q=ext(846,744,858,768)
    s.box(a,q,625,A,Q,666,'silver',sides={4:'ed_louvre'},structural=True)
    s.site('信远Ⅱ区 · 东南柱廊',846,744,858,768,666,z=625)
    trim(s,a-3,q-6,589,A+3,q+69,665,'stone')
    for X in (a+21,A-21):
        trim(s,X-26,q-6,571,X+26,Q,663,'stone',(0,1,2,4))
        trim(s,X-32,q-7,652,X+32,Q,669,'silver',(0,1,2,5))
    for X in (a+41,A-41):
        for j in range(5):
            v=q+29+round((Q-q-58)*j/4)
            s.box(X-22,v-19,0,X+22,v+19,625,'stone',structural=True)
            trim(s,X-23,v-22,8,X+23,v+22,32,'silver')
            if not j:trim(s,X-26,q-5,32,X+26,v+19,594,'stone',(0,1,2))
    for v in (747,753,759,765):
        trim(s,a,v*48-10,583,A,v*48+10,625,'iron')
        lit(s,(a+A)//2,v*48,583,cold=v==759)
    s.pave(a,q,0,A,Q,5,'tile')
    s.box(*xy(827,744),161,*xy(846,749),183,'stone',sides={4:'ceiling'},structural=True)
    for v in (744.5,748.5):colonnade(s,827*48+45,846*48-45,round(v*48),161)
    s.pave(*xy(827,744),0,*xy(846,749),4,'tile')
    # The legacy interior is only at grade. Bring the upper envelope up to
    # the same five-storey cornice as I without painting an extra window row.
    s.block('信远Ⅱ区 · 顶层收边',l/48,b/48,r/48,t/48,1029,'brick',z=790)
    for f,q,u,U in ((2,b,l,r),(3,t,l,r),(0,l,b,t),(1,r,b,t)):
        side(s,f,q,u,U,155,1029,'ed_xy_upper',width=900,offset=3)
    trim(s,l-4,b-4,1028,r+4,t+4,1043,'silver')
    for k in (790,797,806,813):
        trim(s,r,k*48-12,171,r+27,k*48+12,1029,'stone')
    landing(s,'信远Ⅱ区 · 内庭南门',840,783,90)
    landing(s,'信远Ⅱ区 · 西入口',821.9,800,0)
    landing(s,'信远Ⅱ区 · 北门',840,817,-90)
    landing(s,'信远Ⅱ区 · 东门',859,800,180)
    landing(s,'信远Ⅱ区 · 北廊西口',760,805,0)
    landing(s,'信远Ⅱ区 · 柱廊东口',860,753,180)
    s.look('信远Ⅱ区 · 从东南望向柱廊',867,742,143)
    s.look('信远Ⅱ区 · 庭院北翼',800,790,51)

"""Xidian teaching district, in the original survey coordinate frame.

Reference extents, facade photographs and the status of the crossing proposals
are recorded in docs/复核教学区.md. Only the cores use imported interiors.
"""
from .world import xy,ext
from .teaching_art import paints
from .teaching_forms import (trim,side,wing,hall,colonnade,pier_bay,
                             cover,bridge,lit)
from . import teaching_center


CENTRES={
    'a':(198,647),'b':(306,618),'c':(405,649),'d':(501.5,648),
    'e':(665,611),'f':(665,652),'g':(842,654),
    'lib':(394,551),'admin':(854,538),'xy1':(784,748.5),'xy2':(840,800)
}


def _clear_old(s,x,y,w,d):
    """Remove only superseded old roof silhouettes and support posts."""
    key=s.group
    keep=[]
    for o in s.boxes:
        if o.group==key and getattr(o,'legacy',False):
            l,b,z,r,t,h=o.b
            if key in ('a','b','c','e','f','g') and o.part==key and (
                o.mats[0]=='xdu/roof' and r-l>=w):
                o.b=x-w//2,b,z,x+w//2,t,h
            if key=='a' and z>=790 and o.mats[0]=='xdu/campus':continue
            if key=='xy2' and o.part==key and h==796:o.b=l,b,z,r,t,790
            if key=='d' and b-y>=618 and (
                (o.part=='d' and (h==260 or z==260)) or
                (o.part=='@facades' and t-y>703)):continue
            if key in ('b','g') and z>=(790 if key=='b' else 1102) and (
                o.part=='@facades' or
                (o.part==key and r-l>=352 and t-b>=900)):continue
            # The old skyline put a bulky fake glass roof high above the library.
            if key=='lib' and z>=636 and (
                o.part=='@facades' or
                (o.part=='lib' and h-z>12 and t-b>400)):continue
            if o.part=='@facades' and key in ('e','admin','g') and z>=147 and (
                    l>=x+w//2 or r<=x-w//2):continue
            if key=='g' and o.part=='@facades' and b<y-d//2 and l>x+175:continue
            # Historic facade strips were laid out on a 128 HU texture grid.
            # Use the same floor alignment on the old and extended elevations.
            if key in ('g','e','admin') and o.part=='@facades' and (
                    (r-l)>w*.8 and 195<z<(755 if key=='e' else 1068) and (h-z)<=16):continue
        keep.append(o)
    s.boxes[:]=keep


def core(s,key):
    x,y,w,d=s.core(key,*CENTRES[key])
    s.adjust(key,_clear_old)
    # Replace only solid opaque window panels. Openable windows occupy the
    # lateral 240 HU of the live B/F/G/library walls and must remain uncovered.
    profiles={'a':'ochre','b':'studio','c':'sand','e':'labs','f':'labs',
              'g':'research','admin':'office','lib':'archive'}
    if key in profiles:
        margin=328 if key in ('b','f','g','lib') else 68
        hi=1074 if key in ('admin','g') else (608 if key=='lib' else 766)
        for f,q in ((2,y-d//2),(3,y+d//2)):
            if key=='b' and f==2:continue
            side(s,f,q,x-w//2+margin,x+w//2-margin,155,hi,
                 'ed_'+profiles[key]+'_upper',width=1044,offset=4)
            if key in ('g','e','admin'):
                for z in range(302,hi-14,156):
                    Q=q+(-61 if f==2 else 61)
                    trim(s,x-w//2+11,Q-18,z,x+w//2-11,Q+18,z+9,'silver',(f,4,5))
    return x-w//2,y-d//2,x+w//2,y+d//2


def _landing(s,title,u,v,yaw):
    """Mark real, open ground-level door approaches, never painted false doors."""
    s.entrance(title,u,v,yaw)
    x,y=xy(u,v)
    a,b=(113,79) if yaw in (90,-90) else (79,113)
    s.pave(x-a,y-b,0,x+a,y+b,4,'deck')


def _screen_ends(s,l,b,r,t,z,h):
    for a in (l+94,r-94):
        trim(s,a-25,b-10,z,a+25,t+10,h,'silver',(0,1,2,3,5))
    trim(s,l-21,b-21,h-9,r+21,t+21,h+12,'silver',(0,1,2,3,4,5))


def _roof_strip(s,u,v,U,V,z,h,n=3,blue=False):
    """Segmented longitudinal roof monitor, recessed between paired parapets."""
    a,b,A,B=ext(u,v,U,V)
    s.skin(a,b,z,A,B,h-7,'ed_louvre',(0,1,2,3))
    s.skin(a,b,h-8,A,B,h,'ed_glass' if blue else 'ed_louvre',(0,1,2,3,5))
    for q in (b,B):
        trim(s,a,q-8,z,A,q+8,h+12,'stone',(0,1,2,3,5))
    for j in range(n+1):
        x=a+round((A-a)*j/n)
        trim(s,x-10,b,h-7,x+10,B,h+12,'stone',(0,1,5))
    trim(s,a,(b+B)//2-4,h,A,(b+B)//2+4,h+6,'silver',(2,3,5))


def west(s):
    # A and C form the long northern row. B overlaps their eastern and western
    # halves in plan. Lines at 253,345 and 466 remain open down to the next road.
    l,b,r,t=core(s,'a')
    a0=hall(s,'A 楼西翼',142,635,179,657,'ochre',axis=647)
    a1=hall(s,'A 楼东翼',217,637,250,659,'ochre',axis=647,south_cut=(229.6,234.4))
    for x0,x1 in [(179,l/48),(r/48,217)]:
        wing(s,'A 楼过街门廊',x0,637,x1,657,'glass',z=183,ends=(),par=False)
        s.pave(*xy(x0,644),0,*xy(x1,650),6,'tile')
    for a,v,A,V in (a0,a1):
        for f,q in ((2,v),(3,V)):
            pier_bay(s,(a+A)//2,q,f,171,778,width=192,project=54)
            for z in (322,475,634):
                trim(s,a-8,q-28,z,A+8,q+28,z+8,'silver',(f,4,5))
    _roof_strip(s,145,646,248,650,784,834,n=6)
    _landing(s,'A 楼西口 · 梧桐大道',140,647,0)
    _landing(s,'A 楼东口 · 北排支路',252,647,180)
    s.look('A 楼 · 桔色端墙与西入口',132,640,29)

    l,b,r,t=core(s,'b')
    # The sloping, walkable gallery imported with the core faces the south road.
    # Secondary wings terminate before both exterior stair landings.
    for label,left,right,low,high,axis in [
            ('西段',187,229,599,614,607),
            ('中西段',235,274,600,615,607),
            ('中东段',338,383,601,616,608),
            ('东段',389,415,602,616,608)]:
        # GIS directions from the north gate turn south at the east end of A
        # and cross B's south bar before turning east towards the library.
        cut=(250,256.8) if left==235 else ()
        a,v,A,V=hall(s,'B 楼南楼'+label,left,low,right,high,'sand',
                     axis=axis,south_cut=cut,north_cut=cut)
        # Horizontal silver service towers divide the tan bays.
        pier_bay(s,a+round((A-a)*.36),v,2,156,775,272,88,'ed_louvre')
        _roof_strip(s,left+4,high-6.8,right-3,high-2,789,872,3,True)
        for side_x in (a+65,A-65):
            trim(s,side_x-11,v-22,20,side_x+11,v+3,779,'stone',(0,1,2))
    for u,v in ((229,600),(383,602)):
        wing(s,'B 楼南楼穿堂',u,v,u+6,v+14,'glass',z=179,ends=(),par=False)
        s.pave(*xy(u,v),0,*xy(u+6,v+14),5,'tile')
        lit(s,*xy(u+3,v+5),179,cross=True)
    # The through route at the end of A has deep concrete door heads over
    # both ends. The windows on its returns face into this opening.
    for v,direction in ((600,1),(615,-1)):
        x,y=xy(253.4,v)
        trim(s,x-195,y-36,145,x+195,y+36,173,'stone')
        trim(s,x-178,y-38,143,x+178,y+38,148,'iron',(2,3,4))
        lit(s,x,y+direction*79,162,cold=direction<0)
    for x0,x1,bottom,top in ((259,274,615,630),(338,355,616,632)):
        a,v,A,V=wing(s,'B 楼北侧挑厅',x0,bottom,x1,top,'studio',z=181)
        colonnade(s,a+44,A-44,V-70,181)
        colonnade(s,a+44,A-44,v+83,181)
        for q in (a,A):
            trim(s,q-24,V,177,q+24,V+60,790,'stone')
        trim(s,a-20,V,175,A+20,V+60,201,'silver')
        trim(s,a-20,V,761,A+20,V+60,795,'stone')
        pier_bay(s,(a+A)//2,V,3,210,754,round(.79*(A-a)),27,'ed_studio_upper')
    for x0,x1 in ((274,l/48),(r/48,338)):
        wing(s,'B 楼南北楼接廊',x0,606,x1,628,'studio',z=333,par=False)
        # The outside flight rises to 154. Clear headroom is retained below 333.
        for k in (608.6,624.7):
            lit(s,*xy((x0+x1)/2,k),333)
    # Separate cantilever frames against the opaque centre. The lateral live
    # windows and the 2F ramp landings are outside this 1312 HU span.
    for k in (-1,0,1):
        x=306*48+k*462
        y=t+(94 if k else 134)
        trim(s,x-194,t,170,x+194,y,193,'stone')
        trim(s,x-194,t,769,x+194,y,792,'stone')
        for u in (x-181,x+181):
            trim(s,u-13,t,193,u+13,y,769,'stone')
        side(s,3,y-54,x-168,x+168,193,769,'ed_studio_upper')
        trim(s,x-168,y-52,466,x+168,y-8,493,'stone')
        for z in (315,612):
            trim(s,x-168,y-52,z,x+168,y-23,z+8,'iron',(3,4,5))
    _landing(s,'B 楼北口 · 斜穿小路',306,631,-90)
    _landing(s,'B 楼斜廊下方',306,600,90)
    _landing(s,'B 楼 · 西穿堂北口',253.5,617,-90)
    _landing(s,'B 楼 · 西穿堂南口',253.5,598,90)
    s.look('B 楼 · 去图书馆的穿堂',253.5,624,-90)
    s.look('B 楼 · 南楼斜廊与架空层',287,588,54)
    s.look('B 楼 · 北楼白色外挑窗框',314,651,-119)

    l,b,r,t=core(s,'c')
    for x0,x1,v,V in [(350.8,384,637,659),(426,461.5,638,660)]:
        a,q,A,Q=hall(s,'C 楼东西翼',x0,v,x1,V,'sand',axis=649)
        for f,y in ((3,Q),(2,q)):
            u=a+(A-a)*.61
            pier_bay(s,u,y,f,169,777,184,66)
            for z in (166,466,764):trim(s,a-6,y-38,z,A+6,y+38,z+11,'silver',(f,4,5))
        for u in (a+158,A-158):
            trim(s,u-12,q+18,791,u+12,Q-18,839,'silver')
    for x0,x1 in ((384,l/48),(r/48,426)):
        wing(s,'C 楼过街门廊',x0,639,x1,659,'glass',z=179,par=False)
        s.pave(*xy(x0,646),0,*xy(x1,652),6,'tile')
    _roof_strip(s,352,647,460,652,786,843,n=8)
    _landing(s,'C 楼东口 · 海棠二路',463.6,649,180)
    _landing(s,'C 楼西口 · B 楼前庭',348.6,649,0)
    s.look('C 楼 · 从求真路西望',464,669,-146)

    # Two open, low covered walks link the cross-aisles to the B portals.
    # Their exact historic endpoints are unverified, see docs/复核教学区.md.
    s.group='teaching_west_walks'
    for u,v,V in [(232,614,637),(386,616,636.9)]:
        cover(s,u-2.3,u+2.3,v,V)
        s.look(('A、B' if u==232 else 'B、C')+' 楼间雨廊',u,V-3,-89)


def _lab_return(s,x0,x1,v,V):
    # Three south projections. The dark bands wrap the corners of the
    # louvred enclosure and an open-topped parapet hides the roof plant.
    a,q,A,Q=wing(s,'E 楼南凸翼',x0,v,x1,V,'louvre',z=256,fronts=(2,),ends=(0,1))
    for z in (293,449,605):
        for f,y,u,U in ((2,q,a,A),(0,a,q,Q),(1,A,q,Q)):
            side(s,f,y,u,U,z,z+71,'ed_cold',width=584,offset=6)
        trim(s,a-14,q-14,z-9,A+14,Q,z,'silver',(0,1,2,4,5))
    s.skin(a,q,787,A,Q,791,'iron',(5,))
    for p in (a+3,A-17):
        s.skin(p,q,789,p+14,Q,878,'ed_louvre',(0,1,5))
    for y in (q+3,Q-17):
        s.skin(a,y,789,A,y+14,878,'ed_louvre',(2,3,5))


def east_labs(s):
    from . import teaching_portal
    l,b,r,t=core(s,'e')
    # The three south-facing projections are on the older OSM footprint.
    # All three have open ground levels so the southern road remains passable.
    for title,x0,x1,v,V in [
        ('西端',454,462,600,612),
        ('西实验翼',471,503,600.5,615),
        ('中心段',508,562,601,616),
        ('东实验翼',572,588,602,616.5),
        ('东穿堂',591,614.5,602.5,617),
        ('东外段',703,737,603.5,618.5),
        ('东中段',743,779,604,619),
        ('东端',787,814,605,620)]:
        if x0==454:
            wing(s,'E 楼'+title,x0,v,x1,V,'labs')
            continue
        if x0==508:
            a,q,A,Q=teaching_portal.e_west(s)
        elif x0==591:
            a,q,A,Q=teaching_portal.e_east(s)
        else:
            a,q,A,Q=hall(s,'E 楼'+title,x0,v,x1,V,'labs',h=781,axis=(v+V)/2)
        if x0 in (471,508,572):
            # A deep vertical silver screen faces the central green and library.
            for j in range(0,A-a,361):
                if j+61>A-a:break
                trim(s,a+j,q-46,231 if x0==508 else 170,a+j+35,q+5,791,'silver',(0,1,2,4))
            trim(s,a-6,q-56,782,A+6,Q+13,803,'ed_louvre',(2,3,5))
        else:
            pier_bay(s,(a+A)//2,Q,3,230 if x0==591 else 176,772,201,66)
    for x0,x1,v,V in [(462,471,600,613),(503,508,601,615),(588,591,602,616),
                         (625.5,l/48,603,617),(r/48,703,604,618),(737,743,604,619),
                         (779,787,605,619)]:
        wing(s,'E 楼穿厅',x0,v,x1,V,'glass',z=189,par=False)
        s.pave(*xy(x0,v),0,*xy(x1,V),4,'stone')
        lit(s,*xy((x0+x1)/2,(v+V)/2),189,cross=True,cold=True)
    for x0,x1,v,V in ((691,702,594,601.3),(746,756,597,604),(800,812,596,605)):
        _lab_return(s,x0,x1,v,V)
    wing(s,'E 楼南凸翼接廊',699.9,601.3,702,604,'louvre',780,z=256,
         fronts=(),ends=(0,1),par=False)
    # Skylight frames and circular aperture above the long screened elevation.
    teaching_center.roof_lattice(s,467,604,596,612,806)
    _roof_strip(s,705,614,734,618,790,865,n=4,blue=True)
    # East stair end above the classroom block, facing the entry plaza.
    a,q,A,Q=ext(787,605,814,620)
    for z in (196,352,508,664):
        side(s,1,A,q+7,Q-43,z,z+86,'ed_cold',width=784,offset=8)
        trim(s,A+4,q+4,z-9,A+28,Q-36,z,'stone',(1,2,3,4,5))
    trim(s,A+8,Q-131,177,A+36,Q-111,771,'stone')
    # Upper central screen behind the observation tower. The tall structural
    # slots in drone views read as one plane, unlike the smaller east labs.
    for a in range(514,550,6):
        u,v=xy(a,616)
        side(s,3,v,u,u+288,228,782,'ed_glass',offset=24)
        trim(s,u-10,v,224,u+10,v+45,794,'silver')
    for z in (228,359,503,648,782):
        trim(s,514*48,616*48,z,550*48,616*48+38,z+11,'iron',(3,4))
    _landing(s,'E 楼西段 · 图书馆东门方向',466.5,598,90)
    for x,v,V,title in ((535.5,599,618,'中轴门厅'),(599.5,600.5,619,'D、F 之间穿堂')):
        _landing(s,'E 楼'+title+' · 南口',x,v,90)
        _landing(s,'E 楼'+title+' · 北口',x,V,-90)
    s.look('E 楼 · 由南穿往 D 与 F 之间',599.5,590.5,90)
    s.look('E 楼 · 从 D 与 F 之间回看东穿堂',599.5,629,-90)
    s.look('E 楼 · 钟塔南侧首层穿厅',535.5,590,90)
    s.look('E 楼 · 东穿堂与实验楼中廊交叉口',599.5,609.75,-24,6)
    s.look('E 楼 · 中央门厅向西看侧室',530,608.5,-154,6)
    _landing(s,'E 楼北入口 · F 楼对面',665,620.6,-90)
    _landing(s,'E 楼东段 · 实验翼穿堂',740,602,90)
    s.look('E 楼 · 由图书馆向东看巨构',471,589,20)
    s.look('E 楼 · 西段楼间街',487,625,-12)

    l,b,r,t=core(s,'f')
    a,q,A,Q=hall(s,'F 楼西翼',625.5,640,634.6,662,'labs',axis=652)
    wing(s,'F 楼西端',613,640,614.5,662,'sand',z=161)
    a,q,A,Q=hall(s,'F 楼东翼',696,643,710,665,'labs',axis=652)
    for x0,x1 in ((634.6,l/48),(r/48,696)):
        wing(s,'F 楼梯厅',x0,644,x1,661,'labs',z=324,par=False)
    for x0,x1,v,V in ((613,614.5,640,662),(625.5,634.6,640,662),(696,710,643,665)):
        a,q,A,Q=ext(x0,v,x1,V)
        for z in (184,322,475,627):trim(s,a,q-43,z,A,q+6,z+10,'silver',(2,4,5))
        if A-a>380:
            # The renovation photograph of F shows a deep bronze horizontal
            # screen next to a recessed band of dark composite glazing.
            u=a+56
            side(s,2,q,u,u+103,166,770,'ed_slat',offset=39)
            side(s,2,q,u+111,u+292,166,770,'ed_glass',offset=15)
            for X in (u-7,u+107,u+295):
                trim(s,X-6,q-49,166,X+6,q-1,778,'stone',(0,1,2,4))
            for z in (182,321,477,633,763):
                trim(s,u+110,q-51,z,u+296,q,z+6,'silver',(2,4,5))
    _roof_strip(s,615,650,709,655,788,872,n=6)
    _landing(s,'F 楼南入口 · E 楼对面',665,641.4,90)
    _landing(s,'F 楼北入口 · 求真路',665,663,-90)
    s.look('E、F 楼间街 · 向西看连廊',685,630,181)
    s.group='ef_walk'
    bridge(s,'E、F 楼间桥',620,605.5,656.5)
    # Two short roofs shelter the ground-level corridors under the stair heads.
    for v,V in ((602.5,617),(640,662)):
        for x0,x1 in ((614.5,617.4),(622.6,625.5)):
            trim(s,*xy(x0,v),378,*xy(x1,V),397,'silver')
    _landing(s,'E、F 桥西侧地面穿行 · 北口',615.9,664,-90)
    _landing(s,'E、F 桥西侧地面穿行 · 南口',615.9,600.5,90)


def gateways(s):
    l,b,r,t=core(s,'g')
    for x0,x1,v,V in [(749,780,642,665),(787,810,642.5,666)]:
        a,q,A,Q=hall(s,'G 楼北排',x0,v,x1,V,'research',1092,axis=654)
        for f,y in ((2,q),(3,Q)):
            pier_bay(s,(a+A)//2,y,f,177,1088,284,48,'ed_glass')
        _screen_ends(s,a,q,A,Q,1088,1143)
    for x0,x1,v,V,z in [(780,787,643,665,184),(810,l/48,644,665,343)]:
        wing(s,'G 楼过街层',x0,v,x1,V,'research',1092,z=z,par=False)
    _roof_strip(s,750,650,837,655,1094,1192,n=5)
    # Horizontal low returns flank the entrance garden in the campus GIS view.
    wing(s,'G 楼校史馆梯厅',r/48,644,875,664,'glass',543,z=327,par=False)
    _east_return(s,'校史馆东侧低翼',875,642,915,665,654,2)
    # X840..844 stays clear all the way to the administration building.
    a,v,A,V=wing(s,'G 楼校史馆侧翼',846,611,860,640,'office',1044,
                 fronts=(0,1),ends=(2,),z=188)
    s.block('G 楼校史馆门厅',846,611,855,640,188,'stone')
    side(s,1,855*48,v,V,4,188,'ed_front',width=610)
    side(s,0,a,v,V,4,188,'ed_cold',width=615)
    side(s,2,v,a,855*48,6,174,'ed_front')
    _foyer_screen(s,a,v,A,V,188,1044)
    for y in range(v+48,V-20,322):s.box(A-50,y-17,0,A-14,y+17,188,'stone',structural=True)
    for z in (227,469,739,1012):
        trim(s,a-22,v-35,z,A+17,v+1,z+14,'silver',(0,1,2,4))
    wing(s,'G 楼校史馆连廊',846,640,860,642.7,'office',1044,z=342,par=False)
    _landing(s,'校史馆一侧 · 柱廊',857.45,609,90)
    _landing(s,'G 楼 · 南北穿行口',842,640,90)
    _landing(s,'G 楼 · 求真路北门',842,668,-90)
    s.look('G 楼 · 望向南侧行政楼',842,637,-87)
    s.look('东门北翼 · 校史馆外廊',878,615,149)
    l,b,r,t=core(s,'admin')
    a,q,A,Q=hall(s,'行政楼办公翼',806,522.5,830,548,'office',1092,axis=538)
    pier_bay(s,(a+A)//2,Q,3,178,1088,288,67)
    wing(s,'行政楼侧门廊',830,524,l/48,546,'glass',1060,z=186,par=False)
    wing(s,'行政楼办公东廊',r/48,524,878,546,'glass',508,z=186,par=False)
    _east_return(s,'校友之家东侧低翼',878,523.5,920,547.5,538,3)
    a,v,A,V=wing(s,'行政楼Ⅱ区 · 校友之家',846,553,859,585,'office',1044,
                 fronts=(0,1),ends=(3,),z=181)
    # Protected north approach follows the wing itself. The lateral crossing
    # at Y551 remains open to the side doors.
    for x0,x1 in ((846,851.6),(856.4,859)):
        s.block('校友之家首层',x0,553,x1,585,181,'stone')
    for f,x in ((1,851.6),(0,856.4)):
        side(s,f,round(x*48),v,V,4,181,'ed_front',width=645)
    for f,x in ((0,a),(1,A)):side(s,f,x,v,V,6,176,'ed_cold',width=703)
    for x0,x1 in ((846,851.6),(856.4,859)):
        side(s,3,V,round(x0*48),round(x1*48),5,174,'ed_front')
    _foyer_screen(s,a,v,A,V,181,1044)
    for y in (554,564,574,582):lit(s,*xy(854,y),181,cross=True,cold=y==564)
    s.pave(*xy(851.6,553),0,*xy(856.4,585),5,'tile')
    _landing(s,'行政楼Ⅱ区 · 北端穿廊',854,587,-90)
    _landing(s,'行政楼 · 北门',854,551.6,-90)
    s.look('行政楼 · 校友之家北端与 G 楼',836,587,31)
    s.look('行政楼 · 校友之家柱廊',854,580,-88)
    # The U-shaped auxiliary offices south of Lixue Road are in south_labs.


def _east_return(s,title,x0,y0,x1,y1,axis,face):
    """Projecting horizontal shading fins face each other across the garden."""
    a,b,A,B=hall(s,title,x0,y0,x1,y1,'annex',524,axis=axis)
    y=b if face==2 else B
    # Sunshades on the sides facing the entry garden, with the recessed
    # stair glazing at the inner corner. The two end walls differ in plan.
    for z in (163,328,461):
        for Z in (z,z+29,z+58):
            trim(s,a-8,y-41,Z,A+8,y+41,Z+9,'silver',(0,1,face,4,5))
    split=b+483 if face==2 else B-514
    lo,hi=(b,split) if face==2 else (split,B)
    wall,end=(split,B) if face==2 else (b,split)
    s.skin(A+7,lo,164,A+11,hi,515,'ed_louvre',(1,))
    s.skin(A+8,wall,164,A+39,end,522,'stone',(1,face,4,5))
    for z in (200,365):
        side(s,1,A,lo+8,hi-8,z,z+74,'ed_cold',offset=14)
        w0,w1=(wall+53,wall+180) if face==2 else (wall+35,end-46)
        side(s,1,A,w0,w1,z-11,z+92,'ed_cold',offset=41)
    # The two end piers stand almost a whole survivor width beyond
    # the return wall. The same wall is visited in chapters 1 and 10.
    for q in (b+11,B-11):
        s.box(A-12,q-13,0,A+43,q+13,525,'stone',structural=True)
    for x in range(a+33,A,291):
        trim(s,x-8,y-22,175,x+8,y+22,506,'silver',(0,1,face))
    _landing(s,title+' · 东入口',x1+2,axis,180)


def _foyer_screen(s,a,v,A,V,low,h):
    """Recessed glazing behind the east-facing copper-coloured curtain wall."""
    n=max(1,round((V-v)/94))
    for i in range(n+1):
        y=v+round((V-v)*i/n)
        trim(s,A+2,y-6,low,A+24,y+6,h,'stone' if i%3==0 else 'brick',(1,2,3,4))
    trim(s,A,v-7,low-10,A+63,V+7,low+3,'iron',(1,2,3,4,5))
    for v0 in (v+83,V-83):
        s.box(A+23,v0-12,0,A+47,v0+12,low-10,'stone',structural=True)
    for i in range(0,n,3):
        y=v+round((V-v)*(i+.5)/n)
        lit(s,A+31,y,low-10,cross=True,cold=i%2==0)


def xinyuan(s):
    from . import teaching_xinyuan
    teaching_xinyuan.workshop(s)
    teaching_xinyuan.west(s,core(s,'xy1'),_landing)
    teaching_xinyuan.east(s,core(s,'xy2'),_landing)


def build(s):
    from . import teaching_life
    west(s)
    teaching_center.quad(s,core(s,'d'))
    east_labs(s)
    gateways(s)
    teaching_center.library(s,core(s,'lib'))
    xinyuan(s)
    teaching_life.dress(s)
    s.group='site'
    s.tier=0

"""North-up campus survey and gameplay exceptions in campus.xy units.
The derived vector database survey.json is © OpenStreetMap contributors,
available under ODbL 1.0. See https://www.openstreetmap.org/copyright .
"""
import json, math, random
from pathlib import Path
from east_blocks import SITES as EAST
from west_blocks import SITES as WEST, COURTS, LAKES
from residence_blocks import SITES as RES
from source import HIDE
from functools import lru_cache
from PIL import Image,ImageDraw
import numpy as np

# Roof and balcony returns, not whole substitute blocks in the teaching group.
WINGS=[
 ('A楼西翼',159,644,13,22,'academic',4),('A楼东翼',237,644,11,22,'academic',4),
 ('B楼西廊',250,611,24,12,'academic',4),('B楼东廊',350,610,24,12,'academic',4),
 ('C楼东翼',447,643,15,23,'academic',4),('C楼西翼',361,643,14,23,'academic',4),
 ('E楼西翼',611,597,36,17,'academic',3),('E楼东翼',784,598,33,17,'academic',3),
 ('F楼西翼',624,645,12,18,'academic',4),
 ('G楼西翼',788,639,35,19,'academic',5),('G楼东翼',905,636,23,17,'academic',4),
 ('图书馆西侧书库',336,526,18,23,'academic',3),
 ('图书馆东侧书库',455,525,18,10,'academic',3),
 ('办公楼西侧配楼',814,519,18,33,'academic',3),
]
# South suburb outline taken from the surveyed outer wall, fitted to engine bounds.
RIM=[(0,0),(137,2),(315,1),(430,-4),(480,-21),(533,-83),(589,-152),
     (631,-172),(691,-155),(753,-135),(810,-113),(907,-75),(1000,-36)]

def construct(s,xy):
    s.survey_blocks=[]
    s.wing_shapes=[]
    from campus import FINALE
    # Reserve escape stairs, exterior doors, checkpoints and both ends of each court.
    clear=[(x,y) for _,x,y,*_ in s.waypoints]
    clear += [xy(*a) for a in [(789,740),(800,740),(198,95),(235,175),(340,372),(220,372),
               (352,335),(675,270),(417,95),(651,971),(145,715),(417,270),(145,395),
               (928,704),(736,888),(824,666),(538,975),(145,813),(419,175),(221,580)]]
    from campaign import PATHS
    clear.extend(xy(t[1],t[2]) for t in PATHS.values())
    import scavenge
    conf=scavenge.config()
    clear.extend(p[:2] for p in conf['cans']+[conf['tank'],conf['generator'],conf['nozzle']])
    clear.append(FINALE)
    # Keep outside stairs open even when a historical footprint would cover one.
    rectangles=[]
    for key,x,y,w,h in s.buildings:
        for i in (-1,1):
            for dx,dy in [(w//2+90,0),(0,h//2+90)]:
                clear.append((x+i*dx,y+i*dy))
    for f in s.upper:
        if f['z']!=206:continue
        for x,y,dx,dy,w,n,run,rise in f['stairs']:
            for length in range(-100,n*run+32,60):
                clear.append((x+dx*length,y+dy*length))
    def volume(l,b,r,t,h,m,roof=False):
        if l>=r or b>=t:return
        s.box(l,b,0,r,t,h,m,sides={5:'roof'},structural=True)
        if roof:s.box(l-9,b-9,h,r+9,t+9,h+16,'stone',sides={5:'roof'})
        rectangles.append((l,b,r,t))
        s.wing_shapes.append((l,b,r,t,m))
    for title,cx,cy,w,d,k,f in RES+WEST+EAST+WINGS:
        if cy>993:cy=992
        x,y=xy(cx,cy)
        a,c=round(w*12),round(d*12)
        dorm=k=='dorm' and not title.startswith('南社区')
        family=title.startswith('南社区')
        h=min(2112,round(f*(152 if family else 158 if dorm else 142)))
        m='balconies' if dorm and f>6 else 'residence' if dorm else 'faculty' if family else 'campus' if k in ('academic','research') else 'brick'
        # Resolve the few unavoidable overlaps by trimming the nearest end only.
        l,b,r,t=x-a,y-c,x+a,y+c
        for u,v in clear:
            if l-87<u<r+87 and b-87<v<t+87:
                cut=min((u-l,0),(r-u,1),(v-b,2),(t-v,3))[1]
                if cut==0:l=u+87
                elif cut==1:r=u-87
                elif cut==2:b=v+87
                else:t=v-87
        if min(r-l,t-b)<110 or (r-l)*(t-b)<a*c*2.7:
            # Slide an entire return along the lane before sacrificing its depth.
            options=[]
            near=[(u,v) for u,v in clear if abs(x-u)<a+580 and abs(y-v)<c+580]
            for i in range(-7,8):
                for j in range(-7,8):
                    u,v=x+48*i,y+48*j
                    if abs(u)+a>11968 or v+c>12565:continue
                    if any(abs(u-X)<a+90 and abs(v-Y)<c+90 for X,Y in near):continue
                    if any(u-a<R and u+a>L and v-c<T and v+c>B for L,B,R,T in rectangles):continue
                    if any(abs(u-X)<a+W//2-3 and abs(v-Y)<c+D//2-3 for _,X,Y,W,D in s.buildings):continue
                    options.append((i*i+j*j,u,v))
            if options:
                _,u,v=min(options)
                l,b,r,t=u-a,v-c,u+a,v+c
            elif min(r-l,t-b)<70:
                # Attach the wing above the ground-floor cross passage.
                s.survey_blocks.append((title,x,y,2*a,2*c,k,f))
                s.box(x-a,y-c,334,x+a,y+c,max(h,462),m,sides={5:'roof'},structural=True)
                continue
        # Join the returns to their own facades. Keep separate campus
        # buildings apart and taper four returns along the stair balustrades.
        if title=='B楼西廊':l=-6260
        if title=='C楼东翼':l=-1469
        if title=='C楼西翼':r=-3139
        if title=='G楼东翼':l,r=9419,10008
        if title=='信远Ⅱ区西翼':t,r=7319,7615
        if title=='F楼西翼':t=3970
        if title=='G楼西翼':b,r=4160,7268
        if title=='露天泳池管理室':l=-11008
        if title=='暖气中心附楼':l=-10850
        if title=='A楼西翼':r=-8072
        if title=='图书馆西侧书库':t=1300
        if title=='图书馆东侧书库':t=870
        x,y=(l+r)//2,(b+t)//2
        s.survey_blocks.append((title,x,y,r-l,t-b,k,f))
        if title=='测试分析中心大楼':
            volume(l,b,r,b+280,h,m,True)
            volume(l,t-280,r,t,h,m,True)
            volume(x-211,b+280,x+211,t-280,h,'glazing')
            z=b-5
        elif title in ('丁香12号楼','丁香11号楼'):
            leg=min(260,(r-l)//3)
            volume(r-leg,b,r,t,h,m,True)
            arms=(b+110,t-110) if title=='丁香11号楼' else (b+110,t-110,(b+t)//2)
            for v in arms:volume(l,v-110,r-leg,v+110,h,m)
            z=b-5
        elif title=='海棠21号楼':
            # Phase II handover photo (jjc.xidian.edu.cn/info/1039/2348.htm).
            # Both long wings carry 21. Their court opens east onto the lane.
            wing=min(330,(t-b)//3)
            front=l+min(230,(r-l)//3)
            volume(l,b,r,b+wing,h,m,True)
            volume(l,t-wing,r,t,h,m,True)
            volume(l,b+wing,front,t-wing,h,'balconies')
            s.box(front,b+wing,164,front+34,t-wing,171,'silver')
            code='name_outpost'+str(len(s.survey_blocks))
            s.styles[code]=(title,'')
            s.box(front+22,y-111,119,front+27,y+111,164,HIDE,sides={1:code},mode='fit')
            s.box(front,y-83,0,front+18,y+83,118,'glazing')
            s.box(front,y-126,171,front+76,y+126,184,'stone')
            continue
        elif (dorm and t-b>=800 and r-l>=690) or title=='未来信息科技创新研究大楼':
            # U-plan dorms, open side facing the lane, not a single sealed slab.
            w1=min(330,(r-l)//3)
            volume(l,b,l+w1,t,h,m,True)
            volume(r-w1,b,r,t,h,m,True)
            volume(l+w1,t-280,r-w1,t,h,'balconies',False)
            s.box(l+w1,t-320,123,r-w1,t-279,148,'silver')
            z=t-323
        else:
            volume(l,b,r,t,h,m,not family and min(r-l,t-b)>210)
            z=b-5
        if dorm or k=='research' or (title in ('校史馆','校友之家','行政辅楼','西门值班室','一站式服务大厅','南社区幼儿园')):
            code='name_outpost'+str(len(s.survey_blocks))
            s.styles[code]=(title,'')
            s.box(x-111,z-28,119,x+111,z-23,167,HIDE,sides={2:code},mode='fit')
            s.box(x-83,z-18,0,x+83,z,118,'glazing')
            s.box(x-126,z-76,171,x+126,z+7,184,'stone')
        elif family and (cx+cy)%4==0:
            # Offset rooftop stair penthouse, visually distinguish housing rows.
            s.box(x-121,y-48,h,x+75,y+48,h+58,'stone',sides={5:'roof'})
    # Anchored pairs of backboards. Keep the narrow access lanes unobstructed.
    for title,u,v,w,d,kind,_ in COURTS:
        if kind!='court' or '篮球' not in title or d<18:continue
        if not (title.endswith(('一','四','七','十')) or '全场' in title):continue
        x,y=xy(u,v)
        for j in (-1,1):
            yy=y+j*d*11
            if any(abs(x-A)<94 and abs(yy-B)<84 for A,B in clear):continue
            s.box(x-5,yy-6,0,x+5,yy+6,128,'iron')
            s.box(x-53,yy-5,99,x+53,yy+5,156,'silver',sides={3 if j<0 else 2:'hoop'},mode='fit')
            s.box(x-17,yy-j*18-11,103,x+17,yy-j*18+11,107,'red')
    # Graduate building 18 has one additional, closed storey above the accessible seven.
    x,y=xy(348,854)
    s.box(x-714,y-478,1446,x+714,y+478,1620,'residence',sides={2:'balconies',3:'balconies',5:'roof'})
    s.box(x-732,y-496,1620,x+732,y+496,1638,'stone',sides={5:'roof'})
    # Stepped walls at the former south map edge. Block the area outside the
    # actual campus even though Source encloses it in a rectangular sky box.
    for (u,v),(U,V) in zip(RIM,RIM[1:]):
        n=max(1,math.ceil(abs(V-v)/20))
        for j in range(n):
            left=xy(u+(U-u)*j/n,0)[0];right=xy(u+(U-u)*(j+1)/n,0)[0]
            top=xy(0,v+(V-v)*(j+.5)/n)[1]
            s.box(left,-15695,0,right,top,124,'brick',sides={5:'grass'},structural=True)
    for name,u,v,ang in [('西南门 · 动力区',144,21,90),('南社区 · 南端',627,-143,88),
                          ('北区 · 露天双池',67,724,87),('南区 · 篮球公园',122,294,180),
                          ('东南科研区 · 三栋实验楼',899,94,38),('大活 · 北湖岸',105,677,-112),('樱花大道 · 林荫段',481,403,90)]:
        x,y=xy(u,v)
        offsets=sorted([(i,j) for i in range(-10,11) for j in range(-10,11)],key=lambda p:p[0]**2+p[1]**2)
        for i,j in offsets:
            a,b=x+i*47,y+j*47
            if not any(l-45<a<r+45 and d-45<b<t+45 and h>18 and z<120 for l,d,z,r,t,h in (o.b for o in s.boxes)):
                s.points.append((name,a,b,ang))
                s.waypoints.append((name,a,b))
                break

def terrain(s,xy):
    # This single, continuous projection spans each separate floor cut. Keep
    # the physical verges and steps, discard obsolete rectangular road paint.
    for o in s.boxes:
        l,b,z,r,t,h=o.b
        plaza=0<=z<=3 and h<=4 and l<1250 and r>512 and t>4770 and b<11890 and t-b>2000
        east=(z==0 and h==3 and l>9500 and t==2976)
        if (z==-240 and h==0) or plaza or east or (z==0 and h<=3 and o.mats[0] in ('xdu/asphalt','xdu/roadpaint','xdu/grass')):
            o.mats=list(o.mats)
            o.mats[5]='xdu/sitemap'
            o.mode='atlas'
    s.styles['name_survey']=('长安校区','CHANG’AN CAMPUS')


@lru_cache(maxsize=1)
def paths():
    return fit_lanes(raw_paths())

@lru_cache(maxsize=1)
def raw_paths():
    rows=json.loads(Path(__file__).with_name('survey.json').read_text('utf8'))['objects']
    def register(x,y):
        # Piecewise road registration. Northern classroom gates and the two
        # field curbs are held in place when fitting the east-west spines.
        u=np.interp(x,[0,131,334,465,530,604,944,1010],[7,145,347,465,534,604,942,998])
        v=np.interp(y,[-248,-145,0,190,263,399,512,590,673,834,899,1000],
                    [-170,-142,0,184,258,372,483,580,666,813,897,988])
        return (round(u,2),round(v,2))
    segments=[]
    primary={155287600:'砺学路',155287601:'梧桐大道',155287602:'厚德路',
             159457644:'求真路',159457649:'银杏大道',159457653:'笃行路'}
    for r in rows:
        t=r['tags']
        if 'highway' not in t or t.get('area')=='yes':continue
        idx=r['id']
        if idx in (159349007,159349073,159349084,166446450):continue
        pts=[register(x,y) for x,y in r['poly']]
        if idx in primary:
            if idx==155287601:
                pts=[(138,0),(138,24),(132,56),(132,180),(137.5,198),(137.5,247),
                     (137,265),(136,349),(136,403),(143,487),(143,685),(134,715),(134,782),(136,823),(136,879),(135,902),(135,990)]
                segments.append((pts,8,primary[idx]))
                continue
            if idx==155287600:
                pts[18:21]=[(585,438),(592,455),(604,489)]
            if idx==155287602:pts[0:3]=[(7,696),(26,696),(91,693)]
            if idx==159457649:pts=[(max(x,943) if 595<y<695 else x,y) for x,y in pts]
            if idx==159457653:
                pts=[(923,449),(907.1,444.9),(902.5,434.2),(893.75,434.58),(858.3,434.58),(838,443),(830.2,425.8),(830,403)]+pts[4:24]+[(273,379),(231,382),(207,392),(137,392)]
            if idx==159457644:
                pts=[(x,round(max(y,672 if 736<x<860 else 668 if 585<x<=736 else 666),2)) for x,y in pts]
            segments.append((pts,11,primary[idx])); continue
        if t.get('name')=='海棠二路':
            segments.append(([(465,668),(465,810),(457,821),(450,830),(450,990)],4,'海棠二路'))
            continue
        if t.get('name')=='海棠路':
            segments.append(([(449,897),(395,897),(383,916.8),(267,916.8),(252,898),(208,893),(134,890)],6,'海棠路'))
            continue
        # Skip paths outside the surveyed wall, and omit footways that cut
        # straight through the later sports complex and conference centre.
        if idx!=243103693 and max(abs(y) for x,y in r['poly'])>1080:continue
        ok=[]
        for x,y in pts:
            edge=np.interp(x,*zip(*RIM))
            if y<edge+3 or x<5 or x>996 or (x>754 and 160<y<390):
                if len(ok)>1:segments.append((ok,4,''))
                ok=[];continue
            ok.append((x,y))
        if len(ok)>1:
            segments.append((ok,3 if t['highway'] in ('footway','steps') else 6,t.get('name','')))
    # Touying plan for Dingxiang and the two sides of the stadium, August 2026.
    segments.extend([
       ([(143,578),(270,578),(335,580),(507,580),(650,574),(764,574),(812,580),(995,580)],14,'新长征路'),
       ([(134,322),(204,322),(206,287),(275,297),(333,301),(383,299),(441,283),(526,257),(581,255),
         (672,270),(749,289),(778,305),(802,337),(820,369),(830,425),(855,430),(900,433),(941,478)],9,'南区通道'),
       ([(138,197),(456,197),(477,207),(475,346),(476,483)],11,'樱花大道'),
       ([(211,192),(209,303),(210,371)],6,'丁香内街'),
       ([(358,194),(358,303)],6,''),
       ([(535,668),(535,815)],9,'礼仪广场'),
       ([(514,815),(511.2,818.33),(511.2,842.08),(514,850),(514,961),(532,979),(549,962),(549,815)],8,'两综外侧路'),
       ([(534,963),(534,997)],10,'北门'),
       
       ([(826,815),(896,813),(958,815),(973,823),(978,880),(977,991)],8,''),
       ([(820,900),(975,901)],7,'校医院南侧'),
       ([(17,963),(17,701),(27,692),(26,670),(21,547),(19,379),(18,189)],7,'西侧慢行道'),
       ([(19,771),(127,773)],5,''), ([(745,315),(780,320),(820,308),(823,282),(824,169)],5,''),
       ([(591,475),(591,340),(748,340),(748,481)],5,'网安大楼侧路'),
       ([(721,315),(762,308),(767,281),(768,220),(794,186),(832,165),(977,165)],6,'场馆通道'),
       ([(897,415),(940,415),(963,398),(963,293),(959,165)],6,''),
       ([(824,236),(885,236),(959,236)],5,''),
       ([(826,299),(821,307),(814,321),(807,342)],5,'西落客区'),
       ([(269,923),(279,827),(266,794)],6,''),
       ([(511,956),(511,816)],5,''), ([(550,956),(550,816)],5,''),
       ([(305,812),(331,815),(397,812),(485,813)],8,'海棠东路')])
    # Garden lanes and the southern household compounds. Add a staggered
    # collector at the eastern research group, beyond the old map edge.
    segments.extend([([(154,v),(424,v),(457,v+4)],4,'') for v in (22,54,90,123,156)])
    segments.extend([([(x,20),(x,184)],4,'') for x in (182,270,369,446)])
    segments.extend([([(477,176),(533,164),(651,123),(799,45),(875,7)],5,''),
                     ([(734,195),(734,151),(862,151),(985,157),(982,-24)],6,'东南科研区'),
                     ([(774,201),(816,126),(902,2),(929,-31)],6,''),
                     ([(882,105),(979,106)],4,''), ([(888,32),(983,32)],4,'')])
    return segments

def fit_lanes(segments):
    """Keep smaller paths to a building's frontage, never through a slab.
    Register against the actual envelopes after the stair and door cuts.
    """
    from campus import make
    s=make(0)
    rects=[(500+x/24,475+y/24,w/48,d/48)
           for key,x,y,w,d,*unused in [*s.buildings,*s.survey_blocks] if key!='sport']
    from haitang import parts,X,Y
    for a,b,c,d in parts:rects.append((500+(X+(a+c)/2)/24,475+(Y+(b+d)/2)/24,(c-a)/48,(d-b)/48))
    rects.append((895,361,58.75,58.75))
    rects.append((919,856,35.5,23))
    out=[]
    for points,w,n in segments:
        if n:
            out.append((points,w,n))
            continue
        line=[]
        def emit():
            if len(line)>1 and sum(math.dist(a,b) for a,b in zip(line,line[1:]))>4:
                out.append((line[:],w,n))
            line.clear()
        for (x,y),(u,v) in zip(points,points[1:]):
            lo,hi,bot,top=min(x,u),max(x,u),min(y,v),max(y,v)
            pad=w/2+.35
            near=[(a,b,c+pad,d+pad) for a,b,c,d in rects if lo<a+c+pad and hi>a-c-pad and bot<b+d+pad and top>b-d-pad]
            steps=max(1,math.ceil(math.hypot(x-u,y-v)*2))
            for i in range(steps+1):
                X,Y=round(x+(u-x)*i/steps,2),round(y+(v-y)*i/steps,2)
                hit=any(abs(X-a)<c and abs(Y-b)<d for a,b,c,d in near)
                if hit:
                    emit()
                elif not line or line[-1]!=(X,Y):
                    if i>1 and len(line)>1:line[-1]=(X,Y)
                    else:line.append((X,Y))
        emit()
    return out

def ground(guide=False):
    size=2048 if guide else 4096
    sx,sy=size/1000,size/1179
    im=Image.new('RGB',(size,size),'#c7dabe' if guide else '#46563b')
    pen=ImageDraw.Draw(im)
    rng=random.Random(4703)
    def pt(x,y):return round(x*sx),round((1000-y)*sy)
    def rect(x,y,w,d):return (*pt(x-w/2,y+d/2),*pt(x+w/2,y-d/2))
    def path(a,col,w=1):
        pen.line([pt(x,y) for x,y in a],fill=col,width=max(1,round(w*sx)),joint='curve')
    def circle(x,y,r,col,w):
        pen.ellipse(rect(x,y,2*r,2*r),outline=col,width=max(1,round(w*sx)))
    for x,y,r in [(534,487,56),(229,432,45),(594,190,17),(71,632,22),(287,750,34),
                  (794,525,19),(782,693,28),(674,396,32),(448,428,12),(520,738,19)]:
        circle(x,y,r,'#f6f1e6' if guide else '#aaa28e',4)
        circle(x,y,r-7,'#91b292' if guide else '#667052',1)
    if not guide:
        # All patterns originate in scene units, including the kerbs, crosswalks,
        # parking stalls and expansion joints. No map pixels are reused.
        for _ in range(1850):
            x=rng.uniform(0,1000);y=rng.uniform(-170,1000)
            u=rng.uniform(.2,12)
            pen.ellipse(rect(x,y,u,u*.76),fill=rng.choice(('#474f39','#526047','#566548','#46573d')))
    # Paved apron connecting entrance thresholds to the walks. These are
    # ground finishes, apart from the cross passage in 23 which has a real slab.
    from campus import make
    ref=make(0)
    def paving(x,y,w,d):
        rc=rect(x,y,w,d)
        pen.rectangle(rc,fill='#dfdcd1' if guide else '#777975',outline='#d4ceba' if guide else '#969283',width=2)
        if guide:return
        l,b,r,t=rc
        for u in range(l+18,r-2,18):
            pen.line((u,b+2,u,t-2),fill='#686b65',width=1)
        for v in range(b+16,t-2,16):
            pen.line((l+2,v,r-2,v),fill='#626763',width=1)
    for key,x,y,w,h in ref.buildings:
        x,y,w,h=500+x/24,475+y/24,w/24,h/24
        if key=='sport':
            pen.ellipse(rect(x,y,121,121),fill='#e3ddce' if guide else '#7a7f7d',outline='#aaa48b',width=5)
            for radius in [42,46,51,55]:circle(x,y,radius,'#cfcabf' if guide else '#605f59',.7)
            for k in range(36):
                a=math.tau*k/36
                path([(x+math.cos(a)*r,y+math.sin(a)*r) for r in (40,60)],'#cbc6b5' if guide else '#71726e',.5)
        else:
            paving(x,y,w+7,h+6)
        for side in (-1,1):
            paving(x,y+side*(h/2+5),17,11)
            paving(x+side*(w/2+3),y,8,12)
    for x,y,w,d in [(919,856,13,90),(919,856,50,10),(919,831,22,10),(919,881,22,10),
                    (348,822,14,23),(895,425,18,32),(893,302,61,43),(826,361,32,17),
                    (959,361,24,17),(888,234,20,18),(888,174,16,21),
                    (920,911,13,24),(944,458,14,12),(535,722,31,128),
                    (297,909,12,35),(705,819,17,28),(318,282,16,35),(273,306,13,27)]:
        paving(x,y,w,d)
    # Outer lanes and diagonal cuts in the tree belt between the two arcades.
    for v in (850,876,900,924,945):
        path([(515,v-4),(551,v+7)],'#e7e1cb' if guide else '#a89f87',3.6)
    for u in (516,556):
        for v in (717,734,750,767,784):
            pen.rectangle(rect(u,v,17.7,13.6),fill='#93b588' if guide else '#526642',outline='#beb69f',width=3)
    for _,x,y,w,d,typ,n in ref.survey_blocks:
        if typ not in ('research','dorm') or y<-6600:continue
        paving(500+x/24,475+y/24-d/48-3,12,8)
    for x,y in [(298,449)]:
        for r in (17,18,19.5,21):circle(x,y,r,'#e5e3d5' if guide else '#93958a',1.2)
    # The flag and the basin stand on stone paving, not a traffic lane.
    paving(535,743,18,135)
    for i in (-1,1):
        path([(535+i*7,676),(535+i*7,810)],'#b2a898' if guide else '#535454',.75)
    roads=sorted((r for r in paths() if r[2]!='礼仪广场'),key=lambda p:p[1])
    for pts,w,name in roads:
        if w<8:path(pts,'#fefaf0' if guide else '#9e9988' if w<5 else '#6f716a',w)
    for pts,w,name in roads:
        if w>=8:path(pts,'#aeb7ac' if guide else '#bcb6a4',w+4.4)
    if not guide:
        for pts,w,name in roads:
            if w>=8:path(pts,'#343932',w+1.1)
    for pts,w,name in roads:
        if w>=8:path(pts,'#fffef5' if guide else '#4d5150',w)
    if not guide:
        for pts,w,name in roads:
            if w<8:continue
            for (a,b),(c,d) in zip(pts,pts[1:]):
                L=math.hypot(c-a,d-b)
                if L<6:continue
                dx=(c-a)/L;dy=(d-b)/L
                for j in range(3,int(L)-3,9):
                    path([(a+j*dx,b+j*dy),(a+(j+4)*dx,b+(j+4)*dy)],'#dfbb68',.68)
                for k in [-1,1]:
                    v=(w/2-.65)*k
                    path([(a+v*dy,b-v*dx),(c+v*dy,d-v*dx)],'#dedac9',.55)
        for x,y in [(980,580),(937,580),(419,580),(145,580),(532,665),(145,372),(535,815),(927,813),(114,692),(68,694),(855,430),(780,305)]:
            for j in range(-3,4):path([(x-3,y+j*1.32),(x+3,y+j*1.32)],'#c9c6b2',.72)
        for x,y in [(135,850),(136,945),(139,458),(137,402),(134,754),(943,628),(514,942),(549,936)]:
            for j in range(-3,4):path([(x+j*1.12,y-3),(x+j*1.12,y+3)],'#dfdcd1',.69)
        for x,y,n in [(738,384,11),(640,464,14),(401,196,11),(263,202,12),(365,497,14),(751,800,11)]:
            pen.rectangle(rect(x,y,n*4+5,19),fill='#767571')
            for j in range(n):
                u=x+(j-n*.5)*4
                path([(u,y-7),(u,y+7),(u+4,y+7)],'#b7b5ac',.3)
    if not guide:
        for R in (15,19,23,27,32):
            circle(907,580,R,'#905b49' if R==23 else '#939189',3 if R==23 else .62)
        for i in (-1,1):
            for u in range(17,95,16):
                path([(535+10*i,703+u),(535+32*i,703+u)],'#938b7e',3)
        for v in (723,742,763,779):
            path([(508,v),(563,v)],'#a79d8b',1.5)
    # Two circular aprons visible in the 2019 overhead walk at 00:26 and
    # 00:40. Paver joints point toward the smaller central cover.
    for x,y,r in [(820,318,21),(862,425,20)]:
        pen.ellipse(rect(x,y,2*r,2*r),fill='#e1e2d8' if guide else '#848785')
        circle(x,y,r,'#af6d59' if guide else '#854e44',2.2)
        for j in range(16):
            a=math.tau*j/16
            path([(x+t*math.cos(a),y+t*math.sin(a)) for t in (3,r-1.1)],'#bebeba' if guide else '#6c706d',.43)
        for k in (3.2,9,14,18):circle(x,y,k,'#aeaea3' if guide else '#61615d',.45)
    for p in LAKES:
        q=[pt(x,y) for x,y in p]
        pen.line(q+q[:1],fill='#e2d9b8' if guide else '#737468',width=round(sx*6),joint='curve')
        pen.polygon(q,fill='#66b1c3' if guide else '#2e6268')
        pen.line(q+q[:1],fill='#82c0c5' if guide else '#427878',width=round(sx*1.6),joint='curve')
    for title,x,y,w,d,kind,level in COURTS:
        rc=rect(x,y,w,d);mark='#d8d7c5'
        pen.rectangle(rect(x,y,w+1.6,d+1.6),fill='#e1d9bf' if guide else '#9f9482')
        if kind=='track':
            pen.rounded_rectangle(rc,radius=int(w*sx*.49),fill='#af5948')
            for t in range(1,9):
                pen.rounded_rectangle(rect(x,y,w-t*2,d-t*2),radius=max(1,int((w/2-t)*sx)),outline='#e8c0ab',width=2)
            for j in range(12):
                v=y+d*.66*((j+.5)/12-.5)
                pen.rectangle(rect(x,v,w*.71,d*.66/12),fill=('#587c46','#627f4e')[j%2])
            pen.rectangle(rect(x,y,w*.71,d*.66),outline=mark,width=3)
            for i in (-1,1):
                for k in range(8):
                    u=x+i*(w/2-1-k)
                    path([(u,y-d*.19+k*.8),(u+i,y-d*.19+k*.8)],'#efeacf',.51)
                pen.rectangle(rect(x,y+i*(d*.33-2.5),13,5),outline=mark,width=2)
            path([(x-w*.354,y),(x+w*.354,y)],mark,.36);circle(x,y,7,mark,.38)
            for i in (-1,1):
                pen.rectangle(rect(x,y+i*(d*.33-6),27,12),outline=mark,width=2)
        elif kind=='pool':
            pen.rectangle(rc,fill='#4693ab',outline='#b9d7d5',width=4)
            for i in range(1,8):path([(x+w*(i/8-.5),y-d*.43),(x+w*(i/8-.5),y+d*.43)],'#305b6e',.28)
        else:
            pen.rectangle(rc,fill={'field':'#688e52','tennis':'#426990'}.get(kind,'#a35747'),outline=mark,width=1)
            pen.rectangle(rect(x,y,w*.87,d*.88),outline=mark,width=1)
            path([(x-w*.43,y),(x+w*.43,y)],mark,.33)
            if kind=='court':
                circle(x,y,min(w,d)*.17,mark,.16)
                for q in (-1,1):circle(x,y+q*d*.30,min(w,d)*.13,mark,.19)
            elif kind=='tennis':pen.rectangle(rect(x,y,w*.65,d*.57),outline=mark,width=1)
    pen.polygon([pt(*v) for v in RIM+[(1000,-180),(0,-180)]],fill='#a8b7ad' if guide else '#3b4536')
    if not guide:
        # Tileable small-scale material detail is supplied separately in VMT.
        noise=np.random.default_rng(23).normal(0,4.2,(size,size)).astype('int16')
        a=np.asarray(im).astype('int16')
        for q in range(3):a[:,:,q]+=noise
        im=Image.fromarray(np.clip(a,0,255).astype('uint8'))
    return im



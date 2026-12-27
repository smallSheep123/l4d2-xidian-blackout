"""Dining hall elevations. Reference photographs in docs/三处餐厅.md.

The photographed elevation faces south in the campaign. The pictures do not
resolve the compass direction, nor the buildings' complete window schedules.
"""

def dress(b):
    from source import mat
    s,x,y,a,h,k=b.s,b.x,b.y-b.c,b.a,b.h,b.key
    # The original low sign conflicts with the names on the actual elevations.
    # Keep both the shelter and all the door openings below it.
    sign=next(o for o in s.boxes if o.mats[2]==mat('name_'+k) and o.b[1]==y-126)
    s.boxes.remove(sign)
    def p(l,r,d,D,z,Z,m,face=None):
        o=s.box(x+l,y-D,z,x+r,y-d,Z,m,sides={2:face} if face else None,
                mode='fit' if face else 'tile')
        if z>=132:o.visual_only=True
        return o
    # Flush glass infill on the existing ground floor window walls.
    for o in s.boxes:
        l,t,z,r,T,Z=o.b
        if t==y-10 and z==0 and Z==184 and x-a-1<=l<r<=x+a+1 and o.mats[2]==mat('windows'):
            o.mats[2]=mat('refectory_base')
            o.mode='fit'
    back=b.elevation(1)
    back(-a-14,a+14,32,78,h-8,h+24,'silver')
    for j in (-1,1):
        u,U=sorted((j*199,j*(a-93)))
        back(u,U,18,98,147,159,'iron')
        back(u,U,24,48,372,396,'stone')
    # The entrance rail and canopy are below this continuous shadow line.
    p(-356 if k=='hc' else -a,a,19,57,164,206,
      'stone' if k=='hc' else 'silver' if k=='zcant' else 'refectory_tile')
    if k=='zcant':
        for z in (206,414):
            p(-a,a,30,39,z,z+155,'iron','refectory_strip')
        p(-a,a,29,64,361,414,'silver')
        p(-a,a,29,68,569,640,'silver')
        p(-267,267,64,70,361,414,'silver','refectory_z')
        p(-267,267,68,74,569,640,'silver','refectory_bamboo')
        p(-a,a,23,83,640,651,'iron')
        # Stepped cores carry rolled-metal shading around the entire post.
        for j in (-1,1):
            u=j*296
            p(u-33,u+33,79,132,0,640,'silver','refectory_round')
            p(u-24,u+24,132,142,0,640,'silver','refectory_round')
            p(u-35,u+35,83,144,640,651,'silver')
            lo,hi=sorted((j*199,j*263))
            p(lo,hi,18,129,147,159,'glazing')
        p(-360,360,143,174,147,157,'silver')
        p(-263,263,129,143,147,157,'glazing')
        for u in (-169,169):
            p(u-6,u+6,10,162,159,164,'silver')
    elif k=='hc':
        # Raised stone wall with a recessed vertical slot, next to the deep
        # rectangular gallery. The wall can stand clear of the stair wells.
        p(-a,-734,25,95,0,687,'stone')
        p(-734,-668,29,47,206,687,'iron','refectory_slot')
        p(-668,-356,30,99,0,687,'stone')
        p(-599,-491,99,103,256,627,'stone','refectory_crabapple')
        p(-a,-356,23,108,687,724,'stone')
        p(-356,a,31,42,206,594,'glazing','refectory_h')
        p(-356,a,31,146,594,640,'stone')
        p(-356,a,42,81,559,574,'stone')
        p(-356,a,42,88,372,398,'stone')
        p(-356,a,42,100,206,218,'iron')
        for u in (-311,260,534,799):
            p(u-25,u+25,102,146,0,594,'stone')
        p(-356,a,146,154,594,605,'iron')
        p(-356,a,31,158,640,651,'silver')
    else:
        m='refectory_tile'
        p(-a,640,30,42,206,640,m,'refectory_d')
        p(640,a,30,76,206,640,m)
        p(709,803,76,81,264,540,m,'refectory_lilac')
        p(667,860,76,79,552,603,'iron','refectory_slot')
        p(-a,a,27,89,640,651,'iron')
        p(-a,a,57,151,159,203,m)
        p(-a,a,129,155,151,159,'stone')
        p(-a,a,129,149,145,151,'iron')
        for u in (-865,-548,-242,242,548,865):
            p(u-28,u+28,83,145,0,145,m)
        for u in (-a+30,-375,149,616):
            p(u-24,u+24,42,76,206,640,m)
    s.points.append((s.styles['name_'+k][0]+' · 南侧门廊',(x-444 if k=='zcant' else x-98),y-(622 if k=='zcant' else 922),56 if k=='zcant' else 84,6))


def art():
    from materials import canvas,label,age
    import random, math
    rng=random.Random(284)
    out={}
    def save(name,im):
        out['refectory_'+name]=age(im,.63)
    def wall(w,h,clay=False):
        im,d=canvas('#766a60' if clay else '#aaa999',w,h)
        for y in range(0,h,8 if clay else 66):
            for x in range(0,w,23 if clay else 94):
                b=rng.randint(-4,4)
                c=tuple(q+b for q in ((116,107,99) if clay else (173,171,159)))
                d.rectangle((x,y,x+(21 if clay else 92),y+(6 if clay else 64)),c)
        return im,d
    def pane(d,x,y,w,h,n,steel=False):
        d.rectangle((x-3,y-5,x+w+3,y+h+3),'#282827')
        d.line((x-3,y+h+4,x+w+3,y+h+4),'#acaa96',3)
        for j in range(n):
            left=x+round(w*j/n)
            right=x+round(w*(j+1)/n)
            color=rng.choice(((55,72,76),(42,54,59),(46,58,65),(49,62,65),(74,75,68)))
            for i in range(h):
                sh=int(12-i*30/h-26*max(0,1-i/17))
                d.line((left,y+i,right,y+i),tuple(max(9,q+sh) for q in color))
            if rng.random()<.54:
                d.line((left+4,y+23,right-5,y+23),rng.choice(('#646652','#777664','#555858')),2)
            d.line((left,y,left,y+h),'#131f21',5)
            d.line((left+2,y,left+2,y+h),'#8c9690' if steel else '#434648')
        for t in (.24,.77):
            line=y+int(t*h)
            d.line((x,line,x+w,line),'#151d20',4)
            d.line((x,line+2,x+w,line+2),'#6a7371')
    save('tile',wall(256,256,True)[0])
    im,d=wall(1024,256)
    pane(d,4,8,1014,203,14,True)
    save('base',im)
    im,d=canvas('#777f7d',1024,128)
    pane(d,5,7,1014,111,23,True)
    save('strip',im)
    im,d=wall(1024,512,True)
    for y in (52,302):
        for x in (39,386,731):
            pane(d,x,y,min(292,1004-x),170,6)
    save('d',im)
    im,d=canvas('#4a514c',1024,512)
    for y in (59,293):pane(d,6,y,1010,195,18)
    save('h',im)
    im,d=canvas('#252c2c',128,256)
    pane(d,4,6,120,243,3)
    save('slot',im)
    for name,word,clay in [('crabapple','海棠餐厅',False),('lilac','丁香餐厅',True)]:
        im,d=wall(128,512,clay)
        for i,ch in enumerate(word):
            for q,c in [(5,'#494238'),(0,'#d3c7a1' if clay else '#555957'),(-2,'#e1d8bb' if clay else '#444947')]:
                label(d,(64+q,65+126*i+q),ch,95,93,c)
        save(name,im)
    im,d=canvas('#969e9d',512,64)
    for t in range(0,512,85):d.line((t,0,t,64),'#5e6868')
    save('z',im)
    im,d=canvas('#b4b9b6',512,128)
    for t in range(0,512,85):d.line((t,0,t,128),'#7f8988')
    for i,c in enumerate('竹园餐厅'):
        label(d,(104+i*101,48),c,72,74,'#202529')
    label(d,(256,101),'ZHUYUAN   DINING-HALL',404,29,'#2f3332')
    save('bamboo',im)
    im,d=canvas('#899295',64,512)
    for i in range(64):
        q=int(77+59*math.sin(math.pi*i/64)+47*math.exp(-((i-19)/8)**2))
        d.line((i,0,i,511),(q-6,q,q+3))
    for i in range(73,512,82):d.line((0,i,63,i),'#4e5654')
    save('round',im)
    return out

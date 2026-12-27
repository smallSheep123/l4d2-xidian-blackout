"""Relief on the photographed teaching fronts and real serving hatches at 两综.

All placement is measured in the local coordinate frames of the existing
walls. On upper floors we never cover a door. At ground level the arcade
windows look into existing shops. A waist-high sill and a continuous bar
remain collidable, even where the evacuation has broken the glass.
"""


def counters(s):
    if s.chapter!=13:return
    from . import elevations
    old=s.group,s.tier
    remove=set()
    rows=[]
    for o in s.boxes:
        if o.group not in ('zc','dc') or 'xdu/lv_entry' not in o.mats:continue
        l,b,z,r,t,h=o.b
        if h!=126 or z!=6 or r-l!=14 or t-b<170:continue
        axis=s.cores[o.group][0]
        if abs(l-axis)>200:continue
        rows.append((o.group,1 if l<axis else -1,b,o))
    rows.sort(key=lambda v:v[:3])
    s.hatches=[]
    for i,(g,d,y,o) in enumerate(rows):
        l,b,z,r,t,h=o.b
        x=r if d>0 else l
        # Keep some shutters down. Open one or both serving points, so
        # the entire length of the arcade is not a mirror of the other side.
        serial=(i+(3 if d<0 else 0)+(2 if g=='dc' else 0))%7
        if serial in (1,5) or (b<340 and d<0):continue
        f=1 if d>0 else 0
        match=[v for v in s.boxes if v.group==g and 'xdu/wc_smoke' in v.mats and
               v.b[1:3]==(b,z) and v.b[4:]==(t,h) and v.b[f*3]==x+d]
        if len(match)!=1:continue
        remove.add(id(match[0]))
        s.group,s.tier=g,0
        style='em_foyer' if g=='zc' else 'em_umber'
        elevations._requests.add(style)
        kick=(47,48,45,51,48,50,48)[serial]
        rail=kick+32
        # Remount the original skin on a separate plinth. The opening above
        # it goes through both wall planes, with the same inner sill height.
        o.b=l,b,z,r,t,kick
        o.mats=['xdu/'+style]*4+['xdu/iron','xdu/wr_zinc']
        o.mode='tile'
        def sl(a,u,v,A,U,V,m,solid=False):
            x0,x1=sorted((x+d*a,x+d*A))
            q=s.box(x0,u,v,x1,U,V,m,structural=solid)
            if not solid:q.visual_only=True
            q.full=True
            return q
        # Rolled metal counter, painted jambs and narrow glazed transom.
        sl(-17,b,kick,4,t,kick+3,'wr_zinc')
        sl(-14,b,114,0,t,126,'wc_metal',True)
        sl(-12,b,rail,-2,t,rail+5,'iron',True)
        sl(-13,b,rail+5,-1,t,rail+7,'wr_zinc')
        for u in (b,t-6):
            sl(-14,u,kick+3,0,u+6,114,'wc_return',True)
        # No clear aperture reaches a crouching player's height. Keep
        # sight lines between the rails for missiles and ranged attacks.
        for u in (b+(t-b)//4,b+(t-b)*3//4):
            if serial in (2,4) and u>(b+t)/2:continue
            sl(-9,u-2,kick+3,-5,u+2,rail,'wc_metal')
            sl(-9,u-2,rail+7,-5,u+2,114,'wc_metal')
        if serial in (0,3,6):
            stop=(b+t)//2-7 if serial==6 else b+13
            # One end retains a sliding shutter with a hanging bottom rail.
            lo=96 if serial==0 else 88
            sl(-11,stop,lo,-4,stop+96,114,'so_rib')
            sl(-12,stop-1,lo-3,-3,stop+97,lo,'iron')
        # Light comes from the existing interior, not a neon outline.
        if serial in (0,4,6):
            sl(-15,b+17,111,-3,b+80,114,'iron')
            sl(-14,b+19,109,-4,b+78,111,'tube')
            s.pools.append((x-25*d,b+48,101,(78,59,35) if g=='dc' else (48,57,53),163))
        s.hatches.append((x,b,t,kick,rail,d))
    s.boxes[:]=[o for o in s.boxes if id(o) not in remove]
    s.group,s.tier=old


class Front:
    def __init__(self,s,f,face,u,z):
        self.s,self.f,self.face,self.u,self.z=s,f,face,u,z
        self.sign=1 if f%2 else -1
    def part(self,a,t,b,A,T,B,key,*,full=False):
        lo,hi=sorted((round(self.face+self.sign*t),round(self.face+self.sign*T)))
        l,r=round(self.u+a),round(self.u+A)
        z,h=round(self.z+b),round(self.z+B)
        if hi<=lo or r<=l or h<=z:return
        rect=(lo,l,z,hi,r,h) if self.f<2 else (l,lo,z,r,hi,h)
        faces=(0,1,2,3,4,5) if full else (self.f,2,3,4,5) if self.f<2 else (0,1,self.f,4,5)
        obj=self.s.skin(*rect,key,faces)
        obj.scale_lip=False
    def fins(self,w,h,n,pitch):
        # Return frames on both sides of a recessed fire stair. Chamfer-like
        # caps underneath stop the vertical glass at the base of the flight.
        for a in (-14,w-3):
            self.part(a,0,0,a+15,32,h,'em_zincrim')
        for i in range(n):
            z=5+i*pitch
            self.part(-10,1,z,w+9,37,z+6,'wr_zinc',full=True)
            if i%3==2:self.part(-8,1,z+6,w+7,23,z+11,'iron')
    def bays(self,w,h,rows,cols,stone,deep=False):
        # The paired lights terminate on a common projecting sill and
        # return into dark jambs. Projecting lintels cast a second edge.
        W,H=w/cols,h/rows
        for i in range(cols):
            u=W*i
            l=u+W*.135;r=u+W*.865
            for j in range(rows):
                z=H*j
                lo=z+H*(.26 if stone=='em_limestone' and deep else .22)
                top=z+H*.845
                dep=17 if deep else 11
                self.part(l-7,0,lo-6,r+7,dep+6,lo,'wr_zinc')
                self.part(l-7,0,top,r+7,dep,top+9,stone)
                self.part(l-7,0,lo,l+2,dep,top,stone)
                self.part(r-2,0,lo,r+7,dep,top,stone)
                mid=(l+r)/2
                self.part(mid-5,0,lo,mid+5,dep-1,top,stone)
    def office(self,w,h,rows,cols,style):
        W,H=w/cols,h/rows
        # Broader jambs on the Xinyuan portico. Patinated fascia on office
        # wings and narrow horizontal ledges across the blue stair glass.
        for j in range(rows+1):
            z=j*H
            if z>h-6:continue
            self.part(1,0,z,w-1,16,z+6,'em_zincrim')
        for i in range(cols):
            x=i*W
            if style in ('works','faculty'):
                if (style=='works' and i in (1,3)) or (style=='faculty' and i==cols//2):
                    for a in [x+.10*W,x+.90*W]:
                        self.part(a-6,0,0,a+6,22,h,'wr_zinc')
                else:
                    for j in range(rows):
                        a=x+.12*W;b=x+.88*W
                        z=j*H+.29*H
                        self.part(a,0,z-9,b,22,z-2,'em_foyer')
                        self.part(a,0,z-2,b,25,z+1,'wr_zinc')
                        if style=='works':
                            self.part(a-6,0,z-9,a+4,18,z+H*.54,'em_umber')
            else:
                for j in range(rows):
                    if ((cols-1-i if self.f in (0,3) else i)+rows-1-j)%3:continue
                    z=j*H
                    p=x+W*.75 if self.f in (0,3) else x
                    self.part(p+1,0,z+6,p+W*.25,20,z+H-1,'em_limestone')
                    q=p-2 if p>x else p+W*.25
                    self.part(q,0,z+6,q+3,18,z+H-1,'wr_zinc')


def install(s):
    """Project only from faces actually present on the cut, above head height."""
    from . import elevations
    j=getattr(s,'chapter',0)
    if j not in (0,1,7,9,10,13):return
    if j==13:
        counters(s)
        elevations.required(s)
        return
    X,Y=getattr(s,'campus_origin',(0,0))
    old=s.group,s.tier
    s.returns=[]
    for o in list(s.boxes):
        if o.group not in ('a','c','e','f','g','admin','xy1','xy2'):continue
        l,b,z,r,t,h=o.b
        if h-z<449:continue
        for f,m in enumerate(o.mats[:4]):
            if not m.startswith(('xdu/ea_','xdu/ed_glass')):continue
            p=(l,r,b,t)[f]
            u=b if f<2 else l
            w=t-b if f<2 else r-l
            plane=p+(X if f<2 else Y)
            start=u+(Y if f<2 else X)
            anchor=(f,plane,start,z)
            s.group,s.tier=o.group,o.tier
            F=Front(s,f,p,u,z)
            if anchor in ((3,31545,8842,155),(2,30574,11208,163),(3,31538,7704,163),
                          (2,28846,24384,213),(2,28846,25680,213),(2,30886,31358,155)):
                _,style,rows,cols,seed=m.split('_')
                F.bays(w,h-z,int(rows),int(cols),'em_terracotta' if style=='russet' else 'em_limestone',style in ('russet','fins'))
            elif anchor==(0,16836,30950,180):
                F.fins(w,h-z,14,41)
            elif anchor==(0,29422,31094,179):
                F.fins(w,h-z,16,36)
            elif anchor in ((2,35279,36652,185),(2,35279,37632,185),
                            (2,38350,38432,163),(2,38350,37504,163),(0,39532,37690,155),
                            (3,31970,37776,163),(3,28082,40608,182),(1,41411,30850,0)):
                _,style,rows,cols,seed=m.split('_')
                rows=int(rows)
                if not z:
                    F.z+=round(h/rows)
                    rows-=1
                F.office(w,h-F.z,rows,int(cols),style)
            else:continue
            s.returns.append((s.group,anchor))
    s.group,s.tier=old
    elevations.required(s)


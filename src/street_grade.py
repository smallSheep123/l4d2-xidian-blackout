"""The lane centres stay clear. Only the shoulders and the east stair terrace
have independent collision. Heights are gameplay estimates in Hammer units."""
from source import HIDE

def place(s):
    # Replace the diagonal cordon at the gym with an accessible exterior stair.
    s.boxes[:]=[o for o in s.boxes if o.b!=(10272,-4216,0,10784,-4204,156)]
    s.props[:]=[p for p in s.props if not(p['kind'] in ('razorwire','wire512') and p['origin'][1]==-4210 and 10270<p['origin'][0]<10785)]
    x=10576
    low,high=-4664,-3904
    s.box(x-144,low,0,x+144,high,112,'stone',sides={5:'tile'},structural=True)
    stairs=[]
    for start,dy in [(low-280,1),(high+280,-1)]:
        stairs.append((x,start,0,dy,240,8,35,14))
        for n in range(8):
            a,b=sorted((start+dy*n*35,start+dy*(n+1)*35))
            s.box(x-120,a,0,x+120,b,(n+1)*14,'stone',sides={5:'floor'},structural=True)
    for u in (x-138,x+138):
        s.box(u-6,low,112,u+6,high,159,'stone',sides={5:'iron'})
    s.upper.append(dict(bounds=(x-144,low,x+144,high),stairs=stairs,z=112,
                        outdoor=True,place='annex_terrace'))
    s.waypoints.append(('远望谷东侧外梯平台',x,-4284,112))
    s.points.extend([('远望谷 · 副馆东梯',x,-5053,90,5),
                     ('远望谷 · 东平台向南',x,-4016,-93,112),
                     ('远望谷 · 西侧落客区',7420,-4020,-20,5),
                     ('终南游泳馆 · 西侧入口',7502,-6398,-13,5)])
    # Paved paths, raised 7–15 units above a carriageway, with a drop at each
    # crosswalk. The kerb is a real step for both the survivor and the navmesh.
    def curb(a,b,c,d,h=12):
        s.box(a,b,0,c,d,h,'stone',sides={5:'kerbpath' if c-a>d-b else 'kerbpathv'},structural=True)
    for side in (-1,1):
        # Xinyuan and the shop arcades, kept clear at the mid-block passages.
        for centre,start,end,half in [(5693,5140,7220,60),(5693,7510,7790,60),
               (10632,3290,4340,141),(10632,4860,5930,141),(10632,6140,6980,141),
               (-840,4880,5770,61),(-840,6100,7600,61)]:
            a,b=sorted((centre+side*half,centre+side*(half+66)))
            curb(a,start,b,end,12)
        for start,end in [(-10050,-8170),(-7830,-5350),(-4290,-3040),(-2430,-1170),
                           (2360,3440),(3780,4810),(6100,7100),(7380,8580),(8870,10210)]:
            centre=4728 if start>7000 else 4632 if start>=2300 else 4584
            b,d=sorted((centre+side*142,centre+side*216))
            curb(start,b,end,d,13)
        for start,end in [(2100,3810),(4120,5440),(5880,7396),(7740,8440),(8800,10195)]:
            b,d=sorted((2520+side*174,2520+side*243))
            curb(start,b,end,d,11)
    # Shorter paving courses approach the west doors of the two sports buildings.
    for i in range(3):
        curb(7548+i*170,-6735,7718+i*170,-6336,5+5*i)
    # Raise the rim of each forecourt, with a separate low course at the crossings.
    for a,b,c,d,h in [(7770,-4120,7940,-3570,10),(7940,-4090,8110,-3600,16),
                      (9820,-1660,10300,-1470,9),(9820,-1815,10300,-1660,16),
                      (10312,-5590,10406,-5430,11),(7910,-5570,7980,-4660,12)]:
        curb(a,b,c,d,h)
    # Door and landing lighting does not require a large floating label.
    for y in (low,high):
        s.pools.append((x-37,y,174,(76,72,52),322))

def finish():
    import numpy as np
    from PIL import Image,ImageDraw
    data=np.random.default_rng(437)
    a=Image.new('RGB',(512,256),'#797873')
    d=ImageDraw.Draw(a)
    for j in range(4):
        for i in range(-1,7):
            k=int(data.integers(111,149))
            x=i*84+(j%2)*42
            y=16+j*56
            d.rectangle((x,y,x+83,y+55),(k,k-2,k-9),'#575953',2)
            d.line((x+4,y+3,x+80,y+3),'#a29f94',2)
    for y in (0,241):
        d.rectangle((0,y,511,y+14),'#aea99b','#545550',3)
        for x in range(0,512,128):d.line((x,y,x,y+13),'#3f443d',3)
    im=Image.fromarray(np.clip(np.asarray(a)+data.normal(0,11,(256,512,1)),0,255).astype('uint8'))
    return {'kerbpath':im,'kerbpathv':im.transpose(Image.Transpose.ROTATE_90)}

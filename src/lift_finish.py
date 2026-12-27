"""Original fitting studies for the dormitory lift. The in-game door pair
uses the mounted office door skin. No game textures in the offline tour."""
import numpy as np
from PIL import Image,ImageDraw,ImageFont

def art():
    data={}
    rng=np.random.default_rng(707)
    def metal(name,w,h,level=135,n=1,shadow=True):
        v,u=np.mgrid[:h,:w].astype(np.float32)
        v/=h
        u=(u*n/w)%1
        # Broad bands reflected from ceiling lights, longitudinal brushing,
        # and darkening under the return folds of each sheet.
        x=u+v*.06
        a=level+27*np.sin(x*7.5+2)+13*np.cos(x*14)
        a+=51*np.exp(-((x-.18)/.078)**2)+35*np.exp(-((x-.74)/.075)**2)
        a+=rng.normal(0,6,(1,w))+rng.normal(0,4,(h,w))
        if shadow:a*=.75+.24*np.sin(np.pi*v)-.47*np.exp(-v*24)-.49*np.exp(-(1-v)*18)
        a*=1-.47*np.exp(-np.minimum(u,1-u)*42)
        a+=rng.normal(0,4,(h,w))
        im=Image.fromarray(np.clip(np.stack([a*.98,a*1.018,a*1.03],2),0,255).astype('uint8'))
        d=ImageDraw.Draw(im,'RGBA')
        for _ in range(w//4):
            px,py=int(rng.integers(w)),int(rng.integers(h))
            d.line((px,py,px+int(rng.normal(1,6)),py+int(rng.normal(0,3))),(26,19,12,64))
        data['lift_'+name]=im
        return d
    def screw(d,x,y,r=4):
        d.ellipse((x-r,y-r,x+r,y+r),'#313734','#c5c2b3',1)
        d.line((x-r+1,y-1,x+r-1,y+1),'#737871',2)
    def print_on(d,x,y,text,size,colour):
        f=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',size)
        d.text((x,y),text,font=f,anchor='mm',fill=colour)
    for side in [0,1]:
        d=metal('leaf'+str(side),256,512,155)
        d.rectangle((0,0,255,511),outline='#292b27',width=3)
        d.line((6,0,6,512),'#b6b7ad',2)
        for _ in range(56):
            x,y=int(rng.integers(255)),int(rng.integers(434,512))
            d.line((x,y,x+int(rng.normal(8,25)),y-5),(40,23,19,85),2)
    for name in ['side','back']:
        d=metal(name,1024,512,158,4)
        for x in (0,256,512,768,1024):
            d.rectangle((x-6,0,x+5,512),'#252a29')
            d.line((x+6,0,x+6,512),'#bcbdb6',2)
        d.rectangle((0,460,1024,512),'#464742')
        d.line((0,459,1024,459),'#c2c3b9',4)
        d.line((0,467,1024,467),'#171b1c',4)
        d.rectangle((0,0,1024,25),'#262a29')
        d.line((0,25,1024,25),'#969995',4)
        for x in (16,272,528,784):
            for i in range(23):
                d.rectangle((x+i*10,473,x+i*10+4,490),'#151716')
        # Residual adhesive from a removed notice.
        if name=='back':
            for x in (346,466):
                for y in (95,236):
                    d.polygon([(x-11,y-5),(x+22,y-13),(x+25,y),(x-8,y+9)],(230,209,150,94))
            d.rectangle((344,96,475,239),outline=(191,178,152,83),width=2)
        for _ in range(119):
            x=int(rng.integers(1024))
            y=int(rng.integers(359,456))
            d.line((x,y,x+int(rng.normal(12,37)),y-9),(38,24,13,64),int(rng.integers(1,4)))
    d=metal('panel',256,1024,170,1,False)
    d.rectangle((0,0,255,1023),outline='#212725',width=11)
    d.rectangle((12,7,242,1012),outline='#bcbfba',width=3)
    for x in (24,231):
        for y in (24,995):screw(d,x,y,6)
    for row in range(8):
        for col in range(13):
            x,y=56+col*12+(row%2)*5,163+row*11
            d.ellipse((x-3,y-3,x+3,y+3),'#262622')
    d.rounded_rectangle((33,48,222,138),6,'#2b312e','#c4c1b8',4)
    print_on(d,128,76,'1000 kg',26,'#d1cfc1')
    print_on(d,128,111,'13 PERSONS',17,'#aaada3')
    for x in (70,186):
        d.ellipse((x-31,746,x+31,808),'#202421','#ded3bd',4)
        d.ellipse((x-23,754,x+23,800),'#777469','#131a16',2)
        if x==70:
            d.arc((x-12,763,x+12,787),180,360,'#dedcc2',4)
            d.line((x-14,787,x+14,787),'#dedcc2',4)
            d.line((x-4,792,x+4,792),'#dedcc2',3)
        else:
            d.line((x-2,767,x+2,789),'#1f2522',6)
    d.rounded_rectangle((38,840,218,960),10,'#2c312c','#d1cec3',3)
    for y in range(876,930,8):d.line((85,y,171,y),'#171d1a',4)
    for i in range(1,8):
        # Continue the same brushed sheet around each circular recess.
        cx=(6+10*((i-1)%2))*256/22
        cy=(113-53-9*((i-1)//2))*1024/92
        key=data['lift_panel'].crop((round(cx-46),round(cy-44),round(cx+46),round(cy+44))).resize((128,128),Image.Resampling.LANCZOS)
        data['lift_key'+str(i)]=key
        d=ImageDraw.Draw(key,'RGBA')
        # Slightly dished keys with dark engraved centres, retaining bezel
        # and tactile pips. No permanent lit state on the call panel.
        for r,c in [(53,'#deded2'),(49,'#222620'),(42,'#6f756d'),(38,'#1c2425')]:
            d.ellipse((64-r,64-r,64+r,64+r),c)
        d.arc((20,20,108,108),191,336,'#e8e5db',5)
        print_on(d,64,63,str(i),53,'#eae4d2')
        for j in range(3):
            if i&(1<<j):screw(d,54+j*10,117,3)
    d=metal('call',128,256,176)
    for y in (80,176):
        d.ellipse((26,y-38,102,y+38),'#242b26','#e4dfd5',4)
        dy=14 if y==80 else -14
        d.line((46,y+dy,64,y-dy,82,y+dy),'#f0ddb5',6)
    # Recess the surround into the same worn, two-tone plaster as the hall.
    # Keep the skirting aligned across all seven floors of one tall brush.
    from htlift import STOPS
    from finishes import _wall
    coat=Image.fromarray(_wall(np.random.default_rng(1807)))
    for title,w in [('left',128),('return',32),('flank',512)]:
        result=Image.new('RGB',(w,4096))
        for z,end in zip(STOPS,STOPS[1:]+(1434,)):
            t=round((1434-end)*4096/1428)
            b=round((1434-z)*4096/1428)
            a=coat.crop((0,512-2*(end-z),min(w,512),512))
            result.paste(a.resize((w,b-t)),(0,t))
            if title=='left':
                d=ImageDraw.Draw(result)
                h=round(102*4096/1428)
                for x,c in [(105,'#686960'),(108,'#312e29'),(111,'#939389'),(114,'#b7b7ae'),(117,'#878985'),(121,'#646863'),(125,'#282b29')]:
                    d.line((x,b-h,x,b),c,4)
        data['lift_'+title]=result
    data['lift_right']=data['lift_left'].transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    for n in range(1,8):
        # A slim recess, two direction lenses and a fixed landing index.
        d=metal('head'+str(n),512,512,105,1,False)
        data['lift_head'+str(n)].paste(coat.crop((0,120,176,224)).resize((512,344)),(0,0))
        d.line((0,344,511,344),'#4a4840',5)
        d.rounded_rectangle((184,385,329,450),4,'#161c1b','#81837b',3)
        for x,h in [(214,10),(296,-10)]:
            d.polygon([(x-12,418+h),(x,418-h),(x+12,418+h)],'#6b6456')
        print_on(d,256,416,str(n),41,'#f1c38c')
        d.rectangle((0,497,511,511),'#1c201f')
        d.line((0,492,511,492),'#b9bbaf',3)
    d=metal('lamp',512,512,68,3)
    for x in [96,385]:
        d.rectangle((x-34,32,x+34,480),'#141716','#4a5354',6)
        for slot in (59,255):
            d.rectangle((x-19,slot,x+19,slot+189),'#a4aaa4' if x==96 else '#636f70')
            d.rectangle((x-12,slot+8,x+12,slot+181),'#e7e4cd' if x==96 else '#a5aeab')
            for y in range(slot,slot+190,24):d.line((x-23,y,x+23,y),'#4c5556',3)
    for i in range(11):d.line((224,220+i*6,287,220+i*6),'#191c1b',3)
    d=metal('rail',256,32,150,1,False)
    for y,c in [(0,'#2a2b28'),(5,'#e9e5d6'),(11,'#a7a9a3'),(21,'#424a4a'),(28,'#2a302e')]:
        d.line((0,y,256,y),c,7)
    d=metal('sill',256,64,110)
    for y in range(0,64,13):d.line((0,y,256,y),'#212424',6)
    floor=rng.normal(109,16,(512,512,1))
    im=Image.fromarray(np.clip(floor+np.array([2.,4.,-3.]),0,255).astype('uint8'))
    d=ImageDraw.Draw(im,'RGBA')
    for k,c,w in [(1,'#1e2223',16),(18,'#494b45',19),(39,'#bbb8a9',4),(47,'#494c47',4)]:
        d.rectangle((k,k,511-k,511-k),outline=c,width=w)
    for _ in range(260):
        x,y=map(int,rng.integers(512,size=2))
        d.line((x,y,x+int(rng.normal(5,9)),y+7),(28,26,22,67),int(rng.integers(1,4)))
    data['lift_floor']=im
    # A worn, split lining. The centre edges have rubber seals. The two
    # halves share a scuff at shin height without cloning either pattern.
    for i in (0,1):
        d=metal('inner'+str(i),256,512,133)
        d.rectangle((0,0,255,511),outline='#282b29',width=3)
        outer=5 if i==0 else 250
        d.line((outer,5,outer,504),'#a3a79d',3)
        seam=252 if i==0 else 3
        d.line((seam,0,seam,511),'#282c2a',8)
        d.line((seam+12*i-6,4,seam+12*i-6,508),'#8f988e',2)
        for y in (12,16,490,501):d.line((0,y,255,y),(25,21,16,72),2)
        for _ in range(84):
            x=int(rng.integers(0,256))
            y=int(rng.integers(390,492))
            d.line((x,y,x+int(rng.normal(8,19)),y-int(rng.normal(4,5))),(28,17,11,71),int(rng.integers(1,4)))
        for _ in range(20):
            u=int(rng.integers(140,314))
            v=int(rng.normal(407,5))
            d.line((u-i*256,v,(u-i*256)+int(rng.integers(8,90)),v+4),(31,21,14,50),2)
        if i==0:
            for x,y in [(42,115),(125,122),(38,202)]:
                d.polygon([(x,y),(x+13,y-9),(x+19,y+4),(x+3,y+11)],(211,200,153,64))
            for y in range(285,329,3):
                u=round(218+np.sin(.16*y)*3-(y-284)*.16)
                d.line((u,y,u-int(rng.integers(3,22)),y+2),(62,32,26,57),3)
    d=metal('casing',256,512,111)
    for x in (12,242):
        for y in (17,269,487):screw(d,x,y,3)
    for y in range(470,493,5):d.line((26,y,229,y),'#323431',2)
    d=metal('track',512,32,109,3,False)
    d.rectangle((128,6,383,18),'#1f2422')
    for x in range(136,379,7):d.line((x,7,x,17),'#393d38',2)
    d.line((0,25,512,25),'#111513',3)
    return data

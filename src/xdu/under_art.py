"""Original service-level finishes. No campus photography or branded panels."""
from random import Random
from math import cos,sin,pi
from PIL import Image,ImageDraw
from materials import canvas,age,label


def _tiles(wet=False):
    r=Random(324 if wet else 213)
    im,d=canvas('#515958',512,512)
    sz=128 if wet else 64
    rgb=(112,122,120) if wet else (124,162,155)
    for i in range(0,512,sz):
        for j in range(0,512,sz):
            k=r.randrange(-7,7)
            d.rectangle((i+2,j+2,i+sz-1,j+sz-1),tuple(v+k for v in rgb))
            d.line((i+2,j+sz-1,i+2,j+2,i+sz-1,j+2),tuple(v+k+26 for v in rgb),2)
            if r.random()<.13:
                d.polygon([(i,j),(i+19,j+1),(i+9,j+6),(i+6,j+12)],'#635d53')
    d=ImageDraw.Draw(im,'RGBA')
    if wet:
        # Damp halos have no raised surface, so the pitch of the floor
        # remains independent from the highlights in the joint network.
        for _ in range(6):
            x,y=r.randrange(89,424),r.randrange(56,456)
            for j in range(26):
                u,v=x+r.randrange(-52,52),y+r.randrange(-28,28)
                d.ellipse((u-33,v-22,u+33,v+22),(22,43,52,15))
            d.line((x-27,y+15,x+2,y+17,x+23,y+11),(189,198,187,68),2)
    else:
        for _ in range(7):
            x=r.randrange(12,495);y=r.randrange(7)*64
            for j in range(15):
                u=x+r.randrange(-10,11)
                d.line((u,y,u+r.randrange(-4,5),y+r.randrange(16,70)),
                       (95,59,31,r.randrange(11,62)),r.randrange(1,5))
    return age(im,.82)


def _control():
    im,d=canvas('#d4d2c7',256,512)
    for r,c in ((1,'#676f71'),(4,'#43494c'),(8,'#ecece7')):
        d.rectangle((r,r,255-r,511-r),outline=c,width=3)
    label(d,(128,42),'循 环 水 泵',190,24,'#263039')
    d.rectangle((42,86,216,206),'#7b807e')
    d.rectangle((39,82,212,202),'#242d31')
    d.rectangle((52,94,201,183),'#395d64')
    d.line((57,128,84,128,84,109,147,109,147,167,197,167),'#9db9ae',3)
    for x in (66,104,139):
        d.line((x,144,x,161,x+16,161),'#80a5b9',2)
        d.ellipse((x-4,143,x+4,151),'#c69f5c')
    for i,(txt,c) in enumerate([('运行','#6a8d6b'),('停止','#7e302a'),('故障','#b79556')]):
        x=60+i*68
        label(d,(x,242),txt,60,17,'#1d2729')
        d.ellipse((x-18,254,x+18,290),'#303b40',outline='#84898c',width=3)
        d.ellipse((x-11,259,x+12,282),c)
        d.line((x-5,263,x+4,262),'#c5cfc4',2)
    d.polygon([(139,340),(103,396),(174,396)],'#dbb045',outline='#302f2a',width=4)
    d.polygon([(147,352),(130,372),(141,372),(136,387),(151,368),(139,368)],'#312f25')
    d.rectangle((19,324,31,408),'#61635c')
    d.rectangle((20,322,28,383),'#bbc0b2')
    for i in range(14):
        d.line((134+i*4,431,134+i*4,450),'#4c5453',1+i%3)
    return age(im,.82)


def _record():
    im,d=canvas('#46666a',512,512)
    d.rectangle((14,18,498,494),'#cabd9c')
    d.rectangle((19,22,492,96),'#324c4f')
    label(d,(256,60),'水处理设备巡检记录',424,42,'#e6dcc0')
    for y in range(104,462,39):d.line((24,y,489,y),'#6b746c',2)
    for x in (24,110,197,300,400,489):d.line((x,104,x,455),'#6b746c',2)
    for x,t in zip((67,153,248,350,445),('班次','泵组','压力','阀位','复核')):
        label(d,(x,123),t,70,21,'#27373a')
    r=Random(71)
    for j in range(6):
        v=169+j*39
        for x in (67,151,241,346,444):
            if j==5 and x>155:break
            d.line([(x+r.randrange(-22,22),v+r.randrange(-11,8))
                    for _ in range(6)],'#47556a',2)
    d.polygon([(452,462),(498,424),(498,494),(399,494)],'#6f695b')
    d.polygon([(452,462),(492,430),(449,426)],'#e1d8c6')
    for x in (38,472):d.ellipse((x-6,21,x+6,33),'#9f8767')
    return age(im,.93)


def _way():
    im,d=canvas('#153f35',512,128)
    d.rectangle((7,7,504,120),outline='#b7dbbf',width=4)
    label(d,(298,65),'安全出口',324,59,'#c4e6cc')
    for i in range(4):
        d.rectangle((33+i*19,86-i*17,52+i*19,99),'#c4e6cc')
    d.line((24,68,72,26,54,26),'#c4e6cc',6)
    d.line((72,26,72,46),'#c4e6cc',6)
    return age(im,.45)


def _dial():
    im,d=canvas('#525957',128,128)
    d.ellipse((1,1,126,126),'#bab9ac',outline='#262f31',width=6)
    d.ellipse((10,10,118,118),'#d6d3bc',outline='#616665',width=3)
    for j in range(19):
        a=pi*(.75+j/12)
        def q(r):return (64+r*cos(a),64+r*sin(a))
        d.line((q(38 if j%3 else 31),q(49)),'#81392d' if j>=14 else '#2a3e43',3)
    d.line((73,73,30,46),'#182128',4)
    d.ellipse((58,58,70,70),'#47595d')
    label(d,(64,90),'MPa',36,13,'#242829')
    return age(im,.5)


def paints():
    yield 'uc_floor',_tiles(True)
    yield 'uc_ceramic',_tiles()
    yield 'uc_control',_control()
    yield 'uc_record',_record()
    yield 'uc_way',_way()
    yield 'uc_dial',_dial()
    im,d=canvas('#505957',256,64)
    for i in range(2,256,16):
        d.rectangle((i,6,i+9,59),'#182327',outline='#7b8885',width=2)
    d.line((0,1,256,1),'#9c9f92',2)
    d.line((0,62,256,62),'#293232',3)
    yield 'uc_grate',age(im,.65)
    im,d=canvas('#255071')
    d.line((2,0,2,255),'#5a798e',3)
    for x,y in ((26,33),(123,52),(225,178),(5,212)):
        d.line((x,y,x+5,y+1,x+14,y-7),'#877255',2)
    yield 'uc_steel',age(im,.77)

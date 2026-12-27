"""Joinery of sealed openings, including the non-interactive side of a stop."""
import math,random

SHAPES={'sh_roller':(70,112),'sh_shutter':(512,256),'shutters':(512,512),
        'east_gate':(512,256),'keybank':(512,512),'lv_keypanel':(512,256),
        'dw_closed':(100,200),**{'nt_keys'+str(i):(504,584) for i in range(18)}}


def _shackle(f,x,y,d,finish):
    # Backplate behind the strap, saddle, captive staple and a six-sided
    # tumbler. The bow joins both legs. There is daylight under the arch.
    f.box(x-4.1,y-9,x+4.1,y-1.5,d-.06,d+.68,11,10)
    f.box(x-1.1,y-6.1,x+1.1,y-3.55,d+.62,d+5.4,1,10)
    f.box(x-1.31,y-6.4,x+1.31,y-3.3,d+5.4,d+5.9,15,11)
    f.bow(x,y-2.3,d+3.58,2.87,.61,2,8,10)
    for a in (-2.87,2.87):
        f.rod(x+a,y-2.3,d+3.58,x+a,y+.24,d+3.58,.61,2)
        f.disc(x+a,y-7.43,.42,d+.65,d+.93,2,0,8)
    # Narrow top shoulder, lock body with a projecting ferrule, return
    # on the lower edge. A dark slot sits in a stepped, round escutcheon.
    f.box(x-4.3,y,x+4.3,y+6.5,d+1.95,d+5.21,finish,25)
    f.box(x-4.04,y-.26,x+4.04,y,d+2.14,d+5.07,2,11)
    f.box(x-4.18,y+6.47,x+4.18,y+7.08,d+1.88,d+5.39,11,10)
    f.disc(x,y+3.07,1.84,d+5.18,d+5.44,11,10,12)
    f.disc(x,y+3.07,1.45,d+5.44,d+5.65,30,2,12)
    f.disc(x,y+2.74,.51,d+5.65,d+5.74,0,10,8)
    f.box(x-.21,y+3.16,x+.21,y+4.1,d+5.65,d+5.75,0)
    for a in (-3.32,3.32):
        f.disc(x+a,y+4.83,.35,d+5.19,d+5.37,2,11,6)


def _seal(f):
    # Only the room side carries a padlock. A second copy on the exterior
    # would suggest a second breakable target. Vary the type of restraint.
    style=f.variant
    inside=style in (1,2,3)
    for i in range(2,27,2):
        if i in (6,20,22) or inside and 10<=i<=15:continue
        y=(i*18+4)*112/512
        f.box(5.5,y,64.5,y+.52,-.10,.75,1,11)
    if inside:
        tint=(19,11,17)[style-1]
        pos=(44,26,40)[style-1]
        y=(49,52,47)[style-1]
        for x in (10,60):
            f.box(x-3.7,y-5,x+3.7,y+10,-.11,.88,10,1)
        # Actual bolted straps go over a steel or timber crossbar. Keep
        # both of the pre-existing head and foot braces clear.
        f.box(5.15,y-2,64.85,y+7,.84,4.6,tint,21 if style==1 else 10)
        f.box(5.34,y-2.35,64.66,y-2,.87,4.4,20 if style==1 else 2,11)
        if style==2:
            f.box(6,y+5.8,64,y+6.76,4.6,5.26,2,10)
        for x in (10,60):
            for v in (y-3.31,y+7.05):
                f.box(x-2.5,v,x+2.5,v+1.26,.88,5.25,11,10)
            f.box(x-2.5,y-3.31,x+2.5,y+8.31,5.25,6.27,26,11)
            for cy in (y-1.76,y+6.54):
                f.disc(x,cy,1.02,6.23,6.49,11,10,10)
                f.disc(x,cy,.64,6.49,6.93,15,1,6)
        _shackle(f,pos,y+5.6,4.6,(22,11,25)[style-1])
    else:
        # Service window and shop fascia use a real pull and kick rail.
        # Keep the upper-left area clear for the paper on the post office.
        f.box(3,105,67,110,-.08,1.66,11,10)
        f.box(3,104,67,105,-.06,2,2,10)
        for x in (30,40):
            f.box(x-1.28,94,x+1.28,100,-.1,1.68,26,10)
            f.rod(x,97,1.68,x,97,4.37,.67,2)
        f.rod(29.6,97,4.37,40.4,97,4.37,.68,1)
        for x in (7,63):
            f.disc(x,107.5,.78,1.66,2.33,2,11,6)


def _lockers(f,m):
    for col in range(3):
        x=168*col
        for t in (29,494):
            for y in range(t,t+59,12):
                f.box(x+32,y-5,x+136,y,-.07,.55,1,11)
        # Preserve the printed room number inside its actual card slot.
        f.frame(x+37,127,x+133,184,6,-.1,.84,11,10)
        for a in (82,282,468):
            f.rod(x+5,a,.28,x+5,a+24,.28,.55,1,6)
        if not f.variant:
            f.box(x+113,232,x+149,325,-.13,.56,10,11)
            for a in (244,310):
                f.rod(x+130,a,.51,x+130,a,2.41,.5,2,7)
            f.rod(x+130,241,2.41,x+130,313,2.41,.56,15,7)
        if m=='nt_keys14' and col==0:continue
        f.disc(x+130,356,12.6,-.16,.79,1,10,10)
        f.disc(x+130,356,9.1,.79,1.07,2,11,10)
        f.box(x+128,350,x+132,362,1.07,1.16,0,10)


def draw(f,m):
    if m=='sh_roller':
        _seal(f)
    elif m=='sh_shutter':
        # Shop channels, kick rail and handles are already in the world.
        # Fold the slats between them, including smaller serving hatches.
        if f.h<21:return
        for i in range(1,15,2):
            y=i*16+2
            f.box(6,y,506,y+2.7,-.11,.68,1,10)
    elif m in ('shutters','east_gate'):
        w,h=f.W,f.H
        for a in (4,w-12):
            f.box(a,4,a+8,h-4,-.12,1.37,11,10)
        if m=='shutters':
            for y in range(44,444,44):
                f.box(16,y,496,y+5,-.06,.67,1,11)
            if f.variant==0:
                f.box(209,445,303,473,-.07,.41,10)
                for x in (219,293):f.box(x-4,448,x+4,466,.4,3.3,11,10)
                f.box(215,449,297,458,3.3,4.82,2,11)
        else:
            for y in range(26,h-30,26):f.box(15,y,w-15,y+2,-.1,1,1,10)
            for x in (47,465):
                f.box(x-9,185,x+9,214,-.12,1.33,10)
                f.disc(x,199,6.28,1.31,2,2,11,8)
                f.box(x-4,198,x+4,200,2,2.09,0)
    elif m.startswith('nt_keys'):
        _lockers(f,m)
    elif m=='keybank':
        # Raised bezels leave the original terminal text and numbers visible.
        f.frame(172,150,337,362,10,-.12,1.23,11,10)
        f.frame(220,288,291,342,7,-.12,1.51,26,10)
        f.box(227,284,286,290,-.12,3,2,11)
        for row in range(7):
            for col in range(6):
                if col in (2,3) and 1<row<5:continue
                x=7+83*col;y=9+71*row
                f.box(x+61,y+21,x+73,y+35,-.14,.71,11,10)
                f.box(x+61,y+21,x+73,y+25,.7,1.33,2,11)
    elif m=='lv_keypanel':
        rng=random.Random(9617)
        for y in (4,87,169):
            for x in range(9,488,55):
                f.disc(x+26,y+27,4.33,-.1,.86,1,10,6)
                if rng.random()>=.67:continue
                red=rng.choice((False,True))
                f.box(x+26,y+44,x+41,y+66,-.08,.56,16 if red else 7,11)
                f.rod(x+25,y+47,.84,x+21,y+68,.84,.36,2,5)
    elif m=='dw_closed':
        # The welded beam is already a physical part of this door.
        for x in (4,94):
            f.box(x,6,x+2,123,-.06,1.66,1,10)
            f.box(x,145,x+2,195,-.06,1.66,1,10)
        for y in (7,89,192):f.box(6,y,94,y+3,-.11,1.25,11,10)

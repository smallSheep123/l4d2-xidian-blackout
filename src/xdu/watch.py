"""Top-centre stopwatch for the one timed chapter.

Ordinary campaign mode doesn't initialise a Mutation HUD. Display the face
through a stock map entity instead. No custom mode, client configuration,
HUD layout or fonts are installed. Only small clamped transparent tiles
are shipped. There is deliberately no texture covering the crosshair.
"""
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from srctools.vtf import VTF, ImageFormats, VTFFlags

DURATION=150
DURATION_TEXT=f'{DURATION//60} 分 {DURATION%60} 秒'
BATCH=10


def install(s,point):
    assert s.chapter==9 and DURATION%BATCH==0
    # SwitchOverlay indices are 1-based. Each block starts with a multiple
    # of 10. A manual switch leaves the server responsible for timekeeping.
    for j in range(DURATION//BATCH):
        keys={}
        for i in range(BATCH):
            keys['OverlayName'+str(i+1)]='xdu/evac/t%03d'%(DURATION-j*BATCH-i)
            keys['OverlayTime'+str(i+1)]=-1
        s.ent('env_screenoverlay',*point,targetname='xd_seconds_'+str(j),**keys)


@lru_cache(1)
def numbers():
    # Only the four numerals are rasterised. The font isn't distributed.
    root=Path('C:/Windows/Fonts')
    return ImageFont.truetype(str(root/'verdanab.ttf' if (root/'verdanab.ttf').exists() else root/'arialbd.ttf'),50)


def face(t):
    assert 0<t<=DURATION
    im=Image.new('RGBA',(256,128))
    d=ImageDraw.Draw(im)
    dark=(10,10,9,172)
    edge=(182,180,164,188)
    white=(224,224,215,247)
    ink=(222,157,125,250) if t<=10 else white
    d.rounded_rectangle((20,26,235,101),8,(2,3,3,137),outline=(12,12,11,168),width=4)
    d.rounded_rectangle((23,29,232,98),6,dark,outline=edge,width=2)
    # Slightly wider than a circle in texture coordinates for 16:9 output.
    # Continuous hand angle shows the last minute without any flashing.
    from math import sin,cos,pi
    d.ellipse((37,46,84,86),outline=ink,width=5)
    d.line([(60,43),(60,38)],ink,5)
    d.line([(53,38),(67,38)],ink,5)
    d.line([(78,53),(83,48)],ink,5)
    th=(t%60)*pi/30
    d.line([(60,66),(round(60+sin(th)*15),round(66-cos(th)*13))],ink,4)
    d.ellipse((57,63,63,69),fill=ink)
    text=f'{t//60}:{t%60:02}'
    # Fixed baseline and optical centre prevent the timer from jumping as
    # narrow glyphs replace wide ones. The display is deliberately quiet.
    d.text((158,64),text,anchor='mm',font=numbers(),fill=ink)
    return im


VMT='''"UnlitGeneric"
{
 "$basetexture" "xdu/evac/t%03d"
 "$basetexturetransform" "center 0 0 scale 8 9 rotate 0 translate -3.5 -0.195"
 "$translucent" "1"
 "$ignorez" "1"
 "$nolod" "1"
 "$nomip" "1"
}
'''


def assets(root):
    folder=root/'materials/xdu/evac'
    folder.mkdir(parents=True,exist_ok=True)
    flags=(VTFFlags.CLAMP_S|VTFFlags.CLAMP_T|VTFFlags.EIGHTBITALPHA|
           VTFFlags.NO_MIP|VTFFlags.NO_LOD)
    for t in range(1,DURATION+1):
        k=folder/('t%03d'%t)
        im=face(t)
        v=VTF(*im.size,version=(7,2),fmt=ImageFormats.DXT5,flags=flags)
        v.get().copy_from(im.tobytes())
        d=k.with_suffix('.vtf')
        with d.open('wb') as handle:v.save(handle)
        m=k.with_suffix('.vmt')
        m.write_text(VMT%t,'ascii',newline='\n')
        yield d
        yield m
    from .clock_cut import BURN
    for i,(start,tone,amount) in enumerate(BURN,1):
        k=folder/('burn'+str(i))
        im=Image.new('RGBA',(32,32),(*tone,amount))
        v=VTF(*im.size,version=(7,2),fmt=ImageFormats.RGBA8888,flags=flags)
        v.get().copy_from(im.tobytes())
        d=k.with_suffix('.vtf')
        with d.open('wb') as handle:v.save(handle)
        m=k.with_suffix('.vmt')
        m.write_text('"UnlitGeneric"\n{\n "$basetexture" "xdu/evac/burn'+str(i)+
                     '"\n "$translucent" "1"\n "$ignorez" "1"\n "$nolod" "1"\n "$nomip" "1"\n}\n',
                     'ascii',newline='\n')
        yield d
        yield m


"""Campaign UI renderer. The original widescreen key art lives alongside this file."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import os,random

BG=Path(__file__).with_name("nightfall.png")
HEAD=os.getenv("XDU_FONT","C:/Windows/Fonts/msyhbd.ttc")
PAPER="#e7e2d2"
EMBER="#ee6f44"
def face(px):return ImageFont.truetype(HEAD,px)

def poster(size,compact=False,subtitle="长安校区",number=None):
    canvas=Image.new("RGB",size)
    w,h=size
    # The title occupies the dark sky above the gates. Retain the clock and
    # the headlights together even on the 4:3 poster and the square tile.
    canvas.paste(Image.open(BG).convert("RGB").resize(size,Image.Resampling.LANCZOS))
    draw=ImageDraw.Draw(canvas)
    em=int(w*(.127 if compact else .101))
    x,y=round(w*.074),round(h*(.156 if not compact else .105))
    small=max(12,int(em*.155))
    draw.rectangle((x,y,x+round(em*.25),y+small),fill=EMBER)
    draw.text((x+round(em*.33),y),"X I D I A N    /    0 0 : 3 1" if not compact else "XIDIAN    /    031",font=face(small),anchor="lt",fill=PAPER)
    y+=round(em*.33)
    # Mask only the lettering. Small registration marks give it a worn ink edge.
    mask=Image.new('L',(w,h))
    md=ImageDraw.Draw(mask)
    for i,c in enumerate("西电失联"):
        u=x+round((i*.99+(.22 if i>1 else 0))*em)
        md.text((u,y),c,font=face(em),anchor='lt',fill=246,stroke_width=max(1,em//82))
    rng=random.Random(93)
    for _ in range(em*16):
        u=x+rng.randrange(round(4.18*em));v=y+rng.randrange(em)
        md.line((u,v,u+rng.randint(1,8),v-1),fill=rng.randrange(12,202))
    canvas.paste(PAPER,(0,0,w,h),mask)
    draw.rectangle((x+round(1.999*em),y+round(.39*em),x+round(2.12*em),y+round(.51*em)),fill=EMBER)
    yy=y+round(1.22*em)
    if number is None:
        draw.text((x,yy),"长 安 校 区    /    合 作 战 役" if not compact else "长 安 校 区",font=face(int(.194*em)),anchor="lt",fill=PAPER)
    else:
        draw.text((x,yy),f"{number:02}   /   {subtitle}",font=face(int(.231*em)),anchor="lt",fill=PAPER)
    return canvas

def assets(addon,dist):
    im=poster((2048,1152))
    im.save(dist/'poster.jpg',quality=96,subsampling=0)
    square=poster((1024,1024),True)
    square.resize((256,256),Image.Resampling.LANCZOS).save(addon/'addonimage.jpg',quality=93)
    textures={'vgui/xd_signal_wide':im.resize((2048,1024),Image.Resampling.LANCZOS),
              'vgui/xd_signal':poster((1366,1024)).resize((1024,1024),Image.Resampling.LANCZOS),
              'vgui/maps/xd_signal':square.resize((512,512),Image.Resampling.LANCZOS)}
    from campaign import CHAPTERS
    for i,title in enumerate(CHAPTERS,1):
        textures['vgui/maps/xd_select'+str(i)]=poster((768,576),True,title,i).resize((512,512),Image.Resampling.LANCZOS)
    return textures


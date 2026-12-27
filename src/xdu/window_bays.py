"""Place windows on the fitted elevations, before cropping to the map sector.

The artwork supplies the recessed back of each opening. Pixel bounds use
the original canvas, including non-power-of-two residential storeys.
"""
import re
from . import residence_lights

_WINGS = {'ochre':(5,5),'sand':(5,5),'labs':(5,5),'xy':(5,5),
          'annex':(3,3),'archive':(4,4),'office':(7,6),'research':(7,5),
          'studio':(5,3),'workshop':(4,6)}
_CURTAIN = {'history','alumni','gallery','chancery','pillars','glazed','wave','trophy','track'}


def _teaching(style,rows,cols):
    # teaching_art._wall. The brick wings have two separate openings per
    # pier. The archive has a high continuous band above the shelving.
    for j in range(rows):
        t,b=round(1024*j/rows),round(1024*(j+1)/rows)
        p=t+round((b-t)*.163)
        q=t+round((b-t)*.711)
        for i in range(cols):
            l,r=round(1024*i/cols),round(1024*(i+1)/cols)
            if style=='annex':yield l+14,r-16,t+48,b-73,'lab'
            elif style=='archive':yield l+3,r-3,p+21,q-14,'band'
            elif style in ('office','research'):yield l+12,r-12,t+9,b-21,'lab'
            elif style=='studio':yield l+15,r-15,t+24,b-37,'band'
            elif style=='workshop':yield l+45,r-45,t+32,b-46,'pair'
            elif style=='xy' and i in (1,3):yield l+21,r-21,t+10,b-13,'lab'
            else:
                gap=4 if style=='labs' else 7
                yield l+29,(l+r)//2-gap,p,q,'pair'
                yield (l+r)//2+gap,r-29,p,q,'pair'


def _school(style,rows,cols,w,h):
    # Match elevations._field, in particular its alternating masonry screens.
    if style=='foil':return
    for j in range(rows):
        t,b=round(h*j/rows),round(h*(j+1)/rows)
        H=b-t
        for i in range(cols):
            l,r=round(w*i/cols),round(w*(i+1)/cols)
            W=r-l
            if style in _CURTAIN:
                x,y=6,9
                left=l+3
                if style=='gallery':x+=int(.08*H);y+=int(.12*H)
                if style=='wave':x+=int(.14*H);y+=int(.10*H)
                if style in ('history','alumni','pillars','chancery'):
                    wide=(i+j+(style=='alumni'))%3==0
                    left=l+max(6,int(W*(.25 if wide else .088)))+5
                yield left,r-3,t+x,b-y,'curtain'
            elif style in ('stacks','clinic','feed','kiosk','awning','market'):
                x,y={'stacks':(.245,.343),'clinic':(.12,.3)}.get(style,(.13,.17))
                yield l+2,r-3,t+round(H*x),b-round(H*y),'band'
            elif style=='studio':
                yield l+int(W*.062),r-int(W*.062),t+round(H*.19),b-round(H*.16),'band'
            elif style in ('works','faculty'):
                if i in (1,3) if style=='works' else i==cols//2:
                    yield l+int(W*.105),r-int(W*.105),t+9,b-14,'curtain'
                else:
                    yield l+int(W*.14),r-int(W*.14),t+round(H*.17),b-round(H*.29),'lab'
            else:
                v=round(W*(.13 if style=='russet' else .14))
                c=(l+r)//2
                for a,A in ((l+v,c-6),(c+6,r-v)):
                    if A-a>=17:
                        yield a,A,t+round(.155*H),b-round(H*(.26 if style=='fins' else .22)),'pair'


def spans(m,W,b,t):
    if m.startswith(('er_','lv_','so_','es_')):
        yield from residence_lights.spans(m,W,b,t)
        return
    H=t-b
    if m=='ws_actrow':
        yield 41*W/512,472*W/512,t-188*H/256,t-63*H/256,'band'
        return
    if m=='ws_eastglass':
        yield 5*W/512,507*W/512,t-250*H/256,t-5*H/256,'band'
        return
    if m in ('ed_cold','ed_day','ed_front'):
        for i in range(4):
            yield W*(256*i+8)/1024,W*(256*i+246)/1024,t-H*216/256,t-H*30/256,'lab'
        return
    if m in ('ed_glass','ed_tower'):
        for row in range(4):
            for col in range(2 if W>298 else 1):
                w=W/(2 if W>298 else 1)
                yield w*col+2,w*(col+1)-2,t-H*(row+.973)/4,t-H*(row+.03)/4,'atrium'
        return
    if m.startswith('nic_') and m[4:].isdigit():
        # Net security building: double leaf with a bronze fin, the blind
        # section at the foot and the upper grille remain uncovered.
        for row in range(int(m[4:])):
            dh=H/int(m[4:])
            for col in range(12):
                yield (85*col+7)*W/1024,(85*col+84)*W/1024,t-dh*(row+137/176),t-dh*(row+4/176),'bronze'
        return
    if m=='refectory_strip':
        if 64<=W<=592 and 72<=H<=184:
            yield 3,W-3,b+4,t-4,'band'
        return
    if m.startswith('ea_'):
        _,style,rows,cols,_=m.split('_')
        rows,cols=int(rows),int(cols)
        w=1024 if cols>=5 or rows>4 and cols>2 else 512
        h=1024 if rows>=4 else (512 if rows>=2 else 256)
        cuts=_school(style,rows,cols,w,h)
    elif m.startswith('ed_') and (style:=m[3:].removesuffix('_upper')) in _WINGS:
        rows,cols=_WINGS[style]
        w=h=1024
        cuts=_teaching(style,rows-int(m.endswith('_upper')),cols)
    else:return
    for a,A,p,q,kind in cuts:
        yield a*W/w,A*W/w,t-q*H/h,t-p*H/h,kind

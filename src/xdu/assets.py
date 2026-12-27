"""Shared originals. Generate a stock-material reference or an original VTF,
and an entirely original compressed proxy for the standalone renderer."""
from pathlib import Path
from io import BytesIO
import hashlib,json,time
from PIL import Image
from source import mat,SKY,HIDE
import materials
ROOT=Path(__file__).resolve().parents[2]
ADDON=ROOT/'build'/'addon'
CACHE=ROOT/'build'/'artwork'
META=CACHE/'index.json'
KEY_ART=Path(__file__).with_name('liyi-night.png')

def needed(s):
    keys={m for o in s.boxes for m in o.mats}
    if getattr(s,'campus_doors',()):
        keys.update(mat(k) for k in ('dw_alu','dw_bronze','wc_metal','wr_oak','wc_smoke','wr_zinc','glazing'))
    if any(o.owner and o.owner.get('_detail')=='floats' for o in s.boxes):
        keys.update(mat('nt_cord'+str(i)) for i in range(4))
    for o in s.boxes:
        if (o.owner or {}).get('_detail')=='grille':
            from .security_grilles import geometry
            keys.update(mat(k) for p,k in geometry(o.owner['_station']))
        if (o.owner or {}).get('_detail')=='plunger':
            from . import switchgear
            keys.update(mat(k) for p,k in switchgear.moving(o.owner))
        if (o.owner or {}).get('_detail') in ('handgoods','aidbox'):
            from . import handgoods
            keys.update(mat(k) for p,k in handgoods.faces(o.owner['targetname']))
    if any(o.owner and o.owner.get('_detail')=='plush' for o in s.boxes):
        from . import plush
        keys.update(mat(k) for p,k in plush.faces())
    keys.update(mat(k) for k in ('grass','skyline','cloudcover','stone','asphalt','iron','blue','silver','signal','tube','floor'))
    keys.update(mat(k) for g,t,poly,k in getattr(s,'surfaces',()))
    keys.update(mat(k) for poly,k in getattr(s,'geometry',()))
    return {k for k in keys if k.startswith('xdu/')}

def variant(key,im):
    # The viewer does not ship Valve textures or meshes. Limit original art to
    # 1024, retaining enough detail in chalk lines and lecture notes.
    w,h=im.size
    if max(w,h)>1024 and key not in ('xdu/skyline',):
        scale=1024/max(w,h)
        im=im.resize((round(w*scale),round(h*scale)),Image.Resampling.LANCZOS)
    out=BytesIO()
    im.save(out,format='WEBP',quality=(90 if 'scare_' in key else 84),method=3)
    return out.getvalue()

def read():
    return json.loads(META.read_text('utf8')) if META.exists() else {}

def dimensions():
    return {k:tuple(r['size']) for k,r in read().items()}

def paint(textures,subset=None,addon=ADDON,report=True):
    CACHE.mkdir(exist_ok=True,parents=True)
    (CACHE/'xdu').mkdir(exist_ok=True)
    index=read()
    subset=set(textures) if subset is None else set(subset)
    fresh=0
    for key,im in sorted(textures.items()):
        if key not in subset:continue
        im=im.convert('RGBA' if key.split('/')[-1].startswith('scare_') else 'RGB')
        # Older VTF 7.2 supports power-of-two axes only. UV project() uses
        # the post-resample dimensions, preserving the in-world aspect.
        def size(x):return 1<<round(__import__('math').log2(x))
        dims=tuple(map(size,im.size))
        if im.size!=dims:im=im.resize(dims,Image.Resampling.LANCZOS)
        row=dict(size=list(im.size),mode=im.mode,sha256=hashlib.sha256(im.tobytes()).hexdigest())
        web=(CACHE/key).with_suffix('.webp')
        hit=index.get(key)==row
        if not hit or not web.exists():
            web.parent.mkdir(exist_ok=True,parents=True)
            web.write_bytes(variant(key,im))
            fresh+=1
        old=addon/'materials'/key
        if not hit and old.with_suffix('.vtf').exists():
            # Verify identical dimensions but only skip known matching pixels.
            hit=False
        materials.save({key:im},addon,refresh=lambda n:not hit)
        index[key]=row
    META.write_text(json.dumps(index,separators=(',',':')),'utf8')
    if report:print('shared artwork',len(subset),'new',fresh,'VTF and WEBP',flush=True)
    return index

def generate(s,extra=(),*,addon=ADDON):
    begin=time.monotonic()
    tex=materials.make(s.styles,survey=True)
    keys=needed(s)
    for sub in extra:keys.update(needed(sub))
    assert not keys.difference(tex),sorted(keys.difference(tex))
    print('painted',len(tex),'time',round(time.monotonic()-begin,1),flush=True)
    paint(tex,keys,addon)
    print('total',round(time.monotonic()-begin,1),flush=True)
    return dimensions()

if __name__=='__main__':
    from .outdoors import atlas
    generate(atlas())

def posters(addon=ADDON,previews=None):
    """VGUI stretches to the viewport. Keep all the lettering in the 4:3
    safe area. Renders of the individual locations go on the chapter tiles."""
    from PIL import ImageOps
    cover=Image.open(KEY_ART).convert('RGB')
    # In the view from the north the wordmark starts at 9.2%
    # of the frame. Keep a margin to its left and the tower to its right,
    # including on a square Steam add-on thumbnail.
    normal=ImageOps.fit(cover,(1368,1026),Image.Resampling.LANCZOS,centering=(.16,.5))
    icon=ImageOps.fit(cover,(512,512),Image.Resampling.LANCZOS,centering=(.124,.5))
    def vtf(im,size):return im.resize(size,Image.Resampling.LANCZOS)
    from . import chapters, last_bus
    images={'vgui/xd_signal_outro':last_bus.credits(),
            'vgui/xd_signal_wide':vtf(cover,(2048,1024)),
            'vgui/xd_signal':vtf(normal,(1024,1024)),
            'vgui/maps/xd_signal':vtf(normal,(512,512))}
    for i in chapters.IDS:
        tile=Image.open(previews/f'{i:02}.jpg').convert('RGB') if previews is not None else normal
        images[f'vgui/maps/xd_select{i}']=vtf(tile,(512,512))
    materials.save(images,addon)
    icon.save(addon/'addonimage.jpg',quality=96,subsampling=0)


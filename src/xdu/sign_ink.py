"""On-world hand-painted lettering. Route sheets and HUD keep their UI fonts."""
from functools import lru_cache
from pathlib import Path
from PIL import ImageFont

ROOT=Path(__file__).resolve().parents[1]/'fonts'

@lru_cache(maxsize=320)
def _brush(size,quick):
    face='LongCang' if quick else 'MaShanZheng'
    return ImageFont.truetype(str(ROOT/face/(face+'-Regular.ttf')),size)

def han(value):
    return isinstance(value,str) and any('\u3400'<=c<='\u9fff' for c in value)

@lru_cache(maxsize=8192)
def covered(c,quick):
    f=_brush(36,quick)
    return bytes(f.getmask(c))!=bytes(f.getmask('\uffff'))

def choose(text,size,fallback,quick=False):
    if not han(text):return fallback
    for style in (quick,not quick):
        if all(covered(c,style) for c in text if not c.isspace()):
            return _brush(max(9,int(size)),style)
    return fallback

"""Original window joinery shared by the Source build and the walk-through.

Use one patinated material atlas for each batch. A part is a solid extrusion
with a face finish and a darker return. Local front is -Y. The last number
is the outward throw at the bottom of a top-hinged light.
"""
from functools import lru_cache
from pathlib import Path
import hashlib,json,zipfile
from source import face

COLOURS=(
    (45,51,50),   # weatherstrip
    (88,91,85),   # aged green-grey aluminium
    (145,144,132),# pressed drip
    (106,96,82),  # splayed stone reveal
    (75,68,59),   # recessed masonry
    (127,92,73),  # old red facing brick
    (180,170,150),# pale precast
    (105,120,121),# blue grey mullions
    (143,111,79), # anodised bronze
    (52,69,73),   # cloudy reflection
    (38,45,49),   # iron
    (72,77,78),   # iron returns
    (117,111,96), # worn painted cement
    (98,86,74),   # panel gaps
    (49,58,60),   # gasket shadow
    (151,149,132) # zinc on the light side
)
DIR='models/xdu/glazing/'
BUNDLE=Path(__file__).with_name('window_frames.zip')


def spec(kind,w,h,base,variant):
    # Leave a small masonry joint between neighbouring lights even on
    # narrow curtain walls. All dimensions come from the unsliced skin.
    width=int((w+1)//4)*4
    height=int((h+1)//4)*4
    if not (12 if kind=='wash' else 16)<=width<=344 or not 36<=height<=224:return
    deep=int(base>=147 and kind in ('dorm','balcony','highrise','bay','bronze','lab','pair','curtain','band'))
    opened=int(variant%7==0 and width>=64 and height>=68 and kind in ('flat','lab','pair','dorm','bay','class','highrise'))
    # Blank glass, a top-hung light, partly lowered blinds, or textiles
    # left outside. Keep the chamber behind the main panes unobstructed.
    dress=0
    if not opened and width>=68 and height>=72:
        if deep and kind in ('dorm','highrise','balcony') and variant%5==1:
            dress=2+(variant//5)%2
        elif variant%6==2 and kind in ('lab','pair','flat','class','bay','band','bronze'):
            dress=1
    return kind,width,height,deep,opened,dress


def runshape(cells,props):
    """Centre the row so the entire assembly fades as one object."""
    head=props[cells[0]]
    if len(cells)==1:return head['origin'],head['frame']
    x,y,z=head['origin']
    middle=(z+props[cells[-1]]['origin'][2])/2
    # -0.0 compares equal to 0.0 in the set of shared recipes, but
    # produces a different JSON model name. Canonicalise before hashing.
    body=tuple((round(props[k]['origin'][2]-middle,4) or 0.0,props[k]['frame']) for k in cells)
    return (x,y,middle),('stack',body)


@lru_cache(maxsize=1)
def available():
    """Names in the checked-in kit, including preassembled window stacks."""
    with zipfile.ZipFile(BUNDLE) as pack:
        return frozenset(json.loads(pack.read('frames.json')))


def batches(s):
    """Share a single static submission across adjacent storeys.

    Never fill an absent floor, cross a corner, change the wall plane, or
    round the window width to make a module fit. Prefer repeating layouts.
    """
    from collections import Counter,defaultdict
    props=getattr(s,'bay_props',())
    cols=defaultdict(list)
    for i,p in enumerate(props):
        cols[p['wall'],p['side'],tuple(p['origin'][:2])].append(i)
    options=defaultdict(list)
    freq=Counter()
    for col in cols.values():
        col.sort(key=lambda i:props[i]['origin'][2])
        for j,i in enumerate(col):
            for stop in range(j+1,min(len(col),j+4)+1):
                cells=tuple(col[j:stop])
                if len(cells)>1 and props[cells[-1]]['origin'][2]-props[cells[-2]]['origin'][2]>230:break
                centre,shape=runshape(cells,props)
                options[i].append((cells,centre,shape))
                freq[shape]+=1
    for col in cols.values():
        j=0
        while j<len(col):
            i=col[j]
            for cells,centre,shape in reversed(options[i]):
                if len(cells)==1:break
                # New sightlines expose combinations absent from the kit.
                # Draw the same windows separately when a stack is unavailable.
                if freq[shape]>=4 and (s.chapter not in (8,11) or key(shape) in available()):break
            yield dict(props[i],origin=centre,frame=shape,model=DIR+key(shape)+'.mdl',cells=cells)
            j+=len(cells)


FADE=(1130,1730)
FLAGS=0x01|0x02|0x10  # distance fade, explicit sample, no shadow projection


def key(s):
    if s[0]=='mount':
        return 'h_'+hashlib.sha256(json.dumps(s).encode('ascii')).hexdigest()[:20]
    if s[0]=='stack':
        return 'r_'+hashlib.sha256(json.dumps(s).encode('ascii')).hexdigest()[:20]
    return 'w_'+'_'.join(map(str,s))


@lru_cache(maxsize=2048)
def parts(s):
    if s[0]=='stack':
        return tuple((x,y,z+dz,X,Y,Z+dz,c,e,t) for dz,frame in s[1]
                     for x,y,z,X,Y,Z,c,e,t in parts(frame))
    kind,w,h,high,lift,dress=s
    out=[]
    def put(l,r,z,t,inner,outer,paint,edge=0,slope=0):
        assert r>l and t>z and outer>inner,(s,(l,r,z,t,inner,outer))
        # Sink the ends slightly into the backing. Omit their buried faces.
        out.append(tuple(round(n,3) for n in (l,-outer,z,r,-inner,t,paint,edge,slope)))
    balcony=kind in ('dorm','highrise','balcony')
    ribbon=kind in ('band','curtain','atrium','bronze','lobby')
    thin=kind in ('wash','stair')
    cap=9 if not high else 17
    rail=cap+3 if not high else 24
    bottom,top=-h/2,h/2
    left,right=-w/2,w/2
    # Folded edge of a thin metal curtain wall, or four heavy masonry
    # returns. Side profile, lintel and lower drip have different depths.
    rim=1.6 if ribbon or thin else 3.4 if balcony or kind=='lab' else 2.6
    tint=8 if kind=='bronze' else 7 if ribbon else 5 if kind=='dorm' else 12 if kind=='flat' else 6
    reveal=11 if ribbon else 4 if balcony or kind=='flat' else 13
    a,A=left+rim,right-rim
    b,B=bottom+rim,top-rim
    put(left,right,B,top,-.65,cap,tint,reveal)
    put(left,right,bottom,b,-.65,cap+(1 if ribbon else 2),2 if tint!=8 else 8,11 if ribbon else 3)
    put(left,a,b,B,-.65,cap+(.8 if tint==8 else -.6),tint,reveal)
    put(A,right,b,B,-.65,cap-.6,tint,reveal)
    if not ribbon and not thin:
        put(left+.3,right-.3,bottom-1.25,bottom,cap-1,cap+1.45,1,11)
    # The transom is behind the surround. Each upright ends at the crosspiece.
    fraction=.54 if kind=='stair' else .34 if kind=='atrium' else .80 if kind=='bronze' else .71
    y=b+(B-b)*fraction
    fg=1 if balcony else (8 if kind=='bronze' else 7 if ribbon else 2)
    sections={'pair':2,'dorm':4,'highrise':4,'lab':4,'wash':1,'stair':2,
              'atrium':4,'lobby':4,'bronze':2,'band':6,'bay':3,'balcony':3,'class':3}.get(kind,3 if w>=74 else 2)
    count=max(1,min(sections,w//15))
    if kind=='curtain':count=max(1,min(6,round(w/42)))
    v=(A-a)/count
    if kind=='lobby':
        for i in range(1,count):
            x=a+i*v
            put(x-1,x+1,b,B,-.4,4,fg)
        for i in range(1,4):
            y=b+(B-b)*i/4
            put(a,A,y-.8,y+.8,4,5.55,1,11)
        return tuple(out)
    put(a,A,y-1.1,y+1.1,-.4,4.6,1,0)
    for i in range(1,count):
        c=a+i*v
        put(c-.97,c+.97,b,y-1.1,-.4,4,fg)
        put(c-.97,c+.97,y+1.1,B,-.4,4,fg)
    if balcony:
        # Outside guardrail at the front edge, anchored at both ends. The
        # washing pole is one step further back, with a clear gap to glass.
        guard=b+min(33,(B-b)*.28)
        put(left+.6,right-.6,bottom,bottom+2.1,cap+2,rail,2,1)
        put(left+.8,right-.8,guard,guard+2.3,cap-.55,rail,1,10)
        n=max(3,min(10,round((A-a)/15)))
        for i in range(n+1):
            x=a+(A-a)*i/n
            put(x-.75,x+.75,bottom+2.1,guard,rail-1.85,rail-.10,11,10)
        if high:put(a,A,B-16,B-14.6,cap-4,cap-2.1,2,11)
    if dress==1:
        # A blind on a track, tilted blades stop halfway down one light.
        # Vary the stopped height, with a weight under the last blade.
        j=(w//4+h//4)%count
        x=a+j*v+1.14
        X=x+v-2.28
        head=y-1.5
        stop=head-4.4*min(10,4+(w//4)%6)
        for k in range(round((head-stop)/4.4)):
            t=head-4.4*k
            put(x,X,t-3.15,t,.22,1.15,12 if k%4 else 3,4,2.04)
        put(x,X,stop-.9,stop+.6,.1,3.01,1,0)
    if dress in (2,3):
        # Folded over the drying pole, with one end hanging lower. Do not
        # span adjoining openings or extend the cloth into a playable lane.
        z=B-14.1
        x=a+6 if dress==2 else A-30
        length=min(41,h*.37)
        dye,shade=(5,4) if dress==2 else (7,11)
        for j in range(5):
            start=x+j*4.6
            drop=length+(2,-.5,.4,1.,-1.3)[j]
            depth=cap-1.9+(0,.45,.2,.6,.1)[j]
            put(start,start+4.6,z-drop,z,depth-1.1,depth,dye if j%2==0 else shade,shade,(-.35,.38,.05,.42,-.3)[j])
        for u in (x+1,x+20):
            put(u,u+1.3,z-3.7,z+1.25,cap-4.6,cap-.2,12,4)
    if lift:
        # Project an actual pivoted fanlight into the reveal. The sash and
        # glass share the inclined plane. The gap behind it is open.
        x=a+v*(count-1)+1.28
        X=A-.65
        low=y+1.65
        roof=B-.6
        angle=(13 if high else 6)/(roof-low)
        def tilted(u,U,z,t,mat,thick):
            d=4.7+angle*(roof-t)
            put(u,U,z,t,d,d+thick,mat,11,angle*(t-z))
        tilted(x,X,low,low+1.55,2,1.4)
        tilted(x,X,roof-1.55,roof,1,1.4)
        tilted(x,x+1.55,low+1.55,roof-1.55,2,1.4)
        tilted(X-1.55,X,low+1.55,roof-1.55,1,1.4)
        tilted(x+1.55,X-1.55,low+1.55,roof-1.55,9,.68)
    return tuple(out)


def quads(s):
    if s[0]=='mount':
        from .ironwork import quads as hardware
        yield from hardware(s)
        return
    for part in parts(s):
        *b,paint,edge,slant=part
        for i in range(6):
            if i==3 and b[4]>0:continue
            pts=face(b,i)
            if slant:
                pts=[(x,y-slant*(b[5]-z)/(b[5]-b[2]),z) for x,y,z in pts]
            yield pts,paint if i==2 else edge


@lru_cache(maxsize=2048)
def bounds(s):
    if s[0]=='mount':
        from .ironwork import bounds as hardware
        return hardware(s)
    entries=parts(s)
    return (min(p[0] for p in entries),min(p[1]-p[8] for p in entries),min(p[2] for p in entries),
            max(p[3] for p in entries),max(p[4] for p in entries),max(p[5] for p in entries))


def texture():
    import numpy as np
    from PIL import Image
    # Brush marks and run-off at the lip. The UVs use a padded half texel
    # gutter in every tile and the thin edge always receives the darker tint.
    r=np.random.default_rng(681308)
    data=np.empty((512,512,3),np.uint8)
    for i,c in enumerate(COLOURS):
        u,v=(i%4)*128,(i//4)*128
        p=r.normal(0,3.7,(128,128))+r.normal(0,1.6,(128,1))
        p+=r.normal(0,2.1,(1,128))*np.linspace(1,.15,128)[:,None]
        # The lip catches the sky. Keep a rolled highlight offset from
        # the rain channel, narrow enough that it is only seen up close.
        p[8:11,:]+=16
        p[11:13,:]-=10
        p[111:117,:]-=9
        p[117:120,:]+=11
        Y,X=np.mgrid[:128,:128]
        if i==9:
            p+=14*np.cos(X*.029+Y*.017)+8*np.cos(X*.009+Y*.077)
        # Dark sealant in the corners and chalking along exposed edges.
        p-=14*(np.exp(-np.abs(Y-10)*.057)+np.exp(-np.abs(118-X)*.061))
        p+=np.where((X>12)&(X<17)&(Y<114),4,0)
        p+=(r.random(p.shape)<.016)*r.normal(-12,5,p.shape)
        data[v:v+128,u:u+128]=np.clip(np.array(c)+p[:,:,None],0,255)
    return Image.fromarray(data)


def digest(s):
    return hashlib.sha256(b'source-cw-2/' + json.dumps(list(quads(s)),separators=(',',':')).encode('ascii')).hexdigest()


def assets(root,shapes):
    import reflections
    dest=root/DIR
    dest.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(BUNDLE) as pack:
        records=json.loads(pack.read('frames.json'))
        for s in sorted(shapes):
            name=key(s)
            if records.get(name)!=digest(s):
                raise RuntimeError(f'Rebuild window frame {name} with tools/build_window_models.py')
            for ext in ('.mdl','.vvd','.dx90.vtx'):
                f=dest/(name+ext)
                f.write_bytes(pack.read(f.name))
                yield f
    path=root/'materials'/DIR/'joinery.vmt'
    path.parent.mkdir(parents=True,exist_ok=True)
    # In deep shade the narrow metal returns otherwise read as solid
    # black silhouettes. A low, different bounce per finish preserves
    # a readable lip against the glass. Use a separate reflection mask
    # so the plaster and brick remain matte even by a doorway lamp.
    from srctools.vtf import VTF, VTFFlags, ImageFormats
    import numpy as np
    image=np.asarray(texture().convert('RGBA')).copy()
    mask=np.full_like(image,255)
    bounce=(17,63,70,33,26,52,51,61,54,45,33,40,43,36,24,66)
    for i,reflect in enumerate((0,26,39,0,0,0,0,29,45,186,6,12,0,0,5,34)):
        u,v=i%4*128,i//4*128
        image[v:v+128,u:u+128,3]=bounce[i]
        mask[v:v+128,u:u+128,:3]=reflect
    path.write_text("""VertexLitGeneric
{
 "$basetexture" "models/xdu/glazing/joinery"
 "$envmap" "models/xdu/glazing/street"
 "$envmapmask" "models/xdu/glazing/reflect"
 "$envmaptint" "[0.26 0.31 0.33]"
 "$halflambert" "1"
 "$selfillum" "1"
 "$selfillumtint" "[0.365 0.386 0.407]"
 "$nodecal" "1"
}
""","ascii")
    gloss=path.with_name('reflect.vtf')
    reflection=VTF(512,512,version=(7,2),fmt=ImageFormats.DXT1,flags=VTFFlags.TRILINEAR)
    reflection.get().copy_from(mask.tobytes())
    with gloss.open('wb') as fp:reflection.save(fp)
    yield gloss
    tex=VTF(512,512,version=(7,2),fmt=ImageFormats.DXT5,flags=VTFFlags.EIGHTBITALPHA|VTFFlags.TRILINEAR)
    tex.get().copy_from(image.tobytes())
    with path.with_suffix('.vtf').open('wb') as fp:tex.save(fp)
    for ext,blob in zip(('.vtf','.hdr.vtf'),reflections._probe(6,size=64,sampling=2)):
        light=path.with_name('street'+ext)
        light.write_bytes(blob)
        yield light
    yield path
    yield path.with_suffix('.vtf')
    if any(k[0]=='mount' for k in shapes):
        from . import ironwork
        yield from ironwork.assets(root)

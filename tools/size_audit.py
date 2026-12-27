"""Print comparison of game massing with the project OSM extract.

Runs offline. Does not compile or save scene files. All sizes use the campus
grid. Centre offsets also show the result of the local road registration.
OSM basis © OpenStreetMap contributors, ODbL 1.0. See docs/占地比例复查.md.
"""
import ast
import json
import math
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
sys.dont_write_bytecode=True
import campus
import haitang
import links
import precinct


REFERENCE={
    'a':158043081,'b':158043076,'c':159349032,'d':159349111,'e':158043082,
    'f':159349091,'g':158043092,'admin':158043098,'lib':158043094,'act':158043090,
    'xy1':290847631,'xy2':291295729,'zc':159349005,'dc':159349049,
    'hc':291096994,'zcant':159349045,'dxc':159348964,'zy':290855032,
    'dx':290900535,'ht':1434536795,'海棠19号楼':1434536796,'海棠20号楼':1434536797,
    '海棠21号楼':1434536793,'海棠22号楼':1434536794,
    '竹园1号楼':290855033,'竹园3号楼':290855031,'竹园4号楼':290855030,
    '海棠5号楼':290855029,'海棠6号楼':290855028,'海棠7号楼':290855027,
    '海棠8号楼':290855026,'海棠10号楼':291096993,
    '丁香11号楼':290883463,'丁香12号楼':290900532,'丁香13号楼':290900534,
    '丁香15号楼':290900537,'hospital':1434552869,'hospital_old':159349008,
    'sport':1434552854,'hall':1434525996,
}


def read_axes():
    """Reuse only the axis knots. Additional lane-specific rerouting is excluded."""
    tree=ast.parse((ROOT/'src/precinct.py').read_text(encoding='utf8'))
    fn=next(n for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name=='register')
    return [tuple(ast.literal_eval(q) for q in n.value.args[1:3])
            for n in fn.body if isinstance(n,ast.Assign)]


def mapped(v,axis):
    a,b=axis
    for i in range(1,len(a)):
        if v<=a[i]:
            return b[i-1]+(v-a[i-1])*(b[i]-b[i-1])/(a[i]-a[i-1])
    return b[-1]


def area(poly):
    return abs(sum(x*t-y*r for (x,y),(r,t) in zip(poly,poly[1:]+poly[:1])))/2


def union(rects):
    """Exact union of axis-aligned masses. No double counting at wing joints."""
    xs=sorted({v for l,_,r,_ in rects for v in (l,r)})
    result=0
    for l,r in zip(xs,xs[1:]):
        top=-math.inf
        for b,t in sorted((b,t) for L,b,R,t in rects if L<r and R>l):
            result+=max(0,t-max(b,top))*(r-l)
            top=max(top,t)
    return result


def masses(s):
    main={k:(x,y,w,d) for k,x,y,w,d in s.buildings}
    def rect(x,y,w,d):
        return (x-w/2,y-d/2,x+w/2,y+d/2)
    data={k:[rect(*p)] for k,p in main.items()}
    def relative(k,p):
        x,y,_,_=main[k]
        return [(x+l,y+b,x+r,y+t) for l,b,r,t in p]
    data['ht']+=relative('ht',haitang.parts)
    data['b'].append((links.X-936,links.Y-218,links.X+936,links.Y))
    data['xy1']=relative('xy1',[(-980,-645,980,94),(-980,94,-423,645)])
    data['hall']+=relative('hall',[(-1836,-360,-1542,840),(-1056,828,1056,1140),
                                   (965,630,1365,1140)])
    x,y,_,_=main['sport']
    data['sport']=[rect(x,y,2820,2820)]  # Outer roof rim in curves.py
    data['hospital_old']=data['hospital']
    wings={row[0] for row in precinct.WINGS}
    for title,x,y,w,d,*extra in s.survey_blocks:
        if title in wings:
            k={'图':'lib','办':'admin'}.get(title[0],title[0].lower())
        elif title.startswith('信远Ⅱ区'):k='xy2'
        elif title=='工程训练中心实训厅':k='xy1'
        elif title in REFERENCE:k=title
        else:continue
        L,B,R,T=rect(x,y,w,d)
        pieces=[(l,b,r,t) for l,b,r,t,_ in s.wing_shapes
                if L-1<=l<r<=R+1 and B-1<=b<t<=T+1]
        data.setdefault(k,[]).extend(pieces or [(L,B,R,T)])
    return data


def rows():
    axes=read_axes()
    data=masses(campus.make(3))
    osm={r['id']:r for r in json.loads((ROOT/'src/survey.json').read_text('utf8'))['objects']}
    for k,num in REFERENCE.items():
        blocks=data[k]
        left=min(q[0] for q in blocks)
        bottom=min(q[1] for q in blocks)
        right=max(q[2] for q in blocks)
        top=max(q[3] for q in blocks)
        x,y=500+(right+left)/48,475+(top+bottom)/48
        w,d=(right-left)/24,(top-bottom)/24
        footprint=math.pi*(1410/24)**2 if k=='sport' else union(blocks)/576
        raw=osm[num]['poly']
        a,b=zip(*raw)
        u,v=(max(a)+min(a))/2,(max(b)+min(b))/2
        width,depth=max(a)-min(a),max(b)-min(b)
        yield (k,num,x,y,w,d,footprint,width,depth,area(raw),footprint/area(raw),
               x-u,y-v,x-mapped(u,axes[0]),y-mapped(v,axes[1]))


if __name__=='__main__':
    print('key way gameX gameY width depth planArea osmW osmD osmArea ratio dx dy laneDx laneDy')
    for k,num,*values in rows():
        print(k,num,*[f'{v:.2f}' for v in values])

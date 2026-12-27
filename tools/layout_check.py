"""Audit game coordinates, not geographic accuracy. Regenerate the offline index."""
import csv,json,math,sys
from itertools import combinations
from pathlib import Path
from survey_view import data,ROOT
def test():
    s=data()
    sites=s['sites']
    rects=[(i,m['name'],*r) for i,m in enumerate(sites)
           if m['kind'] not in ('gate','plaza','landmark') for r in m['parts']]
    errors=[]
    for (i,A,x,y,w,d),(j,B,u,v,a,b) in combinations(rects,2):
        if i==j:continue
        dx=min(x+w/2,u+a/2)-max(x-w/2,u-a/2)
        dy=min(y+d/2,v+b/2)-max(y-d/2,v-b/2)
        if min(dx,dy)>.05:errors.append(('占地',A,B,round(dx,2),round(dy,2)))
    for poly,width,name in s['roads']:
        for i,title,x,y,w,h in rects:
            if not name and sites[i]['kind']=='court':continue
            pad=width/2 if name else 0
            w,h=w/2+pad-.02,h/2+pad-.02
            for (a,b),(c,d) in zip(poly,poly[1:]):
                lo,hi=0,1
                for t,v,L,R in ((a,c-a,x-w,x+w),(b,d-b,y-h,y+h)):
                    if abs(v)<1e-6:
                        if not L<t<R:hi=-1
                    else:
                        start,end=sorted(((L-t)/v,(R-t)/v))
                        lo=max(lo,start)
                        hi=min(hi,end)
                if hi>lo:
                    errors.append(('道路',name or '支路',title,round(a+(c-a)*lo,2),round(b+(d-b)*lo,2)))
                    break
    kinds={'gate':'校门','court':'运动场地','sports':'体育配套','main':'可进主体','service':'服务设施','research':'科研','academic':'教学配楼','special':'可穿行组团','plaza':'广场','dorm':'住宅和公寓','landmark':'校园景观'}
    with (ROOT/'dist/校区索引.csv').open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f)
        w.writerow(['关卡名称','别名','类别','格心X向东','格心Y向北','宽','深','说明'])
        for m in sites:w.writerow([m['name'],m['alias'],kinds[m['kind']],*m['rect'],m['note']])
    report={'sites':len(sites),'road_lines':len(s['roads']),'osm':len(s['osm']),'errors':errors}
    (ROOT/'dist/layout.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    print(len(sites),'sites,',len(s['roads']),'paths,',len(errors),'conflicts')
    for err in errors[:40]:print(*err)
    return not errors
if __name__=='__main__':
    sys.exit(0 if test() else 1)

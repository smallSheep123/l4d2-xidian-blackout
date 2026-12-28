"""Street-to-lift access in Haitang 18. The 707 floor plan is untouched."""
from dataclasses import replace

# First-floor reconstructions. Coords relative to chapter 14's building datum.
# Lower the opening to the existing finished floor. Leave the beam and
# upper stories one continuous span, with a distinct return on the jambs.
PORTALS=((4304,-1012.5,'x',148,15),(2470,-1410,'y',148,16))

def install(s):
    if 'ht' not in s.cores or getattr(s,'chapter',14)!=14:return
    from . import elevations
    cx,cy=s.cores['ht'][:2]
    dx,dy=cx-4136,cy+1840
    split=[]
    for o in s.boxes:
        if o.group!='ht' or o.owner or o.b[2]!=0 or o.b[5]<124:
            # The visible north-east window returns predate this street
            # opening. Take the sill and mullions out with the glass.
            if (o.group=='ht' and not o.owner and o.b[2]>=42 and o.b[5]<=144
                    and o.b[0]<4330+dx and o.b[3]>4230+dx
                    and o.b[4]==-1022+dy and o.mats[0] in
                    ('xdu/wc_sill','xdu/wc_return','xdu/wc_metal')):
                continue
            split.append(o)
            continue
        for p,q,axis,width,depth in PORTALS:
            i=int(axis=='y')
            j=1-i
            c=(p+dx,q+dy)
            a,b=c[i]-width/2,c[i]+width/2
            if o.b[i]>=a or o.b[i+3]<=b:continue
            face=c[j]-depth/2
            shell=o.b[j]==face and o.b[j+3]==face+depth
            veneer=o.b[j]==face-2 and o.b[j+3] in (face-1,face) and any(m=='xdu/lv_grad3' or '/er_haitang-grad' in m for m in o.mats)
            if not (shell or veneer):continue
            # Keep a complete pair of window rows on the veneer, with
            # a 32-HU band of exposed masonry over the head of the door.
            cut=156 if veneer else 124
            pieces=[(o.b[i],a,0,cut),(b,o.b[i+3],0,cut),(o.b[i],o.b[i+3],cut,o.b[5])]
            if shell:pieces.append((a,b,0,6))
            for l,r,z,h in pieces:
                bounds=list(o.b)
                bounds[i],bounds[i+3],bounds[2],bounds[5]=int(l),int(r),z,h
                mats=o.mats.copy()
                if veneer:
                    for k,m in enumerate(mats[:4]):
                        if m=='xdu/lv_grad3' or '/er_haitang-grad' in m:
                            if r-l<66:mats[k]='xdu/lv_clay'
                            elif hasattr(s,'elevations'):
                                key=elevations._wall('ht','lv_grad3',r-l,h-z,0,k)
                                mats[k]='xdu/'+key
                                elevations._requests.add(key)
                if r-l==width and h==6:mats[5]='xdu/lv_terrazzo'
                split.append(replace(o,b=tuple(bounds),mats=mats))
            break
        else:split.append(o)
    s.boxes=split

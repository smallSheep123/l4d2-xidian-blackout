"""Adapt surveyed ground-floor bays into occupied transition rooms.

Dimensions for the recesses are relative to the architectural grid, in
world (not door) axes. The same cut is made before either chapter computes
its public space, NAV, frontage openings or props. A recess is part of an
existing span, never another free-standing checkpoint with its own roof.
"""
from copy import copy
from .porches import _cut
from source import HIDE

# Host, finish of the cut piers, finish of the exposed beam.
BAYS={
 1:('sport','so_pier','so_stack'),
 6:('lv_21','lv_clay','lv_limestone'),
 7:('b','stone','wr_oak'),
 8:('e','brick','wc_sill'),
 9:('g','stone','wc_sill'),
 12:('eng_train','lv_limestone','iron'),
 13:('lv_20','lv_clay','lv_limestone')
}

def _split(o,slot,mat):
    """Keep UVs attached to the donor surface, including its reveals."""
    parts=tuple(_cut(o.b,slot))
    if parts==(o.b,):
        yield o
        return
    if o.owner or hasattr(o,'quad'):
        raise ValueError(('non-axial checkpoint cut',o.group,o.b,slot))
    for b in parts:
        q=copy(o)
        q.b=b
        if o.mode=='fit':q.fitted_bounds=getattr(o,'fitted_bounds',o.b)
        if o.structural:
            q.mats=list(o.mats)
            if b[2]>17:q.pave=False
            for j,k in enumerate((0,2,4,1,3,5)):
                if b[j]!=o.b[j]:
                    q.mats[k]='xdu/'+('ceiling' if k==4 else mat)
        yield q

def install(s,r):
    i=r['index']
    host,mat,trim=BAYS[i]
    X,Y=r['center']
    H=r['clearance']+18
    l,b,t,u=r['bounds']
    def cell(x,y,w,d):return X+x,Y+y,0,X+w,Y+d,H
    # Carve to the underside, retaining the real load-bearing slab. Cut
    # beyond the facade only for its old sash, downpipe or sign.
    slot=(l,b,0,t,u,H)
    slabs=[slot]
    if i==1:
        # Two landings below the east spectator platform of the gym.
        slabs=[cell(-176,-480,176,480)]
    if i==6:
        # The door opens east into a service arcade, open on the south.
        slabs.append(cell(205,-196,432,196))
    if i==7:
        # Continue the public corridor behind the seminar room. The
        # existing clear width of 86 grows to 188 for passing a team.
        slabs.append(cell(-239,273,335,375))
    if i==9:
        # Slip from the north pavement into G's sheltered entry. Leave
        # through the original passage under the cross-wing to the east.
        slabs.append(cell(-448,-170,-206,170))
    expanded=[(a-22,c-22,z,A+22,C+22,h) for a,c,z,A,C,h in slabs]
    new=[]
    hits=0
    for o in s.boxes:
        if o.group!=host or o.b[2]>=H or o.b[5]<=0:
            new.append(o)
            continue
        pieces=[o]
        for cut in (slabs if o.structural else expanded):
            pieces=[q for p in pieces for q in _split(p,cut,mat)]
        if o.structural and (not pieces or pieces[0] is not o):hits+=1
        new.extend(pieces)
    if not hits:raise ValueError(('checkpoint missing its host',s.chapter,i,host,slot))
    s.boxes[:]=new
    r.update(host=host,arcade=slabs[0],recesses=slabs[1:])
    s.group='xd_porch_'+str(i)
    s.tier=0
    def piece(a,c,z,A,C,h,m,solid=False,side=None,fit=False):
        q=s.box(X+a,Y+c,z,X+A,Y+C,h,m,structural=solid,
                sides=side or {},mode='fit' if fit else 'tile')
        if not solid:q.visual_only=q.full=True
        return q
    def lamp(a,c,A,C,h,tint):
        piece(a-2,c-2,h-5,A+2,C+2,h,'iron')
        piece(a,c,h-8,A,C,h-5,'tube')
        s.pools.append((X+(a+A)//2,Y+(c+C)//2,h-23,tint,216))
    def landing(a,c,A,C,m='rd_granite'):
        # The threshold slabs have a 6-unit top. Keep the approach below
        # that so neither a double floor nor a light seam shows at a door.
        piece(a,c,0,A,C,5,'stone',True,{5:m}).pave=True
    def sill(a,c,A,C,h):
        piece(a,c,h-8,A,C,h,trim)
    if i==1:
        for side in (-1,1):
            p,q=sorted((side*226,side*480))
            landing(-176,p,176,q)
            c=side*417
            piece(139,c-15,5,169,c+15,H,mat,True)
            piece(135,c-18,5,173,c+18,28,'stone')
            piece(-176,p,5,-167,q,27,'stone')
            lamp(-96,side*328-5,53,side*328+5,H,(73,82,85))
            # Side-facing louvers in the return under the stands.
            c=side*359
            piece(-176,c-68,55,-173,c+68,129,'iron',side={1:'ed_louvre'},fit=True)
            piece(-176,c-71,50,-163,c+71,55,'wc_sill')
        piece(176,-480,143,185,480,161,mat)
        for c in (-232,209):piece(176,c,5,186,c+22,143,'so_stack')
        piece(176,-208,5,178,208,25,'stone')
    elif i==6:
        landing(205,-196,432,196,'lv_terrazzo')
        piece(405,-195,5,432,-166,H,mat,True)
        piece(432-32,-198,5,433,-164,27,'stone')
        piece(206,188,5,432,196,34,'stone')
        piece(222,190,54,407,196,134,'iron',side={2:'ed_louvre'},fit=True)
        for a in (226,310,400):piece(a,185,51,a+4,190,137,'wc_metal')
        lamp(301,-109,310,30,H,(62,81,90))
        piece(-207,-208,144,435,-196,H,mat)
        sill(-210,-215,438,-206,156)
        for a in (-204,193):piece(a,-202,6,a+10,-196,144,'lv_limestone')
    elif i==7:
        landing(-239,187,335,375,'in_lecture')
        piece(-239,370,5,335,375,28,'stone')
        lamp(-100,289,52,299,H,(72,76,64))
        # The B corridor wraps round the occupied classroom. Continue its
        # enamel dado, rail and framed coursework into the return. Keep
        # the corner outside the entry clear for the swinging door.
        piece(-237,187,24,237,190,50,'ws_seagreen')
        piece(-238,187,50,238,194,53,'wc_sill')
        piece(-236,187,133,234,193,138,'wc_metal')
        for x in (-179,-35,94,203):
            piece(x,193,132,x+4,195,139,'wr_zinc')
        for x in (-98,42,182):
            piece(x-47,187,66,x+47,192,123,'wr_oak',side={3:'hl_board'},fit=True)
            piece(x-49,187,63,x+49,196,66,'wc_sill')
            piece(x-48,187,123,x+48,195,126,'wr_oak')
            for j in range(2):
                l=x-37+41*j
                page='hl_paper'+str(((x+98)//140+j)%3)
                h=73+(j*3 if x!=42 else 4-5*j)
                piece(l,192,h,l+30,193,h+40,'paper',side={3:page},fit=True)
                piece(l+12,193,h+36,l+18,194,h+42,'iron')
        # Recessed equipment panel and press handle, on the corridor side.
        piece(-215,187,59,-166,195,116,'wc_metal',side={3:'hl_fire'},fit=True)
        for a in (-218,-166):piece(a,187,57,a+3,197,118,'svc_oxide')
        for h in (57,116):piece(-215,187,h,-166,197,h+2,'svc_oxide')
        for h in (80,94):piece(-177,195,h,-174,199,h+2,'silver')
        piece(-177,198,82,-174,200,94,'silver')
        for x in (-202,-189):piece(x,187,118,x+3,191,133,'iron')
        piece(-239,-202,144,242,-187,162,mat)
        sill(-244,-206,244,-197,158)
        # Two shallow notice cases flank the exit from the room onto the
        # south walk. The clear middle is the full outward swing.
        for a in (-169,155):
            piece(a-40,-194,48,a+40,-187,109,'wr_oak')
            piece(a-36,-195,52,a+36,-194,105,'sh_privacy',fit=True)
            piece(a-42,-199,43,a+42,-187,48,'wc_sill')
    elif i==8:
        # Original 8 by 12 grid end of E. The small window bays and
        # masonry pilasters continue up into the existing window stacks.
        for side in (-1,1):
            a,c=sorted((side*192,side*200))
            for y in (-144,144):
                piece(a,y-10,6,c,y+10,H,mat)
            v,w=sorted((side*288,side*301))
            piece(-192,v,145,192,w,H,mat)
            for x in (-181,162):
                piece(x,v,6,x+19,w,145,'wc_sill')
            v,w=sorted((side*300,side*307))
            sill(-195,v,195,w,159)
    elif i==9:
        landing(-448,-170,-206,170,'in_lecture')
        piece(-448,-170,5,-206,-166,28,'stone')
        # Frosted service hatch deep in the alcove behind the left turn.
        piece(-408,-170,63,-245,-164,126,'iron',side={3:'sh_privacy'},fit=True)
        piece(-410,-170,57,-243,-152,63,'wc_sill')
        piece(-330,-164,63,-324,-161,126,'wc_metal')
        lamp(-329,-42,-319,88,H,(83,77,60))
        piece(-448,170,141,206,181,H,mat)
        sill(-452,180,211,187,158)
        for a in (-446,-225,189):piece(a,170,5,a+17,179,141,trim)
    elif i==12:
        # Original north bay continues into a raised engineering gallery.
        piece(-216,193,141,216,211,165,mat)
        sill(-221,209,221,217,161)
        for a in (-214,-11,191):piece(a,193,6,a+22,207,141,'stone')
        lamp(-41,211,41,220,154,(87,87,75))
    elif i==13:
        piece(239,-179,144,249,179,H,'lv_limestone')
        piece(-239,179,144,249,189,H,'lv_limestone')
        piece(239,164,0,251,190,144,'lv_clay')
        piece(-239,179,0,-226,188,144,'lv_clay')
        piece(-242,188,149,250,193,156,'stone')
    s.group='shelter'

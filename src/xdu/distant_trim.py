"""Distant trim in the sectors spanning two campus districts.

Keep the complete footprint, collision, silhouette, glazing, signs, and
all walk-in interiors. Do not spend a world vertex per rear mullion or
light tube behind the inaccessible side of the next street. Distance
is from the whole playable polygon, not from the suggested player line.
"""
import shapely as geo
from source import decoration

BACKS={
 1:('sport','hall','e','g','admin_annex'),
 3:('sport','mus','swim','admin_annex','arc_front','future','semi','analysis'),
 13:('lv_4','lv_5','ht')
}
TRIM={'iron','silver','wr_zinc','wc_metal','nic_bronze','lv_pv','lv_vent'}
def install(s):
    n=s.chapter
    if n not in BACKS:return
    keys=BACKS[n]
    margin={1:500,3:480,13:980}[n]
    visible=s.cordon_zone.buffer(margin,quad_segs=4)
    # A riser and its folded metal edging are one assembly. Preserve the
    # whole footprint, including the two returns, even when only a few
    # steps of a distant flight are inside the sector. The zinc end caps
    # and steel front would otherwise be culled as unrelated metal trim.
    treads=[geo.box(o.b[0]-2,o.b[1]-2,o.b[3]+2,o.b[4]+2)
            for o in s.boxes if o.group in keys and 'xdu/arena_riser' in o.mats]
    if treads:visible=visible.union(geo.union_all(treads))
    geo.prepare(visible)
    def keep(o):
        if o.group not in keys or not decoration(o) or o.owner:return True
        if n==3 and o.group in ('future','analysis','admin_annex','semi'):
            if any(m.startswith(('xdu/lift_', 'xdu/so_engineering','xdu/lv_','xdu/so_semi')) for m in o.mats):return True
        x,y,z,r,t,h=o.b
        if min(r-x,t-y,h-z)>=28 or h-z>=230 or max(r-x,t-y)>=762:return True
        if geo.intersects(visible,geo.box(x,y,r,t)):return True
        return any(m.startswith(('xdu/ea_','xdu/er_','xdu/ed_','xdu/scare_',
                                 'xdu/lv_entry','xdu/so_board')) for m in o.mats)
    s.boxes[:]=[o for o in s.boxes if keep(o)]
    faces=[]
    for row in s.surfaces:
        g,t,q,m=row
        if ((g in keys and m in TRIM) or
            (n==1 and g=='barrier_profile' and m in TRIM) or
            (n==3 and g=='invengo_park' and m=='ws_post')):
            x,y,_=zip(*q)
            if not geo.intersects(visible,geo.box(min(x),min(y),max(x),max(y))):continue
        faces.append(row)
    s.surfaces[:]=faces

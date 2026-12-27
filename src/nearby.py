"""Reuse a fixed set of non-solid native props for small, close-up items.

The L4D2 limit is 4096 static models. Vertex-lit MDLs cannot use dprp.
Never move a piece of cover, a tree trunk, a seat or an interactive object.
"""
from collections import defaultdict

SLOTS={
    'books01':21,'books02':24,'coffee_mug':24,'clipboard01':13,
    'computer01_keyboard':32,'computer_mouse':32,'garbage_pile01':15,
    'waterbottle':9,'garbage_glassbottle003a_static':12,'garbage_plasticbottle001a_static':9,'garbage_paper_plate':30,'garbage_fastfoodcontainer01a':32,
    'garbage_sodacan01a':9,'garbage_glassbottle003a':6,'urban_bush01':25,
    'urban_grass_bush01':23,'urban_tree_base_bushes01':21,'shrub_small':18,
    'garbage_newspaper001a':4,'garbage_sodacan01a_crushed':8,
    'garbage_pile03':3,'garbage_pile02':6,'pottedplant_tall01_leaves':9,
    'urban_fern01':54,'tire001':6,'garbage_hubcap01a':6,
}
def prepare(s):
    from source import prop_stream
    layers=defaultdict(list)
    for p in s.props:
        if prop_stream(p)=='near':layers[p['model']].append(p)
    s.small_items=[]
    for idx,model in enumerate(sorted(layers)):
        name='xd_dress_'+str(idx)
        rows=layers[model]
        shrub=rows[0]['kind'] in ('bush','grass','litter')
        far=1630 if shrub else 1050
        count=min(len(rows),SLOTS[model.rsplit('/',1)[-1].split('.')[0]])
        for j in range(count):
            s.ent('prop_dynamic_override',j*3,idx*3,-189,model=model,angles='0 0 0',solid=0,
                  targetname=name,disableshadows=1,disablereceiveshadows=1,
                  fademindist=far-380,fademaxdist=far)
        s.small_items.append((far,rows))

def write(s):
    rows=['dressRadii <- ['+','.join(str(r+150) for r,_ in s.small_items)+']','dressZones <- {']
    zones=defaultdict(list)
    for k,(_,items) in enumerate(s.small_items):
        for p in items:
            x,y,z=p['origin']
            cell=int((x+16384)//1024)+64*int((y+16384)//1024)
            zones[cell].append(f'[{k},Vector({x},{y},{z}),"0 {p["yaw"]} 0"]')
    for cell,items in sorted(zones.items()):
        rows.append(f'[{cell}]=['+','.join(items)+'],')
    rows.append('}')
    from pathlib import Path
    rows.append(Path(__file__).with_name('nearby.nut').read_text(encoding='utf8'))
    return rows

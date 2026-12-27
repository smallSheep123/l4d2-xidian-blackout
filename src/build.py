"""Build the project, then verify the loose inputs and independently read back the VPK."""
from pathlib import Path
from collections import Counter
import sys,json,hashlib,os
from srctools import Keyvalues,VMF
from srctools.vpk import VPK
from srctools.bsp import BSP,GameVersion
from srctools.vtf import VTF
import vpk
import bsp_tool
from bsp_tool.branches.valve import left4dead2
from campus import make,BOUNDS,START
from source import decoration,collisions,MAP,write_vmf
import campaign
import materials,poster,navmesh,quickbsp,guide,preview

ROOT=Path(__file__).resolve().parents[1]
DIST=ROOT/'dist'
ADDON=ROOT/'build'/'addon'
BSP_PATH=ADDON/'maps'/f'{MAP}.bsp'
NAV_PATH=BSP_PATH.with_suffix('.nav')
VMF_PATH=ROOT/'mapsrc'/f'{MAP}.vmf'
PACKAGE=DIST/f'{MAP}.vpk'
ADDONINFO='''"AddonInfo"
{
    "addonSteamAppID"        "550"
    "addontitle"             "西电 · 失联 / Xidian 031"
    "addonversion"           "0.8.2"
    "addonauthor"            "Xidian 031"
    "addonContent_Campaign"  "1"
    "addonContent_Map"       "1"
    "addonDescription"       "四章合作战役。自东门进入西电长安校区，沿路穿过尸群，从西北门撤离。"
}
'''
MISSION='''"mission"
{
    "Name"          "XidianSignal031"
    "Version"       "82"
    "Author"        "Xidian 031"
    "DisplayTitle"  "西电 · 失联"
    "Description"   "从东门突破尸群，穿过体育馆与宿舍区，运油启动发电机，从西北门撤离。四章合作战役。"
    "survivor_set"  "2"
    "meleeweapons"  "fireaxe;crowbar;katana;tonfa"
    "poster"
    {
        "posterImage"             "xd_signal"
        "posterImage_widescreen"  "xd_signal_wide"
        "fullscreen"              "1"
    }
    "modes"
    {
        "coop"
        {
'''+''.join(f'''            "{i+1}"
            {{
                "Map"         "{name}"
                "DisplayName" "{campaign.CHAPTERS[i]}"
                "Image"       "maps/xd_select{i+1}"
            }}
''' for i,name in enumerate(campaign.MAPS))+'''        }
    }
}
'''
def textfile(path,value):
    path.parent.mkdir(exist_ok=True,parents=True)
    path.write_text(value,encoding='utf8',newline='\r\n')

def walk_stairs(s):
    # Simulate the swept footprint of a standing survivor in short horizontal steps.
    for stair,up,base in [(stair,floor['z'],floor.get('from_z',0)) for floor in s.upper for stair in floor['stairs']]+[(a,0,0) for a in s.ramps]:
        x,y,dx,dy,w,n,run,rise=stair
        length=n*run if up else n*run*2+(1344 if rise<0 else 360)
        obstacles=[o.b for o in s.boxes if o.b[1]<max(y,y+dy*length)+86 and o.b[4]>min(y,y+dy*length)-86
                   and o.b[0]<max(x,x+dx*length)+86 and o.b[3]>min(x,x+dx*length)-86]
        for track in (-36,0,36):
            foot=base
            for step in range(-58,length+60,4):
                u=x+step*dx-track*dy
                v=y+step*dy+track*dx
                overlapping=[b for b in obstacles if b[0]-16<u<b[3]+16 and b[1]-16<v<b[4]+16]
                new=max(b[5] for b in overlapping if b[5]<=foot+18)
                assert foot-new<=18,(stair,track,step,foot,new)
                for b in overlapping:
                    assert b[5]<=new or b[2]>=new+72,(stair,track,step,new,b)
                foot=new
            assert abs(foot-up)<=12

def check_scene(s):
    walk_stairs(s)
    counts=Counter(e['classname'] for e in s.entities)
    assert counts['info_survivor_position']==4 and counts['info_director']==1
    assert counts['func_button']==62 and counts['func_elevator']==4 and counts['func_door']==6+int(s.chapter!=3)
    assert counts['info_changelevel']==int(s.chapter>0)+int(s.chapter<3)
    assert counts['trigger_finale']==counts['trigger_multiple']==int(s.chapter==3)
    assert sum(len(stage['goals']) for stage in s.active)==18
    targets={e['targetname'] for e in s.entities if 'targetname' in e}
    for e in s.entities:
        for typ,v in e.get('_io',[]):
            t,cmd,p,delay,times=v.split('\x1b')
            assert t in targets,(typ,t,cmd)
        if 'hint_target' in e:assert e['hint_target'] in targets
    for name,x,y,*elevation in s.waypoints:
        base=elevation[0] if elevation else 0
        for o in s.boxes:
            if 'tools/toolstrigger' in o.mats or getattr(o,'visual_only',False):continue
            l,b,z,r,t,h=o.b
            if h>=base+18 and z<base+80 and l-16<x<r+16 and b-16<y<t+16:
                raise ValueError((name,'obstructed',x,y,o.b))
    return counts

def validate(s):
    name=campaign.MAPS[s.chapter]
    VMF_PATH=ROOT/'mapsrc'/f'{name}.vmf'
    BSP_PATH=ADDON/'maps'/f'{name}.bsp'
    NAV_PATH=BSP_PATH.with_suffix('.nav')
    modelcount=1+sum(bool(o.owner) for o in s.boxes)
    counts=check_scene(s)
    with VMF_PATH.open('rt',encoding='utf8') as f:vm=VMF.parse(Keyvalues.parse(f))
    assert len(vm.brushes)+sum(len(e.solids) for e in vm.entities)==len(s.boxes)
    assert len(vm.by_class['info_survivor_position'])==4
    bsp=BSP(BSP_PATH)
    solid_count=sum(not decoration(o) for o in s.boxes)
    with bsp_tool.load_bsp(str(BSP_PATH),force_branch=left4dead2) as reader:
        assert not reader.loading_errors,reader.loading_errors
        assert len(reader.BRUSHES)==solid_count and len(reader.MODELS)==modelcount
    assert bsp.game_ver==GameVersion.L4D2
    assert len(bsp.brushes)==solid_count
    assert len(bsp.ents.entities)==len(s.entities)
    assert len(bsp.faces)==len(bsp.hdr_faces) and len(bsp.bmodels)==modelcount
    assert len(bsp.nodes)>0 and len(bsp.visleafs)>0 and len(bsp.visibility.potentially_visible)==sum(leaf.cluster_id>=0 for leaf in bsp.visleafs)
    pvs=bsp.visibility.potentially_visible
    def visible(i,j):return bool(pvs[i][j//8]&(1<<(j%8)))
    assert all(visible(i,i) and any(visible(i,j) for j in range(len(pvs)) if j!=i) for i in range(len(pvs)))
    assert all(visible(i,j)==visible(j,i) for i in range(len(pvs)) for j in range(i))
    assert len(bsp.cubemaps)==1
    assert all('stringtable' in m for m in bsp.pakfile.namelist())
    from source import prop_stream
    static_count=sum(prop_stream(p)=='prop_static' for p in s.props)
    detail_count=sum(prop_stream(p)=='near' for p in s.props)
    assert len(bsp.props)==static_count<=4096
    assert detail_count==sum(len(rows) for _,rows in s.small_items)
    assert len(bsp.ents.by_class['prop_dynamic_override'])==counts['prop_dynamic_override']
    assert len(vm.by_class['prop_static'])==static_count
    assert {id(f) for leaf in bsp.visleafs for f in leaf.faces}=={id(f) for f in bsp.faces}
    assert {id(b) for leaf in bsp.visleafs for b in leaf.brushes}=={id(b) for b in bsp.brushes}
    for m in bsp.textures:
        if not m.startswith('tools/'):assert (ADDON/'materials'/f'{m}.vmt').is_file(),m
    nav=navmesh.verify(NAV_PATH,BSP_PATH.stat().st_size)
    assert nav['areas']==nav['connected']
    assert (ADDON/'scripts'/'vscripts'/f'relay_{name}.nut').read_text(encoding='utf8').rstrip()==campaign.script(s).rstrip()
    return dict(map=name,entities=counts,static_props=static_count,nearby_instances=detail_count,model_instances=len(s.props),waypoints=len(s.waypoints),
                bsp_bytes=BSP_PATH.stat().st_size,active_seconds=0,nav=nav)

def package_check(s):
    for path in ADDON.rglob('*.vtf'):
        with path.open('rb') as f:
            v=VTF.read(f)
            assert v.width>0 and v.height>0
            if path.name.startswith(('cubemapdefault','c0_0_64')):
                from srctools.vtf import CubeSide,VTFFlags
                assert v.flags & VTFFlags.ENVMAP and v.width==v.height==32
                for side in CubeSide:v.get(side=side)
            else:v.get().load()
    for path in ADDON.rglob('*.txt'):
        Keyvalues.parse(path.read_text(encoding='utf8'))
    for path in ADDON.rglob('*.vmt'):Keyvalues.parse(path.read_text(encoding='utf8'))
    pack=VPK(str(PACKAGE))
    assert pack.verify_all()
    paths={p.relative_to(ADDON).as_posix() for p in ADDON.rglob('*') if p.is_file()}
    assert {f for f in pack.filenames()}==paths
    for p in paths:
        assert pack[p].read()==(ADDON/p).read_bytes(),p
    return dict(geometry_and_archive='passed',buildings=len(s.buildings),second_floors=sum(f['z'] in (154,206) and bool(f['stairs']) for f in s.upper),balconies=len(s.drying_decks),upper_floors=sum(f['z'] in (154,206) and bool(f['stairs']) or 'from_z' in f for f in s.upper),arena_galleries=sum(f['z']==160 and not f.get('outdoor') for f in s.upper),entries=len(paths),
        textures=len(list(ADDON.rglob('*.vtf'))),waypoints=len(s.waypoints),preview_points=len(s.points)+sum(ent['classname']=='func_button' and not ent.get('targetname','').startswith('ht18_') for ent in s.entities)+1,
        vpk_size=PACKAGE.stat().st_size,sha256=hashlib.sha256(PACKAGE.read_bytes()).hexdigest(),
        stages=12,missions=72,minimum_active_seconds=0,required_kills=0,passing_encounters=12,final_hold_seconds=60,official_compile=False)

def bake(chapter,dims):
    s=make(chapter)
    name=campaign.MAPS[chapter]
    vmf=VMF_PATH.with_name(name+'.vmf')
    bsp=BSP_PATH.with_name(name+'.bsp')
    write_vmf(vmf,s,dims)
    geom=quickbsp.build(s,dims,bsp)
    print(geom,flush=True)
    boxes=collisions(s)
    nav=navmesh.generate(bsp.with_suffix('.nav'),geom['bsp_bytes'],BOUNDS,boxes,
                    s.start,[p[1:] for p in s.waypoints],ramps=s.ramps,upper=s.upper,campaign=s.navconfig)
    for result,(label,*coords) in zip(nav['goals'],s.waypoints):result['name']=label
    assert nav['all_goals_reachable'] and all(nav['ramp_ends_connected']),[g for g in nav['goals'] if not g['reachable']]
    assert all(nav['upper_stair_ends_connected']) and all(nav['upper_stair_clearance'])
    (DIST/(name+'.json')).write_text(json.dumps(dict(bsp=geom,nav=nav),ensure_ascii=False,indent=2),encoding='utf8')
    return name

def run():
    global ADDON
    if '--check' in sys.argv and not BSP_PATH.is_file():
        from tempfile import TemporaryDirectory
        with TemporaryDirectory(prefix='check_',dir=ROOT) as folder:
            ADDON=Path(folder)
            pack=VPK(str(PACKAGE))
            assert pack.verify_all()
            for key in pack.filenames():
                dst=(ADDON/key).resolve()
                if not dst.is_relative_to(ADDON):raise ValueError('unexpected archive entry')
                dst.parent.mkdir(parents=True,exist_ok=True)
                dst.write_bytes(pack[key].read())
            build_or_check()
            import gc
            gc.collect()
        return
    build_or_check()

def build_or_check():
    scenes=[make(c) for c in range(4)]
    for s in scenes:check_scene(s)
    for p in [DIST,ADDON,VMF_PATH.parent]:p.mkdir(exist_ok=True,parents=True)
    if '--check' not in sys.argv:
        styles={k:v for s in scenes for k,v in s.styles.items()}
        textures=materials.make(styles)
        dims={k:im.size for k,im in textures.items()}
        s=scenes[0]
        if '--fast' not in sys.argv:
            print('Writing preview & floor plan',flush=True)
            preview.write(DIST/'preview.html',s.preview(),textures,s.points,props=s.props+getattr(s,'alarm_props',[]),route=s.route,scene=s)
            if '--skipguide' not in sys.argv:guide.write(s,DIST/'campus.png')
            textures.update(poster.assets(ADDON,DIST))
            if '--reuse-materials' in sys.argv:
                # New keys are always written. Only use on geometry edits
                # when unchanged texture sources were baked in the last build.
                assert (ADDON/'materials/xdu/sitemap.vtf').is_file()
                materials.save(textures,ADDON,refresh=lambda n:n.startswith('lift_') or n in ('room_actual_ht_707','sitemap','kerbpath','kerbpathv'))
            else:
                materials.save(textures,ADDON)
            import reflections
            reflections.write(ADDON,campaign.MAPS)
        textfile(ADDON/'addoninfo.txt',ADDONINFO)
        textfile(ADDON/'missions'/f'{MAP}.txt',MISSION)
        for s,name in zip(scenes,campaign.MAPS):
            print('Writing',name,flush=True)
            textfile(ADDON/'scripts'/'vscripts'/f'relay_{name}.nut',campaign.script(s))
        if '--scripts' not in sys.argv:
            from concurrent.futures import ProcessPoolExecutor
            from itertools import repeat
            with ProcessPoolExecutor(max_workers=4) as pool:
                for name in pool.map(bake,range(4),repeat(dims)): print('Ready',name,flush=True)
        print('Packing',flush=True)
        pack=vpk.new(str(ADDON))
        pack.version=1
        pack.save(str(PACKAGE))
    print('Reading back',flush=True)
    report=package_check(scenes[0])
    report.update(maps=[validate(s) for s in scenes])
    print('Verified',report['sha256'])
    (DIST/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')

if __name__=='__main__':
    os.chdir(ROOT)
    run()
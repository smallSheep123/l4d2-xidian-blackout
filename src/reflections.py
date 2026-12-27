"""Environment probes for the night streets and two indoor swimming pools."""
from pathlib import Path
import io,struct
import numpy as np
from srctools.vtf import VTF, VTFFlags, CubeSide, ImageFormats

SIZE = 32


def _rays(side, u, v):
    # D3D face order, Source world Z up. The horizon on +/-X runs vertically.
    one = np.ones_like(u)
    if side == CubeSide.SPHERE:  # Legacy seventh face in VTF 7.4
        r2 = np.minimum(1, u*u+v*v)
        k = 2*np.sqrt(1-r2)
        return 1-2*r2, -u*k, -v*k
    faces = ((one,-v,-u), (-one,-v,u), (u,one,v), (u,-one,-v),
             (u,-v,one), (-u,-v,-one))
    return np.array(faces[side.value]) / np.sqrt(1+u*u+v*v)


def _avenue(x, y, z, chapter):
    # Use one continuous environment for every face. All geometry is procedural.
    angle = np.arctan2(y, x)
    elevation = np.arcsin(z)
    cloud = .5 + .25*np.sin(8*x+3*y) + .25*np.sin(13*y-5*z)
    sky = (np.maximum(z, 0)**.55 + .4*cloud)[...,None]
    rgb = [20.,28.,34.] + sky*[13,16,21]
    ground = z < 0
    rgb[ground] = [8.,10.,13.] + (1+z[ground,None])**3*[8,10,12]

    # Perspective rows of dormitory windows on both sides of the avenue.
    rng = np.random.default_rng(235 + chapter)
    for direction, height, offset in ((1,6,.21), (-1,5,-.43)):
        distance = np.maximum(.01, direction*y)
        along = x/distance + offset
        floor = (z/distance+.075)*8
        wall = (np.abs(along)<1.9) & (floor>=0) & (floor<height)
        bay = (along+2)*7
        rgb[wall] = [11,15,20]
        rgb[wall & (floor%1<.12)] = [18,21,24]
        panes = wall & (floor%1>.27) & (floor%1<.82) & (np.abs(bay%1-.5)<.32)
        sample = rng.random((height,28))[floor[panes].astype(int),bay[panes].astype(int)]
        rgb[panes] = np.select([(sample>.94)[:,None], (sample>.84)[:,None]],
                               [[95,109,121], [118,86,55]], default=[7,11,15])

    # Broken foliage silhouettes and trunks occlude different windows per block.
    for a in (-2.91,-2.37,-1.81,-.92,.32,1.13,1.67,2.53):
        delta = angle-a-rng.uniform(-.07,.07)
        width = rng.uniform(.14,.29)
        top = rng.uniform(.42,.82)
        edge = .16*np.sin(53*delta+19*z)+.13*np.sin(37*z-20*delta)
        crown = (delta/width)**2+((elevation-top)/.34)**2 < 1+edge
        trunk = (abs(delta)<.018) & (elevation>-.14) & (elevation<top)
        rgb[crown | trunk] *= [.34,.45,.39]

    # Sodium and cool streetlamps, including weak, elongated pools on the road.
    for a,h,colour in [(.74,.58,[209,156,93]),(-2.06,.38,[111,161,190]),
                       (2.92,.24,[123,84,51])]:
        dx = 2*np.sin((angle-a)/2)
        r2 = dx**2 + (elevation-h)**2
        lamp = np.exp(-r2/.0015) + .23*np.exp(-r2/.026)
        spill = .105*np.exp(-(dx/.24)**2-((elevation+.27)/.19)**2)
        rgb += (lamp + spill)[...,None]*colour
    return np.clip(rgb*(1.,.9,.82,.95)[chapter%4], 3, 245)


def _natatorium(x,y,z,practice=False):
    """Diffuse return walls and overhead lights, seen from the pool centre.
    Place ceiling strips relative to the competition and teaching pool basins.
    The wall bays give small interrupted glints at shallow viewing angles.
    The probe is only the room's static component. Water refracts the actual pool.
    """
    roof=490 if practice else 467
    end=614 if practice else 1100
    width=647 if practice else 668
    du=end/np.maximum(abs(x),.0001)
    dv=width/np.maximum(abs(y),.0001)
    dw=roof/np.maximum(z,.0001)
    t=np.minimum(du,np.minimum(dv,dw))
    a,b,h=x*t,y*t,z*t
    above=t==dw
    wall=~above
    along=np.where(t==du,b,a)
    col=(along+42)%118
    rgb=np.empty((*x.shape,3))
    rgb[above]=[28,36,40]
    rgb[wall]=[12,20,23]
    rgb[h<0]=[4,8,10]
    high=wall & (h>167)&(h<396)
    rgb[high]=[35,41,42]
    rgb[high & (col<18)]=[18,25,28]
    panes=wall & (h>80) & (h<159) & (col<104) & (col>7)
    rgb[panes]=[15,22,29]
    rgb[panes & ((along+364)%438<206)]=[73,88,94]
    # Rail and access lighting, interrupted by jambs.
    rgb[wall & (h>34)&(h<42)]=[75,83,86]
    rgb[wall & (abs(h-79)<10)&(abs((along+122)%523-222)<68)]=[177,187,182]
    spacing=390 if practice else 400
    across=abs((a+spacing*.5)%spacing-spacing*.5)
    behind=abs(abs(b-(0 if practice else 42))-(249 if practice else 226))
    rgb[above & (across>spacing/2-38)]=[12,18,21]
    # Slightly broaden the narrow luminaires for the lowest reflection mips.
    distance=(across/26)**2+(np.maximum(0,behind-(143 if practice else 106))/16)**2
    bloom=.57*np.exp(-distance)+.24*np.exp(-distance*.12)
    rgb+=(bloom*above)[...,None]*[220.,222.,207.]
    return np.clip(rgb,0,255)


def _probe(chapter, *, size=SIZE, sampling=4, scene=_avenue):
    flags = VTFFlags.ENVMAP | VTFFlags.EIGHTBITALPHA | VTFFlags.CLAMP_S | VTFFlags.CLAMP_T
    cube = VTF(size, size, version=(7,4), flags=flags)
    # srctools allocates the 1x1 frame but some releases omit it from the count.
    cube.mipmap_count = size.bit_length()
    extent = size * sampling
    v,u = np.mgrid[:extent,:extent]
    u,v = ((q+.5)*2/extent-1 for q in (u,v))
    for side in CubeSide:
        rgb = scene(*_rays(side,u,v), chapter)
        # Filter in linear light to preserve window and lamp energy in small mips.
        light = (rgb/255.)**2.2
        for level in range(cube.mipmap_count):
            width = size >> level
            step = light.shape[0]//width
            light = light.reshape(width,step,width,step,3).mean(axis=(1,3))
            rgba = np.full((width,width,4),255,dtype=np.uint8)
            rgba[:,:,:3] = np.rint(255*light**(1/2.2))
            cube.get(side=side,mipmap=level).copy_from(rgba.tobytes())
    dst=io.BytesIO()
    cube.save(dst)
    raw=dst.getvalue()
    # VTF 7.4's large image resource is the final data block, smallest mip first.
    pos=next(struct.unpack_from('<I',raw,j+4)[0] for j in range(80,struct.unpack_from('<I',raw,12)[0],8)
             if raw[j:j+3]==b'0\x00\x00')
    floats=(np.frombuffer(raw[pos:],dtype='uint8').astype('float32')/255.)**2.2
    hdr=bytearray(raw[:pos])
    struct.pack_into('<I',hdr,52,ImageFormats.RGBA16161616F.ind)
    hdr.extend(floats.astype('<f2').tobytes())
    return raw,hdr


def indoor_probes(addon):
    """Return the files to include even though a cubemap has no separate VMT."""
    return [Path(addon)/'materials'/'xdu'/f'nt_hall{suffix}{ext}'
            for suffix in ('','_train') for ext in ('.vtf','.hdr.vtf')]


def write(addon,maps):
    indoor=indoor_probes(addon)
    indoor[0].parent.mkdir(parents=True,exist_ok=True)
    for practice in (0,1):
        sides=_probe(practice, size=128 if not practice else 64, sampling=2, scene=_natatorium)
        for path,data in zip(indoor[practice*2:practice*2+2],sides):
            path.write_bytes(data)
    for chapter,name in enumerate(maps):
        raw,hdr = _probe(chapter)
        folder=Path(addon)/'materials'/'maps'/name
        folder.mkdir(exist_ok=True,parents=True)
        (folder/'c0_0_64.vtf').write_bytes(raw)
        (folder/'c0_0_64.hdr.vtf').write_bytes(hdr)
        (folder/'cubemapdefault.vtf').write_bytes(raw)
        (folder/'cubemapdefault.hdr.vtf').write_bytes(hdr)

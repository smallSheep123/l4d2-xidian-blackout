"""Close-range finishes for the north chapter routes, in campus coordinates.

The clinic porch, paired Zhuyuan canopies and dorm galleries follow the
existing survey. Bedding, drying clothes and clinic equipment are inferred
set dressing. No encounter names or tenant claims are added to the signs.
"""
from .world import xy
from .living import Front
from .fixtures import rod


def item(f, u, v, z, kind, model, turn=0):
    path = 'models/' + (model if model.startswith('props/') else 'props_'+model)
    f.s.prop(kind, path+'.mdl', *f.pt(u,v), z, (f.yaw+turn)%360)


def top(f, l,b,r,t,h,mat):
    return f.s.skin(*f.bounds(l,b,h-1,r,t,h), mat, (5,), 'fit')


def block(f, l,b,z,r,t,h,m,front=None,**kw):
    return f.box(l,b,z,r,t,h,m,front,decor=True,**kw)


def residence(s):
    """Entering from the north, leave the axis between the two readers clear."""
    s.group,s.tier = 'lv_23',1
    f = Front(s,*xy(927,904),3)
    top(f,-82,-79,82,-9,7,'nr_rug')
    top(f,-82,614,82,700,7,'nr_rug')
    for center in (-56,56):
        # Scanner, bracket, and worn pads. The existing pedestals carry them.
        block(f,center-3,51,48,center+3,57,65,'silver')
        block(f,center-5,48,59,center+5,54,70,'black')
        block(f,center-4,47,61,center+4,48,67,'glazing')
        block(f,center-1,47,68,center+2,48,69,'sage')
    for y in (18,695):
        block(f,-84,y,108,84,y+6,117,'iron')
        block(f,-8,y-1,107,8,y,113,'black')
        for u in (-86,86):
            block(f,u-3,y,7,u+3,y+6,112,'silver')
    # The south face of the reception cupboard still faces the inner court.
    # Route-side slots and the shelf sit against the east return of the lobby.
    block(f,-174,284,19,-162,543,104,'iron','nr_boxwall',side=0)
    block(f,-174,281,103,-156,546,108,'stone')
    block(f,-174,282,13,-151,546,19,'birch')
    for i in range(4):
        block(f,-174,288+i*82,6,-163,299+i*82,13,'iron')
    for i in range(3):
        block(f,-161,284+i*86,20,-159,286+i*86,103,'silver')
    item(f,-152,226,73.04,'box','junk/cardboard_box07',-6)
    item(f,-156,137,88.04,'box','junk/cardboard_box07',9)
    item(f,-152,169,84,'filebox','props/cs_office/file_box',-4)
    item(f,-151,659,24,'luggage','unique/airport/luggage4',-2)
    item(f,61,598,6.1,'litter','fairgrounds/garbage_pile03',2)
    item(f,174,518,25,'extinguisher','props/cs_office/fire_extinguisher',90)
    # Galvanised transverse ribs and diagonal ties on the two small metal
    # shelters at the eastern edge. No infill or posts across the open mouths.
    for v in (853,897):
        g=Front(s,*xy(959.5,v),1)
        for u in range(-360,361,60):
            block(g,u-2,0,99,u+2,140,104,'silver')
        for b in (5,130):
            block(g,-377,b,94,377,b+6,101,'iron')
        for b in (16,54,87):
            block(g,-376,0,b,-370,136,b+4,'silver')
            block(g,370,0,b,376,136,b+4,'silver')
        for u in (-370,-176,176,370):
            rod(s,(*g.pt(u,133),72),(*g.pt(u,66),102),1.85,'silver',4)
        for u in (-275,274):
            g.light(u,74,104,False)


def clinic(s):
    """Back the service sign and dress the ward on the actual combat route."""
    s.group,s.tier='hospital',0
    x,y,*_=s.cores['hospital']
    f=Front(s,x,y)
    # The rear panel starts at z131, 4 HU above the canopy. Bracket it to the
    # masonry independently so distant exterior LOD does not drop its support.
    block(f,-78,646,126,78,655,154,'iron')
    for u in (-65,65):
        block(f,u-3,600,144,u+3,646,151,'silver')
        rod(s,(x+u,y+644,132),(x+u,y+602,147),1.6,'iron',4)
    for sign in (-1,1):
        l,r=sorted((1176*sign,1179*sign))
        block(f,l,-515,175,r,515,287,'silver')
    s.tier=2
    for u in (-149,149):
        block(f,u-5,540,114,u+5,656,122,'silver')
    for u in (-102,102):
        block(f,u-5,566,6,u+5,571,25,'stone')
    top(f,-67,535,67,632,6,'nr_rug')
    # Keep the old exit clear, including the northwest window beyond the beds.
    # White/teal equipment rails along the blank wall behind the bedheads.
    for side,u in ((-1,-609),(1,-377)):
        block(f,u-69,110,33,u+69,116,54,'silver','nr_oxygen',side=3)
        block(f,u-74,110,54,u+74,119,57,'plaster')
        block(f,u-76,110,19,u+76,114,25,'sage')
        a=u+side*58
        block(f,a-2,110,57,a+2,115,138,'silver')
        # Wall services curve down toward the head of the bed, staying out of
        # the centre path between the drip stands and the original cabinets.
        cable=[(u+14,117,49),(u+14,121,34),(u+9,132,26),(u-10,143,23),(u-32,160,27),(u-38,183,24)]
        for p,q in zip(cable,cable[1:]):
            rod(s,(x+p[0],y+p[1],p[2]),(x+q[0],y+q[1],q[2]),.67,'iron',4)
        rail=u+side*88
        block(f,rail-2,131,121,rail+2,278,125,'silver')
        block(f,min(rail,u),274,121,max(rail,u),278,125,'silver')
        for pos,v in ((u,276),(rail,136),(rail,275)):
            block(f,pos-1,v-1,125,pos+1,v+1,138,'iron')
        # Two bunches of a pulled-back privacy curtain, past the headboard
        # rather than strung across the walk between the two beds.
        curtain=Front(s,x+rail,y+182,1 if side<0 else 0)
        for j in (-1,1):
            # Draw the loose end back along its rail at the cart crossing.
            start=-15 if side==1 and j==-1 else 21*j-21
            end=21*j+20
            block(curtain,start,-3,21,end,3,113,'nr_curtain','nr_curtain')
            gap=min(6,(end-start)//4)
            for b in (start+gap,end-gap):
                block(curtain,b-1,-1,112,b+1,1,121,'silver')
            block(curtain,start+1,-4,69,end-1,4,76,'sage')
    # Medication carts already sit by the foot of each bed.
    for u in (-541,-309):
        item(f,u,198,40.13,'clipboard','interiors/clipboard01',-84)
    # Cabinet handles, high shelf, glove boxes and returns at the northwest
    # door. Avoid the actual opening and the 76 HU treatment-room doorway.
    for u in (-588,-385):
        for j in (-1,1):
            block(f,u+6*j-1,462,62,u+6*j+1,466,77,'silver')
        item(f,u,492,113,'filebox','props/cs_office/file_box',-83)
    block(f,-149,177,36,-146,326,44,'sage')
    block(f,-149,333,36,-146,395,44,'sage')
    block(f,-160,281,49,-146,315,70,'silver','nr_boxwall',side=0)
    item(f,-146,296,81,'intercom','equipment/intercom',90)
    item(f,-765,147,6,'mop','unique/mopbucket01',-78)
    # Covered entrance lights need a cradle, not an isolated bright sliver.
    block(f,-31,-354,133,31,-335,138,'silver')
    for u in (-113,113):
        block(f,u-3,-361,114,u+3,-347,138,'iron')


def apartments(s):
    x,y,*_=s.cores['ht']
    s.group,s.tier='ht',2
    f=Front(s,x,y)
    # Second-floor service fascia and key boards had been sitting just off
    # the plaster. Recess their backplates without narrowing the stairwell.
    for l,r,z,h in ((-80,80,252,277),(-109,-29,204,242),(57,111,207,241)):
        block(f,l,-306,z,r,-302,h,'iron')
    for n,z in ((3,310),(4,466),(7,934)):
        # The old west partition stopped at the entrance wall. The entire
        # bedroom and its balcony were open sideways into the elevator lobby.
        # Join the end wall, the approach and the parapet. Keep all the aisle
        # west of -1132, the common entrance and the two bedroom doors intact.
        ceiling = z+(140 if n==7 else 142)
        f.box(-1132,988,z,-1120,1396,ceiling,'inside')
        block(f,-1135,988,z+1,-1132,1396,z+13,'stone')
        block(f,-1120,989,z,-1118,1288,z+9,'wood')
        for j,u in enumerate((-794,343)):
            # Rail feet connect the 6 HU gap above the stone sill. Restore
            # the two hangers supporting the drying pole from the soffit.
            for du in (-313,-152,8,166,316):
                block(f,u+du-2,1386,z+43,u+du+2,1392,z+49,'silver')
            for du in (-276,276):
                block(f,u+du-2,1367,z+123,u+du+2,1371,ceiling,'iron')
                block(f,u+du-6,1364,ceiling-3,u+du+6,1374,ceiling,'silver')
            # The 60 HU cloth blocks are separate from the free central bay.
            # Add wrinkled faces to their two exposed sides. Keep the existing
            # towel geometry and gameplay collision unchanged.
            for k in (-1,1):
                a=u+k*193
                material='nr_fold'+str((n+j+(k==1))%2)
                f.skin(a-30,1365,z+74,a+30,z+122,material)
                f.skin(a-30,1373,z+74,a+30,z+122,material,True)
            # Wet clothes behind the rail, leaving an open view over the centre.
            a = u + (118 if j==1 else -118)
            f.skin(a-25,1367,z+58,a+25,z+124,'scare_nr_dry'+str((n+2*j)%3))
            top(f,u+218,1314,u+240,1336,z+1,'lv_vent')
            item(f,u+287,1330,z+.1,'mop','unique/mopbucket01',33+n*7)
            item(f,u+279,1309,z+6.38,'bottle','junk/garbage_glassbottle003a',7)
            # Put the old bottle ON the rail. Its former socket was the stone
            # ledge 12 HU below, which left its neck intersecting the rail.
            for p in s.props:
                if p.get('_group')!='ht' or p['kind']!='flask':
                    continue
                a,b,h=p['origin']
                if a==x+u-99 and b==y+1387 and z+48<h<z+53:
                    p['origin'][2]=round(h+12,2)
        # The face towards the northwest lift remains a plain, serviced hall.
        for h in (40,105):
            block(f,-1136,1004,z+h,-1132,1323,z+h+3,'silver')
        block(f,-1141,1221,z+72,-1132,1230,z+108,'iron')
        item(f,-1132,1090,z+23,'extinguisher','props/cs_office/fire_extinguisher',90)

    # Two smaller east-facing decks. The outer line already has upright posts;
    # give the existing sheets visible hems and put hardware on their end caps.
    east=Front(s,x,y,1)
    for i,z in enumerate((466,622)):
        east.skin(44,-829,z+68,92,z+114,'nr_fold'+str(i),True)
        east.skin(-9,-829,z+81,31,z+114,'nr_fold'+str(1-i),True)
        east.skin(-89,-833,z+57,-34,z+116,'scare_nr_dry'+str(i))
        for a in (-96,96):
            block(east,a-3,-840,z+111,a+3,-832,z+119,'silver')
        top(f,801,69,821,89,z+1,'lv_vent')
    # A disused desk bay and a second working one, clear of the bedroom
    # threshold and the central sight line. No invented name or floor signs.
    z=934
    for a in (-938,-674):
        item(f,a+17,1019,z+30,'mouse','props/cs_office/computer_mouse',-6)
        stem=(x+a,y+1002,z+32)
        for end in ((x+a-6,y+997,z+38),(x+a+3,y+997,z+34)):
            rod(s,stem,end,.51,'iron',4)
    item(f,-1101,1075,z+57.2,'desklamp','interiors/lamp_table01',-28)
    item(f,-804,1004,z+44.04,'box','junk/cardboard_box07',8)
    item(f,-554,1271,z+28,'clipboard','interiors/clipboard01',-17)
    # Closet hooks, stops and jambs define the open door. The header is
    # z+114, with no protrusions within the standing 72 HU player hull.
    for u in (-289,-162):
        # Keep the return visible from the passage. A collapsed sheet
        # would meet the plaster edge at exactly the same depth.
        block(f,u-3,972,z,u+3,991,z+114,'silver').full=True
    block(f,-292,972,z+114,-159,991,z+118,'silver').full=True
    for v in (1028,1146):
        block(f,-459,v-2,z,-440,v+2,z+114,'silver')
    block(f,-459,1025,z+114,-440,1149,z+118,'silver')
    block(f,-756,989,z+103,-746,1012,z+109,'iron')
    for a in (-1003,-978,-717):
        block(f,a,988,z+72,a+2,998,z+74,'iron')


def canteen(s):
    """The west serving row next to hc4. Six 83 HU bays, with real counters."""
    x,y,*_=s.cores['hc']
    s.group,s.tier='hc',2
    f=Front(s,x,y)
    # Cabinet split at the old tray line. End the pillars at the underside
    # of the menu beam. Previously there was daylight above each upright.
    for v in (140,220,303,385,468,551,632):
        block(f,-392,v-2,112,-373,v+2,118,'silver')
    # Recessed steel wells are away from the registers and existing pots.
    for v in (262,344,510,593):
        block(f,-393,v-31,56,-368,v+31,61,'iron')
        block(f,-394,v-32,61,-367,v+32,63,'silver')
        s.facet(((x-368,y+v-31,63.3),(x-368,y+v+31,63.3),
                 (x-393,y+v+31,63.3),(x-393,y+v-31,63.3)),'nr_steam')
        for dv in (-30,30):
            block(f,-394,v+dv-1,63,-367,v+dv+1,64,'silver')
        if v!=510:
            item(f,-352,v-8,58,'plate','fairgrounds/garbage_paper_plate',11)
            item(f,-352,v-8,58.45,'plate','fairgrounds/garbage_paper_plate',-13)
    # Narrow service glazing in the empty head of the serving hatches. Keep
    # the opening clear from the shelf to 100 HU, with no pane across the shot.
    for v in (181,262,344,426,510,593):
        block(f,-374,v-37,112,-370,v+37,117,'silver')
        block(f,-373,v-36,100,-371,v+36,112,'glazing')
        block(f,-375,v-36,99,-369,v+36,101,'iron')
        block(f,-385,v-27,114,-377,v+27,117,'tube')
    # A folded receipt, dirty trays and misaligned mugs on two counters.
    item(f,-372,158,56,'clipboard','interiors/clipboard01',-111)
    item(f,-377,572,63.3,'plate','fairgrounds/garbage_paper_plate',32)
    for v in (243,522):
        item(f,-182,v,37,'plate','fairgrounds/garbage_paper_plate',-10)
        item(f,-190,v+12,37.25,'teapot','misc/tea_pot-1',25)
    # Thin wear plates, only over the existing terminal stair treads.
    for sign in (-1,1):
        a,b=sorted((158*sign,266*sign))
        for u,z in ((74,206),(98,192),(122,176),(338,32)):
            top(f,u+20,a,u+24,b,z+1,'iron')


def build(s,p):
    """Apply once to the completed atlas, before chapter selection and NAV."""
    if getattr(s,'north_details',False):
        return
    group,tier=s.group,s.tier
    residence(s)
    if 'hospital' in s.cores:
        clinic(s)
    if 'ht' in s.cores:
        apartments(s)
    if 'hc' in s.cores:
        canteen(s)
    s.group,s.tier=group,tier
    s.north_details=True

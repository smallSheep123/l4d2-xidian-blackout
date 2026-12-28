"""Long-form cooperative campaign. All controls refer to the uncut survey.

A via is an instruction to the level designer and optional route overlay.
Only a small subset are events. Crossing a sign or killing a set number of
infected is never a condition of advancing to the next section.
"""
from dataclasses import dataclass
from .world import xy,SCALE

# Centre and local frame of the transfer rooms. Some have corner exits.
ROOMS={
 # Absolute unit anchors. Each pair lives under the same surveyed roof.
 1:(45520/SCALE,19584/SCALE,270),    # 远望谷东北平台
 2:(43800/SCALE,11636/SCALE,0),      # 终南南更衣区
 3:(28488/SCALE,6920/SCALE,270),     # C区24号楼西端
 4:(13600/SCALE,8360/SCALE,180),
 5:(7416/SCALE,18320/SCALE,180),
 6:(6816/SCALE,34756/SCALE,90),      # 海棠21西南端
 7:(16463/SCALE,29035/SCALE,0),      # B楼南楼中东段
 8:(458,606,90),                      # E楼西端
 9:(37234/SCALE,31750/SCALE,0),      # G楼北排西端
 10:(40901/SCALE,800,0),             # 信远二区东厅
 11:(41012/SCALE,47888/SCALE,180),
 12:(619.5,38879/SCALE,180),         # 工训中心西翼北侧
 13:(20905/SCALE,40789/SCALE,180),  # 海棠20东北角
 14:(7536/SCALE,38624/SCALE,180)
}
ENTRY=(1005.5,598.75)
EXIT=(4.5,993.)
@dataclass(frozen=True)
class Chapter:
    index:int
    title:str
    keys:str
    route:tuple
    events:tuple
    first:int=0
    last:int=0
    lead:int=0
    @property
    def active(self):return self.keys.split()
    @property
    def name(self):return 'xd_signal'+str(self.index)
    @property
    def number(self):return IDS.index(self.index)+1
    @property
    def previous(self):return IDS[self.number-2] if self.number>1 else 0
    @property
    def following(self):return IDS[self.number] if self.number<len(IDS) else 16
    @property
    def sectors(self):return range(self.first or self.index,self.outlet+1)
    @property
    def inlet(self):return self.sectors.start-1
    @property
    def outlet(self):return self.last or self.index
    def segments(self):
        """First survey control in each uninterrupted section of this cut."""
        start=int(bool(self.inlet))
        for key in self.sectors:
            yield key,start
            start+=len(CONNECTORS.get(key,SECTORS[key-1].route))
    @property
    def start(self):return ENTRY if not self.inlet else ROOMS[self.inlet][:2]
    @property
    def end(self):return EXIT if self.outlet==15 else ROOMS[self.outlet][:2]
    def controls(self,s):
        def locate(pt):
            if isinstance(pt,str):return tuple(s.original_goals[pt][1]['pos'])
            return (*xy(*pt[:2]),*pt[2:])
        coords=[]
        if self.inlet:coords.append(door(self.inlet,1))
        coords.extend(map(locate,self.route))
        if self.outlet!=15:coords.append(door(self.outlet,-1))
        return coords

def door(index,sign):
    from .shelter import layout
    x,y,yaw=ROOMS[index]
    room=layout(index,*xy(x,y),yaw)
    return room['approach' if sign<0 else 'departure']

# Reserve chapter identifiers ahead of the route pass. The locations below
# are resolved against the final walkable polygons in planning.trace().
SECTORS=[
 Chapter(1,'东门与校史馆','admin',
  (ENTRY,(960,601.2),(945,611),(906,618),(887,630),(856,627),
   (857.5,609),(841,592),(749,591),(727,558),(769,514),(824,514),
   (854,524),'admin1',(854,580),(911,574),(943,538),(923,512.5),
   (956,472),(956,437),(956,415)),
  ((887,630),(749,591),'admin1')),
 Chapter(2,'远望谷体育馆与终南游泳馆','sport mus swim',
  ((954,401),(954,392),(947,389,196),(921,350.4,196),(911,361.6,196),
   'sportDeck','sport',(911,349),'sportS','mus1',(945,323),(946.8,288,196),
   (941,274),(935,282,-175),(936.25,247.75,-175),(919,241),'swimHall',
   (882.17,257.5,414),(892,242)),
  ((911,361.6,196),'sportDeck','mus1',(946.8,288,196),(935,282,-175),(936.25,247.75,-175),(882.17,257.5,414))),
 Chapter(3,'网安大楼','hall',
  ((923,224),(890,224),(842,224),(792,224),(776,270),
   (732,305),(745,313),(743,372),(744,427),(706,428),(701,432),
   (673,463),(700,456,192),(645,455,192),'hall3',
   (705.5,428),(674,364),(635,345),(603,304),(605,238),
   (595,203),(586,175),(577,161),(584,153)),
  ((923,224),(842,224),(744,427),(700,456,192),(645,455,192),'hall3',(595,203))),
 Chapter(4,'家属区','community',
  ((575,143),(548,136),(510,141),
   (464,113),(429,104),(371,93),(347,98),'community2',(347,126),(318,189)),
  ((575,143),(464,113),'community2')),
 Chapter(5,'丁香14号楼与丁香餐厅','dx dxc',
  ((259,194),(277,227),(300,229),(317.5,230),(317.5,238.25,6),
   (317.5,244),(309,250),(297,261),(294,269),(302,269),(307,275),(317.5,274),
   (317.5,259),'dx4F',(317.5,289),(317.5,320),(278.4,356),'dxc4',
   (246.5,355.56,206),(224.4,376.5,414),(214.6,356),(202,396)),
  ((317.5,238.25,6),(297,261),(317.5,259),'dx4F','dxc4',(224.4,376.5,414))),
 Chapter(6,'南操场与大活','act',
  ((123,400),(112,400),(89,403),(89,455),(96,498),(96,512),
   (104,531),(90,540.5),(60,555),(60,571.4),(66.4,567.1,156),
   (67.5,591.8),(89,582),(125,583),(129,622),(117,638),(108,667),
   (130,666),(130,692),(134,703)),
  ((89,403),(96,512),(90,540.5),(66.4,567.1,156),(89,582),(108,667))),
 Chapter(7,'A楼、B楼与C楼','a b c',
  ((172,713),(185,688),(187,669),(198,667),(198,653),'a2',
   (232,634),(306,631),(306,618,154),(289.04,604.83,154),
   (295.42,617.83,327),'b3F',(306,633),(348.6,649),'c3',(405,633),
   (391,631),(382,609),(355,608)),
  ((185,688),'a2',(289.04,604.83,154),'b3F','c3',(382,609))),
 Chapter(8,'图书馆与下沉广场','lib',
  ((348,577),(394,569),'lib3F',(436.5,552),(458,550),(458,514),
   (408,514),(344,469.5),(378,443),(432,446),(465,458),(486,472),
   (505,514),(536,516,-120),(535,547),(470,563),(463,585)),
  ((348,577),'lib3F',(436.5,552),(344,469.5),(432,446),(536,516,-120))),
 Chapter(9,'礼仪广场与钟楼','d e f',
  ((475,620),(487,625),(501.5,632),'aud','d^',(497,672),
   (499,722),(499,764),(520,764),(536.5,774),(567,678),
   (535.5,606),(535.5,581),(599.5,534),(599.5,590.5),(599.5,629),
   (599.5,671),(593.6,642.5),(549.1,646.9),(582,646.9),
   (620,607.1,204),'e2',(665,620.6),(665,641.4),'f4F',(665,663),(721,675)),
  ('d^',(499,764),(536.5,774),(535.5,581),(599.5,534),(599.5,629),(549.1,646.9),'e2','f4F')),
 Chapter(10,'G楼与信远楼','g xy1 xy2',
  ((797,673),(786,625),(842,637),'g3F',(842,654,934),
   (891,654),(918,654),(943,686),(842,681.7),(792,714),
   (738,727),(708,769),(738,782),(761.6,744),'xy14',(796.48,738.79),
   (792,760),(800.5,775),(800,790),'xy23',(843,800)),
  ('g3F',(842,654,934),(918,654),(708,769),'xy14','xy23')),
 Chapter(11,'竹园23号楼与校医院','hospital',
  ((866,728),(898,689),(944,732),(944,778),(917,788.6),(880,806),
   (915,838),(968,838),(995,838),(970,906),(918,912),(916,872),
   (888,872),(876,903),(930,939.6),'hospital3',(935,976),
   (957.3,959.5),(962,991),(901,1005)),
  ((898,689),(944,778),(995,838),(916,872),'hospital3',(935,976))),
 Chapter(12,'竹园2号楼与竹园餐厅','zy zcant',
  ((803,1006),(805.5,948),(798.8,958),'zy5F',(772.5,981),
   (746.2,958),(737,949),(737,904),(737,870.5),(720,870.5),
   (700.4,870.5),(665.29,873.62),'zcant^',(619.5,855.4,414),
   (637.88,870.69),(654.5,845.6),(650,838),(621,838),(622,820)),
  ('zy5F',(746.2,958),(737,904),(665.29,873.62),(619.5,855.4,414),(621,838))),
 Chapter(13,'老综与新综','dc zc',
  ((589,831),(574,850.5),'dc1',(574,902.5),(593,902.5),
   (600,956),(574.7,943.1),(572.48,919.44,206),(574,980.5),
   (530,1007.79),(486,978.5),(486.7,940.6),(466.9,900),
   (505.1,900),'zc2',(486,852.5),(472,840),(458,839)),
  ('dc1',(593,902.5),(572.48,919.44,206),(530,1007.79),(486.7,940.6),'zc2',(472,840))),
 Chapter(14,'海棠18号楼与海棠餐厅','ht hc',
  ((429,862),(391,863),(347,864),(342.48,874.38),
   (361.12,869.71,934),'ht707',(367.5,836.6),(346,805),(317,782),
   (263,805),(260,897),(294.5,915.6),(297.5,949.46),(294.94,957.5,206),
   'hc4',(267.6,957.5),(261,997),(198,997),(194,895),(132,895)),
  ((347,864),'ht707',(346,805),(263,805),(294.94,957.5,206),'hc4',(198,997))),
 Chapter(15,'北操场','',
  ((117,746),(42,730),(37,736),(5,754),(51,783),
   (117,808),(50,837),(14,876),(3,921,192),(14,927),
   (77,959),(92,878),(31,852),(26,952),EXIT),
  ((42,730),(117,808),(50,837),(3,921,192)))
]

# One continuous survey cut per BSP. The key identifies the set piece that
# owns the local staging coordinates and Director script. Only the two OUTER
# room indices of a cut can create checkpoint geometry, NAV or changelevels.
CONNECTORS={
 7:((172,713),(185,688),(187,669),(198,647),(232,634),(306,631),
    (306,618),(348.6,649),(405,633),(355,608)),
 10:((797,673),(842,654),(842,681.7),(792,714),(776.44,735.25),
     (796.48,738.79),(800.5,775),(830.229,800)),
}
def join(first,last,key,title):
    sites=SECTORS[first-1:last]
    runs=[CONNECTORS.get(c.index,c.route) for c in sites]
    return Chapter(key,title,' '.join(c.keys for c in sites),
                   sum(runs,()),SECTORS[key-1].events,first,last,
                   sum(map(len,runs[:key-first])))

CHAPTERS=[
    join(1,2,1,'东门送电与泳馆排水'),
    join(3,4,4,'网安大楼与家属区警报'),
    join(5,6,5,'丁香、南操场与大活'),
    join(7,9,9,'图书馆与钟楼护送'),
    join(10,12,11,'信远楼与竹园急救'),
    join(13,14,14,'老综快递与海棠 707'),
    SECTORS[14],
]
IDS=tuple(ch.index for ch in CHAPTERS)

def chapter(index):return CHAPTERS[IDS.index(index)]


def containing(sector):
    return next(ch for ch in CHAPTERS if sector in ch.sectors)


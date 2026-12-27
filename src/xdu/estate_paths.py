"""Community footways. Building rows are surveyed, the small red-brick walks
between them are reconstructed from university GIS sight lines.
"""
from math import hypot
from shapely import Point,LineString,box
from .planar import join
from .plan import ROWS

def residential(p):
    def walk(name,points,w=3.45):
        p.way(name,'estate',w,0,points)
    def row(y,a,b,w=3.45):
        walk('南社区 · 楼间街',((a,y),(b,y)),w)
    # Parallel paving and the staggered entrance roads behind the dormitories.
    for y,a,b in [(25,134,459),(51,134,460),(59,177,458),(94,133,221),
                  (87,185,241),(98,280,452),(125.75,207,398),(158,133,399),
                  (128,306,399),(186,324,454)]:
        row(y,a,b)
    for x,b,t in ((229,15,59),(273,16,55),(320,16,122),(371,16,99),
                  (416,16,58),(190,47,97),(249,51,120),(317,98,189),
                  (228,120,190),(281,120,160),(397,123,189),(449,88,190)):
        walk('南社区 · 支巷',[(x,b),(x,t)])
    walk('南社区 · 幼儿园大道',[(398,122),(448,120),(459,110)])
    length=hypot(.879,.477)
    def skew(a,b):
        return (640+(.879*a-.477*b)/length,(.477*a+.879*b)/length)
    # The residential neighbourhood is itself turned by about 28.5 degrees.
    def spine(y,a,b,w=3.55):
        walk('南社区 · 斜排楼前街',[skew(a,y),skew(b,y)],w)
    def aisle(x,a,b,w=3.3):
        walk('南社区 · 斜排侧巷',[skew(x,a),skew(x,b)],w)
    # C
    for y,a,b in ((135,27,117),(113,41,172),(79,40,223),(37,27,222),
                  (106,148,211),(157,62,125)):
        spine(y,a,b)
    for x,a,b in ((65,106,154),(119,131,148),(149,37,114),(160,50,112),
                  (211,37,107),(92,36,79),(79,79,114)):
        aisle(x,a,b)
    # D
    for y,a,b in ((94,-145,-1),(63,-131,5),(28,-134,-24),(-5,-134,-40),
                  (-39,-134,-35),(-76,-134,-12),(-94,-129,37),(-120,-116,39)):
        spine(y,a,b)
    for x,a,b in ((-114,-120,93),(-77,64,100),(-59,-48,28),(-43,-92,-49),
                  (-82,55,93),(-119,53,96)):
        aisle(x,a,b)
    # E
    for y,a,b in ((-7,-24,229),(-47,-16,228),(-91,44,226),(-127,66,226)):
        spine(y,a,b)
    for x,a,b in ((37,-45,1),(63,-102,20),(116,-126,25),(170,-126,25),
                  (218,-126,23)):
        aisle(x,a,b)
    # Widened walk to the southern gate. Slender median and boundary pickets.
    walk('教苑服务中心外',[(726,-80),(749,-84),(768,-94),(785,-120)],5.25)
    walk('中心厨房西侧',[(598,-175),(613,-182),(618,-182)],4.6)


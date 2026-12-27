"""South campus. Coordinates are the unwarped survey grid (48 HU/cell).

Exterior entrances are independent of the old interior origins. In particular,
the Zhongnan competition pool is west of centre; its eastern training bay
occupies the remaining floor area. See docs/复核南区与场馆.md.
"""
from .south_art import paints

CENTRES = {'sport':(911,392), 'mus':(903,313), 'swim':(892,265),
           'hall':(674,428), 'community':(347,112), 'service':(100,156)}

def build(s):
    from .south_venues import arena, annex, natatorium, basketball
    from .south_labs import innovation, offices, research
    from .south_homes import homes, yards
    for key,fn in [('sport',arena),('mus',annex),('swim',natatorium),
                   ('hall',innovation),('community',homes),('service',yards)]:
        fn(s,*s.core(key,*CENTRES[key]))
    for fn in (basketball,offices,research):
        s.tier=0
        fn(s)
    s.tier=0

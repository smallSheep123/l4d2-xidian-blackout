"""Align the pre-existing street furniture with the pedestrian entrances.

Work in HU after contours.cordons and streets.build have placed their props.
Move only matching sets, so a future replacement cannot leave invisible solids.
"""


def align(s):
    boxes = {o.b: o for o in s.boxes}
    # Open a single fence panel at each crossing. The remaining panels mark
    # the gate apron, the edge of the parking area and the closed service yard.
    for x, y in [(10534, 2196), (10660, 3048), (5914, 7400), (9190, 5240)]:
        panel = boxes.get((x-256, y-6, 0, x+256, y+6, 156))
        if panel is None:
            continue
        group = {('wire512', x, y, 0), ('razorwire', x-128, y, 127),
                 ('razorwire', x+128, y, 127)}
        props = [p for p in s.props if (p['kind'], *p['origin']) in group]
        if len(props) == 3:
            s.boxes.remove(panel)
            for p in props:
                s.props.remove(p)

    def shift(rows, props, dx, dy):
        for o in rows:
            l,b,z,r,t,h = o.b
            o.b = (l+dx,b+dy,z,r+dx,t+dy,h)
        for p in props:
            x,y,z = p['origin']
            p['origin'] = [x+dx,y+dy,z]

    # Pull the two non-alarm vehicles up to the shop curbs. Each is made of
    # a body, a glass model, and a brush hull. Keep the central crossing free.
    for bounds, newx in [((326,9570,3,394,9726,56),237),
                         ((1159,9617,3,1241,9823,60),1280)]:
        x,y = (bounds[0]+bounds[3])//2, (bounds[1]+bounds[4])//2
        props = [p for p in s.props if p['kind'] in ('car','hatchback','glass')
                 and tuple(p['origin']) == (x,y,3)]
        if bounds in boxes and len(props) == 2:
            shift([boxes[bounds]],props,newx-x,0)

    # Retain the stepped planting beds with both trees and all three shrubs.
    # Slide them clear of the Xinyuan cut-through and the two boulevard bends.
    for x,y,dx,dy in [(5560,4810,-530,25),(10720,7280,295,0),(1390,7910,380,-110)]:
        base = next((b for b in boxes if b[:5] == (x-345,y-115,0,x+345,y+115)), None)
        if not base:
            continue
        h = base[5]
        top = (x-224,y-94,h,x+283,y+79,h+23)
        props = [p for p in s.props if p['kind'] in ('tree','bush')
                 and abs(p['origin'][0]-x)<=200 and abs(p['origin'][1]-y)<=40
                 and p['origin'][2] in (h+12,h+14)]
        if top in boxes and len(props) == 5:
            shift([boxes[base],boxes[top]],props,dx,dy)

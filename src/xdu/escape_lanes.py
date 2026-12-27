"""Choose likely interception spots without tying progress to route samples."""
from math import dist, hypot

def sections(s):
    """Nearest NAV centres in front of each leg of the paper run.

    The route doubles back past D and crosses the path taken before the
    alarm. Global flow / heading alone would keep sending mobs up the wrong
    stairs. This table is only used to rank fallback entrances. The server
    must validate sight and distance against every live survivor at use.
    """
    nodes=s.course
    marks=[min(range(len(nodes)),key=lambda i:dist(nodes[i],job['pos']))
           for job in s.tasks if job['act'] in ('timer','confirm','escape')]
    marks.append(len(nodes)-1)
    assert len(marks)==4 and all(a<b for a,b in zip(marks,marks[1:]))
    for lo,hi in zip(marks,marks[1:]):
        group=[]
        for i in range(lo,hi+1):
            p=nodes[i]
            if group and i<hi and dist(p,group[-1][0])<348:continue
            ahead=next((q for q in nodes[i:hi+1] if dist(q,p)>875),nodes[hi])
            dx,dy=ahead[0]-p[0],ahead[1]-p[1]
            length=max(hypot(dx,dy),1)
            def cost(site):
                j,(x,y,z)=site
                d=dist(p,(x,y,z))
                if not 365<d<1810 or abs(z-p[2])>100:return None
                forward=((x-p[0])*dx+(y-p[1])*dy)/length
                # Close flanking lanes are preferable to behind-the-team
                # spawns and to far-off actors that are easy to outrun.
                return (abs(d-895)*.65-forward*.43+abs(z-p[2]-9)*1.9,j)
            options=[item for site in enumerate(s.lanes) if (item:=cost(site)) is not None]
            ranked=[j for _,j in sorted(options)[:42]]
            assert ranked and all(dist(s.lanes[j][:2],s.end)>510 for j in ranked)
            group.append((p,ranked))
        yield group

def emit(s,vector,compact):
    arcs=('[%s]'%','.join('[%s,%s]'%(vector(p),compact(pool)) for p,pool in group)
          for group in sections(s))
    return 'paperLanes <- ['+',\n'.join(arcs)+']'

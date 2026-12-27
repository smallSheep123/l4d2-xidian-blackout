"""Local-coordinate primitives shared by multi-storey building interiors."""
from .fixtures import rod


class Frame:
    """Offsets from a surveyed building centre, distances in Hammer units."""
    def __init__(self,s,group):
        self.s=s
        self.x,self.y=s.cores[group][:2]

    def at(self,u,v,z):
        return self.x+u,self.y+v,z

    def bounds(self,l,b,r,t):
        return self.x+l,self.y+b,self.x+r,self.y+t

    def solid(self,l,b,z,r,t,h,mat='wc_lime6',sides=None):
        return self.s.box(*self.at(l,b,z),*self.at(r,t,h),mat,sides=sides,structural=True)

    def box(self,l,b,z,r,t,h,mat='iron',sides=None,fit=False):
        obj=self.s.box(*self.at(l,b,z),*self.at(r,t,h),mat,sides=sides,
                       mode='fit' if fit else 'tile')
        obj.visual_only=True
        obj.full=True
        obj.scale_lip=False
        return obj

    def rail(self,a,b,r=1.65,mat='wr_zinc',n=5):
        rod(self.s,self.at(*a),self.at(*b),r,mat,n)

    def prop(self,kind,file,x,y,z,yaw=0):
        self.s.prop(kind,'models/props'+file+'.mdl',*self.at(x,y,z),yaw)

    def lamp(self,x,y,z,tone=(119,125,110),radius=209,along=False):
        a,b=(5,35) if along else (37,5)
        self.box(x-a-1,y-b-2,z-5,x+a+1,y+b+2,z,'iron')
        self.box(x-a,y-b,z-7,x+a,y+b,z-5,'tube' if tone else 'wr_zinc')
        if tone:self.s.pools.append((*self.at(x,y,z-28),tone,radius))

    def sign(self,x,y,z,w,h,side,name):
        dx,dy=((-1,0),(1,0),(0,-1),(0,1))[side]
        a,b=(0,w//2) if dx else (w//2,0)
        self.box(x-a+min(0,dx*2),y-b+min(0,dy*2),z,x+a+max(0,dx*2),
                 y+b+max(0,dy*2),z+h,'iron',{side:name},True)

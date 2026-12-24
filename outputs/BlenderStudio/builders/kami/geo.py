"""Metric mesh helpers for the Yugyouji house. Right-handed. A front surface looks toward -Y."""
import bpy,math,random,sys
from math import sin,cos,sqrt,pi,tau,radians,atan2,exp
from mathutils import Matrix,Vector,Euler
from pathlib import Path
from collections import defaultdict
D=Path(__file__).resolve().parent
ROOT=D.parents[1]
WORK=ROOT.parents[1]/'work/library' if ROOT.parent.name=='outputs' else ROOT/'work/library'
S=bpy.context.scene
MATS={}
GROUPS={}
TOPO={}
COUNTS=defaultdict(int)
V=Vector
I=Matrix.Identity(4)

def pose(x=0,y=0,z=0,rz=0,rx=0,ry=0):
    return Matrix.Translation((x,y,z)) @ Euler((rx,ry,rz)).to_matrix().to_4x4()

def group(name,parent=None):
    if name not in GROUPS:
        col=bpy.data.collections.new(name)
        (parent or S.collection).children.link(col)
        GROUPS[name]=col
    return GROUPS[name]

def obj(name,mesh,col,mat=I,parent=None):
    o=bpy.data.objects.new(name,mesh)
    if isinstance(col,str):col=group(col)
    col.objects.link(o)
    if parent:o.parent=parent
    o.matrix_basis=mat
    return o

def block(name,col,m=I,parent=None):
    o=obj(name,None,col,m,parent)
    o.empty_display_type='PLAIN_AXES'
    o.empty_display_size=.12
    return o

class Geo:
    def __init__(self,m=None,data=None):
        self.m=I if m is None else m
        self.data=data if data is not None else ([],[],[],[])
        self.v,self.f,self.mats,self.smooth=self.data
    def at(self,*args,**kw):
        return Geo(self.m @ pose(*args,**kw),self.data)
    def tr(self,m):
        return Geo(self.m @ m,self.data)
    def add(self,verts,faces,mat,sm=False):
        n=len(self.v)
        T=self.m
        self.v.extend([T@V(p) for p in verts])
        self.f.extend([tuple(n+i for i in f) for f in faces])
        self.mats.extend([mat]*len(faces))
        self.smooth.extend([sm]*len(faces))
    def face(self,points,mat,sm=False):
        self.add(points,[tuple(range(len(points)))],mat,sm)
    def b(self,p,d,mat,bev=0,ang=0):
        if min(d)<=0:return
        if ang:
            return self.at(*p,rz=ang).b((0,0,0),d,mat,bev)
        x,y,z=p
        a,b,c=(v*.5 for v in d)
        u=min(bev,a*.72,b*.72,c*.72)
        if u<.0001:
            self.add([(x+v*a,y+w*b,z+t*c) for t in (-1,1) for v,w in ((-1,-1),(1,-1),(1,1),(-1,1))],
                     [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)
            return
        # True 45 degree chamfers on all edges, with solid mitred corners.
        verts=[]
        for t in (-1,1):
            for v,w in ((-1,-1),(1,-1),(1,1),(-1,1)):
                verts += [(x+v*(a-u),y+w*(b-u),z+t*c),(x+v*a,y+w*(b-u),z+t*(c-u)),(x+v*(a-u),y+w*b,z+t*(c-u))]
        faces=[(0,9,6,3),(12,15,18,21)]
        for i in range(4):
            a=3*i;b=(a+3)%12;k=2-i%2;l=3-k
            faces.extend([(a+k,b+k,b+k+12,a+k+12),(a,b,b+k,a+k),(a+12,a+k+12,b+k+12,b+12),
                          (a+l,a+k,a+k+12,a+l+12),(a,a+k,a+l),(a+12,a+l+12,a+k+12)])
        self.add(verts,faces,mat)
    def lathe(self,p,profile,mat,n=24,cap=True,smooth=True):
        x,y,z=p
        circle=[(cos(i*tau/n),sin(i*tau/n)) for i in range(n)]
        verts=[(x+r*c,y+r*s,z+h) for r,h in profile for c,s in circle]
        faces=[]
        for j in range(len(profile)-1):
            a=j*n
            faces.extend([(a+i,a+(i+1)%n,a+(i+1)%n+n,a+i+n) for i in range(n)])
        if cap:
            faces.extend([tuple(reversed(range(n))),tuple(range(len(verts)-n,len(verts)))])
        self.add(verts,faces,mat,smooth)
        if cap:self.smooth[-2:]=[False,False]
    def cyl(self,p,r,h,mat,n=24,r2=None,smooth=True):
        self.lathe(p,[(r,-h/2),(r2 if r2!=None else r,h/2)],mat,n,smooth=smooth)
    def line(self,a,b,r,mat,n=8,r2=None):
        v=V(b)-V(a)
        if v.length<.00001:return
        self.tr(Matrix.Translation(a)@v.to_track_quat('Z','Y').to_matrix().to_4x4()).lathe((0,0,0),[(r,0),(r if r2 is None else r2,v.length)],mat,n)
    def beam(self,a,b,w,h,mat,bev=0):
        v=V(b)-V(a)
        if v.length>.0001:
            self.tr(Matrix.Translation((V(a)+V(b))/2)@v.to_track_quat('Z','Y').to_matrix().to_4x4()).b((0,0,0),(w,h,v.length),mat,bev)
    def ball(self,p,r,mat,n=14,k=9):
        x,y,z=p
        a,b,c=(r,r,r) if type(r) in (int,float) else r
        self.tr(Matrix.Translation(p) @ Matrix.Diagonal((a,b,c,1))).lathe((0,0,0),
                   [(max(.0001,sin(pi*j/k)),-cos(pi*j/k)) for j in range(k+1)],mat,n,False)
    def tor(self,p,r,minor,mat,n=36,k=8,plane='xy'):
        # Ring on XY by default, XZ for wall ornament.
        q=self.at(*p,rx=pi/2 if plane=='xz' else 0)
        q.lathe((0,0,0),[(r+minor*cos(i*tau/k),minor*sin(i*tau/k)) for i in range(k+1)],mat,n,False)
    def band(self,p,inner,outer,depth,mat,start=0,end=pi,n=36,plane='xz'):
        q=self.at(*p,rx=pi/2 if plane=='xz' else 0)
        v=[]; f=[]
        for j in range(n+1):
            theta=start+j*(end-start)/n
            for r,h in [(inner,-depth*.5),(outer,-depth*.5),(outer,depth*.5),(inner,depth*.5)]:
                v.append((r*cos(theta),r*sin(theta),h))
            if j<n:
                for i in range(4):
                    a=j*4+i;b=j*4+(i+1)%4
                    f.append((a,b,b+4,a+4))
        if end-start<tau-.0001:
            f.extend([(3,2,1,0),tuple(range(n*4,n*4+4))])
        q.add(v,[tuple(reversed(face)) for face in f],mat)
    def sweep(self,pts,r,mat,n=7):
        if len(pts)<2:return
        pts=list(map(V,pts))
        v=[];f=[]
        axis=None
        for j,pt in enumerate(pts):
            t=(pts[min(len(pts)-1,j+1)]-pts[max(0,j-1)]).normalized()
            if axis is None:axis=t.orthogonal().normalized()
            axis=(axis-t*t.dot(axis)).normalized()
            other=t.cross(axis)
            rr=r(j/(len(pts)-1)) if callable(r) else r
            for i in range(n):
                v.append(pt+rr*(cos(i*tau/n)*axis+sin(i*tau/n)*other))
                if j>0:
                    a=(j-1)*n+i;b=(j-1)*n+(i+1)%n
                    f.append((a,b,b+n,a+n))
        self.add(v,f,mat,True)
    def bez(self,pts,r,mat,n=6,steps=14):
        a,b,c,d=map(V,pts)
        self.sweep([a*(1-t)**3+3*t*(1-t)**2*b+3*t*t*(1-t)*c+t**3*d for t in [j/steps for j in range(steps+1)]],r,mat,n)
    def grid(self,fun,nu,nv,mat,sm=True):
        v=[fun(i/nu,j/nv) for j in range(nv+1) for i in range(nu+1)]
        s=nu+1
        f=[(i,i+1,i+s+1,i+s) for j in range(nv) for i in range(j*s,j*s+nu)]
        self.add(v,f,mat,sm)
    def prism(self,outline,lo,hi,mat,plane='xy'):
        # counter-clockwise outline
        n=len(outline)
        v=[(x,y,z) if plane=='xy' else (x,-z,y) for z in (lo,hi) for x,y in outline]
        f=[tuple(reversed(range(n))),tuple(range(n,n*2))]
        f.extend((i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n))
        self.add(v,f,mat)
    def mesh(self,name):
        me=bpy.data.meshes.new(name)
        me.from_pydata(self.v,[],self.f)
        lookup={k:i for i,k in enumerate(dict.fromkeys(self.mats))}
        for key in lookup:me.materials.append(MATS[key])
        if len(lookup)>1:me.polygons.foreach_set('material_index',[lookup[k] for k in self.mats])
        me.polygons.foreach_set('use_smooth',self.smooth)
        me.update()
        return me
    def finish(self,name,col,mat=I,parent=None):
        if self.v:return obj(name,self.mesh(name),col,mat,parent)
def instance(name,build,col,transform=I,parent=None,label=None):
    if name not in TOPO:
        g=Geo();build(g)
        TOPO[name]=g.mesh(name)
    return obj(label or name,TOPO[name],col,transform,parent)
def key(obj,prop,keys):
    for frame,value in keys:
        setattr(obj,prop,value)
        obj.keyframe_insert(data_path=prop,frame=frame)
def hinge(name,col,origin,rz,delta,frames):
    base=block(name,col,pose(*origin,rz=rz))
    key(base,'rotation_euler',[(frames[0],(0,0,rz)),(frames[1],(0,0,rz+delta))])
    return base
def light(name,loc,energy,color,size,col='07 · Light',target=None,rect=None,spot=None):
    kind='SPOT' if spot else ('AREA' if target else 'POINT')
    data=bpy.data.lights.new(name,kind)
    ob=obj(name,data,col,Matrix.Translation(loc))
    data.energy=energy;data.color=color
    if kind=='AREA':
        data.shape='RECTANGLE' if rect else 'DISK'
        data.size=size
        if rect:data.size_y=rect
    else:data.shadow_soft_size=size
    if target:ob.rotation_euler=(V(target)-V(loc)).to_track_quat('-Z','Y').to_euler()
    if spot:data.spot_size=radians(spot);data.spot_blend=.72
    return ob

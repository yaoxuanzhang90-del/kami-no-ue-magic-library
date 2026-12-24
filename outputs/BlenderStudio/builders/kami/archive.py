"""Shared editions, with raised split spines, leather boards and signature foil.
The row origins and O(1) transforms remain editable in the spreadsheet."""
from geo import *
from surface import BOOKCOL
rng=random.Random(1639)
class Catalogue:
    def __init__(self):
        self.cases=defaultdict(list)
        self.count=0
        self.types=None
    def volumes(self):
        self.types=bpy.data.collections.new('MASTERS   |   20 case bindings')
        for j in range(len(BOOKCOL)):
            g=Geo()
            skin='hide'+str(j)
            for side in (-1,1):g.b((.0285*side,.006,.165),(.005,.218,.33),skin,.0012)
            g.b((0,.014,.165),(.052,.188,.315),'paper',.0018)
            # convex strip, spine width 62 mm, dates stamped on leather
            g.b((0,-.091,.165),(.061,.026,.329),skin,.0021)
            n=len(g.v)
            def spine(u,v):
                t=(u-.5)*2
                return .031*t,-.104-(.008+.0018*sin(pi*(j+1)/21))*(1-t*t),.33*v
            g.grid(spine,6,1,'stamp'+str(j),True)
            # wrap the curved hinge at top and toe
            for z in (.00035,.32965):
                g.face([(spine(p/6,0)[0],spine(p/6,0)[1],z) for p in range(7)],skin)
            for z in ([.021,.078,.211,.282,.309] if j%4 else [.023,.095,.203,.305]):
                g.sweep([(spine(p/6,0)[0],spine(p/6,0)[1],z+(j%5-2)*.001) for p in range(7)],.00155,'brass' if j%3 else skin,4)
            binding=g.finish('Binding · %02d'%j,self.types)
            uv=binding.data.uv_layers.new(name='Foil die')
            uv.data.foreach_set('uv',[k for face in g.f for i in face for k in
              (((j%8+(.018+.964*((i-n)%7)/6))/8,.007+.986*((i-n)//7)) if n<=i<n+14 else (0,0))])
    def instancer(self):
        self.volumes()
        t=bpy.data.node_groups.new('LIB    /    Reversible shelf assembly','GeometryNodeTree')
        t.interface.new_socket(name='Rows',in_out='INPUT',socket_type='NodeSocketGeometry')
        t.interface.new_socket(name='Bindings',in_out='OUTPUT',socket_type='NodeSocketGeometry')
        def node(typ,x,y):
            q=t.nodes.new(typ);q.location=x,y
            return q
        gi=node('NodeGroupInput',-740,280)
        go=node('NodeGroupOutput',390,190)
        src=node('GeometryNodeCollectionInfo',-740,80)
        src.inputs['Collection'].default_value=self.types
        src.inputs['Separate Children'].default_value=True
        src.inputs['Reset Children'].default_value=True
        pick=node('GeometryNodeInstanceOnPoints',70,235)
        pick.inputs['Pick Instance'].default_value=True
        t.links.new(gi.outputs[0],pick.inputs[0]);t.links.new(src.outputs[0],pick.inputs['Instance'])
        t.links.new(pick.outputs[0],go.inputs[0])
        for i,(name,kind,inp) in enumerate([('edition','INT','Instance Index'),('inclination','FLOAT_VECTOR','Rotation'),('trim','FLOAT_VECTOR','Scale')]):
            q=node('GeometryNodeInputNamedAttribute',-470,90-175*i)
            q.data_type=kind;q.inputs[0].default_value=name
            o=q.outputs['Attribute']
            if i==1:
                conv=node('FunctionNodeEulerToRotation',-205,-100)
                t.links.new(o,conv.inputs[0]);o=conv.outputs[0]
            t.links.new(o,pick.inputs[inp])
        self.tree=t
    def row(self,col,m,width,height,parent=None,contrast=False,recess=.0):
        # X along the shelf. Origin = back-to-front centre & bottom. Individual loose end books lean.
        k=(col,parent)
        x=-width/2+.009
        def add(index,x,dep,h,th,lean=0):
            depth=.215*rng.uniform(.89,1.16)*(height/.38)**.44
            transform=m@pose(x,dep+.4*(depth-.215)+recess,abs(lean)*th*.5,ry=lean,rz=rng.uniform(-.014,.014))
            self.cases[k].append((transform.translation[:],transform.to_euler()[:],(th/.062,depth/.227,h/.33),index))
            self.count+=1
        while x < width/2-.031:
            j=rng.randrange(20)
            if not contrast and j in (11,12,13) and rng.random()<.64:j=rng.choice((0,1,2,4,9,17))
            h=height*rng.uniform(.666,.958);th=h*rng.uniform(.13,.244)
            dep=rng.uniform(-.048,.023)
            seq=rng.randint(2,10) if rng.random()<.76 else 1
            gap=rng.uniform(.0012,.0039)
            for i in range(seq):
                if x+th>width*.5:break
                add(j,x+th/2,dep+rng.uniform(-.008,.008),h*rng.uniform(.985,1.008),th)
                x+=th+gap
            if x+th>width/2:break
            if rng.random()<.087 and width/2-x>th+.13:
                tilt=rng.uniform(.11,.28)
                add(rng.randrange(20),x+th/2,dep,h*.91,th,tilt)
                x+=th+gap+sin(tilt)*h*.94
            if rng.random()<.095:x+=rng.uniform(.009,.065)
    def finish(self):
        self.instancer()
        for (c,parent),items in self.cases.items():
            if not items:continue
            name='CAT  /  %05d volumes  ·  '%len(items)+(parent.name if parent else c.split('|')[-1].strip())
            mesh=bpy.data.meshes.new(name)
            mesh.from_pydata([p[0] for p in items],[],[])
            for i,key in enumerate(['inclination','trim','edition']):
                a=mesh.attributes.new(key,'INT' if i==2 else 'FLOAT_VECTOR','POINT')
                if i==2:a.data.foreach_set('value',[p[3] for p in items])
                else:a.data.foreach_set('vector',[v for p in items for v in p[1+i]])
            o=obj(name,mesh,c,I,parent)
            o.modifiers.new('Shared bindings','NODES').node_group=self.tree
            o['volumes']=len(items)
        S['catalogue_count']=self.count
        print('CATALOGUE',self.count,'books',len(self.cases),'collections',flush=True)
catalog=Catalogue()

def panel(g,x,y,z,w,h,wood='oak2',rail='oak',brass=False,b=.035):
    g.b((x,y,z),(w,.033,h),'dark',.005)
    g.b((x,y-.014,z),(w-2*b,.04,h-2*b),wood,.012)
    for j in (-1,1):
        g.b((x+j*(w/2-b/2),y-.022,z),(b,.045,h),rail,.006)
        g.b((x,y-.022,z+j*(h/2-b/2)),(w,.045,b),rail,.006)
        if brass:
            g.b((x+j*(w/2-b),y-.046,z),(.006,.012,h-2*b),'brass',.001)
            g.b((x,y-.046,z+j*(h/2-b)),(w-2*b,.012,.006),'brass',.001)

def cabinet(col,mat,width,height,rows,*,lower=.25,lanes=1,parent=None,decor=False,summary=False,contrast=False):
    # Origin at the front edges, timber behind +Y. Books face outward.
    name='Bay  ·  '+str((round(width,6),height,rows,lower,lanes,decor,summary))
    def build(g):
        g.b((0,.355,height*.5),(width,.076,height),'dark')
        for i in range(lanes+1):
            x=width*(i/lanes-.5)
            g.b((x,.152,height*.5),(.058,.37,height),'oak',.006)
            g.b((x,-.028,height*.5),(.082,.072,height),'walnut',.008)
            if decor:g.b((x,-.063,height*.5),(.011,.012,height),'bronze',.003)
        for z,w,h,m in [(.077,.08,.154,'oak'),(.16,.051,.036,'oak2'),(height-.046,.058,.086,'oak2'),(height,.092,.044,'oak')]:
            g.b((0,.16-w/2,z),(width+.1,.39+w,h),m,.011)
        if lower>.38:
            g.b((0,.058,lower*.5),(width,.077,lower),'oak')
            for i in range(lanes*2):panel(g,width*((i+.5)/(lanes*2)-.5),-.01,lower/2+.044,width/(lanes*2)-.075,lower-.263,brass=decor)
        step=(height-lower-.11)/rows
        for j in range(rows+1):
            z=lower+j*step
            g.b((0,.161,z-.022),(width,.354,.044),'oak2',.004)
            g.b((0,-.022,z-.019),(width+.03,.042,.032),'walnut',.004)
            if decor:g.b((0,-.043,z-.034),(width+.03,.009,.005),'brass')
    instance(name,build,col,mat,parent,'Library bay   /   %d tiers'%rows)
    step=(height-lower-.11)/rows
    for i in range(lanes):
        x=width*((i+.5)/lanes-.5)
        for j in range(rows):catalog.row(col,mat@pose(x,.133,lower+j*step+.0008),width/lanes-.074,step-.047,parent,contrast)

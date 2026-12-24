"""Bound signatures, engraved covers, loose vellum and a restrained atmospheric rig."""
from ornament import *
from surface import uvmesh
from shell import FX

def print_layer(key,name,col,m,material,create,parent=None):
    """A single shared UV shell, individual replaceable inks via object material slots."""
    if key not in TOPO:
        ob=create()
        TOPO[key]=ob.data
        ob.data.name=key
    else:ob=obj(name,TOPO[key],col,m,parent)
    ob.material_slots[0].link='OBJECT'
    ob.material_slots[0].material=MATS[material]
    return ob

def sheet(name,col,m,w,d,shape,kind,parent=None,nu=30,nv=18):
    verts=[];uv=[];faces=[]
    for j in range(nv+1):
        for i in range(nu+1):
            u=i/nu;v=j/nv
            uv.append((u,v))
            verts.append(shape(u,v,w,d))
            if j>0 and i>0:
                k=len(verts)-1
                faces.append((k-nu-2,k-nu-1,k,k-1))
    return uvmesh(name,col,verts,faces,uv,kind,m,parent,True)
def archivebind(g,color):
    cover='gem'+str(color)
    for s in [-1,1]:
        g.b((0,0,.043+.038*s),(.322,.456,.01),cover,.003)
        for y in (-.182,-.117,.098,.179):
            g.at(-.153,y,.043,rx=pi/2).cyl((0,0,0),.044,.008,'gold',18)
    g.at(-.146,0,.043,rx=pi/2).cyl((0,0,0),.042,.454,cover,24)
    g.b((0,.003,.043),(.295,.425,.066),'paper',.0012)
    for k in range(10):
        g.b((0,.004,.015+k*.00596),(.296+.0008*cos(k*9),.426+.0013*sin(k),.0011),'paper')
    for sign in [-1,1]:
        for y in (.218,-.218):
            g.b((sign*.148,y,.085),(.024,.012,.006),'brass',.0011)
            g.ball((sign*.146,y,.087),(.0046,.0046,.0028),'gold',10,6)
def round_spine(col,m,j,parent):
    verts=[];uv=[];faces=[]
    for row in range(2):
        for i in range(25):
            a=(i/24-.5)*3.037
            verts.append((-.146-.0426*cos(a),.448*(row-.5),.043+.0426*sin(a)))
            uv.append(((3.015+.971*i/24)/8,.008+.984*row))
            if row and i>0:faces.append((i-1,i,i+25,i+24))
    return uvmesh('Binding · blind stamp',col,verts,faces,uv,'hero_spine'+str(j),m,parent,True)
def jewel(col,m,j,size=1,parent=None):
    mat=dimensional(m,size)
    ob=instance('Gem / boards & gilt bands',lambda g:archivebind(g,0),col,mat,parent,'Gem %d / boards & gilt bands'%(j+1))
    ob.material_slots[0].link='OBJECT'
    ob.material_slots[0].material=MATS['gem'+str(j)]
    print_layer('Bindings / blind stamp','Volume %02d · spine'%(j+1),col,mat,'hero_spine'+str(j),lambda:round_spine(col,mat,j,parent),parent)
    top=mat@pose(0,0,.08634)
    name='Gem %d / foil'%(j+1)
    print_layer('Bindings / cover plate',name,col,top,'foil'+str(j),
        lambda:proofrect(name,col,top,.317,.451,'foil'+str(j),parent=parent),parent)
def openbook(col,m,size=1,lit=False,number=0,cover='leather',ribbon=True):
    m=dimensional(m,size)
    def form(u,v,w,d,sign=1,k=1):
        a=u if sign>0 else 1-u
        curl=sin(v*pi+.4+sign*.2)*.0027*a
        hump=(.047+.005*sign)*sin(pi*a)**.76+.013*sin(tau*a+.35)*sin(pi*a)-.023*a
        return ((w*a*(.964+.036*k)+.004)*sign+sign*.002*sin(pi*v), (v-.5)*d+curl,.016+k*(.057+hump+curl)+.004*a*a*(1-v)**4+.0004*sin(19*a*pi)*sin(v*5))
    def body(g):
        for sg in (-1,1):
            g.b((.171*sg,0,.009),(.333,.476,.016),cover,.0031)
            g.b((sg*.322,0,.018),(.006,.46,.004),'brass',.0005)
            for end in (-1,1):g.b((sg*.176,.226*end,.018),(.29,.008,.004),'brass')
            for j in range(16):
                k=(j+1)/16
                # individual signatures with a small irregular fore edge
                extent=.317+.0028*sin(j*54.93)
                mat='paper' if j not in (3,8,10,14) else 'deckle'
                for v in (0,1):
                    def side(a,t):
                        x,y,z=form(a,v,extent,.445+.002*sin(j),sg,k-.0625*(1-t))
                        return x,y-.00024*sin(t*pi)*(1 if v else -1),z
                    g.grid(side,23,2,mat)
                g.grid(lambda a,t:form((sg+1)/2,a,extent,.445,sg,k-.0625*(1-t)),5,1,mat)
                if j in (7,11,14,15):
                    g.grid(lambda a,b:form(a,b,extent,.445,sg,k-.008),23,6,mat)
        g.at(rx=pi/2).lathe((0,.023,0),[(.021,-.236),(.0235,-.231),(.021,.23),(.022,.236)],cover,16)
        for y in (-.216,-.165,.148,.207):g.at(0,y,.022,rx=pi/2).cyl((0,0,0),.025,.009,'brass')
        if ribbon:
            g.grid(lambda u,v:(.229+.017*u-.039*v+.01*sin(v*6),-.019-.285*v,
                       .044*(1-(1+math.tanh((v-.74)*19))*.5)+.008+.004*sin(v*11.2)),4,42,'wine')
    instance('Open / '+cover+(' · tied' if ribbon else ' · free'),body,col,m)
    for i,sign in enumerate((-1,1)):
        kind=('lit' if lit else 'leaf')+str((number+i)%4)
        name='Writing • illuminated' if lit else 'Letterpress'
        print_layer('Signatures / '+str(i),name,col,m,kind,
            lambda:sheet(name,col,m,.32,.449,lambda u,v,w,d:form(u,v,w,d,sign,1.028),kind,nu=56,nv=23))
def levitate(col,m,j,frame=850,size=.33,sway=.027,period=9.5,turn=True,glow=True):
    # k contains frame-relative keyframes. Object space axes stay visible, volumes stay editable.
    def shape(u,v,w,d):
        a=u-.5;b=v-.5
        return (a*w+.128*w*b*b, b*d,w*(.57*a*a-.84*b*b+.67*a*b+.021*sin(6.34*a+v*3+j)))
    obj0=sheet('Vellum / %02d · '%(j+1)+col.split('|')[-1],FX,m,size,size*1.413,shape,('lit' if glow else 'leaf')+str(j%4),nu=17,nv=22)
    p=m.translation.copy();r=m.to_euler()
    loc=[];rot=[]
    for n in range(-180,2240,18):
        t=(n-frame)/24
        phase=t*tau/period
        loc.append((n,p+V((sway*.45*sin(phase),sway*.32*sin(phase*1.23),sway*1.37*sin(phase+j)))))
        rot.append((n,(r[0]+.068*sin(phase),r[1]+.062*cos(phase+j),r[2]+(t*radians(3+j%3)*(-1 if j%2 else 1) if turn else .12*sin(phase)))))
    key(obj0,'location',loc);key(obj0,'rotation_euler',rot)
    return obj0
def particles(m,w,d,h,count,seed,rad=.002,animate=True):
    rng=random.Random(seed)
    g=Geo()
    for i in range(count):
        pos=(w*rng.uniform(-.5,.5),d*rng.uniform(-.5,.5),h*rng.uniform(-.5,.5))
        size=rad*rng.uniform(.34,1.17)
        mat='dustGold' if rng.random()<.125 else 'dust'
        g.at(*pos).add([(0,0,size),(0,0,-size),(-size,0,0),(0,size,0),(size,0,0),(0,-size,0)],
                      [(0,3,2),(0,4,3),(0,5,4),(0,2,5),(1,2,3),(1,3,4),(1,4,5),(1,5,2)],mat,True)
    o=g.finish('Dust / %04d'%seed,FX,m)
    if animate:
        pos0=m.translation
        key(o,'location',[(f,pos0+V((.16*sin(f*.008+seed),.132*cos(f*.01),.23*sin(f*.005+seed)))) for f in range(-100,2230,60)])
    o.visible_shadow=False
    return o


def china(g):
    # bone china with a turned foot, gold rim and C handle
    g.lathe((0,0,0),[(.049,0),(.054,.003),(.055,.005),(.087,.009),(.102,.018),(.104,.021),
             (.1,.024),(.089,.018),(.071,.014),(.036,.011),(.001,.011)],'pearl',50,False)
    g.tor((0,0,.022),.101,.0017,'gold',48,6)
    g.tor((0,0,.0155),.077,.00087,'gold',48,6)
    g.lathe((0,0,.011),[(.026,0),(.03,.003),(.03,.009),(.025,.012),(.029,.016),(.041,.021),(.049,.033),(.054,.045),
                   (.058,.061),(.062,.079),(.061,.08),(.059,.081),(.056,.061),(.053,.047),(.048,.035),(.031,.02),(.002,.017)],'pearl',48)
    for z,r,k in [(.091,.061,.0019),(.082,.059,.00086),(.079,.058,.00058),(.016,.028,.0011)]:
        g.tor((0,0,z),r,k,'gold',45,6)
    for j in range(24):
        a=j*tau/24
        q=g.at(rz=a)
        q.bez([(.0581,0,.079),(.058,.007,.071),(.056,.006,.065),(.056,.009,.069)],.00065,'brass',4,5)
        q.ball((.0569,0,.07),(.00087,.0014,.0024),'brass',6,4)
    g.bez([(.058,0,.078),(.112,0,.113),(.081,0,.035),(.044,0,.038)],lambda t:.004+.003*sin(t*pi),'pearl',10,21)
    g.bez([(.058,0,.082),(.12,0,.121),(.085,0,.033),(.044,0,.034)],.0012,'gold',6,17)
    g.cyl((0,0,.073),.056,.004,'tea',42)
    g.tor((0,0,.075),.0555,.0012,'tea',36,6)
def cup(col,m,scale=1):
    return instance('Limoges / Darjeeling',china,col,dimensional(m,scale))
def make_flask(g):
    g.lathe((0,0,0),[(.052,.002),(.061,.008),(.076,.028),(.078,.09),(.073,.11),(.036,.123),(.033,.139),
               (.044,.141),(.045,.155),(.041,.161),(.032,.161),(.028,.151),(.028,.12),(.062,.102),
               (.065,.077),(.063,.026),(.061,.018)],'bottle',14,True,False)
    g.lathe((0,0,.013),[(.051,.003),(.061,.017),(.062,.071),(.061,.08)],'ink',14,True,False)
    for z,r in [(.012,.06),(.104,.07),(.115,.055),(.15,.044)]:g.tor((0,0,z),r,.0027,'silver',21,6)
    g.tor((0,0,.125),.037,.006,'gold',20,6)
    for j in range(14):
        q=g.at(rz=j*tau/14)
        q.add([(.076,0,.035),(.081,.016,.074),(.078,0,.102),(.081,-.016,.074),(.087,0,.071)],
              [(0,1,4),(1,2,4),(2,3,4),(3,0,4)],'bottle')
def plume(g):
    def rachis(t):
        return (.092*t*t+.099*t,.034*t*t,.5*t)
    g.sweep([rachis(i/24) for i in range(25)],lambda t:.0059*(1-t*.83),'paper',8)
    rng=random.Random(111)
    for s in (-1,1):
        for i in range(73):
            begin=.253+i*.00966
            end=begin+.0132
            ratio=1. if i not in (4,5,16,37,39,52) else rng.uniform(.51,.74)
            def barb(u,v):
                t=begin+v*(end-begin)
                length=sin(pi*(t-.25)/.752)**.68
                width=(.064 if s>0 else .048)*length*ratio
                a,b,c=rachis(t)
                return a+u*width*(s+.55),b+.012*u*u+.0018*u*sin(i*.38),c+u*width*(.91-.56*s)
            g.grid(barb,5,1,'feather')
def quill(col,m,scale=1,flutter=True):
    a=dimensional(m,scale)
    instance('Glass / ink',make_flask,col,a)
    feather=instance('Goose quill / 146 barbs',plume,col,a@pose(-.011,0,.057,ry=.04))
    if flutter:
        r=feather.rotation_euler.copy()
        key(feather,'rotation_euler',[(f,(r.x+.009*sin(f/27),r.y+.012*sin(f/33),r.z+.016*cos(f/25))) for f in range(-40,2120,12)])
def silverpot(g):
    g.lathe((0,0,0),[(.085,0),(.098,.011),(.102,.017),(.082,.029),(.106,.043),(.127,.081),(.133,.125),
             (.126,.17),(.092,.209),(.077,.216),(.067,.223),(.086,.228),(.091,.241),(.084,.246),
             (.083,.25),(.066,.259),(.045,.274),(.023,.28)],'silver',42)
    for z,r in [(.013,.098),(.058,.116),(.192,.111),(.229,.089),(.246,.089)]:g.tor((0,0,z),r,.003,'brass',36)
    g.ball((0,0,.293),.023,'gold',14,8)
    g.bez([(-.087,0,.075),(-.207,-.003,.055),(-.171,0,.236),(-.259,0,.227)],lambda t:.053-.038*t,'silver',16,22)
    g.bez([(.079,0,.202),(.25,0,.292),(.235,0,.047),(.103,0,.062)],.017,'dark',12,22)
def mist(xyz,dims,kind='air'):
    g=Geo()
    g.b((0,0,0),dims,kind)
    o=g.finish('Mist / '+kind,FX,pose(*xyz))
    o.display_type='WIRE';o.hide_select=True
    return o

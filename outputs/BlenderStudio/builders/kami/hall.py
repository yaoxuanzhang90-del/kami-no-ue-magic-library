"""Central library. The western door, rose and book bays leave full depth clearances."""
from shell import *
from furniture import *
from archive import cabinet

def glasswork(g):
    R=random.Random(115)
    def point(a,r,y=0):
        return (r*cos(a),y,r*sin(a))
    # The central oculus and twelve leaded gores are glazed separately.
    for i in range(12):
        a=i*tau/12
        for k in range(14):
            r=.354+k*.085
            for b in range(6):
                c=a+(b-3)*tau/72
                def pane(x,y):
                    rr=r+x*.085
                    return point(c+y*tau/72+.021*sin((k+x)*1.97+i)*sin(pi*(b+y)/6),rr)
                v=[pane(0,0),pane(1,0),pane(1,1),pane(0,1)]
                if k<7:choices=[1,0,2,7,2,5,0,7,0,6,0,1,7,3]
                elif k>11:choices=[1,4,3,4,6,0,2,7,4,1,5]
                else:choices=[0,1,7,3,2,4,8,2,1,1,1,5]
                if b in (0,5) and k in (1,2,3,4,5,8,9,12,13):choices=[0,3,4,1]
                for j in (0,1):
                    g.face([v[j],v[j+1],v[3 if j==0 else 3]],'pane'+str(R.choice(choices)))
                for p,q in ((0,1),(0,3),(1,3)):g.line(v[p],v[q],.005 if p!=1 else .0034,'bronze',4)
        # Three-lobed florets, rounded winter blooms and fillets of gold.
        q=g.at(0,-.034,0,ry=-a)
        for x,r,y in [(1.286,.117,-.009),(1.131,.09,-.104),(1.131,.09,.104)]:
            q.tor((x,-.014,y),r,.017,'bronze',22,6,'xz')
            q.tor((x,-.022,y),r*.78,.008,'gold',18,5,'xz')
        q.tor((1.216,-.037,0),.055,.011,'brass',16,5,'xz')
        q.ball((1.216,-.02,0),(.047,.012,.047),'pane4',14,6)
        # Broad dark paired ribs form the individual lancets.
        for s in (-1,1):
            q.bez([(.35,0,s*.083),(.758,0,s*.175),(1.337,0,s*.624),(1.548,0,0)],lambda t:.042-.011*sin(pi*t),'dark',9,29)
            q.bez([(.351,-.042,s*.086),(.752,-.034,s*.178),(1.332,-.034,s*.62),(1.542,-.038,0)],.006,'brass',5,24)
            q.bez([(.423,0,s*.079),(.873,0,s*.238),(1.094,0,s*.107),(1.201,0,0)],.013,'bronze',6,16)
        # Quatrefoil oculus inside the rose
        for k in range(4):
            r0=k*.09
            for b in range(3):
                a0=a+(b-1.5)*tau/36
                v=[point(a0,r0),point(a0,r0+.091),point(a0+tau/36,r0+.091),point(a0+tau/36,r0)]
                g.face(v,'pane'+str(R.choice([7,0,1,7,5,3,4,2])))
                g.line(v[0],v[1],.004,'bronze',4)
    for j in range(4):
        q=g.at(0,-.054,0,ry=-pi*j/2)
        q.tor((.155,0,0),.135,.017,'bronze',32,6,'xz')
    for r,th,y,mat in [(.088,.025,-.065,'bronze'),(.351,.053,-.04,'dark'),(.317,.009,-.083,'brass'),(.39,.011,-.08,'brass'),
                         (1.533,.075,-.016,'oak'),(1.596,.061,-.071,'bronze'),(1.476,.014,-.08,'gold')]:
        g.tor((0,y,0),r,th,mat,96,9,'xz')
def apse():
    g=Geo()
    q=g.at(0,34.61,4.16)
    # Timber-faced apse with a continuous open rose.
    for r1,r2,y,d,mat in [(1.61,1.88,-.021,.122,'oak'),(1.86,2.297,-.073,.16,'oak2'),
                           (1.966,2.016,-.18,.134,'dark'),(2.019,2.132,-.23,.167,'walnut')]:
        q.band((0,y,0),r1,r2,d,mat,0,tau if r2<1.91 else pi,92)
    for r,y,mr,mat in [(1.63,-.094,.065,'walnut'),(1.74,-.08,.043,'oak2'),(1.806,-.066,.023,'brass')]:
        q.tor((0,y,0),r,mr,mat,92,9,'xz')
    for s in (-1,1):
        # narrow infill strips outside the circular opening
        t=g.at(x=s*2.402,y=34.43)
        pier(t,6.49,.381)
        for z,w,h in [(2.32,.67,3.52),(.59,.64,1.06)]:
            panel(g,s*2.076,34.506,z,w,h,'oak2','walnut',b=.075)
        for k in range(3):
            c=g.at(x=s*(1.7+.068*k),y=34.372,z=4.16)
            c.b((0,0,-1.6),(.075,.192,3.2),('walnut','dark','oak2')[k],.009)
            c.b((0,0,-.08),(.126,.274,.14),'walnut',.012)
        g.b((s*3.981,34.468,3.368),(3.106,.135,6.74),'oak')
        cabinet(HA,pose(s*3.85,33.965,0),2.21,4.65,9,lower=.78,lanes=2,decor=True)
        panel(g,s*3.85,34.156,5.54,2.15,1.452,'oak2','walnut',b=.093)
        for z,hh in [(4.78,.148),(6.46,.28)]:g.b((s*3.85,34.23,z),(2.72,.58,hh),'oak',.015)
        # panels stop at the arch. They never sit across the glass.
        for i in range(80):
            a=i*pi/160;b=(i+1)*pi/160
            x1=1.815*cos(a);x2=1.815*cos(b)
            x=(x1+x2)*s/2
            for top in [False,True]:
                z=4.16+(-1 if not top else 1)*1.785*sin(b)
                if top:g.b((x,34.528,(z+6.88)/2),(x1-x2+.00026,.109,6.88-z),'oak2')
                else:g.b((x,34.528,z/2),(x1-x2+.00026,.109,z),'oak2')
        g.b((s*2.072,34.534,3.42),(.58,.12,6.84),'oak')
        for j in range(2):panel(g,s*(.419+j*.82),34.351,.79,.78,1.17)
    g.b((0,34.377,1.462),(3.71,.205,.093),'walnut',.011)
    g.b((0,34.445,.79),(3.66,.084,1.58),'oak')
    g.b((0,34.402,6.577),(10.94,.41,.31),'oak',.013)
    g.finish('Apse / circular reveal',HA)
    instance('Rosace  ·  12 lancets and hand-cut glass',glasswork,HA,pose(0,34.71,4.16))

def stacks():
    # mirrored long walls with the western arch occupying exactly one bay
    for s in (-1,1):
        angle=-pi/2*s
        def side(y):return pose(s*5.23,y,0,rz=angle)
        g=Geo()
        bounds=[14.79,17.87,20.94,24.02,27.1,28.52,31.88,34.27]
        for i,y in enumerate(bounds):
            instance('Fluted columns / main',lambda q:pier(q,6.425,.428),HA,side(y))
            if i in (1,2,3,4,6):lamp(HA,side(y)@pose(0,-.172,2.92),39,.91)
        for i,(a,b) in enumerate(zip(bounds,bounds[1:])):
            y=(a+b)/2
            T=side(y);t=g.tr(T)
            w=b-a
            t.b((0,.544,5.857),(w+.026,.17,1.998),'oak')
            if i==5 and s==-1:
                # Angled returns, actual passage from the front colonnade to the structural opening.
                opening(t.at(y=.12),-1.68,1.395,2.67,1.68,5.112,.3,'oak2','walnut')
                for j in (-1,1):
                    t.b((1.512*j,.88,1.495),(.11,1.264,2.99),'oak2')
                    panel(t.at(1.44*j,.91,0,rz=-pi/2*j),0,0,1.59,.921,2.326,brass=True)
                t.band((0,.895,2.67),1.403,1.52,1.42,'oak2')
                t.b((0,.157,5.35),(3.353,.22,1.57),'oak2')
                crest(t.at(0,.024,4.7),2.41,.856)
            else:
                cabinet(HA,T,w-.33,4.875,10,lower=.406,lanes=2 if w>2.08 else 1)
                t.b((0,.46,2.485),(w+.01,.098,4.95),'oak')
                if w>2:
                    instance('Heraldic arch  / %.2f'%w,lambda gg:pediment(gg,w-.21,1.32),HA,T@pose(0,0,4.91))
                else:panel(t,0,-.02,5.57,w-.34,1.292,brass=True)
                t.b((0,.206,.195),(w,.557,.39),'oak',.009)
            for z,dep,ht,m in [(6.193,.28,.191,'oak'),(6.317,.417,.089,'walnut'),(6.472,.544,.235,'oak2'),
                               (6.594,.62,.089,'oak'),(6.698,.76,.105,'walnut')]:
                t.b((0,.012,z),(w+.045,dep,ht),m,.015)
            for k in range(int(w/.12)):
                t.b((-w/2+.12*k+.06,-.291,6.392),(.081,.083,.126),'oak',.009)
        for y0 in (14.69,34.28):
            g.b((s*5.936,y0,3.4),(1.637,.37,6.82),'oak')
        g.finish('Crown & return / '+str(s),HA)
        cabinet(HA,pose(s*3.64,15.089,0,rz=pi),2.77,4.88,10,lanes=2)
        instance('Fluted columns / main',lambda q:pier(q,6.425,.428),HA,pose(1.92*s,14.869,0,rz=pi))
    ceiling(HA,pose(0,24.585,6.776),10.49,20.13,5,9)
    instance('Carved ceiling medallion',boss,HA,pose(0,27.21,6.512))
    fixture(HA,(0,27.21,4.717),6.447,8,1.056,33,pi/9)
    instance('Carved ceiling medallion',boss,HA,pose(0,17.98,6.512))
    fixture(HA,(0,17.98,5.288),6.447,6,.79,15,.32)


def furniture():
    rug(HA,pose(0,25.672,0),4.677,4.81)
    instance('Director · figured walnut desk',executive,HA,dimensional(pose(0,31.937,.003),.844,.975,.947))
    instance('Bergère · director',highback,HA,dimensional(pose(.006,33.147,.004),1.028,1.028,1.083))
    openbook(HA,pose(0,31.693,.963,rz=-.025),1.51,True)
    quill(HA,pose(-.918,31.767,.962,rz=3.11),1.012)
    for i in range(3):jewel(HA,pose(1.168,31.818,.954+i*.0879,rz=-1.38+i*.114),[6,1,3][i],1.02)
    for ix in (-1,1):
        for j in (-1,1):
            instance('Caramel leather armchair',chair,HA,dimensional(pose(ix*1.766,25.56+1.013*j,.013,rz=-ix*pi/2+ix*j*.159),1.124))
    instance('Reading table · rose',lambda g:table(g,1.213,2.7,.702),HA,pose(0,25.573,.013))
    for j,(x,y,z,a,b) in enumerate([(-.937,31.79,1.965,-.339,-.253),(-.472,32.01,2.406,-.242,.192),
                                 (.51,32.251,2.452,.346,-.274),(.992,31.992,1.92,.289,.116)]):
        levitate(HA,pose(x,y,z,rz=b,rx=1.02+.21*cos(j),ry=a),j,738,.405,.035,10+j,False)
def lamps():
    mist((0,24.5,3.37),(12.94,19.98,6.706))
    particles(pose(0,30.551,2.97),6.2,7.36,5.3,1441,126,.0034)
    particles(pose(0,24.18,3.31),9.87,13.29,5.86,1311,66,.00255)
    light('Rose • aureole',(0,35.279,4.314),635,HONEY,3.04,target=(-1.34,29.33,1.57))
    light('Through glass / low sun',(3.57,44.36,8.98),106000,rgb('ffdfa6'),.176,target=(-2.76,27.06,.42),spot=24.7).visible_glossy=False
    light('Luminous vellum',(.12,31.83,1.228),2.36,HONEY,.256)
    light('Desk • cool balance',(-2.33,30.097,2.541),54,COOL,2.15,target=(.07,32.072,1.15)).visible_glossy=False
    light('Fill • rose',(.034,19.67,4.448),233,rgb('ebeff6'),4.531,target=(0,26.68,2.968),rect=2.457)
    light('Bounce • crown',(.031,22.70,3.17),138,rgb('f1eae5'),4.2,target=(0,23,6.7),rect=4.4)
    # Parallel daylight cuts raking across the fine dust in front of the rose.
    for i,(origin,power,radius) in enumerate([((-.936,34.19,4.12),1221,6.31),((-.449,34.13,3.89),613,4.1),((.11,34.1,4.88),890,7.99),((.861,34.10,4.31),1703,14.5)]):
        target=V(origin)+V((-2.96,-8.783,-4.12))
        shaft=light('Rose · filtered daylight',origin,power*8.44,rgb('ffe0a4'),.142,target=target,spot=radius)
        shaft.data.spot_blend=.82
    light('Rose reflection',(0.28,33.764,3.66),132,rgb('ffdda9'),1.766,target=(-.318,31.939,1.015),rect=1.421)
    light('Rim • library',(.0,30.829,4.127),105,rgb('fff1d5'),4.4,target=(0,25.168,.093),rect=1.52)
    light('Fill • gallery',(.05,26.15,3.769),206,rgb('c3cff1'),3.742,target=(0,33.416,2.108),rect=2.361)
    for s in (-1,1):
        light('Oil bounce',(s*3.284,24.15,5.733),158,rgb('ffe8c7'),1.896,target=(s*4.878,24.273,2.263),rect=9.3)
        light('Bronze / side',(.394*s,26.255,3.729),96,rgb('fff1dd'),3.086,target=(s*4.978,24.651,1.583),rect=4.098)
def construct():
    apse();stacks();furniture();lamps()
    # An independent rolling ladder at the end bay, guided by a continuous rail.
    g=Geo()
    g.line((4.756,15.069,4.603),(4.756,28.315,4.603),.039,'brass',14)
    for y in (15.163,17.858,20.95,24.026,27.09,28.268):
        g.line((4.767,y,4.601),(5.231,y,4.601),.027,'bronze',9)
    g.finish('Ladder rail',HA)
    g=Geo()
    for j in (-1,1):
        g.beam((0,j*.295,.083),(.92,j*.295,4.942),.052,.082,'walnut',.011)
        for x,z in [(0,.084),(.82,4.648)]:g.at(x,j*.295,z,rx=pi/2).cyl((0,0,0),.079,.066,'brass',18)
    for i in range(15):
        z=.236+.292*i
        g.b((.186*(z-.084),0,z),(.121,.609,.047),'walnut',.005)
    g.finish('Rolling ladder',HA,pose(3.827,18.814,.001))

"""The pair of island parterres. All coordinates are in the garden grading plan."""
from shell import *
from surface import irregular,base
from ornament import dimensional
from garden import leaf,randball,bract
rnd=random.Random(451061)
grade=-.988
BED='01e  |   Rose walk · parterres'

def drip(g):
    # Cast limestone basin on an octagonal plinth, water sheets fall back inside it.
    for z,r,h in [(.035,1.25,.11),(.112,1.176,.057)]:
        g.cyl((0,0,z),r,h,'ashlar3',8,smooth=False)
    g.lathe((0,0,.07),[(1.05,0),(1.054,.094),(.96,.108),(.966,.306),(1.044,.344),(1.044,.405),(.919,.405),(.88,.382),(.864,.158),(.31,.121)],'ashlar1',80)
    g.cyl((0,0,.423),.89,.012,'Basin · water',96)
    for r,z,k in [(.977,.241,.019),(1.047,.455,.015),(.897,.495,.014),(.189,.728,.026)]:
        g.tor((0,0,z),r,k,'trim',68,8)
    for j in range(16):
        q=g.at(rz=j*tau/16)
        q.b((.975,0,.289),(.065,.049,.18),'ashlar2',.009)
    g.lathe((0,0,.361),[(.273,0),(.286,.08),(.241,.139),(.16,.213),(.143,.404),(.241,.486),(.391,.518),
                          (.517,.576),(.546,.641),(.53,.693),(.502,.693),(.451,.646),(.103,.62)],'ashlar2',64)
    g.cyl((0,0,1.045),.505,.009,'Basin · water',64)
    g.lathe((0,0,1.042),[(.109,0),(.141,.056),(.105,.142),(.048,.196),(.061,.237),(.017,.251)],'verdigris',32)
    for j in range(8):
        q=g.at(rz=j*tau/8)
        q.bez([(.04,0,1.275),(.131,0,1.499),(.218,0,1.418),(.318,0,1.043)],.009,'Clear jets',7,15)
        q.bez([(.515,0,1.049),(.639,0,1.083),(.702,0,.741),(.719,0,.427)],.012,'Clear jets',8,18)
        for i in range(2):
            q.tor((.719,0,.428),.047+i*.052,.004,'Clear jets',25,5)
    for j in range(8):
        a=j*tau/8
        q=g.at(rz=a)
        q.b((.898,0,.495),(.125,.073,.041),'ashlar1',.007)
        q.b((.34,0,.431),(.27,.013,.002),'Basin · water')

def florets(g,seed):
    r=random.Random(22+seed)
    cols=[['Madder pink','rose','Madder pink','Petal · shell'],['azure','hydrangea','Lilac','azure'],['Petal · shell','rose','pollen','Petal · shell']][seed%3]
    for j in range(49):
        a=j*2.399
        d=.374*sqrt(j/49)
        end=V((d*cos(a),d*sin(a),r.uniform(.29,.445)-d*.35))
        g.line((end.x*.61,end.y*.61,.013),end,.006,'fern',4,.0036)
        for i in range(5):
            leaf(g,end*(.3+i*.127),a+2.399*i,r.uniform(.09,.19),.047,r.uniform(-.24,.37),r.choice(['ivy','fern','spring','olivine']),.018)
        tint=r.choice(cols)
        for k in range(7):
            b=k*2.399
            n=V((cos(b)*.764,sin(b)*.764,.956-k*.092)).normalized()
            bract(g,end+.047*n,n,tint,r.random()*pi,r.uniform(.032,.049))
def boxarc(g,seed):
    r=random.Random(934+seed)
    # Closely clipped yew with individual shoots to break up the top edge.
    for j in range(7):
        f=(j/6-.5)*.545
        g.ball((f,0,.135),(.145,.179,.17),'ivy',8,5)
    for j in range(268):
        a=r.uniform(-1.66,1.66)
        pt=(r.uniform(-.31,.31),.166*sin(a),.156+.149*cos(a))
        leaf(g,pt,r.random()*tau,r.uniform(.039,.08),.023,r.uniform(.02,1.0),r.choice(['ivy','olivine','sage','fern','ivy']),.013)
def bench(g):
    for s in [-1,1]:
        q=g.at(s*.876,0,0)
        for d in (-1,1):
            q.bez([(0,d*.284,0),(0,d*.188,.272),(0,d*.113,.39),(0,d*.247,.477)],.032,'iron',7)
        q.bez([(0,.254,.435),(0,.372,.632),(0,.323,.862),(0,.437,.987)],.032,'iron',7)
        q.bez([(0,.359,.731),(0,-.311,.711),(0,-.357,.728),(0,-.202,.452)],.023,'iron',7)
        q.b((0,0,.416),(.065,.607,.065),'iron',.01)
    for i in range(6):g.b((0,-.238+.096*i,.475),(2.041,.089,.061),'oak2',.009)
    for i in range(4):g.at(0,.301+.027*i,.59+.112*i,rx=-.24).b((0,0,0),(2.039,.049,.097),'walnut',.009)

def construct():
    group(BED,group(EX))
    for title,col in [('Madder pink','dd5972'),('Petal · shell','fff0ce'),('Lilac','7865bf')]:
        irregular(title,col,.64,0,48,.00042,.14)
    t,b=irregular('Basin · water','436b63',.172,.26,15,.019,.14,coat=.42)
    t,b=base('Clear jets','b3dddf',.107,.022)
    b.inputs['Transmission Weight'].default_value=.948;b.inputs['IOR'].default_value=1.333
    # Change the planting positions of existing shrubs within the redesigned beds.
    for o in list(bpy.data.objects):
        if o.name.startswith('Stone pine'):
            x,y,z=o.location
            # Keep the glass conservatory clear of mature overhanging branches.
            if -13.5<x<-8 and -2.9<y<13:o.location.x-=2.382
            if -9<x<10 and 13.7<y<22:o.location.y+=4.21
        if o.name.startswith(('Hydrangea macrophyllia','Boxwood','Grass ·')):
            x,y,z=o.location
            r=sqrt((abs(x)-6.28)**2+(y+15.06)**2)
            if (r<4.5 and (r>2.88 or r<1.65 or not o.name.startswith('Grass ·'))) or (abs(abs(x)-6.28)<1.12 and -11.12<y<-5.96):
                if o.name.startswith('Grass ·'):
                    o.location.y-=9.83
                else:
                    o.location.x=(1 if x>0 else -1)*(10.95+rnd.random()*1.8)
    def link(src,T,name):
        ob=bpy.data.objects[src]
        return obj(name,ob.data,BED,T)
    for s in [-1,1]:
        T=pose(s*6.28,-15.06,grade,rz=0 if s<0 else pi)
        g=Geo()
        for j in range(4):
            q=g.at(rz=j*pi/2)
            q.b((2.33,0,.013),(2.269,.95,.077),'path',.018)
            for d in (-1,1):q.b((2.238,d*.485,.039),(2.062,.066,.058),'ashlar1',.012)
        for i in range(64):
            a=i*tau/64
            g.band((0,0,-.006),3.158,4.218,.075,'path',a+.0007,a+tau/64-.0007,3,'xy')
            g.band((0,0,.024),4.16,4.26,.062,'ashlar2' if i%5 else 'ashlar3',a+.001,a+tau/64-.001,3,'xy')
            g.band((0,0,.029),3.128,3.204,.068,'ashlar0',a+.001,a+tau/64-.001,3,'xy')
        # Sidewalks link the circular walks to the existing flagstone spine.
        q=g.at(x=4.416);q.b((0,0,.003),(.605,1.32,.069),'path',.009)
        q=g.at(y=6.658*(1 if s<0 else -1))
        q.b((0,0,.006),(1.131,5.05,.062),'path',.006)
        for a in [-1,1]:
            q.b((.571*a,0,.029),(.095,5.026,.044),'ashlar2',.009)
            for j in range(4):
                ix=(int(a)+j)%3
                instance('Rose drift · '+str(ix),lambda g:florets(g,ix),BED,
                         dimensional(T@pose(a*(.944+.081*sin(j)),(4.827+j*.87)*(1 if s<0 else -1),0,rz=j),.884))
        for j in range(4):
            q=g.at(rz=j*pi/2)
            for k in range(6):
                a=.26+k*.21
                instance('Clipped yew · '+str(k%2),lambda g:boxarc(g,k%2),BED,T@pose(2.898*cos(a+j*pi*.5),2.898*sin(a+j*pi*.5),0,rz=a+j*pi*.5+pi*.5))
            for k in range(6):
                a=.289+k*.194+j*pi/2
                z=2.369+rnd.uniform(-.04,.058)
                ix=(j+k//4+(1 if s>0 else 0))%3
                instance('Rose drift · '+str(ix),lambda g:florets(g,ix),BED,
                         dimensional(T@pose(z*cos(a),z*sin(a),0,rz=rnd.random()*tau),rnd.uniform(.83,1.201)))
            for k in range(3):
                a=.436+.345*k+j*pi/2
                ix=(k+j+2)%3
                instance('Rose drift · '+str(ix),lambda g:florets(g,ix),BED,dimensional(T@pose(1.754*cos(a),1.754*sin(a),0,rz=a),.796))
        if s<0:
            drip(g)
            g.finish('West parterre · two-tier bird bath',BED,T)
        else:
            g.cyl((0,0,.047),1.343,.159,'ashlar3',32)
            g.lathe((0,0,.117),[(1.138,0),(1.062,.079),(1.076,.186),(1.118,.201),(1.118,.27),(.987,.27),(.987,.093)],'ashlar2',56)
            g.cyl((0,0,.312),.99,.047,'lawn',56)
            for i in range(8):
                a=tau*i/8
                link('Hydrangea macrophyllia %d'%(i%3),dimensional(T@pose(.655*cos(a),.655*sin(a),.312,rz=a),.748),'Summer · hydrangea')
            link('Boxwood 0',dimensional(T@pose(0,0,.278),.898,.898,1.21),'Summer · clipped spire')
            g.finish('East parterre · stone urn bed',BED,T)
        for j in [-1,1]:
            instance('Garden bench · bent iron',bench,BED,T@pose(-3.425,2.303*j,.03,rz=pi/2-.618*j))
        for j in range(20):
            x=s*rnd.uniform(10.75,12.26)
            y=-10.45-10.81*j/20+rnd.random()*.54
            link('Boxwood %d'%(j%3),dimensional(pose(x,y,grade,rz=j),rnd.uniform(.812,1.371)),'Shelter · box')
        for i in range(12):
            x=s*(1.97+i*.753)
            link('Hydrangea macrophyllia %d'%(i%3),dimensional(pose(x,-20.3+rnd.uniform(-.55,.21),grade,rz=i),rnd.uniform(.762,1.36)),'Arrival border')
        for j in range(2):
            x=s*(10.85+j*1.951);y=-20.894+j*7.238
            link('Stone pine · %d'%((j+1)%3),dimensional(pose(x,y,-1.03,rz=.65+s*1.89),.621,.718,.587+j*.139),'Wind pine · outer walk')

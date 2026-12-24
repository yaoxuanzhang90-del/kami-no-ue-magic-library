"""Supper room and drawing room on either side of the service aisle."""
from gallery import *
from archive import catalog
def spindle(g):
    for s in (-1,1):
        for u in (-1,1):turn(g.at(s*.225,u*.208,0,rx=.056*u,ry=-.037*s),(0,0,0),.483,.031,'walnut',12,1)
        g.line((s*.209,-.207,.211),(s*.209,.208,.211),.016,'oak',9)
        g.b((s*.215,0,.441),(.062,.504,.084),'rosewood',.007)
        g.b((0,s*.213,.441),(.439,.061,.089),'rosewood',.008)
    pillow(g,(0,0,.512),.523,.519,.111,'runner',.423,'hide',.005,30)
    g.line((-.215,0,.204),(.215,0,.204),.02,'oak')
    q=g.at(0,.217,.444,rx=-.092)
    for s in (-1,1):
        q.line((s*.231,0,0),(s*.231,0,.478),.023,'walnut')
        q.bez([(s*.231,0,.478),(s*.23,0,.633),(s*.17,0,.72),(0,0,.72)],.024,'walnut',9,16)
    for k in range(-2,3):turn(q,(k*.073,0,.086),.416,.018,'oak2',9)
    for z in (.104,.496):q.b((0,0,z),(.449,.057,.044),'walnut',.009)
def place(g):
    def plate(z,r,mat):
        g.lathe((0,0,z),[(r*.59,.0),(r*.64,.006),(r*.84,.014),(r,.031),(r-.003,.035),(r*.76,.016),(.001,.012)],mat,40)
        g.tor((0,0,z+.033),r-.006,.0017,'gold',32,6)
        g.tor((0,0,z+.018),r*.791,.001,'brass',28,5)
    plate(.002,.147,'pearl');plate(.017,.103,'pearl')
    for s in (-1,1):
        t=g.at(s*.198,-.02,.004,rz=.072*s)
        # Rounded stem and counterweight.
        t.b((0,-.044,.005),(.016,.14,.009),'silver',.003)
        t.ball((0,-.099,.004),(.012,.021,.006),'silver',9,6)
        if s==1:t.b((0,.064,.005),(.025,.096,.006),'silver',.003)
        else:
            t.b((0,.041,.007),(.031,.037,.011),'silver',.004)
            for i in range(4):t.line((.009*(i-1.5),.043,.007),(.009*(i-1.5),.102,.017),.0021,'silver',5)
    p=g.at(.155,.2,.0)
    p.lathe((0,0,0),[(.043,.002),(.045,.006),(.018,.012),(.005,.021),(.004,.102),(.008,.117),(.041,.136),
                 (.049,.159),(.047,.188),(.041,.214),(.039,.214),(.045,.186),(.045,.168),(.042,.153),(.03,.133),(.006,.124)],'bottle',22)
    p.tor((0,0,.214),.04,.0012,'gold',18,5)
def branch_candle(g):
    g.lathe((0,0,0),[(.102,0),(.118,.009),(.107,.017),(.084,.031),(.086,.05),(.06,.061),(.036,.074),
        (.029,.123),(.047,.146),(.031,.171),(.018,.231),(.029,.293),(.037,.312),(.018,.346),(.027,.425)],'brass',24)
    for i in (-1,0,1):
        if i:g.bez([(0,0,.163),(.18*i,0,.363),(.236*i,0,.187),(.217*i,0,.347)],.012,'gold',7,12)
        q=g.at(.216*i,0,.344 if i else .423)
        q.lathe((0,0,0),[(.031,0),(.063,.01),(.064,.024),(.036,.036),(.033,.064),(.042,.072)],'brass',15)
        q.cyl((0,0,.18),.023,.232,'wax',15)
        q.lathe((0,0,.309),[(.007,0),(.014,.009),(.012,.027),(.002,.061)],'wick',12)
def tiffany(g):
    g.lathe((0,0,0),[(.144,0),(.179,.016),(.155,.039),(.12,.048),(.109,.08),(.071,.102),(.042,.172),
                (.031,.28),(.047,.421),(.068,.461),(.026,.497),(.019,.774),(.058,.812),(.018,.882)],'bronze',26)
    for z,r in [(.071,.102),(.418,.045),(.475,.052),(.81,.065),(.84,.044)]:g.tor((0,0,z),r,.009,'brass',26,6)
    for i in range(24):
        for j in range(6):
            def p(s,t):
                a=(i+s+.381*((j+int(t))%2))*tau/24
                b=.205+1.349*(j+t)/6
                return (.319*sin(b)*cos(a),.319*sin(b)*sin(a),.546+.275*cos(b))
            vs=[p(0,0),p(1,0),p(1,1),p(0,1)]
            if j==0 or j==5:idx=(2,3)[i%2]
            elif j==2:idx=4 if i%4 in (0,1) else 1
            elif j==3:idx=5 if i%4==1 else 0
            else:idx=0 if (i+j)%3 else 3
            g.face(vs,'tiff'+str(idx))
            for a,b in [(0,1),(0,3)]:g.line(vs[a],vs[b],.0037,'bronze',5)
    g.tor((0,0,.55),.32,.009,'bronze',44)
    g.ball((0,0,.644),.077,'wick')
def clock(m):
    g=Geo()
    for z,w,d,h,k in [(.146,.866,.561,.281,'oak'),(.307,.901,.587,.076,'walnut'),(.412,.816,.51,.191,'oak2'),
                    (1.11,.714,.421,1.203,'dark'),(1.746,.837,.509,.095,'walnut'),(2.117,.801,.532,.672,'rosewood'),
                    (2.47,.903,.604,.103,'walnut')]:
        g.b((0,0,z),(w,d,h),k,.012)
    for s in (-1,1):
        turn(g,(s*.311,-.255,.49),1.221,.041,'oak2',12)
        g.b((s*.309,-.261,2.112),(.101,.146,.584),'oak2',.012)
        g.lathe((s*.343,0,2.46),[(.025,0),(.053,.076),(.039,.117),(.015,.172)],'brass',14)
    g.band((0,0,2.458),.007,.386,.427,'oak2',n=36)
    g.band((0,-.032,2.458),.331,.413,.482,'walnut',n=36)
    crest(g.at(0,-.233,2.51),.647,.239)
    q=g.at(0,-.28,2.119,rx=pi/2)
    q.cyl((0,0,.008),.286,.029,'brass',52)
    q.cyl((0,0,.026),.251,.019,'paper',56)
    q.tor((0,0,.041),.246,.014,'gold',48,6)
    q.tor((0,0,.041),.169,.003,'brass',46)
    for i in range(60):
        a=i*tau/60
        q.at(rz=a).b((.22,0,.041),(.041 if i%5==0 else .014,.016 if i%5==0 else .005,.011),'dark')
        if i%5==0:q.at(rz=a).ball((.175,0,.043),.008,'gold',6,4)
    for a,l in [(2.84,.127),(.937,.199)]:
        q.line((0,0,.06),(l*cos(a),l*sin(a),.06),.009,'iron',7,.005)
    q.ball((0,0,.069),.021,'bronze')
    # Brass weights
    for x in (-.147,.145):
        g.line((x,-.211,1.746),(x,-.211,1.219),.004,'gold')
        g.cyl((x,-.222,1.136),.034,.263,'brass',14)
    g.b((0,-.297,1.102),(.542,.01,1.178),'clear')
    g.finish('Longcase  /  dial and case',TE,m)
    pend=block('Pendulum   /   2.0 s',TE,m@pose(0,-.263,1.671))
    r=pend.rotation_euler.copy()
    key(pend,'rotation_euler',[(f,(r.x,.15*sin(tau*f/48),r.z)) for f in range(0,2057,6)])
    g=Geo()
    g.line((0,0,0),(0,0,-.931),.012,'brass',10)
    g.ball((0,0,-.874),(.146,.028,.146),'brass',24,10)
    g.tor((0,-.013,-.874),.121,.009,'gold',26,6,'xz')
    g.finish('Pendulum bob',TE,parent=pend)
def sofa(g):
    for s in (-1,1):
        for a in (-1,1):turn(g,(s*1.334,a*.457,0),.34,.081,'walnut',14,1)
        g.b((0,.472*s,.328),(2.928,.086,.16),'walnut',.019)
        g.b((1.405*s,0,.533),(.114,1.024,.457),'oak',.015)
        t=g.at(s*1.333,.005,.737,rx=pi/2)
        t.lathe((0,0,0),[(.126,-.558),(.158,-.494),(.177,-.405),(.168,.447),(.157,.513),(.103,.58)],'green',24)
        t.tor((0,0,.52),.144,.012,'walnut',26)
        t.tor((0,0,.586),.101,.007,'gold',24)
        t.ball((0,0,.587),.041,'green')
        p=g.at(s*1.351,.436,.538)
        p.bez([(0,0,0),(0,0,.47),(-s*.07,0,.773),(-s*.389,0,.763)],.054,'walnut',9,12)
    for j in (-1,0,1):pillow(g,(.787*j,-.033,.492),.79,.947,.221,'green',.42,'moss',.008,32)
    back=g.at(0,.409,.572,rx=-.154)
    pillow(back,(0,0,.327),2.626,.253,.841,'green',.496,'moss',.007)
    def tuft(u,v):
        a=u*12+.5*cos(v*3*pi);b=3*v
        dip=exp(-21*(sin(a*pi)**2+sin(b*pi)**2))
        z=.667*v
        return ((u-.5)*2.458,-.161-.019*(sin(v*pi))+.021*dip-.009*cos(a*tau)*cos(b*tau),z)
    back.grid(tuft,200,55,'green')
    for j in range(4):
        for i in range(12):
            u=(i+.5)/12
            x,y,z=tuft(u,j/3)
            back.ball((x,y-.013,z+.003),.021,'moss',9,6)
    for s in (-1,1):
        back.bez([(s*1.257,-.12,.546),(s*.957,-.089,.869),(s*.608,-.066,.711),(0,-.071,.863)],.042,'walnut',9,19)
        pillow(g.at(.854*s,.011,.756,rx=1.208,ry=-s*.238,rz=.22*s),(0,0,0),.459,.452,.22,'runner' if s>0 else 'moss',.573,'hide',.004,26)
    crest(back.at(0,-.132,.774),.704,.192)


def dining():
    m=pose(-28.713,25.711,.002)
    instance('Long mahogany table',lambda g:table(g,5.076,1.496,.842,False,True,'rosewood'),TE,m)
    for s in (-1,1):
        for j in range(5):
            x=(j-2)*.965
            instance('Turned spindle chair',spindle,TE,m@pose(x,s*1.091,0,rz=pi if s<0 else 0))
            instance('Argenterie  /  two courses',place,TE,m@pose(x,s*.471,.842,rz=pi if s>0 else 0))
        instance('Turned spindle chair',spindle,TE,m@pose(s*2.871,0,0,rz=-s*pi/2))
        instance('Three flames',branch_candle,TE,m@pose(s*1.599,0,.842,rz=.148))
        light('Candlelight',m@V((s*1.61,.06,1.603)),4.85,WARM,.124)
    instance('Tiffany / magnolia',tiffany,TE,m@pose(-.153,.016,.842))
    light('Tiffany / drawn silk',m@V((-.153,.016,1.373)),26,WARM,.222)
    for x in (-30.187,-27.236):
        fixture(TE,(x,25.678,2.941),4.59,5,.709,15,.13)
        light('Copper table', (x,25.651,2.681),61,HONEY,1.298,target=(x,25.34,.694),rect=1.71)
    clock(pose(-32.444,24.639,0,rz=pi*.5))
    instance('Cabinet corner',lambda q:chest(q,1.44),TE,pose(-32.346,25.941,0,rz=pi/2))
    p=pose(-32.324,25.911,1.241,rz=pi/2)
    instance('Tiffany / magnolia',tiffany,TE,dimensional(p,.871))
    light('Cabinet / amber',(-32.023,26.348,1.731),13,WARM,.179)
    framed(TE,pose(-32.751,26.396,2.376,rz=pi/2),1.173,.83,436535)
    for j in range(3):
        T=pose(-30.873+j*2.2,23.57,0,rz=pi)
        instance('Sideboard',lambda q:chest(q,2.04),TE,T)
        if j!=1:cabinet(TE,T@pose(0,-.223,1.253),2.036,2.247,5,lower=.163,lanes=2)
        else:
            framed(TE,T@pose(0,.217,2.464),1.451,1.04,435882)
            for k in (-1,1):lamp(TE,T@pose(.917*k,.138,1.94),14,.661)
    light('Across the table',(-25.33,27.64,2.938),234,COOL,2.64,target=(-30.43,25.758,1.083),rect=2.336)
    light('Oak return',(-31.5,27.55,3.318),166,rgb('ffe8cd'),2.395,target=(-32.871,24.792,1.743),rect=1.86)
def tea():
    A=pose(-30.597,33.895,.013,rz=.236)
    rug(TE,pose(-29.983,32.823,.0,rz=-.208),4.339,3.284)
    instance('Chesterfield',sofa,TE,A)
    T=A@pose(0,-1.69,0)
    instance('Tea • ormolu table',lambda g:table(g,1.974,1.071,.598,True),TE,T)
    g=Geo()
    g.b((-.207,0,.605),(.846,.576,.02),'silver',.005)
    for s in (-1,1):
        g.b((-.207,.269*s,.621),(.805,.032,.013),'brass',.004)
        g.b((-.207+s*.395,0,.62),(.026,.541,.013),'silver',.004)
    g.finish('Tray',TE,T)
    instance('Sheffield silver',silverpot,TE,T@pose(-.265,.016,.619,rz=-.199))
    for x,y,a in [(-.698,-.216,1.41),(.398,.179,-.407),(.637,-.238,.731)]:cup(TE,T@pose(x,y,.601,rz=a),1.084)
    for s in (-1,1):
        instance('Caramel leather armchair',chair,TE,A@pose(s*1.635,-1.512,0,rz=-s*1.617),label='Tea · leather chair')
    fixture(TE,(-29.642,32.934,3.335),4.653,6,.91,24,.313)
    instance('Bedroom  ·  light',standing,TE,pose(-31.997,34.666,.003))
    light('Lamp · tea',(-31.944,34.519,1.766),33,WARM,.267)
    instance('Tiffany / magnolia',tiffany,TE,pose(-27.307,34.276,.887))
    instance('Tea end table',lambda g:table(g,.88,.823,.884),TE,pose(-27.307,34.276,0))
    light('Blown glass',(-27.37,34.212,1.422),31,WARM,.143)
    cabinet(TE,pose(-30.121,35.024,0),4.594,4.069,8,lower=.44,lanes=4,decor=True)
    cabinet(TE,pose(-26.024,35.023,0),3.201,4.025,8,lower=.51,lanes=3)
    instance('Chest of drawers',chest,TE,pose(-24.738,32.563,0,rz=-pi/2))
    framed(TE,pose(-24.214,32.561,2.381,rz=-pi/2),1.28,1.05,436534)
    light('Silver edge',(-29.774,30.865,2.977),137,rgb('e0e9fa'),2.617,target=(-30.543,33.319,.856),rect=2.138)
    light('Reading lamp',(-29.823,33.187,2.717),52,HONEY,1.252,target=(-30.32,34.116,.736))
def hidden(slide):
    for j in range(8):
        for s in (-1,1):
            if (s,j)==(-1,4):
                catalog.row(TE,pose(-.719,-.235,.148+j*.38),.877,.315,slide)
                catalog.row(TE,pose(-.099,-.235,.148+j*.38),.15,.31,slide)
            else:catalog.row(TE,pose(s*.599,-.232,.148+j*.38),1.104,.316,slide)
    g=Geo()
    for x in (-1.192,0,1.192):
        g.b((x,-.21,1.614),(.054,.249,3.004),'walnut',.005)
    for z in (.077,3.186):g.b((0,-.185,z),(2.462,.337,.121),'oak2',.008)
    g.b((0,-.21,3.261),(2.473,.304,.089),'walnut',.006)
    g.finish('The hidden latch / paired case',TE,parent=slide)
    # Upright book lies on its bottom edge. Local +X points towards the back of the shelf.
    actuator=block('Seven • release',TE,pose(-.225,-.219,1.824,rz=pi/2,rx=pi/2),slide)
    key(actuator,'location',[(1444,(-.225,-.219,1.824)),(1460,(-.225,-.18,1.824)),(1476,(-.225,-.109,1.824))])
    jewel(TE,I,6,.674,parent=actuator)
    for y,w in [(27.457,1.253),(32.848,3.842)]:
        cabinet(TE,pose(-32.538,y,0,rz=pi/2),w,3.341,8,lanes=1 if w<2 else 3,lower=.139,decor=True)
    cabinet(TE,pose(-32.537,30.641,3.411,rz=pi/2),7.477,.949,2,lower=.111,lanes=6)
    g=Geo()
    for s in (-1,1):
        b=g.at(-32.439,29.45+s*1.357,0,rz=pi/2)
        pier(b,3.397,.139,splendid=False)
    g.b((-32.604,30.61,4.567),(.676,7.567,.346),'walnut',.019)
    g.finish('The masked opening',TE)
    for s in (-1,1):lamp(TE,pose(-32.277,29.45+s*1.381,2.261,rz=pi/2),21,.652)
    light('Portico shelf',(-29.561,29.284,3.614),134,rgb('ffecd5'),2.167,target=(-32.739,29.607,1.774),rect=2.031)
def construct(slide):
    ceiling(TE,pose(-28.519,29.282,4.766),8.958,12.567,5,7)
    for y,a in [(23.129,pi),(35.456,0)]:dado(TE,pose(-28.499,y,0,rz=a),8.707,4.562)
    for x,a in [(-32.766,pi/2),(-24.208,-pi/2)]:
        for y,w in [(25.407,4.35),(33.072,4.431)]:dado(TE,pose(x,y,0,rz=a),w,4.56)
    dining();tea();hidden(slide);pantry()
    light('Salon • ceiling light',(-28.742,29.058,4.216),231,rgb('fff1e6'),4.285,target=(-28.731,28.778,.659),rect=4.753)


def pantry():
    m=pose(-24.411,25.411,.0,rz=-pi/2)
    g=Geo()
    g.b((0,-.178,.467),(3.868,.672,.916),'oak',.011)
    g.b((0,-.191,.927),(3.98,.767,.072),'marble',.009)
    for j in range(6):
        x=(j-2.5)*.623
        panel(g,x,-.524,.503,.579,.815,'oak2','walnut',b=.053)
        g.ball((x+.176,-.61,.687),.021,'brass',9)
        g.b((x,.026,2.316),(.59,.41,1.004),'oak',.016)
        panel(g,x,-.195,2.306,.541,.9,'walnut','oak',True,b=.055)
        g.ball((x-.156,-.282,1.977),.025,'brass',9)
    g.b((0,0,2.86),(3.896,.626,.087),'walnut',.013)
    q=g.at(.552,-.205,.964)
    q.b((0,0,.005),(.672,.39,.027),'silver',.006)
    q.b((0,0,.018),(.601,.32,.019),'iron',.008)
    q.line((0,.23,0),(0,.23,.33),.021,'brass',9)
    q.bez([(0,.23,.316),(0,.229,.553),(0,-.007,.498),(0,-.007,.323)],.022,'gold',9,18)
    for s in [-1,1]:
        q.cyl((.199*s,.194,.08),.029,.16,'brass')
        q.line((.199*s,.123,.156),(.199*s,.259,.156),.007,'gold')
    for j in range(4):
        t=g.at(-1.626+.153*j,.006,.967)
        t.lathe((0,0,0),[(.068,0),(.062,.172),(.037,.198),(.034,.246)],'bottle',14)
        t.cyl((0,0,.25),.047,.037,'bronze')
    g.finish('Pantry · tap, cupboards & apothecary jars',TE,m)
    for x in (-.951,.748):
        fixture(TE,(m@pose(x,-.704,2.867)).translation[:],4.563,3,.421,8)
    instance('Sheffield silver',silverpot,TE,m@pose(-.933,-.296,.965))
    for j in range(3):cup(TE,m@pose(1.46,-.179*j,.969),.757)
    # Add a porcelain sugar bowl to the sterling tray.
    T=pose(-30.597,33.895,.013,rz=.236)@pose(.064,-1.575,.618)
    g=Geo()
    g.lathe((0,0,0),[(.05,0),(.082,.037),(.075,.079),(.064,.107),(.072,.123),(.021,.15)],'pearl',24)
    g.ball((0,0,.161),.015,'brass');g.tor((0,0,.11),.066,.003,'gold')
    g.finish('Porcelain sugar bowl',TE,T)

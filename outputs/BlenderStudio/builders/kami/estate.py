"""Island manor: ashlar, double sash, exterior masonry and slate roof with a real dome opening."""
from shell import *
from furniture import *
rng=random.Random(1597)
def stone():
    return 'ashlar'+str(rng.choice((0,0,1,1,1,2,2,2,3,4,5,6)))
def coursing(g,x1,x2,z0,z1,y=-.172,pitch=.356,deep=.161):
    if x2-x1<.02 or z1-z0<.02:return
    n=max(1,round((z1-z0)/pitch))
    h=(z1-z0)/n
    g.b(((x1+x2)/2,y+deep*.48,(z1+z0)*.5),(x2-x1,deep+.094,z1-z0),'mortar')
    for j in range(n):
        x=x1
        while x2-x>.01:
            w=rng.uniform(.492,1.057)
            if x+w+.276>x2:w=x2-x
            if x==x1 and j%2 and w>.61 and x2-x1>1.16:w*=.568
            g.b((x+w/2,y+rng.uniform(-.008,.009),z0+(j+.5)*h),(w-.006,deep,h-.005),stone(),.009)
            x+=w
def casement(g):
    w=1.541;h=2.283
    g.b((0,.001,0),(w,.014,h),'clear')
    for sg in (-1,1):
        g.b((sg*(w/2+.018),-.089,0),(.083,.182,h+.093),'paint',.006)
        g.b((0,-.089,sg*(h/2+.026)),(w+.19,.184,.097),'paint',.005)
        g.b((sg*(w/2+.085),-.144,0),(.049,.124,h+.3),'ashlar1',.008)
    for j in (-1,0,1):
        g.b((j*w/4,-.089,0),(.044 if j==0 else .025,.089,h),'paint',.003)
        g.b((0,-.102,j*h/4),(w,.106,.076 if j==0 else .036),'paint',.003)
    g.b((0,-.147,-1.243),(1.891,.471,.166),'ashlar1',.014)
    g.b((0,-.164,1.276),(1.927,.342,.234),'ashlar2',.009)
    g.b((0,-.246,1.298),(.33,.209,.262),'trim',.017)
    for sg in (-1,1):
        g.b((sg*.872,.012,0),(.072,.446,2.396),'trim',.006)
        t=g.at(sg*.646,.167,-1.118)
        t.grid(lambda u,v:(.516*(u-.5)*(1-.24*v),.054*sin(u*32.1+v*.785),2.325*v),43,4,'paper')
    g.b((0,.734,.0),(1.865,.091,2.48),'dark')
    g.b((0,.357,-1.224),(1.814,.641,.155),'oak')
def shutters(g):
    for s in (-1,1):
        t=g.at(s*1.159,-.296,0,rz=-.042*s)
        t.b((0,.016,0),(.501,.071,2.31),'dark',.009)
        for j in (-1,1):
            t.b((j*.239,-.041,0),(.058,.077,2.32),'celadon',.006)
            t.b((0,-.043,j*1.134),(.541,.088,.087),'celadon',.007)
        for j in range(32):
            t.at(0,-.049,-1.086+j*.069,rx=-.561).b((0,0,0),(.407,.022,.064),'celadon',.004)
        for j in (-1,1):
            t.b((-.16*s,-.091,j*.878),(.17,.019,.028),'iron',.002)
            t.line((-.222*s,-.108,j*.878-.043),(-.222*s,-.108,j*.878+.061),.014,'iron')
def behind(g):
    g.lathe((0,0,0),[(.131,0),(.141,.016),(.081,.061),(.047,.098),(.071,.167),(.044,.293),(.021,.331),(.021,.541)],'brass',16)
    g.lathe((0,0,.574),[(.217,-.117),(.143,.127),(.134,.13),(.209,-.118)],'silk',26,False)
    g.ball((0,0,.509),.055,'linen')
def bay(m,w,h=8.124,has_shutters=False,lit=True):
    g=Geo()
    a,b=-w/2,w/2
    for x1,x2 in [(a,-.846),(.846,b)]:coursing(g,x1,x2,-.96,h)
    for x1,x2 in [(-.96,.524),(2.995,4.705),(7.195,h)]:coursing(g,-.846,.846,x1,x2)
    g.finish('Ashlar / two storeys',EX,m)
    for z in (1.76,5.947):
        T=m@pose(0,-.105,z)
        instance('Sash and cornice',casement,EX,T)
        if has_shutters:instance('Shutter pair',shutters,EX,T)
        if lit and z<2:
            instance('A shaded lamp',behind,EX,T@pose(.211,.43,-1.224))
            light('Sidelight · books',T@V((.111,.341,-.464)),6.6,AMBER,.147)
def cornice(g,w):
    for z,depth,h,m in [(-.532,.444,.768,'ashlar3'),(-.104,.531,.196,'ashlar1'),(3.732,.383,.069,'ashlar3'),
                   (3.92,.421,.293,'ashlar0'),(4.092,.454,.051,'ashlar1'),
                   (7.704,.46,.109,'ashlar3'),(7.811,.53,.109,'ashlar1'),
                   (7.967,.636,.216,'ashlar0'),(8.085,.742,.092,'ashlar2'),(8.178,.787,.115,'celadon')]:
        g.b((0,-.111,z),(w,depth,h),m,.009)
    for i in range(int(w/.389)):
        g.b((-.5*w+.182+i*.389,-.431,7.917),(.169,.222,.16),'ashlar2',.008)
def quoin(g):
    for j in range(24):
        g.b((0,0,-.791+j*.364),(.446 if j%2 else .617,.509,.36),stone(),.012)
def chimney(g):
    g.b((0,0,1.886),(.781,.938,3.78),'stone',.028)
    for j in range(6):
        g.b((0,0,2.227+j*.281),(.806,.951,.278),stone(),.011)
    for z,w,h in [(3.761,.879,.187),(3.883,1.003,.145),(3.981,.938,.068)]:
        g.b((0,0,z),(w,w*1.15,h),'ashlar4',.011)
    for j in (-1,1):
        g.lathe((0,.247*j,3.983),[(.167,0),(.126,.166),(.126,.299),(.144,.333),(.151,.386),(.116,.391),(.109,.26)],'celadon',16,False)
def gable(g,w=5.37,vent=True,rise=2.161):
    h=8.174
    g.prism([(-w/2,h-.26),(w/2,h-.26),(0,h+rise)],-.023,.245,'stone','xz')
    for i in range(7):
        y0=i*rise/7;half=(1-(i+.41)/7)*w/2
        coursing(g,-half,half,h+y0,h+y0+rise/7,-.23,.371,.128)
    for s in (-1,1):
        t=g.at(0,0,h+rise,ry=s*math.atan2(rise,w/2))
        length=math.hypot(rise,w/2)
        t.b((s*length*.5,-.33,0),(length+.306,.284,.198),'ashlar1',.011)
        t.b((s*length*.5,-.383,.136),(length+.416,.419,.081),'celadon',.01)
        for j in range(1,int(length/.314)+1):
            t.b((s*.314*j,-.353,-.168),(.139,.199,.148),'ashlar2',.009)
    if vent:
        t=g.at(0,-.376,h+.699)
        t.at(rx=pi/2).cyl((0,0,0),.43,.093,'dark',38)
        for j in range(-4,5):t.b((0,-.056,.073*j),(.783*sqrt(1-(j/5)**2),.048,.037),'iron')
        t.band((0,-.037,0),.369,.515,.203,'ashlar1',0,tau,54)
        t.tor((0,-.139,0),.39,.023,'ashlar2',54,6,'xz')
        for i in range(4):
            q=t.at(ry=i*pi/2)
            q.b((.499,-.079,0),(.302,.188,.131),'ashlar0',.012)
        for s in (-1,1):t.at(0,-.139,0,ry=s*pi/4).b((0,0,0),(.069,.059,.814),'trim',.004)
def lantern(g):
    t=g.at(y=-.166)
    g.bez([(0,0,.449),(0,-.174,.728),(0,-.269,.511),(0,-.174,.431)],.016,'iron',7)
    t.lathe((0,0,0),[(.046,-.278),(.063,-.217),(.144,-.176),(.128,-.123)],'iron',6,True,False)
    t.lathe((0,0,0),[(.151,.222),(.181,.262),(.047,.399),(.014,.482)],'iron',6,True,False)
    t.lathe((0,0,0),[(.113,-.121),(.147,.216)],'bulb',6,False,False)
    for j in range(6):
        q=t.at(rz=j*tau/6);q.line((.116,0,-.143),(.157,0,.238),.009,'brass',5)
    t.ball((0,0,.066),(.062,.062,.131),'wick',12,8)
def column(g):
    g.b((0,0,.095),(.56,.56,.191),'ashlar1',.02)
    g.lathe((0,0,0),[(.271,.174),(.277,.213),(.278,.24),(.216,.274),(.203,.307),(.206,.35),
             (.214,.443),(.203,.574),(.182,3.982),(.195,4.052),(.216,4.089),(.202,4.121),
             (.211,4.179),(.264,4.232),(.267,4.295)],'ashlar1',32)
    g.b((0,0,4.348),(.592,.587,.118),'ashlar2',.012)
    for z,r,k in [(.261,.247,.017),(.368,.211,.01),(4.021,.193,.009),(4.136,.217,.017),(4.225,.254,.019)]:
        g.tor((0,0,z),r,k,'ashlar2',32,7)


def entry():
    g=Geo()
    q=g.at(y=-2.153)
    # Inner arch, archivolt blocks and coffered soffit. The glass doors sit 2.1 m behind.
    q.band((0,.93,4.829),1.886,2.701,2.142,'ashlar0',n=64)
    for j in range(31):
        lo=j*pi/31;hi=(j+1)*pi/31
        q.band((0,-.192,4.829),1.884,2.695,.187,stone(),lo+.0008,hi-.0008,3)
        q.band((0,-.298,4.829),2.454,2.575,.213,'ashlar2',lo+.018,hi-.018,3)
    for r,dep,m in [(1.881,.042,'ashlar1'),(1.936,.022,'ashlar0'),(2.153,.018,'ashlar4'),
                    (2.219,.029,'ashlar2'),(2.444,.024,'ashlar0'),(2.65,.058,'ashlar2'),(2.74,.039,'ashlar4')]:
        q.band((0,-.275,4.829),r-dep,r+dep,.163,m,n=80)
    q.band((0,-.346,4.829),1.784,2.191,.199,'ashlar1',pi*.478,pi*.522,4)
    for j in range(12):
        for i in range(4):
            q.band((0,.214+i*.45,4.829),1.859,1.903,.352,'ashlar3',j*pi/12+.023,(j+1)*pi/12-.023,5)
    for s in (-1,1):
        for x in (1.954,2.585):
            instance('Doric column / pale limestone',column,EX,pose(s*x,-2.1,0))
        for z,w,d,h,mat in [(4.446,1.229,.719,.097,'ashlar2'),(4.559,1.303,.837,.144,'ashlar1'),
                              (4.734,1.406,.923,.243,'ashlar2'),(4.888,1.541,1.064,.109,'ashlar1')]:
            q.b((s*2.275,.632,z),(w,d+1.096,h),mat,.01)
        for j in range(8):q.b((s*(1.648+.179*j),-.436,4.804),(.105,.144,.098),'ashlar0',.009)
        q.b((s*2.229,1.813,2.216),(1.396,.51,4.43),'ashlar0',.022)
        for z in (.16,.419,4.236):q.b((s*2.223,1.681,z),(1.404,.566,.14),'ashlar1',.007)
        T=pose(s*1.82,-.617,2.328)
        instance('Portico lantern',lantern,EX,T)
        light('Outside lantern',T@V((0,-.281,.061)),16,WARM,.104)
        # sliding ramp wall returns are solid, stepped and capped
        q.b((s*2.54,-1.173,-.667),(.51,2.25,.603),'ashlar1',.013)
        q.b((s*2.54,-2.159,-.605),(.617,.639,.726),'ashlar0',.016)
        q.b((s*2.54,-2.159,-.234),(.696,.685,.077),'ashlar1',.01)
        q.at(s*2.547,-.942,-.046,rx=.247).b((0,0,0),(.605,2.09,.143),'ashlar0',.016)
    for k in range(6):
        z=-.16*k
        q.b((0,-.32-.339*k,(z-1.012)*.5),(4.777,.39,z+1.012),'ashlar4',.007)
        for j in range(4):q.b(((j-1.5)*1.174,-.336-.339*k,z-.019),(1.171,.391,.081),stone(),.011)
    q.b((0,.675,-.511),(5.984,1.922,1.006),'stone',.015)
    q.b((0,.731,-.035),(5.902,1.834,.065),'ashlar1',.012)
    g.b((0,-.986,5.474),(.021,.023,1.364),'iron')
    g.finish('Portico / modillions, soffit & stairs',EX)
    instance('Portico lantern',lantern,EX,dimensional(pose(0,-.865,4.286),1.405))
    light('Arcade lantern',(0,-.971,4.25),62,WARM,.226)
    light('Porch / daylight return',(1.32,-4.514,2.351),127,rgb('ffebd4'),2.132,target=(0,0,2.3))


def roofs():
    g=Geo()
    # Annular lead roof around the conservatory. No plane crosses the glazing.
    for i in range(160):
        a=i*tau/160;b=(i+1)*tau/160
        def pos(t,inner):
            r=6.408 if inner else 7.264/max(abs(cos(t)),abs(sin(t)))
            return (r*cos(t),7.2+r*sin(t),8.19)
        g.face([pos(a,True),pos(a,False),pos(b,False),pos(b,True)],'verdigris')
    # Trussed street pitch with a cut-back rear slope joining the rotunda curb.
    def ridge(x):
        return min(2.594,7.2-sqrt(max(0,6.423**2-x*x))+.14)
    for j in range(112):
        x0=-7.94+.126*j;x1=x0+.126
        y0,y1=ridge(x0),ridge(x1)
        z0,z1=9.873+.192*y0,9.873+.192*y1
        g.face([(x0,-.583,8.224),(x1,-.583,8.224),(x1,y1,z1),(x0,y0,z0)],'slate')
        g.face([(x0,y0,z0),(x1,y1,z1),(x1,y1,8.164),(x0,y0,8.164)],'slate')
        g.line((x0,y0,z0),(x1,y1,z1),.065,'iron',9)
    g.line((-7.945,-.563,8.216),(5.614,-.563,8.216),.076,'iron',12)
    # Gable return of the left eave.
    left=g.at(-7.77,0,0,rz=-pi/2)
    left.prism([(-2.595,8.04),(.544,8.04),(-2.595,10.373)],-.05,.198,'stone','xz')
    left.beam((.567,-.189,8.117),(-2.633,-.189,10.332),.243,.223,'ashlar2',.009)
    # Cross gable and its ridge; seams meet the street pitch.
    for s in (-1,1):
        q=g.at(8.314,5.416,10.41,ry=s*math.atan2(2.171,2.796))
        q.b((1.774*s,0,0),(3.946,19.261,.166),'slate',.021)
        g.line((8.314+s*3.055,-4.141,8.146),(8.314+s*3.055,14.954,8.146),.077,'iron',10)
    g.line((8.314,-4.172,10.511),(8.314,14.869,10.511),.091,'iron',12)
    wall(g,-7.86,-7.17,8.174,'stone',14.37,.27,-.98)
    wall(g,7.17,11.375,8.174,'stone',14.37,.27,-.98)
    # Preserve the connecting gate aperture through to the rose hall.
    g.finish('Slate and the lead valley',EX)
    for x in (-6.332,3.08):instance('Paired chimney caps',chimney,EX,pose(x,1.416,7.103))
    g=Geo()
    # Continuous shell of the northern wing
    g.b((0,24.61,7.361),(14.729,20.832,.241),'slate',.012)
    for s in (-1,1):
        g.line((s*7.16,14.73,7.477),(s*7.16,35.055,7.477),.102,'iron',10)
    g.b((-9.93,30.671,4.71),(6.606,8.034,.235),'slate')
    g.b((-18.55,29,4.086),(11.243,3.024,.234),'slate')
    g.b((-18.9,33.523,4.084),(8.02,6.647,.232),'slate')
    g.b((-28.55,29.369,5.104),(9.52,13.055,.284),'slate')
    g.finish('Piano nobile / rear roofs',EX)
def construct():
    entry()
    bay(pose(-4.613,0,0),2.58)
    bay(pose(4.413,0,0),2.191)
    bay(pose(8.318,-3.71,0),5.585,has_shutters=True)
    bay(pose(5.535,-1.835,0,rz=-pi/2),3.748,has_shutters=True)
    for j in range(4):bay(pose(-7.625,1.784+3.578*j,0,rz=-pi/2),3.572,has_shutters=True,lit=j<2)
    for j in range(5):bay(pose(11.131,-1.892+j*3.639,0,rz=pi/2),3.636,has_shutters=True,lit=j<2)
    g=Geo()
    coursing(g,-7.634,-5.899,-.96,8.084)
    coursing(g,-3.324,-2.704,-.96,8.13)
    coursing(g,2.71,3.329,-.96,8.13)
    coursing(g,-2.749,2.728,5.482,8.084)
    g.b((0,-.036,-.594),(9.62,.354,1.156),'stone')
    g.b((1.636,7.215,-.874),(18.617,14.495,.499),'ashlar4')
    g.b((8.349,-1.797,-.872),(5.574,3.79,.51),'ashlar3')
    gable(g.at(8.311,-3.71,0),5.74)
    gable(g.at(8.311,14.422,0,rz=pi),5.74,False)
    quoin(g.at(-7.587,-.139,0))
    for x in (5.577,11.121):quoin(g.at(x,-3.786,0))
    cornice(g.at(-5.211,0,0),5.219)
    cornice(g.at(4.136,0,0),2.954)
    cornice(g.at(-7.638,7.165,0,rz=-pi/2),14.69)
    cornice(g.at(11.121,5.326,0,rz=pi/2),18.261)
    cornice(g.at(5.556,-1.814,0,rz=-pi/2),3.66)
    # Central roof course above archivolt, string courses on the right pediment
    g.b((.022,-.216,8.123),(5.428,.576,.268),'ashlar2',.011)
    g.b((.022,-.326,7.933),(5.45,.367,.157),'ashlar3',.009)
    for i in range(14):g.b(((i-6.51)*.389,-.441,7.911),(.159,.182,.166),'ashlar1',.006)
    for z,h,dep in [(-.528,.812,.531),(-.103,.101,.646),(3.874,.272,.435),(4.03,.073,.521)]:
        g.b((8.308,-3.788,z),(5.873,dep,h),'ashlar1',.01)
    for x,y in [(-6.846,-.36),(5.164,-.376),(11.488,-3.29)]:
        g.line((x,y,-.616),(x,y,8.212),.064,'bronze',12)
        for j in range(5):g.cyl((x,y,.286+1.763*j),.078,.047,'iron',12)
        g.bez([(x,y,-.284),(x,y,-.587),(x,y-.196,-.63),(x,y-.286,-.711)],.067,'bronze',9,8)
    g.finish('Manor / rusticated courses & rainwater heads',EX)
    roofs()

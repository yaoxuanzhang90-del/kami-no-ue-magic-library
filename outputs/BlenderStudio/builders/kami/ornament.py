"""Shared carving templates. Widths of rails, fluting, reed bands and glass are in metres."""
from geo import *
from archive import panel
from surface import rgb,proofrect
WARM=rgb('ffbe74');AMBER=rgb('ffb261');HONEY=rgb('ffda98');COOL=rgb('bccef5')

def dimensional(m,x,y=None,z=None):
    return m@Matrix.Diagonal((x,y or x,z or x,1.))
def pier(g,h=6.53,w=.43,wood='oak',bead='walnut',splendid=True):
    g.b((0,.04,h/2),(w,.36,h),wood,.013)
    for z,k,t,mat in [(.108,1.44,.216,wood),(.24,1.32,.073,bead),(.30,1.24,.067,wood),
                   (.53,1.12,.458,wood),(.77,1.18,.061,bead),(.83,1.27,.056,wood),
                   (.89,1.09,.069,bead),(h-.56,1.17,.052,bead),(h-.504,1.26,.068,wood),
                   (h-.38,1.18,.187,wood),(h-.244,1.26,.088,bead),(h-.159,1.43,.084,wood),
                   (h-.079,1.62,.094,bead),(h,1.72,.08,wood)]:
        g.b((0,.038,z),(w*k,.38*k,t),mat,.009)
    if splendid:
        panel(g,0,-.191,.53,w*.88,.32,wood,bead,b=.032)
        flower(g.at(0,-.212,h-.38),.097,bead)
    for j in range(7):
        x=(j-3)*w/7.75
        g.line((x,-.135,.91),(x,-.135,h-.589),w/21,bead,9)
        if splendid:
            for z in (.936,h-.592):g.ball((x,-.139,z),w/22,bead,7,5)
def featherleaf(g,p,a,l,w,mat,depth=1):
    # acanthus, attached to the face of the carving at (x,z) and bent outwards
    q=g.at(*p,ry=-a)
    def shape(u,v):
        v=v*2-1
        sw=sin(pi*u)**.72
        return (l*u,-w*(.75-.6*abs(v))*sw*depth,w*(v*(.96+.075*cos(10*pi*u))+.27*u)*sw)
    q.grid(shape,9,4,mat)
def curl(g,x,y,z,r,theta=-pi*.5,sign=1,mat='walnut',fancy=True):
    points=[]
    for i in range(30):
        u=i/29;a=theta+sign*u*2.58*pi
        rr=r*(1-u*.94)
        points.append((x+rr*cos(a),y-.10*r*sin(u*pi),z+rr*sin(a)))
    g.sweep(points,lambda f:r*(.116-.058*f),mat,6)
    g.ball(points[-1],.107*r,mat,8,6)
    if fancy:
        for j in (1,4,7,10):
            i,k=points[j],points[j+1]
            a=atan2(k[2]-i[2],k[0]-i[0])-sign*1.15
            featherleaf(g,i,a,r*(.87-.038*j),r*.178,mat)
def flower(g,r,mat='walnut',n=8):
    for j in range(n):featherleaf(g,(0,0,0),j*tau/n,r,.22*r,mat)
    g.ball((0,-.1*r,0),(r*.26,r*.2,r*.26),mat,12,6)
def crest(g,w,h,mat='walnut'):
    # Centre oriented on XZ. Paired S volutes follow the arch.
    q=g.tr(Matrix.Diagonal((w/2.58,1,h/.77,1)))
    oval=q.tr(Matrix.Diagonal((.73,1,1,1)))
    for r,t in ((.244,.024),(.197,.009)):oval.tor((0,-.013,.334),r,t,mat,36,7,'xz')
    flower(q.at(0,-.015,.644),.123,mat,10)
    for s in (-1,1):
        a=q.tr(Matrix.Diagonal((s,1,1,1)))
        curl(a,.379,-.017,.279,.173,-pi*.5,1,mat)
        curl(a,.694,-.012,.185,.097,pi*.50,-1,mat,False)
        a.bez([(.026,-.017,.046),(.4,-.073,.257),(.73,-.048,-.15),(.98,-.016,.205)],.021,mat)
        for j in range(7):
            t=j/6
            featherleaf(a,(.21+.036*sin(t*pi),-.028,.14+t*.31),.42+t*.78,.148-.042*t,.025,mat)
        for j in range(4):featherleaf(a,(.823+.071*j,-.024,.08),.72+.14*j,.15-.018*j,.033,mat)
    flower(q.at(0,-.034,.063),.11,mat)
def pediment(g,w,h=1.05):
    # shallow radial head with three timber mouldings around the arch
    r=(w/2)**2/(2*h)+h/2
    a=math.asin(min(.99999,.5*w/r))
    o=(0,.056,h-r)
    g.b((0,.157,h/2),(w,.198,h),'oak')
    for radius,wide,depth,y,m in [(r,.093,.235,-.012,'dark'),(r-.071,.041,.267,-.014,'walnut'),
                                      (r-.133,.078,.247,.009,'oak'),(r-.19,.018,.288,.01,'walnut')]:
        g.band((0,y,h-r),radius-wide/2,radius+wide/2,depth,m,pi/2-a,pi/2+a,42)
    for z,dep,ht,m in [(.0,.149,.092,'dark'),(.056,.18,.043,'walnut'),(-.064,.218,.048,'oak')]:
        g.b((0,-.008,z),(w,dep,ht),m,.012)
    crest(g.at(0,.039,.085),w*.93,h-.32)
def turn(g,p,h,r,material='walnut',n=12,variant=0):
    # Scaled turned legs and banister spindles, knuckles below the rail.
    if variant:
        profile=[(.5,0),(.65,.06),(.65,.16),(.98,.21),(1,.29),(.7,.35),(.52,.43),
                 (.4,.66),(.58,.72),(.58,.78),(.87,.8),(.91,.88),(.65,.92),(.81,1)]
    else:
        profile=[(.69,0),(.73,.04),(.54,.067),(.56,.093),(.48,.14),(.4,.26),(.49,.49),
                 (.77,.69),(.82,.72),(.63,.741),(.67,.78),(.97,.82),(.98,.88),(.88,.91),(.82,1)]
    g.lathe(p,[(r*a,h*b) for a,b in profile],material,n)

def sconce_geometry(g):
    q=g.at(rx=pi/2)
    q.lathe((0,0,0),[(.107,-.016),(.166,.012),(.166,.04),(.15,.047),(.14,.06),(.118,.064),(.071,.085),(.04,.107)],'brass',36)
    q.tor((0,0,.055),.139,.007,'gold')
    g.bez([(0,-.06,0),(0,-.238,.062),(0,-.314,-.155),(0,-.334,.08)],.026,'brass',10)
    g.bez([(0,-.038,-.037),(0,-.182,-.172),(0,-.29,-.106),(0,-.30,-.033)],.012,'bronze',8)
    p=(0,-.308,.027)
    g.lathe(p,[(.032,-.072),(.054,-.036),(.053,-.008),(.091,.015),(.103,.061),
               (.124,.086),(.125,.119),(.097,.123),(.094,.152),(.087,.178)],'brass',30)
    for z,r in [(.131,.125),(.163,.097),(.066,.096),(.204,.087)]:g.tor((0,-.308,z),r,.0055,'gold',26,6)
    g.cyl((0,-.308,.217),.029,.053,'bronze')
    g.lathe((0,-.308,.191),[(.084,.0),(.084,.047),(.101,.084),(.112,.127),(.108,.159),
                             (.097,.19),(.062,.268),(.049,.352),(.047,.434),(.053,.469),(.05,.474),(.048,.47)],'bulb',32,False)
    g.tor((0,-.308,.66),.05,.0033,'gold',28,6)
    g.lathe((0,-.308,.237),[(.016,0),(.042,.02),(.046,.055),(.041,.083),(.017,.129),(.003,.183)],'wick',18)
def lamp(c,m,strength=34,size=1,real=True):
    inst=instance('Kerosene  |  scalloped chimney',sconce_geometry,c,dimensional(m,size))
    if real:
        light('Sconce ‧ reflected amber',m@V((0,-.444*size,.342*size)),strength,WARM,.106*size)
    return inst
def chandelier_model(g,count):
    g.lathe((0,0,0),[(.018,-.172),(.05,-.148),(.058,-.108),(.092,-.09),(.097,-.03),(.197,.021),(.212,.085),
            (.2,.117),(.147,.149),(.115,.189),(.089,.206),(.082,.237),(.103,.245),(.089,.284),
            (.055,.36),(.034,.517),(.034,.65),(.049,.701)],'brass',32)
    g.ball((0,0,.375),.091,'bronze')
    for z,r in [(.1,.21),(.142,.154),(.192,.13),(.424,.09),(.445,.076),(.678,.056)]:g.tor((0,0,z),r,.013,'gold',28)
    for i in range(count):
        a=g.at(rz=i*tau/count)
        a.bez([(.13,0,.11),(.321,0,.292),(.704,0,-.24),(.826,0,.292)],.024,'brass',9,17)
        a.bez([(.143,0,.133),(.357,0,.298),(.494,0,.18),(.62,0,.105)],.014,'gold',7,13)
        a.bez([(.235,0,.1),(.457,0,-.21),(.841,0,-.081),(.763,0,.114)],.012,'brass',6,14)
        a.ball((.774,0,.119),(.034,.03,.042),'gold',10,5)
        a.ball((.547,0,-.042),(.033,.033,.062),'brass',10,7)
        q=a.at(.815,0,.246)
        q.lathe((0,0,0),[(.032,0),(.052,.016),(.052,.044),(.113,.071),(.116,.079),(.086,.09),
                         (.077,.106),(.078,.147),(.086,.164)],'brass',24)
        q.tor((0,0,.082),.12,.007,'gold',22,5)
        q.lathe((0,0,0),[(.076,.146),(.108,.18),(.12,.219),(.137,.316),(.157,.365),(.17,.381),(.164,.404),(.152,.404),
                         (.143,.377),(.13,.329),(.11,.235),(.097,.19),(.069,.168)],'linen',28)
        q.tor((0,0,.399),.161,.0065,'gold',24,5)
        q.ball((0,0,.255),(.072,.072,.135),'wick',12,7)
def fixture(col,p,top,count=8,size=1,watts=18,phase=.0):
    m=pose(*p,rz=phase)
    instance('Fluted chandelier / %d'%count,lambda g:chandelier_model(g,count),col,dimensional(m,size))
    g=Geo();q=g.tr(m)
    h=top-p[2]
    q.lathe((0,0,h),[(.04,-.203),(.053,-.135),(.087,-.093),(.135,-.085),(.142,-.056),(.211,-.028),(.21,.015)],'brass',32)
    q.line((0,0,.58*size),(0,0,h-.079),.024*size,'brass',12)
    for j in range(4):
        a=q.at(rz=j*pi*.5)
        a.bez([(.15*size,0,.134*size),(.22*size,0,.32*size),(.03,0,.51*size),(.021,0,h-.083)],.007*size,'bronze',6)
    g.finish('Chain and rose',col)
    for j in range(count):
        a=j*tau/count
        light('Chandelier · opal',m@V((.815*size*cos(a),.815*size*sin(a),.57*size)),watts,WARM,.142*size)

def ceiling(col,m,w,d,nx,ny):
    g=Geo()
    g.b((0,0,.047),(w,d,.09),'oak')
    a=w/nx;b=d/ny
    for i in range(nx+1):
        x=i*a-w/2
        for z,k,h,mat in [(0,.29,.088,'walnut'),(-.048,.245,.038,'dark'),(-.094,.201,.093,'oak'),(-.14,.233,.028,'oak2')]:
            g.b((x,0,z),(k,d,h),mat,.007)
    for j in range(ny+1):
        y=j*b-d/2
        for z,k,h,mat in [(-.002,.295,.091,'walnut'),(-.051,.244,.039,'dark'),(-.098,.207,.096,'oak'),(-.143,.233,.027,'oak2')]:
            g.b((0,y,z),(w,k,h),mat,.007)
    for i in range(nx):
        for j in range(ny):
            q=g.at((i+.5)*a-w/2,(j+.5)*b-d/2)
            for k in range(2):
                q.b((0,0,-.009*(k+1)),(a-.33-.1*k,b-.33-.1*k,.026),('dark','oak2')[k],.011)
    g.finish('Timber coffers',col,m)
def boss(g):
    g.lathe((0,0,0),[(.148,-.159),(.215,-.149),(.251,-.119),(.31,-.099),(.343,-.061),(.784,-.067),(.87,-.09),
                     (.92,-.074),(.984,-.046),(1.132,-.06),(1.186,-.039),(1.195,.006),(1.086,.05),(1.043,.12)],'walnut',80)
    for r,z,m in [(1.18,-.02,'dark'),(1.034,-.073,'oak'),(.918,-.08,'dark'),(.86,-.079,'walnut'),(.334,-.101,'oak'),(.241,-.131,'brass')]:
        g.tor((0,0,z),r,.021,m,80)
    for j in range(16):
        q=g.at(0,0,-.076,rz=j*tau/16,rx=-pi/2)
        if j%2:curl(q,.607,0,.01,.15,-pi*.35,-1,'oak')
        else:
            featherleaf(q,(.322,0,0),0,.512,.084,'oak')
            for s in (-1,1):featherleaf(q,(.394,0,s*.047),s*.311,.301,.032,'oak')
    for i in range(64):g.at(rz=i*tau/64).ball((.964,0,-.063),.034,'oak',8,5)
def rug(col,m,w,d,fringe=True):
    g=Geo();g.b((0,0,.006),(w,d,.012),'runner',.004)
    if fringe:
        p=random.Random(7234)
        for s in (-1,1):
            for j in range(int(w*81)):
                x=-w/2+j/81
                g.line((x,s*(d/2-.002),.005),(x+p.uniform(-.006,.006),s*(d/2+p.uniform(.034,.059)),.0038),.0039,'paper',4,.0027)
    g.finish('Savonnerie  ·  seam & fringe',col,m)
    proofrect('Savonnerie  ·  woven pile',col,m@pose(0,0,.0123),w-.005,d-.005,'rug')
def framed(col,m,w,h,code):
    g=Geo()
    for i,(a,z,k) in enumerate([(.22,0,'dark'),(.18,-.026,'brass'),(.137,-.046,'gold'),(.092,-.064,'bronze'),(.053,-.086,'brass'),(.029,-.1,'gold')]):
        g.b((0,z,0),(w+a,.07,h+a),k,.009)
    g.finish('Reeded gilt frame',col,m)
    proofrect('Canvas · '+str(code),col,m@pose(0,-.138,0),w,h,'art'+str(code),True)

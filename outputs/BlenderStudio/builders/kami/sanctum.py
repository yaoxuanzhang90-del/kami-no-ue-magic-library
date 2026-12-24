"""The stone treasury: seven bindings; an eighth, open volume; eight sheets in the well."""
from shell import *
from archive import cabinet
from furniture import *
ALTAR=pose(-39.474,29.45,.367,rz=pi/2)
def chains(g):
    for k in (-1,1):
        g.b((k*.758,-.096,1.52),(.066,.092,2.704),'iron',.008)
        for j in range(8):
            g.ball((k*.758,-.146,.329+.342*j),.017,'brass',6,4)
        for j in range(40):
            t=j/39
            x=(2*t-1)*.762*k
            z=1.973-.174*(1-x*x)+k*.557*x
            q=g.at(x,-.204+.029*x*k,z,ry=-(.35*x+k*.557))
            q=q.at(rx=.837 if j%2 else -.613)
            q.tr(Matrix.Diagonal((1.35,1,.789,1))).tor((0,0,0),.023,.0058,'iron',10,4,'xz')
    g.b((0,-.268,1.749),(.124,.058,.142),'bronze',.01)
    g.tor((0,-.222,1.859),.051,.012,'brass',18,6,'xz')
    g.ball((0,-.304,1.735),(.011,.009,.018),'iron',8,5)
def piers(g):
    g.b((0,.119,1.791),(.372,.389,3.712),'vault',.026)
    g.lathe((0,0,0),[(.227,0),(.232,.141),(.197,.196),(.207,.284),(.176,.379),
            (.169,3.111),(.216,3.178),(.204,3.241),(.243,3.382),(.244,3.442)],'vault',17)
    for z,r,k in [(.218,.227,.037),(.366,.187,.016),(2.93,.175,.017),(3.113,.198,.019),(3.427,.239,.029)]:g.tor((0,0,z),r,k,'bronze',21,6)
    g.b((0,.023,3.518),(.58,.494,.153),'vault',.014)
def astrolabe(g):
    g.at(rx=pi/2).cyl((0,0,0),1.789,.114,'dark',88)
    for r,t,mat in [(1.843,.112,'vault'),(1.732,.033,'brass'),(1.657,.018,'bronze'),(1.556,.012,'gold'),(1.394,.048,'bronze'),
                      (1.341,.016,'brass'),(1.254,.01,'brass'),(.514,.038,'brass'),(.348,.018,'gold'),(.177,.024,'bronze')]:
        g.tor((0,-.069,0),r,t,mat,94,6,'xz')
    for j in range(144):
        a=j*tau/144
        q=g.at(0,-.087,0,ry=a)
        q.b((1.601,0,0),(.095 if j%6==0 else .051,.038,.008),'brass')
        if j%12==0:
            q.tor((1.482,-.019,.0),.041,.009,'brass',14,5,'xz')
            q.ball((1.48,-.027,.0),.018,'gold',9,5)
            for s in (-1,1):
                q.bez([(.403,0,0),(.692,0,.103*s),(1.115,0,.267*s),(1.371,0,0)],.019,'brass',6,18)
                q.line((1.212,-.023,.0),(.483,-.023,.624*s),.007,'bronze')
            q.line((.184,-.056,0),(.433,-.056,.117),.013,'gold',6)
            q.line((.184,-.056,0),(.433,-.056,-.117),.013,'gold',6)
    g.ball((0,-.112,0),(.14,.058,.14),'bronze',28,12)
def architecture():
    g=Geo()
    for j,x in enumerate((-34.35,-36.4,-38.45,-40.5,-42.55)):
        for s in (-1,1):
            instance('Treasury / corbel',piers,VA,pose(x,29.45+s*4.164,-.637,rz=0 if s==1 else pi))
        q=g.at(x,29.45,2.98,rz=pi*.5)
        for k in range(25):
            q.band((0,0,0),4.017,4.178,.298,'vault',k*pi/25+.002,(k+1)*pi/25-.002,3)
        for n in (-1,1):q.band((0,.142*n,0),4.052,4.112,.049,'bronze',n=62)
    for x in (-35.367,-37.408,-39.464,-41.513):
        for s in (-1,1):
            T=pose(x,29.45+3.877*s,-.637,rz=(0 if s==1 else pi))
            cabinet(VA,T,1.637,3.276,7,lower=.361,lanes=1,contrast=True)
            instance('Sealed · crossed chains',chains,VA,T)
            if x in (-37.408,-41.513):lamp(VA,T@pose(0,-.217,2.682),5.15,.572)
    T=pose(-42.785,29.45,-.624,rz=pi/2)
    for s in (-1,1):
        m=T@pose(2.958*s,-.36)
        cabinet(VA,m,1.656,4.002,9,lower=.171)
        instance('Sealed · crossed chains',chains,VA,m)
        instance('Treasury / corbel',piers,VA,T@pose(1.948*s,-.292))
    instance('Astrolabium · nocturnal dial',astrolabe,VA,T@pose(0,-.196,3.163))
    g.b((-39.48,29.45,7.466),(2.063,1.76,.048),'skylight')
    for j in range(-2,3):g.b((-39.474+j*.393,29.45,7.351),(.032,1.716,.083),'iron')
    # Concentric marble pavement. All vault ornaments stay outside the stair landing.
    q=g.at(-39.519,29.45,-.63,rz=pi/2)
    q.cyl((0,0,-.006),2.949,.022,'blackmarble',100)
    for r,d in [(1.548,.014),(1.938,.023),(2.353,.018),(2.711,.067),(2.817,.019),(2.897,.012)]:
        q.band((0,0,.004),r-d,r+d,.006,'brass',0,tau,140,'xy')
    for i in range(64):
        t=q.at(rz=i*tau/64)
        t.b((2.526,0,.006),(.247 if i%4==0 else .108,.009,.007),'brass')
        if i%4==0:t.face([(1.584,0,.008),(2.292,-.114,.008),(2.666,0,.008),(2.292,.114,.008)],'bronze')
    for s in (-1,1):
        g.line((-33.98,29.45+s*1.327,.029),(-35.531,29.45+s*1.327,-.543),.044,'bronze',10)
        for i in range(4):
            g.b((-33.26-.45*i,29.45+s*1.561,-.016-.16*i),(.448,.467,.129),'vault',.011)
    g.finish('Vault / rusticated arches and parquet',VA)
def mount(g):
    # Per-volume sprung cradle. Local Z is the vertical.
    g.b((0,0,.02),(.452,.426,.04),'dark',.008)
    g.b((0,0,.044),(.427,.405,.016),'brass',.004)
    g.b((0,0,.059),(.416,.397,.017),'oak',.004)
    for s in (-1,1):
        g.b((s*.146,-.177,.112),(.041,.051,.113),'brass',.006)
        g.b((s*.146,.108,.119),(.041,.043,.14),'brass',.006)
def plinth(g):
    for z,w,d,h,mat in [(-.937,3.932,1.571,.109,'vault'),(-.852,3.764,1.403,.095,'bronze'),
         (-.724,3.594,1.361,.178,'oak2'),(-.546,3.519,1.269,.44,'dark'),(-.219,3.792,1.447,.274,'walnut'),
         (-.131,4.108,1.617,.078,'bronze'),(-.073,4.196,1.657,.084,'oak2'),(-.025,4.229,1.731,.05,'walnut')]:
        g.b((0,0,z),(w,d,h),mat,.014)
    for d in (0,1,2,3):
        q=g.at(rz=d*pi/2)
        n=5 if d%2==0 else 2
        w=3.43 if d%2==0 else 1.171
        dd=.644 if d%2==0 else 1.767
        for j in range(n):
            x=((j+.5)/n-.5)*w
            panel(q,x,-dd,-.494,w/n-.079,.477,'oak2','oak',True,.043)
            flower(q.at(x,-dd-.054,-.469),.106,'brass',8)
        for j in range(n+1):
            t=q.at((j/n-.5)*w,-dd-.043,-.789)
            turn(t,(0,0,0),.516,.051,'bronze',12,1)
    g.b((0,.228,.003),(3.938,1.033,.008),'indigo',.004)
    for s in (-1,1):
        g.b((s*1.989,.021,.001),(.008,1.536,.007),'gold')
        g.b((0,.765*s,.001),(3.986,.011,.007),'gold')
        g.b((s*.627,-.426,.002),(.006,.531,.006),'brass')
    g.b((0,-.416,.009),(1.221,.648,.019),'wine',.004)
    for i in range(4):
        g.b((0,.28,.059+.108*i),(3.943-.968*i,.712,.111),'oak',.009)
        g.b((0,.28,.089+.108*i),(3.948-.968*i,.727,.009),'brass',.002)
def exhibits():
    M=ALTAR
    instance('Altar · black walnut stepped display',plinth,VA,M)
    chapters=['翡翠的排斥原理','红宝石的天作之合','蓝宝石的存在证明','紫水晶的怪奇传承','磷灰石的怠惰现象','芙蓉石的永年隔绝','黑珍珠的求爱信号']
    for j,title in enumerate(chapters):
        i=j-3;z=.114+.108*(3-abs(i))
        m=M@pose(.508*i,.262-.006*i*i,z,rz=-i*.052)
        instance('Lectern · brass stop',mount,VA,m)
        holder=block(f'0{j+1}  |  {title}',VA,m@pose(.021,-.019,.368,rx=1.129))
        jewel(VA,I,j,1.246,holder)
        def support(g):
            g.at(0,.07,.354,rx=-.33).b((0,0,0),(.398,.035,.561),'walnut',.009)
            g.at(0,.04,.354,rx=-.33).b((0,0,0),(.339,.027,.504),'dark',.007)
        instance('Lectern / folding support',support,VA,m)
        if j==1:
            g=Geo()
            g.grid(lambda u,v:(.138+.017*u+.008*sin(tau*v),-.154-.182*v,.088-.217*v),3,14,'wine')
            ribbon=g.finish('Ruby · silk bookmark',VA,m)
            ribbon.shape_key_add(name='Still')
            curl=ribbon.shape_key_add(name='Inhalation')
            for point in curl.data:
                k=max(0,(.088-point.co.z)/.217)
                point.co.x+=.014*sin(k*4.3)*k
                point.co.y+=.012*k**2
            key(curl,'value',[(f,.5+.47*sin(f/21)) for f in range(0,2061,12)])
    openbook(VA,M@pose(.018,-.41,.021,rz=-.065,rx=.067),1.416,True,2,'leather',True)
    quill(VA,M@pose(-.699,-.463,.006,rz=-.258),1.13)
    g=Geo()
    # Antique seals, a stoppered specimen vial and a small silver chain on the far side.
    for i in range(25):
        t=g.at(.726+.016*i,-.408+.13*sin(i*.21),.019,rz=.82*cos(i*.21),rx=.71*(-1)**i)
        t.tor((0,0,0),.014,.0031,'brass',10,4)
    g.cyl((1.204,-.533,.026),.094,.034,'bronze',32)
    g.tor((1.204,-.533,.039),.086,.009,'gold',32,6)
    flower(g.at(1.204,-.533,.042,rx=pi/2),.069,'brass',8)
    g.finish('Seals / gilt chain',VA,M)


def levitation():
    M=ALTAR
    for i,(x,y,z,rz,rx,ry,w) in enumerate([
        (-1.542,.021,1.257,.37,1.254,-.421,.24),(-1.192,.329,1.974,-.383,1.283,.274,.276),
        (-.501,.376,1.671,.227,1.474,-.037,.233),(.197,.225,2.382,-.227,.887,.35,.293),
        (.745,.319,1.533,.344,.872,.212,.259),(1.385,.042,2.094,-.331,1.038,.447,.27),
        (1.807,.029,1.217,.26,1.267,-.275,.279),(-.143,-.118,2.832,.328,1.316,-.08,.32)]):
        levitate(VA,M@pose(x,y,z,rz=rz,rx=rx,ry=ry),i,1667,w,.051,10.2+.48*i)
    # A ninth leaf drifts near the lens while the camera retreats.
    o=levitate(VA,M@pose(1.236,-.611,1.153,rz=-.22,rx=1.127,ry=.44),8,1932,.207,.053,10.5,False)
    o.animation_data_clear()
    key(o,'location',[(1,(-39.011,30.471,1.756)),(1744,(-38.886,30.559,1.586)),
        (1844,(-38.853,30.451,1.333)),(1904,(-38.76,30.094,.995)),(1930,(-38.631,29.891,1.018)),
        (1960,(-38.516,29.744,1.22)),(2001,(-38.481,29.513,1.411)),(2040,(-38.382,29.312,1.57))])
    key(o,'rotation_euler',[(1,(1.134,.117,1.148)),(1780,(1.264,.421,1.619)),(1900,(1.476,.506,1.439)),
                            (1964,(1.517,.733,1.218)),(2040,(1.678,.842,1.081))])
    particles(M@pose(0,0,1.986),4.748,3.073,4.623,2279,89,.00184)
    particles(M@pose(0,0,1.448),2.8,1.477,2.691,832,87,.00107)
    mist((-38.07,29.451,2.85),(9.473,8.733,6.833),'vaultAir')
def lighting():
    light('Sky channel',(-39.322,29.471,6.812),218,rgb('cedcff'),1.138,target=(-39.514,29.45,.326),rect=.916)
    light('High well / moonlit core',(-39.792,29.491,6.956),7186,rgb('d1e1ff'),.145,target=(-39.116,29.413,.144),spot=15.35)
    for y in (29.134,29.654):
        light('Sky cut',(-39.437,y,7.055),7745,rgb('e0e7ff'),.074,target=(-40.181,y-.145,.016),spot=6.1)
    light('Well · amber reflection',(-39.316,29.54,.765),1.25,HONEY,.193)
    light('Archive / blue fill',(-35.646,29.497,3.862),103,rgb('8bafff'),3.254,target=(-41.936,29.215,2.329),rect=2.996)
    light('Folio reflection',(-37.717,28.946,1.866),25,rgb('ffdfaf'),1.031,target=(-39.397,29.436,.662),rect=.627)
    light('Jade edge',(-38.097,30.971,1.974),6,rgb('ffcf88'),.517,target=(-39.483,30.512,.817),rect=1.21)
    light('Cold rim',(-40.738,30.621,1.753),37,rgb('acc6ff'),.974,target=(-38.921,29.468,.182))
    light('Astrolabe · bounce',(-41.59,29.476,3.989),19,rgb('9cb7f8'),.821,target=(-42.862,29.48,1.766))
    light('Stairhead · spill',(-34.926,29.237,2.851),78,rgb('adcbff'),2.016,target=(-33.532,29.487,-.305))
def construct():
    architecture();exhibits();levitation();lighting()

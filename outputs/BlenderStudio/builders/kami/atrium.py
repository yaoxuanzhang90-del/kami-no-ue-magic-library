"""Sixteen-sided reading room, raised winter garden and an escapement."""
from shell import *
from furniture import *
from archive import cabinet
C=pose(0,7.2,0)
def polar(a,r,z):
    return (r*cos(a),r*sin(a),z)

def marble():
    g=Geo()
    g.cyl((0,0,-.015),7.268,.024,'marble',128)
    for j in range(32):
        a=j*tau/32;b=a+tau/32
        for i,(r1,r2) in enumerate([(1.02,1.34),(1.34,1.67),(1.69,2.74),(2.77,3.21),(3.22,3.98),(4,4.79),(4.82,5.23),(5.24,6.06),(6.06,7.17)]):
            mat='marble'
            if (i in (1,6) and j%2) or i==3:mat='blackmarble'
            g.band((0,0,-.018),r1+.006,r2-.006,.042,mat,a+.0006,b-.0006,5,'xy')
        for i in (0,1):
            delta=0 if i==0 else (b-a)*.5
            t=g.at(rz=a+delta)
            t.face([(1.647,-.119,.004),(2.705 if i==0 else 2.17,0,.004),(1.647,.119,.004)],'blackmarble')
            t.face([(1.647,-.082,.0047),(2.529 if i==0 else 2.09,0,.0047),(1.647,0,.0047)],'brass')
        t=g.at(rz=a+(b-a)*.5)
        for r,s,mat in [(2.99,.13,'marble'),(5.02,.11,'brass'),(1.493,.085,'brass')]:
            t.face([(r-s,0,.004),(r,-.157,.004),(r+s,0,.004),(r,.157,.004)],mat)
        t.b((3.65,0,.003),(.58,.016,.005),'blackmarble')
    for j,r in enumerate([1.28,1.305,1.63,1.672,2.575,2.733,2.769,2.814,3.176,3.23,3.976,4.03,4.793,4.849,5.201,5.25,6.048]):
        g.band((0,0,.0014),r-.01,r+.01,.006,'blackmarble' if j%4==0 else 'brass',0,tau,128,'xy')
    g.finish('Compass rose · inlaid Verona marble',AT,C)

def observatory():
    g=Geo()
    g.lathe((0,0,.005),[(1.049,0),(1.08,.056),(1.059,.109),(.967,.133),(.919,.226),(.91,.277),
                  (.864,.307),(.851,.712),(.883,.78),(.96,.79),(.98,.841),(1.017,.877),(1.01,.931)],'walnut',12,True,False)
    for r,z in [(1.04,.125),(.908,.26),(.898,.782),(1.022,.908),(.56,.941)]:
        g.tor((0,0,z),r,.013,'brass',24,8)
    g.cyl((0,0,.936),.978,.032,'blackmarble',48)
    g.tor((0,0,.956),.85,.012,'gold',68)
    for j in range(12):
        q=g.at(rz=(j+.5)*tau/12)
        q.b((0,-.836,.535),(.357,.043,.402),'dark',.011)
        panel(q,0,-.86,.524,.302,.331,wood='oak2',rail='walnut',brass=True)
        flower(q.at(0,-.914,.521),.096,'brass',6)
        turn(q,(-.206,-.829,.259),.519,.037,'oak',9)
        for k in range(5):
            t=g.at(rz=(j*5+k)*tau/60)
            t.b((.782,0,.956),(.113 if k==0 else .052,.008,.004),'gold')
    g.lathe((0,0,.95),[(.27,0),(.29,.041),(.231,.068),(.221,.088),(.137,.119),(.096,.158),
                       (.127,.177),(.122,.196),(.065,.259),(.037,.382)],'brass')
    g.line((0,0,1.11),(0,0,2.61),.019,'brass',16)
    for s in (-1,1):
        t=g.at(rz=pi if s==1 else 0)
        t.bez([(.159,0,1.038),(.191,0,1.28),(.718,0,1.076),(.718,0,1.76)],.031,'brass',10,24)
        t.ball((.712,0,1.767),.087,'bronze')
    g.finish('Armillary · zodiac plinth',AT,C)
    moving=block('Armillary • sidereal drive',AT,C@pose(0,0,1.836))
    key(moving,'rotation_euler',[(1,(0,0,-.415)),(2040,(0,0,3.194))])
    g=Geo()
    for k,(r,a,b,m) in enumerate([(.604,.74,.209,'gold'),(.694,1.55,.49,'brass'),(.572,-.493,.71,'brass'),(.511,.426,-.877,'gold'),(.438,0,.321,'bronze')]):
        q=g.at(rx=a,ry=b,rz=.271*k)
        q.band((0,0,0),r-.014,r+.014,.062 if k%2 else .028,m,0,tau,88,'xy')
        if k in [1,3]:
            for j in range(96):
                t=q.at(rz=j*tau/96)
                t.b((r+.016,0,-.01),(.006,.007,.041 if not j%4 else .021),'dark')
            for s in (-1,1):q.tor((0,0,.032*s),r,.009,'gold',88,6)
        if k!=1:
            a=k*3.17
            v=polar(a,r,0)
            q.ball(v,.052+.015*k,('brass','silver','gold','indigo','bronze')[k])
            q.line((0,0,0),v,.009,'brass')
    g.ball((0,0,0),.158,'gold',32,18)
    for i in range(4):g.at(rx=i*pi/4).tor((0,0,0),.158,.007,'bronze',36,5)
    g.finish('Armillary  ·  planetary rings',AT,parent=moving)
    openbook(AT,C@pose(0,-.651,.953,rz=.169),.782,False,1,'dark',False)
    for j in range(2):jewel(AT,C@pose(.621,.07,.955+j*.069,rz=.249+j*.11),[2,0][j],.8)
def baluster(g):
    turn(g,(0,0,0),.806,.039,'walnut',10,1)
    g.b((0,0,.044),(.106,.106,.079),'oak',.009)
    g.b((0,0,.815),(.082,.082,.089),'oak2',.006)
    g.cyl((0,0,.284),.036,.021,'brass',10)
def newel(g):
    g.b((0,0,.456),(.139,.139,.859),'walnut',.01)
    for z,w,h,m in [(.142,.21,.281,'oak'),(.293,.189,.058,'walnut'),(.777,.184,.057,'oak2'),
                       (.856,.21,.106,'oak'),(.931,.169,.067,'brass')]:
        g.b((0,0,z),(w,w,h),m,.009)
    g.ball((0,0,1.006),.082,'brass',14,8)
def stairs():
    g=Geo()
    a0=-pi/2-.54
    end=a0-32*.059
    # guardrail leaves the true landing open
    for z,r,k,mat in [(5.055,5.51,.101,'walnut'),(5.203,5.472,.034,'brass'),(5.414,5.492,.045,'walnut'),
                        (5.485,5.562,.062,'oak'),(6.269,5.56,.066,'walnut'),(6.217,5.565,.037,'brass')]:
        if z<5.45:g.tor((0,0,z),r,k,mat,142,8)
        else:g.sweep([polar(end+.213+i*(tau-.246)/207,r,z) for i in range(208)],k,mat,10)
    for i in range(153):
        a=end+.213+i*(tau-.246)/152
        base=C@pose(*polar(a,5.567,5.417),rz=a)
        if not i%8:instance('Newel',newel,AT,base)
        else:instance('Turned banister',baluster,AT,base)
    for r in [4.169,5.458]:
        for j in range(32):
            a=a0-(j+.5)*.059
            m=C@pose(*polar(a,r,(j+1)*5.42/32),rz=a)
            if not j%8 or j==31:instance('Newel',newel,AT,m)
            else:instance('Turned banister',baluster,AT,m)
            g.line(polar(a,r,(j+.8)*5.42/32+.741),polar(a,r,(j+.5)*5.42/32+.964),.027,'walnut',9)
        for h,k,material in [(1.022,.056,'walnut'),(.952,.018,'brass'),(-.103,.109,'oak')]:
            g.sweep([polar(a0-j*.01475,r,h+j*5.42/128) for j in range(129)],k,material,10)
    for j in range(32):
        t=g.at(rz=a0-.059*j)
        t.b((4.844,0,(j+.496)*5.42/32),(1.47,.061,.176),'oak2',.007)
        t.b((4.84,.017,(j+.93)*5.42/32),(1.476,.067,.033),'walnut',.008)
    # pier and splayed bearing struts at the foot and landing
    for j in [11,21,30]:
        a=a0-j*.059
        q=g.at(rz=a)
        h=j*5.42/32-.08
        turn(q,(4.494,0,0),h,.159,'oak',16)
        q.b((4.832,0,h),(1.22,.19,.199),'walnut',.014)
    g.finish('Gallery · guard and stair strings',AT,C)


def arcades():
    def lower(g):
        pediment(g,2.476,.733)
    def upper(g):
        g.b((0,.126,1.995),(2.751,.121,.833),'wine')
        for s in (-1,1):
            t=g.at(.656*s,0,1.676)
            t.band((0,0,0),.584,.663,.198,'walnut',n=24)
            t.band((0,-.033,0),.552,.568,.211,'brass',n=26)
            t.b((0,0,-.006),(1.235,.213,.071),'oak',.009)
            t.tor((0,0,.213),.176,.017,'gold',24,6,'xz')
            for i in range(5):
                a=i*pi/4;t.line((.192*cos(a),0,.209+.18*sin(a)),(.51*cos(a),0,.096+.426*sin(a)),.013,'brass')
        for i in (-1,0,1):
            g.b((i*1.308,.0,.858),(.123,.22,1.74),'walnut',.02)
            g.b((i*1.308,-.012,1.65),(.184,.262,.129),'oak2',.014)
            g.b((i*1.308,-.055,.174),(.158,.231,.315),'oak2',.01)
    for j in range(16):
        a=j*tau/16
        T=C@pose(6.689*sin(a),-6.689*cos(a),0,rz=a+pi)
        if j not in (0,8):
            cabinet(AT,T,2.453,4.218,9,lower=.362,lanes=2)
            instance('Rotunda · lower crown',lower,AT,T@pose(0,0,4.203))
        else:
            g=Geo()
            g.band((0,.109,3.42 if j==8 else 3.835),1.603,1.712,.199,'oak' if j==8 else 'trim')
            g.finish('Gate / archivolt',AT,T@pose(0,.322,0))
        T2=T@pose(0,.04,5.42)
        cabinet(AT,T2,2.555,1.717,4,lower=.132,lanes=2,contrast=True)
        instance('Paired fanlights',upper,AT,T2@pose(0,-.112,0))
        a+=tau/32
        q=C@pose(6.835*sin(a),-6.835*cos(a),0,rz=a+pi)
        instance('Rotunda pier',lambda g:pier(g,4.821,.253,splendid=False),AT,q)
        if j%2==0:lamp(AT,q@pose(0,-.15,2.69),26,.884)
        if not j%2:
            pos=C@V((5.967*sin(a),-5.967*cos(a),6.788))
            light('Gallery · lantern pool',pos,29,WARM,.314)
    g=Geo()
    for z,r,k,mat in [(4.904,6.621,.132,'walnut'),(5.03,6.477,.09,'brass'),(7.812,6.324,.151,'walnut'),
                   (7.978,6.267,.055,'gold'),(8.102,6.249,.079,'oak'),(8.215,6.34,.122,'bronze')]:
        g.tor((0,0,z),r,k,mat,128,8)
    for i in range(144):
        t=g.at(rz=tau*i/144)
        t.b((6.265,0,7.911),(.215,.162,.133),'oak2',.012)
    for j in range(24):
        q=g.at(rz=j*tau/24)
        q.sweep([(6.423*cos(t),0,8.194+2.361*sin(t)) for t in [i*pi*.5/28 for i in range(29)]],.019,'brass',6)
        q.bez([(6.211,0,7.802),(6.148,0,8.297),(5.883,0,8.875),(5.314,0,9.481)],.059,'iron',7,15)
        t=q.at(rz=pi/24)
        t.sweep([(6.457*cos(t),0,8.194+2.406*sin(t)) for t in [i*pi/48 for i in range(21)]],.014,'bronze',6)
        for s in (-1,1):
            q.bez([(6.388,0,8.293),(6.42,s*.331,8.34),(6.105,s*.345,8.876),(6.182,s*.771,8.753)],.022,'iron')
            q.at(5.67,s*.344,9.327,rz=pi/2).tor((0,0,0),.175,.018,'brass',22,5,'xz')
    for k,r in enumerate([.373,.611,.997,1.644,3.382,5.602]):
        g.tor((0,0,8.172+2.404*sqrt(1-(r/6.446)**2)),r,.035,'brass',120,7)
    for j in range(12):
        t=g.at(rz=tau*j/12)
        for s in (-1,1):t.bez([(.019,0,10.501),(.96,.18*s,10.541),(1.297,.386*s,10.501),(1.598,0,10.506)],.042,'iron',8)
    g.lathe((0,0,10.426),[(.042,-.078),(.153,0),(.184,.06),(.374,.097),(.492,.147),(.343,.263),(.193,.356),(.063,.587)],'brass',36)
    g.finish('Conservatory crown / glazing bars',AT,C)
def construct():
    marble();observatory();stairs();arcades()
    light('Sky through rotunda',(0,7.2,10.062),1050,rgb('d6e3ff'),7.609,target=(0,7.2,0))
    light('Afternoon through glass',(-5.33,13.784,15.716),48596,rgb('ffe1b6'),.416,target=(-.314,7.2,.72),spot=27)
    light('Vestibule fill',(-.165,2.4,4.219),181,rgb('fff4dd'),3.728,target=(0,11.334,2.84))
    light('Reflected pool',(0,6.906,1.193),49,rgb('ffdaa1'),2.52,target=(0,7.2,8.015))
    light('Between the ribs',(-3.312,9.889,9.749),16560,rgb('ffe0af'),.177,target=(.119,7.63,.351),spot=8.72)
    light('Window / upper flight',(-2.011,10.331,9.951),12540,rgb('ffebca'),.117,target=(.944,7.734,.11),spot=6.8)
    mist((0,7.2,4.37),(13.6,14.23,8.494))
    particles(pose(0,7.2,4),8.69,12.4,7.63,1958,321,.0021)

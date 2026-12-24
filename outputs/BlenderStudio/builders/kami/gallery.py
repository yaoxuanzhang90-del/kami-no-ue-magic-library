"""The long gallery and a lived-in bedroom seen through the partly open door."""
from shell import *
from archive import cabinet
from furniture import *
def dado(col,T,w,h,sections=None):
    n=sections or max(1,round(w/.728));d=w/n
    def build(g):
        g.b((0,.029,.561),(w,.072,1.122),'oak')
        for z,k,t,mat in [(.073,.118,.142,'walnut'),(.16,.086,.055,'oak2'),(1.043,.097,.096,'oak2'),(1.133,.15,.091,'walnut'),
                           (h-.317,.116,.124,'walnut'),(h-.171,.176,.167,'oak'),(h-.055,.29,.116,'oak2')]:
            g.b((0,-.017,z),(w,k,t),mat,.009)
        for i in range(n):
            x=-w/2+(i+.5)*d
            panel(g,x,-.031,.592,d-.061,.73,'oak2','walnut',False,b=.041)
            g.b((x+d/2,-.043,.547),(.049,.061,.981),'oak',.007)
    instance('Wainscot · %.3f / %.3f / %d'%(w,h,n),build,col,T)
def standing(g):
    g.lathe((0,0,0),[(.253,.002),(.274,.016),(.258,.036),(.219,.054),(.194,.058),(.153,.091),(.097,.127),(.073,.168),
                     (.052,.217),(.057,.26),(.054,.29),(.031,.316),(.023,1.434),(.038,1.561),(.109,1.591),(.078,1.663),(.018,1.86)],'brass',24)
    for z,r in [(.054,.212),(.19,.073),(.306,.052),(1.44,.036),(1.527,.047),(1.566,.075)]:g.tor((0,0,z),r,.007,'gold',24)
    g.lathe((0,0,1.738),[(.343,-.122),(.343,-.103),(.181,.306),(.169,.302),(.327,-.107)],'silk',52,False)
    for j in range(39):
        q=g.at(rz=tau*j/39)
        q.line((.344,0,1.62),(.18,0,2.04),.004,'linen',5)
    for z,r in [(1.617,.343),(2.042,.177)]:g.tor((0,0,z),r,.009,'brass',43)
    g.ball((0,0,1.823),.095,'flame')
def chest(g,w=1.4):
    g.b((0,0,.622),(w,.573,1.125),'oak',.016)
    g.b((0,0,1.203),(w+.074,.683,.077),'walnut',.014)
    for i in range(5):
        z=.212+i*.21
        g.b((0,-.307,z),(w-.079,.085,.196),'oak2',.005)
        for s in (-1,1):
            q=g.at(x=s*w/4,y=-.359,z=z)
            q.ball((0,0,0),(.023,.034,.021),'brass',10,5)
            q.tor((0,-.032,-.022),.032,.005,'brass',16,6,'xz')
    for i in (-1,1):
        for j in (-1,1):g.ball((i*(w/2-.054),j*.25,.091),(.073,.066,.094),'oak',10,6)
def bedsteads(g):
    for s in (-1,1):
        for y in (-1.204,1.204):turn(g,(s*.918,y,0),.397,.089,'walnut',14,1)
        g.b((s*.956,0,.42),(.121,2.589,.354),'oak',.019)
        g.b((0,s*1.237,.424),(1.939,.114,.369),'oak2',.014)
    g.b((0,1.244,1.114),(2.107,.129,1.652),'rosewood',.019)
    g.b((0,1.237,1.96),(2.191,.182,.092),'walnut',.013)
    for j in range(5):panel(g,.388*(j-2),1.161,1.282,.349,1.124,'rosewood','oak2')
    pillow(g,(0,0,.655),1.938,2.422,.35,'cambric',.196,'hessian',.008)
    # Rolled turnover and the quilt falling over the end of the mattress
    def quilt(u,v):
        a=u*2-1;b=v*2-1
        z=.878-.405*abs(a)**16-.29*(1-v)**23+.037*sin(8*a+4.9*v)*sin(v*pi)+.009*cos(a*64+v)*a*a
        return 1.133*signed(a,.887),1.148*b-.137,z+.013*sin(b*11+a*3)
    g.grid(quilt,72,43,'hessian')
    g.grid(lambda u,v:V(quilt(u,.813+v*.175))+V((0,.0,.01+.073*sin(v*pi))),51,9,'cambric')
    g.grid(lambda u,v:V(quilt(u,.046+v*.25))+V((0,.0,.012+.03*sin(v*pi))),61,14,'runner')
    for j in (-1,1):
        p=g.at(.475*j,.883,1.088,rx=1.197,ry=.08*j,rz=.084*j)
        pillow(p,(0,0,0),.906,.598,.277,'cambric',.516,'hessian',.005)
        p=g.at(j*.305,.537,1.037,rx=1.116,ry=-.133*j,rz=.156*j)
        pillow(p,(0,0,0),.51,.438,.234,'moss' if j==1 else 'runner',.481,'dark',.004)
def bedroom():
    ceiling(CO,pose(-18.864,33.574,3.701),7.539,6.193,4,4)
    dado(CO,pose(-18.899,36.542,0),7.507,3.552)
    dado(CO,pose(-15.25,33.563,0,rz=-pi/2),5.877,3.588)
    for x in (-22.149,-16.917):cabinet(CO,pose(x,35.993,0),1.826,3.31,6,lanes=2,lower=.437)
    cabinet(CO,pose(-22.155,33.698,0,rz=pi/2),3.356,3.374,6,lanes=3,lower=.441)
    instance('Chest of drawers',chest,CO,pose(-15.744,33.129,0,rz=-pi/2))
    # This is Yoruko's private reading chair. It belongs to the bedroom shown
    # through the gallery door, while the matching chairs in HA remain public
    # library seating. The green velvet follows the original bedroom reference.
    seat=instance('Yoruko · private reading chair',chair,CO,pose(-17.29,34.565,.004,rz=-.697),label='Yoruko · private reading chair')
    for slot in seat.material_slots:
        if slot.material==MATS['hide']:slot.link='OBJECT';slot.material=MATS['green']
    rug(CO,pose(-19.59,33.622,0),3.592,2.639)
    instance('The bed · turned headboard',bedsteads,CO,pose(-19.513,34.826,.012))
    instance('Bedroom  ·  light',standing,CO,pose(-20.976,35.167,0))
    light('Uplighter',(-20.972,35.116,1.795),42,WARM,.294)
    instance('Nightstand',lambda q:table(q,.727,.671,.769),CO,pose(-18.123,35.342,0))
    jewel(CO,pose(-18.121,35.382,.77,rz=-.286),3,.74)
    cup(CO,pose(-17.918,35.171,.77,rz=.585))
    lamp(CO,pose(-18.169,36.505,1.904),21,.667)
    framed(CO,pose(-19.497,36.542,2.703),1.093,.858,436534)
    framed(CO,pose(-15.244,33.062,2.311,rz=-pi/2),1.136,.739,437853)
    fixture(CO,(-19.08,33.715,2.856),3.54,4,.579,12)
    light('Sheer curtains · bounce',(-17.39,32.383,3.207),255,rgb('fff8e6'),2.377,target=(-19.837,35.362,1.035),rect=1.969)
    light('Page / amber',(-21,34.29,1.723),48,HONEY,.417)
    # Door is already on its hinge in the world shell.
    g=Geo()
    q=g.at(-20.35,30.45,0,rz=1.474)
    for s in (-1,1):
        for x in (.607,1.597):
            for h,z in [(1.161,.762),(1.132,2.025)]:
                t=q.at(x,.043*s,z,rz=pi if s==1 else 0)
                panel(t,0,0,0,.86,h,wood='oak2',brass=True,b=.082)
        q.ball((2.062,.109*s,1.217),.057,'brass',17,9)
        q.line((2.062,0,1.216),(2.062,.129*s,1.216),.028,'gold')
    g.finish('Bedroom door / raised fields',CO)
def corridor():
    ceiling(CO,pose(-18.481,29,3.77),11.064,2.837,7,2)
    dado(CO,pose(-18.496,27.681,0,rz=pi),10.637,3.637)
    for x,w in [(-22.124,3.266),(-15.702,4.668)]:dado(CO,pose(x,30.302,0),w,3.631)
    g=Geo()
    g.b((-18.472,29,.007),(12.484,1.948,.015),'runner',.004)
    for s in (-1,1):
        for k,d in enumerate([.91,.885,.835,.723,.704]):
            g.b((-18.472,29+d*s,.017),(12.39,.009 if k!=2 else .068,.005),'hide' if k==2 else 'paper')
        for j in range(138):g.b((-24.569+j*.089,29+.824*s,.021),(.033,.033,.006),'paper',ang=.785)
        for x in (-23.471,-21.1,-17.233,-14.532):
            g.b((x,29+s*1.272,1.837),(.133,.152,3.637),'oak2',.013)
            g.b((x,29+s*1.278,1.167),(.216,.273,.112),'walnut',.016)
    g.finish('Burgundy runner with gold key borders',CO)
    for x in [-14.813,-18.374,-22.16]:
        fixture(CO,(x,29,2.677),3.581,4,.543,15.2,.347)
    for x,z,w,h,code in [(-15.783,2.36,1.392,.897,437853),(-19.29,2.322,1.629,1.181,436535),(-22.145,2.297,.942,1.147,435882)]:
        framed(CO,pose(x,27.712,z,rz=pi),w,h,code)
    for x,w,h,code in [(-15.729,.89,1.079,435882),(-22.246,1.187,.97,436534)]:
        framed(CO,pose(x,30.306,2.193),w,h,code)
    for x in (-17.324,-21.237):lamp(CO,pose(x,30.134,1.851),13,.646)
    light('End of corridor',(-23.62,28.816,2.8),63,rgb('eeeeff'),1.85,target=(-14.107,29,1.113))
    for x in (-14.879,-18.474,-22.145):light('Candlelight on runner',(x,29,2.454),67,HONEY,1.84,target=(x,29,.237),rect=1.67)
    light('Across the runner',(-13.762,29.341,2.697),75,rgb('ffe4be'),1.956,target=(-20.125,29.041,1.611))
def construct():
    corridor();bedroom()

"""Physical astronomical clock, spatial constellations and book light, all in metres.
The same seven stones appear above the orrery, on the lock and in the archive."""
from shell import *
from surface import base,rgb,rgba,mathN,link
from illuminations import sheet
from ornament import pier
from sanctum import ALTAR
from tour180 import fcurve_map
FIRE='Electrum · illuminated'
LINE='Sun · line of longitude'
MIST='Starlight · frosted'
ENAMEL=['65efce','ff7358','71b7ff','d196ff','65eaff','ffb9c0','fff2ca']
SHADES=['Ecliptic · '+str(i+1) for i in range(7)]
Z='09b  |   Constellations · seven seals'
def frame(t):return 1+round(24*t)
def animate(o,prop,values):
    key(o,prop,[(frame(t),v) for t,v in values])
def spin(o,velocity,axis=2,phase=0):
    initial=list(o.rotation_euler)
    def v(t):
        r=initial[:];r[axis]=r[axis]+phase+velocity*t;return tuple(r)
    animate(o,'rotation_euler',[(-1,v(-1)),(181,v(181))])
    for curve in fcurve_map(o.animation_data.action).values():
        for k in curve.keyframe_points:k.interpolation='LINEAR'
def falloff(o,levels):
    animate(o,'scale',[(t,(v,v,v)) for t,v in levels])
def emissive(name,col,strength):
    t,b=base(name,col,.31,.21,.23,emit=strength)
    m=MATS[name]
    if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
    return b.inputs['Emission Strength']
def spark(g,p,r,mat,elong=1):
    q=g.at(*p)
    q.add([(0,0,r*elong),(0,0,-r*elong),(-r,0,0),(0,r,0),(r,0,0),(0,-r,0)],
          [(0,3,2),(0,4,3),(0,5,4),(0,2,5),(1,2,3),(1,3,4),(1,4,5),(1,5,2)],mat,True)
def stars(name,T,h,w,n,seed,speed,rad=.004,phase=0,coil=1.11,mat=FIRE):
    rng=random.Random(seed)
    g=Geo()
    for j in range(n):
        t=(j+rng.random())/n;a=t*tau*coil+rng.gauss(0,.291)
        r=w*(.19+.81*t**.67)*rng.uniform(.76,1.147)
        p=(r*cos(a),r*sin(a),h*t)
        spark(g,p,rad*rng.uniform(.22,1.134),mat if j%5 else MIST,rng.uniform(1,1.64))
    o=g.finish('Dust · '+name,Z,T)
    o.visible_shadow=False
    spin(o,speed,phase=phase)
    return o
def drum():
    # A functional pipe-organ front and window sit in front of the gallery. The upper aisle stays open.
    g=Geo()
    for s in [-1,1]:
        t=g.at(s*1.697,0,0)
        t.b((0,.026,2.732),(.366,.359,5.426),'rosewood',.018)
        t.b((0,-.147,3.781),(.224,.058,3.201),'oak2',.01)
        t.b((0,0,.322),(.536,.553,.614),'walnut',.034)
        for h in [.061,.55,.686,2.779,3.061,5.332,5.526]:
            t.b((0,-.049,h),(.564,.561,.091),'oak2',.011)
            t.b((0,-.033,h+.039),(.519,.594,.021),'brass',.002)
        for k in (-1,0,1):
            t.cyl((.09*k,-.202,1.694),.039,2.092,'oak',16)
        for j in range(6):
            u=g.at((.811+j*.121)*s,-.132,3.241+.043*j)
            h=2.131-.111*j
            u.cyl((0,0,h/2),.054,h,'brass',16)
            u.cyl((0,0,.03),.055,.289,'bronze',12,.032)
            for z in [.188,.321,h-.104]:
                u.tor((0,0,z),.057,.006,'gold',18,5)
            u.b((0,-.055,.273),(.045,.007,.069),'dark',.002)
    g.b((0,.049,4.583),(3.038,.226,1.967),'oak',.013)
    g.b((0,.055,3.491),(2.96,.199,.52),'walnut',.009)
    for k in range(9):
        z=3.017+.132*(4-abs(k-4))
        q=g.at((k-4)*.165,-.148,z)
        q.cyl((0,0,.452),.072,.896,'bronze',17)
        q.cyl((0,0,-.041),.071,.168,'brass',16,.038)
        q.tor((0,0,.028),.074,.008,'gold',16,5)
    for s in [-1,1]:
        t=g.at(0,-.281,3.327,ry=s*.529)
        t.b((s*.935,0,0),(1.976,.267,.174),'oak2',.018)
        t.b((s*.923,-.141,.048),(1.963,.027,.038),'brass',.004)
        t.b((s*.921,-.134,-.101),(1.935,.036,.037),'walnut',.006)
        for j in range(13):
            t.b((s*(.18+.13*j),-.053,-.119),(.064,.164,.113),'oak',.008)
    for z,w,d,k,m in [(5.481,3.698,.179,.496,'walnut'),(5.555,3.887,.072,.526,'oak2'),(5.621,3.977,.051,.553,'brass'),
                 (5.912,3.745,.519,.431,'oak'),(6.188,3.889,.088,.467,'walnut'),(6.296,4.03,.136,.575,'oak2')]:
        g.b((0,-.059,z),(w,k,d),m,.009)
    for i in range(15):
        q=g.at((i-7)*.231,-.278,5.903)
        q.b((0,0,0),(.169,.033,.332),'dark',.01)
        q.at(0,-.024,.0).tor((0,0,0),.068,.011,'brass',16,5,'xz')
        q.ball((0,-.036,0),.031,'bronze',10,6)
    t=g.at(0,-.213,4.485)
    t.at(rx=pi/2).cyl((0,0,0),.945,.123,'walnut',80)
    t.at(rx=pi/2).cyl((0,0,.074),.771,.026,'blackmarble',80)
    for r,k,m in [(.959,.061,'oak2'),(.909,.017,'gold'),(.827,.041,'brass'),(.751,.009,LINE),(.591,.025,'gold'),(.56,.012,'brass'),(.182,.026,'brass')]:
        t.tor((0,-.099,0),r,k,m,80,7,'xz')
    t.ball((0,-.153,0),(.134,.034,.134),FIRE,28,12)
    for j in range(60):
        q=t.at(0,-.117,0,ry=tau*j/60)
        q.b((.674,0,0),(.085 if j%5 else .116,.012,.014 if j%5 else .043),'gold',.003)
        if j%5==0:
            q.ball((.815,-.067,0),.023,MIST,10,7)
            for s in [-1,1]:
                q.bez([(.195,0,0),(.313,0,s*.058),(.465,0,s*.124),(.56,0,0)],.013,'brass',6,14)
    T=pose(0,12.075,0)
    g.finish('Meridian · pipe organ and astronomical dial',AT,T)
    g=Geo()
    for s in (-1,1):
        g.beam((-.1,-.199,0),(.708,-.199,.029*s),.025,.021,'gold')
        g.line((.643,-.199,.072*s),(.75,-.199,0),.016,'gold')
    g.ball((0,-.207,0),.054,'brass')
    o=g.finish('Meridian · brass hand',AT,T@pose(0,-.216,4.485))
    spin(o,tau/60,1,-1.01)
    light('Candlelit organ',(0,10.773,3.927),57,rgb('ffbc63'),1.427,target=(0,11.824,4.322),rect=2.293)
    light('Rose · dial',(.0,11.527,4.482),7,rgb('ffbf55'),.19)
def heavens():
    C=pose(0,7.2,2.005)
    # Keplerian trails, each set is a single reusable moving mesh, centred well inside the twin stair.
    randomizer=random.Random(944)
    for i in range(3):
        g=Geo()
        r=.942+i*.199
        local=g.at(rx=[.782,-.428,.173][i],ry=.392-.208*i,rz=i*2.619)
        local.tor((0,0,0),r,.0029 if i else .004,LINE,158,5)
        for j in range(84):
            t=local.at(rz=j*tau/84)
            if j%4==0:t.line((r-.021,0,0),(r+.022,0,0),.0019,'gold',5)
            elif i==2:spark(t,(r,0,0),.0057,FIRE)
        for h in range(3 if i==0 else 2):
            j=0 if i==0 else 3+(i-1)*2
            j+=h
            u=local.at(rz=h*tau/(3 if i==0 else 2)+i*.72)
            v=u.at(r,0,0,rx=j*.46)
            radius=.043+.009*(j%3)
            v.ball((0,0,0),radius,SHADES[j],20,11)
            v.tor((0,0,0),radius*.963,.006,'gold',25,6)
            v.at(ry=1.323).tor((0,0,0),radius*1.36,.004,'brass',25,6)
            for k in range(57):
                a=-randomizer.random()**1.38*.71
                p=u.at(rz=a)
                spark(p,(r+randomizer.gauss(0,.015),0,randomizer.gauss(0,.013)),.008*randomizer.uniform(.176,1),SHADES[j])
        o=g.finish('Ephemeris · planet track %02d'%i,Z,C)
        spin(o,[.301,.253,.193][i],phase=i*.35)
    light('Ephemeris · sun',(0,7.16,2.087),7,rgb('ffae43'),.221)
    for i in range(3):
        stars('brass dust · %d'%i,C@pose(0,0,-.845),3.046,1.6,143,123+i,.127-.072*i,.0075,i*2.2,.817+i*.05)
    # Five real hand-curled vellum leaves rising in an interrupted spiral.
    for j in range(5):
        angle=1.027*j-.032
        r=1.559+.1*cos(j)
        z=2.011+.447*j
        carrier=block('Library · rising orbit %d'%j,Z,pose(0,7.2,z))
        spin(carrier,.128+.007*j,phase=angle)
        def curl(u,v,w,d):
            a=u-.5;b=v-.5
            return ((a+.15*b*b)*w,b*d,w*(.54*a*a-.841*b*b+.811*a*b+.057*sin(b*5.41+j)))
        v=sheet('Vellum · wanderer %d'%j,Z,pose(r,0,0,rx=1.21,ry=.257*j,rz=1.21),
                .261+j*.013,.362+j*.018,curl,'lit'+str(j%4),carrier,19,21)
        keys=[i for i in range(0,184,2)]
        animate(v,'location',[(t,(r+.055*sin(t*.55+j),.11*cos(.716*t+j),.166*sin(t*.649+j))) for t in keys])
        animate(v,'rotation_euler',[(t,(1.093+.17*sin(t*.817+j),.326*cos(t*.69+j),.65*t+j+.23*sin(.461*t))) for t in keys])
def gilding():
    for j in range(4):
        t=MATS['lit'+str(j)].node_tree
        strength=t.nodes.get('Principled BSDF').inputs['Emission Strength']
        source=strength.links[0].from_socket
        a=mathN(t,'MULTIPLY',source,4.21,96,-594)
        link(t,a,strength)
        t.nodes.get('Principled BSDF').inputs['Emission Color'].default_value=rgba('ffbe55')
        value=next(x for x in t.nodes if x.label=='Ink • moving glint').outputs[0]
        # Existing glints run across the sheets. One final, clearly readable sweep on ARS MEMORIAE.
        if j==2:
            value.default_value=-.143;value.keyframe_insert('default_value',frame=frame(172.09))
            value.default_value=.499;value.keyframe_insert('default_value',frame=frame(173.53))
            value.default_value=1.12;value.keyframe_insert('default_value',frame=frame(174.92))
    for i in range(3):
        stars('sunlit script · %d'%i,pose(0,31.66,1.169),1.762,.898,58,314+i,.244-i*.125,.0058,2*i,.785)
    # Shaft lights supplement the transmitted sunlight but do not blow out the carpet.
    for ob in list(S.objects):
        if ob.name.startswith('Rose · filtered daylight'):
            ob.data.volume_factor=3.26
            ob.data.spot_blend=.596
            ob.data.shadow_soft_size=.069
    for name,base in [('Luminous vellum',4.0),('Rose reflection',162)]:
        data=bpy.data.objects[name].data
        if name.startswith('Luminous'):
            animate(data,'energy',[(70,base),(76,base*1.21),(82,base*.857),(85.66,base*2.58),(88.33,base)])
        else:data.energy=base
    T=pose(-17.54,33.321,.853)
    stars('light over the papasan',T,.431,.309,34,516,.519,.00411,.97,.741)
    q=light('A warm page',(-17.514,33.377,1.035),.492,rgb('ffae45'),.152)
    animate(q.data,'energy',[(116,.19),(118,.61),(120.14,1.72),(121.82,.39)])
def sign(g,r,m,t,seven=True):
    for k in [1,.936,.414]:
        g.tor((0,0,0),r*k,t*(1 if k==1 else .57),m,124,5,'xz')
    n=7 if seven else 12
    for i in range(n):
        q=g.at(ry=i*tau/n)
        q.ball((0,0,r),t*3.86,m,9,7)
        q.line((0,0,r*.94),(-r*.94*sin(tau*2/n),0,r*.94*cos(tau*2/n)),t*.57,m,5)
        for s in (-1,1):
            q.bez([(0,0,r*.419),(r*.157*s,0,r*.569),(r*.104*s,0,r*.771),(0,0,r*.932)],t*.81,m,5,16)
        for j in range(8):
            u=q.at(ry=j*tau/(n*8))
            u.line((0,0,r*1.034),(0,0,r*(1.107 if j%4==0 else 1.062)),t*.65,m,5)
def keyhole():
    slide=bpy.data.objects['03 · A shelf gives way']
    lightkey='The seventh seal'
    b=emissive(lightkey,'ffb241',3.61)
    g=Geo()
    sign(g,.394,lightkey,.00236)
    g.ball((0,0,0),.0147,lightkey,16,12)
    o=g.finish('Lock · sevenfold figure',Z,pose(-.194,-.427,1.824),slide)
    spin(o,.28,1)
    falloff(o,[(148,.0005),(149,.018),(149.75,.245),(150.47,.674),(151.25,1.196),(152.49,1.087),(153.52,.0005)])
    animate(b,'default_value',[(148,.16),(149.42,1.1),(150.57,3.4),(151.137,12.41),(151.661,5.22),(152.74,1.56),(153.49,0)])
    l=light('Mechanical release',(-32.32,29.225,1.824),0,rgb('ffad31'),.18)
    animate(l.data,'energy',[(148.65,0),(149.43,.73),(150.45,2.61),(151.176,8.02),(152.55,2.92),(154,0)])
    g=Geo();rng=random.Random(921)
    for i in range(112):
        a=rng.uniform(.348,.618)
        spark(g.at(ry=rng.random()*tau),(a,rng.uniform(-.15,.016),0),rng.uniform(.0009,.0061),lightkey)
    v=g.finish('Dust · release',Z,pose(-.194,-.427,1.824),slide)
    v.visible_shadow=False;spin(v,.665,1)
    falloff(v,[(148,.001),(149.97,.085),(151.44,1.36),(153,2.138),(153.62,.0004)])
def nocturne():
    m=pose(-42.37,29.45,2.539,rz=pi/2)
    g=Geo()
    for r in [1.339,1.672,.212,.18]:
        g.tor((0,0,0),r,.0057,LINE,136,6,'xz')
    for j in range(12):
        q=g.at(ry=j*tau/12)
        q.ball((1.482,0,0),.022,FIRE,12,6)
        for s in [-1,1]:
            q.bez([(.433,0,0),(.693,0,.101*s),(1.115,0,.263*s),(1.352,0,0)],.0047,LINE,6,18)
    g.finish('Equinox · horary tracery',Z,m)
    g=Geo();sign(g,.902,MIST,.0048)
    o=g.finish('Lunar dial · reverse wheel',Z,m@pose(0,-.115,0))
    spin(o,-.141,1,.5133)
    g=Geo();g.ball((0,0,0),.062,MIST,18,10)
    g.finish('Lunar dial • spindle',Z,m@pose(0,-.19,0))
    light('Lunar reflection',(-42.012,29.455,2.583),7.851,rgb('6bc3ff'),.373)
    for j in range(7):
        i=j-3;z=1.128+.132*(3-abs(i))
        T=ALTAR@pose(.508*i,.269-.006*i*i,z)
        def stone(g):
            g.ball((0,0,0),.028,SHADES[0],16,9)
            g.tor((0,0,0),.052,.0042,'gold',24,5,'xz')
            g.at(ry=.937,rz=.569).tor((0,0,0),.044,.003,'gold',24,5)
            for s in [-1,1]:
                g.line((0,0,.051*s),(0,0,.088*s),.003,FIRE,6,.00016)
        o=instance('Gem · floating cabochon',stone,Z,T,label='Gem · hovering light %02d'%(j+1))
        slot=o.material_slots[0];slot.link='OBJECT';slot.material=MATS[SHADES[j]]
        spin(o,.591,phase=j)
        p=T.translation.copy()
        animate(o,'location',[(k,p+V((.013*sin(.821*k+j),.022*cos(k+j),.043*sin(k*1.21+j)))) for k in range(0,186)])
        l=light('Reflected stone · %02d'%j,(T@pose(0,-.177,-.16)).translation[:],.39,rgb(ENAMEL[j]),.118)
        animate(l.data,'energy',[(157,.11),(159+i*.416,.21),(161.5+i*.416,.763),(164.03+i*.416,.35),(169,.231)])
        v=stars('dawn · %d'%j,T@pose(0,.091,-.1),.701,.289,34,721+j,.37,.00587,i,.817,SHADES[j])
    for j in range(3):
        stars('night · %d'%j,ALTAR@pose(0,.441,.664),2.921,2.223,108,929+j,.12-.056*j,.0071,j*2.011,.917)
    b=emissive('Wake · chapter II','ffba55',4.51)
    g=Geo();sign(g,.182,'Wake · chapter II',.000863)
    o=g.finish('Amber · seal released from the engraving',Z,ALTAR@pose(-.205,-.32,.21,rz=-.064))
    animate(o,'rotation_euler',[(172,(pi/2,0,pi/2)),(173.51,(pi/2,.1,pi/2)),(174.91,(.318,.432,pi/2)),(178.23,(0,1.292,1.932)),(180,(0,1.893,1.978))])
    animate(o,'location',[(172,(-39.172,29.234,.566)),(173.65,(-39.172,29.234,.598)),(174.6,(-39.201,29.309,.719)),(175.588,(-39.416,29.587,1.039)),(176.998,(-39.985,29.661,1.862)),(179.88,(-42.121,29.45,2.539))])
    falloff(o,[(172,.00016),(173.47,.0316),(174.97,1.191),(177.43,1.916),(179.99,5.08)])
    animate(b,'default_value',[(172.56,.1),(173.72,2.19),(174.89,5.17),(176.54,3.92),(178.86,1.41),(180,.418)])
    l=bpy.data.objects['Well · amber reflection']
    animate(l.data,'energy',[(167,1.25),(172,1.41),(173.59,2.02),(174.74,5.722),(176,2.129),(178,1.25)])
def install():
    group(Z,group(FX))
    for name,color,power in [(FIRE,'ffd476',10.55),(LINE,'ffc263',1.807),(MIST,'b0e3ff',3.44)]:
        emissive(name,color,power)
    for n,c in zip(SHADES,ENAMEL):emissive(n,c,6.39)
    drum();heavens();gilding();keyhole();nocturne()

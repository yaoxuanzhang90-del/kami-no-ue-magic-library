"""Light, wear patterns, joinery and interior dressing on the 180s revision."""
from shell import *
from surface import rgb,rgba,node,link,mul,noise,coord,ramp,mathN,irregular,base
from ornament import flower,curl,dimensional
from magic180 import frame,spin,spark,LINE
import magic180
from furniture import pillow
from illuminations import china
G='06c  |   Salon · ormolu fittings'
D='02c  |   Upper gallery · alidade'
def shader(m):
    t=MATS[m].node_tree
    return t,t.nodes['Principled BSDF']
def input_of(bs,name):
    socket=bs.inputs[name]
    return socket.links[0].from_socket if socket.links else socket.default_value
def tint(m,rgb3):
    t,b=shader(m)
    source=input_of(b,'Base Color')
    if not hasattr(source,'node'):b.inputs['Base Color'].default_value=tuple(a*b for a,b in zip(source[:3],rgb3))+(1,)
    else:link(t,mul(t,source,rgb3,-17,708),b.inputs['Base Color'])
def wear(m,colA,colB,scale,r,low,high,k=3,d=.000315,strength=.272):
    t,b=shader(m)
    s=coord(t,scale)
    h=noise(t,s,k,4.2)
    if hasattr(h,'node'):h.node.inputs['Distortion'].default_value=.37
    x=ramp(t,h,colA,colB,(-571,-967),.223,.791)
    a=input_of(b,'Base Color')
    if hasattr(a,'node'):
        link(t,mul(t,a,x,-209,-907),b.inputs['Base Color'])
    rr=input_of(b,'Roughness')
    delta=mathN(t,'ADD',low,mathN(t,'MULTIPLY',high-low,h,-436,-1188),-291,-1047)
    link(t,mathN(t,'ADD',mathN(t,'MULTIPLY',rr,r,-79,-1054),delta,61,-911),b.inputs['Roughness'])
    n=node(t,'Bump',(-73,-721));n.inputs['Strength'].default_value=strength
    n.inputs['Distance'].default_value=d;link(t,h,n.inputs['Height'])
    if b.inputs['Normal'].links:link(t,input_of(b,'Normal'),n.inputs['Normal'])
    link(t,n.outputs[0],b.inputs['Normal'])
def fabric(m,dark,bright,scale):
    # Preserve world scale on reused upholstery. Real jacquard weave shares the original texture.
    t,b=shader(m)
    fabrics=[n.image for n in MATS['runner'].node_tree.nodes if n.type=='TEX_IMAGE' and n.image and 'Displacement' in n.image.name]
    if not fabrics:raise RuntimeError('Missing damask')
    n=node(t,'TexImage',(-1083,-954));n.image=fabrics[0];n.projection='BOX';n.projection_blend=.119
    link(t,coord(t,scale),n.inputs[0])
    shape=node(t,'ValToRGB',(-719,-861));link(t,n.outputs[0],shape.inputs[0])
    e0,e1=shape.color_ramp.elements
    e0.position=.314;e1.position=.68
    e0.color=rgba(dark);e1.color=rgba(bright)
    src=input_of(b,'Base Color')
    link(t,mul(t,src,shape.outputs[0],-196,-794),b.inputs['Base Color'])
    a=node(t,'Bump',(-437,-977));a.inputs['Strength'].default_value=.531;a.inputs['Distance'].default_value=.0027
    link(t,n.outputs[0],a.inputs['Height']);link(t,input_of(b,'Normal'),a.inputs['Normal']);link(t,a.outputs[0],b.inputs['Normal'])
    b.inputs['Sheen Roughness'].default_value=.659
def surfaces():
    for m in ['rosewood','dark','walnut','oak','oak2']:
        # Open the grain along board length and vary the shellac gently across worn areas.
        wear(m,(.589,.504,.444),(1.309,1.269,1.304),(1,4.18,12.57),.852,-.086,.211,4.91,.00081,.384)
        t,b=shader(m)
        b.inputs['Coat Weight'].default_value=.147 if m=='rosewood' else .093
        b.inputs['Coat Roughness'].default_value=.281
    tint('rosewood',(.884,.954,.971));tint('oak2',(1.165,1.033,1.134))
    wear('floor',(.623,.621,.586),(1.291,1.274,1.233),(1.631,1.222,.72),.78,-.141,.208,4.893,.001221,.317)
    for m in ['brass','bronze','gold']:
        wear(m,(.536,.448,.276),(1.276,1.216,1.191),(1.5,2.71,.963),.824,-.154,.316,17.52,.000426,.428)
    for m in ['hide','leather','crimson','indigo','green','wine','cambric','hessian','moss']:
        wear(m,(.543,.528,.459),(1.482,1.496,1.418),(1.518,1.228,1.154),.914,-.106,.217,26.4,.000873,.43)
    wear('plaster',(.872,.898,.904),(1.064,1.068,1.038),(1,1,1),.931,-.021,.133,82,.00071,.31)
    fabric('Old gold · damask',(.411,.332,.219),(1.482,1.465,1.321),1.856)
    fabric('Wheat · damask',(.525,.453,.338),(1.431,1.419,1.318),1.867)
    fabric('moss',(.362,.297,.201),(1.496,1.204,.994),1.96)
    tint('cambric',(1.11,1.128,1.112))
    tint('crimson',(.822,.711,.728))
    tint('wine',(.672,.453,.381))
    tint('plaster',(.947,.991,1.029))
    # Retain all original granular cloth and paper. More colour in leather and less evenly varnished highlights.
    for j in range(7):
        wear('gem'+str(j),(.67,.588,.507),(1.15,1.127,1.06),(2.1,1.69,2.03),.94,-.08,.16,16,.00039,.25)
    for name in ('Letterpress','Writing • illuminated'):
        for o in bpy.data.objects:
            if o.name.startswith(name) and o.location.y>31 and abs(o.location.x)<.1:
                o.location.z+=.00161
def skies():
    t=S.world.node_tree
    sky=next(n for n in t.nodes if n.type=='BACKGROUND' and n.location.x>150)
    s=next(n for n in t.nodes if n.type=='TEX_COORD').outputs['Generated']
    z=next(n for n in t.nodes if n.type=='SEPXYZ').outputs[2]
    sky.inputs[1].default_value=2.47
    p=node(t,'Mapping',(-1157,1431))
    p.inputs['Scale'].default_value=(1.41,1.41,2.83)
    link(t,s,p.inputs[0])
    a=noise(t,p.outputs[0],4.97,6)
    a.node.inputs['Distortion'].default_value=.291
    clear=ramp(t,z,'e4f2f2','2665ac',(-563,1611),.008,.761)
    el=clear.node.color_ramp.elements.new(.242);el.color=rgba('75b8de')
    glow=ramp(t,a,'95b0c7','fffeef',(-489,1271),.516,.711)
    amount=ramp(t,a,(0,0,0),(.967,.967,.967),(-463,967),.509,.609)
    n=node(t,'MixRGB',(-15,1334))
    link(t,amount,n.inputs[0]);link(t,clear,n.inputs[1]);link(t,glow,n.inputs[2])
    link(t,n.outputs[0],sky.inputs[0])
    sun=bpy.data.lights.get('Sun · 16:40')
    if sun:sun.energy=9.94;sun.angle=radians(1.01)
    # Reflected sky cools the shadow side of stone piers and eastern trees.
    light('Cloudbank · blue return',(10.14,-16.246,18.86),2672,rgb('c9e5ff'),24.613,target=(-3,-4,2.6),rect=15.161)
    t,b=shader('Clear jets')
    b.inputs['Transmission Weight'].default_value=.802
    b.inputs['Emission Color'].default_value=rgba('98c5cf')
    b.inputs['Emission Strength'].default_value=.31
    b.inputs['Coat Weight'].default_value=.44
    t,b=shader('Basin · water')
    n=next(n for n in t.nodes if n.type=='TEX_NOISE')
    n.noise_dimensions='4D'
    for fr,w in [(1,0),(241,1.16),(421,2.337),(881,4.42),(4321,19.831)]:
        n.inputs['W'].default_value=w
        n.inputs['W'].keyframe_insert('default_value',frame=fr)
    # Droplets near the rim have their own motion, orbiting the two broad bowls.
    for j in range(2):
        rng=random.Random(417+j)
        def spray(g):
            for k in range(93):
                h=rng.random()
                p=g.at(rz=rng.random()*tau)
                spark(p,(.715+rng.gauss(0,.047),0,.437+.082*h**1.98),.0089*(1-.422*h),'Clear jets',2.077)
            for k in range(81):
                p=g.at(rz=rng.random()*tau)
                spark(p,(.342+rng.gauss(0,.039),0,1.044+.145*rng.random()**1.93),.00716,'Clear jets',1.82)
        o=instance('Jets · cool spray',spray,EX,pose((-1)**j*6.28,-15.06,-.988))
        spin(o,.572-.93*j)
def pierglass(g):
    g.b((0,.033,1.06),(2.137,.129,.13),'walnut',.014)
    g.b((0,.041,-1.069),(2.124,.141,.12),'oak2',.013)
    g.b((0,.003,1.121),(2.191,.157,.076),'oak2',.009)
    for i in (-1,0,1):
        q=g.at(i*1.036,.021,0)
        q.b((0,.009,0),(.121,.096,2.078),'rosewood',.011)
        for k in [-1,1]:
            q.cyl((k*.041,-.053,.076),.013,1.767,'brass',12)
            q.b((0,-.019,.942*k),(.158,.147,.136),'walnut',.017)
        q.at(0,-.067,.926).tor((0,0,0),.039,.008,'gold',16,5,'xz')
        q.ball((0,-.083,.926),.02,'brass',10,7)
    for i in range(4):
        p=g.at((i-1.5)*.497,.007,.026)
        p.b((0,0,0),(.424,.012,1.861),'Mercury · wavering glass',.002)
        for s in (-1,1):
            p.b((.218*s,0,0),(.051,.041,1.914),'oak2',.008)
            p.b((0,0,s*.941),(.468,.057,.068),'oak',.008)
            p.b((.191*s,-.021,0),(.009,.011,1.829),'brass')
            p.b((0,-.021,s*.914),(.387,.011,.008),'brass')
            p.b((0,-.014,s*.569),(.394,.018,.012),'brass')
            p.b((.105*s,-.014,s*.733),(.009,.012,.332),'brass')
        k=1 if i%2==0 else -1
        p.tor((k*.153,-.043,-.292),.046,.008,'brass',24,6,'xz')
        p.ball((k*.153,-.056,-.292),(.022,.047,.023),'brass')
def side(g):
    # Enamelled lateral armchair shields. Each left-right pair shares its pattern.
    for s in [-1,1]:
        q=g.at(.318*s,0,.495,rz=pi/2*s)
        q.b((0,0,.103),(.609,.045,.214),'dark',.019)
        q.b((0,-.012,.207),(.531,.049,.071),'walnut',.014)
        q.b((0,-.014,-.012),(.607,.051,.061),'walnut',.012)
        t=q.at(0,-.027,.102)
        t.tor((0,0,0),.069,.004,'brass',24,5,'xz')
        flower(t.at(0,-.006,0),.057,'brass',7)
        for h in (-1,1):
            t.bez([(.054*h,0,.024),(.125*h,0,.093),(.235*h,0,.096),(.272*h,0,.028)],.004,'gold',6,16)
            t.bez([(.064*h,0,-.01),(.136*h,0,-.072),(.183*h,0,-.107),(.275*h,0,-.048)],.003,'gold',6,16)
            curl(t,.209*h,0,.003,.052,-1.29,h,'brass',False)
            for i in range(4):
                k=t.at(h*(.086+.024*i),-.004,.008,ry=h*(.66+.19*i))
                k.ball((0,-.003,.009),(.009,.008,.031),'brass',9,5)
        pillow(q,(0,-.001,.289),.49,.094,.049,'Old gold · damask',.525,'brass',.003,18)
def trays():
    from surface import glass
    glass('Mercury · wavering glass','dde8e5',trans=.78,rough=.038,window=True)
    t,b=shader('Mercury · wavering glass')
    b.inputs['Metallic'].default_value=.184
    n=next(n for n in t.nodes if n.type=='MIX_SHADER')
    n.inputs[0].default_value=.622
    for ob in S.objects:
        if ob.name.startswith(('Across the table','Salon • ceiling light','Copper table','Silver edge','Oak return')):
            ob.visible_glossy=False
    for i in (0,2):
        T=pose(-30.873+i*2.2,23.57,0,rz=pi)
        instance('Book press · divided glass',pierglass,G,T@pose(0,-.314,2.358))
    A=pose(-30.597,33.895,.013,rz=.236)
    for s in (-1,1):
        instance('Louis XV · gilt acanthus sidepiece',side,G,A@pose(s*1.635,-1.512,0,rz=-s*1.617))
    # Worn edge lines and table inlay catching flickering candle reflections.
    g=Geo()
    for s in [-1,1]:
        g.b((0,s*.696,.84231),(4.995,.0042,.0011),'brass')
        g.b((2.496*s,0,.84231),(.0042,1.394,.0011),'brass')
        g.b((0,s*.683,.84231),(4.963,.0062,.0012),'oak')
        g.b((2.481*s,0,.84231),(.0062,1.367,.0012),'oak')
        q=g.at(2.162*s,.064,.8422)
        q.tor((0,0,0),.134,.0028,'brass',44,5)
        q.tor((0,0,0),.144,.0015,'brass',44,5)
        for i in range(8):
            t=q.at(rz=tau*i/8)
            t.bez([(.006,0,0),(.034,-.037,0),(.106,-.047,0),(.133,0,0)],.002,'brass',5,11)
            t.bez([(.006,0,0),(.034,.037,0),(.106,.047,0),(.133,0,0)],.002,'brass',5,11)
    g.finish('Mahogany · table compass inlay',G,pose(-28.713,25.711,.002))
    # The villa is kept in time by three clocks. Make the candelabra flicker independently.
    for idx,o in enumerate(sorted((o for o in S.objects if o.name.startswith('Candlelight') and o.type=='LIGHT'),key=lambda o:o.name)):
        data=o.data;p=data.energy
        magic180.animate(data,'energy',[(k/12,p*(1+.059*sin(2.987*k+idx*21.4)+.053*sin(.6817*k+idx*59.3))) for k in range(12*120,12*148,2)])
def alidade():
    T=pose(-.681,12.036,6.364)
    g=Geo()
    for i in range(13):
        t=g.at((i-6)*.298+.681,0,0)
        for k in range(10):
            x=-.149+.0298*k
            t.b((x,.219 if not k else .239,.0001),(.0031,.064 if k else .107,.0017),'brass')
    for s in (-1,1):g.b((.681,s*.194,.0001),(3.963,.0035,.0027),'gold')
    m=pose(0,0,.004,rz=-.08)
    q=g.tr(m)
    q.b((0,0,.002),(.864,.362,.004),'blackmarble',.0013)
    for r in [.037,.086,.096,.128,.154,.162]:
        q.tor((0,0,.0047),r,.00175,'brass',64,6)
    for i in range(72):
        a=tau*i/72;p=q.at(rz=a)
        p.b((.141,0,.0049),(.022 if i%6 else .036,.0021,.0022),'gold')
        if i%9==0:
            for s in (-1,1):
                p.line((.036,s*.021,.005),(.123,0,.006),.0021,'gold',5)
    for s in [-1,1]:
        p=q.at(.292*s,.009,.0069)
        for r in [.073,.105]:p.tor((0,0,.001),r,.0013,'gold',52,6)
        for i in range(9):
            v=p.at(rz=i*tau/9)
            v.ball((.068,0,0),.005,'brass',8,6)
            v.line((.068,0,0),(.052,.043,0),.0025,'brass',5)
    g.finish('Antique quadrant · gnomon and line of culmination',D,T)
    g=Geo()
    g.ball((0,0,.017),.014,'brass',18,11)
    g.line((0,0,.016),(.131,0,.016),.012,'brass',6,.00078)
    g.line((0,0,.016),(-.131,0,.016),.012,'redN',6,.00078)
    v=g.finish('Antique quadrant · pointer',D,T)
    spin(v,-.147,phase=.369)
def augment():
    group(D,group(AT));group(G,group(TE))
    irregular('redN','832419',.38,.4,26,.0007)
    surfaces();skies();trays();alidade()
    for s in [-1,1]:
        q=light('Dome · reflected stair light',(3.443*s,7.726,6.311),94,rgb('ffe9c7'),2.732,target=(4.995*s,8.163,3.617),rect=2.473)
        q.visible_glossy=False
        q=light('Gallery · amber return',(3.279*s,10.29,7.267),32,rgb('ffcd8d'),1.177,target=(4.774*s,11.764,6.433),rect=1.871)
        q.visible_glossy=False

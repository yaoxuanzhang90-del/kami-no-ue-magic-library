"""Physical transition from the seafront garden to the cove and the island landing."""
from grounds180 import perimeter,point,CX,CY,COAST,WALK
from geo import *
from surface import base,rgba,link,node,ramp,noise,coord,mathN,irregular
from ornament import dimensional,turn
RNG=random.Random(721)
def shoal():
    t,b=base('Azure · breakers','287c7f',.281,.131,coat=.187)
    s=coord(t)
    a=node(t,'Attribute',(-1380,-220));a.attribute_name='distance'
    d=a.outputs['Fac']
    f=noise(t,s,.663,5.4)
    g=noise(t,s,2.431,4.97)
    g.node.noise_dimensions='4D'
    u=g.node.inputs['W']
    for f0,k in ((1,0),(126,.46),(314,1.198),(4320,15.71)):
        u.default_value=k;u.keyframe_insert('default_value',frame=f0)
    broken=mathN(t,'SUBTRACT',d,mathN(t,'MULTIPLY',f,4.1,-943,-166),-639,-211)
    crest=mathN(t,'ADD',mathN(t,'MULTIPLY',g,2.483,-637,-422),broken,-441,-335)
    tide=ramp(t,mathN(t,'MULTIPLY',crest,.263,-117,-208),'c6ebe2','175560',(-59,402),.21,.924)
    el=tide.node.color_ramp.elements.new(.493);el.color=rgba('308084')
    link(t,tide,b.inputs['Base Color'])
    nn=node(t,'Bump',(38,-266));nn.inputs['Distance'].default_value=.156;nn.inputs['Strength'].default_value=.532
    link(t,g,nn.inputs['Height']);link(t,nn.outputs[0],b.inputs['Normal'])
    tr=node(t,'BsdfTransparent',(378,-628))
    fade=mathN(t,'ADD',-.079,mathN(t,'MULTIPLY',crest,.166,-341,-586),-72,-580)
    mix=node(t,'MixShader',(779,74));link(t,fade,mix.inputs[0]);link(t,b.outputs[0],mix.inputs[1]);link(t,tr.outputs[0],mix.inputs[2])
    link(t,mix.outputs[0],t.nodes['Material Output'].inputs[0])
    surf=Geo()
    n=512
    def surfline(u,v):
        a=-u*tau;r=perimeter(a)-1.497+v*10.1
        return point(a,r,-3.579+.018*sin(21*a+v*5.74))
    surf.grid(surfline,n,8,'Azure · breakers')
    o=surf.finish('Sunlit shoal and apron of spindrift',COAST)
    o.visible_shadow=False
    m=o.data;dist=m.attributes.new('distance','FLOAT','POINT')
    dist.data.foreach_set('value',[sqrt((v.co.x-CX)**2+(v.co.y-CY)**2)-perimeter(atan2(v.co.y-CY,v.co.x-CX)) for v in m.vertices])
def wharf():
    g=Geo()
    for s in (-1,1):
        # Pile support under the stone path, approaching the shingle.
        g.b((s*1.528,-36.13,-2.634),(.247,3.281,3.129),'ashlar3')
        g.b((s*1.529,-35.91,-.739),(.214,3.641,.48),'ashlar1',.018)
        g.b((s*1.529,-35.91,-.481),(.247,3.678,.055),'ashlar2',.009)
        for j in [-1,1]:
            g.b((s*1.537,-35.871+1.689*j,-.501),(.528,.55,1.201),'ashlar2',.032)
            g.b((s*1.537,-35.871+1.689*j,.137),(.662,.649,.153),'ashlar3',.021)
            g.ball((s*1.537,-35.871+1.689*j,.395),.211,'ashlar1')
    g.b((0,-36.87,-2.766),(2.939,1.586,3.334),'ashlar0')
    for i in range(10):
        p=g.at(0,-37.91-i*.33,-1.117-.167*i)
        p.b((0,0,-.067),(2.626,.336,.131),'walnut',.006)
        p.b((0,-.144,-.129),(2.661,.058,.254),'oak2',.008)
        if i%3==0:
            for s in [-1,1]:p.cyl((1.237*s,-.123,.411),.067,.924,'oak',12)
    for s in [-1,1]:
        g.line((s*1.235,-37.706,-.048),(s*1.236,-41.311,-1.909),.062,'walnut',13)
        g.b((s*.986,-44.447,-2.963),(.217,7.245,.251),'dark',.014)
    T=pose(0,-41.118,-2.771)
    for i in range(43):
        g.b((0,-41.12-i*.202,-2.816),((2.718 if i<30 else 6.311),.19,.096),['oak','oak','walnut','oak2'][i%4],.004)
    for j in range(7):
        for s in [-1,1]:
            q=g.at(s*(1.291 if j<5 else 3.069),-41.381-j*1.366,-4.23)
            q.cyl((0,0,1.022),.103,2.661,'dark',12)
            q.cyl((0,0,2.131),.124,.211,'bronze',12)
            q.tor((0,0,2.211),.115,.011,'brass',12,5)
    for s in [-1,1]:
        for i in [-1,1]:
            g.b((2.243*s,-48.421+.773*i,-3.007),(2.012,.114,.292),'dark',.011)
    g.finish('Island landing · piled quay and oak stair',COAST)
    # Riveted dinghy on the lee side.
    b=Geo()
    def skiff(u,v):
        a=tau*u
        return (.721*cos(a)*(.62+.38*v),2.13*sin(a)*(.711+.289*v),v*(.516+.167*sin(a)**6))
    b.grid(skiff,72,10,'verdigris')
    b.cyl((0,0,0),.526,.022,'dark',22)
    b.b((0,0,.061),(.868,2.511,.051),'oak2',.024)
    for i in range(3):
        b.b((0,(i-1)*.889,.405),(1.124,.215,.059),'walnut',.011)
    for h in [.05,.34,1]:
        b.sweep([skiff(i/80,h) for i in range(81)],.024,'oak2' if h==1 else 'iron',7)
    for s in [-1,1]:
        b.line((.223*s,-1.571,.608),(.24*s,1.252,.559),.029,'oak2')
        b.b((.24*s,1.306,.557),(.159,.633,.053),'oak',.014)
    o=b.finish('Mooring · copper clinker dinghy',COAST,pose(2.199,-44.551,-3.888,rz=-.106))
    key(o,'rotation_euler',[(j*25,(.016*sin(j*1.143),.057*cos(.794*j),-.106+.041*sin(.571*j))) for j in range(176)])
    q=Geo();q.bez([(2.321,-46.464,-3.393),(1.75,-47.192,-3.374),(1.891,-47.898,-3.178),(1.371,-47.718,-2.348)],.024,'hessian',7,16)
    q.finish('Painter · to mooring cleat',COAST)
def parterre():
    for side in [-1,1]:
        for j in range(9):
            x=side*(2.814+.453*j)
            y=-3.866+.09*sin(j*.85)
            label='Rose drift · '+str(j%3)
            if label not in TOPO:continue
            obj('Portico · rose edge',TOPO[label],WALK,dimensional(pose(x,y,-.991,rz=j*.738),.814+.337*RNG.random()))
        for j in range(19):
            y=-20.675-j*.654
            m='Boxwood %d'%(j%3)
            if m in TOPO:obj('Riverside · buxus',TOPO[m],WALK,dimensional(pose(side*2.284,y,-.997,rz=j*.397),.52+.068*RNG.random()))
            label='Rose drift · '+str(j%3)
            if label in TOPO:obj('Quay · flower walk',TOPO[label],WALK,dimensional(pose(side*1.971,y+.043,-.996,rz=j),.765))
        for j in range(4):
            q=Geo();x=side*3.226;y=-22.12-j*3.596
            turn(q,(0,0,0),2.177,.118,'iron',12)
            q.b((0,0,2.209),(.37,.37,.061),'bronze',.02)
            for a in [-1,1]:
                for b in [-1,1]:q.line((a*.132,b*.132,2.226),(a*.183,b*.183,2.612),.021,'iron')
            q.ball((0,0,2.419),(.098,.091,.181),'linen',12,6)
            q.b((0,0,2.627),(.412,.412,.046),'bronze',.008)
            q.at(rz=pi/4).cyl((0,0,2.719),.287,.19,'verdigris',4,.04)
            q.ball((0,0,2.836),.041,'brass')
            if 'Garden light · pierced copper' not in TOPO:
                TOPO['Garden light · pierced copper']=q.mesh('Garden light · pierced copper')
            obj('Lantern walk',TOPO['Garden light · pierced copper'],WALK,pose(x,y,-.979))
def install():
    shoal();wharf();parterre()

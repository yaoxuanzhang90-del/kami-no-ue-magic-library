"""Additions to the existing library furniture and gallery. All original source meshes retained."""
from shell import *
from furniture import pillow
from ornament import dimensional,WARM,HONEY,turn
from surface import irregular,rgb,base
from atrium import C,polar
import bmesh

def swatch(ob,slots,dst):
    for s in ob.material_slots:
        if s.material and s.material.name in slots:
            s.link='OBJECT'
            s.material=MATS[dst]
def twin(old,name,col,T):
    copy=old.copy()
    group(col).objects.link(copy)
    copy.name=name
    copy.matrix_world=T
    return copy

def bedroom():
    # Swing the existing door around its real hinge, including its independent raised fields.
    hinge=pose(-20.35,30.45,0)
    pivot=hinge@pose(rz=.365)@hinge.inverted()
    door=bpy.data.objects['Passage & ajar bedroom'].data
    # The door is the last, disconnected, chamfered slab on the passage mesh.
    # Select its connected component from a seed inside the top corner.
    bm=bmesh.new();bm.from_mesh(door)
    start=min(bm.verts,key=lambda v:(v.co-V((-20.135,32.64,2.76))).length)
    stack=[start];connected={start}
    while stack:
        v=stack.pop()
        for e in v.link_edges:
            adj=e.other_vert(v)
            if adj not in connected:stack.append(adj);connected.add(adj)
    assert len(connected)<110 and min(v.co.x for v in connected)>-20.56
    for v in connected:v.co=pivot@v.co
    bm.to_mesh(door);bm.free();door.update()
    bpy.data.objects['Bedroom door / raised fields'].matrix_world=pivot
    private=group('05a  |   Yoruko · bedside library',group(CO))
    # A papasan matching the original public alcove. Both refer to the SAME hand-stitched mesh.
    seat=bpy.data.objects['Nocturne / joined papasan']
    seat.name='West reading alcove · shared papasan'
    seat['use']='Public reading alcove'
    M=dimensional(pose(-17.49,33.568,.011,rz=-.438),.932)
    P=twin(seat,'Yoruko · personal papasan',private.name,M)
    P['use']='Yoruko bedroom · private reading chair'
    assert P.data==seat.data and P.users_collection[0]!=seat.users_collection[0]
    stool=bpy.data.objects['Velvet fireside chair']
    stool.matrix_world=pose(-16.626,34.991,.007,rz=-.651)
    swatch(stool,('wine','hide'),'Old gold · damask')
    stool.name='Yoruko · low reading chair by the chest'
    # Copy the two separate printed page surfaces and binding as a local group.
    old=bpy.data.collections[AL]
    pieces=[o for o in old.objects if o.name.startswith(('Open /','Writing • illuminated','Letterpress'))]
    assert len(pieces)==3,[(o.name,o.type) for o in old.objects]
    for o in pieces:
        m=M@pose(.044,-.212,.732,rz=.218,rx=.145)@Matrix.Diagonal((1.055,1.055,1.055,1))
        t=twin(o,'Yoruko · '+o.name,private.name,m)
        swatch(t,('lit0',),'leaf1');swatch(t,('lit1',),'leaf2')
        swatch(t,('leather',),'indigo')
    m=dimensional(pose(-16.531,32.967,.01,rz=-.074),.84,.82,.921)
    twin(bpy.data.objects['Gueridon / walnut and boxwood'],'Tea table by private chair',private.name,m)
    twin(bpy.data.objects['Limoges / Darjeeling'],'Reading tea · porcelain',private.name,pose(-16.612,32.874,.617,rz=.7))
    t=twin(bpy.data.objects['Tiffany / magnolia'],'Yoruko · magnolia lamp',private.name,dimensional(pose(-16.419,33.091,.616),.758))
    light('Warm pool on Yoruko’s book',(-16.42,33.078,1.041),16,WARM,.117)
    light('Yoruko · velvet window return',(-18.924,31.61,2.72),92,rgb('fff0cc'),1.72,target=(-17.51,33.68,.97),rect=1.342)
    # Restrained woven colors on the existing quilt, plus a hand bound throw.
    swatch(bpy.data.objects['The bed · turned headboard'],('runner',),'Wheat · damask')
    g=Geo()
    for side in (-1,1):
        q=g.at(-19.25+side*1.196,30.29,1.303)
        q.b((0,-.012,.079),(.206,.088,2.765),'walnut',.014)
        for x in (-.069,.069):
            q.b((x,-.058,.075),(.016,.014,2.68),'brass',.003)
        q.b((0,-.039,1.466),(.267,.148,.193),'oak2',.009)
        q.at(y=-.113,z=1.459,rx=pi/2).tor((0,0,0),.052,.006,'gold',20,6)
    g.b((-19.25,30.226,2.903),(2.735,.196,.145),'oak',.018)
    g.b((-19.25,30.24,2.989),(2.807,.214,.063),'walnut',.009)
    g.finish('Bedroom / moulded lintel',CO)
    for o in group(TE).objects:
        if o.name.startswith('Chesterfield'):
            swatch(o,('green',),'Old gold · damask')
            swatch(o,('runner','moss'),'Wheat · damask')
        if o.name.startswith('Tea · leather chair'):
            swatch(o,('hide',),'Wheat · damask')

def palm(g):
    g.lathe((0,0,.008),[(.206,0),(.233,.021),(.199,.081),(.291,.242),(.31,.382),(.257,.46),(.304,.489),(.286,.549),(.263,.533),(.22,.479)],'bronze',40)
    g.cyl((0,0,.517),.241,.017,'dark',36)
    for z,r in [( .043,.216),(.461,.26),(.522,.302)]:g.tor((0,0,z),r,.009,'brass',40,7)
    def pt(a,k,t):
        R=(.06+.47*t**1.15)*(1-.36*k)
        return V((R*cos(a),R*sin(a),.509+.46*t+(.62+.13*k)*sin(t*(2.598-1.391*k))))
    for j in range(15):
        a=j*2.399;k=j/15
        q=g.at(rz=a)
        q.sweep([pt(0,k,t/13) for t in range(14)],lambda t:.008-.005*t,'fern',5)
        for i in range(11):
            t=.35+i*.059
            p=pt(0,k,t)
            for s in (-1,1):
                r=.073+.163*sin(pi*t)
                d=V((r*.79,.7*r*s,r*(.21+.27*k-.67*t)))
                b=p+d*.45
                q.add([p,b+V((-.041,.003,.011)),b+V((.0,0,.023)),b+V((.039,0,-.01)),p+d+V((0,0,-.036))],
                      [(0,1,2),(0,2,3),(1,4,2),(2,4,3)],['ivy','olivine','fern','sage'][j%4],True)
def bench(g):
    for s in [-1,1]:
        for y in [-.247,.236]:turn(g,(.646*s,y,0),.374,.056,'walnut',10,1)
        g.b((0,.238*s,.319),(1.419,.063,.125),'walnut',.012)
        g.b((0,.272*s,.354),(1.415,.013,.016),'brass',.003)
    g.b((0,0,.371),(1.5,.606,.075),'oak2',.013)
    pillow(g,(0,0,.464),1.483,.614,.162,'cambric',.39,'Wheat · damask',.005,32)
    pillow(g.at(0,.254,.752,rx=1.3),(0,0,0),1.489,.58,.192,'Wheat · damask',.42,'hessian',.007,29)
    g.b((0,.374,.703),(1.502,.074,.618),'walnut',.015)
def stair():
    # Raking companion oak stair. Open the matching landing in the return balustrade.
    high=group('02b  |   East stair · upper gallery',group(AT))
    a0=-pi/2+.54
    last=a0+32*.059
    lo=last-.221
    hi=last+.04
    railing=bpy.data.objects['Gallery · guard and stair strings'].data
    bm=bmesh.new();bm.from_mesh(railing)
    gap=[v for v in bm.verts if v.co.z>5.90 and lo<atan2(v.co.y,v.co.x)<hi]
    assert 30<len(gap)<500,len(gap)
    bmesh.ops.delete(bm,geom=gap,context='VERTS')
    bm.to_mesh(railing);bm.free();railing.update()
    moves=[]
    for o in list(group(AT).objects):
        if not o.name.startswith(('Newel','Turned banister')):continue
        x,y,z=o.location;y-=7.2
        if abs(z-5.417)<.001 and lo<atan2(y,x)<hi:moves.append(o)
    # Reuse the loose landing spindles as the short return above the open well.
    for j,o in enumerate(moves):
        radius=4.176+1.382*(j+1)/(len(moves)+1)
        o.matrix_world=C@pose(*polar(hi,radius,5.417),rz=hi)
    g=Geo()
    for z,r,m in [(5.417,.069,'oak'),(6.269,.061,'walnut'),(6.217,.026,'brass')]:
        g.line(polar(hi,4.173,z),polar(hi,5.565,z),r,m,10)
        g.sweep([polar(.837+i*(hi-.837)/9,4.173,z) for i in range(10)],r,m,9)
    for j in range(32):
        a=a0+j*.059
        h=5.42*(j+1)/32
        g.band((0,0,h-.09),4.12,5.56,.18,'oak',a,a+.059,5,'xy')
        g.band((0,0,h+.004),4.10,5.56,.011,'brass',a-.004,a+.003,1,'xy')
        q=g.at(rz=a)
        q.b((4.844,0,(j+.496)*5.42/32),(1.47,.061,.176),'oak2',.007)
        q.b((4.84,-.017,(j+.93)*5.42/32),(1.476,.067,.033),'walnut',.008)
        if j in [11,21,30]:
            zz=j*5.42/32-.08
            turn(q,(4.494,0,0),zz,.159,'oak',16)
            q.b((4.832,0,zz),(1.22,.19,.199),'walnut',.014)
        for r in [4.169,5.458]:
            b=a+.059*.5
            mesh='Newel' if not j%8 or j==31 else 'Turned banister'
            obj('East stair · '+mesh,bpy.data.objects[mesh].data,high,C@pose(*polar(b,r,h),rz=b))
            g.line(polar(b,r,h+.712),polar(b,r,h+.935),.027,'walnut',8)
    for r in [4.169,5.458]:
        for h,k,m in [(1.022,.056,'walnut'),(.952,.018,'brass'),(-.103,.109,'oak')]:
            g.sweep([polar(a0+j*.01475,r,h+j*5.42/128) for j in range(129)],k,m,10)
    for a in (lo,hi):
        obj('East stair · landing newel',bpy.data.objects['Newel'].data,high,C@pose(*polar(a,5.56,5.417),rz=a))
    g.finish('East stair · brass nosings and strings',high,C)
    for sign in [-1,1]:
        instance('Rotunda · potted palm',palm,AT,pose(sign*2.66,5.253,.013,rz=.773*sign))
        instance('Rotunda · curators bench',bench,AT,pose(sign*3.088,7.37,.013,rz=-pi/2*sign))
    instance('Rotunda · potted palm',palm,TE,dimensional(pose(-26.073,24.021,.003),1.157))
    instance('Rotunda · potted palm',palm,TE,dimensional(pose(-26.466,34.487,.003),.853))
def salon():
    # Share casework and moving pendulum action. This second clock stands behind the sofa.
    col=group('06b  |   Parlour clock and damask cushions',group(TE))
    # The original lamp is free-standing. Move its housing and emitter together out of the clock footprint.
    offset=V((3.78,-.361,0))
    bpy.data.objects['Bedroom  ·  light.001'].location+=offset
    bpy.data.objects['Lamp · tea'].location+=offset
    src=bpy.data.objects['Longcase  /  dial and case']
    D=dimensional(pose(-31.737,34.431,.015,rz=.136),.821)
    to=twin(src,'Tea salon · tall case',col.name,D)
    arm=bpy.data.objects['Pendulum   /   2.0 s']
    bob=bpy.data.objects['Pendulum bob']
    lever=twin(arm,'Tea salon · clock drive',col.name,D@pose(0,-.263,1.671))
    # The action on the old clock also keys its initial orientation.
    lever.delta_rotation_euler.z=.136-pi*.5
    other=bob.copy();col.objects.link(other);other.parent=lever
    light('Tea salon · gilt dial',(-31.421,33.816,2.325),9,HONEY,.16)
    def cushion(g):
        pillow(g,(0,0,0),.518,.454,.201,'Wheat · damask',.55,'brass',.006,36)
        for z in (-.097,.097):
            g.ball((0,0,z),(.018,.018,.008),'Old gold · damask',9,5)
            for i in range(4):
                t=g.at(z=z,rz=.785+i*pi/2)
                t.bez([(.03,0,0),(.1,.05,.017),(.164,.055,.01),(.21,0,-.011)],.0028,'Old gold · damask',5)
    A=bpy.data.objects['Chesterfield'].matrix_world
    for j in range(3):
        instance('Salon · embroidered scatter',cushion,col,
            A@pose((j-1)*.493,-.072 if j!=1 else -.128,.806,rz=[.155,-.038,-.114][j],ry=[.238,.057,-.284][j],rx=1.257-.033*j))
    # Paired gilt miniatures suspended from a picture rail like the other house paintings.
    from ornament import framed
    T=pose(-30.387,34.583,2.103)
    g=Geo()
    g.b((0,.045,.018),(1.703,.079,1.476),'Wheat · damask',.012)
    for s in [-1,1]:
        g.b((.855*s,-.013,.018),(.064,.104,1.506),'oak',.009)
        g.b((0,-.013,.018+s*.736),(1.749,.107,.059),'oak2',.008)
    g.finish('Salon · inset gallery shutter',col,T)
    framed(col,T@pose(-.317,0,.053),.641,.464,437853)
    framed(col,T@pose(.459,0,.053),.365,.523,436535)

def edit():
    irregular('Old gold · damask','ac783a',.63,0,195,.00087,.59,sheen=.46)
    irregular('Wheat · damask','d9b578',.61,0,159,.0012,.47,sheen=.5)
    bedroom()
    stair()
    salon()

"""A continuous hall with doors at three different positions. Reuse furniture and book node instances."""
import bmesh
from gallery import *
from archive import catalog,panel,cabinet
from surface import rgb,base,irregular
from living import swatch
from estate import behind
A='05b  |   South gallery · rosewood room'
B='05c  |   South gallery · indigo room'
def open_corridor():
    # Replace the entire original uninterrupted plaster slab by framed openings in this revision.
    shell=bpy.data.objects['Passage & ajar bedroom'].data
    bm=bmesh.new();bm.from_mesh(shell)
    slab=[v for v in bm.verts if abs(abs(v.co.y-27.55)-.11)<.0005
          and abs(abs(v.co.x+18.5)-5.5)<.0005 and (abs(v.co.z-3.8)<.001 or abs(v.co.z)<.001)]
    assert len(slab)==8,len(slab)
    bmesh.ops.delete(bm,geom=slab,context='VERTS');bm.to_mesh(shell);bm.free();shell.update()
    g=Geo()
    for x,r,L,H in [(-16.025,1.063,-18.50,-13),(-22.212,.818,-24,-18.5)]:
        opening(g.at(x,27.55,0),L-x,r,2.773,H-x,3.8,.22,'plaster','oak',False)
        q=g.at(x,27.772,2.984,rz=pi)
        q.b((0,0,0),(r*2+.56,.15,.128),'walnut',.017)
        q.b((0,-.048,.066),(r*2+.65,.076,.043),'oak2',.005)
        q.b((0,-.12,0),(r*2+.54,.011,.019),'brass',.002)
        q.at(0,-.129,.045,rx=pi/2).cyl((0,0,0),.177,.041,'brass',32)
        q.at(0,-.158,.045,rx=pi/2).cyl((0,0,0),.135,.02,'green',32)
        for idx in [-1,1]:
            u=q.at(idx*(r+.089),-.011,-1.611)
            u.b((0,0,0),(.233,.144,2.973),'oak',.012)
            u.b((0,-.097,0),(.027,.056,2.95),'walnut',.006)
        for i in range(8):
            n=q.at(0,-.173,.045,ry=i*pi/4)
            n.ball((0,0,.068),(.014,.008,.047),'gold',10,7)
        g.b((x,27.591,.011),(2*r,.491,.022),'oak2',.006)
    for lo,hi in [(-23.87,-23.172),(-21.233,-17.228),(-14.811,-13.1)]:
        dado(CO,pose((lo+hi)/2,27.68,0,rz=pi),hi-lo,3.63)
    # Relocate the unbroken wainscot as a divided long room-back. Keep the original 10.637 m mesh.
    moved=0
    for ob in list(group(CO).objects):
        x,y,z=ob.location
        if ob.name.startswith('Wainscot') and abs(y-27.681)<.003 and abs(x+18.50)<.051:
            ob.location.y=22.082
            moved+=1
        elif ob.name.startswith(('Reeded gilt frame','Canvas · ')) and 27.66<y<27.932:
            if abs(x+15.783)<.099:ob.location.y-=5.526;ob.location.x=-14.416
            elif abs(x+22.145)<.099:ob.location.y-=5.526;ob.location.x=-21.466
    assert moved==1,moved
    # An open solid door remains attached to each hinge. Both sides have panels and handles.
    for x,z,w,a in [(-14.98,27.484,2.061,2.46),(-21.406,27.482,1.594,2.31)]:
        q=g.at(x,z,0,rz=a)
        q.b((-w/2,0,1.369),(w,.083,2.718),'oak',.012)
        for side in (-1,1):
            for u in (w*.248,w*.752):
                for h,height in ((.638,.946),(1.916,1.439)):
                    panel(q.at(-u,side*.043,h,rz=pi if side>0 else 0),0,0,0,w*.441,height,'oak2','walnut',True,.052)
            q.ball((-w+.145,side*.124,1.142),.055,'brass',16,9)
            q.line((-w+.145,0,1.143),(-w+.145,.131*side,1.143),.028,'bronze')
    g.finish('South entrances · paneled reveals and jambs',CO)
    for x in (-14.081,-17.79,-20.546,-23.469):lamp(CO,pose(x,27.733,1.882,rz=pi),9.3,.592)
def room_shell():
    g=Geo()
    g.b((-18.538,24.714,-.087),(11.09,5.692,.174),'floor')
    g.b((-18.538,24.72,3.88),(11.09,5.714,.161),'plaster')
    g.b((-18.538,21.95,1.909),(11.09,.231,3.845),'plaster')
    for x in [-23.926,-18.5,-13.062]:
        g.b((x,24.695,1.9),(.18,5.617,3.8),'plaster')
    g.finish('Suite envelope · south wing',CO)
    for c,x in [(A,-15.781),(B,-21.17)]:
        group(c,group(CO))
        ceiling(c,pose(x,24.782,3.727),5.298,5.532,4,4)
        for sign in (-1,1):
            dado(c,pose(x+2.566*sign,24.782,0,rz=-pi/2*sign),5.296,3.512)
        fixture(c,(x,24.462,2.873),3.61,4,.561,10.613,.683)
    open_corridor()
def rosewood():
    # Entering from the north, the high headboard is on the right and the chest on the left.
    m=pose(-16.899,24.157,.015,rz=pi/2)
    bed=obj('South suite · turned bed',bpy.data.objects['The bed · turned headboard'].data,A,m)
    swatch(bed,('wine','moss','runner'),'Old gold · damask')
    g=Geo()
    for j in [-1,0,1]:
        t=g.at(-.438+j*.459,-.808,.218)
        q=g.at(j*.449,.722,1.176,rx=1.27,ry=.067*j,rz=j*.113)
        pillow(q,(0,0,0),.452,.378,.169,'Old gold · damask',.436,'Wheat · damask',.008,25)
        for n in range(8):
            r=q.at(0,.0,.091,rz=n*pi/4)
            r.bez([(0,0,.009),(.042,.008,0),(-.054,.058,.005),(.005,.151,-.014)],.0054,'Wheat · damask',5,13)
            r.ball((0,.127,0),(.012,.034,.009),'Wheat · damask',7,6)
    for j in [-1,1]:
        turn(g,(j*.856,-1.611,.016),.746,.087,'walnut',14)
    g.b((0,-1.618,.437),(1.966,.531,.687),'rosewood',.025)
    g.b((0,-1.632,.824),(2.043,.643,.097),'walnut',.018)
    for i in range(3):
        panel(g,(i-1)*.628,-1.889,.436,.586,.456,'oak','oak2',True,.036)
        g.ball(((i-1)*.628,-1.948,.436),.027,'brass',11,9)
    g.finish('South bed · damask cushions & foot chest',A,m)
    rug(A,pose(-16.216,24.917,0),3.758,2.976)
    cabinet(A,pose(-17.102,22.499,0,rz=pi),2.289,3.334,8,lanes=2,lower=.361,decor=True,contrast=True)
    cabinet(A,pose(-17.985,23.07,0,rz=pi/2),.802,3.248,7,lower=.513,decor=True)
    T=pose(-13.985,22.612,0,rz=pi)
    instance('Chest of drawers',chest,A,T)
    obj('Scholar · corner armchair',bpy.data.objects['Yoruko · low reading chair by the chest'].data,A,
        dimensional(pose(-15.295,22.971,.003,rz=2.949),.924))
    instance('Nightstand',lambda q:table(q,.727,.671,.769),A,pose(-17.805,25.897,0,rz=pi/2))
    instance('A shaded lamp',behind,A,dimensional(pose(-17.828,25.914,.774),1.065))
    cup(A,pose(-17.594,26.043,.773,rz=.42),.922)
    jewel(A,T@pose(-.235,-.032,1.247,rz=.195),1,.953)
    lamp(A,pose(-15.414,22.118,1.922,rz=pi),13,.639)
    framed(A,pose(-13.186,24.543,2.367,rz=-pi/2),1.24,1.21,436534)
    light('Amber · bedside',(-17.768,25.913,1.37),15,WARM,.142)
    light('South suite · ceiling',(-15.378,24.739,2.937),131,rgb('ffeed4'),2.712,target=(-16.494,24.93,.448))
    light('South suite · reflected light',(-13.472,25.007,2.19),81,rgb('ffeddb'),1.782,target=(-17.061,24.716,.949),rect=1.748)
    light('Suite · blue return',(-16.86,22.929,2.889),47,rgb('bcd7ed'),1.91,target=(-15,26.481,1.554))
def indigo():
    T=pose(-21.294,23.691,.013,rz=pi)
    bed=obj('South suite · blue four-poster',bpy.data.objects['The bed · turned headboard'].data,B,T)
    swatch(bed,('runner','moss','wine'),'indigo')
    swatch(bed,('rosewood',),'oak')
    g=Geo()
    for x in [-1,1]:
        for y in [-1,1]:
            turn(g,(x*1.011,y*1.286,0),2.704,.053,'oak',14)
            g.ball((x*1.011,y*1.286,2.819),.074,'brass',11,8)
        g.b((x*1.01,0,2.655),(.095,2.664,.142),'oak',.015)
        g.b((0,x*1.276,2.655),(2.121,.09,.142),'walnut',.012)
        def drape(u,v):
            return x*(.968+.041*cos(u*29.4+v)), 1.252-u*(.41+.316*v+.108*cos(v*6)),.037+v*2.657
        g.grid(drape,34,28,'indigo')
    g.finish('Blue hangings and turned columns',B,T)
    cabinet(B,pose(-23.394,24.462,0,rz=pi/2),3.812,3.316,7,lanes=3,lower=.461,decor=True)
    rug(B,pose(-21.84,25.536,0),2.631,1.931)
    instance('Bedroom  ·  light',standing,B,pose(-22.763,23.221,0))
    instance('Nightstand',lambda q:table(q,.727,.671,.769),B,pose(-19.713,23.017,0))
    cup(B,pose(-19.742,23.034,.771))
    instance('A shaded lamp',behind,B,pose(-19.631,22.811,.782))
    instance('Chest of drawers',chest,B,pose(-19.268,25.314,0,rz=-pi/2))
    lamp(B,pose(-19.328,22.162,1.784,rz=pi),14,.63)
    light('Indigo · linen',(-22.711,23.107,1.679),24,WARM,.171)
    light('Indigo · reading',(-20.944,25.082,2.826),123,rgb('e3e5f8'),2.187,target=(-21.217,23.378,.416),rect=1.798)
def install():
    room_shell();rosewood();indigo()
    # Reuse the existing catalogue of 20 leather bindings, node group and textures.
    count=S.get('catalogue_count',0)
    catalog.tree=next(o.modifiers[0].node_group for o in S.objects if o.name.startswith('CAT  /') and o.modifiers)
    catalog.instancer=lambda:None
    catalog.finish()
    S['catalogue_count']=count+catalog.count

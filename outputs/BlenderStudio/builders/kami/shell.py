from geo import *
EX='01   |   Island · portico'
AT='02   |   Rotunda · orrery'
HA='03   |   Great hall · rose'
AL='04   |   Reading alcove'
CO='05   |   Gallery · bedroom'
TE='06   |   Dining · tea salon'
VA='07   |   Grimoire vault'
FX='09   |   Paper & dust'
ZONE=[EX,AT,HA,AL,CO,TE,VA]
def wall(g,x1,x2,h,mat,y=0,depth=.25,z=0):
    g.b(((x1+x2)/2,y,z+(h-z)/2),(x2-x1,depth,h-z),mat)
def archfill(g,r,h,top,depth,mat,n=32):
    # right and left spandrels, with real opening
    for j in range(n):
        t0=pi*j/n;t1=pi*(j+1)/n
        a,b=r*cos(t0),r*cos(t1)
        g.prism([(b,h+r*sin(t1)),(a,h+r*sin(t0)),(a,top),(b,top)],-depth/2,depth/2,mat,'xz')
def opening(g,l,r,h,frame,top,depth,mat='plaster',trim='oak',arch=True):
    wall(g,l,-r,top,mat,depth=depth)
    wall(g,r,frame,top,mat,depth=depth)
    if arch:
        archfill(g,r,h,top,depth,mat)
        g.band((0,0,h),r-.01,r+.15,depth+.15,trim)
        g.band((0,0,h),r+.066,r+.086,depth+.18,'brass')
    else:wall(g,-r,r,top,mat,depth=depth,z=h)
    for sign in (-1,1):
        g.b((sign*(r+.075),0,h/2),(.16,depth+.15,h),trim,.018)
        for z,w,ht in [(.15,.26,.3),(.32,.23,.06),(h-.09,.24,.09),(h-.012,.28,.065)]:
            g.b((sign*(r+.075),0,z),(w,depth+.21,ht),trim,.01)
    if not arch:g.b((0,0,h+.08),(2*r+.4,depth+.18,.16),trim,.012)

def doorpair(col,x,y,w,h,frames,iron=False,detail=True):
    r=w/2
    for side in (-1,1):
        hingeObj=hinge(('01 · Entrance' if iron else '02 · Library')+' / '+str(side),col,(x+side*r,y,0),0,-side*1.73,frames)
        g=Geo();q=g.at(-side*r/2,0,0)
        m='iron' if iron else 'oak'
        q.b((0,0,h/2),(r-.016,.078,h),'clear' if iron else 'oak2',.005)
        for xo in (-1,1):q.b((xo*(r/2-.055),0,h/2),(.098,.136,h),m,.009)
        for z in (.085,h-.085):q.b((0,0,z),(r,.136,.165),m,.01)
        if iron:
            for i in range(1,6):q.b(((i/6-.5)*r,0,h/2),(.027,.13,h-.12),m,.003)
            for off in [0,.68,2.82]:
                if off:q.b((0,0,off),(r,.15,.05),m,.004)
            for side2 in (-1,1):
                for a,b in [(.14,.7),(.72,h-.2)]:
                    q.line((-r*.42,-.08,a if side2==1 else b),(r*.42,-.08,b if side2==1 else a),.025,m,10)
            if detail:
                for k in range(4):
                    for si in (-1,1):
                        a=k*pi/2
                        q.bez([(.0,-.098,1.63),(.6*si,-.098,1.63+.55*(k-1.5)),(.4*si,-.098,1.63+.92*(k-1.5)),
                               (.13*si,-.098,1.63+.56*(k-1.5))],.014,'iron')
                q.tor((0,-.105,1.65),.13,.021,'brass',plane='xz')
        else:
            for z,ht in [(.64,.77),(h/2+.48,h-1.42)]:
                for j in range(3):
                    q.b((0,0,z),(r-.24-.086*j,.113+.026*j,ht-.085*j),('dark','brass','oak')[j],.012)
        for sign in (-1,1):
            q.line((-side*(r/2-.16),sign*.124,1.07),(-side*(r/2-.16),sign*.124,1.61),.026,'brass',12)
            for z in (1.07,1.61):
                q.ball((-side*(r/2-.16),sign*.122,z),.046,'brass')
                q.line((-side*(r/2-.16),0,z),(-side*(r/2-.16),sign*.123,z),.025,'brass')
        g.finish('Animated pair · '+str(side),col,parent=hingeObj)
    # Transom stays above the swinging leaves.
    g=Geo();q=g.at(x,y,h)
    q.band((0,0,0),.001,r,.026,'clear' if iron else 'oak2',0,pi,56)
    q.b((0,0,.018),(2*r,.17,.1),'iron' if iron else 'oak')
    for j in range(1,12):
        a=pi*j/12
        q.line((0,-.011,0),(r*cos(a),-.011,r*sin(a)),.019,'iron' if iron else 'brass')
    q.band((0,0,0),.45*r,.48*r,.11,'brass')
    g.finish('Sunburst transom',col)

def shell(detail=False):
    for s in ZONE:group(s)
    g=Geo()
    g.b((1.574,7.2,-.115),(18.377,14.6,.22),'marble')
    # Only the central door spans this wall. Wing windows reside in the facade module.
    opening(g,-3.32,1.42,3.8,3.32,8.103,.36,'stone','trim')
    g.finish('Entrance portal',EX)
    doorpair(EX,0,-.01,2.84,3.8,(211,300),True,detail)
    g=Geo()
    for j in range(16):
        if j in (0,8):continue
        a=j*tau/16
        q=g.at(7.29*sin(a),7.2-7.29*cos(a),0,rz=a+pi)
        q.b((0,0,4.07),(2.93,.24,8.16),'plaster')
    g.band((0,7.2,5.31),5.56,7.36,.22,'oak',0,tau,128,'xy')
    for z,r1,r2,h,m in [(5.14,5.48,5.95,.14,'dark'),(5.4,5.48,5.74,.11,'oak'),
                          (7.93,6.74,7.5,.28,'oak'),(8.15,6.36,7.55,.18,'trim')]:
        g.band((0,7.2,z),r1,r2,h,m,0,tau,128,'xy')
    for j in range(32):
        a=-pi/2-.54-j*.059
        g.band((0,7.2,5.42*(j+1)/32-.09),4.12,5.56,.18,'oak',a-.059,a,5,'xy')
        g.band((0,7.2,5.42*(j+1)/32+.004),4.1,5.56,.011,'brass',a-.003,a+.004,1,'xy')
    for j in range(24):
        a=j*tau/24
        g.sweep([(6.47*cos(a)*cos(t),7.2+6.47*sin(a)*cos(t),8.19+2.41*sin(t))
                 for t in [i*.5*pi/22 for i in range(23)]],.054,'iron',8)
    for j in range(6):
        t=j*pi/12
        g.tor((0,7.2,8.19+2.41*sin(t)),6.47*cos(t),.052,'iron',96)
    if detail:
        g.grid(lambda u,v:(6.49*cos(tau*u)*cos(v*pi/2),7.2+6.49*sin(u*tau)*cos(v*pi/2),8.24+2.41*sin(v*pi/2)),96,18,'skylight')
    g.finish('Rotunda · shell and rising stair',AT)
    g=Geo()
    opening(g.at(0,14.4,0),-7.4,1.49,3.32,7.4,8.2,.34)
    g.finish('Inner gate',AT)
    doorpair(AT,0,14.4,2.98,3.32,(492,571),False,detail)
    g=Geo()
    g.b((0,24.60,-.09),(13.78,20.47,.18),'floor')
    g.b((0,24.60,6.99),(13.85,20.5,.22),'plaster')
    g.b((6.8,24.6,3.5),(.28,20.5,7),'plaster')
    opening(g.at(-6.8,30.2,0,rz=pi/2),-15.8,1.43,2.67,4.6,7,.28)
    # Actual rose aperture, not a decal.
    q=g.at(0,34.8,0)
    wall(q,-6.9,-1.65,7,'plaster',depth=.4);wall(q,1.65,6.9,7,'plaster',depth=.4)
    archfill(q,1.65,4.16,7,.4,'plaster',72)
    archfill(q.at(ry=pi),1.65,-4.16,0,.4,'plaster',72)
    q.tor((0,-.19,4.16),1.64,.125,'trim',96,10,'xz')
    g.finish('Hall · masonry and punched apse',HA)
    g=Geo()
    g.b((-9.9,30.7,-.085),(6.4,7.9,.17),'floor')
    g.b((-9.9,30.7,4.53),(6.4,7.9,.18),'plaster')
    g.b((-9.9,34.6,2.24),(6.4,.22,4.48),'plaster')
    q=g.at(-10.4,26.8,0)
    wall(q,-2.7,-1.18,4.48,'plaster',depth=.22)
    wall(q,1.18,3.69,4.48,'plaster',depth=.22)
    wall(q,-1.18,1.18,.76,'plaster',depth=.22)
    wall(q,-1.18,1.18,4.48,'plaster',depth=.22,z=4.13)
    for ix in range(5):q.b((-1.18+.59*ix,0,2.445),(.04,.16,3.43),'oak2')
    for i in range(6):q.b((0,0,.76+i*.674),(2.4,.16,.045),'oak2')
    if detail:q.b((0,0,2.445),(2.36,.023,3.38),'skylight')
    opening(g.at(-13,29,0,rz=pi/2),-2.2,1.12,2.48,5.65,4.48,.24)
    g.finish('Private alcove · walls',AL)
    g=Geo()
    g.b((-18.5,29,-.086),(11.2,2.86,.17),'floor')
    g.b((-18.5,29,3.88),(11.2,2.86,.16),'plaster')
    g.b((-18.5,27.55,1.9),(11,.22,3.8),'plaster')
    opening(g.at(-19.25,30.45,0),-4.75,1.12,2.78,6.25,3.8,.21,arch=False)
    g.b((-18.9,33.55,-.085),(7.6,6.25,.17),'floor')
    g.b((-18.9,33.55,3.89),(7.6,6.25,.18),'plaster')
    for x in (-22.7,-15.1):g.b((x,33.55,1.9),(.2,6.25,3.8),'plaster')
    g.b((-18.9,36.66,1.9),(7.65,.2,3.8),'plaster')
    g.at(-20.35,30.45,0,rz=1.474).b((1.106,0,1.38),(2.21,.09,2.76),'oak',.014)
    g.finish('Passage & ajar bedroom',CO)
    g=Geo()
    g.b((-28.52,29.3,-.095),(9.23,12.77,.19),'floor')
    g.b((-28.52,29.3,4.93),(9.23,12.77,.2),'plaster')
    opening(g.at(-24,29,0,rz=pi/2),-6,1.32,2.45,6.64,4.9,.27)
    for y in (23,35.61):g.b((-28.5,y,2.45),(9.15,.22,4.9),'plaster')
    opening(g.at(-33,29.45,0,rz=pi/2),-6.45,1.27,3.38,6.20,4.9,.34,'plaster','oak',False)
    g.finish('Salon & refectory · shell',TE)
    slide=block('03 · A shelf gives way',TE,pose(-32.87,29.45,0,rz=pi/2))
    key(slide,'location',[(1480,(-32.87,29.45,0)),(1504,(-33.649,29.45,0)),(1558,(-33.649,32.2,0))])
    g=Geo()
    g.b((0,0,1.657),(2.51,.22,3.31),'oak',.012)
    for i in range(9):g.b((0,-.17,.12+.38*i),(2.42,.31,.055),'oak2',.006)
    g.finish('Concealed folio shelves',TE,parent=slide)
    g=Geo()
    for i in range(4):
        g.b((-33.26-.45*i,29.45,-.14-.16*i),(.45,4,.28),'stone',.018)
    g.b((-38.08,29.45,-.77),(10.2,9.14,.26),'vault')
    for y in (24.95,33.95):g.b((-38.05,y,1.45),(10.3,.28,4.28),'vault')
    g.b((-43,29.45,3),(.26,9.15,7.8),'vault')
    for x in (-34.35,-36.4,-38.45,-40.5,-42.55):
        g.at(x,29.45,2.98,rz=pi/2).band((0,0,0),4.08,4.36,.26,'trim')
    for x,deep in [(-35.76,5.52),(-41.76,2.72)]:
        g.at(x,29.45,2.98,rz=pi/2).band((0,0,0),4.33,4.57,deep,'vault',n=72)
    for a,b in ((0,1.39),(pi-1.39,pi)):
        g.at(-39.46,29.45,2.98,rz=pi/2).band((0,0,0),4.33,4.57,1.88,'vault',a,b)
    g.finish('Vault · cut light well',VA)
    return slide

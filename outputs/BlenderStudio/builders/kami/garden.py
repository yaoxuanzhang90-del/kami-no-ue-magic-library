"""Reproducible garden. Branching paths, phyllotaxis, folds in leaves, and individual sterile florets."""
from shell import *
from ornament import dimensional
R=random.Random(76359)
GA='01b  |   Island · pine grove'
GB='01c  |   Island · border beds'
GC='01d  |   Island · lawns'
def randball(rng):
    a=rng.random()*tau;z=rng.uniform(-1,1);r=sqrt(1-z*z)*rng.random()**.3333
    return V((r*cos(a),r*sin(a),z*rng.random()**.333))
def leaf(g,pos,a,l,w,b,m,droop=0):
    fw=V((l*cos(a),l*sin(a),l*b))
    side=V((-sin(a)*w,cos(a)*w,w*.327*sin(a*15)))
    v=V(pos)
    mid=v+fw*.52+V((0,0,droop))
    g.add([v,mid-side,mid+V((0,0,w*.212)),mid+side,v+fw],
          [(0,1,2),(0,2,3),(1,4,2),(2,4,3)],m,True)
def pine(g,seed):
    rng=random.Random(seed)
    def drift(z):
        return V((.212*sin(z*.63+seed)+.021*z,.248*cos(z*.571),z))
    g.sweep([drift(-.15+z*.311) for z in range(47)],lambda t:.33*(1-t)**1.33+.041,'bark',15)
    for j in range(7):
        a=j*tau/7
        g.sweep([drift(.7),drift(.26)+V((.169*cos(a),.17*sin(a),0)),drift(.0)+V((.832*cos(a),.832*sin(a),-.071))],
                  lambda p:.13-.08*p,'bark',7)
    def bough(a,p,d,old):
        f=V((cos(a),sin(a),rng.uniform(.126,.44)))
        b=V((-f.y,f.x,0))*rng.uniform(-1.2,1.12)
        v=drift(p)
        if old:d*=.509
        jn=v+d*f*.48+V((0,0,rng.uniform(.0,.59)))
        end=v+d*f+b*.37
        g.sweep([v,jn,jn*.38+end*.62+b*.239,end],lambda t:(.104 if old else .071)*(1-.87*t),'bark',8)
        if old and rng.random()<.44:return
        for s in range(rng.randint(4,7)):
            u=rng.uniform(.084,1.041)
            pt=jn*(1-u)+end*u
            phase=a+rng.uniform(-1.486,1.486)
            leaf_end=pt+V((cos(phase),sin(phase),rng.uniform(.17,.632)))*rng.uniform(.612,1.431)
            peak=leaf_end+V((0,0,rng.uniform(.156,.601)))
            g.sweep([pt,pt*.42+leaf_end*.58,leaf_end,peak],lambda t:.034-.028*t,'bark',6)
            for j in range(7):
                h=randball(rng);center=peak+V((h.x*.96,h.y*.97,h.z*.418))
                if j<2:g.line(leaf_end,center,.012,'bark',5,.005)
                for k in range(21):
                    v=randball(rng)
                    x=center+V((v.x*.55,v.y*.53,v.z*.326))
                    angle=rng.uniform(0,tau)
                    mat=rng.choice(['pine','winter','ivy','olivine','pine','winter'] if v.z<.12 else ['ivy','olivine','fern','pine','pine'])
                    leaf(g,x,angle,rng.uniform(.166,.44),rng.uniform(.059,.143),rng.uniform(-.22,.749),mat,.031)
                    if k%3==0:leaf(g,x,angle+1.21,.224,.072,.477,mat,.05)
    for j in range(26):
        z=3.321+j*.393+rng.uniform(-.323,.351)
        a=j*2.399+rng.random()*.827
        bough(a,z,rng.uniform(2.981,4.57)*(1-.73*((z-6.72)/7.27)**2),j<6)
def evergreen(g,seed):
    rng=random.Random(seed)
    for j in range(8):
        a=2.399*j
        b=V((.161*cos(a),.181*sin(a),.42))
        top=V((.459*cos(a),.437*sin(a),.19+rng.random()*.462))
        g.line((0,0,0),b,.034,'bark',6,.021)
        g.line(b,top,.021,'bark',5,.009)
        for k in range(226):
            v=randball(rng)
            p=top+V((.49*v.x,.48*v.y,.441*v.z))
            if p.z<.018:continue
            col=rng.choice(['winter','pine','olivine','ivy','fern','ivy'] if p.z<.666 else ['olivine','sage','spring','fern','olivine'])
            leaf(g,p,a+rng.uniform(-2.72,2.71),rng.uniform(.058,.136),rng.uniform(.018,.043),v.z+rng.random()*.327,col,.008)
def bract(g,center,n,col,rot,width):
    ex=n.orthogonal().normalized();ey=n.cross(ex).normalized()
    for i in range(4):
        a=rot+i*pi/2
        dx=(cos(a)*ex+sin(a)*ey)*width
        dy=(sin(a)*ex-cos(a)*ey)*width*.427
        g.add([center,center+.6*dx+dy,center+dx+.243*n*width,center+.6*dx-dy],[(0,1,2,3)],col,True)
def bush(g,seed):
    rng=random.Random(seed)
    colors=rng.choice([['azure','hydrangea','rose','azure'],['hydrangea','hydrangea','azure','azure'],['azure','pollen','rose','rose']])
    for j in range(17):
        a=2.399*j
        d=.098+.528*sqrt(j/17)+rng.uniform(-.055,.087)
        tip=V((d*cos(a),d*sin(a),1.049-d*.803+rng.uniform(-.12,.119)))
        root=tip*.382+V((0,0,-.067));mid=tip*.67+V((0,0,.03))
        g.sweep([(0,0,-.054),root,mid,tip],lambda t:.012-.007*t,'olivine',5)
        for i in range(17):
            u=rng.uniform(.287,.965)
            x=tip*u
            t=i*2.399+a
            c=rng.choice(['olivine','ivy','pine','fern','sage','olivine','ivy'])
            leaf(g,x,t,rng.uniform(.147,.293),rng.uniform(.064,.108),rng.uniform(-.519,.241),c,rng.uniform(.046,.105))
        if j%4==3:continue
        # phyllotaxis on a hemispheric flower head
        r=rng.uniform(.096,.147)
        tint=rng.choice(colors)
        for j in range(53):
            z=1-j*1.31/53
            z1=sqrt(1-z*z);t=j*2.399+seed*.64
            n=V((z1*cos(t),z1*sin(t),z))
            bract(g,tip+n*(r*(1+rng.uniform(-.097,.088))),n,tint if rng.random()<.82 else rng.choice(colors),rng.uniform(0,2),r*rng.uniform(.161,.309))
def grass(g,index):
    rng=random.Random(33+index)
    for j in range(375):
        x=rng.uniform(-.72,.72);y=rng.uniform(-.72,.72)
        for i in range(5):
            w=rng.uniform(.0021,.008)
            a=i*2.399+sin(j)
            dx,dy=cos(a),sin(a)
            m=rng.choice(['olivine','ivy','fern','sage','spring'])
            h=rng.uniform(.041,.156)
            g.face([(x-w*dy,y+w*dx,0),(x+w*dy,y-w*dx,0),(x+h*.57*dx,y+h*.57*dy,h)],m)
def climbing(g,k):
    rng=random.Random(29+k)
    for j in range(6):
        h=rng.uniform(.64,3.81)
        w=rng.uniform(-.317,.342)
        def vine(t):return (w*t+.079*sin(15*t+j),-.016+.026*sin(t*18),t*h)
        g.sweep([vine(i/24) for i in range(25)],lambda u:.012-.009*u,'ivy',5)
        for i in range(int(h*37)):
            t=rng.random()
            pt=V(vine(t))
            slope=rng.uniform(-.66,.61)
            m=rng.choice(['olivine','ivy','pine','fern','olivine','ivy'])
            leaf(g,pt,rng.uniform(-2.92,-.09),rng.uniform(.092,.29),rng.uniform(.024,.068),slope,m,.037)
def plants():
    for c in (GA,GB,GC):group(c,group(EX))
    # Tree line is set behind the stonework and left open over the rotunda.
    tree_positions=[(-10.63,-2.24,1.168),(-13.03,2.614,1.27),(-12.1,-5.935,1.07),(-14.787,-3.362,.76),
        (-11.3,6.783,1.23),(-14.39,12.511,1.12),(14.823,-.47,1.24),(12.963,-5.819,1.172),
        (17.84,-5.48,1.317),(16.516,6.18,1.41),(19.87,5.298,1.024),(-16.621,-10.071,1.1),
        (-15.992,-15.996,.92),(16.567,-13.982,1.21),(-20.348,-11.889,1.34),
        (17.991,-3.21,.706),(15.413,2.213,.757),(16.922,-9.913,.566),(-12.229,10.767,.756),(-11.836,6.214,.731)]
    for j in range(11):
        tree_positions.append((-14.325+j*3.513,17.789+R.uniform(-2,3.2),R.uniform(.946,1.37)))
    for j in range(19):
        a=2.399*j
        tree_positions.append((-10.283+32.13*cos(a),9.41+31.7*sin(a),R.uniform(.731,1.32)))
    for i,(x,y,k) in enumerate(tree_positions):
        if (-8<x<9 and 13<y<36) or (-43<x<-7 and 23<y<37) or (-13.5<x<12.9 and -31<y<-6):continue
        if x>11 and y<-1.2:x+=2.15
        j=i%3
        instance('Stone pine · %d'%j,lambda g:pine(g,632+j*91),GA,dimensional(pose(x,y,-1.02,rz=R.random()*tau),k*R.uniform(.78,1.1),k,k))
    for i in range(94):
        s=(-1)**i
        if i<36:
            x=s*R.uniform(3.763,7.907);y=R.uniform(-3.88,-1.054)
            if s>0 and x>5.05:continue
            size=R.uniform(.484,1.226)
        else:
            x=s*R.uniform(8.233,15.714);y=R.uniform(-8.738,7.24)
            if x>0 and x<12.193 and y>-4.359:continue
            size=R.uniform(.898,2.46)
        j=i%3
        instance('Boxwood %d'%j,lambda g:evergreen(g,218+j),GB,dimensional(pose(x,y,-.982,rz=R.random()*tau),size))
    for i in range(23):
        j=i%3
        x=R.uniform(14.94,21.54)
        y=R.uniform(-3.84,6.14)
        size=R.uniform(2.251,4.72)
        instance('Boxwood %d'%j,lambda g:evergreen(g,218+j),GB,dimensional(pose(x,y,-.982,rz=R.random()*tau),size))
    beds=[(-4.02,-3.62,1.28),(-4.46,-2.72,.95),(-5.118,-3.798,.88),(-6.723,-2.908,1.261),(-7.726,-2.717,1.68),
       (-7.115,-3.982,1.055),(-9.444,-3.11,1.16),(-5.389,-8.066,1.19),(-7.239,-9.627,1.347),(-8.601,-8.135,1.318),
       (3.667,-3.84,.877),(4.022,-3.127,1.283),(4.901,-3.989,.796),(5.951,-4.216,.991),
       (6.718,-4.237,.617),(9.783,-4.376,1.212),(10.551,-4.585,.941),(11.254,-4.694,1.087),
       (5.37,-9.797,1.271),(4.364,-10.811,.824),(3.776,-11.832,1.36),(-8.098,-13.651,1.386),
       (4.276,-11.916,1.155),(4.882,-12.442,.94),(3.122,-12.967,.756),(-7.584,-9.117,.697)]
    for i,(x,y,k) in enumerate(beds):
        j=i%3
        instance('Hydrangea macrophyllia %d'%j,lambda g:bush(g,753+j*112),GB,dimensional(pose(x,y,-.99,rz=R.random()*tau),k))
    for i,(x,y) in enumerate([(-7.313,-.475),(-5.633,-.398),(-3.183,-.419),(3.74,-.38),(5.106,-.434),(6.298,-4.123),(10.486,-4.13)]):
        j=i%3
        instance('Hedera / %d'%j,lambda g:climbing(g,j),GB,pose(x,y,-.95))
    for i in range(15):
        for j in range(12):
            x=(i-7)*1.469+R.uniform(-.123,.122);y=-1.098-j*1.469
            if abs(x)<2 or x>4.842 and y>-4.424 or -6.45<y<-4.1:continue
            k=(i*11+j)%3
            instance('Grass · %d'%k,lambda g:grass(g,k),GC,dimensional(pose(x,y,-1.,rz=R.random()*tau),1,1,R.uniform(.3,.937)))

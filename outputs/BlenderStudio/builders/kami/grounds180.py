"""All-around stone shells, wing roofs, coastal contour, formal walks and planting.
The roof of the magic chamber retains the original light well."""
from shell import *
from surface import rgb,rgba,base,irregular,noise,link,node,coord,ramp,mathN,bump
from ornament import dimensional
from estate import chimney,shutters
R=random.Random(11804)
COAST='01f  |   Littoral and rocky coves'
ROOF='01g  |   Leadwork · west wing'
WALK='01h  |   Linden court and orangery'
CX,CY=-10.26,8.75
def roof(g,x,y,X,Y,z,h,mat='slate',pitch=1):
    w=X-x;d=Y-y
    p=g.at((x+X)/2,(y+Y)/2,z,rz=pi*.5 if w<d else 0)
    a,b=max(d,w)/2,min(d,w)/2
    c=max(.09,a-b*pitch)
    ends=[(-c,0,h),(c,0,h)]
    p.line(*ends,.066,'verdigris')
    for s in [-1,1]:
        side=[(-a,b*s,0),(a,b*s,0),(c,0,h),(-c,0,h)]
        p.face(side if s<0 else side[::-1],mat)
        p.face([(a*s,-b*s,0),(a*s,b*s,0),(s*c,0,h)],mat)
        for v in (-1,1):
            p.line((s*c,0,h),(a*s,v*b,0),.061,'iron',9)
        for u,k,o in [(0,.119,'iron'),(-.132,.142,'trim'),(-.27,.082,'stone')]:
            p.b((0,b*s+(-.07 if u else 0)*s,u),(a*2+.06,.183,k),o,.013)
            p.b((a*s+(-.07 if u else 0)*s,0,u),(.183,b*2+.06,k),o,.013)
    # regular lead drip seams on the verge
    n=int(2*c/1.147)
    for j in range(n+1):
        x=-c+2*c*j/max(1,n)
        for s in (-1,1):
            p.line((x,0,h+.008),(x,s*b,.008),.013,'iron',6)
def dormer(g):
    g.b((0,.69,.457),(1.076,1.501,1.339),'stone')
    g.b((0,-.085,.525),(.79,.077,.956),'iron')
    for i in (-1,0,1):
        g.b((i*.406,-.13,.541),(.064,.097,.998),'paint',.004)
        g.b((0,-.14,.541+i*.48),(.888,.078,.064),'paint',.004)
    g.prism([(-.599,1.101),(.599,1.101),(0,1.723)],-.02,1.302,'ashlar0','xz')
    for n in (-1,1):
        g.beam((n*.751,-.246,.981),(0,-.246,1.763),.115,.108,'trim',.008)
        g.at(.357*n,.72,1.369,ry=n*.798).b((0,0,0),(1.09,1.938,.115),'verdigris',.008)
def facade(g):
    g.b((0,.026,1.526),(2.55,.16,5.01),'stone')
    g.b((0,-.081,1.799),(1.278,.092,2.35),'iron',.01)
    g.b((0,-.14,1.799),(1.212,.024,2.228),'clear')
    for k in (-1,1):
        g.b((k*.637,-.168,1.799),(.105,.134,2.441),'ashlar1',.01)
        g.b((0,-.192,1.799+1.225*k),(1.621,.31,.182),'trim',.01)
        g.b((k*.884,-.147,1.799),(.334,.096,2.248),'celadon',.015)
        for j in range(15):
            g.b((k*.884,-.2,.862+.136*j),(.288,.071,.041),'iron',.005)
    g.b((0,-.172,1.799),(.056,.085,2.26),'paint',.004)
    for j in range(3):g.b((0,-.175,1.211+j*.597),(1.19,.078,.059),'paint',.006)
    for z,h,d in [(-.457,.989,.284),(.092,.139,.421),(3.61,.148,.369),(3.83,.17,.465)]:
        g.b((0,-.008,z),(2.548,d,h),'ashlar1',.01)
    for j in range(12):g.b((-1.208,-.074,-.685+j*.397),(.199+.134*(j%2),.214,.393),'ashlar4',.009)
def floor_wings():
    g=Geo()
    # Higher pitches cover the rain decks of the original buildings.
    roof(g,-7.516,14.112,7.512,35.269,7.69,3.182)
    roof(g,-13.338,26.366,-7.189,35.04,5.017,1.644)
    roof(g,-24.326,21.44,-12.788,30.944,4.421,2.337)
    roof(g,-23.057,29.949,-14.71,37.122,4.451,1.763)
    roof(g,-33.38,22.433,-23.629,36.091,5.489,2.621)
    for x,y,X,Y,z in [(-6.946,14.334,6.949,34.933,7.52),(-13.119,26.679,-6.811,34.747,4.87),
                       (-24,21.77,-13,30.44,4.28),(-22.79,30.402,-14.995,36.799,4.295),(-33.136,22.87,-23.869,35.79,5.33)]:
        g.b(((x+X)/2,(y+Y)/2,z-.153),(X-x,Y-y,.468),'stone')
        g.b(((x+X)/2,(y+Y)/2,-.515),(X-x,Y-y,.945),'ashlar3',.017)
    # East and west retaining piers.
    for x in (-6.94,6.94):
        for j in range(5):
            y=15.19+j*4.669
            if x<0 and j>=3:continue
            g.b((x,y,3.49),(.555,.62,7.97),'stone',.032)
            for z in (1.14,5.918,7.125):
                g.b((x,y,z),(.765,.742,.159),'trim',.017)
            g.cyl((x,y,7.81),.177,1.124,'ashlar2',8)
            g.ball((x,y,8.37),.212,'verdigris',8,6)
    bays=[((-32.97,22.72),(-24.03,22.72),3,1.282),((-24,21.75),(-13,21.75),4,1.033),
          ((-22.78,36.94),(-15.13,36.94),3,1.02),((-33.125,35.89),(-24,35.89),3,1.31)]
    for (x,y),(X,Y),n,k in bays:
        d=(X-x)/n
        for j in range(n):
            o=pose(x+(j+.5)*d,y,0,rz=pi if y>30 else 0)
            instance('Manor / stone wing bay',facade,ROOF,dimensional(o,d/2.55,1,k))
    for j in range(3):
        x=-21.953+3.376*j
        instance('Dormer / lead hood',dormer,ROOF,pose(x,22.246,4.679))
    for i in range(4):
        for side in (-1,1):
            instance('Dormer / lead hood',dormer,ROOF,pose(side*6.124,18.141+4.21*i,8.14,rz=side*pi/2))
    for x,y,z in [(-22.95,28.29,5.044),(-25.15,28.027,5.885),(-2.5,19.842,8.484),(4.622,30.095,8.129)]:
        instance('Paired chimney caps',chimney,ROOF,pose(x,y,z))
    # Stone arched end and separate weather seams leave the cut-out high window functional.
    g.b((-38,29.45,-.802),(10,9.012,.269),'stone',.033)
    for x in (-42.96,-33.11):
        for j in range(36):
            a=pi*j/36;b=pi*(j+1)/36
            g.face([(x,29.45,2.98),(x,29.45+4.52*cos(a),2.98+4.52*sin(a)),(x,29.45+4.52*cos(b),2.98+4.52*sin(b))],'stone')
    for j in range(8):
        x=-42.99+1.395*j
        if abs(x+39.46)<.98:continue
        g.at(x,29.45,2.98,rz=pi/2).band((0,0,0),4.56,4.64,.152,'verdigris',n=48)
        for y in (24.97,33.927):
            g.b((x,y,1.059),(.385,.585,4.119),'stone',.017)
    for x in [-40.39,-38.535]:
        g.b((x,29.45,7.469),(.079,1.554,.189),'bronze',.007)
    g.b((-39.46,29.45,7.57),(1.851,1.544,.031),'skylight')
    for j in range(5):g.b((-39.46,28.71+.368*j,7.597),(1.934,.027,.077),'bronze')
    for j in range(4):
        q=g.at(-42.782+2.789*j,24.926,.02)
        q.band((0,-.14,1.761),.852,.968,.163,'ashlar2')
        for s in (-1,1):q.b((s*.9,-.162,.51),(.124,.19,2.53),'ashlar4')
    g.finish('Hip ridges, flashings and rain heads',ROOF)
def perimeter(a):
    return 48.77+2.181*cos(a*3+.41)+2.573*sin(a*5)+.962*cos(11*a-.632)+.791*sin(25*a)+.4*sin(37*a)+3.75*max(0,cos(a-2.452))**14
def point(a,r,z):return (CX+r*cos(a),CY+r*sin(a),z)
def outcrop(g,k):
    rng=random.Random(647+k)
    n=9
    X=[rng.uniform(.75,1.21) for i in range(n)]
    verts=[];faces=[]
    for j,(rad,ht) in enumerate([(.89,-.32),(1,.27),(.72,.78),(.43,1.0)]):
        for i in range(n):
            a=tau*(i+.081*j)/n
            verts.append((rad*X[i]*cos(a),rad*X[i]*sin(a),ht+rng.uniform(-.12,.12)))
    for j in range(3):
        for i in range(n):
            m=n*j+i;l=n*j+((i+1)%n)
            faces.extend([(m,l,m+n),(l,l+n,m+n)])
    faces.extend([tuple(range(n-1,-1,-1)),tuple(range(n*3,n*4))])
    g.add(verts,faces,'Coastal granite '+str(k))
def shore():
    g=Geo()
    for j,color in enumerate(['766957','4f504b','6b6457','494944']):
        irregular('Coastal granite '+str(j),color,.71,.02,5.2,.047,.78)
    # Extend the actual island terrace. No camera-facing billboards.
    n=320
    for i in range(n):
        a=tau*i/n;b=tau*(i+1)/n
        def ring(t,j):
            radius=perimeter(t)
            return point(t,[36.26,40.11,radius-2.483,radius-.95,radius+.554,radius+1.798][j],
              [-1.017,-.992,-1.09+.332*cos(13*t),-1.536+.166*sin(t*19),-3.24+.216*sin(21*t),-4.286][j])
        for j,m in enumerate(['lawn','lawn','lawn','Coastal granite 0','Coastal granite 3']):
            g.face([ring(a,j),ring(a,j+1),ring(b,j+1),ring(b,j)],m)
    g.finish('Irregular turf shelf & shingle margin',COAST)
    for j in range(420):
        a=tau*j/420+R.random()*.032
        r=perimeter(a)+R.uniform(-.94,2.174)
        k=R.uniform(.466,2.278)
        ix=j%4
        instance('Foreshore / '+str(ix),lambda q:outcrop(q,ix),COAST,
                 dimensional(pose(*point(a,r,-3.709),rz=a+R.uniform(-.7,.64)),k,k*R.uniform(.87,1.57),R.uniform(.77,2.416)))
    # More varied crowns at the water's edge. Re-use the same three existing biological assets.
    for o in list(bpy.data.objects):
        x,y,z=o.location
        if o.name.startswith('Wind pine') and x<0 and y<-18:o.location.x-=6.53
        if not o.name.startswith('Stone pine'):continue
        if (-24<x<-9 and -16<y<17) or (-28<x<9 and 14<y<25):
            if y>11.6:o.location=V((R.uniform(-30,-16),R.uniform(39.4,44.4),-1.125))
            else:o.location.x=R.uniform(-37.2,-29.8)
        if -21<x<-9 and y<-10 and o.location.x>-25:o.location.x-=8
    # Vary the height of the shelter belt near the cross wing, keeping the two roofs legible.
    for o in list(bpy.data.objects):
        if not o.name.startswith('Stone pine'):continue
        x,y,z=o.location
        if -37<x<-25 and y<19:
            o.scale.z*=.63
            if x>-32:o.location.x-=4.5
        elif -18<x<-8 and -18<y<-6:o.scale.z*=.72
    for j in range(86):
        a=tau*j/86+R.uniform(-.033,.033)
        x,y,z=point(a,perimeter(a)-R.uniform(3.75,8.566),-1.131)
        if (-14<x<13 and y<-13) or (-46<x<12 and 17<y<40) or (x>10 and y<-20):continue
        scale=R.uniform(.369,1.091)
        obj('Outer grove · maritime pine',bpy.data.objects['Stone pine · %d'%(j%3)].data,COAST,
            dimensional(pose(x,y,z,rz=R.random()*tau),scale,scale*.893,scale*R.uniform(.853,1.235)))
    for j in range(114):
        a=tau*j/114
        x,y,z=point(a,perimeter(a)-R.uniform(1.878,4.01),-1.137)
        if (abs(x)<4.47 and y<0) or (-44<x<-13 and 19<y<38):continue
        obj('Gorse / clifftop',bpy.data.objects['Boxwood %d'%(j%3)].data,COAST,
            dimensional(pose(x,y,z,rz=a),R.uniform(1.3,2.84),R.uniform(1.3,2.21),R.uniform(.773,2.25)))
def orchard():
    # Glass reading pavilion in the courtyard west of the main facade.
    g=Geo()
    x,y=-12.178,4.41
    p=g.at(x,y,0)
    p.b((0,0,-.682),(8.478,10.811,.67),'ashlar3',.04)
    p.b((0,0,-.357),(8.573,10.817,.119),'marble',.02)
    for s in (-1,1):
        p.b((s*4.103,0,-.134),(.181,10.584,.45),'ashlar1')
        for j in range(6):
            p.b((s*4.104,-4.476+j*1.788,1.414),(.159,1.623,2.83),'clear')
        p.b((0,s*5.294,2.99),(8.472,.274,.157),'paint')
        p.b((4.125*s,0,2.989),(.26,10.733,.16),'paint')
        for j in range(11):
            p.b((4.124*s,-5.329+j*1.063,1.349),(.179,.086,3.356),'paint')
        for j in range(2):
            q=p.at((1.691+j*1.644)*s,-5.38,1.237)
            q.b((0,0,0),(1.592,.064,3.343),'skylight')
            for k in range(4):q.b((-.789+.525*k,-.061,0),(.041,.087,3.338),'paint')
            for k in range(7):q.b((0,-.061,-1.649+.549*k),(1.642,.081,.046),'paint')
        p.b((s*2.519,-5.382,-.206),(3.352,.279,.366),'ashlar2')
        p.b((s*.852,-5.396,1.301),(.128,.234,3.376),'trim')

        for j in range(2):
            p.b((4.11*s,-5.349+10.698*j,1.24),(.413,.414,3.583),'ashlar4',.012)
        for i in range(10):

            p.line((0,-5.35+1.185*i,4.47),(s*4.211,-5.35+1.185*i,3.019),.052,'verdigris',7)
        p.face([(0,-5.364,4.473),(s*4.169,-5.364,3.022),(s*4.169,5.364,3.022),(0,5.364,4.473)],'skylight')
        for k in range(1,5):
            p.line((s*.829*k,-5.363,4.48-.29*k),(s*.829*k,5.363,4.48-.29*k),.033,'iron',6)
    for a in (-1,1):
        p.face([(-4.16,5.374*a,3.02),(4.16,5.374*a,3.02),(0,5.374*a,4.447)],'skylight')
    p.line((0,-5.477,4.48),(0,5.477,4.48),.076,'verdigris')
    for j in range(4):p.b((0,-5.61-.36*j,-.472-.155*j),(2.592,.408,.156),'trim',.014)
    for i in range(6):
        j=i%3
        obj('Orange tree in winter garden',bpy.data.objects['Boxwood %d'%j].data,WALK,
            dimensional(pose(x+(-2.89 if i<3 else 2.89),y-3.6+(i%3)*3.51,-.317,rz=i),1.282,1.361,2.246))
    g.finish('Winter garden / cast iron and leaded glass',WALK)
def lawns():
    g=Geo()
    # Pedestrian alleys around an oblong rose lawn between the house and guest wing.
    def path(x,y,X,Y,w):
        d=math.hypot(X-x,Y-y)
        p=g.at((X+x)/2,(Y+y)/2,-.993,rz=atan2(Y-y,X-x))
        p.b((0,0,.005),(d+.055,w,.059),'path')
        for s in (-1,1):p.b((0,s*w/2,.014),(d,.116,.075),'ashlar0',.008)
    path(-12.139,-5.16,-12.139,-2.462,1.66)
    path(-14.47,-5.056,-26.031,-5.056,1.721)
    path(-25.274,-5.062,-25.274,18.656,1.716)
    path(-29.23,18.652,-9.014,18.652,1.672)
    path(-19.038,18.68,-19.038,21.98,2.15)
    path(-29.225,18.681,-29.225,22.786,2.211)
    path(-20.442,-4.88,-20.442,18.44,1.091)
    path(-24.81,10.64,-10.89,10.64,1.123)
    for j in range(52):
        a=j*tau/52
        for p in (g.at(-20.449,10.639,-.984),):
            p.band((0,0,.019),1.915,2.896,.081,'path',a,a+tau/52,3,'xy')
    for pos in [(-20.449,10.639),(-28.2,-5.221),(-13.41,14.806)]:
        obj('Court · urn and basin',bpy.data.objects['West parterre · two-tier bird bath'].data,WALK,dimensional(pose(*pos,-.98),.893))
    for x in (-23.735,-22,-18.686,-17.754):
        for y in (-1.326,3.123,6.482,14.765):
            g.b((x,y,-.834),(.734,2.771,.311),'ivy',.117)
    for sign in [-1,1]:
        for j in range(11):
            y=-27.137+j*1.826
            x=sign*(18.28+sin(y)*1.654)
            if sign<0 and y>-7:continue
            obj('Shelter · south walk',bpy.data.objects['Boxwood %d'%(j%3)].data,WALK,
                dimensional(pose(x,y,-1,rz=y),R.uniform(1.48,2.711)))
    for j in range(15):
        y=-2.481+j*1.392
        for x in (-27.227,-23.736,-17.807):
            if 8<y<13:continue
            obj('Rose allée',bpy.data.objects['Hydrangea macrophyllia %d'%(j%3)].data,WALK,
                dimensional(pose(x,y,-1.,rz=j),R.uniform(.822,1.47)))
    for j in range(8):
        obj('Yew / topiary',bpy.data.objects['Boxwood 2'].data,WALK,
            dimensional(pose(-28.813,-2.89+2.797*j,-1,rz=j),1.67,1.752,2.986))
    g.finish('Garden paths, edging and hedges',WALK)
def landscape():
    for col in [ROOF,COAST,WALK]:group(col,group(EX))
    floor_wings()
    shore()
    orchard()
    lawns()

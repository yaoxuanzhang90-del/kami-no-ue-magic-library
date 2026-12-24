"""Yoruko's papasan. A swept timber rim, tied rattan frame and sewn bowl in real 3-D."""
from shell import *
from furniture import *
from archive import cabinet
CHAIR=pose(-11.171,32.144,.012,rz=1.061)

def bowl(g):
    q=g.at(0,0,1.033,rx=.797)
    q.tor((0,0,.0),.872,.037,'walnut',132,14)
    q.tor((0,0,-.084),.85,.021,'oak2',104,9)
    q.tor((0,0,.015),.836,.014,'green',144,8)
    q.tor((0,0,.009),.822,.009,'moss',144,8)
    # Linen bindings, tied in groups of four on a single continuous rail.
    for j in range(12):
        for o in (-.022,-.0075,.0075,.022):
            b=q.at(rz=(j+.5)*tau/12+o)
            b.at(.872,0,0).tor((0,0,0),.037,.0053,'hide',21,6,'xz')
        p=q.at(rz=j*tau/12)
        p.bez([(.871,0,-.045),(.935,0,-.538),(.434,0,-.782),(.02,0,-.737)],.018,'walnut',8)
    for j in range(4):q.tor((0,0,-.713+j*.135),(.34,.61,.762,.849)[j],.019,'oak',62,7)
    q.grid(lambda u,v:(.858*u*cos(tau*v),.858*u*sin(tau*v),-.698+.608*u**2.87),38,108,'green')
    q.lathe((0,0,0),[(.858,-.09),(.859,-.058),(.84,-.006),(.828,.02),(.81,-.071)],'green',155,False)
    def bowl_inner(u,v):
        a=v*tau
        # Wrinkled short velvet near the bound rim. The seam depressions continue over the inner face.
        r=.842*u
        indent=0
        for t in [0,pi,.272*pi,.728*pi,1.27*pi,1.73*pi]:
            dx=1-cos(t-a)
            indent+=.012*exp(-836*dx)*u
        gather=.0037*(sin(57*a+4*u)+.61*sin(84*a-13*u)+.32*cos(134*a-5*u))*u**7
        stretch=.006*(sin(16*a+u*2)+.386*sin(35*a-4*u))*u**2*sin(u*pi)**.7
        crease=.012*sin(11*a+2*u)*sin(pi*u)**2*u
        z=-.478+.478*(1-sqrt(max(.00003,1.0-u**2.57)))
        side=abs(cos(a))**3.5
        bolsters=(.064+.071*side)*exp(-((u-.837)/.142)**2)
        tuck=.012*exp(-((u-.648)/.017)**2)*side
        sculpt=stretch-indent+gather+crease+bolsters-tuck
        edge=r-sculpt*u*.266-.006*u**4
        return (edge*cos(a),edge*sin(a),z+sculpt-.017*u**14)
    q.grid(bowl_inner,80,410,'green')
    for a in [0,pi,.272*pi,.728*pi]:
        points=[bowl_inner(.053+.947*i/64,a/tau) for i in range(65)]
        q.sweep(points,.005,'moss',6)
    # Above the separate oak base the cushion rests against the tilt of the shell.
    for r,h,k in [(.601,.045,.032),(.532,.161,.022),(.641,.368,.033),(.619,.431,.027)]:
        g.tor((0,0,h),r,k,'walnut',68,8)
    for j in range(10):
        b=g.at(rz=j*tau/10)
        b.bez([(.587,0,.029),(.466,0,.176),(.637,0,.18),(.654,0,.39)],.027,'walnut',9)
        b.bez([(.614,0,.037),(.611,.144,.138),(.608,.195,.361),(.552,.312,.372)],.017,'oak',8)
        for i in range(4):b.tor((.591+i*.012,0,.271+i*.017),.026,.004,'hide',14,5)
    def cushion(u,v):
        a=u*tau;b=(v-.5)*pi
        rr=signed(cos(b),.539)
        rumple=.0038*(sin(68*a+.63*sin(18*b))+.5*sin(23*a+4*b))*rr**6
        x=.616*signed(cos(a),.83)*(rr+rumple)
        y=-.123+.544*signed(sin(a),.83)*(rr+rumple*.91)
        z=.582+.136*signed(sin(b),.593)+.01*rumple+.041*(rr-.324)**2
        z-=.038*exp(-7*(x*x+(y+.193)**2))*sin(b)
        return x,y,z
    g.grid(cushion,185,32,'green')
    g.sweep([cushion(u/184,.694) for u in range(185)],.0069,'moss',7)
    g.sweep([cushion(u/184,.32) for u in range(185)],.0051,'green',6)
def stem(g):
    for a in (-1,1):
        for b in (-1,1):
            q=g.at(.382*a,.305*b,0)
            q.bez([(0,0,.563),(.19*a,0,.396),(-.095*a,0,.174),(.067*a,0,.017)],lambda t:.048*(1-.64*sin(pi*t))+.016*(1-t),'walnut',12,29)
            q.ball((.067*a,0,.033),(.057,.042,.038),'oak',10,6)
            q.cyl((.067*a,0,.018),.04,.016,'brass')
    g.b((0,0,.609),(.98,.836,.057),'walnut',.016)
    g.b((0,0,.642),(1.02,.865,.022),'oak2',.009)
    for a in range(4):
        B=(.754 if a%2 else .58)
        q=g.at(rz=pi*.5*a).at(y=-B*.5-.052,z=.501)
        width=.58 if a%2 else .745
        q.b((0,0,.009),(width,.054,.146),'oak2',.014)
        crest(q.at(0,-.044,-.069),width*.948,.145)
        for s in (-1,1):
            q.b((s*width*.5,0,.018),(.098,.082,.153),'oak',.011)
            flower(q.at(s*width*.5,-.044,.02),.048,'walnut',6)
def construct():
    for i,(m,w,h,rows,n) in enumerate([
            (pose(-12.491,32.347,0,rz=pi/2),3.956,4.15,8,3),
            (pose(-9.773,34.037,0),5.25,4.16,8,4),
            (pose(-7.306,27.934,0,rz=-pi/2),1.43,4.12,8,1),
            (pose(-7.31,32.998,0,rz=-pi/2),2.14,4.12,8,2),
            (pose(-8.126,27.304,0,rz=pi),1.911,4.083,8,2)]):
        cabinet(AL,m,w,h,rows,lower=.237,lanes=n,contrast=True)
    g=Geo()
    for y in (30.315,34.207):pier(g.at(-12.499,y,0,rz=pi/2),4.097,.288,splendid=False)
    for x in (-11.662,-9.159):pier(g.at(x,26.977,0,rz=pi),4.079,.224,splendid=False)
    for j in (0,1):
        z=.699+j*3.48
        g.b((-10.403,26.881,z),(2.59,.572,.114),'walnut',.01)
    g.finish('Case ends / sun window',AL)
    ceiling(AL,pose(-9.882,30.721,4.32),6.23,7.812,3,4)
    M=CHAIR
    rug(AL,pose(-10.609,31.578,.0,rz=.027),3.068,3.613)
    instance('Nocturne / joined papasan',bowl,AL,M)
    openbook(AL,M@pose(-.022,-.223,.727,rz=-.123,rx=.122),1.296,True,0)
    A=M@pose(-1.287,-.33,0,rz=-.423)
    instance('Gueridon / walnut and boxwood',stem,AL,A)
    for j in range(5):jewel(AL,A@pose(-.194,.033,.654+j*.0816,rz=pi/2+cos(j*5.3)*.076),[6,3,2,1,0][j],.949)
    quill(AL,A@pose(.119,-.234,.655,rz=-.12),1.062)
    cup(AL,A@pose(.303,.008,.654,rz=.116),1.233)
    levitate(AL,M@pose(.907,.31,1.817,rz=-.35,rx=1.18,ry=.374),3,1078,.246,.038,12.7)
    levitate(AL,M@pose(-.862,.445,1.592,rz=.24,rx=1.27,ry=-.324),2,1078,.219,.047,11.4)
    mist((-9.938,30.67,2.188),(5.73,7.34,4.3),'alcoveAir')
    particles(pose(-10.817,31.8,1.71),4.14,4.45,2.819,1023,51,.0014)
    # afternoon light through the southern casements, with indirect fill from the arch
    light('Sun · casement',(-9.83,20.306,5.615),53656,rgb('ffe7b3'),.306,target=(-11.754,31.811,.932),spot=16.3)
    light('Sun · reading edge',(-10.613,26.998,3.814),2402,rgb('ffe4b9'),.153,target=(-11.843,32.266,1.032),spot=9.14)
    light('Window · linen',(-10.332,27.169,2.771),102,rgb('ffedcc'),1.837,target=(-11.577,32.189,.976),rect=3.914)
    light('Arch bounce',(-7.567,31.42,2.637),47,rgb('b2c8ff'),2.041,target=(-11.33,32.448,.706),rect=2.806)
    light('Light on the gilding',(-11.495,32.808,3.432),39,rgb('ffebbc'),.976,target=(-11.223,31.716,.076))
    light('Rim / quill',(-11.916,29.869,2.657),26,rgb('fff3cd'),.457,target=(-12.47,31.643,1.336),spot=36)
    light('Raking edge',M@V((1.643,-1.481,2.976)),508,rgb('ffe8ba'),.186,target=M@V((-.517,.13,1.122)),spot=18)
    light('Hidden page glint',M@V((-.031,-.23,1.049)),.63,rgb('ffd788'),.142)

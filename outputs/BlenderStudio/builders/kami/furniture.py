from illuminations import *

def signed(a,power):
    return abs(a)**power*(1 if a>0 else -1)
def pillow(g,p,w,d,h,mat='hide',power=.382,trim='hide',seam=.004,detail=48):
    q=g.at(*p)
    def surface(a,b):
        return signed(cos(a),power)*signed(cos(b),power)*.5*w,signed(sin(a),power)*signed(cos(b),power)*.5*d,signed(sin(b),power)*h*.5
    q.grid(lambda u,v:surface(u*tau,(v-.5)*pi),detail,16,mat)
    if seam:
        for t in (-.075,.075):
            q.sweep([surface(tau*j/detail,t) for j in range(detail+1)],seam,trim,6)
def chair(g,rich=True):
    for s in (-1,1):
        for u in (-1,1):
            q=g.at(s*.299,u*.279,.0,rx=(-u*.067),ry=s*.017)
            turn(q,(0,0,0),.468,.042,'walnut',14)
            q.cyl((0,0,.026),.03,.018,'bronze',12)
        g.b((s*.307,.0,.435),(.063,.67,.097),'oak',.013)
        g.b((0,s*.287,.435),(.625,.067,.102),'walnut',.009)
        q=g.at(x=s*.306)
        q.bez([(0,-.26,.43),(0,-.20,.646),(0,-.355,.669),(0,-.298,.775)],.031,'walnut',10)
        q.bez([(0,-.314,.786),(0,-.427,.645),(0,-.286,.63),(0,-.272,.701)],.021,'oak',8)
        q.bez([(0,-.317,.77),(0,-.228,.808),(0,.188,.714),(0,.322,.854)],lambda t:.047-.014*t,'walnut',12)
        q.ball((0,-.317,.777),(.046,.065,.042),'walnut')
        q.ball((0,-.31,.754),.026,'brass',8,6)
    pillow(g,(0,-.019,.522),.622,.621,.138,'hide',.402,'hide',.004)
    q=g.at(0,.307,.442,rx=-.176)
    for s in (-1,1):
        q.b((s*.299,0,.399),(.056,.071,.833),'walnut',.017)
        q.b((s*.271,-.013,.493),(.015,.072,.599),'brass',.004)
        for z in [.2,.747]:
            q.ball((s*.292,0,z),.038,'oak')
    q.b((0,0,.793),(.679,.083,.076),'walnut',.022)
    q.b((0,0,.213),(.612,.082,.083),'oak',.013)
    pillow(q,(0,0,.493),.568,.105,.554,'hide',.369,'hide',.004)
    if rich:
        for i in range(19):
            for side in (-1,1):
                q.ball((side*.254,-.044,.232+.029*i),.007,'brass',6,4)
                q.ball(((i-9)*.027,-.044,.49+side*.253),.007,'brass',6,4)
def highback(g):
    for side in (-1,1):
        for fb in (-1,1):turn(g,(side*.416,fb*.385,0),.506,.058,'oak2',16)
        g.b((0,side*.39,.503),(.9,.074,.099),'walnut',.016)
        g.b((side*.404,0,.497),(.076,.823,.112),'walnut',.014)
        turn(g,(side*.466,-.261,.493),.33,.05,'walnut',16,1)
        g.b((side*.46,.064,.83),(.089,.765,.073),'walnut',.025)
        pillow(g,(side*.46,.069,.868),.095,.612,.067,'crimson',.5,'wine',.0038,28)
    pillow(g,(0,0,.591),.906,.84,.165,'crimson',.377,'wine',.006)
    q=g.at(0,.395,.465,rx=-.093)
    for s in (-1,1):
        q.b((s*.44,0,.622),(.082,.097,1.244),'walnut',.02)
        q.lathe((s*.44,0,1.18),[(.053,0),(.059,.04),(.047,.073),(.033,.096),(.041,.145),(.011,.2)],'brass',17)
        q.bez([(s*.441,0,1.23),(s*.22,0,1.252),(s*.17,0,1.43),(0,0,1.389)],.057,'walnut',12)
        for i in range(15):q.ball((s*.399,-.064,.345+i*.059),.008,'brass',7,5)
    q.b((0,.026,.783),(.862,.097,.984),'oak',.016)
    pillow(q,(0,-.035,.795),.858,.146,1.007,'crimson',.384,'wine',.006)
    q.ball((0,-.024,1.168),(.393,.087,.195),'crimson',32,15)
    for k in range(4):
        for j in range(3):q.ball(((j-1)*.201+(k%2-.5)*.089,-.108,.54+k*.187),(.015,.011,.015),'wine',8,6)
    for s in (-1,1):curl(q,.103*s,-.073,1.337,.072,0,s,'brass',False)
    flower(q.at(0,-.075,1.374),.089,'walnut')
def table(g,w,d,h,carved=True,brass=True,m='walnut'):
    for z,dif,ht,mat in [(h-.03,.0,.06,m),(h-.069,.042,.023,'oak'),(h-.088,.09,.035,m)]:
        g.b((0,0,z),(w-dif,d-dif,ht),mat,.009)
    for s in (-1,1):
        for u in (-1,1):
            q=g.at(s*(w/2-.132),u*(d/2-.132))
            turn(q,(0,0,0),h-.182,.065,m,16,1)
            q.b((0,0,h-.156),(.134,.134,.163),'oak',.006)
            if brass:
                for z in (.042,h-.253,h-.084):q.cyl((0,0,z),.046,.014,'brass')
            if carved:
                a=q.at(0,u*.069,h-.166,rz=pi if u>0 else 0)
                flower(a,.054,m)
        for wi,di,rz in ((w,d,0),(d,w,pi/2)):
            a=g.at(rz=rz+(pi if s==1 else 0)).at(0,-di/2+.134,h-.151)
            a.b((0,0,0),(wi-.336,.078,.123),'oak2',.01)
            a.b((0,-.036,-.056),(wi-.349,.028,.027),m,.006)
            if brass:a.b((0,-.039,.03),(wi-.351,.015,.004),'brass')
            if carved and wi>.6:
                n=max(2,round((wi-.38)/.206))
                for j in range(n):
                    b=a.at((j-(n-1)*.5)*(wi-.406)/n,-.046,.0)
                    curl(b,0,0,0,.047,.0,(-1)**j,m,True)
def executive(g):
    w=4.2;d=1.28;h=1.00
    g.b((0,0,.554),(4.05,1.13,.744),'oak2',.009)
    # Recess for the director's knees. The visitor side remains a carved walnut panel.
    for s in (-1,1):
        q=g.at(s*1.483,0)
        for z,a,b,c,mat in [(.073,1.148,1.211,.146,'oak'),(.153,1.12,1.182,.04,'walnut'),
                            (.487,1.068,1.166,.667,'oak'),(.825,1.104,1.18,.051,'oak2')]:
            q.b((0,0,z),(a,b,c),mat,.012)
        panel(q,0,-.592,.472,.812,.538,brass=True)
        crest(q.at(0,-.634,.607),.91,.20)
        panel(q.at(rz=pi),0,-.592,.456,.821,.57)
        for z in (.28,.476,.663):
            q.b((0,.624,z),(.816,.064,.165),'oak2',.008)
            q.ball((0,.693,z),(.037,.033,.031),'gold')
        for u in (-1,1):
            a=q.at(u*.461,-.607,0)
            turn(a,(0,0,.161),.686,.067,'walnut',14)
            a.cyl((0,0,.712),.069,.02,'brass')
    for z,a,b,c,mat in [(.826,4.107,1.23,.097,'oak2'),(.892,4.153,1.242,.041,'dark'),(.941,4.202,1.28,.065,'walnut'),
                       (.98,4.26,1.32,.04,'oak2')]:
        g.b((0,0,z),(a,b,c),mat,.011)
    for s in (-1,1):
        panel(g,s*.419,-.575,.511,.783,.563,'walnut','oak',brass=True)
        g.b((0,.569*s,.999),(4.076,.011,.006),'brass')
        g.b((2.038*s,0,.999),(.011,1.15,.006),'brass')
    g.b((0,0,1.003),(2.42,.936,.008),'dark',.005)
    for i in range(5):
        x=(i-2)*.738
        g.b((x,-.63,.824),(.702,.035,.078),'oak',.01)
        g.ball((x,-.664,.828),.016,'brass')

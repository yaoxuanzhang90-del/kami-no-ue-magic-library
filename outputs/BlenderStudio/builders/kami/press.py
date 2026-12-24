"""Typeset the original print and textile maps used on the 3-D meshes. Run with the local Pillow runtime."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import math,random
from math import cos,sin,tau,pi
import numpy as np
D=Path(__file__).resolve().parents[2]/'assets/textures/Yugyouji'
D.mkdir(exist_ok=True,parents=True)
rng=random.Random(829)
def font(k,s):
    return ImageFont.truetype('C:/Windows/Fonts/'+['GARA.TTF','GARAIT.TTF','NotoSerifSC-VF.ttf'][k],s)
def tracked(p,s,ff,fill,gap):
    widths=[ff.getlength(c) for c in s]
    a=p[0]-(sum(widths)+(len(widths)-1)*gap)/2
    for c,w in zip(s,widths):
        draw.text((a,p[1]),c,font=ff,anchor='lm',fill=fill)
        a+=w+gap
def medallion(x,y,r,n,tone,outline):
    points=[]
    for i in range(n*52+1):
        a=i*tau/(52*n)
        rr=r*(.74+.16*cos(a*n)+.075*cos(a*n*2))
        points.append((x+rr*cos(a),y+rr*sin(a)))
    draw.polygon(points,fill=tone,outline=outline,width=max(1,int(r*.042)))
    for k in range(n):
        a=k*tau/n
        leaf(x,y,r*.69,a,outline,.28)
    draw.ellipse((x-r*.21,y-r*.21,x+r*.21,y+r*.21),fill=tone,outline=outline,width=max(1,int(.046*r)))
def leaf(x,y,l,a,tone,s=.48):
    pts=[]
    for j in (1,-1):
        for i in (range(21) if j==1 else reversed(range(21))):
            t=i*.05
            b=sin(t*pi)*l*s*(1-t*.42)*.5*j
            pts.append((x+t*l*cos(a)-b*sin(a),y+t*l*sin(a)+b*cos(a)))
    draw.polygon(pts,fill=tone)
def curl(x,y,r,a,sgn,c,w):
    pts=[]
    for j in range(100):
        t=j/99
        b=a+sgn*t*2.63*pi
        q=r*(1-.9*t)
        pts.append((x+q*cos(b),y+q*sin(b)))
    draw.line(pts,c,w,joint='curve')
    for i in (5,14,23,33,44):
        u,v=pts[i];m,n=pts[i+1]
        ang=math.atan2(n-v,m-u)
        leaf(u,v,r*.55,ang-.89*sgn,c)
    u,v=pts[-1];draw.ellipse((u-w,v-w,u+w,v+w),fill=c)
for k in range(7):
    img=Image.new('L',(640,900),0)
    draw=ImageDraw.Draw(img)
    for off,r,w in [(29,23,3),(40,27,7),(54,34,2),(67,29,2)]:
        draw.rounded_rectangle((off,off,639-off,899-off),radius=r,outline=232,width=w)
    for x in (79,561):
        for y in (85,815):
            medallion(x,y,32,6,0,230)
            for s in (-1,1):
                curl(x+(55 if x<320 else -55),y+(28 if y<450 else -28),30,pi/2*s,s,200,3)
    for y in (228,609):
        draw.line((129,y,511,y),213,2)
        medallion(320,y,22,8,0,255)
    medallion(320,344,81,7+k,0,245)
    ff=font(2,78);ff.set_variation_by_axes([500])
    tracked((320,504),'一二三四五六七'[k]+'章',ff,250,17)
    tracked((320,689),'CHAPTER',font(0,31),245,9)
    tracked((320,759),'0'+str(1+k),font(0,49),240,11)
    img.save(D/f'foil{k}.png')
# Page press, black letters plus independent moving gold-ink mask.
for k in range(4):
    img=Image.new('L',(896,1280),0);draw=ImageDraw.Draw(img)
    for pad,width in [(44,2),(53,1)]:draw.rectangle((pad,pad,895-pad,1279-pad),outline=157,width=width)
    tracked((448,98),['DE  MIRABILIBUS','YŪGYŌJI   ·   ARCHIVUM','ARS   MEMORIAE','IN   UMBRA   ROSAE'][k],font(0,25),218,7)
    draw.line((156,136,740,136),156,2)
    if k%2==0:
        medallion(448,308,134,12,0,192)
        for rad in (111,143,154):draw.ellipse((448-rad,308-rad,448+rad,308+rad),outline=211,width=2)
        for i in range(12):
            a=i*tau/12;x=448+143*cos(a);y=308+143*sin(a)
            draw.line((x,y,448+143*cos(a+pi*5/6),308+143*sin(a+pi*5/6)),148,2)
        for sign in (-1,1):curl(448+sign*225,312,89,0 if sign<0 else pi,sign,186,4)
        start=501
    else:
        tracked((448,210),'LIBER   '+('II' if k==1 else 'IV'),font(0,54),202,7);start=296
    for j in range(start,1149,32):
        line=''
        while len(line)<57:
            line+=' '+rng.choice('silva lux umbra anima memoria lucerna viridis vox quieta charta literae luna speculum in terra somnia inter verba caelum arcana aether aurea iter nocte maris fabula rosa ventus stella solis silentium cor verum musa de una super mare et antiquum'.split())
        line=line.strip()
        ff=font((k+int(j%5==0))%2,25)
        while ff.getlength(line)>685:line=line[:-1]
        draw.text((100,j),line,fill=rng.randint(170,229),font=ff,anchor='lm')
    tracked((448,1197),'·  '+['XIII','XIV','XXI','XXII'][k]+'  ·',font(1,25),203,5)
    img.save(D/f'press{k}.png')
# Livre spine stamping. One atlas, multiple bindery dies.
img=Image.new('L',(1024,1024),0);draw=ImageDraw.Draw(img)
for k in range(8):
    x=k*128+64
    for off in (6,11):draw.rounded_rectangle((k*128+off,off,k*128+127-off,1023-off),radius=10,outline=212,width=2)
    for j in (35,198,221,372,388,539,553,716,735,891,905,987):
        draw.line((x-48,j,x+48,j),219,2)
    for i,y in enumerate((114,461,633,815,948)):
        if i==4:
            draw.text((x,y),'XVII',font=font(0,26),fill=250,anchor='mm')
        else:
            medallion(x,y,38,(4+k+i)%8+4,0,219)
            for s in (-1,1):
                leaf(x,y+s*35,27,pi/2*s,224)
    for j,t in enumerate([['LIBER','LIBRI','OPERA','FLORA','NOX','NATURA','POESIE','ATLAS'][k],['I','VIII','X','III','V','II','IV','IX'][k]]):
        draw.text((x,279+j*38),t,font=font(0,21),anchor='mm',fill=255)
img.save(D/'dies.png')
# Woven carpet, symmetric border with palmettes. Keep the patina in the yarn, not in the lighting.
img=Image.new('RGB',(1920,1600),'#d1b991');draw=ImageDraw.Draw(img)
ochre='#89653f';wine='#6e3827';sage='#535442';ivory='#ecd7a5'
for j in range(9):
    for i in range(12):
        x=138+i*150+(j%2)*75;y=183+j*154
        for k in range(4):
            a=pi*.5*k
            curl(x+cos(a)*44,y+sin(a)*44,24,a+pi,k%2*2-1,ochre if (i+j)%2 else '#a37f56',2)
        medallion(x,y,40,8,ivory,wine if (i+j)%2 else sage)
for margin,t,w in [(0,sage,18),(20,ochre,11),(32,wine,4),(40,'#80613d',95),(50,ivory,2),(124,ivory,2),(130,wine,8),(141,sage,7),(155,ochre,4)]:
    draw.rectangle((margin,margin,1919-margin,1599-margin),outline=t,width=w)
for y in (87,1512):
    for i in range(25):
        x=88+i*72
        medallion(x,y,31,7,wine if i%2 else sage,ivory)
for x in (87,1832):
    for i in range(1,20):medallion(x,87+71*i,31,7,wine if i%2 else sage,ivory)
for a in range(0,360,15):
    t=math.radians(a)
    leaf(960,800,393,t,sage,.28)
    leaf(960,800,362,t,wine,.25)
    leaf(960,800,346,t,ivory,.22)
    medallion(960+327*cos(t),800+327*sin(t),31,6,ivory,wine)
for i,(r,c,co) in enumerate([(294,wine,ochre),(248,ivory,sage),(195,ochre,wine),(123,ivory,sage),(88,wine,ivory)]):
    medallion(960,800,r,12,c,co)
img.save(D/'savonnerie.png')
print('Print and weave plates complete',D)

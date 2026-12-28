"""Uzbek ornament textures for card/props: see docs/floor-view.md"""
import numpy as np,math,random
from PIL import Image,ImageDraw,ImageFilter
import os
O=os.environ.get('PROPS_DIR','/tmp/props/')
os.makedirs(O,exist_ok=True)

def P(cx,cy,r,a):return (cx+r*math.cos(a),cy+r*math.sin(a))
def petal(d,cx,cy,r0,r1,a,wd,c):
    L=[]
    for t in np.linspace(0,1,24):
        r=r0+(r1-r0)*t;w=wd*math.sin(math.pi*t**.8);L.append((r,w))
    pts=[(cx+r*math.cos(a)-w*math.sin(a),cy+r*math.sin(a)+w*math.cos(a)) for r,w in L]+[(cx+r*math.cos(a)+w*math.sin(a),cy+r*math.sin(a)-w*math.cos(a)) for r,w in L[::-1]]
    d.polygon(pts,fill=c)
def disc(d,cx,cy,r,c):d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=c)
RED=(150,28,34);DR=(104,18,28);CR=(236,222,196);NV=(28,38,70);OL=(98,104,52);GD=(206,150,62);PK=(206,96,88)
def rosette(d,cx,cy,r,n=16,rot=0):
    disc(d,cx,cy,r,NV);disc(d,cx,cy,r*.96,RED)
    for k in range(n):petal(d,cx,cy,r*.56,r*.93,rot+2*math.pi*k/n,r*.075,CR)
    for k in range(n):petal(d,cx,cy,r*.6,r*.86,rot+2*math.pi*k/n,r*.035,PK)
    disc(d,cx,cy,r*.56,NV);disc(d,cx,cy,r*.53,GD)
    for k in range(12):petal(d,cx,cy,r*.1,r*.52,rot+2*math.pi*k/12,r*.06,RED)
    disc(d,cx,cy,r*.2,CR);disc(d,cx,cy,r*.14,NV);disc(d,cx,cy,r*.06,GD)
def stitch(im,s=5,amp=16):
    a=np.asarray(im).astype(float);h,w=a.shape[:2];y,x=np.mgrid[0:h,0:w];rng=np.random.default_rng(1)
    n=np.asarray(Image.fromarray((rng.random((h//3,w//3))*255).astype(np.uint8)).resize((w,h),Image.BICUBIC)).astype(float)/255-.5
    a+=(np.sin((x+y*.5)*2*math.pi/s)*.5+n)[...,None]*amp;return Image.fromarray(a.clip(0,255).astype(np.uint8))
def suzani_round(n=2600):
    im=Image.new('RGB',(n,n),CR);d=ImageDraw.Draw(im);c=n/2
    disc(d,c,c,n*.495,DR);disc(d,c,c,n*.475,CR);disc(d,c,c,n*.468,RED);disc(d,c,c,n*.385,CR)
    for k in range(40):
        a=2*math.pi*k/40;x,y=P(c,c,n*.427,a);petal(d,x,y,-n*.03,n*.03,a+math.pi/2,n*.011,CR if k%2 else GD);disc(d,*P(c,c,n*.427,a),n*.005,NV)
    for k in range(8):
        a=2*math.pi*k/8;x,y=P(c,c,n*.275,a);
        for s in(-1,1):
            for j in range(9):
                q=a+s*(.08+j*.036);X,Y=P(c,c,n*(.365-.0012*j*j*0),q+math.pi/8*0);
        rosette(d,x,y,n*.083,12,a)
        b=a+math.pi/8;pts=[P(c,c,n*r,b+.07*math.sin(r*40)) for r in np.linspace(.15,.375,50)];d.line(pts,fill=OL,width=int(n*.006))
        for j,r in enumerate((.19,.225,.32,.35)):
            for s in(-1,1):x,y=P(c,c,n*r,b);petal(d,x,y,0,n*.045,b+s*.9,n*.011,OL if j%2 else NV)
        x,y=P(c,c,n*.2725,b);rosette(d,x,y,n*.03,8)
    rosette(d,c,c,n*.145,20);stitch(im).save(O+'suzani.png')
def ikat(name,cols,w=1600,h=2400,seed=3):
    im=Image.new('RGB',(w,h),cols[0]);d=ImageDraw.Draw(im);u=w/2
    for i in range(2):
        for j in range(-1,int(h/(u*1.15))+2):
            cx=u*(i+.5);cy=u*1.15*(j+(.5 if i else 0))
            for k,(s,c) in enumerate(((.62,cols[1]),(.52,cols[2]),(.40,cols[3]),(.25,cols[4]),(.12,cols[1]))):
                pts=[]
                for t in np.linspace(0,2*math.pi,161):
                    r=u*s*(1+.10*math.cos(8*t))*(.72+.28*abs(math.sin(t)));pts.append((cx+r*math.cos(t)*.72,cy+r*math.sin(t)))
                d.polygon(pts,fill=c)
            for s in(-1,1):petal(d,cx+s*u*.5,cy+u*.57,-u*.2,u*.2,math.pi/2,u*.05,cols[4])
    a=np.asarray(im);rng=np.random.default_rng(seed);out=np.empty_like(a);x=0
    while x<w:  # warp threads shift by bundles: the feathered edge of a real ikat
        b=int(rng.integers(3,9));s=int(rng.normal(0,15));out[:,x:x+b]=np.roll(a[:,x:x+b],s,0);x+=b
    im=Image.fromarray(out).filter(ImageFilter.GaussianBlur(1.6));stitch(im,4,9).save(O+name)
def bukhara(w=1700,h=2700):
    F=(122,22,28);im=Image.new('RGB',(w,h),F);d=ImageDraw.Draw(im);b=250;K=(24,20,30);C=(226,206,176);OR=(176,72,44)
    nx=3;ny=6;gx=(w-2*b)/nx;gy=(h-2*b)/ny
    def octo(cx,cy,rx,ry,c,q=.42):d.polygon([(cx-rx,cy-ry*q),(cx-rx*q,cy-ry),(cx+rx*q,cy-ry),(cx+rx,cy-ry*q),(cx+rx,cy+ry*q),(cx+rx*q,cy+ry),(cx-rx*q,cy+ry),(cx-rx,cy+ry*q)],fill=c)
    for i in range(nx):
        for j in range(ny):
            cx=b+gx*(i+.5);cy=b+gy*(j+.5);rx=gx*.43;ry=gy*.40
            octo(cx,cy,rx,ry,K);octo(cx,cy,rx*.95,ry*.94,C);octo(cx,cy,rx*.87,ry*.85,F)
            for sx in(0,1):
                for sy in(0,1):
                    if (sx+sy)%2:continue
                    x0=cx-rx*.8 if sx==0 else cx;y0=cy-ry*.52 if sy==0 else cy;d.rectangle((x0,y0,x0+rx*.8,y0+ry*.52),fill=OR)
            for s in(-1,1):
                for t in(-1,1):octo(cx+s*rx*.42,cy+t*ry*.46,rx*.13,ry*.17,C);octo(cx+s*rx*.42,cy+t*ry*.46,rx*.07,ry*.09,K)
            octo(cx,cy,rx*.32,ry*.34,K);octo(cx,cy,rx*.27,ry*.28,C);octo(cx,cy,rx*.17,ry*.18,OR);octo(cx,cy,rx*.07,ry*.07,K)
    for i in range(nx+1):
        for j in range(ny+1):
            cx=b+gx*i;cy=b+gy*j
            if b<cx<w-b and b<cy<h-b:
                d.polygon([(cx-46,cy),(cx,cy-46),(cx+46,cy),(cx,cy+46)],fill=C);d.polygon([(cx-30,cy),(cx,cy-30),(cx+30,cy),(cx,cy+30)],fill=K);d.polygon([(cx-14,cy),(cx,cy-14),(cx+14,cy),(cx,cy+14)],fill=OR)
    for m,wd,c in((30,10,K),(48,8,C),(b-46,8,C),(b-30,12,K)):d.rectangle((m,m,w-m,h-m),outline=c,width=wd)
    s=94
    def dia(x,y,k):
        d.polygon([(x-40,y),(x,y-52),(x+40,y),(x,y+52)],fill=C if k%2 else OR);d.polygon([(x-22,y),(x,y-30),(x+22,y),(x,y+30)],fill=K);disc(d,x,y,8,C)
    n=int((w-200)/s);[dia(100+(w-200)*i/n+(0),y,i) for i in range(n+1) for y in(130,h-130)]
    n=int((h-260)/s);[dia(x,130+(h-260)*i/n,i) for i in range(1,n) for x in(130,w-130)]
    stitch(im,5,20).save(O+'bukhara.png')
def pakhta(w=2048,h=1024):
    B=(16,42,120);im=Image.new('RGB',(w,h),B);d=ImageDraw.Draw(im);W=(246,246,240);G=(200,156,70)
    n=6
    for i in range(n):
        cx=w*(i+.5)/n;cy=h*.52
        disc(d,cx,cy,150,G);disc(d,cx,cy,143,W);disc(d,cx,cy,128,B)
        for k,(dx,dy,r) in enumerate(((0,-52,44),(-46,-6,42),(46,-6,42),(0,20,44))):disc(d,cx+dx,cy+dy,r,W)
        for a in(-.9,-.3,.3,.9):petal(d,cx,cy+36,0,84,math.pi/2+a,13,G)
    d.rectangle((0,0,w,70),fill=G);d.rectangle((0,10,w,54),fill=W);d.rectangle((0,h-60,w,h),fill=G);im.save(O+'pakhta.png')
def lagan(n=1200):
    im=Image.new('RGB',(n,n),(238,236,226));d=ImageDraw.Draw(im);c=n/2;B=(20,70,140);T=(30,140,150);K=(30,36,60)
    disc(d,c,c,n*.495,B);disc(d,c,c,n*.475,(238,236,226));disc(d,c,c,n*.36,B);disc(d,c,c,n*.35,(238,236,226))
    for k in range(32):x,y=P(c,c,n*.418,2*math.pi*k/32);petal(d,x,y,-n*.045,n*.045,2*math.pi*k/32,n*.016,T if k%2 else B)
    for k in range(16):petal(d,c,c,n*.12,n*.34,2*math.pi*k/16,n*.032,B);petal(d,c,c,n*.17,n*.31,2*math.pi*k/16,n*.016,T)
    disc(d,c,c,n*.12,K);disc(d,c,c,n*.108,(238,236,226));[petal(d,c,c,n*.01,n*.1,2*math.pi*k/8,n*.018,B) for k in range(8)];im.save(O+'lagan.png')
suzani_round();ikat('ikat_blue.png',[(238,232,216),(26,52,116),(206,60,70),(240,196,84),(24,120,130)]);ikat('ikat_red.png',[(236,226,204),(140,24,52),(28,32,70),(224,150,60),(238,230,214)],seed=8);bukhara();pakhta();lagan()
L=['suzani','ikat_blue','ikat_red','bukhara','pakhta','lagan'];o=Image.new('RGB',(6*400,600))
for i,x in enumerate(L):
    m=Image.open(O+x+'.png');m.thumbnail((390,600));o.paste(m,(i*400,0))
o.save(O+'t.png')

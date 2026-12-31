from PIL import Image, ImageDraw
import math
W,H=60,40   # 12 px wider than the first version, so no swing is cut off
P=dict(k='140f11',d='34353b',m='565b60',M='828681',H='b9b6a3',r='47191c',R='702a27',q='94402d',l='2e1f1b',L='4d342a',w='72503a',W='94704c',
 s='7c5445',S='ad7c63',T='cfa284',b='8f856d',B='c4b99c',g='a27c36',e='f2c85a')
P={k:tuple(int(v[i:i+2],16) for i in (0,2,4))+(255,) for k,v in P.items()}

for k,v in {'1':'1e1c2a','2':'2d2b3c','3':'3b404f','4':'4f565e','5':'636d6d','6':'7b847b','7':'959986','8':'b4b095','9':'d6caa2','a':'65463f','c':'45596a'}.items():
    P[k]=tuple(int(v[i:i+2],16) for i in (0,2,4))+(255,)
ORIGIN=[0,0]
def vary(c,x,y):
    n=((x-ORIGIN[0])*37+(y-ORIGIN[1])*91+(x-ORIGIN[0])*(y-ORIGIN[1])*13)%5
    d=[(0,0,0),(7,4,-2),(-6,-4,3),(3,6,2),(-3,-6,-4)][n]
    return tuple(max(0,min(255,c[i]+d[i])) for i in range(3))+(255,)
def art(a,x,y): return {(x+i,y+j):ch for j,row in enumerate(a.split()) for i,ch in enumerate(row) if ch!='.'}
def poly(pts,ch):
    m=Image.new('1',(W,H)); ImageDraw.Draw(m).polygon(pts,fill=1,outline=1)
    return {(x,y):ch for x in range(W) for y in range(H) if m.getpixel((x,y))}
def line(a,b,ch,w=1):
    m=Image.new('1',(W,H)); ImageDraw.Draw(m).line([a,b],fill=1,width=w)
    return {(x,y):ch for x in range(W) for y in range(H) if m.getpixel((x,y))}
def hx_(s): return [tuple(int(v[i:i+2],16) for i in (0,2,4))+(255,) for v in s.split()]
RAMPS={'iron':hx_('1e1c2a 2d2b3c 3b404f 4f565e 636d6d 7b847b 959986 b4b095 d6caa2'),
 'red':hx_('26121c 3a1520 52191f 6c2320 873424 a14a2a bd6a3c'),
 'hide':hx_('1c1216 2b1a1c 3c2620 503626 68482e 82603a a07e4c'),
 'gold':hx_('4a2c22 6e4a28 a27c36 c6a04e e6cc7c'),
 'moss':hx_('12181a 1a241e 28321f 3b4630 556040 71784c 918f5c'),
 'blue':hx_('121220 1a1d2e 252c40 333f55 45596a 5c7478 7c928c'),
 'skin':hx_('3a2430 5a3a3a 7c5445 9a6c56 b8896a d4a886'),
 'bone':hx_('3c3440 5e5250 857a66 a89c80 c4b99c ded4b0'),
 'fur':hx_('17131a 251f24 37302f 4b423c 615649 7b6f5c 988c72'),
 'teal':hx_('0e2426 154042 1d5c56 2f8470 58b492 9ee0c0'),
 'flesh':hx_('1f1826 302636 473848 5c4a58 786068 96807c a89490')}
BASE={'d':('iron',2),'m':('iron',3),'M':('iron',5),'H':('iron',7),'B':('iron',8),'r':('red',2),'R':('red',3),'q':('red',5),
 'l':('hide',1),'L':('hide',3),'w':('hide',4),'W':('hide',5),'g':('gold',2),'v':('moss',2),'V':('moss',3),'G':('moss',5),'n':('blue',2),'N':('blue',3),'U':('blue',5),
 'o':('bone',2),'O':('bone',4),'Q':('bone',5),'x':('skin',2),'X':('skin',3),'Y':('skin',5),'i':('teal',2),'I':('teal',3),'j':('teal',5),
 'p':('fur',1),'P':('fur',3),'h':('fur',5),'f':('flesh',2),'F':('flesh',3),'y':('flesh',5),'z':('blue',0)}
def shade(pts,keep):
    if not pts: return {}
    xs=[p[0] for p in pts]; ys=[p[1] for p in pts]
    w=max(1,max(xs)-min(xs)); h=max(1,max(ys)-min(ys)); out={}
    for (x,y),ch in pts.items():
        if ch not in BASE or ch in keep: continue
        name,i=BASE[ch]
        t=(x-min(xs))/w-(y-min(ys))/h          # light from the upper right
        i+=1 if t>0.3 else -1 if t<-0.35 else 0
        u,v=x-ORIGIN[0],y-ORIGIN[1]
        n=(u*37+v*91+u*v*13)%6
        if name=='flesh': n=(u*u*7+v*13+u*v*v*3+v*v*5)%7          # mottled hide, no stripes
        i+=1 if n==0 else -1 if n==1 else 0
        if name=='red' and (u+2*v)%5==0: i-=1   # cloth folds
        if name=='iron': i+=(u+y)%3-1          # broken-up steel: blade and breastplate
        r=RAMPS[name]
        if len(pts)>130:      # big surfaces: irregular 2px patches, never a repeating stripe
            i=BASE[ch][1]+(1 if t>0.3 else -1 if t<-0.35 else 0)
            z=(((u+(v//2)%2)//2)*374761393+(v//2)*668265263)&0xffffffff
            z=((z^(z>>13))*1274126177)&0xffffffff; z^=z>>16
            i+=1 if z%7==0 else -1 if z%7==1 else 0
            c=r[max(0,min(len(r)-1,i))]; d=[(5,2,-4),(-5,-1,6),(0,3,0),(0,0,0)][(z>>5)%4]
            out[(x,y)]=tuple(max(0,min(255,c[k]+d[k]+((u*5+v*3)%3-1)*2)) for k in range(3))+(255,)
            continue
        c=r[max(0,min(len(r)-1,i))]
        if name in ('iron','moss','blue','bone','flesh','skin'):
            tint=[(12,3,-10),(-10,-2,14),(0,6,0),(6,-4,6)][(u*3+v*5)%4]
            c=tuple(max(0,min(255,c[k]+tint[k])) for k in range(3))+(255,)
        out[(x,y)]=c
    return out
def put(im,pts,keep=''):
    col=shade(pts,keep)
    ins=lambda q:0<=q[0]<W and 0<=q[1]<H
    for a,b in pts:
        for q in ((a+1,b),(a-1,b),(a,b+1),(a,b-1)):
            if q not in pts and ins(q): im.putpixel(q,P['k'])
    for q,ch in pts.items():
        if ins(q): im.putpixel(q,col[q] if q in col else P[ch] if ch in 'ke' else vary(P[ch],*q))

HELM='''......5788....
....3c567898..
..34c56576879.
.2c345657687968
.23g43g65g78g8
56576879879899
231ckkkkkkkkek
32c3akkkkkkkkk
2a324k5k6k4k3.
.12a32c3434c1.
..1.21.1c1.2..'''
HEAD='''.sSSSSSk..
.sSSSSSSS.
.ssSSSSSSs
..sSSllLl.
...llLLl..
....ll....'''
SHIELD='''..lllll..
.lWWWWwl.
lwRRMqqwl
lwRRHqqwl
lwMHHHMwl
lwRRHRRwl
lrRRMRRwl
.wrRRRRw.
.lwrrrwl.
..llwll..'''

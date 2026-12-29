"""Grim pixel style: flat shapes in, varied hue-shifted pixels out. Light from upper right."""
from PIL import Image, ImageDraw
def hx(s): return [tuple(int(v[i:i+2],16) for i in (0,2,4)) for v in s.split()]
R={ 'iron':hx('1e1c2a 2d2b3c 3b404f 4f565e 636d6d 7b847b 959986 b4b095 d6caa2'),
 'red':hx('26121c 3a1520 52191f 6c2320 873424 a14a2a bd6a3c'),
 'hide':hx('1c1216 2b1a1c 3c2620 503626 68482e 82603a a07e4c'),
 'gold':hx('4a2c22 6e4a28 a27c36 c6a04e e6cc7c'),
 'skin':hx('3a2430 5a3a3a 7c5445 9a6c56 b8896a d4a886'),
 'bone':hx('3c3440 5e5250 857a66 a89c80 c4b99c ded4b0'),
 'moss':hx('12181a 1a241e 28321f 3b4630 556040 71784c 918f5c'),
 'blue':hx('121220 1a1d2e 252c40 333f55 45596a 5c7478 7c928c'),
 'stone':hx('17151e 24212c 33303a 444048 565258 6c6866 858076'),
 'flesh':hx('1f1826 302636 473848 5c4a58 786068 96807c'),
 'teal':hx('0e2426 154042 1d5c56 2f8470 58b492 9ee0c0'),
 'slime':hx('10261c 1c4026 2e5e2c 4c8034 7aa640 b4cc62')}
INK=(20,15,17,255); RIM=(78,72,82,140)
TINT=[(7,2,-6),(-6,-1,8),(0,4,0),(3,-2,3)]

def shade(mask,ramp,i,grain=1.0,origin=(0,0),light=True):
    """mask: set of (x,y). Returns {(x,y):rgba} using ramp[i] as the mid tone."""
    if not mask: return {}
    r=R[ramp]; xs=[p[0] for p in mask]; ys=[p[1] for p in mask]
    x0,y0=min(xs),min(ys); w=max(1,max(xs)-x0); h=max(1,max(ys)-y0); out={}
    for x,y in mask:
        k=i; u,v=x-origin[0],y-origin[1]
        if light:
            t=(x-x0)/w-(y-y0)/h
            k+=1 if t>0.3 else -1 if t<-0.35 else 0
            if (x,y+1) not in mask or (x-1,y) not in mask: k-=1
            elif (x,y-1) not in mask or (x+1,y) not in mask: k+=1
        n=(u*37+v*91+u*v*13)%6
        if grain and (u*7+v*3)%max(1,round(1/grain))==0: k+=1 if n==0 else -1 if n==1 else 0
        c=r[max(0,min(len(r)-1,k))]; t_=TINT[(u*3+v*5)%4]
        out[(x,y)]=tuple(max(0,min(255,c[j]+int(t_[j]*grain))) for j in range(3))+(255,)
    return out

def mask_of(size,shapes):
    m=Image.new('1',size); d=ImageDraw.Draw(m)
    for s in shapes:
        k,a=s[0],s[1]
        if k=='p': d.polygon(a,fill=1,outline=1)
        elif k=='r': d.rectangle(a,fill=1)
        elif k=='e': d.ellipse(a,fill=1)
        elif k=='l': d.line(a,fill=1,width=s[2],joint='curve')
    px=m.load()
    return {(x,y) for x in range(size[0]) for y in range(size[1]) if px[x,y]}

def part(im,ramp,i,shapes,outline=True,**kw):
    """Draw one body part: outline first, then varied shading."""
    m=mask_of(im.size,shapes); W,H=im.size
    if outline:
        for x,y in m:
            for q in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
                if q not in m and 0<=q[0]<W and 0<=q[1]<H: im.putpixel(q,INK)
    for q,c in shade(m,ramp,i,**kw).items(): im.putpixel(q,c)

def dots(im,color,*pts):
    for q in pts:
        if 0<=q[0]<im.width and 0<=q[1]<im.height: im.putpixel(q,color)

def restyle(im,table):
    """Re-shade a flat-coloured layer. table: {(r,g,b): (ramp,index)}; other colours are kept."""
    out=im.copy(); groups={}
    for y in range(im.height):
        for x in range(im.width):
            p=im.getpixel((x,y))
            if p[3] and p[:3] in table: groups.setdefault(table[p[:3]][0],{})[(x,y)]=table[p[:3]][1]
    for ramp,px in groups.items():
        base=shade(set(px),ramp,0)          # light + grain, for the whole material
        for q,i in px.items():
            c=shade(set(px),ramp,i)[q] if len(px)<40 else None
            if c is None:
                xs=[p[0] for p in px]; ys=[p[1] for p in px]; x,y=q
                t=(x-min(xs))/max(1,max(xs)-min(xs))-(y-min(ys))/max(1,max(ys)-min(ys))
                n=(x*37+y*91+x*y*13)%6
                k=i+(1 if t>0.3 else -1 if t<-0.35 else 0)+(1 if n==0 else -1 if n==1 else 0)
                r=R[ramp]; c=r[max(0,min(len(r)-1,k))]; tn=TINT[(x*3+y*5)%4]
                c=tuple(max(0,min(255,c[j]+tn[j])) for j in range(3))+(255,)
            out.putpixel(q,c)
    return out

def rim(im):
    out=im.copy(); a=im.load()
    for y in range(im.height):
        for x in range(im.width):
            if not a[x,y][3] and any(0<=p<im.width and 0<=q<im.height and a[p,q][3] for p,q in ((x+1,y),(x-1,y),(x,y+1),(x,y-1))):
                out.putpixel((x,y),RIM)
    return out

def up(im,s,bg=(24,21,23,255)):
    b=Image.new('RGBA',im.size,bg); b.alpha_composite(im)
    return b.resize((im.width*s,im.height*s),0).convert('RGB')

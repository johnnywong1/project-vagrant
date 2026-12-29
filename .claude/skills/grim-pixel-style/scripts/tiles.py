from grim import *
import os, random
OUT=os.environ.get('GRIM_OUT',os.path.join(os.path.dirname(os.path.abspath(__file__)),'out',''))
os.makedirs(OUT,exist_ok=True)
T=16
def fill(im,ramp,i,pts,**kw):
    for q,c in shade(set(pts),ramp,i,**kw).items(): im.putpixel(q,c)
def rect(x0,y0,x1,y1): return [(x%T,y%T) for x in range(x0,x1) for y in range(y0,y1)]
def bricks(ramp,i,seed,rows,moss=False):
    r=random.Random(seed); im=Image.new('RGBA',(T,T),R[ramp][0]+(255,)); h=T//rows
    for n in range(rows):
        x=(n%2)*4+r.randrange(3); start=x
        while x<start+T:
            w=r.randrange(5,9); w=min(w,start+T-x)
            if w>2:
                xs=rect(x,n*h,x+w-1,n*h+h-1)
                if len(xs)>8: xs=xs[1:]
                col=shade(set(rect(1,n*h,w,n*h+h-1)),ramp,i+r.choice([-1,0,0,1]))
                for (a,b),c in col.items(): im.putpixel(((a+x-1)%T,b),c)
            x+=w
    if moss:
        for _ in range(14):
            x,y=r.randrange(T),r.choice([0,0,1,h,h*2])%T; dots(im,R['moss'][r.randrange(3,6)]+(255,),(x,y))
    return im
def dirt(seed):
    r=random.Random(seed); im=Image.new('RGBA',(T,T))
    fill(im,'hide',2,rect(0,0,T,T),light=False)
    for _ in range(6):
        x,y=r.randrange(1,13),r.randrange(1,13); fill(im,r.choice(['stone','hide']),3,[(x,y),(x+1,y),(x+2,y),(x,y+1),(x+1,y+1)])
    return im
def grass():
    r=random.Random(5); im=dirt(3)
    fill(im,'moss',3,rect(0,0,T,4),light=False)
    for x in range(T):
        d=r.randrange(3,7)
        for y in range(d): dots(im,R['moss'][max(1,5-y+r.choice([-1,0,1]))]+(255,),(x,y))
        dots(im,INK,(x,d))
    return im
def planks():
    im=Image.new('RGBA',(T,T),R['hide'][0]+(255,))
    for n in range(4):
        fill(im,'hide',3+(n%2),rect(0,n*4,T,n*4+3),light=False)
        dots(im,INK,((n*5+2)%T,n*4),((n*5+2)%T,n*4+1),((n*5+2)%T,n*4+2)); dots(im,R['iron'][5]+(255,),((n*5+4)%T,n*4+1))
    return im
tiles={'grass':grass(),'dirt':dirt(9),'castle_cobble':bricks('stone',3,2,3,moss=True),'dwarf_block':bricks('hide',3,8,2),
       'lab_brick':bricks('blue',2,4,4),'wood_planks':planks()}
tiles['dwarf_block']=tiles['dwarf_block'].copy()
for q in ((6,3),(7,2),(8,3),(9,4),(10,3),(7,4)): dots(tiles['dwarf_block'],R['gold'][2]+(255,),q)

for n,t in tiles.items(): t.save(OUT+'tile_'+n+'.png')

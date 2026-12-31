"""Hand-inked zone art. Each material is one 64x64 seamless painting (cut it 4x4), so nothing repeats
every 16 px. edges_*.png holds 16 overlays, one per open-side mask: 1 up, 2 right, 4 down, 8 left."""
import os, math, random
from PIL import Image
OUT=os.environ.get('GRIM_OUT',os.path.join(os.path.dirname(os.path.abspath(__file__)),'out',''))
os.makedirs(OUT,exist_ok=True)
def hx(s): return [tuple(int(v[i:i+2],16) for i in (0,2,4)) for v in s.split()]
INK=(11,9,14)
R={'stone':hx('17151e 211f2a 2d2b36 3b3943 4d4a52 65615f 837d70'),
 'ember':hx('190f12 26171a 382223 4d3029 65432f 82603a a58450'),
 'earth':hx('130e13 1d1519 291d1f 382727 493430 5c443a 78604a'),
 'wood': hx('140e10 21171a 32231f 463126 5b4230 74573d 957752'),
 'moss': hx('0f1514 172019 232e1f 344027 4b5631 68703f 8c8a52'),
 'blue': hx('0c0b13 11111b 171924 1f2330 2a303d 38414c 4c5659')}
def wrap(d,S): d%=S; return min(d,S-d)
def cells(S,rows,wlo,whi,seed,jit=1.2):
    """Irregular courses of stones on a torus: list of (cx,cy,halfwidth,halfheight)."""
    r=random.Random(seed); out=[]; h=S/rows
    for n in range(rows):
        x=r.uniform(0,whi); end=x+S; ws=[]
        while sum(ws)<S-1: ws.append(r.uniform(wlo,whi))
        k=S/sum(ws)
        for w in ws:
            w*=k; out.append((x+w/2,n*h+h/2+r.uniform(-jit,jit)*.5,w/2+r.uniform(-.4,.4),h/2+r.uniform(-.5,.4))); x+=w
    return out
def stones(ramp,S,rows,wlo,whi,seed,mid=3,cracks=.35,gap=.62,round_=2.6,worn=.0,contrast=1):
    r=random.Random(seed+99); C=cells(S,rows,wlo,whi,seed); px={}
    tone=[r.choice([-1,0,0,0,1]) for _ in C]; own={}
    for y in range(S):
        for x in range(S):
            best=None
            for i,(cx,cy,a,b) in enumerate(C):
                dx,dy=(x+.5-cx+S/2)%S-S/2,(y+.5-cy+S/2)%S-S/2
                d=(abs(dx/a)**round_+abs(dy/b)**round_)
                if best is None or d<best[0]: best=(d,i,dx,dy,a,b)
            own[x,y]=best
    for (x,y),(d,i,dx,dy,a,b) in own.items():
        ring=min(a-abs(dx),b-abs(dy))
        if d>1.12 or ring<gap: px[x,y]=0; continue
        k=mid+tone[i]*contrast
        top=b+dy<gap+1.6; right=a-dx<gap+1.6; low=b-dy<gap+1.9; left=a+dx<gap+1.6
        if low or left: k-=1
        elif top or right: k+=1
        if top and right: k+=1
        if low and left: k-=1
        px[x,y]=max(1,k)
    im=Image.new('RGB',(S,S))
    for i,(cx,cy,a,b) in enumerate(C):        # a drawn crack or a chipped corner, never noise
        if r.random()<cracks:
            x,y=cx+r.uniform(-a*.3,a*.3),cy-b+1
            for _ in range(int(b*2)-2):
                q=(int(x)%S,int(y)%S)
                if px[q]: px[q]=1
                e=(int(x+1)%S,int(y)%S)
                if px[e] and r.random()<.5: px[e]=min(6,px[e]+1)
                x+=r.choice([-1,0,0,1]); y+=1
        for _ in range(2):                    # 2-3 px brush dabs of a neighbouring shade
            x,y=int(cx+r.uniform(-a*.5,a*.5)),int(cy+r.uniform(-b*.3,b*.3)); s=r.choice([-1,1])
            for t in range(r.randrange(2,4)):
                q=((x+t)%S,y%S)
                if px[q]: px[q]=max(1,min(6,px[q]+s))
    for q,k in px.items(): im.putpixel(q,R[ramp][min(6,k)])
    return im
def earth(S,seed):
    r=random.Random(seed); im=Image.new('RGB',(S,S),R['earth'][2]); p=im.load()
    for _ in range(46):                       # packed clods: soft lens shapes
        cx,cy,w,h=r.randrange(S),r.randrange(S),r.uniform(3,8),r.uniform(1.4,3); k=r.choice([1,1,3,3,2])
        for x in range(int(-w),int(w)+1):
            for y in range(int(-h),int(h)+1):
                if (x/w)**2+(y/h)**2<=1: p[(cx+x)%S,(cy+y)%S]=R['earth'][k]
    for _ in range(9):                        # stones with a lit top and an inked foot
        cx,cy,w=r.randrange(S),r.randrange(S),r.choice([2,3,3,4])
        for x in range(-w,w+1):
            h=round(math.sqrt(max(0,1-(x/(w+.5))**2))*w*.6)
            for y in range(-h,h+1): p[(cx+x)%S,(cy+y)%S]=R['stone'][4 if y==-h and x>-w//2 else 2 if y>0 or x<-w//2 else 3]
            p[(cx+x)%S,(cy+h+1)%S]=INK
    for _ in range(4):                        # roots
        x,y=r.randrange(S),r.randrange(S)
        for t in range(r.randrange(8,16)):
            p[x%S,y%S]=R['wood'][4]; p[(x-1)%S,(y+1)%S]=INK; y+=1; x+=r.choice([-1,0,0,1])
    return im
def wood(S,seed):
    r=random.Random(seed); im=Image.new('RGB',(S,S)); p=im.load()
    for n in range(S//8):
        y0=n*8; cut=r.randrange(S); cut2=(cut+r.randrange(24,40))%S; base=r.choice([3,3,4])
        for x in range(S):
            sag=0
            for y in range(8):
                k=base+(1 if y==0 else 0)-(1 if y>=5 else 0)
                p[x,y0+y]=INK if y==7 else R['wood'][k]
        for _ in range(3):                    # long grain strokes
            x,y,l=r.randrange(S),y0+r.randrange(2,6),r.randrange(6,18)
            for t in range(l): p[(x+t)%S,y]=R['wood'][base-1 if t%9 else base-2]
        for c in (cut,cut2):
            for y in range(7): p[c,y0+y]=INK; p[(c+1)%S,y0+y]=R['wood'][base+1] if y<5 else R['wood'][base]
            for d in (3,-3): p[(c+d)%S,y0+2]=R['stone'][5]; p[(c+d)%S,y0+3]=INK
    return im
def edges(kind,seed):
    """16 overlays x 4 variants. Row = variant, column = mask of open sides."""
    r=random.Random(seed); sheet=Image.new('RGBA',(16*16,16*4)); ramp={'stone':'stone','ember':'ember','wood':'wood','earth':'moss'}[kind]
    for v in range(4):
        for m in range(16):
            t=Image.new('RGBA',(16,16)); p=t.load(); A=lambda c,a=255:c+(a,)
            up,right,down,left=m&1,m&2,m&4,m&8
            if left:
                w=0
                for y in range(16):
                    w=max(0,min(1,w+r.choice([-1,0,0,1])))
                    for x in range(w+1): p[x,y]=A(INK)
                    p[w+1,y]=A(R[ramp if kind!='earth' else 'earth'][1])
            if right:
                w=0
                for y in range(16):
                    w=max(0,min(1,w+r.choice([-1,0,0,1])))
                    for x in range(w+1): p[15-x,y]=A(INK)
                    p[14-w,y]=A(R[ramp if kind!='earth' else 'earth'][5 if y%7 else 4])
            if down:
                w=0
                for x in range(16):
                    w=max(0,min(2,w+r.choice([-1,0,0,1])))
                    for y in range(w+1): p[x,15-y]=A(INK)
                    p[x,14-w]=A(INK,150); p[x,13-w]=A(INK,80)
            if up and kind=='earth':          # grass: clumps of blades over a dark root line
                h=4
                for x in range(16):
                    h=max(2,min(6,h+r.choice([-1,-1,0,1,1])))
                    for y in range(h): p[x,y]=A(R['moss'][5 if y==0 else 4 if y==1 else 3 if y<h-1 else 2])
                    p[x,h]=A(INK); 
                    if h<6: p[x,h+1]=A(INK,120)
                for _ in range(3): x=r.randrange(16); p[x,0]=A(R['moss'][6])
            elif up:
                for x in range(16):
                    p[x,0]=A(R[ramp][6 if (x+v*5)%11 not in (3,4) else 5]); p[x,1]=A(R[ramp][5 if (x*3+v)%7 else 4])
                    p[x,2]=A(INK) if r.random()<.8 else p[x,2]
                if kind=='stone':
                    x=r.randrange(2,9)
                    for i in range(r.randrange(3,7)):
                        for y in range(r.randrange(1,5)): p[(x+i)%16,y]=A(R['moss'][4 if y==0 else 3])
            if up and left: p[0,0]=(0,0,0,0)
            if up and right: p[15,0]=(0,0,0,0)
            sheet.paste(t,(m*16,v*16))
    return sheet
def sprigs(seed):
    """Tufts that stand up out of a grass edge: 6 of 16x8."""
    r=random.Random(seed); im=Image.new('RGBA',(96,8)); p=im.load()
    for i in range(6):
        for _ in range(r.randrange(4,8)):
            x=r.randrange(2,14); h=r.randrange(2,8); lean=r.choice([-1,0,1])
            for y in range(h):
                q=(i*16+max(0,min(15,x+(lean if y>h//2 else 0))),7-y); p[q]=R['moss'][3 if y<h//2 else 5 if y==h-1 else 4]+(255,)
    return im
def backdrop():
    """128x128 wall: mostly dark, with a few areas where the brickwork shows."""
    S=128; st=stones('blue',S,14,9,17,21,mid=3,cracks=.12,gap=.6,round_=5,contrast=1); p=st.load(); r=random.Random(4)
    spots=[(r.randrange(S),r.randrange(S),r.uniform(16,30)) for _ in range(6)]; B=R['blue']
    for y in range(S):
        for x in range(S):
            d=max(1-math.hypot(wrap(x-a,S)/w,wrap(y-b,S)/(w*.6)) for a,b,w in spots)
            k=B.index(p[x,y]) if p[x,y] in B else 0
            if d<.0: k=1 if k else 0         # bricks sink into the dark
            elif d<.32: k=min(k,2)
            else: k=min(k,3)
            p[x,y]=B[k]
    return st
def props():
    """name -> image, all inked and lit from the upper right."""
    def a(rows,key):
        rows=[l for l in rows.strip('\n').split('\n')]; w=max(map(len,rows)); im=Image.new('RGBA',(w+2,len(rows)+2))
        for y,l in enumerate(rows):
            for x,ch in enumerate(l):
                if ch in key: im.putpixel((x+1,y+1),key[ch]+(255,))
        src=im.copy()
        for y in range(im.height):
            for x in range(im.width):
                if not src.getpixel((x,y))[3] and any(0<=q[0]<im.width and 0<=q[1]<im.height and src.getpixel(q)[3] for q in ((x+1,y),(x-1,y),(x,y+1),(x,y-1))): im.putpixel((x,y),INK+(255,))
        return im
    s,w,b=R['stone'],R['wood'],hx('3c3440 5e5250 857a66 a89c80 c4b99c')
    K={'.':None}; key={'1':s[2],'2':s[3],'3':s[4],'4':s[5],'k':INK,'w':w[3],'W':w[5],'l':w[2],'o':b[1],'O':b[3],'Q':b[4],'r':(120,34,26),'R':(196,74,34),'Y':(242,170,72),'y':(255,226,150)}
    return {
     'skull':a('.OOOQ.\nOOOOQQ\nOkOOkQ\noOkOOQ\n.oOOO.\n.OkOk.',key),
     'bones':a('Oo......OQ\n.OOOOOOOO.\noO.....oOO\n...oOOOo..',key),
     'chain':a('.3.\n3.4\n.2.\n.3.\n3.4\n.2.\n.3.\n3.4\n.2.\n.3.\n3.4\n.2.\n.3.\n3.4\n.2.\n234',key),
     'torch':a('...Y...\n..YY...\n..YyY..\n.RyyY..\n.RyyyR.\n..RyR..\n.33344.\n..wWW..\n..wW...\n..lW...\n..lw...\n...l...',key),
     'pillar':dim('\n'.join(['1122222233334','1.22222233.34','.11222222333.','..122222333..']+['..112222334..' if y%9 else '..111222223..' for y in range(44)]+['.11222222333.','1112222233334','1122222223334']),key,a),
    }
def dim(rows,key,a):
    """Pillars stand behind the action, so they stay two steps darker than the platforms."""
    s=R['stone']; return a(rows,{**key,'1':s[0],'2':s[1],'3':s[2],'4':s[3]})
def window():
    im=Image.new('RGBA',(28,46)); p=im.load(); s=R['stone']; B=R['blue']
    for y in range(46):
        for x in range(28):
            dx=x-13.5; top=14-math.sqrt(max(0,196-dx*dx)); inn=14-math.sqrt(max(0,100-dx*dx)) if abs(dx)<10 else 99
            if y>=top:
                p[x,y]=s[2 if dx>0 else 1]+(255,)
                if (y+(x>13)*3)%8==0 or y-top<1: p[x,y]=INK+(255,)
            if y>=inn+0 and y<42: p[x,y]=((52,66,74) if y<16 else (38,50,60) if y<28 else (27,35,46))+(255,)
            if abs(dx)<10 and inn<=y<42 and (x%5==1 or y in (18,31)): p[x,y]=INK+(255,)
            if y>=42: p[x,y]=s[3 if y==42 else 1]+(255,)
    return im
def paint(name): 
    return {'castle_cobble':lambda:stones('stone',64,6,9,15,31),'dwarf_block':lambda:stones('ember',64,4,14,21,12,round_=5,cracks=.45),
            'dirt':lambda:earth(64,5),'wood_planks':lambda:wood(64,6)}[name]()
if __name__=='__main__':
    for n in ('castle_cobble','dwarf_block','dirt','wood_planks'): paint(n).save(OUT+n+'_64.png')
    for n,k in (('castle_cobble','stone'),('dwarf_block','ember'),('wood_planks','wood'),('dirt','earth')): edges(k,sum(map(ord,n))).save(OUT+'edges_'+n+'.png')
    sprigs(3).save(OUT+'grass_tufts.png'); backdrop().save(OUT+'backdrop_wall_128.png'); window().save(OUT+'prop_window.png')
    for n,i in props().items(): i.save(OUT+'prop_'+n+'.png')

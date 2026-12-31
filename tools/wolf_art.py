"""The wolf sheets. Used by export_art.py in place of the older wolf.py in the style skill, which has no bite.

Simple grim wolf, drawn from scratch. Design lessons (not pixels) from Duelyst's CC0 Spirit Wolf:
one shaggy mass, small low head with almost no face, thin legs, big tail, three or four flat tones."""
import math, json
from PIL import Image, ImageDraw

def hx(s): return [tuple(int(v[i:i+2],16) for i in (0,2,4))+(255,) for v in s.split()]
RAMPS={               # warm, earthy, same family as the leather and iron on the heroes
 'brown': hx('17121a 241d22 352b2b 483b36 5c4b40 74604d 90795a b29c72'),
 'grey':  hx('2c2732 3f3944 58515a 716a6c 8a8380 a69e94 c2baa8 dfd7c0')}
TINT=[(7,2,-6),(-6,-1,8),(0,4,0),(3,-2,3)]       # same hue wobble as the characters
INK=(12,10,14,255); RIM=(96,86,92,150); EYE=(255,196,70,255); FANG=(232,226,206,255); MAW=(104,26,34,255)
W,H,G=80,56,48

FRONT={'stand':[(0,0),(-1,5),(1,11)],'crouch':[(0,0),(-4,3),(3,6)],'plant':[(0,0),(2,5),(6,9)],'back':[(0,0),(-3,5),(-7,8)],
       'reach':[(0,0),(5,8),(13,10)],'high':[(0,0),(6,1),(12,-1)],'tuck':[(0,0),(-3,4),(2,6)],
       'claw':[(0,0),(8,8),(18,9)]}
HIND={'trail2':[(0,0),(1,5),(-6,8),(-6,11)],'stand':[(0,0),(4,4),(-1,7),(0,11)],'crouch':[(0,0),(6,0),(-2,4),(1,6)],'push':[(0,0),(-2,5),(-8,6),(-12,10)],
      'trail':[(0,0),(-5,6),(-11,7),(-16,10)],'tuck':[(0,0),(5,3),(0,6),(4,8)],'gather':[(0,0),(7,3),(4,7),(9,8)]}

def wolf(cx=40,cy=31,pitch=0,front='stand',hind='stand',ffront=None,fhind=None,jaw=0,head=0,neck=(0,0),tail=0,arch=0,lock=(1,1),dust=0,stretch=1.0,pal='brown'):
    R=RAMPS[pal]; far,shade,body,light=R[1],R[2],R[4],R[6]; stretch*=0.95
    im=Image.new('RGBA',(W,H))
    r=math.radians(-pitch); c,s=math.cos(r),math.sin(r)
    def T(x,y): x*=stretch; return (round(cx+x*c-y*s),round(cy+x*s+y*c))
    hp=math.radians(head)
    def Hd(x,y):                                        # head nods about the neck, which can stretch
        dx,dy=(x-11)*1.3,y*1.15; return T(11+neck[0]+dx*math.cos(hp)-dy*math.sin(hp), 2+neck[1]+dx*math.sin(hp)+dy*math.cos(hp))
    def mask(*shapes):
        m=Image.new('1',(W,H)); d=ImageDraw.Draw(m)
        for k,pts,*w in shapes:
            if k=='p': d.polygon(pts,fill=1,outline=1)
            else: d.line(pts,fill=1,width=w[0])
        q=m.load(); return {(x,y) for x in range(W) for y in range(H) if q[x,y]}
    def put(p,col):
        if 0<=p[0]<W and 0<=p[1]<H: im.putpixel(p,col)
    def shape(m,base,dark=None,lit=None):
        """One clean silhouette: ink outline, flat fill, shadow under, light on top."""
        for x,y in m:
            for q in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
                if q not in m and 0<=q[0]<W and 0<=q[1]<H:
                    cur=im.getpixel(q); put(q,shade if cur[3] and cur!=INK else INK)
        for x,y in m:
            col=base
            if dark and ((x,y+1) not in m or (x,y+2) not in m): col=dark
            elif lit and (x,y-1) not in m: col=lit
            put((x,y),col)
    def leg(root,pose,table,near,grounded):
        pts=[T(root[0]+x,root[1]+y) for x,y in table[pose]]
        if grounded: pts[-1]=(pts[-1][0],G-2)
        x,y=pts[-1]
        parts=[('l',pts[:2],5 if near else 4)]+[('l',[p,q],2) for p,q in zip(pts[1:],pts[2:])]+[('p',[(x-1,y),(x+1,y),(x+2,y+1),(x-1,y+1)])]
        m=mask(*parts); shape(m,body if near else far)
        if near:
            for px_,py_ in m:
                if (px_+1,py_) not in m and py_>cy+5: put((px_,py_),light)
    # far legs
    leg((-4,1),fhind or hind,HIND,False,lock[1]); leg((12,0),ffront or front,FRONT,False,lock[0])
    # big tail with a flick at the tip
    ta=math.radians(tail)
    def Tl(x,y):
        dx,dy=x+9,y+2; return T(-9+dx*math.cos(ta)-dy*math.sin(ta), -2+dx*math.sin(ta)+dy*math.cos(ta))
    tl=mask(('p',[Tl(*p) for p in [(-9,-5),(-13,-5),(-17,-3),(-21,0),(-24,4),(-27,9),(-23,8),(-22,11),(-19,7),(-17,8),(-15,3),(-12,1),(-9,0)]]))
    # one shaggy mass: haunch, arched back, spiky shoulders
    a=arch
    trunk=mask(('p',[T(*p) for p in [(-11,-4),(-7,-6-a//2),(-3,-5-a),(1,-7-a),(1,-10-a//2),(4,-8),(5,-12),(8,-8),(10,-11),(11,-7),(14,-7),(13,-4),
                                     (15,0),(12,1),(13,4),(10,3),(9,5),(7,3),(4,4),(1,2),(-4,1-a//2),(-7,3),(-11,3),(-13,0)]]))
    if neck!=(0,0): trunk|=mask(('p',[T(4,-9),T(10,-8),Hd(12,-5),Hd(13,4),T(11,4),T(4,3)]))   # keeps a stretched head attached
    shape(tl|trunk,body,dark=shade,lit=light)
    # near legs, joined into the body
    leg((-9,1),hind,HIND,True,lock[1]); leg((7,2),front,FRONT,True,lock[0])
    haunch=mask(('p',[T(*p) for p in [(-12,-3),(-8,-4),(-5,-1),(-6,3),(-10,4),(-12,1)]]))
    for p in haunch&trunk: put(p,body)
    for x,y in [T(-5,-4),T(-4,-4),T(2,-7),T(3,-8),T(7,-9),T(-13,-4),T(-16,-3),T(-19,-1)]: put((x,y),light)   # a few lit tufts
    for seg in ([(-6,-3),(-5,0),(-7,4)],[(5,-5),(6,-1),(9,1)]):          # only two fur cuts
        for p in mask(('l',[T(*q) for q in seg],1)): put(p,shade)
    # small head, carried low
    op=jaw
    if op:
        for p in mask(('p',[Hd(15,3),Hd(23,2),Hd(20,4+op),Hd(15,4+op//2)])): put(p,MAW)
    jawm=mask(('p',[Hd(13,3),Hd(16,3+op//3),Hd(21,3+op),Hd(20,5+op),Hd(16,5+op//2),Hd(12,5)]))
    shape(jawm,shade)
    far_ear=mask(('p',[Hd(15,-4),Hd(18,-10),Hd(19,-3)])); shape(far_ear,far)
    skull=mask(('p',[Hd(9,-4),Hd(12,-6),Hd(16,-5),Hd(19,-2),Hd(24,0),Hd(24,2),Hd(21,3),Hd(16,3),Hd(13,5),Hd(11,3),Hd(9,5),Hd(9,2),Hd(7,2)]))
    shape(skull,body,dark=shade,lit=light)
    ear=mask(('p',[Hd(10,-4),Hd(10,-11),Hd(14,-5)])); shape(ear,body,lit=light)
    for p in ear&skull: put(p,body)
    put(Hd(12,-8),shade)
    for q in (Hd(16,-3),Hd(17,-2)): put(q,INK)                 # brow
    put(Hd(16,-1),EYE); put((Hd(16,-1)[0]+1,Hd(16,-1)[1]),EYE)
    put(Hd(24,0),INK); put(Hd(25,0),INK); put(Hd(24,1),INK)      # nose
    if op:
        for x in (18,22): put(Hd(x,3),FANG)
        put(Hd(20,3+op),FANG)
    else:
        for x in range(18,24): put(Hd(x,2),shade)
    assert len(skull&trunk)>8,'wolf head detached'
    for k in range(dust):
        x,y=cx-18+((k*13)%19), G-((k*7)%5)
        if pitch<0: x+=30
        for q in ((x,y),(x+1,y),(x,y-1))[:1+k%3]: put(q,(112,100,96,200))
    saddle=mask(('p',[T(*p) for p in [(-11,-5),(-3,-7),(4,-13),(10,-11),(8,-5),(1,-2),(-7,-2)]]))
    bib=mask(('p',[T(*p) for p in [(8,1),(14,0),(13,4),(9,6),(5,4)]]),('p',[Hd(15,1),Hd(24,1),Hd(21,3),Hd(14,4)]))
    keys={far:1,shade:2,body:4,light:6}
    muzzle=mask(('p',[Hd(17,0),Hd(23,1),Hd(23,3),Hd(16,3)]))
    for y in range(H):
        for x in range(W):
            i=keys.get(im.getpixel((x,y)))
            if i is None: continue
            if (x,y) in saddle and i>2: i-=1
            if (x,y) in bib and i>1: i+=1
            if (x,y) in muzzle and i>1: i+=1
            u,v=x-cx,y-cy
            z=((((u+(v&1))//2)*374761393)^(v*668265263))&0xffffffff; z=((z^(z>>13))*1274126177)&0xffffffff; z^=z>>16
            i+=1 if z%7==0 and i>2 else -1 if z%7==1 else 0
            fur=R[max(0,min(7,i))]; t=TINT[(z>>5)%4]
            put((x,y),tuple(max(0,min(255,fur[k]+t[k])) for k in range(3))+(255,))
    for p in mask(('l',[Hd(11,-4),Hd(8,0),Hd(9,4),Hd(12,6)],1)):
        if 0<=p[0]<W and 0<=p[1]<H and im.getpixel(p)[3]: put(p,R[1])
    out=im.copy(); px=im.load()
    for y in range(H):
        for x in range(W):
            if not px[x,y][3] and any(0<=p<W and 0<=q<H and px[p,q][3]==255 for p,q in ((x+1,y),(x-1,y),(x,y+1),(x,y-1))): out.putpixel((x,y),RIM)
    return out

def frames(pal='brown'):
    w=lambda **k: wolf(pal=pal,**k)
    s=dict(ffront='back',fhind='trail2')
    idle=[w(**s),w(cy=32,tail=-4,**s),w(cy=32,tail=-8,head=4,**s),w(tail=-3,head=2,**s)]
    run=[w(cy=30,arch=3,front='tuck',hind='gather',fhind='tuck',ffront='back',tail=10,lock=(0,0),stretch=0.9),
         w(cy=30,pitch=8,front='high',hind='push',ffront='reach',tail=0,lock=(0,1),stretch=1.05),
         w(cy=29,front='reach',hind='trail',ffront='high',fhind='push',tail=-8,lock=(0,0),stretch=1.14),
         w(cy=32,pitch=-7,front='plant',hind='trail',ffront='stand',fhind='tuck',tail=6,lock=(1,0),stretch=1.02)]
    # every attack reads in three beats: wind-up (weight goes back and stays there), strike, follow-through
    bite=[w(cx=38,cy=32,pitch=3,front='plant',hind='crouch',neck=(-2,-1),tail=8,arch=1),
          w(cx=35,cy=33,pitch=9,front='plant',hind='crouch',head=-14,neck=(-4,-3),jaw=5,tail=24,arch=3,stretch=0.9),
          w(cx=43,cy=32,pitch=-2,front='reach',hind='push',ffront='plant',head=-4,neck=(6,-1),jaw=8,tail=-10,stretch=1.08),
          w(cx=44,cy=33,pitch=-5,front='plant',hind='push',head=6,neck=(6,1),tail=-16,stretch=1.08,dust=5),
          w(cx=42,cy=32,pitch=-5,front='plant',hind='crouch',head=20,neck=(2,1),jaw=1,tail=16,arch=3),
          w(cy=32,front='stand',hind='stand',head=8,jaw=2,tail=2)]
    pounce=[w(cx=38,cy=34,front='crouch',hind='crouch',head=8,tail=10,stretch=0.94),
            w(cx=35,cy=36,pitch=-3,front='claw',hind='crouch',head=-4,neck=(-1,-2),arch=3,tail=26,stretch=0.88),
            w(cx=32,cy=37,pitch=-4,front='claw',hind='crouch',head=-10,neck=(-2,-4),jaw=4,arch=5,tail=40,stretch=0.84,dust=5),
            w(cy=28,pitch=26,front='high',hind='push',jaw=3,head=-6,tail=-10,lock=(0,1),stretch=1.12,dust=14),
            w(cy=27,pitch=14,front='claw',hind='trail',ffront='reach',jaw=5,head=-8,tail=-16,lock=(0,0),stretch=1.16),
            w(cy=27,pitch=2,front='claw',hind='trail',ffront='reach',jaw=6,head=-10,neck=(1,-2),tail=-8,lock=(0,0),stretch=1.16),
            w(cy=28,pitch=-12,front='claw',hind='trail',ffront='reach',jaw=6,head=-2,neck=(1,-2),tail=-2,lock=(0,0),stretch=1.12),
            w(cy=36,pitch=-9,front='plant',hind='gather',head=14,arch=4,tail=30,lock=(1,0),stretch=0.9,dust=18),
            w(cy=35,pitch=-3,front='plant',hind='crouch',head=18,jaw=1,arch=2,tail=14,stretch=0.94,dust=8),
            w(cy=32,front='stand',hind='stand',jaw=3,head=6,tail=2)]
    return {'idle':idle,'run':run,'bite':bite,'pounce':pounce}

# ms: length of each frame. dx, dy: where it is on each; the game takes the full reach and the peak from them
PATH={'bite':{'dx':[0,0,16,16,16,16],'dy':[0,0,0,0,0,0],'ms':[120,240,60,90,150,200]},
      'pounce':{'dx':[0,0,0,14,44,84,120,140,140,140],'dy':[0,0,0,-12,-30,-36,-18,0,0,0],'ms':[140,200,240,70,90,130,80,150,170,180]}}
BG=(24,21,23,255)
def big(im,k):
    b=Image.new('RGBA',im.size,BG); b.alpha_composite(im); return b.resize((im.width*k,im.height*k),0).convert('RGB')
def floor(wide,tall):
    c=Image.new('RGBA',(wide,tall),BG)
    for x in range(wide): c.putpixel((x,tall-7),(70,60,58,255))
    return c
def travel(seq,path,wide=224,tall=84):
    out=[]
    for f,dx,dy in zip(seq,path['dx'],path['dy']):
        c=floor(wide,tall); c.alpha_composite(f,(dx,tall-7-G+dy)); out.append(c.resize((wide*5,tall*5),0).convert('RGB'))
    return out
def arc_still(seq,path,picks=(2,4,6),wide=224,tall=88):
    c=floor(wide,tall)
    for i in picks: c.alpha_composite(seq[i],(path['dx'][i],tall-7-G+path['dy'][i]))
    return c.resize((wide*5,tall*5),0).convert('RGB')

def export(out):
    result=None
    for pal,name in (('brown','wolf'),('grey','wolf_grey')):
        F=frames(pal); result=result or F
        sheet=Image.new('RGBA',(W*max(map(len,F.values())),H*4))
        for r,row in enumerate(F.values()):
            for i,f in enumerate(row): sheet.alpha_composite(f,(i*W,r*H))
        sheet.save(out+name+'_sheet.png')
        for n,ms in (('idle',[260,220,260,220]),('run',[90]*4)):
            g=[big(f,7) for f in F[n]]; g[0].save(out+f'{name}_{n}.gif',save_all=True,append_images=g[1:],duration=ms,loop=0)
        for n in ('bite','pounce'):
            g=travel(F[n],PATH[n]); g[0].save(out+f'{name}_{n}.gif',save_all=True,append_images=g[1:],duration=PATH[n]['ms'][:-1]+[800],loop=0)
        arc_still(F['pounce'],PATH['pounce']).save(out+name+'_pounce_arc.png')
    json.dump({'frame':[W,H],'ground_y':G,'rows':{k:len(v) for k,v in result.items()},'attack_motion':PATH},open(out+'wolf_motion.json','w'),indent=1)
    return result

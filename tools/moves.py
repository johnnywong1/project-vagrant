"""The warrior's move animations: block, dash, roll, parry, wall and ledge, sneak, collapse, jump slam.
Same rig, palette and ink pass as the other sheets. export_art.py appends one row per move to warrior.png.
Wall poses: the wall face is at x=27 and the ledge top at y=20 in the frame, matching the game's
anchor (22,37), 10 px body and HANDS=17 in player.gd."""
import math, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'.claude'/'skills'/'grim-pixel-style'/'scripts'))
from lib import *
import lib, rig
from ink import ink_sheet
from rig import frame, cloth, MAIL, joined

# ---------- shared bits ----------
def spark(im,x,y,size,gold=True):
    """Hard-edged clash star, drawn after the ink pass so it stays clean."""
    hot,mid,low=(255,250,225,255),(242,200,90,255),(162,84,40,255)
    if not gold: hot,mid,low=(214,202,162,255),(180,176,149,255),(99,109,109,255)
    def dot(a,b,c):
        if 0<=a<W and 0<=b<H: im.putpixel((a,b),c)
    for i in range(size,0,-1):
        c=hot if i<=size*.5 else mid if i<=size*.8 else low
        for dx,dy in ((i,0),(-i,0),(0,i),(0,-i)): dot(x+dx,y+dy,c)
        if i<=size*.55:
            for dx,dy in ((i,i),(-i,i),(i,-i),(-i,-i)): dot(x+dx,y+dy,mid)
    for dx in (-1,0,1):
        for dy in (-1,0,1): dot(x+dx,y+dy,hot)
def bits(im,pts):
    for x,y,c in pts:
        if 0<=x<W and 0<=y<H: im.putpixel((x,y),{'h':(255,250,225,255),'g':(242,200,90,255),'o':(162,84,40,255),'d':(92,84,78,255)}[c])

def shear(g,k):
    """Tilt a head: k>0 looks up, k<0 looks down."""
    rows=g.split(); mid=len(rows)/2
    return [(i-round((mid-j)*k),j,ch) for j,r in enumerate(rows) for i,ch in enumerate(r) if ch!='.']

def drape(s,end,sway=0,wide=5):
    """Cloak hanging straight down a climber's back, with a torn hem."""
    (sx,sy),(ex,ey)=s,end; out={}
    for y in range(sy,ey+1):
        t=(y-sy)/max(1,ey-sy); x=sx+(ex-sx)*t+math.sin(t*4+sway)*1.1*t; w=2+wide*min(1,t*1.6)
        for i in range(round(w)):
            px=round(x-w/2)+i
            if ey-y<(0,2,1,3)[(px+y//9)%4]: continue
            out[px,y]='q' if i==round(w)-1 and t<.7 else 'r' if i<w*.35 or (px+y//3)%5==0 else 'R'
    return out
FLAT='\n'.join(''.join(r[i] for i in (0,2,4,6,8)) for r in SHIELD.split())   # the shield seen edge-on, slung on the back

def climber(body=(14,25),head=(-3,-12),tilt=.0,near=(26,20),far=(26,13),nf=(24,36),ff=(24,31),cape=(9,37),sway=0,plume=(0,0),hang=False):
    """Side view against a wall on the right. body/feet/hands are frame coordinates."""
    im=Image.new('RGBA',(W,H)); bx,by=body; ORIGIN[:]=[bx-20,by-24]
    hx,hy=bx+head[0],by+head[1]
    def limb(a,b,bend,c1,c2):
        m=((a[0]+b[0])//2+bend[0],(a[1]+b[1])//2+bend[1]); put(im,{**line(a,m,c1,3),**line(m,b,c2,2)})
    def boot(x,y,c): put(im,art('Lww.\nlLLw' if c=='m' else 'lLL.\nllLL',x-2,y-1),keep='lLwW')
    # far side first
    limb((bx+6,by+3),far,(1,1),'d','d'); put(im,art('lL\nll' if hang else 'lL\nlL',far[0]-1,far[1]-1))
    limb((bx+4,by+7),(ff[0]-1,ff[1]-1),(0,0) if hang else (2,-1),'d','d'); boot(*ff,'d')
    put(im,drape((bx+1,by+1),cape,sway),keep='')
    # sheathed sword: scabbard under the cloak, hilt over the shoulder
    put(im,{**line((bx-1,by+1),(bx-4,by-4),'L'),(bx-5,by-5):'g',**line((bx-4,by-1),(bx,by-3),'g')})
    limb((bx+3,by+7),(nf[0]-1,nf[1]-1),(0,0) if hang else (3,-1),'m','d'); boot(*nf,'m')
    torso=art(MAIL,bx,by); put(im,torso)
    put(im,art(FLAT,bx-4,by))
    under=art(HEAD,hx+3,hy+7); put(im,under)
    px,py=plume; a=(hx+8,hy+1); b=(hx+2+px,hy+py); c=(hx-3+px*2,hy+4+py*2)
    put(im,{**line(a,b,'R',3),**line(b,c,'r',2),**line((a[0],a[1]-1),(b[0]+1,b[1]-1),'q')})
    skull={(hx+i,hy+j):ch for i,j,ch in shear(HELM,tilt)}; put(im,skull); joined(skull,{**torso,**under},'climber')
    # near arm over everything
    s=(bx+4,by+3); e=((s[0]+near[0])//2+1,(s[1]+near[1])//2+2)
    put(im,{**line(s,e,'m',3),**line(e,near,'d',3),**art('MHH.\nMMMm',bx+2,by+1)})
    put(im,art('wW\nLw\nlL',near[0]-1,near[1]-1))
    return im

# ---------- tucked ball for the roll ----------
def ball(turn,cx=24,cy=28,squash=0):
    """The same tucked body turned in clean quarter turns, then relit so light stays upper right."""
    im=Image.new('RGBA',(W,H)); ORIGIN[:]=[cx-24,cy-28]
    def rot(pts):
        for _ in range(turn): pts={(-y,x):c for (x,y),c in pts.items()}
        return {(x+cx,y+cy):c for (x,y),c in pts.items()}
    def disc(x0,y0,rx,ry,c): return {(x,y):c for x in range(-12,13) for y in range(-12,13) if ((x-x0)/rx)**2+((y-y0)/ry)**2<=1}
    put(im,rot({**disc(-1,1,8.3,7.6,'R'),**{k:v for k,v in disc(-2,3,6,5,'r').items()}}))
    put(im,rot(disc(2,3,4.6,3.8,'d')))                                    # hips and thighs
    put(im,rot(art('lLw.\nlLLw\nllLL',3,5)),keep='lLw')
    put(im,rot({**line((-7,-1),(-3,5),'q'),**line((-8,2),(-5,6),'r')}))
    h=rot(art(HELM,-6,-8)); xs=[p[0] for p in h]; ys=[p[1] for p in h]; x0,x1,y0,y1=min(xs),max(xs),min(ys),max(ys)
    lit={}
    for (x,y),ch in h.items():
        if ch.isdigit():
            t=(x-x0)/(x1-x0)-(y-y0)/(y1-y0); ch=str(max(1,min(8,round(4.6+3.2*t+(int(ch)-5)*.35))))
        lit[x,y]=ch
    put(im,lit); put(im,rot({**line((0,5),(5,2),'m',3)})); put(im,rot(art('LwW\nlLw',5,1)))
    return im

# ---------- the moves ----------
G=dict(near=(29,0),far=(17,0),hand=(15,29),ang=-140,cape=((15,32),(11,34)))      # guard stance
# the shield turned to face the enemy: we see its curve, rim and boss from the side
BRACE='''.ll....
.lwM...
lwqRM..
lwqRMH.
lwqRMH.
lwqRHHB
lwqRHHB
lwqRMH.
lwrRMH.
.wrRM..
.lwM...
..ll...'''
def fr(**k): return frame('warrior',**{'ang':-115,**k})
def side(**k):
    """A frame with the shield turned side-on."""
    front,rig.SHIELD=rig.SHIELD,BRACE
    try: return fr(**k)
    finally: rig.SHIELD=front
def guard(**k):
    k={**G,'bob':2,'lean':-1,'sh':(6,-5),**k}; k['sh']=(k['sh'][0]+2,k['sh'][1]-1)
    return side(**k)

# ---------- flat on his back ----------
FALLEN='''..lllll..
.lWWWWwl.
lwRRHqqwl
lwMHHHMwl
lrRRMRRwl
.wrRRRRw.
..llwll..'''
def quarter(g,x,y):
    """Art turned a quarter so that what faced right faces up, then relit from the upper right."""
    pts={}
    rows=g.split(); wide=max(len(r) for r in rows)
    for j,r in enumerate(rows):
        for i,ch in enumerate(r):
            if ch=='.': continue
            a,b=j,wide-1-i
            if ch.isdigit():
                t=a/max(1,len(rows)-1)-b/max(1,wide-1); ch=str(max(1,min(8,round(4.6+3.2*t+(int(ch)-5)*.35))))
            pts[x+a,y+b]=ch
    return pts
def prone(lift=0,hand=(34,33),shield=(33,29),knee=(40,25),foot=(46,35),flung=False):
    """Slammed down: head to the left, visor up, shield dragged out on the end of its arm."""
    im=Image.new('RGBA',(W,H)); ORIGIN[:]=[0,0]; y=-lift
    def limb(a,m,b,c1,c2): put(im,{**line(a,m,c1,3),**line(m,b,c2,2)})
    put(im,{**poly([(9,35+y),(14,30+y),(30,32+y),(36,35+y)],'r'),**line((10,35+y),(34,35+y),'R')},keep='')
    limb((31,31+y),(knee[0]+3,knee[1]+2+y),(foot[0]+3,foot[1]-1+y),'d','d'); put(im,art('.lL\nllL',foot[0]+2,foot[1]-2+y),keep='lLwW')
    put(im,{**line((9,33+y),(2,34+y),'M',2),**line((8,32+y),(2,33+y),'H'),**line((9,31+y),(9,35+y),'g')})   # sword, dropped
    limb((24,31+y),(17,34+y),(11,34+y),'d','d')
    limb((31,32+y),(knee[0],knee[1]+y),(foot[0],foot[1]-1+y),'m','d'); put(im,art('lww.\nlLLw',foot[0]-1,foot[1]-1+y),keep='lLwW')
    torso=quarter(MAIL,20,28+y); put(im,torso)
    put(im,{**line((12,24+y),(7,27+y),'R',3),**line((7,27+y),(3,32+y),'r',2),**line((12,23+y),(8,25+y),'q')})
    skull={(7+i,22+y+j):ch for i,j,ch in shear(HELM,.3)}; put(im,skull); joined(skull,torso,'prone')
    s_=(25,30+y); hx,hy=hand[0],hand[1]+y; e=((s_[0]+hx)//2,max(s_[1],hy)+(1 if not flung else -1))
    put(im,{**line(s_,e,'m',3),**line(e,(hx,hy),'d',3),**art('MHH.\nMMMm',23,28+y)})
    put(im,art(BRACE if flung else FALLEN,shield[0],shield[1]+y))
    put(im,art('wW\nLw',hx-1,hy-1))
    return im
R={}   # name -> (frames, ms, loop, effects per frame, note)
def add(name,frames,ms,loop=False,fx=None,note=''): 
    assert len(frames)==len(ms),name; R[name]=(frames,ms,loop,fx or {},note)

add('block_raise',[fr(bob=1,hand=(16,30),ang=-125,sh=(1,-1)),guard(sh=(3,-3)),guard()],[40,40,60],note='Shield snaps up. Perfect block window sits on these frames.')
add('block_hold',[guard(),guard(cape=((15,32),(10,34))),guard(bob=3,sh=(6,-5),plume=(0,1)),guard(cape=((14,32),(10,33)))],[220]*4,True,note='Braced behind the shield, slow breathing.')
add('block_walk',[guard(near=(30,0),far=(19,0),cape=((14,31),(10,33))),guard(bob=1,near=(26,0),far=(21,2),sh=(6,-4),cape=((14,31),(9,32))),
    guard(near=(21,0),far=(28,0),cape=((14,32),(10,33))),guard(bob=1,near=(23,2),far=(25,0),sh=(6,-4),cape=((14,31),(9,33)))],[200]*4,True,note='Short, heavy steps with the shield never dropping.')
add('block_hit',[guard(bob=3,lean=-4,sh=(4,-5),near=(29,0),far=(14,0),plume=(2,0),cape=((17,33),(13,35))),guard(bob=3,lean=-3,sh=(5,-5),near=(29,0),far=(15,0),plume=(1,0)),guard()],[60,90,90],
    fx={0:lambda im:(spark(im,39,23,3,False))},note='Ordinary block: pushed back on the heels.')
add('perfect_block',[guard(bob=1,lean=2,sh=(8,-6),near=(32,0),far=(17,0),cape=((13,29),(6,28)),plume=(-2,-1)),guard(bob=1,lean=3,sh=(9,-6),near=(32,0),far=(17,0),cape=((13,28),(5,26)),plume=(-2,-1)),
    guard(bob=1,lean=2,sh=(8,-5),near=(31,0),far=(17,0),cape=((14,30),(8,30)),plume=(-1,0)),guard()],[50,90,90,90],
    fx={0:lambda im:spark(im,45,22,5),1:lambda im:(spark(im,48,22,8),bits(im,[(54,16,'g'),(53,28,'g'),(56,20,'o'),(50,13,'o'),(51,31,'o')])),2:lambda im:bits(im,[(55,14,'o'),(56,29,'g'),(52,11,'g'),(50,33,'o'),(57,22,'o')])},note='Shield punches forward into the hit, gold flash.')
add('stagger',[side(bob=1,lean=-3,hand=(16,24),ang=-160,sh=(6,-9),near=(29,3),far=(14,0),cape=((17,33),(14,35)),plume=(3,1)),
    side(bob=1,lean=-5,hand=(15,29),ang=165,sh=(5,-3),near=(24,4),far=(12,0),cape=((13,31),(8,33)),plume=(2,2)),
    side(bob=3,lean=-2,hand=(17,31),ang=165,sh=(4,-4),near=(30,0),far=(13,0),cape=((14,33),(9,35)),plume=(-1,3)),
    side(bob=3,lean=0,hand=(18,31),ang=168,sh=(3,-4),near=(30,0),far=(15,0),cape=((15,33),(10,35)),plume=(-2,4)),
    side(bob=2,hand=(16,30),ang=-140,sh=(0,-3),near=(27,0),far=(19,0))],[80,120,200,200,120],
    fx={0:lambda im:spark(im,41,17,4,False)},note='Guard broken: shield knocked up, stumble, sag, recover.')
add('dash',[fr(bob=3,lean=-3,hand=(15,29),ang=-160,near=(26,0),far=(16,0),sh=(0,0),cape=((17,33),(14,35)),plume=(1,1)),
    fr(bob=3,lean=7,hand=(17,29),ang=172,near=(39,1),far=(12,2),sh=(0,-3),cape=((14,29),(2,26)),plume=(-3,1)),
    fr(bob=3,lean=6,hand=(17,29),ang=176,near=(38,0),far=(13,3),sh=(0,-3),cape=((14,28),(2,28)),plume=(-3,0)),
    fr(bob=3,lean=1,hand=(16,28),ang=-150,near=(32,0),far=(20,0),sh=(1,0),cape=((17,30),(12,31)),plume=(2,0))],[30,50,50,50],
    fx={1:lambda im:bits(im,[(x,33,'d') for x in (5,6,7,8)]+[(x,30,'d') for x in (1,2,3)]+[(9,35,'d'),(6,35,'d')]),2:lambda im:bits(im,[(x,34,'d') for x in (3,4,5)]+[(8,35,'d')]),3:lambda im:bits(im,[(36,35,'d'),(38,34,'d'),(37,33,'d'),(40,35,'d')])},note='Low shoulder charge, skid to stop.')
add('roll',[fr(bob=5,lean=4,hand=(17,31),ang=175,near=(33,0),far=(16,0),sh=(0,-4),cape=((15,30),(8,29)),plume=(-1,0)),ball(1),ball(2),ball(3),
    fr(bob=5,lean=1,hand=(17,31),ang=-170,near=(31,0),far=(17,0),sh=(-1,-4),cape=((16,33),(12,35)),plume=(1,1)),fr(bob=2,near=(27,0),far=(19,0),hand=(17,30))],[50,60,60,60,60,60],
    fx={1:lambda im:bits(im,[(12,35,'d'),(10,34,'d')]),3:lambda im:bits(im,[(12,35,'d'),(9,35,'d'),(11,33,'d')])},note='Tucked forward roll in quarter turns.')
add('parry',[fr(bob=0,lean=3,hand=(35,25),ang=-65,near=(32,0),far=(17,0),sh=(-6,1),cape=((13,28),(6,27)),plume=(-2,-1)),
    fr(bob=1,lean=2,hand=(34,25),ang=-75,near=(32,0),far=(17,0),sh=(-6,1),cape=((14,30),(8,30)),plume=(0,0)),
    fr(bob=-1,lean=4,hand=(36,21),ang=-35,near=(33,0),far=(18,0),sh=(-6,1),cape=((12,27),(4,25)),plume=(-2,-1)),
    fr(bob=1,lean=2,hand=(33,29),ang=-30,near=(30,0),far=(20,0),sh=(-4,0),cape=((15,32),(11,34)))],[50,110,80,130],
    fx={0:lambda im:spark(im,41,15,6),1:lambda im:(spark(im,40,15,4),bits(im,[(47,10,'g'),(48,18,'g'),(36,7,'o'),(50,13,'o')])),2:lambda im:bits(im,[(52,8,'o'),(51,21,'g'),(38,5,'o')])},note='Blades lock, then the enemy weapon is thrown aside. Starts the moment the hitboxes meet.')
C=climber
add('climb_up',[C(near=(26,24),far=(26,13),nf=(25,37),ff=(25,31),tilt=.2),C(body=(14,24),near=(26,21),far=(26,16),nf=(25,35),ff=(25,34),tilt=.2,sway=1,plume=(0,1)),
    C(near=(26,15),far=(26,22),nf=(25,31),ff=(25,37),tilt=.2,sway=2),C(body=(14,24),near=(26,18),far=(26,19),nf=(25,34),ff=(25,35),tilt=.2,sway=3,plume=(0,1))],[110]*4,True,note='Hand over hand, looking up. Shield and sword go on the back.')
add('climb_down',[C(near=(26,17),far=(26,20),nf=(25,33),ff=(25,37),tilt=-.2,cape=(8,34),sway=0,plume=(-1,-2)),C(body=(14,26),near=(26,20),far=(26,16),nf=(25,35),ff=(25,35),tilt=-.2,cape=(8,35),sway=1,plume=(-1,-1)),
    C(near=(26,23),far=(26,13),nf=(25,37),ff=(25,32),tilt=-.2,cape=(8,34),sway=2,plume=(-1,-2)),C(body=(14,26),near=(26,20),far=(26,16),nf=(25,36),ff=(25,34),tilt=-.2,cape=(8,35),sway=3,plume=(-1,-1))],[120]*4,True,note='Feet feel for the next hold, head down, cloak lifting.')
add('wall_cling',[C(near=(26,21),far=(26,15),nf=(25,36),ff=(25,33)),C(body=(14,26),near=(26,21),far=(26,15),nf=(25,36),ff=(25,33),sway=.6,plume=(0,1))],[260,260],True,note='Holding still on the wall.')
def hang(**k): return C(**{**dict(body=(14,27),near=(29,20),far=(30,20),nf=(19,38),ff=(22,37),cape=(10,38),tilt=.1,hang=True),**k})
add('edge_hang',[hang(),hang(nf=(18,38),ff=(21,37),cape=(9,38),sway=.8),hang(body=(14,28),nf=(18,38),ff=(21,38),cape=(9,38),sway=1.4,plume=(0,1)),hang(nf=(19,38),ff=(22,37),sway=.6)],[240]*4,True,note='Arms over the lip, legs loose. Restful next to the climb.')
# climbing down off an edge; the game lowers the body from standing to hanging while these play
add('edge_drop',[fr(bob=2,hand=(17,30),ang=-140,near=(27,0),far=(19,0),plume=(-1,0)),
    fr(bob=5,lean=1,hand=(17,31),ang=-160,near=(29,0),far=(17,0),sh=(0,-4),cape=((15,32),(11,33))),
    hang(body=(15,25),near=(28,31),far=(29,31),nf=(24,37),ff=(25,34),cape=(9,33),plume=(-1,-2)),
    hang(body=(14,25),near=(28,24),far=(29,24),nf=(21,37),ff=(24,35),cape=(8,31),plume=(-1,-3))],[80]*4,note='Walking to an edge: crouch, back over it, lower to a hang.')
add('hang_to_climb',[hang(near=(27,22),nf=(23,37),ff=(25,34)),C(body=(14,26),near=(26,23),far=(27,19),nf=(25,36),ff=(25,33),tilt=-.1)],[70,70],note='Edge hang to wall climb. Played backwards it is climb to edge hang.')
add('pull_up',[hang(body=(14,24),nf=(24,36),ff=(25,33)),hang(body=(15,22),near=(28,27),far=(29,27),nf=(24,35),ff=(25,32),cape=(10,34)),
    fr(bob=5,lean=1,hand=(17,31),ang=-160,near=(29,0),far=(17,0),sh=(0,-4),cape=((15,32),(11,33))),fr(bob=2,hand=(17,30))],[60]*4,note='Hang to standing on top, 0.24 s like the game now.')

# creeping: weight forward, shield tucked, blade held low ahead, feet lifted high and placed
def creep(**k): return fr(**{**dict(bob=1,lean=5,hand=(33,30),ang=20,sh=(-7,-1),cape=((14,29),(8,29)),plume=(-1,-1)),**k})
add('sneak',[creep(near=(34,0),far=(16,0)),creep(bob=2,near=(30,0),far=(18,4)),creep(near=(23,0),far=(27,5),plume=(-2,0)),
    creep(near=(17,0),far=(33,0)),creep(bob=2,near=(19,4),far=(29,0)),creep(near=(28,5),far=(22,0),plume=(-2,0))],[150]*6,True,note='Walk button held: a low creep.')
add('sneak_idle',[creep(near=(32,0),far=(17,0)),creep(bob=2,near=(32,0),far=(17,0),plume=(-2,0))],[420,420],True,note='Crouched and still.')
add('collapse',[side(bob=1,lean=-5,hand=(15,26),ang=-165,sh=(3,-8),near=(29,3),far=(14,0),cape=((17,33),(14,35)),plume=(3,1)),
    prone(lift=5,hand=(33,19),shield=(32,13),knee=(39,24),foot=(47,27),flung=True),
    prone(),prone(knee=(41,28),foot=(48,35)),
    side(bob=6,lean=-1,hand=(17,32),ang=176,sh=(3,-5),near=(30,0),far=(14,0),cape=((17,34),(11,35)),plume=(0,3)),
    side(bob=2,hand=(17,30),ang=-140,sh=(1,-3),near=(27,0),far=(19,0))],[80,100,380,380,220,140],
    fx={0:lambda im:spark(im,42,16,5,False),
        2:lambda im:(bits(im,[(x,35,'d') for x in (3,5,48,51,54,56)]+[(6,31,'d'),(52,31,'d'),(2,28,'d'),(55,28,'d'),(49,26,'d')])),
        3:lambda im:bits(im,[(x,34,'d') for x in (1,50,57)]+[(54,32,'d'),(4,30,'d')])},note='Guard crushed: slammed flat, shield dragged wide, open until back up.')
add('slam_start',[fr(bob=1,lean=1,hand=(34,16),ang=60,near=(29,5),far=(19,7),sh=(-9,-1),cape=((13,27),(7,23)),plume=(-1,1)),
    fr(bob=0,lean=2,hand=(37,18),ang=88,near=(28,7),far=(19,8),sh=(-10,-1),cape=((13,24),(8,18)),plume=(-2,2))],[60,60],note='Blade turned point down.')
add('slam_fall',[fr(bob=1,lean=3,hand=(37,19),ang=90,near=(27,6),far=(17,8),sh=(-10,-1),cape=((15,19),(12,9)),plume=(-3,-3)),
    fr(bob=1,lean=3,hand=(37,19),ang=90,near=(27,6),far=(17,8),sh=(-10,-1),cape=((14,19),(10,10)),plume=(-2,-4))],[70,70],True,note='Falling point first, cloak streaming up.')
add('slam_land',[fr(bob=6,lean=4,hand=(39,21),ang=88,near=(33,0),far=(14,0),sh=(-10,-4),cape=((13,25),(6,20)),plume=(-2,-2)),
    fr(bob=6,lean=4,hand=(39,21),ang=88,near=(33,0),far=(14,0),sh=(-10,-4),cape=((13,32),(7,34)),plume=(-1,2)),
    fr(bob=2,lean=1,hand=(30,27),ang=40,near=(29,0),far=(19,0),sh=(-3,0))],[80,120,100],
    fx={0:lambda im:(spark(im,39,33,5),bits(im,[(x,35,'d') for x in (25,27,29,45,47,50,53)]+[(46,32,'d'),(28,32,'d'),(51,30,'d'),(23,33,'d')])),
        1:lambda im:bits(im,[(x,34,'d') for x in (22,25,48,52,55)]+[(20,32,'d'),(54,31,'d')])},note='Impact: dust both ways.')

# ---------- charged attack: the blade held back, white hot once it is full ----------
WHITE={}   # name -> per frame, the blade pixels that show
def hot(name,poses,ms,loop,note,white=True):
    """A move whose blade glows. Its "_glow" twin holds only the blade, for the game to draw unlit on top."""
    frames=[fr(**k) for k in poses]; WHITE[name]=[]
    for f,k in zip(frames,poses):
        turned=fr(**{**k,'ang':k['ang']+180,'smear':None}); (hx,hy),a=k['hand'],math.radians(k['ang']); c,s=math.cos(a),math.sin(a)
        at=lambda n:(round(hx+c*n),round(hy+s*n))
        near={(x+i,y+j) for x,y in line(at(3),at(13),'H',2) for i in (0,1) for j in (0,1)}|{at(13)}
        if k.get('smear'): near|={(x,y) for x in range(W) for y in range(36) if f.getpixel((x,y))!=fr(**{**k,'smear':None}).getpixel((x,y))}
        WHITE[name].append({q for q in near if 0<=q[0]<W and 0<=q[1]<H and f.getpixel(q)!=turned.getpixel(q) and f.getpixel(q)[3]==255})
    add(name,frames,ms,loop,{i:(lambda im,i=i:whiten(im,WHITE[name][i])) for i in range(len(frames))} if white else None,note)
def whiten(im,blade):
    for q in blade: im.putpixel(q,(255,255,255,255))
def glow(blade):
    im=Image.new('RGBA',(W,H))
    for x,y in blade:
        for i,j in ((1,0),(-1,0),(0,1),(0,-1)):
            if 0<=x+i<W and 0<=y+j<H: im.putpixel((x+i,y+j),(206,226,255,130))
    whiten(im,blade); return im
wind=lambda **k: {**dict(bob=2,lean=-3,near=(29,0),far=(17,0),hand=(13,23),ang=-122,cape=((17,33),(14,35)),plume=(1,1)),**k}
HOLD=[wind(),wind(bob=3,hand=(13,24),ang=-120)]
STEP=[wind(near=(29,0),far=(18,0)),wind(bob=1,near=(25,0),far=(21,2),hand=(13,22)),wind(near=(20,0),far=(27,0)),wind(bob=1,near=(22,2),far=(24,0),hand=(13,22))]
hot('charge',HOLD,[160,160],True,'Attack held: blade drawn back over the shoulder. The game tints its glow.',False)
hot('charge_walk',STEP,[170]*4,True,'Creeping forward with the blade held back.',False)
hot('charge_full',HOLD,[90,90],True,'Fully charged: white blade, shaking with the strain.')
hot('charge_full_walk',STEP,[170]*4,True,'Fully charged, on the move.')
hot('charge_swing',[wind(lean=-1,ang=-105),
    dict(bob=-1,lean=5,near=(34,0),far=(16,0),hand=(37,24),ang=-8,cape=((12,27),(4,25)),sh=(-6,2),smear=(-150,-8),plume=(-2,-1)),
    dict(bob=4,lean=6,near=(35,0),far=(15,0),hand=(37,30),ang=28,cape=((14,29),(5,25)),sh=(-8,-3),smear=(-80,28),plume=(-2,0)),
    dict(bob=2,lean=3,near=(30,0),far=(19,0),hand=(34,31),ang=-6,cape=((15,32),(10,34)),sh=(-4,0))],[40,70,160,260],False,'The charged blow.')

def run(**k): return fr(**{**dict(lean=5,hand=(15,27),ang=-165,sh=(-3,0),plume=(-2,-1)),**k})
add('sprint',[run(bob=2,near=(36,0),far=(13,3),cape=((13,29),(4,26))),run(bob=1,near=(30,0),far=(18,6),cape=((13,28),(3,26)),hand=(16,28)),
    run(bob=-1,near=(20,3),far=(30,5),cape=((13,26),(4,23)),hand=(17,26)),run(bob=2,near=(14,3),far=(36,0),cape=((13,29),(4,27))),
    run(bob=1,near=(19,6),far=(30,0),cape=((13,28),(3,27)),hand=(16,28)),run(bob=-1,near=(30,5),far=(20,3),cape=((13,26),(4,24)),hand=(17,26))],[70]*6,True,note='Sprint held: flat out, cloak streaming.')

def build():
    """[(name, finished frames, ms, loop)] in sheet order."""
    out=[]
    for name,(frames,ms,loop,fx,note) in R.items():
        row=Image.new('RGBA',(W*len(frames),H))
        for c,f in enumerate(frames): row.paste(rig.rim(f),(c*W,0))
        row=ink_sheet(row,W,H); done=[]
        for c in range(len(frames)):
            f=row.crop((c*W,0,c*W+W,H))
            solid=f.getchannel('A').point(lambda a:255 if a==255 else 0).getbbox()
            if solid[0]==0 or solid[1]==0 or solid[2]==W or solid[3]==H: print('edge touch',name,c)
            if c in fx: fx[c](f)
            done.append(f)
        out.append((name,done,ms,loop))
        if name in WHITE: out.append((name+'_glow',[glow(b) for b in WHITE[name]],ms,loop))
    return out

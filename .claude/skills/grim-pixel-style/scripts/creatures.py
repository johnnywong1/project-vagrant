"""Beasts and monsters. All face right; rows are idle, move, attack."""
import math, lib
from lib import put, line, poly, art, P, RAMPS
from rig import joined
from enemies import size, edge

def dot(im,color,*pts):
    for x,y in pts:
        if 0<=x<im.width and 0<=y<im.height: im.putpixel((x,y),color)
INK=(20,15,17,255); AMBER=(242,200,90,255); RED=(232,88,52,255); TEAL=(158,240,200,255); FANG=(224,214,180,255)
def shift(pts,dx,dy): return [(x+dx,y+dy) for x,y in pts]

# ---------------- wolf: high shoulders, low head, dog-jointed legs ----------------
WOLF_HEAD='''..pP...........
..pPP....Ph....
..pPPp..PPh....
..pPPPpPPhh....
.pPPPPPPPhhh...
pPPPPPPPPPkkh..
pPPPPPPhhhhkkh.
ppPPPPhhhhhhhhhh
.ppPPPPhhhhhhhkk
..ppPPPkkkkkkkkk
...pppPPk.......'''
WOLF_JAW='''PPk.........
.pPPPPPPPPP.
..ppppPPPP..'''
def wolf(bob=0,dx=0,head=(0,0),jaw=0,fore=(0,0),hind=(0,0),fore2=(0,0),hind2=(0,0),tail=0):
    im=size(64,44); ux,uy=dx+2,bob+3; lib.ORIGIN[:]=[ux,uy]; hx,hy=ux+head[0],uy+head[1]
    def back_leg(x,off,c,c2):
        fx,l=x+off[0],37-off[1]; hip=(x+2+ux,24+uy); knee=((hip[0]+fx)//2+5,(hip[1]+l)//2); hock=(fx-3,l-4)
        put(im,{**line(hip,knee,c,5),**line(knee,hock,c,3),**line(hock,(fx,l),c2,2),(fx+1,l):c2,(fx+2,l):c2,(fx+3,l):'O'})
    def front_leg(x,off,c,c2):
        fx,l=x+off[0],37-off[1]; sh=(x+ux,24+uy); el=((sh[0]+fx)//2-2,(sh[1]+l)//2+1)
        put(im,{**line(sh,el,c,5),**line(el,(fx,l-1),c2,3),(fx,l):c2,(fx+1,l):c2,(fx+2,l):c2,(fx+3,l):'O'})
    back_leg(19,hind2,'p','p'); front_leg(37,fore2,'p','p')
    t=tail
    put(im,poly(shift([(15,20),(9,18+t),(3,20+t*2),(0,27+t*2),(4,26+t),(3,30+t),(8,26+t),(10,28),(16,25)],ux,uy),'P'))
    body=poly(shift([(13,21),(19,18),(26,18),(31,12),(36,13),(42,17),(43,24),(39,30),(33,31),(28,27),(22,25),(16,28),(12,25)],ux,uy),'P')
    put(im,body)
    put(im,poly(shift([(26,19),(28,13),(29,16),(31,9),(33,14),(36,9),(37,14),(41,12),(40,18),(44,19),(39,22),(40,27),(36,24),(34,28),(32,22),(29,23)],ux,uy),'p'))
    dot(im,INK,*shift([(19,24),(20,23),(21,22),(34,27),(35,28)],ux,uy))
    back_leg(14,hind,'P','h'); front_leg(33,fore,'P','h')
    if jaw:
        put(im,poly(shift([(42,27),(54,27),(50,29+jaw),(43,28+jaw)],hx,hy),'r'))
    put(im,art(WOLF_JAW,42+hx,27+hy+jaw))
    skull=art(WOLF_HEAD,39+hx,17+hy); put(im,skull); joined(skull,body,'wolf',8)
    dot(im,AMBER,(49+hx,22+hy),(50+hx,23+hy))
    for x in (47,49,51,53): dot(im,FANG,(x+hx,27+hy))
    if jaw:
        dot(im,FANG,(52+hx,28+hy),(48+hx,26+hy+jaw),(51+hx,26+hy+jaw))
    return edge(im)

# ---------------- snapping turtle: spiked mossy shell, beaked head ----------------
TURTLE_HEAD='''....vVVVG....
..vvVVVVGGG..
.vVVVkkkVGGG.
vVVVVVkkVOOQ.
vVVVVVVVVOOOQQ
vVVVVVVVOOOOQQ
vvVVkkkkkkkkQ.
.vvVVoOoOOkk..
..vvvvVVV.....'''
def turtle(bob=0,dx=0,neck=0,drop=0,jaw=0,legs=(0,0,0,0)):
    im=size(76,44); ux,uy=dx+4,bob; lib.ORIGIN[:]=[ux,uy]
    def leg(x,off,c,d):
        fx=x+off; lift=2 if off>1 else 0
        put(im,poly([(x+ux-3,29+uy),(x+ux+4,29+uy),(fx+4,39-lift),(fx-3,39-lift)],c)); dot(im,FANG,(fx+1,39-lift),(fx+3,39-lift))
    leg(18,legs[1],'v','v'); leg(36,legs[3],'v','v')
    put(im,poly(shift([(9,29),(2,33),(10,33)],ux,uy),'v'))
    nx,ny=40+ux+neck,26+uy+drop
    nk={**line((36+ux,28+uy),(nx+2,ny+2),'v',7),**line((38+ux,27+uy),(nx+2,ny),'V',3)}
    put(im,nk)
    if jaw:
        put(im,poly([(nx+4,ny+4),(nx+15,ny+3),(nx+12,ny+5+jaw),(nx+4,ny+6+jaw)],'r'))
        put(im,art('vVOOOOOOQ\n.vvvVVVV.',nx+3,ny+5+jaw))
    skull=art(TURTLE_HEAD,nx,ny-3); put(im,skull); joined(skull,nk,'turtle',8)
    dot(im,AMBER,(nx+6,ny-1),(nx+7,ny-1))
    shell=poly(shift([(8,30),(9,22),(14,15),(22,11),(31,12),(38,17),(42,25),(42,30),(36,32),(14,32)],ux,uy),'L')
    put(im,shell)
    for plate,c in (([(13,21),(18,16),(24,17),(23,24),(16,26)],'w'),([(25,16),(31,15),(36,19),(33,25),(26,24)],'w'),([(18,27),(24,26),(30,27),(28,30),(20,30)],'w'),([(33,27),(38,22),(40,28),(35,30)],'w')):
        put(im,poly(shift(plate,ux,uy),c))
    for bx,by,tx,ty in ((12,18,6,11),(20,13,18,4),(29,12,31,3),(37,17,44,11)):
        put(im,poly(shift([(bx-2,by+1),(tx,ty),(bx+3,by)],ux,uy),'O'))
    put(im,{**line((8+ux,30+uy),(42+ux,30+uy),'o',3)})
    for x in range(11,42,5): dot(im,INK,(x+ux,30+uy),(x+ux,31+uy))
    for x,y in ((15,17),(16,17),(17,16),(27,13),(28,13),(29,14),(36,19),(11,25),(12,24)): dot(im,RAMPS['moss'][4],(x+ux,y+uy))
    leg(14,legs[0],'V','V'); leg(32,legs[2],'V','V')
    return edge(im)

# ---------------- bat: big ears, ragged finger wings ----------------
def bat(y=18,dx=0,flap=0,jaw=0):
    im=size(64,48); cx=32+dx; lib.ORIGIN[:]=[dx,y]
    tip={0:-15,1:-5,2:9,3:-3}[flap]
    def wing(s,c,d,reach):
        sx,sy=cx+s*3,y
        elbow=(cx+s*11,y+tip//2-4); end=(cx+s*reach,y+tip)
        pts=[(sx,sy-2),elbow,end,(cx+s*(reach-5),y+tip//2+5),(cx+s*(reach-8),y+tip//3+2),(cx+s*(reach-12),y+9),(cx+s*8,y+5),(cx+s*3,y+6)]
        put(im,poly(pts,c))
        for a,b in ((sx,sy-2),elbow),(elbow,end),(elbow,(cx+s*(reach-8),y+tip//3+2)),(elbow,(cx+s*(reach-12),y+9)): put(im,line(a,b,d,1)) if False else [dot(im,RAMPS['bone'][1],q) for q in line(a,b,d)]
        dot(im,FANG,(elbow[0],elbow[1]-1))
    wing(-1,'F','p',26); wing(1,'f','p',22)
    body=art('''..pPPPPp..
.pPPPPhhh.
pPPPPPhhhh
pPPPPPPhhh
pPPPPPPPhh
.pPPPPPPP.
..ppPPPP..
...pp.pp..''',cx-5,y-1)
    put(im,body)
    head=art('''.pP......Ph.
.pfP....Pfh.
.pffP..Pffh.
.pPfPPPPfhh.
pPPPPPPPPhhh
pPPkkPPPkkhh
pPPPkePPkehh
.pPPPPPffhh.
..pPkkkkkk..''',cx-4,y-9)
    put(im,head); joined(head,body,'bat',8)
    dot(im,RED,(cx+1,y-3),(cx+5,y-3))
    if jaw: put(im,art('rrrrr\nrrrr.\n.pPp.',cx,y))
    dot(im,FANG,(cx+1,y),(cx+4,y),*([(cx+1,y+jaw),(cx+3,y+jaw)] if jaw else []))
    return edge(im)

# ---------------- flying eye: veined eyeball, fleshy lid, trailing nerves ----------------
def flying_eye(y=20,dx=0,phase=0,lid=0,glare=0,beam=0):
    im=size(80,48); cx=34+dx; lib.ORIGIN[:]=[dx,y]
    w=[0,2,0,-2]
    for i,(oy,ln) in enumerate(((-3,19),(2,23),(7,17))):
        o=w[(phase+i)%4]
        put(im,{**line((cx-8,y+oy),(cx-13,y+oy+2+o),'F',4),**line((cx-13,y+oy+2+o),(cx-ln,y+oy+1-o),'f',2),**line((cx-ln,y+oy+1-o),(cx-ln-4,y+oy+3+o),'f',1)})
    flap=[-7,-2,5,-2][phase%4]
    put(im,poly([(cx-5,y-9),(cx-12,y-13+flap),(cx-22,y-11+flap),(cx-17,y-11+flap//2),(cx-19,y-7+flap//2),(cx-11,y-6)],'N'))
    ball=poly([(cx-11,y-5),(cx-6,y-11),(cx+3,y-12),(cx+10,y-7),(cx+12,y+1),(cx+8,y+9),(cx,y+12),(cx-8,y+8),(cx-12,y+2)],'O')
    put(im,ball)
    for a,b in (((cx-11,y),(cx-5,y+2)),((cx-5,y+2),(cx-2,y+5)),((cx-8,y+7),(cx-3,y+8)),((cx-5,y+2),(cx-1,y+1))):
        dot(im,(150,48,44,255),*line(a,b,'r').keys())
    ix=cx+5
    put(im,art('..rRRr..\n.rRqqRr.\nrRqqqqRr\nrRqqqqRr\nrRqqqqRr\n.rRqqRr.\n..rRRr..',ix-3,y-3))
    pw=1 if not glare else 2
    for py in range(y-2,y+3): dot(im,INK,*[(ix+1+i,py) for i in range(pw)])
    dot(im,AMBER,(ix-1,y-1)); dot(im,(255,240,200,255),(ix+3,y-2),(ix+4,y-2))
    top=poly([(cx-12,y-4),(cx-7,y-12),(cx+3,y-13),(cx+11,y-8),(cx+12,y-5+lid),(cx+3,y-7+lid),(cx-5,y-6+lid)],'F')
    put(im,top); joined(top,ball,'flying eye lid',8)
    put(im,poly([(cx-9,y+8),(cx-1,y+10),(cx+7,y+8-lid//2),(cx+2,y+13),(cx-5,y+12)],'f'))
    for x,h in ((-6,3),(-1,4),(4,3)): put(im,line((cx+x,y-12),(cx+x-2,y-12-h),'f',2))
    if beam:
        for x in range(cx+13,cx+13+beam):
            dot(im,(255,240,200,255),(x,y),(x,y+1)); dot(im,RED,(x,y-1),(x,y+2))
            if x%3==0: dot(im,RED,(x,y-3 if x%2 else y+4))
    return edge(im)

# ---------------- deep one: hunched brute, tentacle beard, claws, torn wings ----------------
def deep_one(bob=0,dx=0,phase=0,arm=(0,0),arm2=(0,0),wing=0,flare=0,feet=(0,0)):
    im=size(100,76); ux,uy=dx+10,bob+8; lib.ORIGIN[:]=[ux,uy]; w=[0,2,0,-2]
    S=lambda pts: shift(pts,ux,uy)
    def wing_(base,spread,c,bone):
        bx,by=base[0]+ux,base[1]+uy
        elbow=(bx-9-spread,by-17-wing); end=(bx-27-spread,by-14-wing*2)
        put(im,poly([(bx,by),elbow,end,(bx-22-spread,by-6-wing),(bx-25-spread,by+5),(bx-17,by),(bx-17,by+12),(bx-9,by+6),(bx-5,by+14),(bx,by+9)],c))
        for a,b in (((bx,by),elbow),(elbow,end),(elbow,(bx-25-spread,by+5)),(elbow,(bx-17,by+12))): put(im,line(a,b,bone,2))
        put(im,poly([(elbow[0]-1,elbow[1]),(elbow[0]+1,elbow[1]-5),(elbow[0]+3,elbow[1]+1)],'O'))
    wing_((36,27),6,'z','n')
    def claw(sh,el,hand,c,c2):
        put(im,{**line(sh,el,c,8),**line(el,hand,c2,6)})
        put(im,art('.FFF.\nFFFFF\nFFFFF\n.FFF.',hand[0]-2,hand[1]-2))
        for k,(ex,ey) in enumerate(((5,-1),(6,3),(3,6))):
            put(im,{**line((hand[0]+1,hand[1]+k-1),(hand[0]+ex,hand[1]+ey),'f',2),(hand[0]+ex+1,hand[1]+ey+1):'O',(hand[0]+ex+1,hand[1]+ey+2):'O'})
    def leg(x,off,c,c2):
        fx=x+off+ux
        put(im,{**line((x+ux,47+uy),(fx+4,59),c,9),**line((fx+4,59),(fx,65),c2,6)})
        put(im,poly([(fx-4,64),(fx+4,63),(fx+10,67),(fx-4,67)],c2)); dot(im,FANG,(fx+9,67),(fx+6,67),(fx+3,67))
    leg(31,feet[1],'f','f')
    claw((42+ux,32+uy),(52+ux+arm2[0]//2,40+uy+arm2[1]//2),(55+ux+arm2[0],47+uy+arm2[1]),'f','f')
    body=poly(S([(22,40),(24,28),(33,21),(46,23),(52,32),(49,44),(43,51),(29,51),(23,47)]),'F')
    put(im,body)
    for a,b in (((33,37),(43,35)),((32,41),(43,40)),((33,45),(41,44)),((26,30),(29,36))):
        dot(im,INK,*line((a[0]+ux,a[1]+uy),(b[0]+ux,b[1]+uy),'k').keys())
    for x,y in ((23,37),(24,31),(28,26)): put(im,poly(S([(x,y+2),(x-6,y-3),(x+3,y-2)]),'o'))
    leg(39,feet[0],'F','F')
    head=poly(S([(36,24),(34,13),(38,5),(47,1),(57,3),(63,10),(64,19),(60,25),(52,28),(43,28)]),'F')
    put(im,head); joined(head,body,'deep one',8)
    for a,b in (((40,8),(45,13)),((45,13),(43,19)),((50,4),(52,9))):
        dot(im,INK,*line((a[0]+ux,a[1]+uy),(b[0]+ux,b[1]+uy),'k').keys())
    put(im,poly(S([(48,14),(57,13),(65,17),(62,19),(55,17),(49,18)]),'f'))
    for x,y,big in ((53,19,1),(60,20,1),(47,21,0)):
        dot(im,INK,*S([(x-1,y-1),(x,y-1),(x+1,y-1),(x-1,y),(x+2,y),(x-1,y+1),(x,y+1),(x+1,y+1)]))
        dot(im,TEAL,*S([(x,y),(x+1,y)] if big else [(x,y)]))
    for i,(x,y,ln,c) in enumerate(((45,25,17,'f'),(50,26,23,'F'),(55,25,26,'y'),(60,23,20,'F'),(63,20,14,'f'))):
        a,b=w[(phase+i)%4],w[(phase+i+1)%4]
        p0=(x+ux,y+uy); p1=(x+ux+a+flare,y+uy+ln//3); p2=(x+ux-a+flare*2,y+uy+ln*2//3-flare//2); p3=(x+ux+b+flare*3+2,y+uy+ln-flare)
        put(im,{**line(p0,p1,c,5),**line(p1,p2,c,4),**line(p2,p3,c,2),(p3[0]+1,p3[1]-1):c})
        for q in (p1,p2): dot(im,RAMPS['bone'][2],(q[0]+1,q[1]))
    claw((33+ux,30+uy),(29+ux+arm[0]//2,43+uy+arm[1]//2),(37+ux+arm[0],49+uy+arm[1]),'F','F')
    return edge(im)

def build(n):
    if n=='wolf':
        idle=[wolf(),wolf(bob=1,tail=0),wolf(bob=1,head=(0,1),tail=1),wolf(tail=1)]
        move=[wolf(bob=1,fore=(8,0),hind=(-7,0),fore2=(-5,1),hind2=(5,2),tail=-1),wolf(bob=-2,fore=(2,0),hind=(-2,4),fore2=(3,5),hind2=(0,0),tail=-2),
              wolf(bob=1,fore=(-6,1),hind=(6,1),fore2=(7,0),hind2=(-6,0),tail=0),wolf(bob=-2,fore=(2,5),hind=(1,0),fore2=(-2,0),hind2=(-2,4),tail=-1)]
        atk=[wolf(bob=4,dx=-4,head=(-2,1),fore=(5,0),hind=(2,0),fore2=(6,0),hind2=(3,0),tail=-4),
             wolf(bob=-6,dx=0,head=(1,-2),jaw=5,fore=(7,9),hind=(-8,2),fore2=(4,11),hind2=(-7,4),tail=1),
             wolf(bob=2,dx=3,head=(1,2),jaw=1,fore=(5,0),hind=(-4,3),fore2=(6,0),hind2=(-6,1),tail=-1),
             wolf(bob=2,dx=1,head=(0,1),fore=(2,0),fore2=(2,0))]
    elif n=='turtle':
        idle=[turtle(),turtle(bob=1),turtle(bob=1,drop=1),turtle(drop=1)]
        move=[turtle(legs=(4,-3,-3,4),neck=1),turtle(bob=-1,legs=(1,0,0,1)),turtle(legs=(-3,4,4,-3),neck=1),turtle(bob=-1,legs=(0,1,1,0))]
        atk=[turtle(bob=1,dx=-2,neck=-9,drop=2),turtle(dx=1,neck=7,drop=-4,jaw=5,legs=(-2,-2,2,2)),turtle(bob=1,dx=2,neck=8,drop=2,legs=(-2,-2,3,3)),turtle(neck=2)]
    elif n=='bat':
        idle=[bat(19,flap=0),bat(20,flap=1),bat(22,flap=2),bat(20,flap=3)]
        move=[bat(19,1,0),bat(21,2,1),bat(23,1,2),bat(21,0,3)]
        atk=[bat(17,-4,0),bat(24,3,0,4),bat(29,5,2,2),bat(22,1,3)]
    elif n=='flying_eye':
        idle=[flying_eye(22+[0,1,2,1][i],phase=i) for i in range(4)]
        move=[flying_eye(22+[1,-1,1,-1][i],dx=2,phase=i) for i in range(4)]
        atk=[flying_eye(24,-3,0,lid=6),flying_eye(23,-3,1,lid=-1,glare=1,beam=3),flying_eye(23,-4,2,glare=1,beam=34),flying_eye(22,-1,3,lid=3)]
    else:
        idle=[deep_one(),deep_one(bob=1,phase=1),deep_one(bob=1,phase=2,wing=1,arm2=(0,1)),deep_one(phase=3,wing=1)]
        move=[deep_one(bob=1,phase=0,feet=(6,-5),arm=(-4,0),arm2=(4,-2)),deep_one(bob=-1,phase=1,feet=(1,1)),
              deep_one(bob=1,phase=2,feet=(-5,6),arm=(4,-2),arm2=(-4,0)),deep_one(bob=-1,phase=3,feet=(1,1))]
        atk=[deep_one(bob=3,dx=-4,arm=(-14,-20),arm2=(-4,-28),wing=6,feet=(3,-3)),
             deep_one(bob=-2,dx=1,phase=1,arm=(6,-24),arm2=(12,-30),wing=8,flare=2,feet=(6,-4)),
             deep_one(bob=4,dx=3,phase=2,arm=(16,3),arm2=(17,6),wing=-2,flare=3,feet=(7,-5)),
             deep_one(bob=2,dx=2,phase=3,arm=(6,1),arm2=(5,2))]
    return [idle,move,atk]

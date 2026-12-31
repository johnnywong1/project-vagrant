"""Enemies built the same way as the heroes: same shading, outline, rim, heavy low poses."""
import math, lib
from rig import *
from rig import joined, rim, up, OUT, SPEC, anims

GOBLIN='''..........rrq....
.......rRRRqqq...
......rRRRRRRqq..
VG...vVVVVVVVVG..
.VGGvVVVVVVVVGGG.
..vVGvVVVVkkVVkGG
...vvvVVVkeeVkeGGG
....vvVVVVVVVVGGGGG
....vvvVVkkkkkkGG.
.....vvVVkOVOVOk..
......vvVVVVVVv...
........vvvv......'''
def size(w,h): lib.W,lib.H=w,h; return Image.new('RGBA',(w,h))
def edge(im):
    out=im.copy(); a=im.load(); w,h=im.size
    for y in range(h):
        for x in range(w):
            if not a[x,y][3] and any(0<=p<w and 0<=q<h and a[p,q][3] for p,q in ((x+1,y),(x-1,y),(x,y+1),(x,y-1))): out.putpixel((x,y),(96,86,92,150))
    return out

# ---- goblin and hobgoblin: turned three-quarter view, weapon in the front hand ----
def polar(o,ang):
    r=math.radians(ang); c,sn=math.cos(r),math.sin(r)
    return lambda n,k=0:(round(o[0]+c*n-sn*k),round(o[1]+sn*n+c*k))
def trail(im,center,radius,a0,a1,width,floor):
    """Swing arc from angle a0 (tail, thin) to a1 (at the blade, thick)."""
    steps=abs(a1-a0)
    for j in range(steps+1):
        ang=math.radians(a0+(a1-a0)*j/steps); t=j/steps
        for k in range(max(1,round(width*t))):
            x=round(center[0]+(radius-k)*math.cos(ang)); y=round(center[1]+(radius-k)*math.sin(ang))
            if 0<=x<im.width and 0<=y<floor: im.putpixel((x,y),P['BHMm'[min(3,k)]])

def goblin(bob=0,lean=0,left=(20,0),right=(30,0),hand=(35,30),ang=18,off=(17,30),swing=None):
    im=size(56,40); ux,uy=lean,bob; lib.ORIGIN[:]=[ux,uy]
    def arm(sh,el,fist,c1,c2):
        put(im,{**line(sh,el,c1,3),**line(el,fist,c2,3)})
    fist=art('.VG.\nVGGG\nvVVG\n.vv.',0,0)
    arm((21+ux,26+uy),((21+ux+off[0])//2-2,(26+uy+off[1])//2+1),off,'v','v'); put(im,{(x+off[0]-1,y+off[1]-1):c for (x,y),c in fist.items()})
    for hip,f,c in (((22,30),left,'v'),((28,30),right,'V')):
        fx,l=f; fy=35-l; knee=((hip[0]+ux+fx)//2+(-2 if hip[0]<25 else 2),(hip[1]+uy+fy)//2)
        put(im,{**line((hip[0]+ux,hip[1]+uy),knee,c,3),**line(knee,(fx,fy-1),c,2)})
        put(im,art('.VVv.\nvVVGG' if c=='V' else '.vv..\nvvvVV',fx-1,fy-1))
    body=poly([(20+ux,25+uy),(23+ux,23+uy),(30+ux,23+uy),(33+ux,26+uy),(30+ux,31+uy),(22+ux,31+uy)],'w')
    put(im,body)
    put(im,{**line((21+ux,25+uy),(30+ux,31+uy),'l',1),**line((22+ux,30+uy),(30+ux,30+uy),'l',2),(27+ux,30+uy):'g'})
    put(im,poly([(22+ux,31+uy),(30+ux,31+uy),(28+ux,34+uy),(26+ux,32+uy),(24+ux,34+uy)],'r'))
    head=art(GOBLIN,18+ux,12+uy); put(im,head); joined(head,body,'goblin',5)
    if swing: trail(im,(29+ux,27+uy),15,swing[0],swing[1],4,36)
    at=polar(hand,ang)
    put(im,{**line(at(2),at(8),'M',3),**line(at(2,-1),at(10,-1),'H'),at(11):'B',at(10):'H'})   # blade
    put(im,{**line(at(1,-3),at(1,3),'g',1)})                                               # crossguard
    put(im,{**line(at(-1),at(-4),'L',2),at(-5):'g'})                                        # grip and pommel
    arm((31+ux,26+uy),((31+ux+hand[0])//2+1,(26+uy+hand[1])//2+2),hand,'V','V')
    put(im,{(x+hand[0]-2,y+hand[1]-1):c for (x,y),c in fist.items()})
    put(im,art('.VG.\nVVGG\nvVVv',29+ux,24+uy))
    return edge(im)

def hob(bob=0,lean=0,left=(26,0),right=(45,0),fist=(56,39),ang=-68,off=(19,43),swing=None,behind=False):
    im=size(80,60); ux,uy=lean,bob; lib.ORIGIN[:]=[ux,uy]
    def arm(sh,el,hand,c):
        put(im,{**line(sh,el,c,7),**line(el,hand,c,5)})
    def club():
        at=polar(fist,ang)
        put(im,poly([at(-7,-1),at(-7,1),at(8,3),at(18,5),at(21,3),at(21,-3),at(18,-5),at(8,-3)],'w'))
        put(im,{**line(at(-8,-2),at(-8,2),'L',2)})                       # butt of the handle, below the fist
        put(im,poly([at(12,-4),at(14,-5),at(14,5),at(12,4)],'m'))         # iron band
        for n,k in ((17,-7),(21,-5),(23,0),(21,5),(17,7)):
            put(im,{at(n,k):'H',at(n-1 if n>20 else n,k*5//7):'M',at(n,k*6//7):'M'})
        for n,k in ((17,-1),(19,2),(10,1)): put(im,{at(n,k):'H'})
    arm((25+ux,28+uy),(18+ux,35+uy),off,'v')
    put(im,art('.vVVv.\nvVVVVv\nvkvkVv\nvVVVv.\n.vvv..',off[0]-3,off[1]-2))
    for hip,f,c,boot in (((30,42),left,'v','l'),((40,42),right,'V','L')):
        fx,l=f; fy=55-l; knee=((hip[0]+ux+fx)//2+(-3 if hip[0]<35 else 3),(hip[1]+uy+fy)//2)
        put(im,{**line((hip[0]+ux,hip[1]+uy),knee,c,7),**line(knee,(fx,fy-2),c,6)})
        put(im,art('.LwwwW...\nlLLwwwwW.\nlllLLLLLL',fx-3,fy-2),keep='lLwW')
    if behind: club()
    body=poly([(20+ux,27+uy),(28+ux,21+uy),(43+ux,21+uy),(50+ux,27+uy),(46+ux,38+uy),(43+ux,45+uy),(27+ux,45+uy),(23+ux,37+uy)],'V')
    put(im,body)
    put(im,{**line((36+ux,30+uy),(47+ux,30+uy),'v',1),**line((40+ux,30+uy),(39+ux,39+uy),'v',1)})   # chest turned to the right
    put(im,{**line((24+ux,26+uy),(43+ux,42+uy),'L',4),(32+ux,32+uy):'g',(33+ux,33+uy):'g'})          # shoulder strap
    put(im,poly([(27+ux,43+uy),(44+ux,43+uy),(43+ux,50+uy),(40+ux,47+uy),(36+ux,52+uy),(33+ux,47+uy),(29+ux,50+uy)],'L'))
    put(im,{**line((27+ux,43+uy),(44+ux,43+uy),'l',3),(38+ux,43+uy):'g',(39+ux,43+uy):'g',(38+ux,44+uy):'g'})
    put(im,art("""...mMHHH...
.dmMMMHHHH.
dmmMgMMMMHH
dmmmMMMMMMM
.dmmmmmMMM.
..dd.dd.d..""",18+ux,22+uy))
    head=art(""".......mMMHHH.......
.....dmMMMMMHHO.....
....dmmMMMMMMMOQ....
GG..dmmmmmmmmmmOQ...
.VGGvVVVVVVVVVVGG...
..vVVGVVVVkkkVVkkG..
...vvvVVVVkeeVVkeGG.
....vvVVVVVVVVVGGGGG
....vvVVVVVVVVVVGGGG
....vvVVVkkkkkkkkGG.
.....vvVVkOVVVVOk...
......vvVVVVVVVv....""",29+ux,9+uy)
    put(im,head); joined(head,body,'hobgoblin',8)
    if swing: trail(im,(46+ux,30+uy),27,swing[0],swing[1],5,56)
    if not behind: club()
    arm((47+ux,28+uy),((47+ux+fist[0])//2+2,(28+uy+fist[1])//2+4),fist,'V')
    put(im,art('..VGG..\n.VVGGG.\nvVkkkGG\nvVVVVVG\nvVkkkVv\n.vVVVv.',fist[0]-3,fist[1]-3))
    put(im,art('..mMH..\n.mMMHH.\ndmmMMMM\n.dd.dd.',43+ux,23+uy))
    return edge(im)

def slime(w=15,h=19,dx=0,lift=0):
    im=size(64,40); lib.ORIGIN[:]=[dx,-lift]; cx=30+dx; base=35-lift
    pts=[(cx-w,base),(cx-w+1,base-h//3),(cx-w//2,base-h*4//5),(cx,base-h),(cx+w*2//3,base-h*4//5),(cx+w-1,base-h//3),(cx+w,base),(cx+w//2,base-1),(cx+2,base+1),(cx-w//2,base-1)]
    put(im,poly(pts,'V'))
    for p,q in art('.vvvvvvv.\nvvvvvvvvv\nvvvvvvvvv\n.vvvvvvv.',cx-6,base-h//2-1).items(): im.putpixel(p,RAMPS['moss'][2])
    put(im,art('.OOOQ.\nOkOOkQ\nOOOkQQ\n.kOkO.',cx-5,base-h//2-1))
    put(im,{**line((cx+1,base-3),(cx+9,base-h+5),'M',2),(cx,base-2):'g',(cx+2,base-1):'L'})
    for p in ((cx+w//2,base-h*3//5),(cx+w//2+1,base-h*3//5+1),(cx-w//2,base-h*2//3)): im.putpixel(p,(198,238,150,255))
    for p in ((cx+3,base-h*3//4),(cx+4,base-h*3//4),(cx+9,base-h//2),(cx+10,base-h//2)): im.putpixel(p,P['e'])
    return edge(im)

def build_enemy(n):
    if n=='goblin':
        return [[goblin(),goblin(bob=1,hand=(35,31),off=(17,31)),goblin(bob=1,hand=(35,31),ang=14,off=(17,31)),goblin()],
         [goblin(bob=1,left=(16,0),right=(34,0),hand=(34,31),off=(19,31)),goblin(bob=-1,left=(23,3),right=(29,0),hand=(36,29),ang=10),
          goblin(bob=1,left=(25,0),right=(26,0),hand=(37,30),off=(16,30)),goblin(bob=-1,left=(20,0),right=(31,3),hand=(36,29),ang=10)],
         [goblin(bob=3,lean=-2,left=(16,0),right=(32,0),hand=(21,33),ang=165,off=(33,29)),
          goblin(bob=0,lean=3,left=(18,0),right=(37,0),hand=(41,28),ang=-18,off=(16,28),swing=(125,-12)),
          goblin(bob=-2,lean=3,left=(21,2),right=(36,0),hand=(39,17),ang=-75,off=(15,30),swing=(90,-55)),
          goblin(bob=1,lean=1,left=(20,0),right=(33,0),hand=(38,25),ang=-35)]]
    if n in ('hobgoblin','mecha_wolf','grave_warden'):
        import brutes
        return brutes.build(n)
    if n=='slime':
        return [[slime(15,19),slime(16,18),slime(17,17),slime(16,18)],
         [slime(17,15),slime(12,22,1,3),slime(13,20,3,4),slime(18,14,4)],
         [slime(19,12,-4),slime(11,24,2,6),slime(16,17,7,3),slime(20,11,7)]]
    import creatures
    return creatures.build(n)

ENEMIES=['goblin','hobgoblin','slime','wolf','turtle','bat','flying_eye','deep_one','grave_warden','mecha_wolf']
if __name__=='__main__':
    stills=[('warrior',build('warrior')[0][0])]
    for n in ENEMIES:
        if n=='wolf':
            import wolf
            stills.append((n,wolf.export(OUT)['idle'][0])); continue
        rows=build_enemy(n); w,h=rows[0][0].size
        sheet=Image.new('RGBA',(w*4,h*3))
        for r,row in enumerate(rows):
            for c,f in enumerate(row): sheet.alpha_composite(f,(c*w,r*h))
        sheet.save(OUT+n+'_sheet.png'); stills.append((n,rows[0][0]))
        seq=rows[0]+rows[1]*2+rows[2]+[rows[0][0]]
        g=[up(f,7) for f in seq]; g[0].save(OUT+n+'.gif',save_all=True,append_images=g[1:],duration=[200]*4+[130]*8+[280,80,160,200,500],loop=0)
    cell=(84,64); line_=Image.new('RGBA',(cell[0]*5,cell[1]*((len(stills)+4)//5)))
    for k,(n,i) in enumerate([x for x in stills]):
        c=i.crop(i.getbbox())
        line_.alpha_composite(c,((k%5)*cell[0]+(cell[0]-c.width)//2,(k//5)*cell[1]+cell[1]-4-c.height))
    up(line_,6).save(OUT+'enemy_lineup.png')

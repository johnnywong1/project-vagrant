"""Grim detailed style for larger enemies: deliberate light/shadow PLANES, fine grain, hard outline."""
import math
from PIL import Image, ImageDraw
def hx(s): return [tuple(int(v[i:i+2],16) for i in (0,2,4))+(255,) for v in s.split()]
R={'wolf':hx('09070d 13101a 1e1a29 2a263a 39344c 4c4763 66617e 8a86a2 b2b0c4'),
   'skin':hx('0d100e 151b15 1f281d 2c3625 3c452d 515a39 6b7248 8a8d5e a9a878'),
   'iron':hx('0c0d12 15171f 20242e 2d333e 3f4751 566068 737e82 98a09a c6c4ac'),
   'rust':hx('120a0b 1d1011 2a1715 3a201a 4d2b1f 653a25 80502e 9c6c3e'),
   'cloth':hx('090b12 0f1320 171d2d 20293b 2c384b 3c4b5e 526273'),
   'blood':hx('14070a 240b0f 3a1014 54161a 702020 8e2e26'),
   'bone':hx('2a241f 463d32 675b47 8c7d60 b0a07c d0c29c'),
   'wood':hx('110c0a 1e1410 2e1e15 422b1b 5a3c23 75522f 92703f')}
INK=(9,7,10,255); RIM=(92,84,92,140); EMBER=(255,72,48,255); GLOW=(255,190,90,255); SCLERA=(255,220,130,255); PUPIL=(196,30,18,255); FANG=(222,212,180,255)

class Art:
    def __init__(s,w,h,pad=(0,0)): s.im=Image.new('RGBA',(w,h)); s.w,s.h=w,h; s.o=(0,0); s.pad=pad
    def mask(s,shape):
        m=Image.new('1',(s.w,s.h)); d=ImageDraw.Draw(m); k=shape[0]; px_,py_=s.pad
        if k=='e': x0,y0,x1,y1=shape[1]; shape=(k,[x0+px_,y0+py_,x1+px_,y1+py_])
        else: shape=(k,[(x+px_,y+py_) for x,y in shape[1]])+tuple(shape[2:])
        if k=='p': d.polygon(shape[1],fill=1,outline=1)
        elif k=='e': d.ellipse(shape[1],fill=1)
        elif k=='l': d.line(shape[1],fill=1,width=shape[2],joint='curve')
        px=m.load(); return {(x-px_,y-py_) for x in range(s.w) for y in range(s.h) if px[x,y]}
    def color(s,ramp,i,x,y):
        u,v=x-s.o[0],y-s.o[1]
        z=((u*374761393)^(v*668265263))&0xffffffff; z=((z^(z>>13))*1274126177)&0xffffffff; z^=z>>16
        if z%7==0: i+=1
        elif z%7==1: i-=1
        r=R[ramp]; c=r[max(0,min(len(r)-1,i))]; j=(z>>5)%3-1
        return (max(0,min(255,c[0]+j*4)),c[1],max(0,min(255,c[2]-j*4)),255)
    def put(s,x,y,c):
        x+=s.pad[0]; y+=s.pad[1]
        if 0<=x<s.w and 0<=y<s.h: s.im.putpixel((x,y),c)
    def form(s,ramp,i,shape,edge=True):
        """A separate body part: ink outline, lit upper-right edge, shaded lower-left edge."""
        m=s.mask(shape)
        if edge:
            for x,y in m:
                for q in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
                    if q not in m: s.put(*q,INK)
        for x,y in m:
            k=i
            if (x,y+1) not in m or (x-1,y) not in m: k-=1
            elif (x,y-1) not in m or (x+1,y) not in m: k+=1
            s.put(x,y,s.color(ramp,k,x,y))
        return m
    def plane(s,ramp,i,shape,clip):
        """A patch of light or shadow inside an existing form (muscle, fold, fur clump)."""
        for x,y in s.mask(shape)&clip: s.put(x,y,s.color(ramp,i,x,y))
    def seam(s,ramp,i,pts,clip=None):
        for x,y in s.mask(('l',pts,1)):
            if clip is None or (x,y) in clip: s.put(x,y,R[ramp][i])
    def dot(s,c,*pts):
        for q in pts: s.put(*q,c)
    def eye(s,x,y):
        """Eye of a right-facing figure: light behind, pupil in front, so it looks where it faces."""
        s.put(x,y,SCLERA); s.put(x+1,y,PUPIL)
    def grid(s,rows,x0,y0,ramp):
        """Hand-placed pixels with their own ink outline. Returns the pixels used."""
        special={'k':INK,'T':FANG,'t':(150,138,112,255),'R':(122,30,34,255),'E':SCLERA,'P':PUPIL}
        px={(x0+i,y0+j):ch for j,row in enumerate(rows) for i,ch in enumerate(row) if ch!='.'}
        for x,y in px:
            for q in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
                if q not in px: s.put(*q,INK)
        for (x,y),ch in px.items(): s.put(x,y,special[ch] if ch in special else R[ramp][int(ch)])
        return set(px)
    def done(s):
        out=s.im.copy(); a=s.im.load()
        for y in range(s.h):
            for x in range(s.w):
                if not a[x,y][3] and any(0<=p<s.w and 0<=q<s.h and a[p,q][3] for p,q in ((x+1,y),(x-1,y),(x,y+1),(x,y-1))): out.putpixel((x,y),RIM)
        return out

def mover(dx,dy): return lambda pts:[(x+dx,y+dy) for x,y in pts]
def box(M,x0,y0,x1,y1):
    (a,b),(c,d)=M([(x0,y0),(x1,y1)]); return ('e',[a,b,c,d])


# digits = wolf ramp shade, k=ink, T=tooth, t=old tooth, R=gum, E=eye, P=pupil
WOLF_SKULL=[
"8...........................",
"78..........................",
".678...6....................",
".4578..57...................",
"..4578..567.................",
"..41578.4567................",
"...411578.566...............",
"...44115778676..............",
"...444115555677.............",
"..44444444555567776.........",
".3444443300000445566677.....",
"3444443300kEPk0344455266....",
".344444333kkkk3342444425666.",
"3344443333333344424442445kkk",
".2234443333333333333333333kk",
"3.22233322kkkkkkkkkkkkkkkkk.",
".32.2222kkRkTkRTRkTRkTRkTk..",
"3..2.22k....T.......T..T....",
"............t.......t.......",
]
WOLF_MANDIBLE=[
"kkk........T...T....T...",
"222kk.....tT..tT...tT...",
"2222kkRRRRRRRRRRRRRTTk..",
".22222kkkkkkkkkkkk333...",
"..1122233333333333332...",
"...1.1122222222221......",
"..1...1.11.1..1.........",
]

# ================= WOLF: erect ears, long muzzle, deep chest, hock, brush tail =================
def wolf(bob=0,dx=0,head=(0,0),jaw=0,fore=(0,0),hind=(0,0),fore2=(0,0),hind2=(0,0),tail=0):
    a=Art(88,56); ux,uy=dx+6,bob+8; a.o=(ux,uy); M=mover(ux,uy); H=mover(ux+head[0],uy+head[1]); G=44+8
    def hindleg(x,off,i):
        px,py=x+off[0]+6,G-off[1]; hip=(x+ux+3,27+uy); stifle=((hip[0]+px)//2+5,(hip[1]+py)//2); hock=(px-4,py-6)
        th=a.form('wolf',i,('p',[(hip[0]-3,hip[1]-6),(hip[0]+3,hip[1]-5),(hip[0]+6,hip[1]-1),(stifle[0]+2,stifle[1]),(stifle[0]-2,stifle[1]+3),(hip[0]-3,hip[1]+4),(hip[0]-6,hip[1])]),edge=False)
        a.seam('wolf',1,[(hip[0]+4,hip[1]-3),(hip[0]+6,hip[1]),(stifle[0]+2,stifle[1]),(stifle[0]-1,stifle[1]+3)])
        if i>2: a.plane('wolf',i+1,('e',[hip[0]-3,hip[1]-4,hip[0]+2,hip[1]+1]),th)
        a.form('wolf',i,('l',[(stifle[0]-1,stifle[1]),hock],4),edge=False); a.form('wolf',i-1,('l',[hock,(px,py-1)],3),edge=False)
        a.form('wolf',i,('p',[(px-1,py-2),(px+4,py-1),(px+4,py),(px-1,py)]))
        a.dot(R['bone'][2],(px+2,py),(px+4,py))
    def foreleg(x,off,i):
        px,py=x+off[0]+6,G-off[1]; sh=(x+ux,28+uy); elbow=((sh[0]+px)//2-3,(sh[1]+py)//2)
        a.form('wolf',i,('l',[sh,elbow],6)); a.form('wolf',i,('l',[elbow,(px-1,py-4)],4),edge=False)
        a.form('wolf',i-1,('l',[(px-1,py-4),(px,py-1)],3),edge=False)
        a.form('wolf',i,('p',[(px-1,py-2),(px+4,py-1),(px+4,py),(px-1,py)]))
        a.dot(R['bone'][2],(px+2,py),(px+4,py))
    hindleg(23,hind2,2); foreleg(47,fore2,2)
    t=tail
    tl=a.form('wolf',3,('p',M([(19,20),(14,17),(11,12+t),(10,5+t*2),(5,7+t*2),(1,13+t),(1,20),(4,25),(3,28),(8,27),(8,30),(13,28),(20,29)])))
    a.plane('wolf',5,('p',M([(14,19),(10,13+t),(9,8+t*2),(5,9+t*2),(3,14+t),(6,13+t),(8,18),(13,22)])),tl)
    a.plane('wolf',2,('p',M([(3,20),(6,25),(13,27),(18,27),(14,23),(8,22)])),tl)
    for p in ([(5,15),(8,20)],[(7,10),(8,15)],[(8,23),(13,25)]): a.seam('wolf',6,M(p),tl)
    for x,y,h in ((21,20,3),(26,20,4),(31,18,4),(36,14,4),(41,12,5),(46,13,5),(51,16,4)):
        a.form('wolf',3,('p',M([(x-2,y+3),(x-h,y-h+2),(x+4,y+2)])))
    body=a.form('wolf',3,('p',M([(15,22),(20,18),(27,19),(33,17),(38,12),(46,13),(53,18),(55,27),(51,34),(45,36),(39,33),(33,29),(27,29),(23,33),(17,32),(14,27)])))
    a.plane('wolf',5,('p',M([(32,18),(39,13),(46,14),(50,19),(44,20),(40,18),(36,21)])),body)      # withers
    a.plane('wolf',4,('p',M([(40,20),(48,21),(51,27),(46,31),(42,26)])),body)                        # shoulder
    a.plane('wolf',5,('p',M([(17,22),(23,20),(27,23),(22,25),(18,27)])),body)                        # haunch
    a.plane('wolf',2,('p',M([(22,30),(30,26),(38,29),(46,35),(52,33),(44,37),(34,31),(24,34)])),body)  # belly
    a.plane('wolf',1,('p',M([(36,23),(40,27),(41,33),(37,31),(34,27)])),body)                         # behind the shoulder
    a.seam('wolf',1,M([(23,22),(28,27),(26,32)]),body)
    for x,y in ((31,23),(33,25),(46,24),(48,28),(20,27),(29,20),(43,30),(37,19)):                    # fur strokes
        a.seam('wolf',6,M([(x,y),(x+2,y+1)]),body); a.seam('wolf',2,M([(x-1,y+1),(x+1,y+2)]),body)
    hindleg(18,hind,4); foreleg(43,fore,4)
    # neck, ragged ruff, then the hand-placed head
    neck=a.form('wolf',3,('p',M([(44,13),(52,15),(60,19),(63,30),(56,35),(50,33),(46,26)])),edge=False)
    a.plane('wolf',5,('p',M([(45,14),(52,16),(56,19),(51,21),(48,18)])),neck)
    hx,hy=ux+head[0],uy+head[1]; drop=2+jaw
    # open maw behind the teeth
    a.form('blood',1,('p',H([(60,26),(76,27),(74,29+drop),(60,31)])),edge=False)
    low=a.grid(WOLF_MANDIBLE,54+hx,26+hy+drop,'wolf')
    skull=a.grid(WOLF_SKULL,51+hx,11+hy,'wolf')
    for p in ([(54,27),(47,33),(56,31)],[(58,29),(53,37),(61,32)],[(52,22),(44,27),(54,27)]):     # ruff tufts
        m=a.form('wolf',3,('p',H(p))); a.seam('wolf',6,H([p[0],p[1]]))
    for q in H([(76,27+drop//2),(75,28+drop)]): a.put(*q,(170,190,200,255))                        # drool
    assert len(neck&skull)>20,'wolf head detached'
    return a.done()

# ================= HOBGOBLIN: three-quarter, one strapped pauldron, carved muscle =================
def hob(bob=0,lean=0,left=(26,0),right=(48,0),fist=(62,42),ang=-66,off=(13,47),swing=None,behind=False,sway=0):
    a=Art(100,76,(4,4)); ux,uy=lean+2,bob+6; a.o=(ux,uy); M=mover(ux,uy); G=67
    def polar(o,deg):
        r=math.radians(deg); c,sn=math.cos(r),math.sin(r)
        return lambda n,k=0:(round(o[0]+c*n-sn*k),round(o[1]+sn*n+c*k))
    def club():
        at=polar(fist,ang)
        head=a.form('wood',3,('p',[at(-8,-1),at(-8,1),at(7,3),at(14,5),at(21,6),at(24,2),at(23,-4),at(16,-6),at(8,-3)]))
        a.plane('wood',5,('p',[at(8,-2),at(16,-5),at(22,-3),at(14,-2)]),head)
        a.plane('wood',1,('p',[at(8,2),at(15,4),at(21,5),at(17,2)]),head)
        a.seam('wood',1,[at(-2),at(12,1),at(22,0)],head)
        band=a.form('iron',3,('p',[at(13,-6),at(16,-7),at(16,6),at(13,5)])); a.plane('iron',6,('p',[at(13,-6),at(16,-7),at(16,-2),at(13,-2)]),band)
        for n,k,n2,k2 in ((19,-6,19,-9),(23,-3,26,-5),(24,2,27,3),(20,6,21,9)):
            a.seam('iron',7,[at(n,k),at(n2,k2)]); a.dot(R['iron'][8],at(n2,k2))
        for n in (-7,-5): a.seam('rust',5,[at(n,-2),at(n,2)])
    # torn slate cape behind everything
    cp=a.form('cloth',2,('p',M([(22,22),(44,20),(46,34),(36,44),(30,56-sway),(27,48),(22,58),(19,46),(12,55+sway),(12,42),(4,46+sway),(10,32),(15,26)])))
    for p in ([(22,26),(17,40),(13,53)],[(28,30),(26,46),(23,56)],[(17,30),(9,42)]): a.seam('cloth',0,M(p),cp); a.seam('cloth',4,M([(x+2,y) for x,y in p]),cp)
    if behind: club()
    # far arm (screen right) sits BEHIND the chest: darker, no pauldron
    sh=(47+ux,29+uy); el=((sh[0]+fist[0])//2+3,(sh[1]+fist[1])//2+4)
    up_=a.form('skin',2,('l',[sh,el],9)); a.form('skin',2,box(mover(*el),-4,-4,4,4),edge=False)
    a.plane('skin',4,('l',[(sh[0]+2,sh[1]-2),(el[0]+1,el[1]-3)],2),up_)
    # legs: thick thighs, wrapped shins, iron-capped boots
    for hip,f,i in (((29,45),left,3),((41,45),right,4)):
        px,py=f[0]+2,G-f[1]; h=(hip[0]+ux,hip[1]+uy); k=((h[0]+px)//2+(-4 if hip[0]<35 else 4),(h[1]+py)//2-1)
        th=a.form('skin',i,('l',[h,k],10)); a.plane('skin',i+2,('l',[(h[0]+2,h[1]),(k[0]+2,k[1]-2)],3),th)
        sn=a.form('rust',i-1,('l',[k,(px,py-4)],8))
        for t in (2,5,8): a.seam('rust',i+2,[(k[0]-4,k[1]+t),(k[0]+4,k[1]+t-1)],sn)
        boot=a.form('iron',2,('p',[(px-5,py-6),(px+4,py-6),(px+9,py-2),(px+9,py),(px-6,py)])); a.plane('iron',5,('p',[(px+2,py-5),(px+8,py-2),(px+3,py-2)]),boot)
        a.seam('iron',0,[(px-6,py-2),(px+9,py-2)],boot)
    # torso: trapezius, two pectorals, six-pack, obliques
    t=a.form('skin',3,('p',M([(18,25),(26,19),(34,17),(43,19),(52,26),(49,35),(45,45),(29,45),(24,37),(19,31)])))
    a.plane('skin',5,('p',M([(27,21),(33,19),(36,24),(27,25)])),t); a.plane('skin',5,('p',M([(41,20),(49,25),(45,27),(40,24)])),t)   # traps
    a.plane('skin',5,('p',M([(26,26),(36,25),(38,31),(34,34),(27,32)])),t); a.plane('skin',6,('p',M([(29,26),(35,26),(36,28),(30,28)])),t)
    a.plane('skin',5,('p',M([(40,25),(48,27),(47,32),(42,33),(40,30)])),t); a.plane('skin',6,('p',M([(42,26),(46,27),(46,28),(42,28)])),t)
    a.seam('skin',1,M([(24,31),(28,34),(35,35),(39,31),(43,34),(48,32),(50,28)]),t)                  # under the pecs
    a.seam('skin',1,M([(39,23),(39,30),(38,44)]),t)                                                   # sternum and midline
    for y in (35,39):
        for x0,x1 in ((32,37),(40,44)):
            a.plane('skin',5,('p',M([(x0,y+1),(x1,y+1),(x1,y+2),(x0,y+2)])),t); a.seam('skin',1,M([(x0-1,y+3),(x1,y+3)]),t)
    a.plane('skin',2,('p',M([(20,31),(27,35),(30,44),(27,42),(23,36)])),t)
    for p in ([(29,36),(27,38)],[(30,39),(28,41)],[(47,35),(45,37)]): a.seam('skin',1,M(p),t)
    a.seam('skin',8,M([(42,29),(46,25)]),t); a.seam('skin',7,M([(43,31),(46,28)]),t)                  # old scar
    # single strap carrying the single pauldron
    st=a.form('rust',3,('p',M([(21,23),(27,21),(45,42),(41,45)])))
    a.seam('rust',6,M([(27,22),(44,41)]),st)
    for x,y in ((28,27),(34,33),(40,39)): a.dot(R['iron'][7],*M([(x,y)])); a.dot(INK,*M([(x,y+1)]))
    # war belt, ragged tassets, skull trophy
    for p,i in (([(28,46),(35,46),(33,57),(31,52),(28,55)],2),([(36,46),(45,46),(46,54),(43,51),(40,59),(38,52),(36,55)],3)):
        m=a.form('rust',i,('p',M(p))); a.seam('rust',1,M([(p[0][0]+3,47),(p[0][0]+2,53)]),m)
    bt=a.form('iron',2,('p',M([(27,43),(46,42),(46,47),(28,48)]))); a.seam('iron',5,M([(28,44),(45,43)]),bt)
    a.form('bone',3,('p',M([(34,45),(39,44),(40,48),(38,51),(35,51),(33,48)]))); a.dot(INK,*M([(35,47),(36,47),(38,47),(39,47),(36,50),(38,50)]))
    # near arm (screen left)
    ox,oy=off[0]+ux,off[1]+uy
    bi=a.form('skin',3,('l',[(20+ux,30+uy),(12+ux,40+uy)],10)); a.plane('skin',5,('e',[13+ux,30+uy,20+ux,38+uy]),bi); a.seam('skin',1,[(9+ux,38+uy),(15+ux,42+uy)],bi)
    fa=a.form('skin',3,('l',[(12+ux,41+uy),(ox,oy)],8))
    br=a.form('rust',3,('l',[((12+ux+ox)//2,(41+uy+oy)//2),(ox,oy-1)],8)); a.plane('rust',5,('l',[((12+ux+ox)//2+2,(41+uy+oy)//2),(ox+2,oy-2)],2),br)
    a.dot(R['iron'][7],(ox,oy-3),(ox-1,oy-6))
    fs=a.form('skin',4,('p',[(ox-4,oy),(ox+3,oy-1),(ox+5,oy+3),(ox+3,oy+7),(ox-3,oy+7),(ox-5,oy+3)]))
    for k in (-2,0,2): a.seam('skin',1,[(ox+k,oy+4),(ox+k,oy+7)],fs)
    # pauldron: three overlapping iron plates with spikes, near shoulder only
    for p,i in (([(13,30),(17,23),(27,22),(28,31),(20,34),(14,34)],2),([(14,26),(18,19),(28,18),(31,26),(22,28),(15,30)],3),([(17,21),(22,16),(30,17),(31,22),(19,25)],4)):
        m=a.form('iron',i,('p',M(p))); a.seam('iron',i+3,M([p[1],p[2]]),m)
    for base,tip in (((19,18),(14,10)),((25,17),(25,8))):
        a.form('bone',3,('p',M([(base[0]-2,base[1]+1),tip,(base[0]+2,base[1])])))
    a.dot(R['iron'][8],*M([(20,22),(26,21),(18,29)]))
    # head: low and forward, iron cap, heavy brow, tusked underbite
    ear=a.form('skin',3,('p',M([(34,12),(22,6),(28,13),(33,18)]))); a.plane('skin',1,('p',M([(32,13),(26,9),(31,16)])),ear)
    a.form('skin',2,('p',M([(50,12),(57,8),(53,16)])))
    hd=a.form('skin',4,('p',M([(33,9),(38,5),(47,5),(52,10),(53,17),(55,20),(52,25),(45,28),(37,26),(33,19)])))
    a.plane('skin',6,('p',M([(45,13),(50,13),(52,18),(49,20),(47,17)])),hd)                            # nose and cheek light
    a.plane('skin',2,('p',M([(33,15),(38,18),(40,26),(36,24),(33,19)])),hd)
    a.seam('skin',0,M([(38,13),(43,15),(47,14),(52,13)]),hd); a.seam('skin',7,M([(39,11),(44,12),(51,11)]),hd)
    a.dot(INK,*M([(42,15),(43,15),(44,16),(45,16),(46,16),(50,14),(51,14),(49,15)]))
    for q in M([(43,16),(50,15)]): a.eye(*q)
    a.seam('skin',1,M([(48,17),(48,19),(50,19)]),hd)
    jawm=a.form('skin',3,('p',M([(39,21),(52,20),(52,25),(46,29),(40,26)])),edge=False)
    a.seam('skin',0,M([(39,22),(45,23),(52,21)])); a.seam('skin',6,M([(42,26),(47,27),(51,25)]),jawm)
    for x,y in ((41,22),(50,21)): a.dot(FANG,*M([(x,y),(x,y-1),(x,y-2),(x+1,y)]))
    a.dot(R['bone'][3],*M([(44,23),(47,23)]))
    cap=a.form('iron',3,('p',M([(32,11),(34,5),(41,2),(48,3),(53,8),(54,11),(44,9),(36,11)])))
    a.plane('iron',6,('p',M([(42,3),(48,4),(52,8),(46,6)])),cap); a.seam('iron',1,M([(40,2),(42,10)]),cap); a.seam('iron',6,M([(33,11),(44,8),(53,10)]),cap)
    a.dot(R['iron'][8],*M([(36,9),(49,9)]))
    assert a.mask(('p',M([(33,9),(52,10),(52,25),(37,26)]))) & t,'hobgoblin head detached'
    if swing:
        c=(48+ux,32+uy)
        for j in range(abs(swing[1]-swing[0])+1):
            d=math.radians(swing[0]+(swing[1]-swing[0])*j/abs(swing[1]-swing[0])); w=max(1,round(5*j/abs(swing[1]-swing[0])))
            for k in range(w):
                x=round(c[0]+(30-k)*math.cos(d)); y=round(c[1]+(30-k)*math.sin(d))
                if y<G: a.put(x,y,[R['bone'][5],R['bone'][4],R['iron'][7],R['iron'][5],R['iron'][4]][k])
    if not behind: club()
    # club forearm and fist come forward over the handle
    f2=a.form('skin',4,('l',[el,fist],9)); a.plane('skin',6,('l',[(el[0]+1,el[1]-2),(fist[0]-1,fist[1]-3)],2),f2)
    mid=((el[0]+fist[0])//2,(el[1]+fist[1])//2)
    br=a.form('rust',3,('l',[mid,(fist[0]-1,fist[1])],10)); a.plane('rust',5,('l',[(mid[0],mid[1]-3),(fist[0]-2,fist[1]-3)],2),br)
    a.dot(R['iron'][7],mid,(mid[0]+2,mid[1]-1))
    fx,fy=fist
    f=a.form('skin',4,('p',[(fx-4,fy-4),(fx+3,fy-5),(fx+6,fy-1),(fx+5,fy+4),(fx-2,fy+5),(fx-5,fy+1)]))
    a.plane('skin',6,('p',[(fx-2,fy-3),(fx+3,fy-4),(fx+4,fy-2),(fx-1,fy-1)]),f)
    for k in (-1,2): a.seam('skin',1,[(fx-3,fy+k),(fx+5,fy+k)],f)
    return a.done()

# ================= GRAVE WARDEN: caged helm, ragged mantle, lantern, notched cleaver =================
def warden(bob=0,lean=0,left=(25,0),right=(50,0),grip=(24,48),ang=22,free=(58,46),swing=None,sway=0,behind=False):
    a=Art(112,92,(14,20)); ux,uy=lean+2,bob+6; a.o=(ux,uy); M=mover(ux,uy); G=67
    def polar(o,deg):
        r=math.radians(deg); c,sn=math.cos(r),math.sin(r)
        return lambda n,k=0:(round(o[0]+c*n-sn*k),round(o[1]+sn*n+c*k))
    def cleaver():
        at=polar(grip,ang)
        a.form('wood',2,('l',[at(-8),at(8)],3)); a.form('iron',4,('p',[at(-10,-2),at(-7,-2),at(-7,2),at(-10,2)]))
        bl=a.form('iron',3,('p',[at(9,-2),at(37,-3),at(39,0),at(37,6),at(31,5),at(29,3),at(27,5),at(12,4),at(9,2)]))
        a.plane('iron',5,('p',[at(10,-2),at(36,-3),at(36,-1),at(10,0)]),bl); a.seam('iron',8,[at(11,3),at(26,4)],bl); a.seam('iron',8,[at(32,4),at(37,5)],bl)
        a.seam('iron',1,[at(11,1),at(34,1)],bl)
        for n in (15,24,33): a.dot(R['rust'][5],at(n,2),at(n+1,2))
        a.form('rust',4,('p',[at(7,-5),at(10,-5),at(10,6),at(7,6)]))
    cp=a.form('cloth',2,('p',M([(30,14),(50,16),(48,34),(36,40),(32,54-sway),(28,46),(23,55),(20,44),(12,50+sway),(13,38),(3,40+sway),(10,28),(1,26-sway),(16,20)])))
    for p in ([(28,20),(20,32),(14,47)],[(34,24),(30,40),(24,53)],[(18,24),(6,28)],[(20,30),(8,39)]): a.seam('cloth',0,M(p),cp); a.seam('cloth',4,M([(x+2,y) for x,y in p]),cp)
    if behind: cleaver()
    for hip,f,i in (((31,43),left,2),((42,43),right,3)):
        px,py=f[0]+2,G-f[1]; h=(hip[0]+ux,hip[1]+uy); k=((h[0]+px)//2+(-4 if hip[0]<36 else 4),(h[1]+py)//2)
        a.form('rust',i-1,('l',[h,k],8)); gr=a.form('iron',i,('l',[k,(px,py-3)],7)); a.plane('iron',i+3,('l',[(k[0]+2,k[1]),(px+2,py-5)],1),gr)
        a.form('iron',i+1,box(mover(*k),-3,-3,3,3))
        boot=a.form('iron',2,('p',[(px-4,py-4),(px+3,py-5),(px+9,py),(px-5,py)])); a.plane('iron',5,('p',[(px+2,py-3),(px+7,py-1),(px+2,py-1)]),boot)
    # free arm: armoured, gauntlet hanging open
    el=((46+ux+free[0])//2+4,(27+uy+free[1])//2)
    a.form('rust',2,('l',[(46+ux,27+uy),el],8)); va=a.form('iron',3,('l',[el,free],7)); a.plane('iron',6,('l',[(el[0]+1,el[1]),(free[0]+1,free[1]-3)],1),va)
    g=a.form('iron',3,('p',[(free[0]-3,free[1]-2),(free[0]+3,free[1]-1),(free[0]+4,free[1]+5),(free[0]-2,free[1]+6)]))
    for k in (-1,1): a.seam('iron',0,[(free[0]+k,free[1]+2),(free[0]+k+1,free[1]+6)],g)
    # surcoat and chain
    t=a.form('rust',3,('p',M([(24,22),(36,18),(50,24),(47,36),(50,54),(45,49),(42,58),(38,50),(33,56),(30,46),(28,36)])))
    a.plane('rust',5,('p',M([(38,24),(48,26),(45,34),(39,33)])),t); a.plane('rust',1,('p',M([(27,30),(34,37),(32,53),(30,44)])),t)
    for p in ([(36,39),(34,52)],[(41,39),(42,55)],[(46,40),(47,49)]): a.seam('rust',1,M(p),t); a.seam('rust',5,M([(x+1,y) for x,y in p]),t)
    for y in range(23,31,2):
        for x in range(34+(y//2)%2,46,3): a.dot(R['iron'][4],*M([(x,y)]))
    a.form('wood',2,('p',M([(28,37),(48,36),(48,40),(29,41)]))); a.form('iron',5,('p',M([(38,36),(42,36),(42,41),(38,41)])))
    # lantern swinging from the belt
    lx,ly=47+ux+sway,43+uy
    a.seam('iron',5,[(45+ux,39+uy),(lx,ly)])
    a.form('iron',3,('p',[(lx-3,ly),(lx+3,ly),(lx+4,ly+9),(lx-4,ly+9)]))
    for y in range(ly+2,ly+8):
        for x in range(lx-2,lx+3): a.put(x,y,(150,60,30,255) if abs(x-lx)+abs(y-ly-5)>2 else GLOW)
    a.seam('iron',2,[(lx,ly+1),(lx,ly+8)]); a.dot((255,240,190,255),(lx+1,ly+5),(lx-1,ly+4))
    # tattered mantle and spiked pauldron
    mt=a.form('cloth',3,('p',M([(20,22),(30,15),(44,16),(54,24),(55,32),(51,29),(49,34),(45,29),(40,33),(35,29),(29,34),(27,29),(20,33),(21,28),(16,29)])))
    a.plane('cloth',5,('p',M([(40,17),(44,18),(52,25),(46,23)])),mt); a.plane('cloth',5,('p',M([(30,17),(34,18),(24,26),(22,23)])),mt)
    for p in ([(33,20),(30,29)],[(44,22),(45,29)],[(25,25),(22,31)]): a.seam('cloth',1,M(p),mt)
    pl=a.form('iron',3,('p',M([(17,24),(20,16),(29,14),(32,22),(24,27)]))); a.plane('iron',6,('p',M([(22,16),(28,15),(30,19),(23,19)])),pl); a.seam('iron',1,M([(19,22),(31,20)]),pl)
    a.form('iron',4,('p',M([(20,17),(17,9),(24,15)])))
    # caged great helm with two broken horns and ember slit
    a.form('bone',2,('p',M([(34,8),(27,5),(25,0),(30,3),(37,4)]))); a.form('bone',3,('p',M([(47,6),(53,3),(54,-2),(57,4),(52,9)])))
    h=a.form('iron',3,('p',M([(33,6),(37,2),(46,2),(50,7),(50,17),(46,23),(38,22),(33,17)])))
    a.plane('iron',5,('p',M([(43,3),(46,3),(49,8),(49,15),(45,13)])),h); a.plane('iron',1,('p',M([(34,8),(37,10),(38,21),(34,16)])),h)
    a.seam('iron',0,M([(36,10),(49,10)]),h); a.seam('iron',0,M([(36,11),(49,11)]),h); a.seam('iron',0,M([(45,12),(45,21)]),h)
    a.seam('iron',7,M([(36,9),(49,9)]),h); a.seam('iron',6,M([(44,3),(44,8)]),h)
    for x in (41,48): a.seam('iron',0,M([(x,14),(x,20)]),h)
    for q in M([(41,10),(47,10)]): a.eye(*q)
    a.dot(R['iron'][8],*M([(36,7),(48,13)]))
    assert a.mask(('p',M([(33,6),(50,7),(46,23),(38,22)]))) & mt,'warden head detached'
    if swing:
        c=(40+ux,28+uy)
        for j in range(abs(swing[1]-swing[0])+1):
            d=math.radians(swing[0]+(swing[1]-swing[0])*j/abs(swing[1]-swing[0])); w=max(1,round(5*j/abs(swing[1]-swing[0])))
            for k in range(w):
                x=round(c[0]+(36-k)*math.cos(d)); y=round(c[1]+(36-k)*math.sin(d))
                if y<G: a.put(x,y,[R['bone'][5],R['bone'][4],R['iron'][7],R['iron'][5],R['iron'][4]][k])
    if not behind: cleaver()
    # sword arm in front, gauntlet closed over the grip
    s=(27+ux,25+uy); e=((s[0]+grip[0])//2-4,(s[1]+grip[1])//2+1)
    a.form('rust',3,('l',[s,e],8)); v=a.form('iron',3,('l',[e,grip],7)); a.plane('iron',6,('l',[(e[0]+1,e[1]-1),(grip[0]+1,grip[1]-3)],1),v)
    a.form('iron',4,box(mover(*e),-3,-3,3,3))
    gx,gy=grip
    g=a.form('iron',4,('p',[(gx-3,gy-4),(gx+3,gy-3),(gx+4,gy+2),(gx,gy+4),(gx-4,gy+1)]))
    for k in (-1,1): a.seam('iron',1,[(gx-3,gy+k),(gx+4,gy+k)],g)
    return a.done()

def build(n):
    if n=='mecha_wolf':
        return [[wolf(),wolf(bob=1),wolf(bob=1,head=(0,1),tail=1),wolf(tail=1)],
         [wolf(bob=1,fore=(8,0),hind=(-7,0),fore2=(-5,1),hind2=(5,2),tail=-1),wolf(bob=-2,fore=(3,0),hind=(-2,4),fore2=(4,5),tail=-2),
          wolf(bob=1,fore=(-5,1),hind=(6,1),fore2=(6,0),hind2=(-6,0)),wolf(bob=-2,fore=(2,5),hind=(1,0),fore2=(-2,0),hind2=(-2,4),tail=-1)],
         [wolf(bob=4,dx=-4,head=(-2,1),fore=(5,0),hind=(2,0),fore2=(6,0),hind2=(3,0),tail=-4),
          wolf(bob=-6,dx=-1,head=(0,-2),jaw=6,fore=(3,9),hind=(-6,2),fore2=(1,11),hind2=(-5,4),tail=1),
          wolf(bob=2,dx=0,head=(0,2),jaw=2,fore=(4,0),hind=(-3,3),fore2=(5,0),hind2=(-5,1),tail=-1),
          wolf(bob=2,dx=-1,head=(0,1),fore=(2,0),fore2=(2,0))]]
    if n=='hobgoblin':
        return [[hob(),hob(bob=1,fist=(62,43),off=(13,48)),hob(bob=1,fist=(62,43),ang=-69,off=(13,48),sway=1),hob(sway=1)],
         [hob(bob=1,left=(20,0),right=(53,0),fist=(61,43),off=(15,47),sway=1),hob(bob=-1,left=(31,4),right=(47,0),fist=(63,41),ang=-62),
          hob(bob=1,left=(33,0),right=(42,0),fist=(64,42),off=(11,47),sway=-1),hob(bob=-1,left=(26,0),right=(49,4),fist=(63,41),ang=-70)],
         [hob(bob=3,lean=-3,left=(20,0),right=(50,0),fist=(52,18),ang=-150,off=(17,45),behind=True),
          hob(bob=-2,lean=2,left=(24,0),right=(55,0),fist=(64,27),ang=-42,off=(9,43),swing=(-150,-45),sway=-2),
          hob(bob=4,lean=3,left=(22,0),right=(55,0),fist=(64,49),ang=26,off=(10,44),swing=(-110,18),sway=2),
          hob(bob=2,lean=1,left=(25,0),right=(51,0),fist=(61,47),ang=6)]]
    return [[warden(),warden(bob=1,grip=(24,49),free=(58,47)),warden(bob=1,grip=(24,49),free=(58,47),sway=1),warden(sway=1)],
     [warden(bob=1,left=(20,0),right=(54,0),free=(55,47),sway=2),warden(bob=-1,left=(31,4),right=(48,0),grip=(25,47),sway=0),
      warden(bob=1,left=(33,0),right=(43,0),free=(60,44),sway=-2),warden(bob=-1,left=(26,0),right=(50,4),grip=(25,47),sway=0)],
     [warden(bob=3,lean=-3,left=(20,0),right=(50,0),grip=(24,20),ang=-145,free=(52,38),behind=True),
      warden(bob=-2,lean=2,left=(23,0),right=(54,0),grip=(42,18),ang=-38,free=(60,40),swing=(-150,-50),sway=-3),
      warden(bob=4,lean=4,left=(22,0),right=(55,0),grip=(46,42),ang=24,free=(62,38),swing=(-105,15),sway=3),
      warden(bob=2,lean=2,left=(24,0),right=(52,0),grip=(40,46),ang=18,free=(60,44))]]

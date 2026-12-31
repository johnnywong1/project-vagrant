"""One rig for every humanoid: same body, proportions, poses and shading."""
import os, math
from lib import *
HERE=os.path.dirname(os.path.abspath(__file__))
OUT=os.environ.get('GRIM_OUT',os.path.join(HERE,'out',''))
os.makedirs(OUT,exist_ok=True)

# ---- headgear: all drawn on the same big 14-wide head box ----
BALD='''....lLLwL.....
..lLLLLwwLL...
.lLLLLLLLwwL..
lLLlLLLLLLLwL.
lLlLLlLLlLwXY.
.lLlxLlXXlXXXY
llLxXxXXXkkXkY
.lLxXXXXXkeXeY
..xxxXXXXXXXXY
...xxxXXkkkx..
.....xxxXXx...'''
HOOD='''.......GGG....
....vVVGGGGG..
..vvVVVVGGGGG.
.vvVVVVVVVVGGG
vvVVVVVvvvvVGG
vvVVVVvkkkkkVG
.vVVVvkkkkkkkk
.vVVVvkkkkekke
..vVVvkkkkkkk.
..vvVvkoOOOo..
...vvvvoOOo...
....v.vv.v....'''
COIF='''.....mHHH.....
...dmMHMHHH...
..dmMmMHMHMH..
.dmdMmMmMHMHM.
.gggggggggggg.
dmdmMmkkkkkkk.
dmMdMkxXXXXXY.
mdmdMkXXkeXke.
dmdmdkXXXXXYY.
.dmdmdklLLLLl.
.mdmdmdllLLl..
..d.d.d..ll...'''
CROW='''........nNN....
.....nnNNUUU...
...nnNNNNUUUU..
..nNNNNNNUUOOO.
.nNNnNNNNOOOQQQ
nnNNNnzkkkeOOOOQ
nnNNnnzkkkkkOo.o
nnnNNnzkkkkk....
.nnNNnnzkXXx....
nnnnNNNnnxx.....
.n.nnNn.n.......
n..n..n.........'''
ROGUE='''..........vv..
.......vvVVv..
....vvVVVVGGv.
..nnnvVVVVVGGG
.nnvvVVVVVVVGG
nnnvVVvvvvvvVG
.n.vVvkkkkkkkv
...vVvkkkekke.
...vvkkkkkkkk.
...vvqRRRRRRq.
....rRRRRRRr..
.....rrRRr....'''
HAT='''..nN..............
.nNNNnn...........
....nNNUU.........
.....nNNNUU.......
......nNNNNUU.....
.....nnNNNNNUU....
.....nnNNNNNNUU...
.....gggggggggg...
..nnnNNNNNNNNNNUUUU
nnnnnnnnnnnnnnnnn.
n....oOoxXXXXXXY....
....oOOoxXXXkkXY....
...oOOoOoxXXkeXYYY..
..oOOoOOOOOOOOOOQ...
....oOOoOOOQQQQQQ...
..oOOo.oOOOOQQQQ....
.oo.....oOOOOQQ.....
.........oOOOQ......
..........oOO.......'''
PACK='''..oOOOo.
.ooooooo.
.lwWWWWl
lLwwwwwwl
lLLlggLLw
lLLLllLLw
lLLlLLLLl
.lLLLLLl.
..llll...'''
MAIL='''..mMHHM.
.mMmMmMm
dmMmMmMm
dmdmMmMm
llllLgLL
.rRRqRRr
.rRr.RRr'''
TUNIC='''..vVVVG.
.vVVGVVG
vVVVVGVV
vVVVVVGV
llllLgLL
.vVVVVVv
.vVv.VVv'''
JERKIN='''..LwWWw.
.LLwwLww
lLLwwLLw
lLLlLLwL
llllLgLL
.vVVVVVv
.vVv.VVv'''
ROBE='''..nNNNU.
.nNNNNUU
nnNNNNNU
nnNNNNNU
llllLgLL
nnNNNNNUU
nnNNnNNNUU
nnNnnNNnNU
ggnggnggng'''

SPEC={
 'warrior':dict(head='HELM',torso=MAIL,cape='R',sleeve=('m','d'),weapon='sword',shield=True,plume=True),
 'base':   dict(head=BALD,torso=TUNIC,sleeve=('V','v'),weapon=None),
 'hood':   dict(head=HOOD,torso=JERKIN,sleeve=('w','L'),weapon='axe',pack=True),
 'coif':   dict(head=COIF,torso=MAIL,cape='R',sleeve=('m','d'),weapon='axe',shield=True),
 'crow':   dict(head=CROW,torso=JERKIN,cape='N',sleeve=('w','L'),weapon='sword',pack=True),
 'rogue':  dict(head=ROGUE,torso=JERKIN,cape='V',sleeve=('V','v'),weapon='dagger',offhand=True,scarf=True),
 'wizard': dict(head=HAT,torso=ROBE,cape='N',sleeve=('N','n'),weapon='staff',hat=True,pack=True),
}
def cloth(s,low,tip,mid,dark,hi):
    """A cloak that hangs from the shoulder, billows and ends in a torn hem."""
    (sx,sy),(lx,ly),(tx,ty)=s,low,tip; out={}; n=max(6,sx-tx); phase=(tx*1.7+ty)%6.28
    fly=max(0,min(1,(sx-tx-10)/8))                     # 0 hanging, 1 streaming behind
    for i in range(n+1):
        t=i/n; x=sx-i
        top=sy+(ty-3-sy)*(t**(1.5-.7*fly))+math.sin(t*4.4+phase)*1.5*t*(.3+fly)
        w=2+8*min(1,t/.55) if t<.55 else 10-7*((t-.55)/.45)**1.3*(.35+.65*fly)
        if t>.3: w-=(0,1.5,3)[(i+tx)%3]*(.5+.5*fly)       # torn hem: hanging points along the lower edge
        for y in range(round(top),round(top+max(1,w))):
            if y>34: continue
            r=(y-top)/max(1,w)
            out[x,y]=hi if y==round(top) else dark if r>.62 or ((x+y//2)%5==0 and t>.25) else mid
    return out

CAPE={'R':('R','r','q'),'N':('N','n','U'),'V':('V','v','G')}

def joined(head,body,name,least=4):
    """Stop the build if a head floats: it must overlap or touch the body in several pixels."""
    n=sum(1 for x,y in head if any(q in body for q in ((x,y),(x+1,y),(x-1,y),(x,y+1),(x,y-1))))
    assert n>=least, f'{name}: head is detached from the body (only {n} touching pixels)'

def frame(who,bob=0,lean=0,near=(26,0),far=(21,0),hand=(17,29),ang=-115,cape=((14,31),(10,33)),sh=(0,0),smear=None,plume=(0,0),cast=0):
    S=SPEC[who]; im=Image.new('RGBA',(W,H)); ux,uy=lean,bob; ORIGIN[:]=[ux,uy]
    robe=who=='wizard'
    if S.get('cape'):
        (a,b),(c,d)=cape; mid,dark,hi=CAPE[S['cape']]
        put(im,cloth((23+ux,25+uy),(a,b),(c,d),mid,dark,hi),keep='')
    if S.get('pack'): put(im,art(PACK,13+ux,22+uy))
    def leg(hx_i,f,cols):
        fx,lift=f; fy=35-lift; knee=((hx_i+fx)//2+1,(31+fy)//2)
        pts={**line((hx_i,30+min(uy,1)),knee,cols[0],3),**line(knee,(fx,fy-1),cols[1],2)}
        pts.update(art('Lww.\nlLLLw' if cols[0]=='m' else 'lLL.\nllLLL',fx-1,fy-1)); put(im,pts,keep='lLwW')
    leg(22+ux//2,far,('d','d')); leg(24+ux//2,near,('m','d'))
    if S['weapon']=='axe' and ang>0: hand,ang=(hand[0],hand[1]-6),8     # keep the axe head out of the floor
    hx,hy=hand; rad=math.radians(ang); cx,cy=math.cos(rad),math.sin(rad)
    at=lambda n,o=0:(round(hx+cx*n-cy*o),round(hy+cy*n+cx*o))
    wp=S['weapon']
    if smear and wp and wp!='staff':
        a0,a1=smear; reach=10 if wp=='dagger' else 13
        for i in range(a0,a1,2):
            t=(i-a0)/(a1-a0)
            for r,ch in ((reach,'B'),(reach-1,'H'),(reach-2,'M'),(reach-3,'m')):
                if r>=reach-int(t*4):
                    x=round(26+ux+r*math.cos(math.radians(i))); y=round(27+r*math.sin(math.radians(i)))
                    if 0<=x<W and 0<=y<36: im.putpixel((x,y),P[ch])
    if wp=='sword':
        put(im,{**line(at(3),at(11),'M',2),**line(at(3),at(12),'H'),at(13):'B'})
        put(im,{**line(at(2,-3),at(2,3),'g'),**line(at(0),at(-3),'L')})
    elif wp=='dagger':
        put(im,{**line(at(3),at(7),'M',2),**line(at(3),at(8),'H'),at(9):'B'})
        put(im,{**line(at(2,-2),at(2,2),'g'),**line(at(0),at(-2),'L')})
    elif wp=='axe':
        k=-1 if ang<-90 else 1            # the edge always leads the swing
        put(im,line(at(-4),at(10),'W',1))
        put(im,{**poly([at(5,1*k),at(3,5*k),at(6,6*k),at(10,5*k),at(8,1*k)],'m'),**line(at(5,3*k),at(8,3*k),'M'),
                **line(at(2,5*k),at(6,6*k),'B'),**line(at(6,6*k),at(10,5*k),'B')},keep='mMB')
        put(im,{**line(at(5),at(8),'d')},keep='d')
    elif wp=='staff':
        put(im,line(at(-6),at(10),'w',2))
        ox,oy=at(12); put(im,art('.Ij.\nIjjI\niIIj\n.ii.',ox-1,oy-2))
        for k,(dx,dy) in enumerate([(4,-2),(-3,-3),(5,2),(2,-5),(6,-1),(7,3),(4,5),(8,0),(6,-5),(9,-3)][:2+cast*4]):
            x,y=ox+dx,oy+dy
            if 0<=x<W and 0<=y<36: im.putpixel((x,y),RAMPS['teal'][5 if k%2 else 4])
    s=(22+ux,26+uy); e=((s[0]+hx)//2,(s[1]+hy)//2+2); hi_,lo=S['sleeve']
    if wp:
        put(im,{**line(s,e,hi_,3),**line(e,hand,lo,3)}); put(im,art('LwW\nlLw',hx-1,hy-1))
    body=art(S['torso'],19+ux,24+uy) if robe else art(S['torso'],20+ux,24+uy)
    heads={}
    if not S.get('plume'):          # every head sits on a neck drawn as one shape with the torso
        neck='.XXXX.\n.XXXX.\nLXXXXL' if who=='base' else '.LLLL.\nLLwLLL\nLLLLLL'
        body={**art(neck,23+ux,22+uy),**body}
    put(im,body)
    if S.get('plume'):              # the warrior's chin and neck piece does the same job
        under=art(HEAD,23+ux,19+uy); put(im,under); body={**body,**under}
    px,py=plume
    if S.get('plume') or S.get('scarf'):
        y0=13 if S.get('plume') else 22; drop=-1 if S.get('plume') else 0
        pl={**line((27+ux,y0+uy),(21+ux+px,y0+drop+uy+py),'R',3),**line((21+ux+px,y0+drop+uy+py),(16+ux+px*2,y0+3+uy+py*2),'r',2)}
        pl.update(line((27+ux,y0-1+uy),(22+ux+px,y0-2+uy+py),'q')); put(im,pl)
    if S['head']=='HELM': skull=art(HELM,19+ux,12+uy)
    elif S.get('hat'): skull=art(S['head'],16+ux,8+uy)
    else: skull=art(S['head'],19+ux+S.get('tilt',0),12+uy)
    put(im,skull); heads.update(skull)
    joined(heads,body,who)
    # front arm: shield, off-hand dagger, or a plain fist. Always the top layer.
    sx,sy=27+ux+sh[0],24+uy+sh[1]
    elbow=(26+ux,29+uy)
    if S.get('shield'): end=(sx+3,sy+5)
    else: end=(30+ux+sh[0]//2,29+uy+sh[1]//2)
    put(im,{**line((24+ux,26+uy),elbow,hi_,3),**line(elbow,end,lo,3),**art('MHH.\nMMMm' if hi_=='m' else f'{hi_*3}.\n{hi_*4}',22+ux,25+uy)})
    if S.get('shield'): put(im,art(SHIELD,sx,sy))
    else:
        put(im,art('LwW\nlLw',end[0]-1,end[1]-1))
        if S.get('offhand'):
            x,y=end; put(im,{**line((x+2,y),(x+6,y-3),'M',2),**line((x+2,y-1),(x+7,y-4),'H'),(x+1,y+1):'g',(x+1,y-2):'g'})
    return im

def anims(who):
    if who=='wizard':
        A=[dict(bob=2,lean=-3,near=(29,0),far=(17,0),hand=(15,25),ang=-120,cape=((17,33),(14,35)),cast=0),
           dict(bob=-1,lean=3,near=(31,0),far=(18,0),hand=(30,23),ang=-55,cape=((12,27),(5,26)),cast=1),
           dict(bob=2,lean=4,near=(32,0),far=(18,0),hand=(32,28),ang=-5,cape=((14,29),(7,27)),cast=2),
           dict(bob=1,lean=2,near=(29,0),far=(20,0),hand=(28,30),ang=-60,cape=((15,32),(11,35)),cast=0)]
        hold=-105
    else:
        A=[dict(bob=2,lean=-3,near=(29,0),far=(17,0),hand=(14,24),ang=-160,cape=((17,33),(14,35)),plume=(1,1)),
           dict(bob=-1,lean=4,near=(32,0),far=(17,0),hand=(36,24),ang=-8,cape=((12,27),(4,25)),sh=(-5,2),smear=(-150,-8),plume=(-2,-1)),
           dict(bob=3,lean=5,near=(33,0),far=(17,0),hand=(36,29),ang=30,cape=((14,29),(7,27)),sh=(-7,-3),smear=(-55,25),plume=(-1,0)),
           dict(bob=1,lean=2,near=(29,0),far=(20,0),hand=(34,31),ang=-12,cape=((15,32),(11,35)),sh=(-4,0))]
        hold=-115
    idle=[dict(),dict(bob=1,hand=(17,30),cape=((14,32),(10,34))),dict(bob=1,hand=(17,30),ang=hold+3,cape=((13,31),(9,32)),plume=(0,1),cast=1 if who=='wizard' else 0),dict(cape=((13,30),(9,32)))]
    walk=[dict(bob=1,lean=1,near=(30,0),far=(18,0),hand=(17,30),ang=hold-3,cape=((13,31),(8,31))),
          dict(bob=-1,lean=1,near=(25,0),far=(23,3),hand=(18,28),cape=((13,28),(7,28)),plume=(-1,-1)),
          dict(bob=1,lean=1,near=(19,0),far=(29,0),hand=(20,30),ang=hold+5,cape=((13,30),(8,31)),sh=(-1,0)),
          dict(bob=-1,lean=1,near=(23,3),far=(25,0),hand=(18,28),cape=((13,29),(7,30)),plume=(-1,0))]
    return [[frame(who,**{'ang':hold,**k}) for k in row] for row in (idle,walk,A)]

def crawler_frame(dx=0,bob=0,head=(0,0),jaw=1,legs=((14,0),(19,0),(29,0),(35,0))):
    im=Image.new('RGBA',(W,H)); ORIGIN[:]=[dx,bob]; ux,uy=dx,bob; hx,hy=ux+head[0],uy+head[1]
    def limb(a,foot,c1,c2,back):
        fx,l=foot; fy=35-l; k=(a[0]+(fx-a[0])//2+(-4 if back else 4),(a[1]+fy)//2-2)
        put(im,{**line(a,k,c1,3),**line(k,(fx,fy),c2,2)}); put(im,{(fx+1,fy):'o',(fx+2,fy):'O',(fx+2,fy+1):'Q',(fx,fy):c2})
    limb((19+ux,27+uy),legs[1],'f','f',True); limb((28+ux,27+uy),legs[3],'f','f',False)
    put(im,poly([(11+ux,30+uy),(13+ux,22+uy),(19+ux,17+uy),(27+ux,19+uy),(32+ux,26+uy),(28+ux,31+uy),(18+ux,32+uy)],'F'))
    put(im,line((14+ux,27+uy),(9+ux,30+uy),'f',2))
    for n,(x,y) in enumerate(((13,22),(17,18),(21,17),(25,18))):
        put(im,poly([(x+ux,y+uy+1),(x+ux-4+n//2,y+uy-5),(x+ux+2,y+uy)],'O'))
    limb((17+ux,28+uy),legs[0],'F','F',True); limb((27+ux,28+uy),legs[2],'F','y',False)
    put(im,art('.ooooOOQ.\nooOkOkOkQ',30+hx,29+hy+jaw))
    if jaw>1: put(im,poly([(31+hx,28+hy),(40+hx,28+hy),(38+hx,28+hy+jaw),(32+hx,28+hy+jaw)],'r'))
    put(im,art('''....FFyyy....
..fFFFyyyyy..
.fFFFFFFyyyy.
fFFFFFkkFFkyy
fFFFFFkeeFkey
ffFFFFFFFFFFy
.ffFFkOkOkOkO
..ffF........''',28+hx,21+hy))
    return im

def crawler_anims():
    idle=[crawler_frame(),crawler_frame(bob=1,head=(0,0)),crawler_frame(bob=1,head=(1,1),jaw=2),crawler_frame(head=(0,0))]
    walk=[crawler_frame(bob=1,legs=((10,0),(23,0),(34,0),(31,0))),crawler_frame(bob=-1,legs=((15,3),(19,0),(31,0),(34,3))),
          crawler_frame(bob=1,legs=((19,0),(12,0),(28,0),(37,0))),crawler_frame(bob=-1,legs=((13,0),(19,3),(34,3),(31,0)))]
    atk=[crawler_frame(dx=-4,bob=3,head=(-1,1),legs=((11,0),(16,0),(27,0),(32,0))),
         crawler_frame(dx=3,bob=-4,head=(1,-2),jaw=5,legs=((10,0),(15,1),(37,6),(40,9))),
         crawler_frame(dx=4,bob=2,head=(2,1),jaw=2,legs=((13,0),(19,0),(38,0),(41,0))),
         crawler_frame(dx=1,bob=1,legs=((13,0),(19,0),(31,0),(36,0)))]
    return [idle,walk,atk]

ALL=['base','hood','coif','crow','warrior','rogue','wizard','crawler']
def build(who): return [[rim(f) for f in row] for row in (crawler_anims() if who=='crawler' else anims(who))]
def rim(im):
    out=im.copy(); a=im.load()
    for y in range(H):
        for x in range(W):
            if not a[x,y][3] and any(0<=p<W and 0<=q<H and a[p,q][3] for p,q in ((x+1,y),(x-1,y),(x,y+1),(x,y-1))):
                out.putpixel((x,y),(96,86,92,150))
    return out
def up(im,s):
    b=Image.new('RGBA',im.size,(24,21,23,255)); b.alpha_composite(im); return b.resize((im.width*s,im.height*s),0).convert('RGB')

if __name__=='__main__':
    lineup=Image.new('RGBA',(W*4,H*2))
    for i,who in enumerate(ALL):
        rows=build(who)
        sheet=Image.new('RGBA',(W*4,H*3))
        for r,row in enumerate(rows):
            for c,f in enumerate(row): sheet.alpha_composite(f,(c*W,r*H))
        sheet.save(OUT+who+'_sheet.png')
        lineup.alpha_composite(rows[0][0],((i%4)*W,(i//4)*H))
        seq=rows[0]*1+rows[1]*2+rows[2]+[rows[0][0]]
        du=[200]*4+[120]*8+[240,60,140,180,500]
        g=[up(f,8) for f in seq]; g[0].save(OUT+who+'.gif',save_all=True,append_images=g[1:],duration=du,loop=0)
    up(lineup,7).save(OUT+'lineup.png')

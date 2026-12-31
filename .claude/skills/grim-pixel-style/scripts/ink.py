"""Finishing pass for every sprite: hand-inked look.
Clusters instead of per-pixel noise, darker cool shadows, light only from the upper right,
and no grey halo: a near-black outline that catches light on the lit side only."""
import colorsys
from PIL import Image
INK=(13,10,15)
def lum(c): return c[0]*.3+c[1]*.59+c[2]*.11
def dist(a,b): return abs(a[0]-b[0])*.3+abs(a[1]-b[1])*.59+abs(a[2]-b[2])*.3
N8=[(1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,1),(1,-1),(-1,-1)]
def accent(c):
    """Eyes, embers, magic and beams keep their full colour."""
    h,s,v=colorsys.rgb_to_hsv(*(k/255 for k in c)); return (s>.55 and v>.82) or (v>.75 and s>.3 and .38<h<.52)
def grade(c,k):
    l=lum(c)/255
    c=[lum(c)+(v-lum(c))*.86 for v in c]                      # a little less colour
    f=(.76+.30*l)*k                                           # shadows sink, lights stay
    c=[c[0]*f,c[1]*f,c[2]*f+(1-l)*5]                          # shadows lean cold
    return tuple(max(0,min(255,round(v))) for v in c)
def ink(im,gradient=True):
    W,H=im.size; a=im.load()
    body={(x,y):a[x,y][:3] for x in range(W) for y in range(H) if a[x,y][3]==255}
    soft={(x,y):a[x,y] for x in range(W) for y in range(H) if 0<a[x,y][3]<255 and a[x,y][:3] not in ((96,86,92),(78,72,82),(92,84,92))}
    if not body: return im
    dark={q for q,c in body.items() if lum(c)<20}
    # 1. clusters: pull every noisy pixel to the median of its own material, then remove orphans
    for _ in range(2):
        new={}
        for (x,y),c in body.items():
            if (x,y) in dark or accent(c): new[x,y]=c; continue
            near=[body[x+i,y+j] for i,j in N8 if (x+i,y+j) in body and (x+i,y+j) not in dark]
            same=sorted((n for n in near if dist(n,c)<26),key=lum)
            if len(same)>=3:
                m=sorted(same+[c],key=lum)[len(same)//2]; new[x,y]=m
            else: new[x,y]=c
        body=new
    # 2. shared steps, so shades meet in clean shapes
    q=lambda c:tuple(min(255,round(v/14)*14) for v in c)
    flat={p:(c if p in dark or accent(c) else q(c)) for p,c in body.items()}
    for (x,y),c in list(flat.items()):
        if (x,y) in dark or accent(c): continue
        near=[flat[x+i,y+j] for i,j in N8[:4] if (x+i,y+j) in flat and (x+i,y+j) not in dark]
        if len(near)>=3 and c not in near:
            b=max(set(near),key=near.count)
            if near.count(b)>=2 and dist(b,c)<30: flat[x,y]=b
    xs=[p[0] for p in body]; ys=[p[1] for p in body]; x0,y0=min(xs),min(ys); w=max(1,max(xs)-x0); h=max(1,max(ys)-y0)
    out=Image.new('RGBA',im.size)
    for (x,y),c in soft.items(): out.putpixel((x,y),c)
    for (x,y),c in flat.items():
        if accent(c): out.putpixel((x,y),c+(255,)); continue
        t=(x-x0)/w*.5+(1-(y-y0)/h)
        k=1.08 if t>.95 else .97 if t>.5 else .82
        if not gradient: k=.97
        edge=(x,y) in dark
        if edge:
            # the outline catches light where it faces up and right into open air
            open_=(x,y-1) not in body or (x+1,y) not in body
            under=body.get((x-1,y+1)) or body.get((x,y+1))
            if open_ and t>.75 and under and lum(under)>45: out.putpixel((x,y),tuple(round(v*.5+8) for v in under)+(255,))
            else: out.putpixel((x,y),INK+(255,))
        else: out.putpixel((x,y),grade(c,k)+(255,))
    return out
def ink_sheet(im,fw,fh):
    out=Image.new('RGBA',im.size)
    for y in range(0,im.height,fh):
        for x in range(0,im.width,fw): out.paste(ink(im.crop((x,y,x+fw,y+fh))),(x,y))
    return out

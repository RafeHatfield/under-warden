"""The slim oblique projection, as code. ART-BIBLE 3.2, docs/DRAWING-METHOD.md section 5.

An object is a stack of PARTS. Each part is a flat front drawing plus four numbers, in art pixels:
    x  left edge            z  height of its foot above the floor
    d  how far back it stands   D  how deep it is
A point d deep is drawn K*d to the right and K*d up. K = 0.354, so the slanted line is half as long
as the true depth. The front stays exactly as drawn; the top and the right side are filled in.
Round things use Obj.round: an oval lid on an upright body, and no side.
"""
import math
import numpy as np
from PIL import Image, ImageDraw

K = 0.354
M = 16                                  # working margin round the canvas; cropped off by images()
rng = np.random.default_rng(1337)
WOOD=(118,90,56);WOOD2=(88,66,42);STONE=(122,116,98);STONE2=(96,92,78);IRON=(70,68,66);IRON_L=(120,118,112);CLOTH=(112,46,38);CLOTH2=(74,60,96)
WAX=(196,182,142);FLAME=(255,206,96);ROPE=(140,116,74);BRASS=(150,116,54);BONE=(178,166,134);DARK=(34,28,24);PAPER=(168,150,112)
LUM=np.array([.299,.587,.114])
def fill(w,h,col,kind=None):
    a=np.zeros((h,w,4)); a[...,:3]=col; a[...,3]=255
    n=rng.normal(0,1,(h,w,1))
    if kind=="woodv": n=np.repeat(rng.normal(0,1,(1,w,1)),h,0)*.8+n*.35; a[...,:3]*=1+.07*n
    elif kind=="woodh": n=np.repeat(rng.normal(0,1,(h,1,1)),w,1)*.8+n*.35; a[...,:3]*=1+.07*n
    elif kind=="stone":
        g=rng.normal(0,1,((h+2)//3+1,(w+2)//3+1,1)); g=np.kron(g[...,0],np.ones((3,3)))[:h,:w,None]; a[...,:3]*=1+.07*g+.035*n
    elif kind=="iron": a[...,:3]*=1+.05*n
    elif kind=="cloth": n=np.repeat(np.sin(np.arange(w)*1.5)[None,:,None],h,0); a[...,:3]*=1+.10*n
    return np.clip(a,0,255)
def poly(w,h,pts,col,kind=None):
    m=Image.new("L",(w*8,h*8)); ImageDraw.Draw(m).polygon([(x*8,y*8) for x,y in pts],fill=255)
    m=np.asarray(m.resize((w,h),Image.BOX)); a=fill(w,h,col,kind); a[...,3]=(m>120)*255; return a
rn = lambda v: int(np.floor(v + .5))


class Obj:
    def __init__(s, W, H, foot=2):
        """W x H is the sprite's canvas (whole tiles); the floor line is `foot` px above its bottom."""
        s.W0, s.H0 = W, H; s.W, s.H = W + 2 * M, H + M; s.g = s.H - foot
        s.rgb = np.zeros((s.H, s.W, 3)); s.cls = np.zeros((s.H, s.W), int)      # 0 none, 1 front, 2 top, 3 side
    def put(s, y, x, c, k):
        if 0 <= y < s.H and 0 <= x < s.W: s.rgb[y, x] = np.clip(c, 0, 255); s.cls[y, x] = k
    def part(s,a,x,z=0,d=0,D=0,seam=True,top=1.3,side=.66,trow=0):
        h,w=a.shape[:2]; X=M+x+rn(K*d); Y=s.g-z-h-rn(K*d); t=max(rn(K*D),1 if D>1 else 0); F=a[...,3]>0
        G=lambda y,xx: 0<=y<h and 0<=xx<w and F[y,xx]
        P=np.pad(F.astype(float),3); B=sum(np.roll(np.roll(P,i,0),j,1) for i in range(-2,3) for j in range(-2,3))/25
        gy,gx=np.gradient(B); nu=np.maximum(gy,0)[3:-3,3:-3]; nr=np.maximum(-gx,0)[3:-3,3:-3]      # how much the edge faces up / right
        rec={}
        for y in range(-t,h):
            for xx in range(0,w+t):
                if G(y,xx): continue
                j=next((j for j in range(1,t+1) if G(y+j,xx-j)),None)
                if j is None: continue
                yy,xs=y+j,xx-j; up=not G(yy-1,xs); rt=not G(yy,xs+1)
                u=1. if up and not rt and nr[yy,xs]<.35*nu[yy,xs] else 0. if rt and not up and nu[yy,xs]<.35*nr[yy,xs] else nu[yy,xs]/(nu[yy,xs]+nr[yy,xs]+1e-6)
                sq=up and rt and yy==np.where(F.any(1))[0][0] and xs==np.where(F.any(0))[0][-1]
                if sq: u=1.
                if .02<u<.98: c,f,k=a[min(h-1,yy+1),max(0,xs-1) if G(min(h-1,yy+1),xs-1) else xs,:3],(side+(top-side)*u)*(1+.04*rng.normal()),2 if u>.5 else 3
                elif up: c,f,k=a[min(h-1,yy+trow),xs,:3],top*(1+.05*rng.normal()),2
                else:  c,f,k=a[yy,max(0,xs-1) if G(yy,xs-1) else xs,:3],side*(1+.04*rng.normal()),3
                if j==t and t>1: f*=.66
                rec[(y,xx)]=(c*f,k)
        for (y,xx),(c,k) in rec.items():                                        # no lone specks on slopes
            nb=[rec[q] for q in((y+i,xx+j) for i in(-1,0,1) for j in(-1,0,1)) if q in rec and q!=(y,xx)]
            if len(nb)>=3:
                L=float(np.dot(c,LUM)); ls=[float(np.dot(v[0],LUM)) for v in nb]; md=float(np.median(ls))
                four=[float(np.dot(rec[q][0],LUM)) for q in((y-1,xx),(y+1,xx),(y,xx-1),(y,xx+1)) if q in rec]
                if four and (all(L>1.12*v for v in four) or all(L<.89*v for v in four)): c=nb[int(np.argmin([abs(v-md) for v in ls]))][0]; k=sorted(v[1] for v in nb)[len(nb)//2]
            s.put(Y+y,X+xx,c,k)
        for y in range(h):
            for xx in range(w):
                if F[y,xx]:
                    f=1.
                    if seam and t>1 and not G(y-1,xx) and G(y,xx+1): f=1.12                        # the front's top edge catches light
                    elif seam and t>1 and not G(y,xx+1): f=.8
                    elif not G(y+1,xx) or not G(y,xx-1): f=.62
                    s.put(Y+y,X+xx,a[y,xx,:3]*f,1)
        return s
    def _round(s,w,h,x,col,z=0,d=0,kind="woodv",lid=None,bulge=0,hoops=(),taper=0):
        """vertical body, ellipse top as deep as half its width; no side"""
        r=w/2; e=max(2,round(w/4)); cy=s.g-z-d//2-e
        body=fill(w,h+1,col,kind)
        for v in range(h):
            q=v/max(1,h-1); rr=r-taper*(1-q)+bulge*np.sin(np.pi*q) if bulge else r-taper*(1-q)
            for xx in range(-1,w+1):
                u=(xx+.5-r)/rr
                if abs(u)>1: continue
                drop=e*np.sqrt(max(0,1-u*u)); y=int(round(cy-h+v+drop))
                c=body[v,min(w-1,max(0,xx)),:3]*(1.08-.45*abs(u)**2.2)
                if v in hoops or v-1 in hoops: c=np.array(IRON)*(1.15-.4*abs(u))
                if abs(u)>.9 or v==h-1: c=c*.6
                s.put(y,x+xx,c,1)
        rr=r-taper
        for y in range(-e,e+1):
            for xx in range(w):
                u=((xx+.5-r)/rr)**2+(y/e)**2
                if u<=1.02:
                    c=np.array(lid if lid is not None else col)*(1.2 if u<.72 else .6)
                    if u<.72 and lid is None and xx%4==1: c=c*.8
                    s.put(cy-h+y,x+xx,c,2)
        return s
    def round(s, w, h, x, col, z=0, d=0, **kw):
        n = rn(K * d); return s._round(w, h, M + x + n, col, z=z + n, d=0, **kw)
    def dot(s, x, z, c, d=0, k=1):
        n = rn(K * d); s.put(s.g - z - n - 1, M + x + n, np.array(c), k); return s
    at = None                               # set it to pin the sprite's left edge, so that two states of one thing line up
    def left(s, xs):
        bw = xs[-1] - xs[0] + 1
        return s.at if s.at is not None else int(xs[0] - (s.W0 - bw) // 2) if bw <= s.W0 else int(xs[0])
    def images(s):
        """(front and top, side) as two sprites, centred on the canvas. The side is separate so that the
        lamp can light it by where it stands. s.over says by how many px the object spills its tiles."""
        xs = np.where(s.cls.any(0))[0]; ys = np.where(s.cls.any(1))[0]; bw = xs[-1] - xs[0] + 1; bh = s.H - ys[0]
        s.over = (max(0, bw - s.W0), max(0, bh - s.H0)); x0 = s.left(xs)
        f = np.zeros((s.H, s.W, 4), np.uint8); q = f.copy(); o = s.rgb.astype(np.uint8)
        f[s.cls > 0, :3] = o[s.cls > 0]; f[s.cls > 0, 3] = 255
        q[s.cls == 3, :3] = o[s.cls == 3]; q[s.cls == 3, 3] = 255; f[s.cls == 3] = 0
        return f[-s.H0:, x0:x0 + s.W0], q[-s.H0:, x0:x0 + s.W0]


def contact(alpha):
    """The soft dark shade where an object meets the floor, 8 px wider than its tile on every side."""
    from PIL import ImageFilter
    H, W = alpha.shape; P = 8; yb = np.where(alpha.any(1))[0][-1]; m = np.zeros((H + 2 * P, W + 2 * P), np.uint8)
    for x in range(W):
        r = np.where(alpha[:, x])[0]
        if len(r) and r[-1] >= yb - 10: m[P + r[-1] - 3:P + r[-1] + 3, P + x - 1:P + x + 3] = 255
    b = np.asarray(Image.fromarray(m).filter(ImageFilter.GaussianBlur(1.8))).astype(float) / 255
    o = np.zeros(m.shape + (4,), np.uint8); o[..., 3] = np.minimum(b * 1.25, 1) * 205
    return o

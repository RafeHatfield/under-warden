"""The fifteen stand-ins of the drawing-method test room, each a front drawing cut into parts.

They exist to test the geometry. None is a finished asset, and nothing in the game's own prop lists
names them. table() and chair() are the ones worth reading first: legs, a slab, and floor between.
"""
from oblique import *
import os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
G = ROOT + "/tools/tier2_props/gen/projection2/"      # flat front-and-top drawings of a chest and a barrel

R=lambda w,h,c,k=None: fill(w,h,c,k)
SH=-4                                    # timbers are 2 px shorter than their front drawings, to fit the tile
def stake(x0,z0,x1,z1,w,H,W,c,point=5):
    """a leaning timber as a front silhouette on a W x H board, y down"""
    L=math.hypot(x1-x0,z1-z0); ux,uz=(x1-x0)/L,(z1-z0)/L; px,pz=-uz*w/2,ux*w/2; nx,nz=x1-ux*point,z1-uz*point
    P=[(x0+px,z0+pz),(nx+px,nz+pz),(x1,z1),(nx-px,nz-pz),(x0-px,z0-pz)]
    return poly(W,H,[(a,H-b) for a,b in P],c,"woodv")
def barricade_x():
    o=Obj(64,32); o.part(R(52,3,WOOD2,"woodh"),4,z=9,d=5,D=3)                                    # one rail ties the crossings together
    for i,(cx,l,r,ht) in enumerate(((12,8,7,24),(31,7,8,26),(50,7,6,22))):
        ht+=SH//2
        q=(5,5) if SH else (9,6)
        o.part(stake(cx+r,0,cx-l+1,ht,5,28,64,WOOD2),0,d=q[0],D=q[1]); o.part(stake(cx-l,0,cx+r-(i==1),ht+(i==2)*3,5,28,64,WOOD),0,d=0,D=q[1])
        o.part(R(7,4,ROPE,"woodh"),cx-3,z=10,d=-1,D=2)
    return o
def barricade_l():
    o=Obj(32,32); o.part(R(26,4,WOOD2,"woodh"),1,z=6,d=6,D=4)
    o.part(stake(26,0,12,26+SH//2,5,28,32,WOOD2),0,d=4,D=6); o.part(stake(4,0,18,26+SH//2,5,28,32,WOOD),0,d=0,D=6)
    o.part(R(6,4,ROPE,"woodh"),12,z=17,d=-1,D=2); return o
def table():
    o=Obj(64,32); x,w=8,42
    for lx in (x+2,x+w-5): o.part(R(3,11,WOOD2,"woodv"),lx,d=18,D=3)
    for lx in (x+1,x+w-4): o.part(R(3,11,WOOD,"woodv"),lx,d=1,D=3)
    o.part(R(w,3,WOOD,"woodh"),x,z=11,d=0,D=22)
    o.part(R(6,2,PAPER),x+7,z=14,d=8,D=6,seam=False); o.round(6,4,x+20,BRASS,z=14,d=8,kind="iron",lid=(84,56,30))
    o.part(R(2,5,WAX),x+32,z=14,d=8,D=2); o.dot(x+32,20,FLAME,8).dot(x+32,21,FLAME,8); return o
def chair():
    o=Obj(32,32); x,w=8,13
    o.part(R(2,8,WOOD2,"woodv"),x,d=11,D=2); o.part(R(2,8,WOOD2,"woodv"),x+w-2,d=11,D=2)
    for lx in (x,x+w-2): o.part(R(2,20,WOOD,"woodv"),lx,d=12,D=2)
    o.part(R(w,3,WOOD,"woodh"),x,z=18,d=12,D=2); o.part(R(w-4,2,WOOD2,"woodh"),x+2,z=13,d=12,D=2)
    for lx in (x,x+w-2): o.part(R(2,7,WOOD,"woodv"),lx,d=0,D=2)
    o.part(R(w,2,WOOD,"woodh"),x,z=7,d=0,D=12); return o
def candelabra():
    o=Obj(32,32); c=14; M=(150,122,66)
    o.part(R(10,2,M,"iron"),c-4,z=0,d=0,D=10); o.part(R(4,2,M,"iron"),c-1,z=2,d=3,D=4); o.part(R(2,14,M,"iron"),c,z=3,d=4,D=2)
    o.part(R(18,2,M,"iron"),c-8,z=15,d=4,D=3)
    for cx,h in ((c-8,17),(c,18),(c+7,17)):
        o.part(R(3,4,WAX),cx,z=h,d=4,D=2,seam=False)
        for q,z,k in ((0,4,FLAME),(1,4,(255,240,170)),(2,4,FLAME),(1,5,(255,240,170)),(0,5,(255,170,60)),(1,6,FLAME)): o.dot(cx+q,h+z,k,4)
    return o
def weapon_rack():
    o=Obj(32,32); ST=(186,186,178); x=1
    o.part(R(26,22,(46,34,24),"woodv"),x,z=0,d=5,D=4)                                                       # dark backboard, so the steel stands out
    o.part(R(26,3,WOOD,"woodh"),x,z=0,d=0 if not SH else 1,D=9 if not SH else 5)
    o.part(poly(3,13,[(0,3),(1.5,0),(3,3),(3,13),(0,13)],ST),x+4,z=9,d=2); o.part(R(7,2,BRASS),x+2,z=8,d=2); o.part(R(1,4,BONE),x+5,z=4,d=2)   # sword, point up
    o.part(R(2,17,WOOD),x+13,z=4,d=2); o.part(poly(8,7,[(0,0),(3,2),(5,2),(8,0),(8,7),(5,5),(3,5),(0,7)],ST),x+10,z=13,d=2)                       # double axe
    o.part(R(1,14,WOOD),x+21,z=4,d=2); o.part(poly(3,6,[(1.5,0),(3,4),(2,6),(1,6),(0,4)],ST),x+20,z=16,d=2)                                       # spear
    return o
def banner():
    o=Obj(32,32,foot=1); o.part(R(22,2,WOOD,"woodh"),5,z=14,D=2)
    C=(124,44,34); o.part(poly(18,14,[(0,0),(18,0),(18,14),(9,10.5),(0,14)],C,"cloth"),7,z=0,D=0)
    for y in range(12):
        for x in(8,23): o.dot(x,13-y,BRASS)
    for y,r in enumerate([".######.",".#.##.#.",".######.","..#..#.."]):
        for x,c in enumerate(r):
            if c=="#": o.dot(12+x,10-y,BONE)
    return o
def rubble():
    o=Obj(32,32)
    S=[(12,9,8,10,8),(5,8,8,7,7),(17,10,7,8,8),(9,9,3,7,7),(2,7,2,5,6),(18,9,1,6,7),(13,6,0,4,5),(26,5,0,3,4)]
    for i,(x,w,d,h,D) in enumerate(S):
        r=np.random.default_rng(i); j=lambda a:a+r.uniform(-.8,.8)
        o.part(poly(w,h,[(j(.6),h),(0,j(h*.5)),(j(w*.3),0),(j(w*.75),j(.8)),(w,j(h*.45)),(j(w-.6),h)],STONE if i%2 else STONE2,"stone"),x+(-d//4 if SH else 0),d=d,D=D if not SH else 4)
    return o
def tombstone():
    o=Obj(32,32); w,h=16,20
    th=np.linspace(math.pi,0,16); pts=[(w/2+w/2*math.cos(a),7.5-7.5*math.sin(a)) for a in th]+[(w,h),(0,h)]
    o.part(poly(24,3,[(0,3),(2,0),(22,0),(24,3)],(74,66,48),"stone"),2,d=0,D=10)
    a=poly(w,h,pts,STONE,"stone")
    for y,x0,x1 in ((9,4,12),(12,3,13),(15,4,11)): a[y,x0:x1,:3]*=.5
    a[3:8,7:9,:3]*=.5; a[4:6,5:11,:3]*=.5 if False else 1; a[5,5:11,:3]*=.5
    o.part(a,6,z=1,d=4,D=6); return o
def anvil():
    o=Obj(32,32); o.round(17,8,7,(70,50,34),kind="woodv",lid=(104,80,52))
    a=poly(24,11,[(0,1),(7,0),(24,0),(24,4),(17,5),(16,8),(19,11),(6,11),(9,8),(8,5),(4,4)],(66,72,84),"iron"); o.part(a,3,z=8,d=4,D=8,top=1.9); return o
def shelf():
    o=Obj(32,32); x,w,h=1,26,17
    o.part(R(w,h,(48,36,24)),x,d=2,D=6); 
    for lx in (x,x+w-2): o.part(R(2,h,WOOD,"woodv"),lx,d=0,D=8)
    r=np.random.default_rng(4); cols=[CLOTH,(70,84,70),CLOTH2,(120,96,54),(92,60,44),(64,72,88)]
    for z in (2,10):
        px=x+3
        while px<x+w-5:
            if z==10 and px>x+13: break
            bw=int(r.integers(2,4)); bh=int(r.integers(4,6)); o.part(R(bw,bh,cols[int(r.integers(6))]),px,z=z,d=1,seam=False); px+=bw
    for jx,c in ((x+15,(96,112,96)),(x+20,(140,110,70))): o.part(poly(4,5,[(1,0),(3,0),(3,1),(4,2),(4,5),(0,5),(0,2),(1,1)],c),jx,z=10,d=1)
    for z in (0,8): o.part(R(w,2,WOOD,"woodh"),x,z=z,d=0,D=0)
    o.part(R(w,2,WOOD,"woodh"),x,z=h-2+1,d=0,D=8)
    return o
def stone():
    o=Obj(32,64); w,h=17,44
    a=poly(w,h,[(1,h),(0,30),(2,8),(5,1),(10,0),(14,4),(16,20),(17,h)],STONE,"stone")
    g=[(8,12),(8,13),(8,14),(8,15),(8,16),(8,17),(8,18),(8,19),(9,13),(10,14),(11,15),(7,15),(6,16),(5,17),(9,17),(10,18)]
    for x,y in g: a[y,x,:3]*=.42
    o.part(poly(26,4,[(0,4),(3,0),(10,1),(23,0),(26,4)],STONE2,"stone"),2,d=0,D=10)
    o.part(a,6,z=1,d=4,D=12); 
    for z in (9,11): o.part(R(18,1,ROPE),5,z=z,d=3)
    o.part(R(3,5,ROPE,"woodv"),12,z=6,d=3); return o
def altar():
    o=Obj(64,32); x,w=6,44
    o.part(R(w+4,4,STONE2,"stone"),x-2,z=0,d=0,D=22)
    a=R(w,6,STONE,"stone"); a[:,17:29,:3]=R(12,6,CLOTH,"cloth")[...,:3]; a[-1,17:29,:3]=BRASS; o.part(R(w-4,3,STONE2,"stone"),x+2,z=3,d=2,D=16); o.part(a,x,z=6,d=1,D=20)
    o.part(R(12,3,CLOTH,"cloth"),x+17,z=3,d=0)
    o.round(8,3,x+19,BRASS,z=12,d=8,kind="iron",lid=(70,16,14))
    for cx in (x+6,x+38):
        o.part(R(3,5,WAX),cx,z=12,d=8,D=2); o.dot(cx+1,18,FLAME,8).dot(cx+1,19,FLAME,8)
    return o
ALL=dict(barricade_x=barricade_x,barricade_l=barricade_l,table=table,chair=chair,candelabra=candelabra,weapon_rack=weapon_rack,banner=banner,rubble=rubble,tombstone=tombstone,anvil=anvil,shelf=shelf,stone=stone,altar=altar)
def load2x(p): return np.asarray(Image.open(p).convert("RGBA"))[::2,::2].copy()
def sit(a, soft=0.45, pull=0.55, target=(80,76,61)):
    """Make a sprite sit: outline taken from its neighbours instead of near-black, colour pulled
    part-way to the room's stone hue at the same brightness."""
    o=a.astype(float).copy(); al=a[...,3]>10; L=o[...,:3]@np.array([.299,.587,.114])
    H,W=al.shape
    for y in range(H):
        for x in range(W):
            if al[y,x] and L[y,x]<45:
                nb=[a[j,i,:3] for j in range(max(0,y-2),min(H,y+3)) for i in range(max(0,x-2),min(W,x+3)) if al[j,i] and L[j,i]>=45]
                if nb: o[y,x,:3]=(1-soft)*o[y,x,:3]+soft*np.mean(nb,0)*0.55
    L2=o[...,:3]@np.array([.299,.587,.114]); t=np.array(target,float); tl=t@np.array([.299,.587,.114])
    o[...,:3]=(1-pull)*o[...,:3]+pull*(L2/tl)[...,None]*t
    return np.clip(o,0,255).astype(np.uint8)
def barrel(a,ry=6.0):
    """Round things: the lid shown as an ellipse as deep as every other top."""
    o=a.copy(); H,W=a.shape[:2]; cx,cy,rx=15.5,13.0-ry,10.2
    wood=np.array(a[5,15,:3],float); ol=np.array([34,24,20])
    for y in range(0,14):
        for x in range(W):
            r=((x-cx)/rx)**2+((y-cy)/ry)**2
            if r<=1.0:
                ring=r>0.78; seam=x in(11,16,20) and r<0.6
                c=ol if ring and (y<cy or r>0.9) else wood*(0.72 if (ring or seam) else 1.12)
                o[y,x,:3]=np.clip(c,0,255); o[y,x,3]=255
            elif y<cy: o[y,x]=0
    return o

def finished():
    """(name, front sprite, side sprite) for all fifteen, in the order their tile ids run."""
    for n, fn in ALL.items():
        o = fn(); f, s = o.images()
        assert not any(o.over), (n, "spills its tiles by", o.over)
        yield n, f, s
    a = load2x(G + "W_chest.png"); r = np.where(np.median(a[:, 4:29, 3], axis=1) > 10)[0]
    o = Obj(32, 32); o.part(a[r[0] + 5:r[-1] + 1, 4:29].astype(float), 2, D=14, seam=False, trow=2, top=1.15)
    f, s = o.images(); yield "chest", sit(f, pull=.62), sit(s, pull=.62)
    f = barrel(load2x(G + "W_barrel.png"), ry=4.0); yield "barrel", sit(f, pull=.62), np.zeros_like(f)

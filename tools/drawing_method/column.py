"""The round column that stands in for a wall square with floor on all four sides.

Cut from the walls' own stone: the face art wrapped round three drums, the roof art on top.
    python3 tools/drawing_method/column.py        rewrites tier1_wall_column.png and its contact shade
"""
from oblique import *
import os
W = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + "/src/Presentation/assets/"
L=lambda p: np.asarray(Image.open(W+p).convert("RGBA")).astype(float)
FACE=np.concatenate([L("tier1_walls/tier1_wall_9400.png")[16:],L("tier1_walls/tier1_wall_9404.png")[16:]],1); GAIN=1.4
CAP=L("tier1_cap/tier1_cap_9445.png")
def drum(o,w,h,z,x0,y0,lip=False,flare=0):
    """a round course: the wall's face wrapped round it, shaded to the edges"""
    r=w/2; e=max(2,round(w*.19)); cx=M+16; cy=o.g-z-5                       # all drums share one axis
    for v in range(h):
        for xx in range(w):
            u=(xx+.5-r)/r; drop=e*np.sqrt(max(0,1-u*u)); y=int(round(cy-h+v+drop)); th=np.arcsin(max(-1,min(1,u)))
            c=FACE[y0+v,int(x0+16+th*r)%64,:3]; k=1.25-.7*abs(u+.22)**1.6
            if h>6 and v in(5,10): k*=.62                                # bed joints between the drums
            elif h>6 and v in(6,11): k*=1.15
            if h>6 and ((v<5 and xx==5) or (5<v<10 and xx==10) or (v>10 and xx==6)): k*=.68
            o.put(y,cx-w//2+xx,c*k*(.6 if abs(u)>.93 else 1),1)
    for y in range(-e,e+1):
        for xx in range(w):
            u=(xx+.5-r)/r; q=u*u+(y/(e+.3))**2
            if q<=1.0:
                c=CAP[(10+y)%32,(4+xx)%32,:3]; rim=q>.74
                o.put(cy-h+y,cx-w//2+xx,np.minimum(c*(1.5 if rim and y>0 else .75 if rim else 1.15),255),2)
def column():
    o=Obj(32,32); drum(o,22,3,0,3,10); drum(o,16,14,3,0,1); drum(o,20,3,17,9,3); return o
if __name__ == "__main__":
    o = column(); o.rgb = np.clip(o.rgb * GAIN, 0, 255); f, _ = o.images()
    Image.fromarray(f).save(W + "tier1_walls/tier1_wall_column.png")
    Image.fromarray(contact(f[..., 3] > 10)).save(W + "tier1_walls/tier1_wall_column_contact.png")

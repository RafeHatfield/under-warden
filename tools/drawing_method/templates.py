"""Templates for the art generator: the object's structure and angle, for it to paint over.

    python3 tools/drawing_method/templates.py          # writes generated/templates/

The generator cannot be told an angle (docs/OBJECT-PROJECTION-RULING.md), so the angle, the outline and every
band, hoop, plank and rope are drawn here by the drawing method, and the generator is asked for surface only.
Per object: <name>.png (native size, what the room shows), <name>_init.png (twice the size, with grain, what
the generator gets) and <name>_planes.png (red = front, green = top, blue = side: how the result is split
into the method's layers). To add an object, write a function that returns an Obj and add it to ALL.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import objects as ob
from oblique import *

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "generated", "templates")
R = ob.R
# Aged wood, less orange than the stand-ins': the lamp adds the warmth. Section 11, "Wood color".
OAK, OAK_D, GREY_W, PALE_W = (104, 88, 62), (72, 60, 44), (98, 92, 78), (124, 106, 76)
STEEL, STEEL_L, HEMP, END = (58, 58, 60), (112, 112, 112), (142, 124, 88), (138, 118, 84)


def planks(w, h, col, seams, kind="woodh"):
    """A front of horizontal boards: a dark line at each seam row, a light one under it."""
    a = R(w, h, col, kind)
    for y in seams:
        a[y, :, :3] *= .5
        if y + 1 < h: a[y + 1, :, :3] *= 1.12
    return a


def strap(a, x, w=3, col=STEEL):
    """An iron band down a front, with a rivet near each end."""
    a[:, x:x + w, :3] = col
    a[:, x, :3] = np.array(col) * 1.35; a[:, x + w - 1, :3] = np.array(col) * .7
    for y in (1, a.shape[0] - 2): a[y, x + 1, :3] = STEEL_L
    return a


def chest():
    """A box and a lid that overhangs it by 1, on two runners. The straps go up the front and over the top."""
    o = Obj(32, 32)
    for x in (3, 19): o.part(R(4, 2, OAK_D, "woodh"), x, z=0, d=1, D=12)
    body = planks(23, 9, OAK, (4,))
    lid = planks(25, 5, PALE_W, (), "woodh"); lid[-1, :, :3] *= .55
    for x in (4, 16): strap(body, x)
    for x in (5, 17): strap(lid, x)
    o.part(body, 2, z=1, d=1, D=13)
    o.part(lid, 1, z=9, d=0, D=15)
    lock = R(5, 6, STEEL, "iron"); lock[0, :, :3] = STEEL_L; lock[:, 0, :3] = np.array(STEEL) * 1.4
    lock[2:4, 2, :3] = (18, 16, 16); lock[5, :, :3] *= .6
    o.part(lock, 11, z=6, d=-1, D=1)
    return o


def barrel():
    """Staves, three hoops, an oval lid sunk in its rim. Round: no side (section 6)."""
    o = Obj(32, 32); h, e, cx = 17, 5.0, M + 15.5                           # stave height, half the lid's height
    half = lambda v: 9.6 + 1.5 * np.sin(np.pi * np.clip(v / h, 0, 1))      # the bulge
    base = o.g - 1 - e; tex = R(40, 40, OAK, "woodv")
    for y in range(int(base - h - e) - 1, o.g):
        for x in range(M, M + 32):
            v = y - (base - h)
            for _ in range(6):                                             # which height of the stave shows here?
                u = (x - cx) / half(v)
                if abs(u) > 1: break
                v = y - (base - h) - e * np.sqrt(1 - u * u)
            u = (x - cx) / half(v)
            lid = ((x - cx) / 9.6) ** 2 + ((y - (base - h)) / e) ** 2
            if lid <= 1.04:
                c = np.array(PALE_W) * (1.0 if lid > .66 else .86) * (1 + .04 * rng.normal())
                if lid <= .66 and (x - int(cx)) % 4 == 0: c = c * .66
                if .5 < lid <= .66 and y < base - h: c = c * .6              # the rim stands above the boards
                o.put(y, x, c, 2)
            elif abs(u) <= 1 and 0 <= v <= h + .5:
                ang = np.arcsin(np.clip(u, -1, 1)); st = (ang + np.pi / 2) / (np.pi / 7); f = 1.1 - .42 * abs(u) ** 2.4
                c = np.array(tex[int(v), int(st * 5) % 40, :3]) * (1 + .07 * ((int(st) * 5) % 3 - 1))
                if abs(np.arcsin(np.clip((x + .5 - cx) / half(v), -1, 1)) - ang) and int(st) != int((np.arcsin(np.clip((x + 1 - cx) / half(v), -1, 1)) + np.pi / 2) / (np.pi / 7)): c = c * .55
                for z in (1.5, 8, 14):                                      # hoops, 2 px, lit along the top
                    if z <= v < z + 2.4: c = np.array(STEEL) * (1.35 if v < z + 1 else .85)
                if v > h - .6: f *= .62
                o.put(y, x, c * f, 1)
    o.put(int(base - h + 2), int(cx) + 3, np.array((26, 22, 18)), 2)        # the bung
    return o


def _spike(o, foot, tip, ht, w, col, d=0, D=4, point=9):
    """A sharpened timber, leaning left or right: straight to the point, the cut end a little paler."""
    L = math.hypot(tip - foot, ht); ux, uz = (tip - foot) / L, ht / L; px, pz = -uz * w / 2, ux * w / 2; q = L - point; f = w / 2 / uz
    P = [(foot - f, 0), (foot + ux * q + px, uz * q + pz), (tip, ht), (foot + ux * q - px, uz * q - pz), (foot + f, 0)]
    a = poly(64, 32, [(x, 32 - y) for x, y in P], col, "woodv"); yy, xx = np.mgrid[0:32, 0:64]
    cut = (xx + .5 - foot) * ux + (31.5 - yy) * uz > L - 6; a[cut, :3] *= 1.32
    o.part(a, 0, d=d, D=D)


def barricade():
    """Five thick sharpened stakes, uneven and all leaning out the same way, each roped to one heavy log. The old one
    was three thin crossings on a pole, with blunt tips and floor showing through. Here the log closes the gap, every
    stake stands on its own foot, and nothing crosses in an X, which is what people called a sawhorse."""
    o = Obj(64, 32); S = ((14, 5, 23, 0), (24, 14, 27, 1), (35, 26, 24, 0), (46, 36, 27, 1), (56, 47, 24, 0))
    for f, t, h, k in S: _spike(o, f, t, h, 6, ((120, 101, 71), (96, 80, 57))[k], point=8)
    low = o.cls[o.g - 7:]; m = low == 2; o.rgb[o.g - 7:][m] *= .45; low[m] = 3                 # a foot has no top
    log = R(57, 6, (66, 55, 41), "woodh"); log[3, 5:30, :3] *= .78; o.part(log, 2, z=7, d=-6, D=6)
    for f, t, h, k in S:
        a = R(5, 8, HEMP); a[1::2, :, :3] *= .55; o.part(a, int(round(f + (t - f) * 10 / h - 2.5)), z=6, d=-7, D=1)
    return o


ALL = dict(chest=chest, barrel=barrel, barricade=barricade)


def built(name):
    """(native front+top+side sprite, plane map) with the plane map cut exactly as images() cuts the sprite."""
    o = ALL[name](); f, s = o.images(); assert not any(o.over), (name, "spills its tiles by", o.over)
    whole = np.where(s[..., 3:] > 0, s, f)
    p = np.zeros_like(whole); ys = s[..., 3] > 0
    xs = np.where(o.cls.any(0))[0]; bw = xs[-1] - xs[0] + 1; x0 = int(xs[0] - (o.W0 - bw) // 2)
    k = o.cls[-o.H0:, x0:x0 + o.W0]
    for v in (1, 2, 3): p[k == v] = [255 * (v == 1), 255 * (v == 2), 255 * (v == 3), 255]
    assert ((k == 3) == ys).all()
    return whole, p


def init(whole, name, grain=6):
    """What the generator is handed: twice the size, hard pixels, a little grain so the background remover
    does not take a flat face for background."""
    r = np.random.default_rng(sum(map(ord, name))); a = whole.astype(int); op = a[..., 3:] > 0
    a[..., :3] = np.clip(a[..., :3] + r.integers(-grain, grain + 1, a.shape[:2] + (1,)) * op, 0, 255)
    return a.astype(np.uint8).repeat(2, 0).repeat(2, 1)


def place(first, whole, planes):
    """Write one object as game tiles from its picture and its plane map: front and top, the right side by itself,
    and the shade at the foot. The same three files land.py writes. Returns the ids."""
    A = ob.ROOT + "/src/Presentation/assets/tier1_ashlar/tier1_ashlar_"; H, W = whole.shape[:2]; i = first
    k = planes[..., 2] > 0; f = whole.copy(); f[k] = 0; s = whole.copy(); s[~k] = 0
    for r in range(0, H, 32):
        for c in range(0, W, 32):
            Image.fromarray(f[r:r + 32, c:c + 32]).save(f"{A}{i}.png")
            if s[r:r + 32, c:c + 32, 3].any(): Image.fromarray(s[r:r + 32, c:c + 32]).save(f"{A}{i}_side.png")
            i += 1
    Image.fromarray(contact(whole[..., 3] > 10)[H - 32:]).save(f"{A}{i - W // 32}_contact.png")
    return list(range(first, i))


if __name__ == "__main__":
    i = 9960                                                                # 9960 to 9963: the templates themselves
    os.makedirs(OUT, exist_ok=True)
    for n in ALL:
        w, p = built(n)
        for suffix, a in (("", w), ("_planes", p), ("_init", init(w, n))): Image.fromarray(a).save(f"{OUT}/{n}{suffix}.png")
        ys, xs = np.where(w[..., 3] > 0); ids = place(i, w, p); i = ids[-1] + 1
        print(n, ids, "columns", xs.min(), xs.max(), "rows", ys.min(), ys.max())

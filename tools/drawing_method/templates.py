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


# ── round two: air between parts, thin metal, cloth, steel against a wall, a tall stone ─────────
BRASS_O, BRASS_D, WAX_O, BLADE, BLADE_D = (138, 114, 66), (92, 74, 42), (178, 168, 138), (150, 152, 152), (96, 98, 102)
ROCK, ROCK_D, RED, BONE_O = (118, 113, 100), (92, 88, 78), (108, 42, 36), (166, 156, 128)


def shape(rows, key, k=None):
    """A small front drawn as text: one letter per pixel, '.' is air, key gives each letter its color."""
    a = np.zeros((len(rows), max(map(len, rows)), 4))
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c in key: a[y, x, :3] = key[c]; a[y, x, 3] = 255
    if k: n = fill(a.shape[1], a.shape[0], (100, 100, 100), k); a[..., :3] *= n[..., :3] / 100
    return a


def chair():
    """Four legs, a plank seat, and a ladder back that floor shows through. Parts go in back to front."""
    o = Obj(32, 32); x, w = 6, 17
    leg = lambda lx, h, d, c: o.part(R(3, h, c, "woodv"), lx, d=d, D=3)
    leg(x, 9, 12, OAK_D); leg(x + w - 3, 9, 12, OAK_D)
    o.part(R(w - 4, 2, OAK_D, "woodh"), x + 2, z=3, d=12, D=2)                                  # rung between the back legs
    post = lambda lx: o.part(np.vstack([R(3, 2, PALE_W), R(3, 14, OAK, "woodv")]), lx, z=9, d=12, D=3)
    post(x); post(x + w - 3)
    o.part(planks(w - 4, 4, PALE_W, (3,)), x + 2, z=20, d=12, D=2)                              # top rail, then a slat
    o.part(planks(w - 4, 3, OAK, (2,)), x + 2, z=14, d=12, D=2)
    leg(x, 8, 0, OAK); leg(x + w - 3, 8, 0, OAK)
    seat = planks(w + 2, 3, PALE_W, (2,)); o.part(seat, x - 1, z=8, d=0, D=14)
    for y, c in ((8, .7), (9, .7)):                                                             # one gap between the seat boards
        t = np.where((o.cls == 2).any(1))[0]
    r = [y for y in t if (o.cls[y] == 2).sum() > w - 4]; m = r[len(r) // 2]; o.rgb[m][o.cls[m] == 2] *= .66
    for px in (x + 1, x + w - 2): o.dot(px, 10, STEEL)
    return o


def candle_stand():
    """Three candles on one pole. Everything is thin, so the round foot has to hold it down."""
    o = Obj(32, 32); c = 15
    o.round(15, 2, c - 7, BRASS_D, kind="iron", lid=BRASS_O); o.round(8, 2, c - 3, BRASS_O, z=4, d=0, kind="iron", lid=BRASS_O)
    pole = R(3, 13, BRASS_O, "iron"); pole[:, 2, :3] *= .55; pole[:, 0, :3] *= 1.2; o.part(pole, c - 1, z=6, d=0, D=1)
    o.part(R(5, 2, BRASS_O, "iron"), c - 2, z=10, d=0, D=1)                                     # a knop halfway up
    arm = shape(["l.................l", "lb...............bl", ".bbb....bbb....bbb.", "..dbbbbbbbbbbbbbd..", "....ddddddddddd...."],
                dict(l=tuple(q * 1.15 for q in BRASS_O), b=BRASS_O, d=BRASS_D)); o.part(arm, c - 9, z=14, d=0, D=1)
    for x, z in ((c - 10, 18), (c + 7, 18), (c - 2, 19)):
        o.part(R(5 if x == c - 2 else 4, 1, BRASS_O, "iron"), x, z=z, d=0, D=0); q = x + (1 if x == c - 2 else 0)
        wax = R(3, 5, WAX_O); wax[:, 2, :3] *= .74; wax[0, 1, :3] *= 1.12; o.part(wax, q, z=z + 1, d=0, D=1)
        for dx, dz, k in ((1, 6, (240, 176, 74)), (1, 7, (252, 220, 130)), (1, 8, (236, 150, 62))): o.dot(q + dx, z + dz, k)
    return o


def banner():
    """Hung on the wall: front only, a rod 2 deep, no taller than the wall's front."""
    o = Obj(32, 32, foot=1)
    w, h = 20, 14; a = R(w, h, RED, "cloth"); xs = np.arange(w)
    a[..., :3] *= (1 + .16 * np.sin(xs * .95 + .6))[None, :, None]; a[1:3, :, :3] *= .72                        # folds, and shade under the rod
    a[:, [1, w - 2], :3] = BRASS_O; a[:, [0, w - 1], :3] *= .7
    for x, cut in enumerate((4, 2, 1, 0, 0, 2, 3, 1, 0, 0, 0, 1, 1, 3, 1, 0, 0, 1, 2, 4)): a[h - cut:, x, 3] = 0       # torn hem
    skull = shape([".bbbbb.", "bbbbbbb", "bdbbbdb", "bddbddb", ".bbdbb.", ".bdbdb."], dict(b=BONE_O, d=(44, 22, 20)))
    k = skull[..., 3] > 0; a[3:9, 7:14][k] = skull[k]
    o.part(a, 6, z=0, d=0, D=0)
    rod = R(26, 2, OAK_D, "woodh"); rod[:, [0, 1, -2, -1], :3] = BRASS_O; o.part(rod, 3, z=14, d=0, D=2)
    for x in (8, 15, 22): o.part(R(2, 3, STEEL), x, z=13, d=0, D=0)
    return o


def weapon_rack():
    """Against a wall, so 8 deep at most: a dark back board, a sword, an axe and a mace, and a ledge that stands on the floor."""
    o = Obj(32, 32); x, w = 1, 28
    back = planks(w, 23, (44, 35, 26), (6, 13)); back[:, [0, 1, -2, -1], :3] = np.array(OAK) * .9; o.part(back, x, z=0, d=5, D=3)
    o.part(R(w, 2, OAK, "woodh"), x, z=16, d=4, D=1)                                           # the bar the heads rest on
    K = dict(s=(186, 188, 184), d=(118, 120, 124), w=(140, 118, 82), b=BRASS_O, i=(104, 104, 108), l=(164, 164, 162))
    o.part(shape(["..s..", ".ssd.", ".ssd.", ".ssd.", ".ssd.", ".ssd.", ".ssd.", ".ssd.", ".ssd.", ".ssd.", "bbbbb", "..w..", "..w..", "..w..", ".bbb."], K), x + 3, z=4, d=3)
    o.part(shape(["....ww..", "..s.ww..", ".ssiwwi.", "sssiwwii", "sssiwwii", "dssiwwi.", ".ds.ww..", "..d.ww.."] + ["....ww.."] * 8, K), x + 10, z=4, d=3)
    o.part(shape(["..l.l..", ".lliil.", "lliiiil", ".liiii.", "liiiiil", ".liiii.", "..i.i.."] + ["..ww..."] * 9, K), x + 19, z=4, d=3)
    o.part(planks(w, 4, OAK, (3,)), x, z=0, d=0, D=7)
    for q in (2, w - 4): o.dot(x + q, 2, STEEL_L).dot(x + q + 1, 2, STEEL)
    return o


def standing_stone():
    """One rough front over two squares. Its slant is set by depth, not height."""
    o = Obj(32, 64); w, h = 19, 47
    a = poly(w, h, [(1, h), (0, 33), (1, 20), (2, 9), (5, 2), (9, 0), (14, 2), (16, 6), (17, 17), (19, 30), (19, h)], ROCK, "stone")
    yy, xx = np.mgrid[0:h, 0:w]; a[..., :3] *= (1.08 - .16 * (xx / w))[..., None]; a[36:, :, :3] *= .86
    for y, x in ((14, 3), (15, 3), (16, 4), (17, 4), (18, 5), (27, 15), (28, 14), (29, 14), (30, 13), (31, 13), (32, 12), (6, 11), (7, 12), (8, 12)): a[y, x, :3] *= .5; a[y, x - 1, :3] *= 1.14
    rune = ["..#..", "..#..", "#.#.#", ".###.", "..#..", ".#.#.", "#...#"]
    for y, r in enumerate(rune):
        for x, c in enumerate(r):
            if c == "#": a[13 + 2 * y:15 + 2 * y, 7 + x, :3] *= .42
    base = poly(27, 5, [(0, 5), (2, 1), (8, 0), (19, 1), (25, 0), (27, 5)], ROCK_D, "stone"); o.part(base, 1, z=0, d=0, D=11)
    o.part(a, 4, z=2, d=3, D=11)
    for z in (9, 12):
        rp = R(20, 2, HEMP); rp[1, :, :3] *= .55; rp[0, ::3, :3] *= .75; o.part(rp, 4, z=z, d=2, D=1)
    o.part(R(3, 6, HEMP, "woodv"), 8, z=4, d=2, D=1)
    return o


ALL = dict(chest=chest, barrel=barrel, barricade=barricade, chair=chair, candle_stand=candle_stand, banner=banner,
           weapon_rack=weapon_rack, standing_stone=standing_stone)
# first tile id of the template, and of the generated one
IDS = dict(chest=(9960, 9970), barrel=(9961, 9971), barricade=(9962, 9972), chair=(9980, 9990), candle_stand=(9981, 9991),
           banner=(9982, 9992), weapon_rack=(9983, 9993), standing_stone=(9984, 9994))
HUNG = {"banner"}                                                           # on the wall: no shade at a foot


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


def place(first, whole, planes, foot=True):
    """Write one object as game tiles from its picture and its plane map: front and top, the right side by itself,
    and the shade at the foot. The same three files land.py writes. Returns the ids."""
    A = ob.ROOT + "/src/Presentation/assets/tier1_ashlar/tier1_ashlar_"; H, W = whole.shape[:2]; i = first
    k = planes[..., 2] > 0; f = whole.copy(); f[k] = 0; s = whole.copy(); s[~k] = 0
    for r in range(0, H, 32):
        for c in range(0, W, 32):
            Image.fromarray(f[r:r + 32, c:c + 32]).save(f"{A}{i}.png")
            if s[r:r + 32, c:c + 32, 3].any(): Image.fromarray(s[r:r + 32, c:c + 32]).save(f"{A}{i}_side.png")
            i += 1
    if foot: Image.fromarray(contact(whole[..., 3] > 10)[H - 32:]).save(f"{A}{i - W // 32}_contact.png")
    return list(range(first, i))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for n in ALL:
        w, p = built(n)
        for suffix, a in (("", w), ("_planes", p), ("_init", init(w, n))): Image.fromarray(a).save(f"{OUT}/{n}{suffix}.png")
        ys, xs = np.where(w[..., 3] > 0); ids = place(IDS[n][0], w, p, n not in HUNG)
        print(n, ids, "columns", xs.min(), xs.max(), "rows", ys.min(), ys.max())

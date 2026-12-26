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


# ── batch one: what the game places at every depth ──────────────────────────────────────────────
DARK_IN, GOLD, GOLD_L, BURLAP, IRON_D, EMBER = (30, 25, 21), (164, 128, 56), (214, 178, 92), (128, 110, 80), (52, 50, 50), (176, 74, 34)
S4 = dict(l=(146, 141, 126), m=(118, 113, 100), d=(88, 84, 74), k=(46, 44, 40), s=(164, 160, 146))                  # carved stone, lit to dark


def lines(o, x, z, h, d, D, w, along=(), across=(), k=.6):
    """Seams on the top of a part already laid down: `along` runs back with the slant from these columns of the front,
    `across` runs left to right at these steps back."""
    X, Y, t = M + x + rn(K * d), o.g - z - h - rn(K * d), rn(K * D)
    for j in range(1, t + 1):
        for xx in range(w):
            if (xx in along or j in across) and o.cls[Y - j, X + xx + j] == 2: o.rgb[Y - j, X + xx + j] *= k


def crate():
    """Nailed boards in a frame: a dark gap inside the frame, one cross board, nail heads at the corners."""
    o = Obj(32, 32); w, h = 22, 16; a = planks(w, h, OAK, (6, 9)); a[3:-3, 3:-3, :3] *= .8
    for y, x in ((slice(0, 3), slice(None)), (slice(h - 3, h), slice(None)), (slice(None), slice(0, 3)), (slice(None), slice(w - 3, w))):
        a[y, x, :3] = R(w, h, PALE_W, "woodh")[y, x, :3]
    a[3, 3:-3, :3] *= .45; a[3:-3, 3, :3] *= .6; a[h - 4, 3:-3, :3] *= .8; a[3:-3, [2, w - 3], :3] *= .8; a[h - 3, :, :3] *= 1.1
    for i in range(16):                                                                                          # the brace
        x, y = 3 + i, int(12.5 - i * .62)
        if 3 <= x < w - 3:
            for q in (0, 1, 2):
                if 3 <= y - q < h - 3: a[y - q, x, :3] = np.array(PALE_W) * (.98 if q else .62)
    for y in (1, h - 2):
        for x in (1, w - 2): a[y, x, :3] = STEEL
    o.part(a, 1, z=0, d=0, D=15); lines(o, 1, 0, h, 0, 15, w, along=(6, 11, 16)); return o


def shelf():
    """Against a wall: two boards, mostly empty. A jar, a small box, a coil of rope and a folded cloth."""
    o = Obj(32, 32); x, w, h = 1, 27, 20
    o.part(planks(w, h, (46, 37, 28), (5, 14)), x, d=3, D=5)
    for lx in (x, x + w - 2): o.part(R(2, h, OAK, "woodv"), lx, d=0, D=8)
    jar = lambda c: shape([".ww.", ".cc.", "lccd", "lccd", "lccd", "cccd"], dict(w=(150, 134, 100), c=c, l=tuple(q * 1.35 for q in c), d=tuple(q * .62 for q in c)))
    o.part(jar((84, 98, 84)), x + 4, z=11, d=1); o.part(jar((112, 78, 54)), x + 9, z=11, d=1)
    o.part(planks(8, 5, (96, 78, 52), (2,)), x + 16, z=11, d=1)
    o.part(shape([".hhhhh.", "hdhhhdh", "hhdddhh", ".hhhhh."], dict(h=HEMP, d=tuple(q * .5 for q in HEMP))), x + 4, z=2, d=1)
    o.part(shape(["rrrrrrrr", "RRRRRRRR", "rrrrrrrr", "RRRRRRRR"], dict(r=(104, 52, 44), R=(70, 36, 32))), x + 15, z=2, d=1)
    for z in (0, 9): o.part(R(w, 2, OAK, "woodh"), x, z=z, d=0, D=0)
    o.part(R(w, 2, PALE_W, "woodh"), x, z=h - 1, d=0, D=8); return o


def sack():
    """Soft and full, tied at the neck. Rounded, so no side: light from the front, darker to its edges and foot."""
    o = Obj(32, 32); w, h = 22, 25; pts = [(4, 25), (1, 22), (0, 16), (2, 11), (6, 8), (8, 6), (6, 2), (8, 0), (11, 2), (14, 0), (16, 1), (14, 6), (16, 8), (20, 12), (22, 17), (21, 22), (18, 25)]
    a = poly(w, h, pts, BURLAP); yy, xx = np.mgrid[0:h, 0:w]; u = (xx - 10) / 11.5; v = (yy - 16) / 9.5
    f = np.where(yy > 7, 1.2 - .34 * (u * u + .7 * v * v) - .1 * u, .98); weave = 1 + .022 * (((xx + yy) % 2) * 2 - 1)
    a[..., :3] *= (f * weave)[..., None]
    for (x0, y0), (x1, y1) in (((9, 8), (5, 16)), ((13, 8), (16, 15)), ((11, 9), (11, 13)), ((4, 20), (9, 22)), ((18, 19), (14, 22))):    # folds
        for q in np.linspace(0, 1, 12): y, x = int(y0 + (y1 - y0) * q), int(x0 + (x1 - x0) * q); a[y, x, :3] *= .74
    a[2, 9:14, :3] *= .55; a[6:8, 7:15, :3] = np.array(HEMP) * np.array([1.05, .6])[:, None, None]                 # the mouth, and the tie
    a[14:19, 12:17, :3] *= .8; a[14, 12:17, :3] *= .8; a[14:19, 12, :3] *= .8                                      # a patch
    o.part(a, 4, z=0, d=0, D=0); return o


def brazier():
    """A bronze bowl of coals on three splayed iron legs with a ring low down. The flame is not drawn: the game lights it."""
    o = Obj(32, 32); c = 15
    leg = lambda x0, x1, d: o.part(poly(32, 15, [(x1, 0), (x1 + 3, 0), (x0 + 3, 15), (x0, 15)], IRON_D, "iron"), 0, z=0, d=d, D=2)
    leg(14, 14, 9); o.part(R(15, 1, STEEL, "iron"), c - 7, z=5, d=5, D=0); o.part(R(17, 1, STEEL, "iron"), c - 8, z=5, d=0, D=0)
    leg(4, 8, 0); leg(24, 20, 0)
    for v, w in enumerate((11, 17, 21, 24, 25, 25)):                                                              # the bowl, wider as it rises
        o.round(w, 2, c - w // 2, BRASS_O if v < 5 else tuple(q * 1.15 for q in BRASS_O), z=10 + v, d=0, kind="iron", lid=BRASS_D)
    cy = min(np.where((o.cls == 2).any(1))[0]) + 6; r = np.random.default_rng(5)
    for y in range(cy - 5, cy + 6):
        for x in range(M, M + 32):
            q = ((x + .5 - (M + c + .5)) / 10.6) ** 2 + ((y - cy) / 4.4) ** 2
            if q <= 1: k = r.random(); o.put(y, x, np.array((38, 33, 31) if k < .55 else (62, 50, 44) if k < .8 else EMBER) * (1 if q < .75 else .7), 2)
    return o


def bench():
    """Against a wall: one long worn slab on two blocks, an iron cramp holding a crack."""
    o = Obj(32, 32); x, w = 1, 28
    for bx in (x + 2, x + w - 8): o.part(R(6, 7, ROCK_D, "stone"), bx, z=0, d=1, D=6)
    a = R(w, 5, ROCK, "stone"); a[-1, :, :3] *= .7; a[0, 9:19, :3] *= 1.1; a[1:, 20, :3] *= .5; a[2, 18:23, :3] = STEEL; a[2, [18, 22], :3] = STEEL_L
    o.part(a, x, z=7, d=0, D=8); return o


def _robed(w, h, sword):
    """A hooded, robed keeper, facing us and planted: hands on a sword point down, or folded into the sleeves."""
    P = lambda pts: [(x / 20 * w, y / 44 * h) for x, y in pts]; a = np.zeros((h, w, 4)); yy, xx = np.mgrid[0:h, 0:w]; X, Y = (xx + .5) / w * 20, (yy + .5) / h * 44
    def lay(pts, k):
        q = poly(w, h, P(pts), tuple(v * k for v in ROCK), "stone"); m = q[..., 3] > 0; a[m] = q[m]
        up = m & ~np.roll(m, 1, 0); up[0] = m[0]; dn = m & ~np.roll(m, -1, 0); a[up, :3] *= 1.2; a[dn, :3] *= .72
    lay([(3, 44), (5, 30), (3, 17), (5, 12), (10, 10), (15, 12), (17, 17), (15, 30), (17, 44)] if sword else [(.5, 44), (3, 30), (2.5, 19), (5, 14), (10, 12), (15, 14), (17.5, 19), (17, 30), (19.5, 44)], 1.)
    a[..., :3] *= np.where((Y > 25) & ((abs(X - 6.6) < .55) | (abs(X - 13.6) < .55) | (abs(X - 4.9) < .5) & (Y > 33)), .62 if sword else .8, 1)[..., None]
    lay([(6, 13), (5, 7), (7, 2), (10, 0), (13, 2), (15, 7), (14, 13), (10, 15)] if sword else [(4.5, 17), (4.5, 8), (7, 2), (10, 0), (13, 2), (15.5, 8), (15.5, 17), (10, 19)], 1.08)
    face = ((X - 10) / 2.7) ** 2 + ((Y - (8 if sword else 10)) / (3.9 if sword else 5)) ** 2 <= 1; a[face, :3] = (44, 42, 38); chin = face & (Y > (9.3 if sword else 11.4)); a[chin, :3] = np.array(ROCK) * .74
    e = 0 if sword else 1.5; lay([(3 - e, 16 + e), (6, 14 + e), (9.5, 19), (9.5, 25), (6, 25), (3 - e, 21)], 1.05); lay([(17 + e, 16 + e), (14, 14 + e), (10.5, 19), (10.5, 25), (14, 25), (17 + e, 21)], .86)
    if sword:
        for m, k in (((abs(X - 10) < 2.4) & (Y > 25) & (Y < 42), .5), ((abs(X - 10) < 1.4) & (Y > 25) & (Y < 41.4), 1.42), ((abs(X - 10) < 5) & (abs(Y - 24.6) < 1.1), 1.35), ((abs(X - 10) < 5) & (abs(Y - 26.4) < .7) & (abs(X - 10) > 1.4), .5),
                     ((abs(X - 10) < 1.1) & (abs(Y - 16) < 1.2), 1.35), ((abs(X - 10) < 2.2) & (abs(Y - 20.6) < 2.4), 1.22), ((abs(X - 10) < 2.2) & (abs(Y - 20.6) < .5), .7)): a[m & (a[..., 3] > 0), :3] = np.array(ROCK) * k
    else:
        for m, k in (((abs(X - 10) < .7) & (Y > 18) & (Y < 26), .55), ((abs(X - 10) < 6) & (abs(Y - 27) < 1.1), .55), ((abs(X - 10) < .7) & (Y > 30), .65)): a[m & (a[..., 3] > 0), :3] *= k
    a[..., :3] *= (1.12 - .3 * X / 20)[..., None]; return a


def _plinth(o, w, h):
    p = R(w + 4, 3, ROCK_D, "stone"); o.part(p, 4, z=0, d=0, D=14); q = R(w, h, ROCK, "stone"); q[h // 2, 3:-3, :3] *= .5; o.part(q, 6, z=3, d=2, D=10)


def statue():
    """Two squares tall, like the standing stone: a hooded keeper, both hands on a sword that stands point down."""
    o = Obj(32, 64); _plinth(o, 18, 6); o.part(_robed(20, 46, True), 5, z=9, d=5, D=6, side=.6); return o


def statue_small():
    """The same keeper in one square, for low or crowded rooms: hands folded into the sleeves, no sword to misread as a cross."""
    o = Obj(32, 32); _plinth(o, 16, 2); o.part(_robed(17, 23, False), 6, z=5, d=3, D=4, side=.6); return o


def altar():
    """Two squares wide, as walked: a slab on a block, a stained cloth, a bowl and two candle stubs."""
    o = Obj(64, 32); x, w = 6, 46
    o.part(R(w + 4, 4, ROCK_D, "stone"), x - 2, z=0, d=0, D=22)
    b = R(w - 4, 6, ROCK_D, "stone"); b[:, [10, 31], :3] *= .55; b[2, 9:12, :3] = STEEL; b[2, 30:33, :3] = STEEL; o.part(b, x + 2, z=4, d=2, D=16)
    a = R(w, 5, ROCK, "stone"); a[-1, :, :3] *= .7; o.part(a, x, z=10, d=0, D=20); lines(o, x, 10, 5, 0, 20, w, along=(12,), k=.75)
    X, Y, t = M + x, o.g - 15, rn(K * 20); cl = R(14, 14, RED, "cloth")
    for j in range(1, t + 1): o.rgb[Y - j, X + 16 + j:X + 30 + j] = cl[j, :, :3] * 1.22                                 # cloth over the top, then down the front
    f = R(14, 11, RED, "cloth"); f[-1, :, :3] = BRASS_O; f[:, [0, 13], :3] = np.array(BRASS_O) * .85
    f[2:9, 5:9, :3] *= .62; f[8:10, 6, :3] *= .62; o.part(f, x + 16, z=4, d=-1, D=0)
    o.round(11, 4, x + 17, BRASS_O, z=15, d=8, kind="iron", lid=(52, 20, 18))
    for cx, h in ((x + 5, 6), (x + 38, 4)):
        q = R(5, h, WAX_O); q[:, 4, :3] *= .7; q[:, 3, :3] *= .86; q[-1, :, :3] *= .8; o.part(q, cx, z=16, d=8, D=1)
        for dz, k in ((h + 17, (240, 176, 74)), (h + 18, (252, 220, 130)), (h + 19, (236, 150, 62))): o.dot(cx + 2, dz, k, d=8)
    return o


def fountain():
    """A round stone basin of still, dark water, with a small bowl on a pillar in its middle."""
    o = Obj(32, 32); c = 15
    o.round(30, 2, c - 14, ROCK_D, kind="stone", lid=ROCK_D); o.round(28, 7, c - 13, ROCK, z=1, d=0, kind="stone", lid=ROCK)
    t = o.cls == 2; ys, xs = np.where(t); cy, cx = (ys.min() + 7), M + c + .5; r = np.random.default_rng(9)
    for x in range(M, M + 32):
        for y in range(cy - 7, cy + 8):
            q = ((x + .5 - cx) / 11.6) ** 2 + ((y - cy) / 5.3) ** 2
            if q <= 1: k = .55 if y < cy - 2 and q > .55 else 1; o.put(y, x, np.array((42, 56, 58)) * k * (1 + .05 * r.normal()), 2)
    for x0, x1, y in ((c - 7, c - 3, 3), (c + 4, c + 8, 2), (c - 1, c + 3, 4)): o.rgb[cy + y, M + x0:M + x1] = (74, 92, 92)      # still water catches a little light
    f = o.cls == 1
    for x in (c - 8, c, c + 8): o.rgb[:, M + x][f[:, M + x]] *= .62
    z = o.g - cy - 3
    o.round(8, 8, c - 3, ROCK, z=z, d=0, kind="stone", lid=ROCK); o.round(16, 3, c - 7, ROCK, z=z + 6, d=0, kind="stone", lid=ROCK)
    top = min(np.where((o.cls == 2).any(1))[0]) + 4
    for x in range(M, M + 32):
        for y in range(top - 3, top + 4):
            if ((x + .5 - cx) / 5.6) ** 2 + ((y - top) / 2.4) ** 2 <= 1: o.put(y, x, np.array((42, 56, 58)), 2)
    return o


def planter():
    """Against a wall: a stone trough with a band, dry earth, and what is left of a plant."""
    o = Obj(32, 32); x, w = 2, 26; a = R(w, 9, ROCK, "stone"); a[2, :, :3] *= .6; a[3, :, :3] *= 1.1; a[-1, :, :3] *= .7
    for q in (5, 19): a[:, q:q + 2, :3] = STEEL; a[0, q:q + 2, :3] = STEEL_L
    o.part(a, x, z=0, d=0, D=8); X, Y = M + x, o.g - 9
    for j in (1, 2): o.rgb[Y - j, X + 2 + j:X + w - 2 + j] = np.array((58, 46, 34)) * (1 if j == 1 else .8)
    T = dict(b=(134, 112, 78), d=(88, 70, 50), g=(120, 118, 76), y=(150, 134, 86))         # pale, or it is lost against the wall
    o.part(shape(["....g.............", "...gg.....b.......", ".y..b....bb..y....", ".yy.b....b..yy....", "..y.bb..bb..b..g..", "..bb.b..b..bb.gg..", "...b.bb.b..b..b...", "...bb.b.bb.b.bb...", "g...b.bb.b.bbb....", "gb..bb.b.bbbb.....", ".bb..b.bbbb...yy..", "..bb.bb.bb...bby..", "...bbbb.bb.bbb....", "....ddbbbddd......", ".....ddbbdd......."], T), x + 4, z=9, d=4, D=0)
    return o


def candle():
    """Three tallow stubs melted into one pool, so that it reads on a phone. One alone is six pixels wide."""
    o = Obj(32, 32); c = 15; W2 = tuple(q * .82 for q in WAX_O)
    o.round(20, 1, c - 9, W2, lid=W2)
    for x, w, h, d in ((c - 1, 6, 11, 9), (c - 7, 6, 7, 3), (c + 3, 5, 5, 1)):
        o.round(w, h, x, WAX_O, z=0, d=d, kind="woodv", lid=tuple(q * 1.08 for q in WAX_O)); q = x + w // 2 - 1 + rn(K * d) - rn(K * d)
        z = h + 2; o.dot(q, z, (52, 40, 30), d)
        for i, k in enumerate(((236, 150, 62), (252, 220, 130), (246, 190, 88), (236, 150, 62))): o.dot(q, z + 1 + i, k, d); (i in (0, 1)) and o.dot(q + 1, z + 1 + i, tuple(v * .92 for v in k), d)
    return o


CHIP, CHIP_D = (108, 108, 102), (84, 84, 82)                                  # a little cooler than the floor, or it vanishes into it


def _rubble(S, seed):
    """Low broken stone: you walk over it, so nothing stands taller than a boot. Each lump is (x, width, back, height, tone)."""
    o = Obj(32, 32)
    for i, (x, w, d, h, t) in enumerate(S):
        r = np.random.default_rng(seed * 50 + i); j = lambda a: a + r.uniform(-.8, .8)
        a = poly(w, h, [(j(.5), h), (0, j(h * .5)), (j(w * .25), 0), (j(w * .7), j(.6)), (w, j(h * .4)), (j(w - .5), h)], (CHIP, CHIP_D, (92, 90, 80))[t], "stone")
        o.part(a, x, d=d, D=5 if w > 6 else 3)
    return o


def rubble(): return _rubble([(9, 9, 20, 6, 0), (20, 6, 16, 4, 1), (3, 7, 12, 5, 2), (12, 11, 6, 8, 0), (25, 4, 5, 3, 2), (6, 5, 2, 3, 1), (20, 6, 0, 4, 0)], 1)
def rubble_slab():
    """One broken floor block, split in two, and its chips."""
    o = Obj(32, 32)
    a = poly(13, 5, [(0, 5), (0, 1), (2, 0), (12, 0), (11, 2), (13, 3), (11, 5)], CHIP, "stone"); o.part(a, 3, d=9, D=18)
    b = poly(8, 4, [(1, 4), (0, 2), (2, 1), (1, 0), (8, 0), (8, 4)], CHIP_D, "stone"); o.part(b, 18, d=0, D=9)
    for x, w, d, h in ((6, 4, 1, 2), (1, 3, 4, 2), (21, 4, 22, 3)): o.part(poly(w, h, [(0, h), (.6, 0), (w - .4, .3), (w, h)], CHIP, "stone"), x, d=d, D=3)
    return o
def rubble_chips(): return _rubble([(3, 5, 24, 3, 1), (17, 8, 20, 5, 0), (9, 4, 16, 3, 2), (2, 7, 6, 4, 0), (22, 5, 7, 3, 1), (12, 6, 3, 4, 1), (20, 4, 0, 2, 2), (8, 3, 0, 2, 0)], 3)


def signpost():
    """One thick post wedged in stones, a wide board strapped to it, and writing too worn to read from here."""
    o = Obj(32, 32); x = 3
    o.part(R(4, 28, OAK_D, "woodv"), 13, z=0, d=4, D=4)
    a = planks(25, 13, PALE_W, (6,)); a[[0, -1], :, :3] *= .82; a[0, 0, 3] = a[-1, -1, 3] = a[-1, 0, 3] = 0; a[0:2, 24, 3] = 0
    for y, w in ((3, ((4, 9), (15, 21))), (9, ((4, 7), (15, 18), (19, 22)))):
        for q, e in w: a[y, q:e, :3] *= .42
    a[:, 10:14, :3] = np.array(STEEL) * 1.05; a[:, 10, :3] *= 1.3; a[:, 13, :3] *= .7
    for y in (2, 10): a[y, 11, :3] = STEEL_L
    o.part(a, x, z=13, d=2, D=2)
    for q in ((9, 7, 5, 1), (16, 7, 4, 0), (12, 8, 5, 1)): o.part(poly(q[1], q[2], [(0, q[2]), (1, 1), (3, 0), (q[1] - 1, 1), (q[1], q[2])], (ROCK, ROCK_D)[q[3]], "stone"), q[0], z=0, d=1 if q[0] != 12 else 0, D=5)
    return o


def _chest_open(gold):
    """The chest Rafe liked, lid up. Its body is that chest's own pixels, so the two are one chest; only the lid's inside and
    what is in it are new. The left edge is pinned, so nothing jumps when it opens."""
    A = ob.ROOT + "/src/Presentation/assets/tier1_ashlar/tier1_ashlar_9970"; L = lambda q: np.asarray(Image.open(A + q + ".png").convert("RGBA")).astype(float)
    f, s = L(""), L("_side"); o = Obj(32, 32); o.at = M; pale, oak = np.array((112, 92, 64)), np.array((88, 72, 50))
    lid = planks(25, 13, tuple(oak * .72), (4, 8)); lid[[0, -1], :, :3] = pale; lid[:, [0, 1, 23, 24], :3] = pale * .94; lid[1, 2:23, :3] *= .5; lid[1:12, 2, :3] *= .6
    for x in (5, 17): lid[1:, x:x + 3, :3] = np.array(STEEL) * .9; lid[1:, x, :3] = np.array(STEEL) * 1.2
    o.part(lid, 1, z=9, d=14, D=5)
    for x in (3, 19): o.part(R(4, 2, OAK_D, "woodh"), x, z=0, d=1, D=12)
    body = f[20:29, 2:25].copy(); body[..., 3] = 255; body[0, :, :3] = pale * 1.1; o.part(body, 2, z=1, d=1, D=13, top=1.0)
    t = rn(K * 13)
    for j in range(1, t + 1):                                                                                          # the hollow
        y = o.g - 10 - j
        for x in range(23):
            X = M + 2 + x + j
            if 1 <= x < 22 and j < t: o.put(y, X, np.array(DARK_IN) * (1.7 if x == 1 else 1.0 if j < 3 else 1.35), 1)
            else: o.put(y, X, pale * (1.05 if j < t else .7), 2)
    for y in range(32):                                                                                                 # the liked chest's own side, below the rim
        for x in range(25, 32):
            j = x - 24
            if s[y, x, 3] and 21 - j <= y <= 28 - j and o.cls[y + M, x + M] == 3: o.rgb[y + M, x + M] = s[y, x, :3]
    if gold:
        r = np.random.default_rng(3); h = [2, 3, 4, 5, 5, 6, 6, 7, 7, 6, 6, 7, 6, 5, 5, 4, 4, 3, 2]; g = np.zeros((7, 19, 4))
        for x, n in enumerate(h): g[7 - n:, x, 3] = 255
        k = r.random((7, 19, 1)); g[..., :3] = np.where(k > .72, np.array(GOLD_L), np.where(k > .28, np.array(GOLD), np.array(GOLD) * .62)); g[1:3, 7:10, :3] = np.array(((206, 200, 180),) * 3) * np.array([[[1.]], [[.6]]])
        o.part(g, 4, z=9, d=4, D=0, seam=False)
    return o


def chest_open(): return _chest_open(True)
def chest_empty(): return _chest_open(False)


ALL = dict(chest=chest, barrel=barrel, barricade=barricade, chair=chair, candle_stand=candle_stand, banner=banner,
           weapon_rack=weapon_rack, standing_stone=standing_stone, crate=crate, shelf=shelf, sack=sack, brazier=brazier, bench=bench,
           statue=statue, statue_small=statue_small, altar=altar, fountain=fountain, planter=planter, candle=candle, rubble=rubble,
           rubble_slab=rubble_slab, rubble_chips=rubble_chips, signpost=signpost, chest_open=chest_open, chest_empty=chest_empty)
# first tile id of the template, and of the generated one
IDS = dict(chest=(9960, 9970), barrel=(9961, 9971), barricade=(9962, 9972), chair=(9980, 9990), candle_stand=(9981, 9991),
           banner=(9982, 9992), weapon_rack=(9983, 9993), standing_stone=(9984, 9994))
_i = 9900                                                                   # batch one: 9900 up, and the generated one 20 above it
for _n in list(ALL)[8:]: IDS[_n] = (_i, _i + 20); _i += 2 if _n in ("statue", "altar") else 1
PILLAR = _i                                                                 # not a template: the walls' round column, as it is
HUNG = {"banner"}                                                           # on the wall: no shade at a foot


def built(name):
    """(native front+top+side sprite, plane map) with the plane map cut exactly as images() cuts the sprite."""
    o = ALL[name](); f, s = o.images(); assert not any(o.over), (name, "spills its tiles by", o.over)
    whole = np.where(s[..., 3:] > 0, s, f)
    p = np.zeros_like(whole); ys = s[..., 3] > 0
    x0 = o.left(np.where(o.cls.any(0))[0])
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
    for q in ("", "_contact"): Image.open(ob.ROOT + f"/src/Presentation/assets/tier1_walls/tier1_wall_column{q}.png").save(ob.ROOT + f"/src/Presentation/assets/tier1_ashlar/tier1_ashlar_{PILLAR}{q}.png")
    print("pillar", [PILLAR], "the round column, copied")

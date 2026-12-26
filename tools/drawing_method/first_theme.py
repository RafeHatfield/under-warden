"""Templates for the first theme's own rooms (floors 1 to 6): library, kitchen, bedroom, armory, forge, crypt, prison,
throne room, laboratory, sewer and mushroom cave. templates.py writes and numbers them. What each thing is comes from its
description in config/props.yaml: the armor stand is bare, the cage door hangs open, the bed is a straw pallet."""
from kit import *

# Iron here is drawn a little blue: under the orange lamp plain grey turns tan, and a breastplate reads as a shirt.
IRON2, IRON2_L, IRON2_D, SOOT = (72, 80, 92), (114, 126, 142), (48, 53, 62), (36, 33, 31)
CLAY, STRAW, GLASS, GLASS_L = (112, 92, 78), (150, 132, 84), (104, 124, 116), (166, 182, 172)
FUNGUS, FUNGUS_D, GLOW, VINE, VINE_D = (152, 146, 130), (112, 98, 80), (104, 142, 134), (118, 124, 88), (76, 82, 58)


# ── three shapes the first two batches did not need ─────────────────────────────────────────────
def turned(o, cx, z, widths, col, d=0, rough=.05, bands={}, shoulder=1.24, flat=4.6):
    """A round thing turned on a wheel: one width for each row, from its foot up. No side. Where it narrows, the shoulder
    below catches the light, as a lid does. `bands` paints whole rows lighter or darker, and they curve with the foot."""
    n = rn(K * d); g = np.random.default_rng(int(cx * 11 + z)); X = M + cx + n + .5; grain = 1 + rough * g.normal(0, 1, 64)
    for v, w in enumerate(widths):
        r = w / 2; e = max(1., w / flat); cy = o.g - z - n - v - 1 - e
        for y in range(int(cy - e) - 1, o.g):
            for x in range(int(X - r) - 1, int(X + r) + 2):
                u = (x + .5 - X) / r if w % 2 == 0 else (x - X + .5) / r
                if abs(u) > 1: continue
                drop = e * math.sqrt(1 - u * u); q = y - cy
                if q > drop + .5 or q < -drop - .5: continue
                if q >= drop - .5: f = (1.1 - .12 * u - .42 * abs(u) ** 2.2) * bands.get(v, 1); f *= .62 if v == 0 or abs(u) > .93 else 1; k = 1
                else: f = shoulder; k = 2
                o.put(y, x, np.array(col) * f * grain[(x * 7 + y * 3) % 64], k)
    return o


def flat(o, a, x, z=0, d=0):
    """Something too thin to shade: put down as it is, with no darker edges."""
    n = rn(K * d); h = len(a)
    for y, q in zip(*np.where(a[..., 3] > 0)): o.put(o.g - z - n - h + y, M + x + n + q, a[y, q, :3], 1)
    return o


def ball(o, cx, z, r, col, d=0, up=1., down=1., cut=0):
    """A BALL: a plain circle, whichever way you look at it, so no top and no side. Its shading is all that makes it round:
    lightest a third of the way down from the top and a little left, darkest underneath. `up` and `down` stretch its two
    halves, which makes a mushroom's cap."""
    n = rn(K * d); X, Y = M + cx + n, o.g - z - n - r * down; g = np.random.default_rng(int(cx * 7 + z))
    for y in range(o.H):
        for x in range(o.W):
            u, v = (x + .5 - X) / r, (y + .5 - Y) / (r * (up if y + .5 < Y else down))
            q = u * u + v * v
            if q > 1: continue
            nz = math.sqrt(1 - q); l = max(0, -.42 * u - .62 * v + .66 * nz); f = .5 + .74 * l
            if q > .8 and v > -.1: f *= .72
            o.put(y, x, np.array(col) * f * (1 + .035 * g.normal()), 2 if v < -.35 else 1)
    return o


def on_top(o, x, z, d, D, rows, key):
    """Something drawn flat on a top: the first of `rows` is the one farthest back, and it leans with the slant."""
    X, Y, t = M + x + rn(K * d), o.g - z - rn(K * d), rn(K * D)
    for i, r in enumerate(rows):
        j = t - i
        for q, c in enumerate(r):
            if c in key and o.cls[Y - j, X + q + j] == 2: o.rgb[Y - j, X + q + j] = key[c]


def bottle(c, h=6, w=4, cork=True):
    """A small glass bottle, h tall."""
    k = dict(c=c, l=tuple(min(255, q * 1.55) for q in c), d=tuple(q * .6 for q in c), w=(150, 134, 100)); m = w - 2
    return shape((["." * ((w - 2) // 2) + "ww"] if cork else []) + ["." * ((w - 2) // 2) + "cd"] + ["l" + "c" * m + "d"] * (h - 3) + ["d" * w], k)


# ── library, kitchen and bedroom ────────────────────────────────────────────────────────────────
def table():
    """Two squares wide, as walked: thick scarred boards on four square legs, a bowl, a mug and a candle stub."""
    o = Obj(64, 32); x, w = 7, 44
    leg = lambda lx, d, c: o.part(R(4, 11, c, "woodv"), lx, d=d, D=4)
    leg(x + 2, 17, OAK_D); leg(x + w - 6, 17, OAK_D); o.part(R(w - 10, 2, OAK_D, "woodh"), x + 6, z=3, d=18, D=2)
    leg(x + 1, 1, OAK); leg(x + w - 5, 1, OAK)
    o.part(planks(w, 4, PALE_W, (3,)), x, z=10, d=0, D=22); lines(o, x, 10, 4, 0, 22, w, across=(3, 6))
    on_top(o, x, 14, 0, 22, ["", "." * 14 + "k" * 9, "", "." * 31 + "kkkkk", "", "." * 5 + "kkkk"], dict(k=(72, 60, 44)))
    o.round(9, 3, x + 13, (126, 98, 64), z=14, d=8, kind="woodh", lid=(58, 44, 32)); o.part(shape([".kkkk..", "clccdcc", "clccd.c", "clccdc.", ".ccdd.."], dict(k=DARK_IN, c=CLAY, l=tuple(q * 1.35 for q in CLAY), d=tuple(q * .65 for q in CLAY))), x + 25, z=14, d=5)
    q = R(4, 4, WAX_O); q[:, 3, :3] *= .7; o.part(q, x + 36, z=14, d=9, D=1)
    for dz, k in ((19, (240, 176, 74)), (20, (252, 220, 130)), (21, (236, 150, 62))): o.dot(x + 37, dz, k, d=9)
    return o


def desk():
    """Against a wall: a drawer pedestal, a gap for the knees, and a hutch of pigeonholes stuffed with old papers."""
    o = Obj(32, 32); x, w = 1, 28; P = (166, 152, 118)
    o.part(R(3, 11, OAK_D, "woodv"), x + 1, d=5, D=3); o.part(R(3, 11, OAK, "woodv"), x + 1, d=0, D=3)
    ped = planks(11, 11, OAK, (0, 4, 8)); ped[:, [0, 10], :3] *= .8
    for y in (2, 6): ped[y, 5:7, :3] = BRASS_O
    o.part(ped, x + w - 12, d=0, D=7)
    h = R(w, 11, (44, 35, 27), "woodh"); h[[0, 5], :, :3] = np.array(OAK) * .95
    for q in (0, 6, 7, 13, 14, 20, 21, w - 1): h[:, q, :3] = np.array(OAK) * (.95 if q in (0, w - 1) else .8)
    r = np.random.default_rng(4)
    for bx in (1, 8, 15, 22):
        for by in (5, 11):
            if (bx, by) == (15, 11): continue
            n = int(r.integers(3, 6)); a = int(r.integers(0, 2))
            for i in range(n): hh = int(r.integers(2, 5)); h[by - hh:by, bx + a + i if bx + a + i < bx + 5 else bx, :3] = np.array(P) * (1 - .22 * (i % 2))
    o.part(h, x, z=14, d=4, D=4)
    o.part(planks(w, 3, PALE_W, (2,)), x, z=11, d=0, D=8)
    o.part(R(9, 2, P), x + 3, z=14, d=2, D=2); o.part(shape(["ppppp.", "pkkkpp", "ppkkkp", ".ppppp"], dict(p=P, k=(96, 84, 66))), x + 14, z=9, d=-1)       # a sheet hangs over the edge
    o.part(shape(["....f", "...ff", "..ff.", "..f..", "iif..", "iii.."], dict(f=(172, 166, 150), i=(44, 46, 58))), x + 21, z=14, d=2); return o


def fireplace():
    """Against a wall, cold: a stone surround and mantel, an arched mouth black with soot, grey ash and two charred logs."""
    o = Obj(32, 32); x, w, h = 2, 26, 21; a = R(w, h, ROCK, "stone"); yy, xx = np.mgrid[0:h, 0:w]
    for y in (5, 11, 16): a[y, :, :3] *= .6
    for y0, y1, c in ((0, 5, (7, 18)), (6, 11, (2, 23)), (12, 16, (3, 22)), (17, 21, (2, 23))):
        for q in c: a[y0:y1, q, :3] *= .62
    m = (abs(xx - 12.5) < 8) & (yy > 8) | (((xx - 12.5) / 8) ** 2 + ((yy - 9) / 5) ** 2 < 1); a[m, :3] = SOOT
    ring = ~m & ((((xx - 12.5) / 10) ** 2 + ((yy - 9) / 7) ** 2 < 1) & (yy <= 9)); a[ring, :3] = np.array(ROCK) * 1.14
    for q in (8, 11, 14, 17): a[ring & (xx == q), :3] *= .6
    a[1:4, 9:17, :3] *= np.where(m[1:4, 9:17], 1, .72)[..., None]
    o.part(a, x, z=0, d=2, D=6)
    o.part(shape(["....eee.......", "..eeeeeee.ee..", "eeeEEeeeeeeeee"], dict(e=(104, 100, 94), E=(74, 70, 66))), x + 6, z=1, d=2)
    o.part(shape(["..kkkkkkk....", ".kKKKKKKkk...", "....kkkkkkkk.", "...kKKKKKKKKk"], dict(k=(62, 52, 44), K=(44, 37, 33))), x + 6, z=3, d=2)
    o.part(R(w, 2, ROCK_D, "stone"), x, z=0, d=0, D=7); o.part(planks(28, 3, OAK, (2,)), x - 1, z=h, d=0, D=7); return o


def cauldron():
    """A big iron pot on three stub feet: a thick rim, two ring handles, and a dry crust of old brew inside."""
    o = Obj(32, 32); c = 15
    for fx in (c - 9, c + 6): o.part(R(3, 5, IRON2_D, "iron"), fx, z=0, d=0, D=2)
    turned(o, c, 2, (13, 17, 20, 22, 24, 25, 26, 26, 26, 25, 24, 24), (62, 69, 80))
    o.round(26, 2, c - 13, IRON2, z=13, d=0, kind="iron", lid=(92, 102, 116))
    ys = np.where((o.cls == 2).any(1))[0]; cy = ys.min() + 6; r = np.random.default_rng(2)
    for y in range(cy - 7, cy + 8):
        for x in range(M, M + 32):
            q = ((x + .5 - (M + c + .5)) / 10.4) ** 2 + ((y - cy) / 4.6) ** 2
            if q <= 1: o.put(y, x, np.array((30, 29, 28) if y < cy - 1 or q > .8 else (74, 78, 56) if r.random() < .6 else (58, 60, 46)), 2)
    K1 = dict(i=IRON2_L, d=IRON2_D)
    for hx in (c - 11, c + 8): o.part(shape(["iiii", "i..d", "i..d", "iddd"], K1), hx, z=5, d=0)
    return o


def bed():
    """Two squares wide, lying along the wall: a straw pallet on a rough frame, a patched blanket, a flat pillow."""
    o = Obj(64, 32); x, w, D = 4, 48, 20
    for lx, d in ((x + 1, D - 3), (x + w - 4, D - 3), (x + 1, 0), (x + w - 4, 0)): o.part(R(3, 5, OAK_D, "woodv"), lx, d=d, D=3)
    o.part(R(3, 18, OAK, "woodv"), x - 2, z=0, d=0, D=D)                                                              # the headboard, end on
    o.part(planks(w, 4, OAK, (3,)), x, z=4, d=0, D=D)
    st = R(w - 1, 4, STRAW, "woodh"); r = np.random.default_rng(6)
    for _ in range(26): st[r.integers(0, 4), r.integers(0, w - 3):][:2, :3] *= .66
    o.part(st, x + 1, z=8, d=0, D=D, top=1.15)
    X, Y, t = M + x + 1, o.g - 12, rn(K * D)
    for _ in range(46): j = int(r.integers(1, t + 1)); q = int(r.integers(1, 47)); o.rgb[Y - j, X + q + j] *= (.72 if r.random() < .7 else 1.15) if o.cls[Y - j, X + q + j] == 2 else 1
    bl = R(28, 7, (86, 76, 92), "cloth"); bl[-1, :, :3] *= .7; bl[2:5, 9:14, :3] = np.array((104, 84, 62)); bl[2:5, [9, 13], :3] *= .7; bl[[2, 4], 9:14, :3] *= .8
    for q, n in enumerate((2, 1, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 0, 1, 2, 1, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 1, 2)): bl[7 - n:, q, 3] = 0
    o.part(bl, x + 18, z=6, d=-1, D=D + 1, top=1.25)
    o.part(R(9, 3, (150, 142, 120), "cloth"), x + 4, z=12, d=4, D=12, top=1.18); return o


def nightstand():
    """Against a wall: a small box on short legs, its one drawer left hanging open."""
    o = Obj(32, 32); x, w = 6, 17
    for lx, d in ((x + 1, 5), (x + w - 4, 5), (x + 1, 0), (x + w - 4, 0)): o.part(R(3, 3, OAK_D, "woodv"), lx, d=d, D=2)
    b = planks(w, 13, OAK, (12,)); b[1:7, 2:-2, :3] = DARK_IN; b[8, 2:-2, :3] *= .62; b[8:12, [2, w - 3], :3] *= .62; o.part(b, x, z=2, d=0, D=7)
    o.part(planks(w + 2, 2, PALE_W, ()), x - 1, z=15, d=0, D=8)
    dr = planks(w - 4, 5, PALE_W, ()); dr[[0, -1], :, :3] *= .74; dr[:, [0, -1], :3] *= .74; dr[2, 5:8, :3] = STEEL; dr[3, 5:8, :3] *= .6
    o.part(dr, x + 2, z=9, d=-8, D=8, top=.5); X, Y = M + x + 2 - 3, o.g - 14 + 3                                        # drawn toward us: 8 px out is 3 down and 3 left
    for j in (1, 2):
        for q in range(1, w - 6): o.put(Y - j, X + q + j, np.array(DARK_IN) * 1.2, 2)
    q = R(4, 4, WAX_O); q[:, 3, :3] *= .7; o.part(q, x + 10, z=17, d=3, D=1)
    for dz, k in ((22, (240, 176, 74)), (23, (252, 220, 130)), (24, (236, 150, 62))): o.dot(x + 11, dz, k, d=3)
    return o


def wardrobe():
    """Against a wall: tall, with a heavy top. Damp has warped its doors, so they no longer meet."""
    o = Obj(32, 32); x, w, h = 3, 24, 21
    for lx in (x + 1, x + w - 5): o.part(R(4, 3, OAK_D, "woodh"), lx, z=0, d=0, D=7)
    a = R(w, h, OAK_D, "woodv"); a[2:-2, 2:-2, :3] = np.array(DARK_IN); L = R(9, h - 4, OAK, "woodv"); Q = R(10, h - 4, OAK, "woodv")
    for p in (L, Q):
        p[[0, -1]] *= [.8, .8, .8, 1]; p[2:8, 2:-2, :3] *= .78; p[10:-2, 2:-2, :3] *= .78; p[2, 2:-2, :3] *= .7; p[10, 2:-2, :3] *= .7; p[2:8, 2, :3] *= .7; p[10:-2, 2, :3] *= .7
    a[2:-2, 2:11] = L; a[2:-2, 12:22] = Q
    for y in range(17): (a[2 + y, 10, :3].__imul__(1) if y < 6 else a[2 + y, 10:11, :3].__setitem__(Ellipsis, DARK_IN))
    a[2 + 13:-2, 9, :3] = DARK_IN; a[10:13, 9, :3] = BRASS_O; a[10:13, 13, :3] = BRASS_O
    for y in (4, 15): a[y, 2:4, :3] = STEEL; a[y, 20:22, :3] = STEEL
    o.part(a, x, z=3, d=0, D=7); o.part(planks(w + 2, 3, PALE_W, (2,)), x - 1, z=24, d=-1, D=8); return o


# ── armory and forge ────────────────────────────────────────────────────────────────────────────
def armor_stand():
    """Bare: a pole on a cross foot, with iron bands bent to the shape of a chest and shoulders. You see through it."""
    o = Obj(32, 32); c = 15; L, I, D_ = IRON2_L, IRON2, IRON2_D
    o.part(R(19, 2, OAK_D, "woodh"), c - 9, z=0, d=5, D=3); o.part(R(4, 2, OAK_D, "woodh"), c - 2, z=0, d=0, D=14)
    o.part(R(2, 24, OAK, "woodv"), c - 1, z=2, d=6, D=2)
    k = dict(l=L, i=I, d=D_, w=OAK, b=(40, 36, 34))
    t = ["......iiii......", ".....liiiid.....", ".....liiiid.....", "......iiii......", "..lllliiiilll...", ".liiiiiiiiiiiil.", "liibbbbiibbbbiid", "lib.bbbiibbb.bid", "lilllllllllllliid"[:16],
         ".iiiiiiiiiiiiid.", ".i.bbbbiibbbb.d.", ".lllllllllllld..", "..iiiiiiiiiiid..", "..i.bbbiibbb.d..", "...lllllllllld..", "...iiiiiiiiiid..", "...i.bbiibb.d...", "..llllllllllld..", "..iiiiiiiiiiid.."]
    o.part(shape(t, k), c - 8, z=8, d=4, D=3, top=1.1); return o


def armor_stand_full():
    """The same stand with what nobody wanted: a dented breastplate and its two thigh plates."""
    o = Obj(32, 32); c = 15
    o.part(R(19, 2, OAK_D, "woodh"), c - 9, z=0, d=5, D=3); o.part(R(4, 2, OAK_D, "woodh"), c - 2, z=0, d=0, D=14)
    o.part(R(3, 9, OAK, "woodv"), c - 1, z=2, d=6, D=2); o.part(R(4, 3, OAK, "woodv"), c - 2, z=24, d=6, D=2)
    k = dict(l=(172, 188, 206), i=(110, 122, 138), d=(68, 76, 88), k=(38, 40, 46), m=(94, 104, 118), n=(48, 53, 62), b=(96, 72, 46))
    t = ["...ll....dd...", ".lliik..kiidd.", "llliiikkiiiidd", "lliiiiLiiiiidd", "liiiiiLiiiiiid", "liiiiiLiikiiid", ".liiiiLkkiiid.", ".lliiiLiiiidd.", "..liiiLiiiid..", "..lliiLiiidd..",
         "..bbbbbbbbbb..", ".lliidkkliidd.", ".liiiidkliiid.", ".liiidkkliiid.", "..iiddkkiidd..", "...dd....dd..."]; k["L"] = (206, 220, 236)
    o.part(shape(t, k), c - 7, z=9, d=4, D=5, top=1.1); return o


def training_dummy():
    """A stuffed sackcloth figure on a post: arms on a crossbar, a stitched face, a painted target, straw at every cut."""
    o = Obj(32, 32); c = 15; B = tuple(q * 1.06 for q in BURLAP)
    o.part(R(17, 2, OAK_D, "woodh"), c - 8, z=0, d=5, D=3); o.part(R(4, 2, OAK_D, "woodh"), c - 2, z=0, d=0, D=14); o.part(R(3, 10, OAK, "woodv"), c - 1, z=2, d=5, D=2)
    k = dict(b=B, l=tuple(q * 1.18 for q in B), d=tuple(q * .72 for q in B), r=(124, 52, 42), h=HEMP, H=tuple(q * .55 for q in HEMP), s=(176, 156, 98), k=(48, 40, 32), w=PALE_W)
    t = ["..........lbbbd...........", ".........lbbbbbd..........", ".........bkbbkbd..........", ".........bbbbbbd..........", ".........bbkkkbd..........", "..........dbbbd...........", "..........hHhHh...........",
         "s.lllllllllbbbbbbbbbbbbd.s", "sslbbhbbblbrrrrbbbbhbbbdss", "s.bbbHbbbbrbbbbrbbbHbbdd.s", "..dddhdddrbbrrbbrddhdddd..", ".........rbrbbrbr.........", ".........rbrbbrbr.........", ".........rbbrrbbr.........", ".........bbbbbbrd.........",
         ".........bbrrrrbd.........", ".........hHhHhHhH.........", ".........lbbbkbbd.........", ".........bbbksbbd.........", "..........s.ssbd..........", "...........s..s..........."]
    o.part(shape(t, k), c - 13, z=7, d=3, D=2, top=1.1); return o


def forge():
    """Against a wall, cold: a raised stone hearth heaped with dead coal under an iron hood, a stoke hole, tongs on a hook."""
    o = Obj(32, 32); x, w = 1, 28
    for q in (x + 1, x + w - 4): o.part(R(3, 14, IRON2_D, "iron"), q, z=11, d=4, D=3)
    o.part(R(w - 8, 9, SOOT, "stone"), x + 4, z=12, d=6, D=2)
    a = R(w, 12, ROCK_D, "stone")
    for y, c in ((4, (6, 21)), (8, (3, 24))): a[y, :, :3] *= .58
    for y0, y1, c in ((0, 4, (7, 20)), (5, 8, (3, 24)), (9, 12, (6, 21))):
        for q in c: a[y0:y1, q, :3] *= .6
    a[5:12, 10:18, :3] = SOOT; a[4, 9:19, :3] = np.array(ROCK) * 1.1; a[10:12, 11:17, :3] = (88, 84, 80); a[11, 12:15, :3] = (62, 58, 56)
    o.part(a, x, z=0, d=0, D=8)
    r = np.random.default_rng(3); g = np.zeros((4, 20, 4))
    for q, n in enumerate((1, 2, 2, 3, 3, 4, 3, 4, 4, 3, 4, 4, 3, 3, 4, 3, 2, 2, 2, 1)): g[4 - n:, q, 3] = 255; g[4 - n:, q, :3] = np.array((58, 55, 54)) * (r.uniform(.6, 1.35, (n, 1)))
    o.part(g, x + 4, z=12, d=3, D=2)
    hood = poly(w, 7, [(0, 7), (0, 5), (6, 0), (22, 0), (w, 5), (w, 7)], IRON2, "iron"); hood[5, :, :3] *= 1.3; hood[6, :, :3] *= .6; hood[:5, [9, 18], :3] *= .66
    o.part(hood, x, z=20, d=2, D=5)
    o.part(shape(["i.i", "i.i", ".i.", "i.i", "i.i", "i.i"], dict(i=IRON2_L)), x + 22, z=14, d=0); return o


def anvil():
    """As walked: an iron anvil on a stump, its face pocked and bright from use."""
    o = Obj(32, 32); o.round(20, 8, 6, OAK_D, lid=PALE_W, hoops=(4,))
    a = poly(26, 12, [(0, 1.4), (8, 0), (26, 0), (26, 4), (18, 5), (16, 7), (17, 9), (20, 10), (20, 12), (6, 12), (6, 10), (9, 9), (10, 7), (9, 5), (4, 4)], (68, 76, 88), "iron")
    a[0, 8:, :3] *= 1.3; a[11, :, :3] *= .75; o.part(a, 2, z=10, d=4, D=7, top=1.75)
    X, Y = M + 2 + rn(K * 4), o.g - 22 - rn(K * 4)
    for q, j in ((12, 1), (16, 2), (21, 1)): o.rgb[Y - j, X + q + j] *= .7
    return o


def tool_rack():
    """Against a wall, on two legs: a board with pegs, and a hammer, tongs, a saw and a file, all rusted."""
    o = Obj(32, 32); x, w = 1, 28; k = dict(r=(142, 98, 70), R=(104, 72, 54), l=(178, 160, 144), w=(160, 134, 92), W=(114, 92, 62))
    for q in (x + 1, x + w - 4): o.part(R(3, 9, OAK_D, "woodv"), q, z=0, d=0, D=8)
    o.part(planks(w, 17, (44, 35, 27), (5, 11)), x, z=7, d=4, D=4)
    o.part(planks(w, 3, OAK, (2,)), x, z=22, d=2, D=6); o.part(planks(w, 2, OAK, (1,)), x, z=6, d=2, D=6)
    o.part(shape(["lrrrrR", "rrrrRR", "..ww..", "..wW..", "..wW..", "..wW..", "..wW..", "..wW..", "..wW..", "..wW.."], k), x + 2, z=10, d=3)
    o.part(shape(["l...r", "lr.rR", "l...R", "lr.rR", ".lrR.", ".lrR.", "lr.rR", "l...R", "l...R", "l...R", "l...R", "l...R"], k), x + 9, z=9, d=3)
    o.part(shape([".www...", ".w.W...", ".wwW...", ".lllr..", ".lrrr..", ".lrrR..", ".lrr...", ".lrR...", ".lr....", ".lR....", ".r....."], k), x + 15, z=9, d=3)
    o.part(shape([".ww", ".wW", ".wW", ".lR", ".lR", ".lR", ".lR", ".lR", ".r."], k), x + 22, z=11, d=3); return o


def workbench():
    """Against a wall: a thick scarred top on heavy legs, a shelf below with a box, a vise at one end, a hammer and filings."""
    o = Obj(32, 32); x, w = 1, 28
    for q in (x + 1, x + w - 6): o.part(R(5, 12, OAK_D, "woodv"), q, d=5, D=3)
    o.part(planks(w - 2, 2, OAK, ()), x + 1, z=3, d=1, D=6); o.part(planks(9, 5, PALE_W, (2,)), x + 9, z=5, d=2, D=4)
    for q in (x + 1, x + w - 6): o.part(planks(5, 12, OAK, (), "woodv"), q, d=0, D=3)
    t = planks(w, 5, PALE_W, (4,)); t[1:4, 5:8, :3] *= .7; t[0:3, 13, :3] *= .55; t[2, 15:18, :3] *= .6; o.part(t, x, z=12, d=0, D=8)
    v = dict(l=IRON2_L, i=(98, 98, 100), d=IRON2_D, k=(30, 28, 27))                                                            # the vise: two jaws, a screw, a bar through it
    o.part(shape(["llllll", "iiiiid"], v), x + 20, z=17, d=2, D=2); o.part(shape(["llllll", "iiiiid", "iiiiid", "iiiidd", ".iidd.", "kiidk.", "llllli", ".iid.."], v), x + 19, z=10, d=-3, D=2)
    o.part(shape(["il........", "iiwwwwwwww", "iiWWWWWWWW", "il........"], dict(i=IRON2, l=IRON2_L, w=(140, 118, 82), W=(100, 82, 56))), x + 4, z=17, d=2, D=1)
    for q, d in ((16, 2), (18, 5), (17, 4), (15, 5)): o.dot(x + q, 17, (168, 162, 150), d, 2)
    return o


def _heap(S, cols, seed):
    """A pile of lumps you can walk over: (x, width, height above the floor, back, height, tone)."""
    o = Obj(32, 32)
    for i, (x, w, z, d, h, t) in enumerate(S):
        r = np.random.default_rng(seed * 50 + i); j = lambda a: a + r.uniform(-.8, .8)
        a = poly(w, h, [(j(.5), h), (0, j(h * .5)), (j(w * .25), 0), (j(w * .7), j(.6)), (w, j(h * .4)), (j(w - .5), h)], cols[t], "stone")
        a[..., :3] *= np.where(np.arange(w) < w * .4, 1.18, .9)[None, :, None]; o.part(a, x, z=z, d=d, D=4, top=1.55)
    return o


def coal_pile():
    """Rubble in black, but heaped, with a dull shine on its upper faces."""
    C = ((38, 42, 52), (28, 31, 39), (58, 64, 78))
    return _heap([(9, 8, 0, 22, 6, 1), (17, 7, 0, 20, 5, 0), (4, 7, 0, 14, 5, 0), (21, 6, 0, 12, 5, 1), (11, 9, 4, 14, 7, 1), (8, 8, 3, 8, 6, 2), (16, 7, 3, 9, 6, 0), (12, 7, 9, 10, 5, 0),
                  (2, 6, 0, 5, 4, 1), (7, 8, 0, 3, 5, 0), (15, 8, 0, 3, 5, 1), (22, 6, 0, 4, 4, 2), (12, 4, 0, 0, 3, 2), (25, 3, 0, 0, 2, 1), (4, 3, 0, 0, 2, 0)], C, 11)


# ── crypt, prison and throne room ───────────────────────────────────────────────────────────────
def sarcophagus():
    """Two squares wide: a stone coffin on a step, its lid carved with a long sword and held shut by two iron bands."""
    o = Obj(64, 32); x, w, D = 6, 46, 20
    o.part(R(w + 4, 3, ROCK_D, "stone"), x - 2, z=0, d=0, D=D + 2)
    b = R(w - 2, 9, ROCK_D, "stone")
    for q in (2, 16, 30): b[2:8, q:q + 12, :3] *= .74; b[2, q:q + 12, :3] *= .6; b[7, q:q + 12, :3] *= 1.35
    for q in (7, 21, 35): b[3:7, q, :3] *= .55; b[4, q - 1:q + 2, :3] *= .6
    o.part(b, x + 1, z=3, d=1, D=D - 2); a = R(w, 5, ROCK, "stone"); a[-1, :, :3] *= .66; a[1, :, :3] *= 1.08; o.part(a, x, z=12, d=0, D=D)
    c, l = tuple(q * .62 for q in ROCK), tuple(q * 1.5 for q in ROCK)
    on_top(o, x, 17, 0, D, ["", "." * 10 + "cc", "." * 10 + "cc", "." * 3 + "c" * 36, "." * 3 + "ll" + "c" * 33, "." * 10 + "cc" + "l" * 24, "." * 10 + "cc"], dict(l=l, c=c))
    for q in (x + 17, x + 35):
        X, Y = M + q, o.g - 17
        for j in range(1, 8): o.rgb[Y - j, X + j:X + j + 3] = np.array(STEEL) * (1.5 if j % 7 else 1.0); o.rgb[Y - j, X + j + 2] *= .7
        s = R(3, 11, STEEL, "iron"); s[:, 0, :3] *= 1.4; s[[1, 9], 1, :3] = STEEL_L; o.part(s, q, z=6, d=-1, D=0)
    return o


def tombstone():
    """As walked: a round-topped marker leaning a little out of a hump of earth, its writing worn off, one corner gone."""
    o = Obj(32, 32); w, h = 17, 21; th = np.linspace(math.pi, 0, 16)
    pts = [(w / 2 + w / 2 * math.cos(a), 8 - 8 * math.sin(a)) for a in th] + [(w, h), (0, h)]
    o.part(poly(25, 3, [(0, 3), (3, 0), (21, 0), (25, 3)], (84, 72, 54), "stone"), 1, d=0, D=9)
    a = poly(w, h, pts, (124, 121, 112), "stone"); yy, xx = np.mgrid[0:h, 0:w]; a[..., :3] *= (1.1 - .18 * xx / w)[..., None]
    a[(yy < 4) & (xx > 11), 3] = 0; a[4, 12:16, :3] *= 1.25
    for y, x0, x1 in ((11, 4, 7), (11, 8, 13), (13, 3, 9), (13, 11, 14), (15, 5, 12)): a[y, x0:x1, :3] *= .52; a[y + 1, x0:x1, :3] *= 1.12
    for y, x in ((4, 7), (4, 8), (4, 9), (5, 6), (5, 10), (6, 5), (6, 8), (6, 11), (7, 6), (7, 10), (8, 7), (8, 8), (8, 9)): a[y, x, :3] *= .5
    for y, x in ((14, 15), (15, 14), (16, 14), (17, 13), (18, 13), (19, 12)): a[y, x, :3] *= .5
    a[17:, :5, :3] *= [.86, .96, .74]; o.part(a, 5, z=1, d=4, D=7); return o


def urn():
    """A round-bellied clay urn: a painted band, two small ears, and a lid sealed with dark cracked wax."""
    o = Obj(32, 32); c = 15; W2, C2, E = (112, 40, 38), (112, 102, 94), (106, 96, 88)
    for ex, r in ((c - 10, [".ee", "e..", "e..", ".e."]), (c + 8, ["ee.", "..e", "..e", ".e."])): flat(o, shape(r, dict(e=E)), ex, z=14)
    turned(o, c, 0, (11, 10, 11, 13, 15, 17, 18, 19, 20, 20, 20, 19, 18, 16, 14, 12), C2, bands={6: .5, 7: 1.3, 8: 1.3, 9: .5})
    turned(o, c, 16, (11, 11), W2)
    for x, y, n in ((c - 4, 14, 4), (c - 2, 14, 2), (c + 1, 14, 5), (c + 4, 14, 3)):
        for q in range(n): o.dot(x, y - q, np.array(W2) * (1.05 - .1 * q))
    turned(o, c, 18, (9, 7, 4, 3, 4), C2); return o


def stalagmite():
    """Grown, not carved: one tall point and two small ones, ringed by years of drip. Round, so no side."""
    o = Obj(32, 32); c = 13; g = np.random.default_rng(8)
    def cone(cx, h, w0, d, col, bend):
        for v in range(h):
            q = v / h; w = max(2, w0 * (1 - q) ** .8 * (1 + .04 * math.sin(v * .8 + cx)) + (2 if v < 2 else 0)); m = M + cx + bend * q * q + rn(K * d)
            for x in range(int(m - w / 2 - 1), int(m + w / 2 + 2)):
                u = (x + .5 - m) / (w / 2)
                if abs(u) > 1: continue
                y = o.g - 1 - rn(K * d) - v - int(round(-w0 / 7 * math.sqrt(1 - u * u))) - int(w0 / 7)
                f = 1.2 - .3 * (u + 1) - (.22 if u > .72 else 0) + .1 * math.sin(math.asin(u) * 6 + cx) + (.08 if v % 7 == 5 else 0)
                o.put(y, x, np.array(col) * f * (1 + .05 * g.normal()), 1)
    P = (126, 120, 104); cone(c + 9, 14, 10, 10, P, 1); cone(c, 27, 17, 5, P, 3); cone(c + 8, 7, 8, 0, P, -1); cone(c - 8, 5, 6, 2, P, 0)
    return o


def cage():
    """An iron cage: floor and roof plates, bars all round. The door has swung out flat against the bars, and it is empty."""
    o = Obj(32, 32); x, w, D, h, d0 = 5, 21, 14, 19, 0; bar = lambda q, d, c, z=2, n=h, W=1: o.part(R(W, n, c, "iron"), q, z=z, d=d, D=0, seam=False)
    o.part(R(w, 2, IRON2, "iron"), x, z=0, d=d0, D=D, top=.8)
    for q in range(x, x + w, 4): bar(q, d0 + D - 1, IRON2_D)
    for d in (5, 9): bar(x, d0 + d, IRON2_D); bar(x + w - 1, d0 + d, IRON2)
    o.part(R(w, 3, IRON2, "iron"), x, z=h + 1, d=d0, D=D, top=1.35)
    for q in (0, 3, 6, 18): bar(x + q, d0, (94, 104, 118))
    bar(x + 8, d0, IRON2_L, W=2); bar(x + w - 1, d0, IRON2_L)
    L = (138, 152, 168); leaf = np.zeros((h - 1, 9, 4))                                                                      # the door, 5 out from the front, so a little down and left
    for q in (0, 3, 6, 8): leaf[:, q, :3] = np.array(L) * (1 if q != 8 else .75); leaf[:, q, 3] = 255
    for y in (0, 9, h - 2): leaf[y, :, :3] = np.array(L) * (1.08 if y == 0 else .85); leaf[y, :, 3] = 255
    leaf[8:11, 0:2, :3] = (92, 74, 52); leaf[8:11, 0:2, 3] = 255
    flat(o, leaf, x, z=2, d=-5); return o


def iron_bars():
    """Set into the wall: a stone frame, six thick bars, one flat cross bar, and the dark behind them."""
    o = Obj(32, 32); x, w, h = 1, 28, 24; a = R(w, h, ROCK_D, "stone"); a[4:-3, 3:-3, :3] = (26, 24, 23)
    for y in (9, 16): a[y, :3, :3] *= .55; a[y, -3:, :3] *= .55
    a[3, 3:-3, :3] *= .5; a[-3, 3:-3, :3] *= 1.25; a[0:4, [9, 18], :3] *= .6; o.part(a, x, z=0, d=0, D=8)
    for q in range(5): p = R(2, 18, IRON2, "iron"); p[:, 0, :3] *= 1.5; p[:, 1, :3] *= .8; o.part(p, x + 5 + 4 * q, z=2, d=0, D=0)
    p = R(w - 6, 2, IRON2, "iron"); p[0, :, :3] *= 1.45; p[1, :, :3] *= .75; o.part(p, x + 3, z=12, d=-1, D=0)
    for q in range(5): o.dot(x + 5 + 4 * q, 12, (164, 162, 158), -1)
    return o


def chain():
    """Bolted to the wall: one heavy chain slung between two ring bolts, and a locked manacle hanging from each. The slung
    chain is what says chain: two straight ones with a cuff below read as wine glasses. Front only."""
    o = Obj(32, 32, foot=1); a = np.zeros((16, 30, 4)); L, I, D_, B = (172, 188, 206), (128, 140, 154), (74, 82, 94), (34, 34, 38)
    def px(y, x, c): a[y, x, :3] = c; a[y, x, 3] = 255
    path = [(int(round(1.5 + 7.2 * (1 - ((x - 14.5) / 11.5) ** 2))), x) for x in range(3, 27)]
    for i, (y, x) in enumerate(path):                                                            # a link seen flat is a ring 4 wide, the next is edge on
        q = i % 6; steep = abs(x - 14.5) > 8
        if q < 4:
            for dy in (-1, 0, 1):
                if dy or q in (0, 3): px(max(0, y + dy), x, (L, I, D_)[dy + 1])
                else: px(y, x, B)
        else:
            for dy in ((0, 1) if not steep else (-1, 0, 1)): px(max(0, y + dy), x, I if dy < 1 else D_)
    for bx, s in ((0, 1), (24, -1)):
        for y in range(4):
            for x in range(6): px(y, bx + x, L if y == 0 else D_ if y == 3 or x == 5 else I)
        px(1, bx + 1, B); px(1, bx + 4, B)
        for y, r in enumerate((".li...", ".id...", "..li..", "..id..", ".lli..", "l...i.", "l....d", "i....d", "ii..dd", ".iddd.")):
            for x, c in enumerate(r):
                if c != ".": px(4 + y, bx + (x if s > 0 else 5 - x), dict(l=L, i=I, d=D_)[c])
        for x in (2, 3): px(13, bx + x, I); px(14, bx + x, D_)                                     # the lock
    return flat(o, a, 1)


def bucket():
    """A small dented iron bucket with a wire handle, dark inside."""
    o = Obj(32, 32); c = 15
    turned(o, c, 0, (12, 12, 13, 13, 14, 14, 15, 15, 16, 16, 17), (76, 85, 98)); o.round(18, 2, c - 8, IRON2, z=11, kind="iron", lid=IRON2_L)
    f = o.cls == 2; cy = np.where(f.any(1))[0].min() + 4
    for y in range(cy - 4, cy + 5):
        for x in range(M, M + 32):
            if ((x + .5 - M - c - .5) / 7.4) ** 2 + ((y - cy) / 3.2) ** 2 <= 1: o.put(y, x, np.array((28, 27, 26)) * (1 if y < cy + 1 else 1.5), 2)
    for y, x in ((3, c + 3), (4, c + 3), (4, c + 4), (5, c + 4), (5, c + 5)): o.dot(x, y + 2, IRON2_D)
    for y in (7,):
        for x in range(M, M + 32):
            e = 3.4 * math.sqrt(max(0, 1 - ((x + .5 - M - c - .5) / 7.8) ** 2)); q = int(round(o.g - y - 4 + e))
            if o.cls[q, x] == 1: o.rgb[q, x] *= .55; o.rgb[q - 1, x] *= 1.25
    for i in range(28):                                                                                                       # the handle, flopped to the front
        a = math.pi * (i + .5) / 28; o.dot(int(round(c + .5 - 8.6 * math.cos(a))), int(round(13.5 + 8.5 * math.sin(a))), (128, 140, 154))
    return o


def throne():
    """Against a wall: a high carved back with two points, thick arms, a worn seat, on one broad step. All stone."""
    o = Obj(32, 32); x, w = 4, 22; g = (126, 120, 104)
    o.part(R(w + 5, 3, ROCK_D, "stone"), x - 3, z=0, d=0, D=8)
    b = poly(w - 2, 24, [(0, 24), (0, 4), (1.5, 0), (4, 4), (7, 3), (10, 0), (13, 3), (16, 4), (18.5, 0), (20, 4), (20, 24)], g, "stone")
    b[7:19, 4:16, :3] *= .72; b[7, 4:16, :3] *= .7; b[7:19, 4, :3] *= .7; b[18, 4:16, :3] *= 1.3
    for y, r in enumerate(("..##..", ".####.", ".#..#.", "######", ".####.", "..##..")):
        for q, c in enumerate(r):
            if c == "#": b[9 + y, 7 + q, :3] = np.array(g) * 1.16
    o.part(b, x + 1, z=3, d=4, D=4)
    s = R(w - 8, 7, g, "stone"); s[1:, :, :3] *= .86; s[0, :, :3] *= 1.1; s[3:, 6:8, :3] *= .8; o.part(s, x + 4, z=3, d=1, D=6, top=1.4)
    for q in (x, x + w - 5):
        a = R(5, 11, g, "stone"); a[3, :, :3] *= .6; a[4:, 2, :3] *= .74; a[1, 1:4, :3] *= 1.15; o.part(a, q, z=3, d=0, D=6, top=1.35)
    return o


# ── laboratory ──────────────────────────────────────────────────────────────────────────────────
def alchemy_table():
    """Three squares wide, against a wall: glassware from end to end, most of it broken. A copper still, a flask on a ring
    stand, a retort, a jar that split, a book, and shards."""
    o = Obj(96, 32); x, w = 4, 84
    for q in (x + 2, x + 40, x + w - 6): o.part(R(4, 9, OAK_D, "woodv"), q, d=5, D=3)
    o.part(planks(w - 6, 2, OAK_D, ()), x + 3, z=2, d=3, D=3)
    for q in (x + 2, x + 40, x + w - 6): o.part(R(4, 9, OAK, "woodv"), q, d=0, D=3)
    t = planks(w, 4, PALE_W, (3,)); t[:3, [27, 58], :3] *= .6; t[1:3, 34:39, :3] *= .55; o.part(t, x, z=9, d=0, D=8)
    k = dict(g=GLASS, l=GLASS_L, d=(70, 86, 80), r=(122, 52, 44), R=(84, 36, 34), a=(148, 118, 58), A=(108, 82, 42), i=IRON2_L, I=IRON2_D, c=(150, 96, 62), C=(104, 64, 44), h=(190, 132, 92), p=(168, 154, 120), P=(128, 114, 86), k=(52, 44, 38), w=(150, 134, 100))
    S = lambda rows, q, d=3, z=13: o.part(shape(rows, k), x + q, z=z, d=d)
    S(["...hhc........", "..hccccc......", "..hcC.cCcc....", "...cC...cCc...", "..hhcC...cC...", ".hhcccC...cC..", "hhccccCC..cC..", "hcccccCC..lg..", "hcccccCC.lggd.", ".cccccC..laad.", ".IiiiiI..laAd.", ".I....I...dd.."], 3)     # the still and its jar
    S(["....lg...", "....gd...", "....lg...", "...lggd..", "..lggggd.", "..lrrrRd.", "..grrrRd.", "iiiiiiiii", ".i..a..I.", ".i.aA..I.", ".i.ww..I."], 20)                                                                                            # flask on a ring stand, over a stub
    S(["l..........", "gl...g.....", "dg..gd.l...", "lg.lgg.gl..", "lggggggggd.", "daaaaaaAd..", ".ddddddd..."], 32)                                                                                                                         # a broken flask, jagged
    S(["......lggd...", "....lgg.gd...", "..lgg....gd..", ".lgggd....gd.", "lggggd.....gd", "lgaaAd......g", "dgaAAd.......", ".dddd........"], 45)                                                                                        # a retort, its neck snapped
    S(["w..", "lgd", "lgd", "ggd", "ddd"], 60); S([".w.", "lrd", "lrd", "rRd", "ddd"], 64, 4)
    S(["l...g", "gl.lg", "lg..d", "la.Ad", "daAAd", "ddddd"], 69)
    S(["pppppppp", "PkkPkkkP", "pppppppp"], 76, 2)
    S(["l.g", "gdl"], 28, 1); S(["g.l.", "lgdg"], 57, 1); S(["l", "g"], 42, 1); S(["l.d"], 73, 0); return o


def bottle_shelf():
    """The shelf again, with three boards of bottles. Dull glass, gaps where some were taken, one lying on its side."""
    o = Obj(32, 32); x, w, h = 1, 27, 24; o.part(planks(w, h, (42, 34, 27), (8, 15)), x, d=3, D=5)
    for lx in (x, x + w - 2): o.part(R(2, h, OAK, "woodv"), lx, d=0, D=8)
    G, A, Rr, V, B, Y = (76, 104, 84), (128, 92, 48), (112, 48, 42), (92, 74, 104), (72, 90, 108), (146, 130, 78)
    for z, L in ((16, ((3, G, 6, 4), (8, A, 5, 4), (13, Rr, 6, 4), (20, B, 5, 4))), (9, ((3, B, 5, 5), (9, Y, 6, 3), (16, G, 6, 4), (21, V, 5, 4))), (2, ((3, A, 5, 5), (17, Rr, 5, 4), (22, G, 5, 3)))):
        for q, c, bh, bw in L: o.part(bottle(c, bh, bw), x + q - 0, z=z, d=1)
    c = dict(c=V, l=tuple(q * 1.5 for q in V), d=tuple(q * .6 for q in V), w=(150, 134, 100)); o.part(shape([".llll.", "ccccccw", "dddddd."], c), x + 9, z=2, d=1)
    for z in (0, 7, 14): o.part(R(w, 2, OAK, "woodh"), x, z=z, d=0, D=0)
    o.part(R(w, 2, PALE_W, "woodh"), x, z=h - 1, d=0, D=8); return o


def globe():
    """A brass star globe, a ball in a ring on a turned stand. Etched lines and stars, worn."""
    o = Obj(32, 32); c = 15.5; C = 15; o.round(15, 2, C - 7, BRASS_D, kind="iron", lid=BRASS_O); turned(o, C, 4, (6, 4, 4, 5), BRASS_O)
    G = (128, 104, 62); r = 9; z = 9; ball(o, C + .5, z, r, G); X, Y = M + C + .5, o.g - z - r
    for y in range(o.H):
        for x in range(o.W):
            u, v = (x + .5 - X) / r, (y + .5 - Y) / r
            if u * u + v * v > .97: continue
            s = math.sqrt(max(1e-6, 1 - v * v)); lon = u / s
            if abs(v - .22 * math.sqrt(max(0, 1 - u * u)) + .02) < .07 or abs(lon + .45) < .075: o.rgb[y, x] *= .66
    for dx, dy in ((-1, -5), (3, -3), (5, 1), (2, 4), (-6, 1), (-3, -1), (1, -1), (-3, 5)): o.rgb[int(Y + dy), int(X + dx)] = np.minimum(255, o.rgb[int(Y + dy), int(X + dx)] * 1.75 + 14)
    for i in range(90):                                                                                                        # the ring that holds it, tilted
        a = 2 * math.pi * i / 90; px, py = X + 11 * math.sin(a) * .98, Y - 11 * math.cos(a)
        if .1 < a < math.pi * 1.06: o.put(int(py), int(px), np.array(IRON2_L if a < 1.4 else IRON2), 1)
    for q in (9, 10): o.dot(C + 2, z + 2 * r + q - 9, IRON2_L)
    return o


# ── sewer and mushroom cave ─────────────────────────────────────────────────────────────────────
PIPE = [(92, 98, 92), (150, 154, 142), (122, 126, 116), (106, 108, 100), (88, 88, 82), (68, 66, 62), (46, 44, 42)]       # a round pipe, lit along its top


def pipe_across():
    """On the wall, edge to edge so that two in a row join: one bolted collar, a bracket, rust, and a drip stain. Front only."""
    o = Obj(32, 32, foot=1); r = np.random.default_rng(5); a = np.zeros((14, 32, 4)); a[3:10, :, :3] = np.array(PIPE)[:, None]; a[3:10, :, 3] = 255; a[..., :3] *= 1 + .05 * r.normal(0, 1, (14, 32, 1))
    for q in (12, 17): a[2:11, q:q + 3, :3] = (np.array([PIPE[0]] + PIPE[1:7] + [PIPE[6]] * 2)[:, None]) * 1.12; a[2:11, q:q + 3, 3] = 255; a[2:11, q + 2, :3] *= .68; a[[3, 9], q + 1, :3] = STEEL_L
    for x, y, n in ((4, 6, 4), (5, 7, 3), (24, 5, 3), (25, 6, 4), (26, 8, 2), (15, 8, 2), (9, 8, 2)): a[y, x:x + n, :3] = np.array((116, 76, 50)) * (1.1 - .05 * y)
    for x, n in ((15, 3), (16, 2)): a[11:11 + n, x, :3] = (70, 78, 58); a[11:11 + n, x, 3] = 255
    for q in (5, 27): a[1:12, q, :3] = STEEL; a[1:12, q, 3] = 255; a[1:12, q + 1, :3] = IRON2_D; a[1:12, q + 1, 3] = 255
    o.at = M; return flat(o, a, 0)


def pipe_upright():
    """On the wall, the full height of its front: a thick pipe and a thin one side by side, held by one long bracket, so that it
    reads as pipework. One pipe alone read as a stub. Front only."""
    o = Obj(32, 32, foot=1); r = np.random.default_rng(6); a = np.zeros((16, 22, 4)); thin = [PIPE[0], PIPE[1], PIPE[3], PIPE[6]]
    a[:, 3:10, :3] = np.array(PIPE)[None]; a[:, 3:10, 3] = 255; a[:, 14:18, :3] = np.array(thin)[None]; a[:, 14:18, 3] = 255
    a[..., :3] *= 1 + .05 * r.normal(0, 1, (16, 22, 1))
    for y, k in ((9, 1.2), (10, 1.0), (11, .55), (12, 1.1), (13, .72)): a[y, 1:12, :3] = np.array([PIPE[0]] * 2 + PIPE[1:6] + [PIPE[5]] * 2 + [PIPE[6]] * 2) * k; a[y, 1:12, 3] = 255
    a[10, [2, 10], :3] = a[12, [2, 10], :3] = STEEL_L
    a[3:5, :21, :3] = np.array(STEEL) * np.array([1.45, .8])[:, None, None]; a[3:5, :21, 3] = 255; a[3, [1, 11, 19], :3] = STEEL_L
    for y, k in ((7, 1.2), (8, .7)): a[y, 13:19, :3] = np.array([PIPE[1], PIPE[1], PIPE[2], PIPE[4], PIPE[5], PIPE[6]]) * k; a[y, 13:19, 3] = 255
    for y, x in ((5, 5), (6, 5), (6, 6), (7, 6), (8, 5), (14, 7), (15, 7), (1, 8), (9, 15), (10, 15), (11, 15), (11, 16), (5, 16)): a[y, x, :3] = np.array((124, 80, 52)) * r.uniform(.85, 1.1)
    a[0, 3:10, :3] *= .55; a[0, 14:18, :3] *= .55; return flat(o, a, 5)


def _cap(o, cx, z, r, col, d=0, stem=5, sw=4, spots=()):
    """One mushroom: a stem and a cap, the upper half of a ball with a shallow curl under it."""
    turned(o, cx, 0, [sw + 2] + [sw] * (z), FUNGUS, d=d)
    n = rn(K * d); Y = o.g - z - n - r * .42
    ball(o, cx + .5, z, r, col, d=d, up=.95, down=.42)
    for x in range(int(M + cx + n - r), int(M + cx + n + r + 2)):
        u = (x + .5 - M - cx - .5 - n) / r
        if abs(u) < .93: y = int(round(Y + r * .42 * math.sqrt(1 - u * u) - .5)); o.put(y, x, np.array(FUNGUS_D) * (.62 if x % 2 else .85), 1)     # gills
    for u, v in spots: y, x = int(Y + v * r), int(M + cx + n + .5 + u * r); o.rgb[y, x:x + 2] = np.minimum(255, o.rgb[y, x:x + 2] * 1.3 + 16)


def mushroom_cluster():
    """Five pale caps at different heights, the smallest in front, out of one crack."""
    o = Obj(32, 32); C1, C2 = (152, 142, 124), (136, 118, 104)
    o.part(poly(24, 3, [(0, 3), (2, 1), (9, 0), (17, 1), (22, 0), (24, 3)], (92, 84, 66), "stone"), 3, z=0, d=1, D=9)
    _cap(o, 20, 13, 6, C2, d=8, sw=3); _cap(o, 12, 15, 8, C1, d=6, sw=4, spots=((-.3, -.45), (.25, -.6), (.4, -.1)))
    _cap(o, 24, 6, 5, C1, d=2, sw=3); _cap(o, 5, 6, 5, C2, d=1, sw=3); _cap(o, 15, 4, 5, C1, d=0, sw=3, spots=((-.2, -.5),)); return o


def glowing_mushroom():
    """One big cap on a thick stem, dull sea green with pale spots. The glow is the game's light, not paint."""
    o = Obj(32, 32); _cap(o, 5, 3, 4, GLOW, d=2, sw=2)
    _cap(o, 16, 13, 12, GLOW, d=2, sw=8, spots=((-.55, -.2), (-.25, -.6), (.1, -.35), (.2, -.75), (.5, -.3), (-.15, .05), (.65, .05)))
    for y, n in ((9, 10), (8, 9)): o.part(R(n, 1, tuple(q * (1.1 if y == 9 else .7) for q in FUNGUS)), 16 - n // 2 + 1, z=y, d=2)
    _cap(o, 26, 4, 4, GLOW, d=0, sw=2); return o


def vine():
    """On the wall: pale ropes of vine from somewhere above, some leaves left, ends ragged. Front only."""
    o = Obj(32, 32, foot=1); a = np.zeros((16, 30, 4)); r = np.random.default_rng(12); V, D_, L = np.array(VINE), np.array(VINE_D), np.array((142, 146, 102))
    def px(y, x, c):
        if 0 <= y < 16 and 0 <= x < 30: a[y, x, :3] = c; a[y, x, 3] = 255
    for x0, n, ph in ((3, 12, 0), (9, 16, 2), (15, 9, 4), (20, 15, 1), (26, 11, 3)):
        path = [int(round(x0 + 1.3 * math.sin(y * .55 + ph))) for y in range(n)]
        for y, x in enumerate(path): px(y, x, V * r.uniform(.95, 1.1)); px(y, x + 1, D_)
        for y in range(1 + ph % 3, n, 4):
            s = 1 if (y // 4 + ph) % 2 else -1; b = path[y] + (2 if s > 0 else -1)
            for dy, dx, c in ((0, 0, V), (0, 1, L), (0, 2, L), (1, 0, D_), (1, 1, V), (1, 2, V), (2, 1, D_), (2, 2, D_)): px(y + dy, b + s * dx, c * r.uniform(.94, 1.06))
    for x in range(1, 29):                                                                                                     # where it comes over the edge
        if x % 9 != 5: px(0, x, (V if x % 3 else L) * r.uniform(.8, 1.05)); (x % 4) and px(1, x, D_)
    return flat(o, a, 1)


# ── second tries: Rafe couldn't tell the urn, the stalagmites read as shark teeth, the mushroom stalks were too straight ──
def urn_tall():
    """A burial urn by its outline first: a small foot, an egg of a body widest at the shoulder, a thin neck, two loop handles with
    air inside them, a domed lid. Dark glaze, a pale painted band, a ring of cracked wax under the lid."""
    o = Obj(32, 32); c = 15; G, W2 = (80, 80, 90), (132, 46, 38); H = tuple(q * 1.3 for q in G); S = dict(shoulder=1.1, flat=6.5)
    h = [".hhh.", "hh.hh", "h...h", "h....", "h....", "hh...", ".hh..", "..hh."]
    for s, x in ((0, c - 9), (1, c + 5)): flat(o, shape([r[::-1] if s else r for r in h], dict(h=H if not s else tuple(q * .72 for q in H))), x, z=12)
    turned(o, c, 0, (11, 10, 6, 5, 7, 10, 13, 15, 16, 17, 17, 17, 16, 14, 11, 8, 6, 5, 5, 5), G, bands={2: .75, 3: .75, 8: 1.75, 9: .6, 12: 1.75, 13: .6}, **S)
    for i, r in enumerate((".bbb.", "bdbdb", ".bbb.")):                                                                   # a small worn skull between the two painted lines
        for x, q in enumerate(r):
            if q != ".": o.put(o.g - 14 + i, M + c - 2 + x, np.array((150, 142, 122) if q == "b" else (40, 38, 42)), 1)
    turned(o, c, 20, (9,), W2, **S); turned(o, c, 21, (10, 9, 6, 3), G, shoulder=1.35, flat=6.5); o.part(R(2, 2, H), c, z=26, d=0, D=0)
    for x, n in ((c - 2, 4), (c + 2, 2)):
        for q in range(n): o.dot(x, 19 - q, np.array(W2) * (1.1 - .1 * q))
    return o


def stalagmite_wet():
    """Grown by dripping, so nothing on it is straight or sharp: knobbly columns with round tips, no two alike, melted together
    into one wide wet foot."""
    o = Obj(32, 32); g = np.random.default_rng(21); C = np.array((104, 104, 98))
    def drip(cx, d, W, lean, seed):
        r = np.random.default_rng(seed); n = rn(K * d); wob = np.convolve(r.normal(0, 1, len(W) + 6), np.ones(5) / 5, "same")
        for v, w in enumerate(W):
            w = w + 1.5 * wob[v + 3]; e = max(.8, w / 5); m = M + cx + n + lean * (v / len(W)) ** 1.6 + .8 * wob[v]; cy = o.g - 1 - n - v - e
            for x in range(int(m - w / 2) - 1, int(m + w / 2) + 2):
                u = (x + .5 - m) / (w / 2)
                if abs(u) > 1: continue
                y = int(round(cy + e * math.sqrt(1 - u * u))); top = v == len(W) - 1
                f = 1.16 - .34 * u - .3 * abs(u) ** 3 + .12 * wob[v + 1] + (.16 if W[min(v + 1, len(W) - 1)] < W[v] - 1 else 0) - (.2 if v and W[v - 1] < W[v] - 1 else 0)
                if v < 2: f *= .74
                for q in range(2 + top): o.put(y - q, x, C * f * (1 + .05 * g.normal()), 1)
    drip(20, 11, (15, 13, 11, 9, 8, 10, 9, 7, 7, 8, 7, 5, 6, 5, 4), 2, 3)
    drip(11, 7, (21, 18, 15, 13, 12, 12, 11, 10, 12, 11, 9, 9, 8, 10, 9, 8, 7, 6, 8, 7, 5, 5, 6, 5, 4), -2, 5)
    drip(24, 2, (13, 11, 9, 8, 7, 7, 6, 5, 4), 1, 8); drip(6, 1, (11, 9, 7, 6, 5), -.5, 9); drip(15, 0, (15, 11, 7, 5), 0, 12)
    for x, z in ((8, 14), (8, 13), (7, 19), (9, 9), (9, 8), (19, 16), (19, 15), (23, 7), (6, 4), (13, 3)):                    # wet: a few hard glints
        y, q = o.g - z - 3, M + x
        if o.cls[y, q]: o.rgb[y, q] = np.minimum(235, o.rgb[y, q] * 1.45 + 22)
    return o


def mushroom_bent():
    """Five mushrooms from one clump: fat stalks that bend outward and swell at the foot, each its own length and lean."""
    o = Obj(32, 32); C1, C2, S = (152, 142, 124), (136, 118, 104), np.array(FUNGUS); g = np.random.default_rng(4)
    o.part(poly(22, 3, [(0, 3), (2, 1), (8, 0), (15, 1), (20, 0), (22, 3)], (92, 84, 66), "stone"), 4, z=0, d=1, D=8)
    def grow(x0, x1, z, d, wb, wt, r, col, up, bow, spots=()):
        n = rn(K * d)
        for v in range(z + 1):
            q = v / z; m = M + n + x0 + (x1 - x0) * q ** 1.4 + bow * math.sin(math.pi * q); w = wt + (wb - wt) * (1 - q) ** 2.2
            for x in range(int(m - w / 2 - 1), int(m + w / 2 + 2)):
                u = (x + .5 - m) / (w / 2)
                if abs(u) <= 1: o.put(o.g - 1 - n - v, x, S * (1.08 - .28 * u - .26 * abs(u) ** 3) * (.7 if v == 0 else 1) * (1 + .04 * g.normal()), 1)
        ball(o, x1, z, r, col, d=d, up=up, down=.4); Y = o.g - z - n - r * .4
        for x in range(int(M + x1 + n - r), int(M + x1 + n + r + 2)):
            u = (x + .5 - M - x1 - n) / r
            if abs(u) < .9: o.put(int(round(Y + r * .4 * math.sqrt(1 - u * u) - .5)), x, np.array(FUNGUS_D) * (.6 if x % 2 else .85), 1)
        for u, v in spots: y, x = int(Y + v * r), int(M + x1 + n + u * r); o.rgb[y, x:x + 2] = np.minimum(255, o.rgb[y, x:x + 2] * 1.3 + 16)
    grow(16, 20.5, 14, 8, 7, 4, 6, C2, .75, 1.5); grow(14, 9.5, 17, 6, 9, 5, 8, C1, .85, -2, ((-.3, -.45), (.3, -.6), (.45, -.1)))
    grow(18, 25.5, 8, 2, 6, 3.4, 5, C1, 1.0, .5); grow(9, 4.5, 6, 1, 6, 3, 4.4, C2, .7, -.6); grow(15, 15.5, 4, 0, 6, 4, 4.6, C1, .9, .8, ((-.3, -.5),)); return o


ALL = dict(table=table, desk=desk, fireplace=fireplace, cauldron=cauldron, bed=bed, nightstand=nightstand, wardrobe=wardrobe,
           armor_stand=armor_stand, armor_stand_full=armor_stand_full, training_dummy=training_dummy, forge=forge, anvil=anvil, tool_rack=tool_rack,
           workbench=workbench, coal_pile=coal_pile, water_barrel=None, sarcophagus=sarcophagus, tombstone=tombstone, urn=urn, stalagmite=stalagmite,
           cage=cage, iron_bars=iron_bars, chain=chain, bucket=bucket, throne=throne, alchemy_table=alchemy_table, bottle_shelf=bottle_shelf,
           globe=globe, pipe_across=pipe_across, pipe_upright=pipe_upright, mushroom_cluster=mushroom_cluster, glowing_mushroom=glowing_mushroom, vine=vine)

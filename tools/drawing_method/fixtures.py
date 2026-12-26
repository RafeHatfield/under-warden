"""Templates for what belongs to the walls and the floor: doors, stairs, and things that lie flat. the rules Rafe approved on 2026-12-26 ("They're awesome, ship it"):

DOOR    A door is a thin wall of planks, so it obeys the wall rules: it never leans. As tall as a wall's front, 16.
        In a wall that runs across: a flat front, and floor shows over its top edge.
        In a wall that runs up the screen: its top edge and its narrow right side, straight up. It reaches onto the wall behind it, so it
        is two squares tall. It is its own picture. A quarter turn of the other one shows a front lying on its side.
        Open: the leaf lies flat against the side of the opening, by the same two views, and the floor runs through.
STAIRS  A hole shows the two inner walls that face us and face right: its back and its left. Steps go down to the right, so the back
        wall shows more of itself at every step. The rim is inside its own square, so no floor stone changes.
FLAT    Drawn from straight above: no side, no shade at its foot, no shadow. Water, moss and straw let the floor show.
        With no side it can be mirrored or turned freely, so one drawing can serve many squares.
COBWEB  Hangs on a wall's front in a top corner of a room. The bottom corners have no front to hang it on, so they get none.
"""
from kit import *

LEAF, POST, PEDGE = (108, 86, 58), (74, 60, 44), (132, 110, 76)


def canvas(w, h):
    o = Obj(w, h); o.at = M; o.alpha = None; return o
def px(o, y, x, c, k=1): o.put(o.H - o.H0 + y, M + x, np.array(c, float), k)
def rows(o, a, y0, x0, k=1):
    for y, x in zip(*np.where(a[..., 3] > 0)): px(o, y0 + y, x0 + x, a[y, x, :3], k)


def leaf(w, h=16):
    """The face of a door: upright planks, two iron straps, dark at the foot."""
    a = R(w, h, LEAF, "woodv")
    for x in range(4, w - 1, 5): a[:, x, :3] *= .5; a[:, x + 1, :3] *= 1.12
    for y in (3, 11): a[y:y + 2, :, :3] = np.array(STEEL) * np.array([1.45, .85])[:, None, None]; a[y, 2::5, :3] = STEEL_L
    a[0, :, :3] *= 1.15; a[-1, :, :3] *= .5; a[:, 0, :3] *= .75; a[:, -1, :3] *= .6; return a


def lockplate(o, y, x):
    """A heavy bar, and a padlock big enough to see on a phone."""
    for i, k in enumerate((1.6, 1.15, .7)): [px(o, y + 2 + i, q, np.array(STEEL) * k) for q in range(x - 11, x + 13)]
    for q in (x - 9, x + 11): px(o, y + 3, q, STEEL_L)
    k = dict(l=(196, 170, 104), b=BRASS_O, d=BRASS_D, k=(26, 22, 20), s=STEEL_L); rows(o, shape(["..sss..", ".s...s.", "lllllll", "lbbkbbd", "lbbkbbd", "bbbkbbd", "ddddddd"], k), y, x - 3)


def across(state):
    o = canvas(32, 32)
    for x0 in (0, 29):                                                                                             # two posts
        for x in range(3):
            for y in range(16, 32): px(o, y, x0 + x, np.array(POST) * ((1.25, 1, .7)[x]) * (.55 if y == 31 else 1))
            for y in (13, 14, 15): px(o, y, x0 + x, np.array(PEDGE) * (.95 if y > 13 else .6), 2)
    if state != "open":
        rows(o, leaf(26), 16, 3)
        for x in range(3, 29): px(o, 14, x, np.array(PEDGE) * .62, 2); px(o, 15, x, np.array(PEDGE) * (1.08 if x % 5 else .8), 2)
        if state == "locked": lockplate(o, 19, 16)
        else: rows(o, shape(["sss", "s.s", "sss"], dict(s=STEEL_L)), 22, 23)
        return o
    for x in (3, 4, 5):                                                                                            # the leaf, back against the left side: top edge, end, face
        for y in range(1, 16): px(o, y, x, np.array(PEDGE) * ((1.05, 1.15, .85)[x - 3]) * (.6 if y == 1 else 1), 2)
        for y in range(16, 32): px(o, y, x, np.array(LEAF) * ((1.1, .95, .7)[x - 3]) * (.55 if y == 31 else 1))
    for i in range(5):
        for y in range(1 + 3 * (i + 1), 17 + 3 * (i + 1)):
            if y < 32:
                f = .62 if y < 4 + 3 * (i + 1) else .74 if (y - 3 * i) % 6 else .5
                px(o, y, 6 + i, np.array(STEEL if i in (1, 3) else LEAF) * f * (1.35 if i in (1, 3) else 1), 3)
    return o


def upright(state):
    """The upper square lies on the wall behind; the lower one is the opening."""
    o = canvas(32, 64)
    if state == "open":                                                                                            # flat on the end of the wall behind
        a = leaf(19); rows(o, a, 18, 7)
        for x in range(7, 26): px(o, 16, x, np.array(PEDGE) * .62, 2); px(o, 17, x, np.array(PEDGE) * (1.08 if x % 5 else .8), 2)
        rows(o, shape(["sss", "s.s", "sss"], dict(s=STEEL_L)), 24, 21); return o
    X = 10
    for x in range(4):
        for y in range(16, 64): px(o, y, X + x, np.array(PEDGE) * ((.8, 1.12, 1.05, .8)[x]) * (.62 if y < 18 or y > 61 else .93 if (y // 9) % 2 else 1), 2)
    for i, y0 in enumerate((17, 20, 23, 25, 28, 31)):                                                              # it meets the wall behind along the closed-corner line
        for y in range(y0, 64):
            band = i in (1, 4); f = .55 if y < y0 + 2 else .5 if (y - 3 * i) % 9 == 0 else .74
            px(o, y, X + 4 + i, np.array(STEEL if band else LEAF) * (f * 1.5 if band else f), 3)
    if state == "locked":
        for i, k in enumerate((1.5, 1.2, .8)):                                                                     # the bar's end over the top edge, and the padlock on the side
            for x in range(X - 1, X + 11): px(o, 42 + i, x, np.array(STEEL) * k, 2 if x < X + 4 else 3)
        k = dict(l=(196, 170, 104), b=BRASS_O, d=BRASS_D, s=STEEL_L); rows(o, shape([".ss..", "s..s.", "llllb", "lbbbd", "lbbbd", "bbbbd", "ddddd"], k), 44, X + 6, 1)
    else: rows(o, shape(["ss", "s.", "s.", "ss"], dict(s=STEEL_L)), 44, X + 9)
    return o


def stairs_down():
    """Five steps down to the right, into the dark."""
    o = canvas(32, 32); r = np.random.default_rng(7); T = (126, 120, 104)
    for y in range(32):
        for x in range(32):
            e = min(x, y, 31 - x, 31 - y)
            if e < 3:
                f = (.62, 1.12, 1.0)[e]
                if e and ((x + 2) % 11 == 0 and min(y, 31 - y) < 3 or (y + 5) % 11 == 0 and min(x, 31 - x) < 3): f *= .6
                px(o, y, x, np.array((112, 106, 92)) * f * (1 + .05 * r.normal()), 2)
    for x in range(3, 29):
        k = min(4, (x - 3) // 5); dep = 3 + 4 * k; fall = (1.0, .78, .56, .36, .2)[k]; first = (x - 3) % 5 == 0 and k
        for y in range(3, 29):
            if y < 3 + dep:                                                                                        # the back wall, its courses level
                f = .6 * (1 - .035 * (y - 3)); j = (x + (3 if (y - 3) // 4 % 2 else 0)) % 7 == 0 or (y - 3) % 4 == 3
                px(o, y, x, np.array(ROCK_D) * f * (.6 if j else 1) * (.55 + .45 * fall) * (1 + .05 * r.normal()), 1)
            else:
                f = fall * (1.12 if y == 3 + dep else 1) * (.45 if first else 1.15 if (x - 3) % 5 == 4 and k < 4 else 1)
                px(o, y, x, np.array(T) * f * (1 + .05 * r.normal()), 2)
    for y in range(3, 29): px(o, y, 3, np.array(T) * .8, 2)
    return o


# ── flat things ─────────────────────────────────────────────────────────────────────────────────
def prayer_mat():
    """Seen from above: a pointed niche, a border, fringes at both ends, and two pale worn places where knees go."""
    o = canvas(32, 32); r = np.random.default_rng(3); A, B, C = (112, 50, 42), (148, 122, 76), (58, 56, 74)
    for y in range(2, 30):
        for x in range(6, 26):
            if y in (2, 29):
                if x % 2: px(o, y, x, np.array(B) * .8)
                continue
            e = min(x - 6, 25 - x, y - 3, 28 - y); nich = abs(x - 15.5) < min(5.5, (y - 6) * .8)
            c = C if e == 0 else B if e == 1 else C if e == 2 else (138, 66, 50) if nich and y < 26 else A
            if e == 1 and (x + y) % 3 == 0: c = A
            q = min(((x - kx) / 2.4) ** 2 + ((y - 21.5) / 3) ** 2 for kx in (12.5, 18.5))
            if q < 1: c = np.array(c) * .4 + np.array((150, 134, 104)) * .6
            px(o, y, x, np.array(c) * (1.04 if y % 2 else .93) * (1 + .05 * r.normal()))
    return o


def _bones(L, seed, skull=None):
    """Loose bones from above: (x, y, angle, length). A knuckle at each end, a one-pixel dark edge below, so they lie on the stone."""
    o = canvas(32, 32); B = np.array((158, 148, 122)); D_ = (70, 60, 48); P = {}
    for x, y, ang, n in L:
        ux, uy = math.cos(ang), math.sin(ang)
        for i in range(int(n * 2) + 1): q = i / 2; P[(int(round(y + uy * q)), int(round(x + ux * q)))] = 1.
        for q in (0, n):
            for s in (-1, 1): P[(int(round(y + uy * q + s * ux * .9)), int(round(x + ux * q - s * uy * .9)))] = 1.1
    if skull:
        for j, row in enumerate([".bbbb.", "bbbbbb", "bkbbkb", "bkbbkb", ".bnnb.", ".tbtb."]):
            for i, c in enumerate(row):
                if c != ".": P[(skull[1] + j, skull[0] + i)] = dict(b=1.12, k=-1, n=.7, t=.85)[c]
    for (y, x) in P:
        if (y + 1, x) not in P: px(o, y + 1, x, D_)
    r = np.random.default_rng(seed)
    for (y, x), f in P.items(): px(o, y, x, (34, 30, 28) if f < 0 else B * f * (1 + .05 * r.normal()))
    return o
def bones_a(): return _bones([(5, 9, .5, 9), (19, 24, -.35, 8), (7, 22, -1.2, 5)], 1, (17, 9))
def bones_b(): return _bones([(6, 13, -.2, 8), (17, 8, 1.0, 7), (10, 24, .15, 10), (24, 17, 2.2, 4)], 2)
def bones_c():
    """A piece of a rib cage and one long bone."""
    o = _bones([(8, 25, -.12, 14)], 3); B = np.array((150, 140, 116)); r = np.random.default_rng(5)
    for i in range(5):
        for t in np.linspace(0, 1, 10):
            for s in (-1, 1):
                n = 7.5 - abs(i - 1.5) * 1.1; x, y = 16 + s * n * math.sin(t * 1.9), 6 + i * 3 + 3.4 * t * t
                px(o, int(round(y)) + 1, int(round(x)), (66, 57, 46)) if o.cls[o.H - 32 + int(round(y)) + 1, M + int(round(x))] == 0 else None
                px(o, int(round(y)), int(round(x)), B * (1.1 - .3 * t) * (1 + .05 * r.normal()))
    for y in range(5, 20): px(o, y, 16, B * (1.15 if y % 3 else .7))
    return o


def straw():
    """A thin bed of loose stalks. The gaps are the point: floor shows between them."""
    o = canvas(32, 32); r = np.random.default_rng(14); C = np.array((158, 138, 86))
    for i in range(38):
        a = r.normal(0, .5) + (math.pi / 2 if r.random() < .18 else 0); d = r.uniform(0, 1) ** .6 * .92; t = r.uniform(0, 6.28); x, y = 15.5 + 12 * d * math.cos(t), 16 + 11.5 * d * math.sin(t); n = r.uniform(4, 8); f = r.uniform(.72, 1.18)
        for q in np.arange(-n / 2, n / 2, .5):
            X, Y = int(round(x + q * math.cos(a))), int(round(y + q * math.sin(a)))
            if 1 <= X < 31 and 1 <= Y < 31: px(o, Y, X, C * f * (1.1 if q < 0 else .92))
    return o


def _blob(seed, rx, ry, rough):
    """How far inside a ragged patch each pixel is: 1 in the middle, 0 at its edge."""
    r = np.random.default_rng(seed); A = [(r.uniform(-1, 1) * rough / k, r.uniform(0, 6.28)) for k in range(2, 7)]; yy, xx = np.mgrid[0:32, 0:32]
    t = np.arctan2((yy - 15.5) / ry, (xx - 15.5) / rx); R_ = 1 + sum(a * np.sin(k * t + p) for k, (a, p) in zip(range(2, 7), A))
    return 1 - np.hypot((xx - 15.5) / rx, (yy - 15.5) / ry) / R_


def puddle():
    """Shallow, still water. Mostly see-through: it darkens the stones under it, with a thin pale lip nearest us and two glints."""
    o = canvas(32, 32); b = np.maximum(_blob(6, 9, 6.5, .22), np.maximum(np.roll(_blob(2, 7, 5, .2), (4, 6), (0, 1)), np.roll(_blob(5, 5, 3.4, .2), (-5, -6), (0, 1)))); o.alpha = np.zeros((32, 32))
    m = b > 0
    for y, x in zip(*np.where(m)):
        near = not m[min(31, y + 1), x]; far = not m[max(0, y - 1), x]
        px(o, y, x, (120, 140, 138) if near else (20, 28, 34) if far else (34, 54, 64)); o.alpha[y, x] = .5 if near else .62 if far else .6
    for y, x0, n in ((14, 9, 5), (15, 12, 2), (19, 19, 5), (11, 7, 3)):
        for x in range(x0, x0 + n):
            if m[y, x]: px(o, y, x, (156, 180, 180)); o.alpha[y, x] = .55
    return o


def moss():
    """Clumps with gaps, thicker in the middle. The stones show between."""
    o = canvas(32, 32); b = _blob(11, 14, 12.5, .8); r = np.random.default_rng(9); n = r.random((38, 38)); n = sum(np.roll(np.roll(n, i, 0), j, 1) for i in range(3) for j in range(3))[3:35, 3:35] / 9; o.alpha = np.zeros((32, 32))
    m = (b > 0) & (n > .56 - .22 * b)
    for y, x in zip(*np.where(m)):
        lit = y and not m[y - 1, x]; low = y < 31 and not m[y + 1, x]
        px(o, y, x, np.array((66, 100, 78)) * (1.25 if lit else .62 if low else 1) * (1 + .1 * r.normal())); o.alpha[y, x] = .88 if b[y, x] > .2 else .7
    return o


def grate():
    """Flush with the floor: an iron frame, five bars, and black water far below. Each gap shows a little of its back wall."""
    o = canvas(32, 32)
    for y in range(4, 28):
        for x in range(4, 28):
            e = min(x - 4, 27 - x, y - 4, 27 - y); bar = (x - 6) % 5 in (3, 4) and e >= 2 and x < 25; cross = y in (15, 16)
            if e < 2: c = np.array(STEEL) * ((1.5 if y == 4 or x == 4 else .75) if e == 0 else 1.15)
            elif cross: c = np.array(STEEL) * (1.6 if y == 15 else .95)
            elif bar: c = np.array(STEEL) * (1.4 if (x - 6) % 5 == 3 else .85)
            else: c = (66, 62, 54) if y in (6, 17) else (40, 38, 34) if y in (7, 18) else (18, 20, 22)
            px(o, y, x, c, 2)
    for y, x in ((4, 4), (4, 27), (27, 4), (27, 27)): px(o, y, x, STEEL_L, 2)
    return o


def drain():
    """A worn stone ring round a clogged hole, with a damp stain about it."""
    o = canvas(32, 32); r = np.random.default_rng(8); b = _blob(3, 15, 14, .35); o.alpha = np.zeros((32, 32))
    for y, x in zip(*np.where(b > 0)): px(o, y, x, (34, 34, 30)); o.alpha[y, x] = min(.42, b[y, x] * 1.6)
    for y in range(32):
        for x in range(32):
            d = math.hypot(x - 15.5, y - 15.5); a = math.atan2(y - 15.5, x - 15.5)
            if d > 10.6: continue
            if d > 6.2: seam = abs((a / math.pi * 4) % 1 - .5) > .44; c = np.array((118, 114, 100)) * ((1.15 if y < x else .92) if d > 9.6 else 1) * (.55 if seam or d < 7 else 1)
            else: c = np.array((24, 25, 24)) if y > 12 else np.array((58, 54, 46)); c = np.array(STEEL) * (1.3 if x in (12, 18) else .9) if x in (12, 13, 18, 19) else c; c = np.array((56, 58, 40)) if y > 18 and (x * 7 + y * 3) % 5 < 3 and x not in (12, 18) else c
            px(o, y, x, c * (1 + .05 * r.normal()), 2); o.alpha[y, x] = 1.
    return o


def cobweb():
    """Hung in the top left corner of a room, on the wall's front: spokes from the corner, sagging threads between them, torn below."""
    o = canvas(32, 32); o.alpha = np.zeros((32, 32)); C = np.array((214, 212, 204))                                 # the wall's front is rows 16 to 31 of the wall's square
    W = ["##########################..", "#####...#.......#.......#...", "#.#.###.#.......#.......#...", "#.#...###.......#......#....", "#..##.#..###....#......#....",
         "##..##......###.#.....#.....", "#.#..#........###.....#.....", "#..#..#.........####.#......", "#...###........#...####.....", "###...##......#........##...",
         "#..###..#....#.........#....", "#.......###.#...............", "#..........##...............", "#...........###.............", "#............#..#..........."]
    for y, row in enumerate(W):
        for x, c in enumerate(row):
            if c == "#": px(o, 16 + y, x, C); o.alpha[16 + y, x] = .82 - .016 * math.hypot(x, 1.4 * y)
    return o


ALL = dict(door_across=lambda: across("closed"), door_across_open=lambda: across("open"), door_across_locked=lambda: across("locked"),
           door_up=lambda: upright("closed"), door_up_open=lambda: upright("open"), door_up_locked=lambda: upright("locked"),
           stairs_down=stairs_down, prayer_mat=prayer_mat, bones_a=bones_a, bones_b=bones_b, bones_c=bones_c, straw=straw, puddle=puddle, moss=moss,
           grate=grate, drain=drain, cobweb=cobweb)

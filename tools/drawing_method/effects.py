"""Fire, gas, portals and the three spells you can see. Pictures are 32 x 32, one square of floor, and are not lit by the lamp.

What lies on the ground is a flat oval, wide and low, as a barrel's lid is. What is in the air stands or drifts, and never leans.
Each kind has an outline of its own, so that it is told apart without its color:
  fire          pointed tongues, near ones in front of far ones     gas            thin curls adrift, with holes, no base
  way in        an oval that winds down into the dark               way out        an oval with rings of light coming up out of it
  fireball      a round head and a ragged tail                      dragon fart    a front of fat round billows, wisps behind
  lightning     a thin forked line                                  its strike     a star with a hollow middle
"""
import numpy as np

N, SS = 32, 4
_v = (np.arange(N * SS) + .5) / SS; X, Y = np.meshgrid(_v, _v)                              # x to the right, y down, in art px
OCT = dict(E=0, SE=45, S=90, SW=135, W=180, NW=225, N=270, NE=315)                          # the order the game asks for them in
FIRE = ((176, 58, 30), (232, 112, 38), (250, 184, 72), (255, 240, 186))
GAS = ((58, 104, 50), (92, 152, 66), (140, 196, 92), (198, 230, 148))
FART = ((92, 82, 28), (142, 130, 40), (188, 176, 66), (226, 218, 124))
COLD = ((20, 48, 74), (38, 116, 150), (92, 200, 220), (214, 248, 250))
WARM = ((86, 44, 20), (196, 100, 34), (246, 172, 74), (255, 238, 184))
BOLT = ((92, 104, 190), (168, 190, 250), (255, 250, 214))


def down(f, cuts, cols, alpha=(255,) * 4, least=.5):
    """f: how deep inside the shape each sample is (0 is its edge). A pixel is drawn when at least half of it is inside, in the tone of its middle value."""
    c = f.reshape(N, SS, N, SS).transpose(0, 2, 1, 3).reshape(N, N, SS * SS); inside = (c > cuts[0]).mean(-1) >= least
    m = np.where(inside, np.sort(c, -1)[..., SS * SS // 2 + 2], -9); out = np.zeros((N, N, 4), np.uint8)
    for k, t in enumerate(cuts):
        q = inside & (m > t) if k else inside
        out[q] = (*cols[k], alpha[k])
    return out
def over(*pics):
    o = pics[0].copy()
    for p in pics[1:]: q = p[..., 3] > 0; o[q] = p[q]
    return o
def dots(a, pts, col, alpha=255):
    for x, y in pts:
        if 0 <= x < N and 0 <= y < N: a[y, x] = (*col, alpha)
    return a


def cloud(puffs, squash=1.):
    """puffs run together into one soft body. (x, y, radius)"""
    return sum(np.exp(-2.1 * (np.hypot(X - x, (Y - y) * squash) / r) ** 2) for x, y, r in puffs) - .34


# ---- on the ground, for as long as they last
def tongue(x, foot, tall, wide, sway, ph):
    """one pointed flame: fat low down, bent as it climbs"""
    t = np.clip((foot - Y) / tall, 0, 1); cx = x + sway * np.sin(ph + 3.4 * t) * t; w = wide * np.clip(t / .16, 0, 1) ** .5 * (1 - t) ** .8
    return np.where((Y < foot) & (Y > foot - tall), 1 - np.abs(X - cx) / np.maximum(w, .05), -1) - .32 * t
def fire(frame=0):
    back = ((9.5, 22, 11, 3.6, 2.2, 0.), (18.5, 21, 15, 4.2, -2.2, 1.), (26, 22, 10, 3.2, 1.8, 2.)); front = ((5.6, 27, 10, 3.0, -1.8, .6), (13.4, 28.4, 21, 5.4, 2.8, .2), (21.8, 28, 15, 4.4, -2.4, 1.6))
    if frame: back = ((8, 22, 14, 3.6, -2.2, .8), (17, 21, 11, 3.8, 2.2, .1), (25, 22, 13, 3.6, -1.8, 1.)); front = ((6.6, 27, 13, 3.4, 2.0, 1.4), (13.0, 28.4, 16, 4.8, -2.6, .9), (21.4, 28, 20, 5.0, 2.6, .3))
    L = lambda ts: np.max([tongue(*t) for t in ts], 0); a = down(L(back), (0, .34, .66), FIRE[:3]); a = over(a, down(L(front), (0, .2, .44, .66), FIRE))
    a = dots(a, ((10, 5), (20, 8), (27, 12)) if not frame else ((20, 4), (9, 9), (27, 8)), FIRE[2]); return dots(a, ((3, 29), (10, 30), (17, 30), (24, 30), (29, 28), (28, 24), (4, 25)), FIRE[0])
def _wisp(cx, cy, r, tail, w, spin=1, start=0., turns=1.15):
    """one drifting curl: it winds out of its middle, then trails off to the points in tail. Thin at both ends"""
    a = np.linspace(0, 1, 26); th = start + spin * 2 * np.pi * turns * a; rr = r * (.22 + .78 * a)
    p = np.stack([cx + rr * np.cos(th), cy + .74 * rr * np.sin(th)], -1); q = np.array([p[-1], *tail], float)
    for _ in range(3): q = np.concatenate([q[:1], *[np.stack([.75 * m + .25 * n, .25 * m + .75 * n]) for m, n in zip(q, q[1:])], q[-1:]])   # corners cut off, three times
    p = np.concatenate([p, q[1:]]); L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))]); L /= L[-1]
    d = np.full(X.shape, -9.)
    for (x, y), t in zip(p, L): k = w * (.42 + .58 * np.sin(np.pi * min(1, .12 + t * .95)) ** .8); d = np.maximum(d, 1 - np.hypot(X - x, (Y - y) * 1.12) / k)
    return d
def _drift(ph):
    """slow uneven thinning, so that a wisp breaks and has holes"""
    return .5 * np.sin(.62 * X + .35 * Y + ph) * np.sin(.41 * Y - .27 * X + 1.7 * ph) + .3 * np.sin(1.15 * X - .8 * Y + 2.3 * ph)
def gas(frame=0):
    """drifting wisps: uneven curls with holes in them, broken at the edges, nothing flat under them. A bank or a heap of green reads as a hedge.
    See-through: the floor shows between the curls and through them, so it never needs more than about half the square"""
    if not frame: W = ((10.6, 10.0, 7.0, ((22, 14), (27, 8), (31.5, 9.5)), 2.05, 1, 2.2), (20.6, 21.4, 7.4, ((12, 29), (6, 25), (.6, 27)), 2.2, -1, 1.0), (4.6, 20.0, 2.6, ((9, 17.6), (12, 19)), 1.3, 1, 3.), (27.4, 3.4, 2.4, ((22, 5),), 1.2, -1, .4))
    else: W = ((13.4, 9.6, 7.2, ((24, 14.4), (28.4, 10), (31.5, 13)), 2.05, 1, 2.8), (18.0, 22.4, 7.2, ((9, 28.6), (4.6, 24), (.6, 24.6)), 2.2, -1, .4), (4.8, 17.4, 2.8, ((9.6, 15), (12.6, 16.6)), 1.3, 1, 3.7), (28.0, 27.6, 2.4, ((23.6, 30.4),), 1.2, 1, 1.1))
    f = np.max([_wisp(*w) for w in W], 0) + .34 * _drift(.9 * frame)
    return down(f, (-.55, 0, .26, .56), (GAS[1], *GAS[1:]), (42, 90, 130, 165), .45)
def _oval(ry=5.6, rx=14.0, cy=23.4): dx, dy = (X - 16) / rx, (Y - cy) / ry; return np.hypot(dx, dy), np.arctan2(dy, dx)
def portal_in():
    """it winds down into the dark"""
    r, th = _oval(); ring = .11 - np.abs(r - .89); a = down(1 - r, (0,), (COLD[0],)); a = over(a, down(np.where(r < .84, .5 - np.abs(((th / (2 * np.pi) * 2 + 1.9 * r) % 1) - .5) * 2 - .06, -1), (0, .2), COLD[1:3], least=.42))
    a = over(a, down(ring, (0, .045), COLD[2:4], least=.4)); return dots(dots(a, ((5, 13), (27, 14), (9, 9), (23, 10)), COLD[2]), ((5, 14), (27, 15), (9, 10), (23, 11), (16, 24), (15, 24), (16, 23)), COLD[3])
def portal_out():
    """rings of light coming up out of it. Not beams: orange beams read as a fire"""
    r, _ = _oval(); a = down(1 - r, (0, .3, .62), (WARM[1], WARM[2], WARM[3])); a = over(a, down(.1 - np.abs(r - .56), (0,), (WARM[0],), least=.45))
    for up, w, al in ((7.4, .84, 235), (13.6, .66, 190), (18.8, .46, 130)): q, _ = _oval(5.6 * w, 14 * w, 23.4 - up); a = over(a, down(.13 / w ** .5 - np.abs(q - .86), (0, .05), WARM[2:4], (al, al), .4))
    return dots(a, ((16, 1), (12, 4), (21, 6)), WARM[3], 220)
# ---- in the air, for a fraction of a second. Drawn afresh for each direction, so that the pixels stay clean
def _along(deg, back=0.): t = np.radians(deg); u, v = X - 16, Y - 16; return u * np.cos(t) + v * np.sin(t) + back, -u * np.sin(t) + v * np.cos(t)
def fireball(deg):
    u, v = _along(deg, -4.0); f = 1 - np.hypot(u, v) / 7.4                                   # u is ahead, v to the side
    for o, l, w, p in ((0, 21, 4.6, 0.), (4.2, 15, 2.8, 1.4), (-4.2, 17, 3.0, 2.6)):
        t = np.clip(-u / l, 0, 1); f = np.maximum(f, np.where((u < 0) & (u > -l), 1 - np.abs(v - o * (1 - t * .3) - 1.5 * np.sin(p + 7 * t) * t) / np.maximum(w * (1 - t) ** .8, .05), -1) - .5 * t)
    return down(f, (0, .24, .5, .74), FIRE)
def dragon_fart(deg):
    """turned as a whole, but the light stays on the upper left"""
    t = np.radians(deg); P = ((5.4, 0, 6.2), (2.0, 6.6, 5.0), (2.0, -6.6, 5.0), (-3.0, 3.2, 4.6), (-3.6, -4.2, 4.2), (-8.6, 6.0, 2.8), (-9.4, -1.0, 3.2), (-12.6, -5.4, 2.0), (-13.4, 3.0, 1.7))
    q = [(16 + a * np.cos(t) - b * np.sin(t), 16 + a * np.sin(t) + b * np.cos(t), r) for a, b, r in P]; f = cloud(q); lob = np.max([1 - np.hypot(X - x + .22 * r, Y - y + .3 * r) / r for x, y, r in q], 0)
    return down(np.where(f > 0, .02 + np.clip(lob, 0, 1), -1), (0, .34, .68), FART, (225, 220, 215))
def _bolt(paths):
    """the first path is the bolt, the others are its short thin forks"""
    f = np.full(X.shape, -9.)
    for k, p in enumerate(paths):
        w = 1.55 if k == 0 else 1.0; d = np.full(X.shape, 99.)
        for (x0, y0), (x1, y1) in zip(p, p[1:]):
            L = (x1 - x0) ** 2 + (y1 - y0) ** 2; t = np.clip(((X - x0) * (x1 - x0) + (Y - y0) * (y1 - y0)) / L, 0, 1); d = np.minimum(d, np.hypot(X - x0 - t * (x1 - x0), Y - y0 - t * (y1 - y0)))
        f = np.maximum(f, (w - d) / 1.55 - (.2 if k else 0))
    return down(f, (-.28, .02, .42), BOLT, (120, 235, 255), .45)
BOLTS = ((((0, 16), (4, 13), (8, 19), (12, 12), (17, 18), (21, 11), (27, 18), (32, 16)), ((12, 12), (13, 7), (11, 4)), ((17, 18), (18, 23), (22, 26))),
         (((16, 0), (13, 4), (19, 9), (12, 13), (19, 18), (13, 22), (18, 27), (16, 32)), ((19, 9), (24, 8), (27, 5)), ((13, 22), (8, 23), (6, 27))),
         (((0, 31), (6, 28), (5, 22), (13, 21), (12, 14), (20, 14), (20, 7), (27, 7), (32, 0)), ((12, 14), (7, 12), (5, 8)), ((20, 14), (25, 16), (26, 20))),
         (((0, 0), (6, 3), (6, 10), (13, 11), (13, 18), (20, 18), (21, 25), (28, 26), (32, 32)), ((13, 11), (17, 7), (21, 7)), ((20, 18), (25, 15), (27, 11))))
def lightning(k):
    """one for each way a path can cross a square: left to right, top to bottom, and the two diagonals. They meet at the edges"""
    return _bolt(BOLTS[k])
def strike():
    """where it hits: a torn star with a hollow middle"""
    u, v = X - 16, Y - 16; r, t = np.hypot(u, v), np.arctan2(v, u) % (2 * np.pi); f = np.where((r > 4.2) & (r < 6.0 + .8 * np.sin(5 * t)), .5, -1.)
    for a, l, w in ((8, 15.5, 2.2), (52, 11, 1.7), (97, 14.5, 2.1), (140, 10.4, 1.6), (186, 15.4, 2.2), (228, 12, 1.8), (276, 15.6, 2.3), (322, 11.4, 1.7)):
        q = np.radians(a); p, s = u * np.cos(q) + v * np.sin(q), -u * np.sin(q) + v * np.cos(q); f = np.maximum(f, np.where((p > 4.4) & (p < l), 1 - np.abs(s) / (w * np.clip((l - p) / (l - 4.4), .02, 1)), -1))
    return dots(down(f, (0, .22, .52), BOLT, (150, 235, 255), .42), ((15, 15), (16, 16), (16, 15), (15, 16)), BOLT[2])
ALL = {'fire_1': lambda: fire(0), 'fire_2': lambda: fire(1), 'gas_1': lambda: gas(0), 'gas_2': lambda: gas(1), 'portal_in': portal_in, 'portal_out': portal_out,
       **{f'fireball_{n}': lambda d=d: fireball(d) for n, d in OCT.items()}, **{f'dragon_fart_{n}': lambda d=d: dragon_fart(d) for n, d in OCT.items()},
       **{f'lightning_{k + 1}': lambda k=k: lightning(k) for k in range(4)}, 'lightning_strike': strike}

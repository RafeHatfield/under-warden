"""Sasha as a rig: one set of joints, moved by a pose, dressed by a look. Numbers only; figure.py draws them.

A POSE moves joints and nothing else. A LOOK gives colors and the few shapes that differ. Every frame is drawn from the same joints, so the
named points (`grips`: main_hand, off_hand, hip_wand, back, head) are known in every frame, to the pixel, and gear can be laid on them later.
"""
from figure import *
from cast import seen

# colors as they should LOOK under his own lamp (cast.seen divides the lamp out again)
TODAY = dict(coat=(132, 54, 46), hair=(44, 34, 32), skin=(178, 110, 70), linen=(226, 206, 168), trouser=(92, 80, 70), boot=(66, 48, 38), brass=(255, 204, 92), strap=(48, 34, 28), dark=(28, 18, 16))
# Everything on him moves away from the floor's orange: the coat to a cleaner, colder red, the skin darker and browner, the legs to slate, the linen up
CLEAR = dict(coat=(158, 44, 44), hair=(30, 27, 36), skin=(136, 78, 52), linen=(240, 224, 190), trouser=(66, 74, 94), boot=(44, 36, 44), brass=(255, 210, 90), strap=(36, 28, 32), dark=(18, 11, 14))
# The same, but the coat stays the faded red he has today. For the looks that have something else to stand out by
FADED = {**CLEAR, 'coat': (138, 50, 44), 'trouser': (72, 74, 84)}
COLORS = dict(today=TODAY, scarf=FADED)            # 'scarf+' is the scarf with the clearer red

# A cape: outside, lining, how far down it hangs (z of its hem), half its width there, and how it is worn: 'both' shoulders, or 'side', thrown over the left one only
CAPES = dict(
    grey=dict(out=(162, 167, 180), inn=(96, 100, 116), mud=(116, 112, 116), hem=.4, wide=10.6, worn='both'),        # long and road grey
    side=dict(out=(162, 167, 180), inn=(96, 100, 116), mud=(116, 112, 116), hem=8., wide=10.6, worn='side'),     # the same cloth, short, over one shoulder
    # near black outside, the grey inside. 'black' has its front edges turned back by so many degrees, so the grey shows; 'dark' hangs shut and is one dark shape without color
    dark=dict(out=(58, 58, 74), inn=(162, 167, 180), mud=(48, 44, 52), hem=.4, wide=10.6, worn='both'),
    black=dict(out=(58, 58, 74), inn=(162, 167, 180), mud=(48, 44, 52), hem=.4, wide=10.6, worn='both', turn=7),
    pale=dict(out=(226, 214, 186), inn=(140, 128, 110), mud=(164, 146, 120), hem=.4, wide=10.6, worn='both'))       # undyed wool, the shirt's own color

REST = dict(hip=(0, 0), chest=(0, 0), head=(0, 0), tilt=0., handR=(0, 0, 0), handL=(0, 0, 0), kneeR=(0, 0, 0), footR=(0, 0, 0), kneeL=(0, 0, 0), footL=(0, 0, 0), hem=0., tail=0., blade=None, plume=(0., 0.))


def sheet(f, z0, z1, w0, w1, dp, x, d, a0, a1, col, grp, thick=.55, below=99., folds=5, deep=.7, sway=0., lift=0., cut=0., **k):
    """A hanging piece of cloth: part of an oval pipe, from half width w1 at z1 down to w0 at z0, only between the angles a0 and a1 (degrees: 0 is his left side as we see it on
    the right, 90 is behind him, 180 the other side). Its folds deepen towards the hem, and the hem swings by sway (sideways) and lift (backwards). cut: the hem is that much higher at a1. below: only what hangs lower than this"""
    A0, A1 = np.radians(a0), np.radians(a1); mid, half = (A0 + A1) / 2, (A1 - A0) / 2
    def make(at):
        o = at((x, 0, d))
        def fn(p):
            t = np.clip((z1 - (p[..., 1] - o[1])) / (z1 - z0), 0, 1.2); X, D = p[..., 0] - o[0] - sway * t ** 1.6, p[..., 2] - o[2] - lift * t ** 1.6; Z = p[..., 1] - o[1]
            w = w1 + (w0 - w1) * t ** .42; q = D / dp; a = np.arctan2(q, X); a = np.where(a < mid - np.pi, a + 2 * np.pi, a); r = np.sqrt(X ** 2 + q ** 2)
            e = np.abs(r - w - deep * t * np.cos(a * folds * 2)) * min(dp, 1) * .75 - thick
            hem = z0 + cut * (a - A0) / (A1 - A0)
            return np.maximum(e, np.maximum(np.maximum(hem - Z, Z - min(z1, below)), (np.abs(a - mid) - half) * np.maximum(r, 2) * dp))
        return fn
    return f._add(make, col, grp, **k)


def cape(f, c, p, ch):
    """His cape, as TWO layers: what hangs behind him, and what lies on his shoulders. A cloak he finds later takes the same two places"""
    cols = seen(0, out=c['out'], inn=c['inn'], mud=c['mud'], pin=(255, 210, 90)); sw, x0, y0, side = p['tail'], p['chest'][0], p['chest'][1], c['worn'] == 'side'
    a0, a1 = (-38, 112) if side else (-38, 206); fly = 1.4 * max(sw, 0); hem = c['hem'] + .5 * abs(sw)
    kw = dict(x=x0 + (.6 if side else 0), d=2.2, a0=a0, a1=a1, sway=sw * 1.5, lift=fly)
    sheet(f, hem, 21.5 + y0, c['wide'], 6.4, .62, col=cols['out'], grp='cape', cut=4. if side else 0., **kw)
    sheet(f, hem, 21.5 + y0, c['wide'], 6.4, .62, col=cols['mud'], grp='cape', thick=.75, below=c['hem'] + 2.6, cut=4. if side else 0., **kw)      # the road is on its hem
    sheet(f, hem + .8, 21 + y0, c['wide'] - .9, 5.6, .62, col=cols['inn'], grp='lining', cut=4. if side else 0., **{**kw, 'a0': a0 + 6, 'a1': a1 - 6})
    if 'turn' in c:                                              # its front edges are turned back, so the lining shows as a light line between the coat and the cape
        for u0, u1 in ((a0 - 2, a0 + c['turn']), (a1 - c['turn'], a1 + 2)): sheet(f, hem, 20.0 + y0, c['wide'] + .5, 7.6, .62, col=cols['inn'], grp='turn', thick=.6, **{**kw, 'a0': u0, 'a1': u1})
    f.limb(ch(5.0, 21.3, 2.0), ch(6.4, 18.6, 1.2), 2.7, 2.6, cols['out'], 'mantle').limb(ch(1.4, 22.2, 1.6), ch(5.0, 21.3, 2.0), 1.7, 2.5, cols['out'], 'mantle')
    if not side: f.limb(ch(-5.0, 21.5, 2.0), ch(-6.2, 18.8, 1.2), 2.6, 2.4, cols['out'], 'mantle').limb(ch(-1.4, 22.2, 1.6), ch(-5.0, 21.5, 2.0), 1.7, 2.4, cols['out'], 'mantle')
    else: f.limb(ch(3.4, 21.4, -1.6), ch(-4.6, 19.6, -2.2), .8, .7, cols['out'], 'cord')
    f.ball(ch(2.6, 21.0, -2.8) if side else ch(-2.8, 21.0, -2.6), (1.1, 1.1, .9), cols['pin'], 'pin')


# A hat: felt, its underside, the band, how wide the brim is (sideways, front to back), how far its rim hangs at the sides, how high the crown is, whether one side is pinned up
# (the grey underside then faces us), and the feather: where it runs, how full it is
FELT = (50, 46, 58)
HATS = dict(
    plain=dict(felt=FELT, under=(40, 36, 44), band=(96, 74, 58), brim=(8.0, 5.4), droop=1.8, high=3.0),
    cocked=dict(felt=FELT, under=(104, 104, 120), band=(150, 152, 164), brim=(8.6, 5.4), droop=1.4, high=3.2, up=(3.6, 2.9)),
    feather=dict(felt=FELT, under=(104, 104, 120), band=(158, 44, 44), brim=(8.6, 5.4), droop=1.4, high=3.2, up=(3.6, 2.9), plume=(178, 48, 46), quill=dict(root=(3.0, 32.2, -3.0), turn=(52, -30), long=9.4), full=(.9, 1.6, 1.5, .7)),
    plume=dict(felt=FELT, under=(104, 104, 120), band=(255, 210, 90), brim=(9.8, 5.8), droop=1.2, high=3.4, up=(4.2, 3.4), plume=(240, 228, 204), quill=dict(root=(2.4, 32.4, -3.2), turn=(66, -66), long=15.5), full=(1.3, 2.2, 2.5, 2.2, 1.0)))


def hat(f, c, hd, t, p):
    """A wide felt hat, tipped back a little so that his face stays free. The brim is one sheet, bent by numbers. A side that is pinned up is a plate of its own against the crown"""
    cols = seen(0, **{k: c[k] for k in ('felt', 'under', 'band', 'plume') if k in c}); C = hd(-.6 - t, 30.2, 1.0); (wx, wd) = c['brim']; stop = .34 * wx if 'up' in c else 99
    def brim(lo, hi):
        def make(at):
            o = at(C)
            def fn(q):
                X, Z, D = (q[..., i] - o[i] for i in range(3)); r = np.sqrt((X / wx) ** 2 + (D / wd) ** 2); h = -c['droop'] * (X / wx) ** 2 - .10 * D
                return np.maximum(np.maximum(np.maximum(Z - h - hi, h + lo - Z) * .7, (r - 1) * wd * .8), np.where(D < 2.5, X - stop, -9.))
            return fn
        return make
    f._add(brim(-.1, .7), cols['felt'], 'brim', lift=1.1)._add(brim(-.8, -.1), seen(0, c=tuple(v * .5 for v in c['felt']))['c'], 'brimunder')
    top = c['high']; f.rod((C[0], C[1], C[2]), (C[0], C[1] + top, C[2] + .3), (4.2, 3.7), cols['felt'], 'crown', lift=1.05).ball((C[0], C[1] + top, C[2] + .3), (3.7, 1.1, 3.5), cols['felt'], 'crown', lift=1.1)
    f.rod((C[0], C[1] + .4, C[2]), (C[0], C[1] + 1.6, C[2]), 4.5, cols['band'], 'band')
    if 'up' in c:
        (ua, ub), n = c['up'], V(.55, 0, -.835); T = V(.835, 0, .55); M = V(C[0] + 3.6, C[1] + ub - .4, C[2] - 2.6)
        def make(at):
            o = at(M)
            def fn(q): d = q - o; return (np.sqrt((d @ T / ua) ** 2 + (d[..., 1] / ub) ** 2 + ((d @ n - .12 * d[..., 1]) / .7) ** 2) - 1) * .7
            return fn
        f._add(make, cols['under'], 'up')
    if 'plume' in c:
        plume(f, c, hd(-t, 0), *p['plume'])


def plume(f, c, at=(0, 0, 0), bend=0., curl=0.):
    """One feather, pinned at the foot of the crown and drawn along a line whose heading turns evenly from root to tip. `bend` turns all of it, in degrees and most at the tip:
    below 0 it hangs or streams out to the right, above 0 it stands up and then lies over the crown. `curl` turns the tip alone, which is what lags when it moves"""
    q = c['quill']; (h0, h1), L, (x, z, d), n = q['turn'], q['long'], q['root'], 7; w = np.interp(np.linspace(0, 1, n + 1), np.linspace(0, 1, len(c['full'])), c['full']); col = seen(0, plume=c['plume'])['plume']
    pt = V(x, z, d) + V(*at)
    for i in range(n):
        s = (i + .5) / n; h = np.radians(h0 + (h1 - h0) * s + bend * (.55 + .45 * s) + curl * s * s); to = pt + V(np.cos(h), np.sin(h), .22 * np.cos(h)) * L / n
        f.limb(tuple(pt), tuple(to), w[i], w[i + 1], col, 'plume', deep=.7, lift=1.05); pt = to


def sasha(look='clear', near=-2.5, wear=None, on=None, feather=True, **pose):
    p = {**REST, **pose}; cols = COLORS.get(look, CLEAR); P = seen(0, **cols); g = P.__getitem__; f = Fig(near=near, lip=1.25)
    add = lambda a, b: tuple(x + y for x, y in zip(a, b + (0,) * (3 - len(b))))
    hip = lambda *a: add(a, p['hip']); ch = lambda *a: add(a, p['chest']); hd = lambda *a: add(a, p['head'])
    for n, h, k, a in (('R', (-2.5, 13, 1), (-2.9, 7, .5), (-3.1, 2.4, .5)), ('L', (2.2, 13, 1.6), (3.6, 7, .8), (4.2, 2.6, 2.4))):
        h, k, a = add(h, p['hip']), add(k, p['knee' + n]), add(a, p['foot' + n]); toe = (a[0] + (-.5 if n == 'R' else .8), a[1] - 1.1, a[2] - (2.8 if n == 'R' else 2.2))
        f.limb(h, k, 2.6, 2.3, g('trouser'), 'leg' + n).limb((k[0], k[1] - .6, k[2]), a, 2.5, 2.2, g('boot'), 'boot' + n).limb((a[0], a[1] - .8, a[2]), toe, 1.9, 1.6, g('boot'), 'boot' + n)
        if look != 'today': f.rod((k[0], k[1] - 1.6, k[2]), (k[0], k[1] - .2, k[2]), 2.75, g('strap'), 'cuff' + n, lift=1.5)
    wide = 0 if look == 'today' else .5
    f.skirt(7.6 + p['hip'][1], 15 + p['hip'][1], 6.6 + wide + abs(p['hem']) * .4, 4.6, .66, g('coat'), 'coat', x=-.1 + p['hip'][0] + p['hem'] * .5, d=1.6, split=2.6)
    f.limb(hip(-.2, 14.4, 1.2), ch(0, 20.4, 1.2), 4.4, 5.0, g('coat'), 'coat', deep=.72).limb(ch(-4.1, 20.9, 1.2), ch(4.1, 20.5, 1.2), 2.3, 2.3, g('coat'), 'coat', deep=.95)
    if look == 'today': f.limb(ch(-.2, 21.4, -1.9), hip(-.2, 16.4, -1.9), 1.7, .9, g('linen'), 'shirt', deep=.7)
    else: f.limb(ch(-.2, 21.6, -2.0), hip(-.2, 15.6, -2.0), 2.5, 1.5, g('linen'), 'shirt', deep=.7)
    f.box(hip(-.2, 13.8, 1), (4.7, 1.0, 3.7), g('strap'), 'belt')
    for n, sh, el, wr, ha, r in (('R', (-5.6, 20.2, 1), (-7.2, 15.7, .4), (-7.0, 13.4, -.6), (-6.9, 11.4, -1), 2.1), ('L', (5.5, 19.8, 1), (7.7, 15.7, .8), (6.2, 13.8, -1.8), (5.0, 13.2, -3), 2.1)):
        q = p['hand' + n]; m = tuple(v * .55 for v in q); e = add(add(el, m), p['chest']); w = add(add(wr, q), p['chest']); hnd = add(add(ha, q), p['chest'])
        f.limb(ch(*sh), e, 2.4, r, g('coat'), 'arm' + n).limb(e, w, 1.9, 1.7, g('coat'), 'arm' + n)
        if look != 'today': f.ball(((w[0] + hnd[0]) / 2, (w[1] + hnd[1]) / 2 + .2, (w[2] + hnd[2]) / 2), (1.9, 1.0, 1.7), g('linen'), 'wrist' + n)
        f.ball(hnd, (1.8, 1.8, 1.6), g('skin'), 'hand' + n, lift=1.1); f.grip('main_hand' if n == 'R' else 'off_hand', hnd)
    if p['blade']:                                                               # what he holds, from the named point of his main hand. The game will lay the weapon he carries here
        h = f.grips['main_hand']; u = np.asarray(p['blade'], float); L = np.linalg.norm(u); u /= L; at = lambda k: tuple(h + u * k)
        f.limb(at(-2.6), at(1.2), 1.0, 1.0, g('strap'), 'hilt').limb(at(1.6), at(2.2), 1.7, 1.7, g('brass'), 'guard', deep=.6).limb(at(2.6), at(L), 1.35, .55, seen(0, c=(206, 214, 224))['c'], 'blade', lift=1.1)
    f.limb(hip(5.8, 12.6, -1.4), hip(8.4 + p['hem'] * .5, 6.0, 2.2), 1.1, .8, g('strap'), 'sheath')
    f.limb(hip(-3.6, 13.4, -3.6), hip(-3.1, 7.4, -3.4), 1.0, .8, g('brass'), 'wand').ball(hip(-3.7, 14.8, -3.6), (1.5, 1.5, 1.4), g('brass'), 'wand', lift=1.2)
    f.limb(ch(0, 21.4, 1), hd(-.2, 24, 1), 1.8, 1.7, g('skin'), 'neck', lift=.86)
    t = p['tilt']; f.ball(hd(-.5, 26.8, 0), (3.8, 4.1, 3.4), g('skin'), 'head', lift=1.05 if look == 'today' else 1.12)
    if look == 'hat':
        f.ball(hd(-.2 - t, 26.2, 2.6), (4.3, 3.6, 2.4), g('hair'), 'hair').ball(hd(-.6 - t, 29.6, .6), (8.2, 1.15, 5.6), g('linen'), 'brim').ball(hd(-.5 - t, 31.4, 1), (4.2, 2.7, 3.6), g('linen'), 'crown').rod(hd(-.5 - t, 30.0, .9), hd(-.5 - t, 31.0, .9), 4.45, g('coat'), 'band')
    else: f.ball(hd(-.6 - t, 29.4, 1.6), (4.4, 3.0, 3.8), g('hair'), 'hair', lift=1. if look == 'today' else 1.2).ball(hd(-.2 - t, 26.8, 3.0), (4.5, 3.9, 2.6), g('hair'), 'hair')
    if on: hat(f, HATS[on] if feather else {k: v for k, v in HATS[on].items() if k != 'plume'}, hd, t, p)
    if wear: cape(f, CAPES[wear], p, ch)
    if look.startswith('scarf'):                                                 # wound once round the neck, lying on both shoulders, the loose end over the left one
        f.limb(ch(-4.6, 21.6, .6), ch(-1.2, 20.9, -2.6), 1.7, 1.9, g('linen'), 'scarf').limb(ch(-1.2, 20.9, -2.6), ch(2.2, 20.8, -2.6), 1.9, 1.9, g('linen'), 'scarf').limb(ch(2.2, 20.8, -2.6), ch(5.2, 21.8, .8), 1.9, 1.7, g('linen'), 'scarf')
        f.limb(ch(-2.8, 22.9, .4), ch(2.8, 22.7, .4), 1.5, 1.5, g('linen'), 'scarf2', deep=1.5, lift=.9)
        t1, t2 = p['tail'], p['tail'] * 2.1
        f.limb(ch(5.0, 21.4, 2.2), ch(8.4 + t1 * .5, 19.0 + abs(t1) * .4, 4.2), 1.7, 1.6, g('linen'), 'tail').limb(ch(8.4 + t1 * .5, 19.0 + abs(t1) * .4, 4.2), ch(10.4 + t2, 13.4 + abs(t2) * .7, 5), 1.6, 1.9, g('linen'), 'tail')
    f.dot(hd(-2.5, 26.6, 0), g('dark')).dot(hd(.5, 26.3, 0), g('dark'))
    f.grip('hip_wand', hip(-3.7, 14.8, -3.6)).grip('back', ch(0, 20, 4)).grip('head', hd(-.6, 31, 1))
    return f


def big(fig, k):
    """The same figure, k times the size"""
    o = Fig(near=fig.near * k, lip=fig.lip); K = SLIM
    for make, col, grp, lift, flat in fig.parts:
        def made(at, make=make):
            fn = make(lambda q: np.asarray(at(np.asarray(q, float) * k), float) / k); return lambda p: fn(p / k) * k
        o.parts.append((made, col, grp, lift, flat))
    o.dots = [(p * k, c) for p, c in fig.dots]; o.grips = {n: p * k for n, p in fig.grips.items()}; return o


def rim(a, col=(236, 222, 190)):
    """a pale line round the whole figure, one pixel, outside it. BREAKS the art bible's 12.1 (no ring, dark or pale)"""
    m = a[..., 3] > 0; r = np.zeros_like(m); r[1:] |= m[:-1]; r[:-1] |= m[1:]; r[:, 1:] |= m[:, :-1]; r[:, :-1] |= m[:, 1:]; r &= ~m
    r[-3:] = False; o = a.copy(); o[r] = (*[int(v) for v in seen(0, c=col)['c']], 255); return o


# The art bible's set (9.1): idle 2, walk 2, attack 1 to 2, hit 1. Only the first two are drawn so far, and only for the look with the scarf.
# Idle: he settles on his good leg and looks up again. Walk: the bad knee (his left) swings a little lower and shorter than the good one.
FRAMES = dict(
    idle_1=dict(),
    idle_2=dict(chest=(0, -1), head=(0, -1), handR=(0, -.6, 0), handL=(0, -.6, 0), tail=-1.),
    walk_1=dict(hip=(0, 1), chest=(0, 1), head=(0, 1), footR=(0, 0, -.6), kneeR=(0, 1.0, -2.6), footL=(-.4, 2.4, 2), kneeL=(-.4, 1.6, 0), handR=(.6, .6, 2.2), handL=(.6, -.4, -2.2), hem=-1., tail=1.8),
    walk_2=dict(chest=(.4, 0), head=(.4, 0), footL=(-.4, .3, -2.2), kneeL=(-.3, .4, -2.6), footR=(.4, 3.2, 2.4), kneeR=(0, 2.0, 0), handR=(-.6, .6, -2.4), handL=(-.4, 1.0, 1.4), hem=1., tail=.4))

# Attack: one motion, no wind-up (his card). He steps in on the good leg and the blade is already coming round; then it is past, and the cape follows. Hit: he takes it low, chin down
# and knees bent, arms close. The blade is a stand-in until the weapon he carries is drawn on him.
ACTS = dict(
    attack_1=dict(hip=(-.6, -1), chest=(-1.4, -1.2), head=(-1.6, -1.4), tilt=-.4, footR=(-1.6, .2, -.6), kneeR=(-1.6, -.4, -2.6), footL=(1.6, 0, 1.4), kneeL=(1.0, -.6, .6),
                  handR=(-3.6, 6.4, -4.6), handL=(1.2, 1.4, 1.6), hem=.8, tail=1.6, blade=(-9, 7, -3)),
    attack_2=dict(hip=(-.4, -1.2), chest=(.2, -1.6), head=(-.2, -1.8), footR=(-1.6, .2, -.6), kneeR=(-1.6, -.4, -2.6), footL=(1.6, 0, 1.4), kneeL=(1.0, -.6, .6),
                  handR=(8.4, 6.0, -6.4), handL=(1.6, 1.0, 2), hem=-.6, tail=-1.2, blade=(10.5, 1, -2)),
    hit=dict(hip=(.8, -1.6), chest=(1.4, -2.4), head=(1.0, -3.4), tilt=.6, footR=(-.8, 0, 0), kneeR=(-1.0, -.8, -1.6), footL=(1.0, 0, .6), kneeL=(1.2, -.8, -.8),
             handR=(3.6, 6.4, -4), handL=(-2.4, 3.0, -2.2), hem=.8, tail=-1.6))

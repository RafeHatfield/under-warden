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

REST = dict(hip=(0, 0), chest=(0, 0), head=(0, 0), tilt=0., handR=(0, 0, 0), handL=(0, 0, 0), kneeR=(0, 0, 0), footR=(0, 0, 0), kneeL=(0, 0, 0), footL=(0, 0, 0), hem=0., tail=0.)


def sasha(look='clear', near=-2.5, **pose):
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
    f.limb(hip(5.8, 12.6, -1.4), hip(8.4 + p['hem'] * .5, 6.0, 2.2), 1.1, .8, g('strap'), 'sheath')
    f.limb(hip(-3.6, 13.4, -3.6), hip(-3.1, 7.4, -3.4), 1.0, .8, g('brass'), 'wand').ball(hip(-3.7, 14.8, -3.6), (1.5, 1.5, 1.4), g('brass'), 'wand', lift=1.2)
    f.limb(ch(0, 21.4, 1), hd(-.2, 24, 1), 1.8, 1.7, g('skin'), 'neck', lift=.86)
    t = p['tilt']; f.ball(hd(-.5, 26.8, 0), (3.8, 4.1, 3.4), g('skin'), 'head', lift=1.05 if look == 'today' else 1.12)
    if look == 'hat':
        f.ball(hd(-.2 - t, 26.2, 2.6), (4.3, 3.6, 2.4), g('hair'), 'hair').ball(hd(-.6 - t, 29.6, .6), (8.2, 1.15, 5.6), g('linen'), 'brim').ball(hd(-.5 - t, 31.4, 1), (4.2, 2.7, 3.6), g('linen'), 'crown').rod(hd(-.5 - t, 30.0, .9), hd(-.5 - t, 31.0, .9), 4.45, g('coat'), 'band')
    else: f.ball(hd(-.6 - t, 29.4, 1.6), (4.4, 3.0, 3.8), g('hair'), 'hair', lift=1. if look == 'today' else 1.2).ball(hd(-.2 - t, 26.8, 3.0), (4.5, 3.9, 2.6), g('hair'), 'hair')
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

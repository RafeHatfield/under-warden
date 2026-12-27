"""Weapons, armor, wands, rings and the key for floors 1 to 6. Numbers only; figure.py draws them.

A long thing lies ON the furniture's slant line: grip at the lower left, business end at the upper right. Its light side is the upper left.
Everything shows what holds it together: cord on a grip, rivets, a wedge, a strap (art bible 7.1).
A wand's head looks like what it does, and matches the sign on the scroll of the same name where there is one.
"""
from figure import *
from items import mix, GLASS, PAPER, STRING, ROPE, CLOTH, _tag

STEEL, IRON, WOOD, WOOD_D, HIDE, HIDE_D, CORD, BONE, BRASS, TIN = (150, 176, 210), (100, 116, 146), (128, 100, 76), (88, 68, 58), (120, 92, 74), (80, 62, 56), (70, 54, 52), (206, 198, 170), (232, 178, 74), (138, 156, 178)
C45 = 2 ** -.5


class Gear(Fig):
    """Fig, plus points measured along the slant line: t from the lower left end, s to its lower right side"""
    def __init__(f, length, z=2.6, **k): super().__init__(**k); f.x0 = -length * C45 / 2; f.z0 = z
    def p(f, t, s=0., d=0.): return (f.x0 + (t + s) * C45, f.z0 + (t - s) * C45, d)
    def bar(f, t0, t1, r0, r1, col, grp, s0=0., s1=None, d=0., **k): return f.limb(f.p(t0, s0, d), f.p(t1, s0 if s1 is None else s1, d), r0, r1, col, grp, **k)
    def across(f, t, s0, s1, r, col, grp, d=-1., t1=None, **k): return f.limb(f.p(t, s0, d), f.p(t if t1 is None else t1, s1, d), r, r, col, grp, **k)
    def knob(f, t, r, col, grp, s=0., d=-1., **k): return f.ball(f.p(t, s, d), (r, r, r), col, grp, **k)
    def blade(f, t0, t1, w, tip, col=STEEL, d=0., bright=1.22, dark=.8):
        """two halves, the upper left one lit"""
        for s, g, l in ((-w * .5, 'bladeL', bright), (w * .5, 'bladeR', dark)): f.bar(t0, t1 - tip, w * .56, w * .56, col, g, s0=s, d=d, lift=l).bar(t1 - tip, t1, w * .56, .3, col, g, s0=s, s1=0., d=d, lift=l)
        return f
    def cord(f, t0, t1, r, col=CORD):
        f.bar(t0, t1, r, r, col, 'grip')
        for k, t in enumerate(np.arange(t0 + 1.4, t1 - .4, 2.4)): f.across(t, -r * .7, r * .7, .4, mix(col, .35), f'turn{k}', d=-r)
        return f


# ---- weapons
def dagger():
    f = Gear(20).cord(1.6, 6.4, 1.25); f.knob(.8, 1.5, IRON, 'pommel').across(7.4, -3.4, 3.4, 1.0, IRON, 'guard')
    return f.blade(8, 20, 1.9, 5)
def keen_dagger():
    """a needle, honed until it shines"""
    f = Gear(23).cord(1.6, 6.6, 1.15, (58, 70, 104)); f.knob(.8, 1.4, STEEL, 'pommel').across(7.6, -2.6, 2.6, .9, STEEL, 'guard')
    return f.blade(8.2, 23, 1.35, 9, (206, 222, 240), bright=1.2, dark=.86)
def quickfang_dagger():
    """a tooth with a handle"""
    f = Gear(20).cord(.8, 6.4, 1.35, HIDE_D); f.across(7.2, -2.4, 2.4, 1.3, HIDE, 'guard')
    for s, g, l in ((-.7, 'bladeL', 1.12), (.7, 'bladeR', .78)): f.bar(8, 13.5, 1.7, 1.5, BONE, g, s0=s * 1.1, s1=s + .6, lift=l).bar(13.5, 19.6, 1.5, .35, BONE, g, s0=s + .6, s1=-3.6, lift=l)
    return f
def shortsword():
    f = Gear(27).cord(1.8, 7.0, 1.3); f.knob(.9, 1.7, IRON, 'pommel').across(8.2, -4.2, 4.2, 1.1, IRON, 'guard')
    return f.blade(9, 27, 2.3, 4.5)
def vicious_shortsword():
    """barbs down both edges, so that it hurts coming out as well"""
    f = Gear(28).cord(1.8, 7.0, 1.3, (92, 40, 40)); f.knob(.9, 1.7, IRON, 'pommel').across(8.2, -3.6, 0, 1.1, IRON, 'guard', t1=9.2).across(9.2, 0, 3.6, 1.1, IRON, 'guard', t1=8.2)
    f.blade(9, 28, 2.0, 5, (128, 142, 168))
    for t in (13.4, 19.0):
        for s in (-1, 1): f.limb(f.p(t + 2.2, s * 1.4), f.p(t - .6, s * 4.8), 1.5, .4, (128, 142, 168), 'bladeL' if s < 0 else 'bladeR', lift=1.22 if s < 0 else .8)
    return f
def longsword():
    f = Gear(35, z=2.2).cord(2.0, 8.6, 1.3); f.knob(1.0, 1.8, IRON, 'pommel').across(9.8, -5.4, 5.4, 1.1, IRON, 'guard')
    return f.blade(10.6, 35, 2.1, 5)
def fine_longsword():
    """the same sword made by someone who minded: blue steel, a fuller, tips turned down on the guard"""
    f = Gear(35, z=2.2).cord(2.0, 8.6, 1.3, (52, 74, 122)); f.knob(1.0, 1.9, (196, 206, 220), 'pommel').across(9.8, -4.4, 4.4, 1.1, (196, 206, 220), 'guard')
    for s in (-1, 1): f.limb(f.p(9.8, s * 4.4, -1), f.p(12.2, s * 6.2, -1), 1.1, .8, (196, 206, 220), 'guard')
    f.blade(10.6, 35, 2.3, 5.5, (172, 196, 226)); return f.bar(11, 26, .6, .5, (72, 92, 130), 'fuller', d=-2.4)
def greatsword():
    f = Gear(37, z=2.0).cord(2.2, 10.6, 1.45); f.knob(1.2, 2.1, IRON, 'pommel').across(12.0, -6.2, 6.2, 1.3, IRON, 'guard')
    f.blade(12.8, 37, 3.1, 6); return f.across(16.0, -4.8, 4.8, .9, STEEL, 'lugs', d=.6).bar(14, 26, .7, .6, (84, 98, 124), 'fuller', d=-3.2)
def rapier():
    """nearly all point"""
    f = Gear(36, z=2.2).cord(1.6, 6.2, 1.15); f.knob(.8, 1.5, STEEL, 'pommel')
    for s, r in ((-2.2, 1.5), (0, 2.2), (2.2, 1.5)): f.knob(8.2 - abs(s) * .35, r, IRON, 'cup', s=s, lift=1.15)
    return f.across(6.8, -5.0, 5.0, .7, STEEL, 'guard', d=1).blade(10, 36, .95, 12, bright=1.25, dark=.95)
def spear():
    f = Gear(37, z=2.0).bar(0, 28, 1.1, 1.1, WOOD, 'shaft'); f.blade(29.6, 37, 2.4, 5.4).bar(27, 30.2, 1.7, 1.5, IRON, 'socket', d=-.4)
    for t in (23.6, 25.4): f.across(t, -1.2, 1.2, .8, ROPE, f'lash{t}', d=-1)
    return f
def battleaxe():
    """a big bearded blade, wedged on"""
    f = Gear(31, z=2.4).bar(0, 30, 1.25, 1.25, WOOD, 'shaft').cord(3, 9, 1.4); q = [(16.0, -8.4), (18.6, -9.8), (21.8, -10.4), (25.0, -9.8), (27.6, -8.4)]
    for t, s in q: f.limb(f.p(22.4, -1.0, 0), f.p(t, s + .8, 0), 2.1, 1.5, IRON, 'head')
    for a, b in zip(q, q[1:]): f.limb(f.p(*a, -.8), f.p(*b, -.8), .95, .95, STEEL, 'edge', lift=1.25)
    return f.limb(f.p(22.4, 1, 0), f.p(22.4, 4.4, 0), 1.7, .7, IRON, 'spike', lift=.85).box(f.p(22.4, 0, -1.4), (1.8, 2.5, 1.2), IRON, 'eye', tilt=45, r=.7, lift=1.15)
def mace():
    f = Gear(28).bar(0, 20, 1.2, 1.2, WOOD_D, 'shaft', lift=1.2).cord(2, 7, 1.4); f.knob(23.4, 3.9, IRON, 'head')
    for a in range(0, 360, 60): f.limb(f.p(23.4 + 3.4 * np.cos(np.radians(a)), 3.4 * np.sin(np.radians(a)), -.6), f.p(23.4 + 5.6 * np.cos(np.radians(a)), 5.6 * np.sin(np.radians(a)), -.6), 1.35, .7, STEEL, f'fl{a}')
    return f.across(18.6, -1.6, 1.6, 1.0, STEEL, 'collar')
def club():
    f = Gear(29).bar(0, 12, 1.4, 1.9, WOOD, 'club').bar(12, 25.5, 1.9, 4.0, WOOD, 'club').cord(1, 6, 1.6)
    for t, s in ((17, -1.2), (21, 1.4), (24.4, -1.6)): f.knob(t, 1.15, IRON, f'nail{t}', s=s, d=-3.6, lift=1.3)
    return f
WEAPONS = dict(dagger=dagger, club=club, shortsword=shortsword, longsword=longsword, mace=mace, rapier=rapier, spear=spear, battleaxe=battleaxe, greatsword=greatsword, fine_longsword=fine_longsword, keen_dagger=keen_dagger, quickfang_dagger=quickfang_dagger, vicious_shortsword=vicious_shortsword)


# ---- armor: it stands as if someone were in it
def _vest(col, sleeves=False):
    f = Fig(near=-4, lip=1.3)
    if sleeves:
        for s in (-1, 1): f.limb((s * 6.0, 16.6, .6), (s * 10.2, 11.0, .2), 3.2, 3.0, col, f'sleeve{s}')
    f.skirt(0.8, 9, 7.8, 6.6, .55, col, 'body', d=.4).limb((0, 8, .4), (0, 14.4, .4), 6.6, 7.4, col, 'body', deep=.55)
    for s in (-1, 1): f.limb((s * 5.0, 16.4, .6), (s * 3.6, 18.6, .6), 2.5, 2.1, col, 'body')
    return f.ball((0, 19.6, -.6), (3.3, 2.7, 3.0), (34, 28, 30), 'neck')
def leather_armor():
    f = _vest(HIDE).box((0, 8.4, .4), (7.3, 1.1, 4.3), HIDE_D, 'belt').box((0, 8.4, -4.4), (1.6, 1.6, .6), IRON, 'buckle', lift=1.2)
    for z in (11.4, 13.4, 15.4): f.limb((-1.5, z, -4.6), (1.5, z + .7, -4.6), .5, .5, STRING, f'lace{z}')
    return f
def studded_leather():
    f = _vest((104, 76, 62)).box((0, 7.6, .4), (7.4, 1.0, 4.3), HIDE_D, 'belt')
    for z, xs in ((3.6, (-5, -1.7, 1.7, 5)), (10.8, (-4.8, -1.6, 1.6, 4.8)), (13.6, (-5.4, -1.8, 1.8, 5.4)), (16.2, (-5.2, 5.2))):
        for x in xs: f.dot((x - .5, z, -2.4), (214, 220, 228)).dot((x + .5, z - 1, -2.4), (66, 48, 42))
    return f
def chain_mail():
    f = _vest((118, 134, 160), True).box((0, 8.0, .4), (7.4, .9, 4.3), HIDE_D, 'belt'); a, b = (152, 170, 198), (92, 106, 132)
    R = ['a..ba..ba..ba..ba..ba', '..ba..ba..ba..ba..ba.']; f.stamp((.4, 9.0, -.6), [R[k // 1 % 2] for k in range(20)], {'a': a, 'b': b}, on=('body', 'sleeve-1', 'sleeve1')); return f
def leather_helmet():
    """a riveted cap with a face opening, a nose guard and two cheek flaps"""
    f = Fig(near=-4, lip=1.3).ball((0, 9.6, 0), (7.4, 7.8, 6.4), HIDE, 'cap').rod((0, 7.6, 0), (0, 9.6, 0), 7.9, IRON, 'brim', lift=1.1)
    f.limb((0, 7.0, -3.4), (0, 2.6, -3.4), 3.8, 3.4, (30, 25, 28), 'dark').limb((0, 9.4, -7.4), (0, 4.0, -7.6), 1.1, .8, IRON, 'nose', lift=1.2)
    for s in (-1, 1): f.limb((s * 5.8, 7.4, -3.4), (s * 4.8, 1.6, -4.2), 2.3, 1.5, HIDE, f'cheek{s}', lift=1.1).limb((s * 4.6, 1.4, -5), (s * 3.2, .2, -5.4), .7, .6, STRING, f'tie{s}')
    f.limb((0, 17.2, -1.4), (0, 11.4, -6.0), 1.2, 1.2, HIDE_D, 'ridge', lift=1.4)
    return f
def leather_boots():
    f = Fig(near=-5, lip=1.3)
    for x, d, g in ((4.6, 3.0, 'L'), (-4.2, -1.0, 'R')):
        f.limb((x, 3.0, d), (x, 11.6, d), 2.9, 3.4, HIDE, 'shaft' + g).limb((x, 2.4, d), (x - 2.2, 2.0, d - 3.6), 2.6, 2.1, HIDE, 'shaft' + g).rod((x, 11.0, d), (x, 13.4, d), 3.9, HIDE_D, 'cuff' + g, lift=1.25).ball((x, 13.4, d), (2.7, 1.2, 2.4), (32, 26, 28), 'in' + g)
        f.limb((x - 2.8, 6.0, d - 2), (x + 2.8, 6.4, d - 2), .8, .8, HIDE_D, 'strap' + g).box((x - 1, .6, d - 1.6), (3.4, .7, 3.6), (48, 38, 36), 'sole' + g, r=.4)
    return f
def shield():
    """the same shield the skeletons carry"""
    f = Fig(near=-4); f.rod((0, 10, -1.6), (0, 10, 0), 9.8, IRON, 'rim', flat=True).rod((0, 10, -1.9), (0, 10, -1.2), 8.3, WOOD, 'board', flat=True)
    for x in (-3.8, 0, 3.8): f.limb((x, 10 - (8.0 ** 2 - x * x) ** .5, -2.0), (x, 10 + (8.0 ** 2 - x * x) ** .5, -2.0), .35, .35, WOOD_D, f'plank{x}')
    f.ball((0, 10, -2.4), (3.0, 3.0, 1.8), IRON, 'boss', lift=1.2)
    for a in range(45, 405, 90): f.dot((9.0 * np.cos(np.radians(a)), 10 + 9.0 * np.sin(np.radians(a)), -1.6), (206, 214, 224))
    return f
ARMOR = dict(leather_armor=leather_armor, studded_leather=studded_leather, chain_mail=chain_mail, leather_helmet=leather_helmet, leather_boots=leather_boots, shield=shield)


# ---- wands: a stick, a cord grip, and a head that looks like what it does
def _stick(col=WOOD, L=17, r=(1.0, 1.25), z=3.0): return Gear(24, z=z).bar(0, L, r[0], r[1], col, 'stick').cord(1.6, 6.2, 1.3)
def _head(f, rows, key, t=20., s=0.): return f.stamp(f.p(t, s, -3), rows, key)
def w_lightning():
    f = _stick(IRON); return _head(f, ["......yy", ".....yW.", "...yyW..", "..yWWyy.", "....yWy.", "...yW...", "..yW....", ".yy....."], {'y': (236, 196, 62), 'W': (255, 244, 180)}, 20)
def w_fireball():
    f = _stick((78, 60, 56)); f.knob(20.4, 3.7, (238, 112, 40), 'orb', lift=1.05)
    for s in (-1, 1): f.limb(f.p(15.6, s * 1.4, -2), f.p(19.4, s * 4.4, -2), 1.0, .9, IRON, f'claw{s}').limb(f.p(19.4, s * 4.4, -2), f.p(23.4, s * 2.8, -2), .9, .45, IRON, f'claw{s}')
    return f.dot(f.p(21.4, -1.2, 0), (255, 232, 150)).dot(f.p(20.4, -1.2, 0), (255, 232, 150)).dot(f.p(20.9, -.4, 0), (255, 206, 100))
def w_slow():
    """a snail's shell"""
    f = _stick(WOOD); k = (154, 116, 168); f.knob(20.0, 4.5, k, 'shell'); return _head(f, [".ddddd.", "dd...dd", "d.ddd.d", "d.d.d.d", "d.dd..d", "d....dd", ".dddd.."], {'d': mix(k, .5, 0)}, 20.2)
def w_glue():
    """amber that hasn't finished dripping"""
    f = _stick(WOOD_D); k = (222, 172, 62); f.knob(19.6, 3.8, k, 'blob'); x, z, d = f.p(19.6, 0, -1)
    for dx, l, r in ((-2.4, 6.2, 1.0), (.6, 9.4, 1.25), (3.0, 5.4, .9)): f.limb((x + dx, z - 2, d - 1), (x + dx, z - l, d - 1), r, r * 1.15, k, 'blob')
    return f.dot((x - 1.6, z + 2.4, d), (255, 240, 190)).dot((x - 2.4, z + 1.6, d), (255, 240, 190))
def w_rage():
    """a red fist"""
    f = _stick(WOOD_D); k = V(178, 48, 40); return _head(f, [".LL.LL.L..", "LGGLGGLGm.", "LGgLGgLGgm", "LGgLGgLGgm", "GmmmmmmmGm", "GGGGGLLgGm", ".gGGGGGGm.", ".mgGGGgm..", "..mmmmm..."], {'L': k * 1.45, 'G': k * 1.15, 'g': k * .9, 'm': k * .6}, 20)
def w_yo_mama():
    """a mouth that won't shut"""
    f = _stick(WOOD); k = V(196, 70, 76); return _head(f, ["..LL..LL..", ".LGGLLGGm.", "LGWWWWWWGm", "GxxxxxxxxG", "GxxxxxxxxG", "GxxTTTTxxm", ".GTTTTTTm.", "..GGGGmm.."], {'L': k * 1.35, 'G': k * 1.1, 'm': k * .7, 'x': (44, 20, 28), 'W': (240, 236, 220), 'T': (224, 118, 122)}, 20)
def w_confusion():
    """a stick that lost its way"""
    f = Gear(24, z=3.0); k = (150, 96, 160); P = [(0, 0), (6, 0), (9, 2.4), (12, -2.4), (15, 2.8), (18, -2.8), (21, 2.6), (24, -1)]
    for i, (a, b) in enumerate(zip(P, P[1:])): f.limb(f.p(*a), f.p(*b), 1.25, 1.25, WOOD if i < 1 else k, 'stick' if i < 1 else 'twist', lift=1 + .12 * (i % 2))
    return f.cord(1, 5.6, 1.35).knob(24.4, 1.7, mix(k, .4), 'tip', s=-1.2)
def w_invisibility():
    """there is a middle. You just can't see it"""
    f = Gear(25, z=3.0).bar(0, 7.6, 1.15, 1.2, WOOD, 'stick').cord(1.2, 6, 1.35).bar(17.4, 21, 1.25, 1.25, WOOD, 'far'); f.knob(22.6, 2.6, (176, 204, 220), 'glass', lift=1.1)
    for t in (9.8, 12.4, 15.0): f.knob(t, .8, (196, 214, 226), f'speck{t}')
    return f
def w_haste():
    """wings"""
    f = _stick((108, 132, 150), 17); k = V(216, 224, 232); return _head(f, ["LL..........LL", "LGL........LGL", "gLGL..tt..LGLg", ".gLGLTTttLGLg.", "..gLGTttnGLg..", "...ggttnngg...", "....g.nn.g....", "......nn......"], {'L': k * 1.08, 'G': k * .95, 'g': k * .7, 'T': (150, 230, 232), 't': (64, 170, 184), 'n': (34, 104, 122)}, 18.6)
def w_fear():
    """a pale thing, screaming"""
    f = _stick((70, 66, 78)); k = V(206, 208, 198); return _head(f, ["..LLLL..", ".LGGGGg.", "LGGGGGGg", "GxxGxxGg", "GxxGxxGg", "GGGGGGgg", ".GxxxGg.", ".GxxxGm.", ".GxxxGm.", "..GGgm.."], {'L': k * 1.15, 'G': k, 'g': k * .8, 'm': k * .62, 'x': (28, 24, 32)}, 20)
def w_silence():
    """a pale thing like the one on the wand of fear, gagged"""
    f = _stick(WOOD_D); k = V(196, 184, 160); q = V(150, 66, 62); return _head(f, ["..LLLL....", ".LGGGGg...", "LGGGGGGg..", "GxxGxxGg..", "GGGGGGgg..", "RRRRRRRrR.", "RRRRRRRrrR", "rrrrrrrr.r", ".GGGGgm..r", "..gmmm...."], {'L': k * 1.15, 'G': k, 'g': k * .8, 'm': k * .6, 'x': (28, 24, 32), 'R': q, 'r': q * .68}, 20)
def w_teleportation():
    """a hoop, with a bit of somewhere else in it"""
    f = _stick((92, 82, 110), 15); x, z, d = f.p(20.2, 0, 0); q = [(x + 4.6 * np.cos(a), z + 4.6 * np.sin(a), d) for a in np.linspace(0, 2 * np.pi, 17)]
    for a, b in zip(q, q[1:]): f.limb(a, b, 1.1, 1.1, (166, 128, 196), 'hoop')
    return f.stamp((x, z, d), [".vvv.", "vVWVv", "vWWVv", "vVVVv", ".vvv."], {'v': (74, 48, 118), 'V': (140, 92, 190), 'W': (236, 214, 250)})
def hollowmark():
    """Marya. Brass, two bands, one warm light. The best made thing in the game"""
    f = Gear(27, z=2.8, lip=1.2).bar(0, 20, 1.35, 1.7, BRASS, 'rod', lift=.95).knob(.8, 2.0, BRASS, 'foot', lift=1.1).cord(2.8, 8.4, 1.6, (108, 58, 42))
    for t in (9.6, 17.8): f.across(t, -1.9, 1.9, 1.05, BRASS, f'band{t}', lift=1.2)
    for s in (-1, 1): f.limb(f.p(19, s * 1.2, -.6), f.p(22.4, s * 3.6, -.6), 1.05, .9, BRASS, f'arm{s}').limb(f.p(22.4, s * 3.6, -.6), f.p(26.4, s * 2.0, -.6), .9, .45, BRASS, f'arm{s}')
    f.knob(23.0, 2.3, (255, 226, 160), 'light', lift=1.1); return f.dot(f.p(23.4, -.6, 0), (255, 252, 232)).dot(f.p(12.4, -.8, -1.6), (255, 236, 176)).dot(f.p(13.4, -.8, -1.6), (255, 236, 176))
def sunder():
    """Sasha's Sunder: a tin cloak clasp. Two round plates that sit at the collar bones, a chain between them, and the right plate bent"""
    k = V(*TIN); f = Fig(near=0).ball((-8, 7.6, 0), (3, 3, 1.5), TIN, 'under').ball((7.4, 7, 0), (3, 2.6, 1.5), TIN, 'under')
    return f.stamp((0, 7.4, 0), ["..LLLLL..................", ".LGGGGGm..........LLLLL..", "LGGdddGGm........LGGGGGm.", "LGdGLGdGmCC.....CCGdddGm.",
        "LGdLWGdGmcCC...CCcdLWdm..", "LGdGGGdGm..CC.CC.GdGGmLL.", "LGGdddGGm..cCCCc.GGmmLGGm", ".mGGGGGm....cCc..mmmLGGGm", "..mmmmm.............LGGm.", "....................mmm.."],
        {'W': k * 1.65, 'L': k * 1.35, 'G': k * 1.08, 'm': k * .55, 'd': k * .66, 'C': k * 1.3, 'c': k * .7})
def unknown_wand():
    f = Gear(24, z=3.0).bar(0, 21, 1.1, 1.5, (98, 94, 108), 'stick').cord(1.6, 6.2, 1.35).bar(17.6, 23.0, 2.7, 2.4, (96, 100, 124), 'wrap', lift=1.1)
    for t in (18.4, 21.6): f.across(t, -2.4, 2.4, .6, STRING, f'tie{t}', d=-2.6)
    return _tag(f, f.p(13.6, 4.6, -3))
WANDS = dict(lightning=w_lightning, fireball=w_fireball, slow=w_slow, glue=w_glue, rage=w_rage, yo_mama=w_yo_mama, confusion=w_confusion, invisibility=w_invisibility, haste=w_haste, fear=w_fear, silence=w_silence, teleportation=w_teleportation)


# ---- rings: one band on edge, one setting
def _band(col, r=1.15, R=5.0, wave=0.):
    f = Fig(near=-2); q = [((R + wave * np.sin(8 * a)) * np.cos(a), 6.2 + (R + wave * np.sin(8 * a)) * np.sin(a), 0) for a in np.linspace(0, 2 * np.pi, 33)]
    for a, b in zip(q, q[1:]): f.limb(a, b, r, r, col, 'band')
    return f
def r_protection():
    k = V(70, 112, 190); return _band(STEEL, 1.3).stamp((0, 12.4, -1), ["sssssss", "sLLGGgs", "sLGGGgs", "sGGGgms", ".sGgms.", "..sms.."], {'s': V(*STEEL) * .8, 'L': k * 1.6, 'G': k * 1.15, 'g': k * .85, 'm': k * .6})
def r_regeneration():
    k = V(92, 158, 74); f = _band((104, 92, 58), 1.1, wave=.3); return f.stamp((0, 13.0, -1), ["LL.....LL", "LGG...GGg", ".GGg.GGg.", "..GgGGm..", "...Ggm...", "....m...."], {'L': k * 1.5, 'G': k * 1.1, 'g': k * .8, 'm': k * .55})
def r_strength():
    """a thick band with a bull's horns"""
    k = V(214, 206, 178); return _band(IRON, 1.8, 4.6).stamp((0, 13.0, -1), ["L.........L", "LG.......Lg", "LGg.....LGg", ".LGgiiiLGg.", "..GGiIigg..", "...giiig...", "....iii...."], {'L': k * 1.1, 'G': k * .92, 'g': k * .66, 'I': V(*IRON) * 1.5, 'i': V(*IRON) * 1.05})
def r_dexterity():
    """a quill bent into a ring"""
    k = V(218, 224, 214); f = _band((196, 178, 120), .8, 5.0); return f.stamp((1.0, 13.0, -1), ["........LL", "......LLGg", "....LLGGg.", "..LLGGgg..", ".LGGGgg...", "LGGgg.....", ".mm......."], {'L': k * 1.1, 'G': k * .92, 'g': k * .7, 'm': (150, 126, 70)})
def r_clarity():
    return _band((206, 214, 224), .95).stamp((0, 13.0, -1), ["...W...", "..WWb..", ".WWbbc.", "WWbbbcc", ".Wbbcc.", "..bcc..", "...c..."], {'W': (250, 254, 255), 'b': (176, 222, 240), 'c': (104, 160, 194)})
def r_searching():
    """it looks back"""
    return _band((132, 112, 92), 1.2).stamp((0, 12.8, -1), ["..ddddd..", ".dWWWWWd.", "dWWGkGWWd", "dWWkkkWWd", "dWWGkGWWd", ".dWWWWWd.", "..ddddd.."], {'d': (96, 78, 62), 'W': (228, 224, 206), 'G': (92, 154, 86), 'k': (28, 30, 34)})
def unknown_ring(): return _tag(_band((120, 116, 124), 1.25), (5.0, 4.8, -2))
RINGS = dict(protection=r_protection, regeneration=r_regeneration, strength=r_strength, dexterity=r_dexterity, clarity=r_clarity, searching=r_searching)


def key():
    """pale iron, because the game tints it in the color of its lock"""
    k = (200, 204, 210); f = Gear(24, z=3.6).bar(6, 23, 1.15, 1.15, k, 'shank'); q = [f.p(3.4 + 3.6 * np.cos(a), 3.6 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 15)]
    for a, b in zip(q, q[1:]): f.limb(a, b, 1.15, 1.15, k, 'bow')
    for t, l in ((22.0, 4.8), (18.6, 3.8)): f.bar(t, t, 1.1, 1.1, k, 'bit', s0=1, s1=l)
    return f.across(8.2, -1.6, 1.6, .9, k, 'collar', lift=1.15)
SPECIAL = dict(hollowmark=hollowmark, sunder=sunder, key=key); UNKNOWN = dict(wand=unknown_wand, ring=unknown_ring)

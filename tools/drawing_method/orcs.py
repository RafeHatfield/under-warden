"""Orcs with bearing: three soldiers, and the brute as their kin. Rafe, 2026-12-31: "now they are all shoulder & bestial. I do want the beast but also kind of like in wow,
an inherent respect or dignity. Also the edges get a bit hard to distinguish from ground due to armour color."

They are soldiers who have held one post for four hundred years, so they stand like it. Against the ones in monsters.py:
  the head is a third smaller, sits ON a neck, and there is a chest under the chin instead of a belt
  the back is straight and the hands are doing something: resting on a weapon, holding a shield, holding the line's rope
  the brow is level and there is an eye under it, so it looks back at you. It doesn't snarl
  what touches the floor in the picture is dark and cool (wolf pelt, black iron, boots). Nothing on the outside is tan. Pale things sit inside the shape
"""
from figure import *
from cast import seen

C = seen(1.5, skin=(90, 112, 66), skin_d=(68, 86, 52), brute=(112, 124, 70), pelt=(56, 48, 50), pelt_l=(116, 106, 100), jerkin=(78, 60, 52), hair=(62, 56, 62), grey=(168, 164, 158), hide=(68, 52, 46), coat=(58, 56, 68), boot=(52, 42, 42), iron=(108, 114, 122),
         blackiron=(74, 76, 86), rope=(206, 184, 132), steel=(176, 184, 192), timber=(92, 64, 46), strap=(40, 32, 32), tooth=(236, 222, 180), bone=(210, 198, 164), dark=(20, 16, 18), eye=(255, 206, 96), fur=(184, 178, 168))
c = C.__getitem__


def key(skin='skin', **more):
    s = V(*c(skin)); t = V(*c('tooth')); return {'L': s * 1.4, 'G': s * 1.18, 'g': s, 'm': s * .8, 'd': s * .62, 'x': s * .4, 'T': t, 't': t * .74, 'e': c('dark'), 'A': c('eye'), **more}


FACE = ["...LLLGGG...",
        "..LGGGGGGm..",
        ".LGGGGGGGgm.",
        ".LGGGGGGggm.",
        "LLLGmggLLLgd",
        "mxxxxmxxxxxd",
        ".xeAxGgxAex.",
        ".GmdLGgmdgm.",
        ".GGxGGgxggm.",
        "TLGGGGGgggmT",
        "TTmxxxxxxmTT",
        "GTxGGGGgmxTd",
        "LGmGGGGggdgd",
        ".GGGGGGgggd.",
        "..mggggmmd.."]
ELDER = FACE[:4] + ["LHHHgmgHHHgd", "HxxxxmxxxxHd"] + FACE[6:7] + [".GxdLGgmxdm."] + FACE[8:]                          # white brows, and lines under the eyes
CHIPPED = FACE[:9] + [q[:10] + r for q, r in zip(FACE[9:11], ("gm", "mT"))] + FACE[11:]                             # one tusk broken off short
CHEST = ["xxxxxxxxxxx",
         "dddddddddxx",
         ".LLLg.LLgm.",
         "LGGGm.GGggd",
         "GGGgd.ggggd",
         ".mddx.dmdd.",
         "...gg.gg...",
         "...mm.mm...",
         "...gg.gg..."]


def legs(f, wide=4.4, step=0., top=17., boot='boot', bind=True):
    for sx, g, dd in ((-1, 'R', 0), (1, 'L', 1.8)):
        x = sx * wide; fwd = -step if sx < 0 else step
        f.limb((sx * 3.0, top, 1 + dd), (x, 9.6, .2 + dd + fwd), 3.3, 2.9, c('hide'), 'leg' + g).limb((x, 9.2, .2 + dd + fwd), (x * 1.04, 3, .6 + dd + fwd), 2.8, 2.4, c(boot), 'shin' + g).limb((x * 1.04, 1.8, .8 + dd + fwd), (x * 1.2, 1.4, -2.6 + dd + fwd), 2.3, 1.9, c(boot), 'foot' + g)
        if bind: f.box((x * 1.02, 6.2, .4 + dd + fwd), (2.9, .6, 2.9), c('rope'), 'bind' + g, lift=.8)


def torso(f, col='skin', wide=8.0, z=16., top=25.4):
    f.limb((0, z, 1.4), (0, top, 1.8), 5.8, wide, c(col), 'body', deep=.66)


def head(f, x=-.3, z=35.8, d=-2.6, skin='skin', face=FACE, neck=True, **k):
    if neck: f.limb((-6.4, z - 7.6, 1.6), (x - 1.4, z - 2.6, .4), 2.6, 3.0, c(skin), 'neck', lift=.6).limb((6.4, z - 7.6, 2), (x + 1.4, z - 2.6, .8), 2.6, 3.0, c(skin), 'neck', lift=.6)
    f.ball((x, z, d), (5.4, 5.8, 4.6), c(skin), 'head')
    for sx in (-1, 1): f.limb((x + sx * 5.0, z + .6, d + 1.6), (x + sx * 7.2, z + .2, d + 2.6), 1.3, .6, c(skin), 'ear' + str(sx))
    f.stamp((x, z - .4, d), face, key(skin, **k))


def topknot(f, x=-.3, z=36.0, col='hair', long=0):
    f.ball((x, z + 4.6, -.4), (3.6, 2.2, 3.6), c(col), 'hair').limb((x + .4, z + 6, 0), (x + 1.4, z + 8, 1), 1.4, 1.7, c(col), 'knot').ball((x + .5, z + 6.2, -.4), (1.6, .9, 1.4), c('rope'), 'tie')
    f.limb((x + 1.6, z + 8, 1), (x + 5.4, z + 5 - long, 2.6), 1.8, .8, c(col), 'knot')


def oath(f, z=17.4, d=-3.6, w=5.6):
    f.box((0, z, 1.0), (w, 1.1, 4.0), c('rope'), 'rope').limb((-1.0, z, d), (-1.5, z - 7.6, d - .4), .95, .9, c('rope'), 'tail', lift=.9)
    f.ball((-1.1, z - .2, d - .6), (1.8, 1.6, 1.0), c('rope'), 'knot', lift=1.1).ball((-1.5, z - 7.6, d - .6), (1.5, 1.3, 1.0), c('rope'), 'knot2', lift=1.1)


def arm(f, sx, g, pts, r=(3.7, 3.3, 3.0, 2.6), skin='skin', wrap=None, fist=3.1, up=1.1):
    """shoulder, elbow, wrist, hand"""
    a, e, w, h = pts
    f.limb(a, e, r[0], r[1], c(skin), 'arm' + g).limb((e[0], e[1] - .3, e[2]), w, r[2], r[3], c(wrap or skin), ('wrap' if wrap else 'arm') + g).ball(h, (fist, fist * .92, fist * .85), c(skin), 'fist' + g, lift=up)


def fur(f, x0, x1, z, d=0., n=7, drop=3.4, col='pelt', edge='pelt_l'):
    """a pelt over both shoulders with a ragged hem: dark, its lit tufts only along the hem"""
    f.limb((x0 + 2.4, z + 1.2, 1.8 + d), (x1 - 2.4, z + 1.2, 2.2 + d), 3.7, 3.7, c(col), 'pelt').ball((x0, z - .4, 1.4 + d), (4.5, 4.4, 4.4), c(col), 'pelt').ball((x1, z - .4, 2.2 + d), (4.5, 4.4, 4.4), c(col), 'pelt')
    for sx, x in ((-1, x0), (1, x1)):
        for i, q in enumerate((-3.4, -1.1, 1.2, 3.2)): f.limb((x + q, z - 1.8, -1.8 + d + (sx > 0)), (x + q * 1.12, z - 4.4 - (i % 2) * 1.5, -2.2 + d + (sx > 0)), 1.5, .5, c(edge if i % 2 else col), f'tuft{sx}{i}', lift=1.0 if i % 2 else 1.2)


def on_post():
    """On post: both hands on a grounded maul, a plain leather jerkin, a wolf pelt on his shoulders, grey hair tied up. He has stood here longer than the wall."""
    f = Fig(near=-7); legs(f, 7.0, top=16); torso(f, 'jerkin')
    f.skirt(9.6, 17, 7.4, 6.2, .66, c('hide'), 'kilt', d=1.2); oath(f, 16.6, w=6.6)
    for sx, g, dd in ((-1, 'R', 0), (1, 'L', 1)):
        f.limb((sx * 10.4, 23.4, .8 + dd), (sx * 11.4, 18.6, -1.4 + dd), 3.6, 3.3, c('skin'), 'arm' + g).limb((sx * 11.4, 18.0, -1.6 + dd), (sx * 5.0, 16.4, -6.4), 3.0, 2.4, c('strap'), 'fore' + g, lift=1.35)
    f.limb((1.2, 25, -4.2), (1.2, 17, -4.6), .55, .55, c('strap'), 'seam')
    fur(f, -10.0, 10.0, 25.6)
    f.limb((0, 17.4, -7), (0, 6, -7), 1.4, 1.3, c('timber'), 'haft', lift=1.1).box((0, 3.8, -7), (6.0, 3.6, 3.0), c('blackiron'), 'maul', lift=1.1).box((0, 3.8, -7), (1.6, 3.9, 3.3), c('rope'), 'lash', lift=.9)
    f.ball((-2.5, 16.8, -7.8), (2.6, 2.4, 2.2), c('skin'), 'fistR', lift=1.15).ball((2.7, 16.8, -7.4), (2.6, 2.4, 2.2), c('skin'), 'fistL', lift=1.1)
    f.limb((-.1, 14.6, -8.6), (-.1, 19.0, -8.6), 1.0, 1.0, c('timber'), 'pommel', lift=1.2)
    f.ball((2.4, 34.6, 2.4), (5.6, 6.0, 2.6), c('grey'), 'mane', lift=.8); head(f, face=ELDER, H=V(*c('grey')))
    f.ball((.4, 40.4, -.6), (3.8, 1.9, 3.4), c('grey'), 'hair').ball((1.6, 41.8, 0), (1.9, 1.1, 1.6), c('rope'), 'tie').limb((2.2, 43.4, .4), (5.4, 43.2, 1.4), 2.0, 1.9, c('grey'), 'knot').limb((5.4, 43.0, 1.6), (8.6, 36.6, 2.6), 1.9, .9, c('grey'), 'knot', lift=.9)
    return f


def shield():
    """The line: an iron cap, a tall patched shield on one arm and a short heavy blade held low. The one you meet in a corridor."""
    f = Fig(near=-7); legs(f, 5.6, .8, top=16); torso(f, 'coat')
    f.skirt(8.2, 17, 7.6, 6.2, .66, c('coat'), 'kilt', d=1.2); oath(f, 16.6, w=6.6)
    f.limb((-8, 26.0, 2), (8, 26.0, 2.4), 3.3, 3.3, c('coat'), 'yoke').ball((-10.0, 25.6, 1.6), (4.3, 3.9, 4.0), c('blackiron'), 'capR', lift=1.1).ball((10.0, 25.6, 2.4), (4.3, 3.9, 4.0), c('blackiron'), 'capL', lift=1.1)
    for z in (23.0, 20.4): f.box((-1.0, z, -4.6), (6.4, .5, .6), c('strap'), 'lame' + str(z))
    arm(f, -1, 'R', ((-10.6, 23, 1), (-12.8, 17.6, .6), (-12.2, 14.2, -3.0), (-12.0, 12.8, -4.0))); f.box((-12.5, 16.0, -1.4), (3.2, 1.2, 3.2), c('strap'), 'wrap', lift=1.2)
    f.box((-13.0, 10.0, -5), (3.2, .8, 1.4), c('blackiron'), 'guard', tilt=24).box((-15.4, 5.0, -5.2), (1.6, 5.2, .9), c('steel'), 'blade', tilt=24, lift=.95)
    f.box((8.6, 13.4, -4.6), (6.2, 10.4, 1.2), c('hide'), 'shield', r=1.4).box((8.6, 23.2, -4.8), (6.4, 1.0, 1.4), c('iron'), 'rimT', lift=1.2).box((8.6, 3.6, -4.8), (6.4, 1.0, 1.4), c('iron'), 'rimB').box((2.8, 13.4, -4.8), (.9, 10.2, 1.4), c('iron'), 'rimL', lift=1.15).box((14.4, 13.4, -4.8), (.9, 10.2, 1.4), c('iron'), 'rimR')
    for x in (6.4, 10.4): f.box((x, 13.4, -6.0), (.55, 8.6, .5), c('strap'), 'plank' + str(x), lift=1.1)
    f.box((8.4, 8.4, -6.4), (5.6, .8, .5), c('rope'), 'lash1', tilt=20, lift=.85).box((8.4, 6.4, -6.4), (5.6, .8, .5), c('rope'), 'lash2', tilt=20, lift=.75).ball((8.4, 15.4, -6.2), (2.6, 2.6, 1.6), c('iron'), 'boss', lift=1.1)
    i = V(*c('iron')); cap = {'I': i * 1.25, 'i': i, 'j': i * .8, 'k': i * .55, 'l': i * 1.5}
    face = ["...lllllI...", "..lIIIIIij..", ".lIIIIIIijk.", ".IIIIIIiijk.", "llllllllIIIj", "kkkkkkkkkkkk"] + CHIPPED[6:]
    head(f, z=35.6, face=face, **cap)
    return f


def veteran():
    """Off the wall: bare chest, long black hair, a coil of the line's rope across him and a pelt on one shoulder, an axe carried on the other. Weight on one leg."""
    f = Fig(near=-5); legs(f, 5.6, 1.2, top=16); torso(f, wide=8.4)
    f.skirt(8.2, 17, 7.4, 6.2, .66, c('hide'), 'kilt', d=1.2); oath(f, 16.6, w=6.6)
    f.limb((-8.0, 26.2, 2), (8.0, 26.2, 2.4), 3.7, 3.7, c('skin'), 'yoke')
    arm(f, -1, 'R', ((-10.0, 25, 1.4), (-12.8, 18.6, .6), (-11.6, 13.4, -2.4), (-11.4, 11.6, -3)), wrap='strap')
    f.limb((10.0, 25, 2.4), (13.2, 19.0, .2), 3.7, 3.2, c('skin'), 'armL').limb((13.2, 18.6, 0), (10.6, 23.4, -4.4), 3.0, 2.7, c('strap'), 'wrapL', lift=1.3)
    f.limb((8.4, 18.6, -5.4), (14.4, 40, 2), 1.4, 1.5, c('timber'), 'haft', lift=1.15)
    f.box((14.2, 36.4, .6), (2.4, 2.4, 2.0), c('blackiron'), 'socket', tilt=14).box((18.0, 36.0, 1.0), (2.6, 3.0, 1.0), c('steel'), 'axe', tilt=14, lift=.85).box((20.6, 35.6, 1.0), (1.2, 5.4, .8), c('steel'), 'axe', tilt=14)
    f.ball((10.2, 24.0, -5.8), (3.1, 2.8, 2.4), c('skin'), 'fistL', lift=1.1)
    f.stamp((1.6, 24.0, -4.0), CHEST, key(), on=('body', 'yoke'))
    f.limb((-7.0, 24.6, -4.0), (6.4, 17.6, -4.6), .85, .85, c('rope'), 'coil', lift=.9)
    f.ball((-10.2, 26.4, 1.0), (4.8, 4.2, 4.4), c('pelt'), 'pelt')
    for i, q in enumerate((-3.6, -1.2, 1.2, 3.4)): f.limb((-10.2 + q, 24.6, -2.4), (-10.2 + q * 1.12, 21.8 - (i % 2) * 1.6, -2.8), 1.5, .5, c('pelt_l' if i % 2 else 'pelt'), f'tuft{i}', lift=1.0 if i % 2 else 1.2)
    f.ball((1.0, 33, 2.6), (6.8, 8.6, 3.0), c('hair'), 'mane')
    head(f); topknot(f, long=1)
    return f


def shaman():
    """The shaman as their kin: the same staff, antlers and white pelt he was picked for, on a straight back, with a dark hide where the tan one was"""
    import monsters
    f = Fig(near=-5); monsters._staff(f)
    for sx, g, dd in ((-1, 'R', 0), (1, 'L', 1.6)): f.limb((sx * 3.8, 6, dd), (sx * 4.4, 2.4, .6 + dd), 2.6, 2.4, c('boot'), 'shin' + g).limb((sx * 4.4, 1.6, .6 + dd), (sx * 5.0, 1.3, -2.6 + dd), 2.2, 1.9, c('boot'), 'foot' + g)
    f.skirt(3.6, 17, 8.4, 6.0, .7, c('hide'), 'robe', d=1.2); torso(f, wide=7.4)
    f.box((0, 16.4, 1.2), (6.6, 1.1, 4.8), c('rope'), 'belt')
    for x, l in ((-3.6, 8.0), (0, 6.2), (3.6, 8.0)): f.limb((x, 15.6, -4.6), (x * 1.1, l, -5.6), .75, .75, c('rope'), 'cord' + str(x)).ball((x * 1.1, l, -5.6), (1.3, 1.3, 1.0), c('bone'), 'charm' + str(x))
    f.limb((-9.0, 24.6, 1), (-11.6, 19.0, -1), 3.4, 2.9, c('skin'), 'armR').limb((-11.6, 18.8, -1), (-11.4, 20.6, -4), 2.6, 2.4, c('skin'), 'armR').ball((-11.4, 21.0, -5.2), (2.8, 2.6, 2.3), c('skin'), 'fistR', lift=1.1)
    arm(f, 1, 'L', ((9.4, 24.4, 1.8), (12.0, 18.2, 1.0), (11.2, 13.0, -1.4), (11.0, 11.2, -2)), r=(3.4, 3.0, 2.8, 2.4), wrap='strap', fist=2.8)
    f.stamp((1.6, 24.0, -4.0), CHEST, key(), on=('body', 'yoke')); fur(f, -8.8, 8.8, 25.4)
    head(f, z=35.4, face=["." * 12] * 3 + FACE[3:])
    f.ball((-.3, 41.0, -1.6), (6.4, 3.6, 5.0), c('fur'), 'hood').limb((-6.0, 39.8, -1.4), (-7.0, 33.6, -.4), 1.6, 1.0, c('fur'), 'hood').limb((5.6, 39.8, -1.4), (6.8, 33.6, -.4), 1.6, 1.0, c('fur'), 'hood')
    for sx in (-1, 1): f.limb((sx * 3.2, 43.6, -1.4), (sx * 7.4, 46.4, -1), 1.15, 1.05, c('bone'), 'horn').limb((sx * 7.4, 46.4, -1), (sx * 8.0, 51.4, -1), 1.05, .6, c('bone'), 'horn').limb((sx * 6.0, 45.6, -1), (sx * 5.0, 50.0, -1), .95, .5, c('bone'), 'horn')
    return f


HELM = ["....lllI....",
        "..llIIIIij..",
        ".lIIIIIIijk.",
        ".IIIIIIIijk.",
        "lIIIIIIIiijk",
        "llllllllIIIj",
        "kkkkkkkkkkkk",
        ".eeAeeeAeee."] + FACE[7:]


def brute():
    """The brute as their kin: the helm, the tree trunk and the iron he was picked for. He straightens up, so he is a head taller than a soldier, and his mantle is dark"""
    f = Fig(near=-5)
    f.limb((9.0, 24, 7), (15.6, 49, 8), 2.3, 4.3, c('timber'), 'log', lift=1.25).rod((13.0, 39.6, 7.6), (13.5, 41.4, 7.7), 4.0, c('blackiron'), 'hoop1', lift=1.1).rod((15.0, 47.0, 8), (15.4, 48.8, 8), 4.7, c('blackiron'), 'hoop2', lift=1.1)
    for sx, g, dd in ((-1, 'R', 0), (1, 'L', 2)):
        f.limb((sx * 5.0, 17, 1 + dd), (sx * 6.8, 9, dd), 4.8, 4.1, c('hide'), 'leg' + g).limb((sx * 6.8, 8.4, dd), (sx * 7.0, 3.4, .4 + dd), 3.9, 3.4, c('boot'), 'shin' + g).limb((sx * 7.0, 2.2, .4 + dd), (sx * 7.8, 1.8, -3 + dd), 2.8, 2.3, c('boot'), 'foot' + g).box((sx * 6.9, 6.4, .2 + dd), (4.0, .7, 4.0), c('rope'), 'bind' + g, lift=.8)
    f.skirt(9.6, 19, 9.4, 8.2, .62, c('hide'), 'kilt', d=1.4); f.limb((0, 18, 1.6), (0, 30, 2.4), 7.8, 10.8, c('brute'), 'body', deep=.6)
    f.box((0, 18.6, 1.2), (8.8, 1.4, 5.6), c('rope'), 'belt').ball((-1.4, 18.4, -5.0), (2.2, 1.9, 1.0), c('rope'), 'knot', lift=1.1).limb((-1.6, 17.6, -5), (-2.2, 9.4, -5.6), 1.1, 1.0, c('rope'), 'tail', lift=.9)
    f.stamp((1.8, 28.0, -5), ["xxxxxxxxxxx", "dddddddddxx", "LLLLg.gLLgm", "LGGGgmgGGgd", "GGGGgdgGggd", ".mmddxdmmd.", "...ggdgg...", "...mmdmm...", "...ggdgg..."], key('brute'), on=('body',))
    f.limb((-9, 31.6, 2), (9, 31.6, 2.4), 4.2, 4.2, c('pelt'), 'mantle')
    for sx, g, dd in ((-1, 'R', 0), (1, 'L', 1.4)):
        f.ball((sx * 12.6, 31.0, 1.6 + dd), (5.8, 5.2, 5.4), c('blackiron'), 'cap' + g, lift=1.1)
        f.limb((sx * 14.0, 28, 1 + dd), (sx * 15.8, 20.6, dd), 4.4, 4.0, c('brute'), 'arm' + g).limb((sx * 15.8, 20, dd), (sx * 14.6, 13.4, -3 + dd), 4.2, 3.6, c('brute'), 'fore' + g).ball((sx * 14.2, 11.0, -4 + dd), (4.2, 3.9, 3.8), c('brute'), 'fist' + g, lift=1.12)
        f.box((sx * 15.2, 16.6, -1.6 + dd), (4.4, 1.5, 4.3), c('blackiron'), 'cuff' + g)
    i = V(*c('blackiron')) * 1.15
    head(f, z=39.4, d=-3.4, skin='brute', face=HELM, I=i * 1.25, i=i, j=i * .8, k=i * .45, l=i * 1.5)
    return f


# picture name -> the figure. Which of them the game shows is one line each in config/tilesets/under_warden.yaml
SOLDIERS = {'orc_shield': shield, 'orc_post': on_post, 'orc_axe': veteran}
KIN = {'orc_brute_upright': brute}
ALL = {**SOLDIERS, **KIN}
# Not used: Rafe keeps the bent shaman of monsters.py (2026-12-31)
TRIED = {'orc_shaman_upright': shaman}

"""The twelve monsters of floors 1 to 6, in the order a player meets them. Numbers only; figure.py draws them.

Each has one shape of its own, so that it can be told apart as a black cutout at phone size:
  orc          a wide block with a round helm, a club stood on the floor     skeleton     thin, floor shows through, a round shield
  orc brute    a wall with fists at the knees, a tree trunk on his back       cave spider  low and wide, eight knees
  orc shaman   a cone of hide with antlers and a staff                       web spider   a pale ball held high on thin legs
  skirmisher   narrow, legs apart, spears behind him, a knife in each hand   fire beetle  a split dome with two horns, a lit seam
  troll        tall and bent, arms to the floor                              slime        a low dome. Large: a hill, with a sword in it
  necromancer  a tall narrow spike of a hood, wide sleeves
No faces: a helm's shadow, a hood, or none to begin with (art bible 1.1).
"""
from figure import *
from cast import seen, orc                                                 # the orc soldier was the first, and lives with Sasha

C = seen(1.5, orc=(94, 109, 74), orc_d=(78, 90, 62), iron=(112, 116, 120), rust=(118, 84, 66), hide=(84, 68, 54), hide_l=(122, 98, 72), fur=(168, 162, 150), fur_d=(110, 98, 86), blackiron=(88, 86, 92), brute=(122, 124, 78), hemp=(152, 128, 86), tusk=(214, 198, 158),
         timber=(116, 84, 54), strap=(48, 38, 32), dark=(22, 18, 18), bone=(196, 184, 150), bone_d=(140, 130, 106), steel=(156, 160, 162), robe=(94, 84, 108), robe_d=(56, 48, 64),
         pale=(178, 170, 156), troll=(98, 108, 106), troll_l=(126, 134, 124), moss=(82, 98, 58), slime=(104, 124, 66), slime_l=(162, 176, 104), slime_d=(56, 66, 42), wet=(206, 214, 160), beetle=(84, 78, 98), sunk=(134, 140, 112), shell=(112, 100, 106), chitin=(134, 118, 108), wing=(88, 76, 84),
         ember=(255, 150, 50), silk=(170, 162, 148), mark=(226, 190, 74), rag=(148, 134, 104))
c = C.__getitem__


def orc_brute():
    f = Fig(near=-5)
    f.limb((8.4, 20, 7), (13.4, 41, 8), 2.2, 4.2, c('timber'), 'log', lift=1.1).rod((11.6, 33.4, 7.6), (12.0, 35.2, 7.7), 4.0, c('blackiron'), 'hoop1').rod((13.0, 39.4, 8), (13.4, 41.2, 8), 4.6, c('blackiron'), 'hoop2')
    for sx, g, dd in ((-1, 'R', 0), (1, 'L', 2)):
        f.limb((sx * 5.0, 13, 1 + dd), (sx * 6.0, 6, dd), 4.4, 3.8, c('hide'), 'leg' + g).limb((sx * 6.2, 3.4, dd), (sx * 6.8, 2.0, -3 + dd), 3.0, 2.5, c('brute'), 'foot' + g)
    f.skirt(8, 15, 8.8, 8.0, .62, c('hide'), 'kilt', d=1.4)
    f.limb((0, 15, 1.6), (0, 26, 2.4), 8.0, 10.6, c('hide_l'), 'body', deep=.6, lift=.86).box((0, 15.4, 1.2), (8.4, 1.4, 5.6), c('strap'), 'belt').box((0, 15.4, -4.8), (2.4, 2.0, .8), c('blackiron'), 'buckle')
    f.limb((-6.4, 24.6, -4.4), (6.4, 16.8, -4.4), 1.1, 1.1, c('strap'), 'strap').limb((6.4, 24.6, -4.2), (-6.4, 16.8, -4.2), 1.1, 1.1, c('strap'), 'strap')
    for sx, g, dd in ((-1, 'R', 0), (1, 'L', 1.4)):
        f.ball((sx * 11.0, 28.6, 1.6 + dd), (5.8, 5.6, 5.4), c('blackiron'), 'cap' + g)
        f.limb((sx * 12.4, 25, 1 + dd), (sx * 14.2, 18, dd), 4.3, 3.9, c('brute'), 'arm' + g).limb((sx * 14.2, 17.4, dd), (sx * 13.0, 10.6, -3 + dd), 4.1, 3.6, c('brute'), 'fore' + g).ball((sx * 12.6, 7.8, -4 + dd), (4.1, 3.8, 3.8), c('brute'), 'fist' + g, lift=1.12)
        f.box((sx * 13.7, 14, -1.6 + dd), (4.3, 1.3, 4.2), c('blackiron'), 'cuff' + g)
    f.ball((0, 28.4, -4.6), (4.3, 4.0, 3.8), c('brute'), 'head', lift=1.1).rod((0, 29.4, -4.6), (0, 30.8, -4.6), 4.9, c('blackiron'), 'brim', lift=1.15).ball((0, 30.8, -4.6), (4.6, 3.6, 4.4), c('blackiron'), 'helm', lift=1.2)
    f.limb((-2.6, 28.6, -8.0), (2.6, 28.6, -8.0), 1.0, 1.0, c('dark'), 'shadow').limb((-2.9, 25.6, -8.2), (-3.3, 28.2, -8.4), 1.0, .5, c('tusk'), 'tusk').limb((2.9, 25.6, -8.2), (3.3, 28.2, -8.4), 1.0, .5, c('tusk'), 'tusk')
    return f


def orc_shaman():
    f = Fig(near=-6)
    f.skirt(0.6, 19, 9.4, 5.4, .74, c('fur_d'), 'robe', d=1).skirt(12, 25, 8.4, 5.2, .74, c('fur'), 'cape', d=1)
    for x in (-4.6, 0, 4.6): f.limb((x, 11.6, -6.0), (x * 1.1, 6.6, -6.8), .8, .6, c('bone'), 'charm' + str(x))
    f.limb((-5.6, 22, 0), (-9.6, 17.4, -4), 2.8, 2.4, c('fur'), 'sleeve').limb((-9.6, 17.4, -4), (-11.0, 17.8, -5), 1.7, 1.7, c('orc'), 'handR')
    f.limb((-11.4, 1, -5.4), (-11.4, 33, -5.4), .95, .95, c('timber'), 'staff', lift=1.1).ball((-11.4, 35, -5.4), (2.9, 3.0, 2.4), c('bone'), 'skull').dot((-12.6, 34.6, -5.4), c('dark')).dot((-10.4, 34.6, -5.4), c('dark'))
    f.limb((-13.0, 31, -5.8), (-14.0, 26, -5.8), .7, .7, c('hemp'), 'cord1').limb((-9.8, 31, -5.8), (-9.2, 27, -5.8), .7, .7, c('hemp'), 'cord2')
    f.ball((0, 27.2, -.6), (5.0, 5.2, 4.8), c('fur'), 'hood').ball((-.2, 26.4, -3.8), (3.2, 3.5, 2.2), c('dark'), 'void').limb((-1.8, 23.6, -5.6), (-2.1, 25.6, -5.8), .8, .45, c('tusk'), 'tusk').limb((1.6, 23.6, -5.6), (1.9, 25.6, -5.8), .8, .45, c('tusk'), 'tusk')
    for sx in (-1, 1): f.limb((sx * 2.6, 31, -.4), (sx * 6.0, 35, 0), 1.05, .95, c('bone'), 'horn').limb((sx * 6.0, 35, 0), (sx * 6.6, 39.6, 0), .95, .55, c('bone'), 'horn').limb((sx * 5.4, 34.4, 0), (sx * 9.4, 36.4, 0), .8, .5, c('bone'), 'horn')
    return f


def orc_skirmisher():
    f = Fig(near=-3)
    for x0, x1 in ((3, 9.4), (5.4, 13)): f.limb((x0 - 6, 12, 5), (x1, 36, 5), .75, .75, c('timber'), 'shaft' + str(x0)).limb((x1 - .1, 35, 5), (x1 + 1.3, 40, 5), 1.5, .3, c('steel'), 'tip' + str(x0))
    f.limb((-2.4, 13, 1), (-6.8, 8.6, -.6), 2.8, 2.4, c('hide'), 'legR').limb((-6.8, 8.4, -.6), (-7.2, 2.4, .8), 2.2, 1.7, c('orc_d'), 'shinR').limb((-7.2, 1.6, .8), (-8.6, 1.2, -2), 1.8, 1.4, c('hide'), 'footR')
    f.limb((2.4, 13, 1.4), (7.2, 9.2, 1.6), 2.8, 2.4, c('hide'), 'legL').limb((7.2, 9.0, 1.6), (8.6, 2.6, 3.6), 2.2, 1.7, c('orc_d'), 'shinL').limb((8.6, 1.6, 3.6), (9.8, 1.2, 1.4), 1.8, 1.4, c('hide'), 'footL')
    f.limb((0, 13, 1), (-.6, 20.6, 0), 3.9, 5.2, c('hide_l'), 'body', deep=.7).box((0, 13.2, 1), (4.4, 1.0, 3.6), c('strap'), 'belt').limb((4.4, 21, -3), (-3.6, 14.4, -3.6), .9, .9, c('strap'), 'strap')
    f.limb((-5.6, 20.6, 0), (-10.2, 17.2, -.8), 2.4, 2.1, c('orc'), 'armR').limb((-10.2, 17.2, -.8), (-11.6, 12.6, -3), 2.0, 1.7, c('orc'), 'foreR').limb((-11.8, 11.0, -3.6), (-14.0, 4.6, -4.4), 1.25, .5, c('steel'), 'knifeR', lift=1.1)
    f.limb((5.0, 20.4, .6), (9.6, 17.8, .6), 2.4, 2.1, c('orc'), 'armL').limb((9.6, 17.8, .6), (11.6, 13.4, -2), 2.0, 1.7, c('orc'), 'foreL').limb((12.0, 12.0, -2.6), (14.0, 5.8, -3.4), 1.25, .5, c('steel'), 'knifeL', lift=1.1)
    f.ball((-1.2, 25.6, -1.6), (3.6, 3.7, 3.4), c('orc'), 'head').ball((-1.0, 27.2, -.4), (4.0, 3.0, 3.8), c('rag'), 'wrap').limb((2.2, 26.6, 1.4), (6.6, 23.6, 3), 1.3, .5, c('rag'), 'wrap')
    f.limb((-3.2, 26.0, -4.6), (.8, 26.0, -4.6), .95, .95, c('dark'), 'shadow').limb((-3.4, 23.4, -4.8), (-3.6, 25.0, -4.9), .7, .4, c('tusk'), 'tusk').limb((1.0, 23.4, -4.8), (1.2, 25.0, -4.9), .7, .4, c('tusk'), 'tusk')
    return f


def skeleton():
    f = Fig(near=-3); b, d = c('bone'), c('bone_d')
    for sx, g, dd in ((-1, 'R', 0), (1, 'L', 1.6)):
        f.limb((sx * 2.2, 13.4, 1 + dd), (sx * 3.2, 7.8, dd), 1.25, 1.1, b, 'leg' + g).ball((sx * 3.2, 7.4, dd), (1.6, 1.5, 1.5), b, 'leg' + g).limb((sx * 3.2, 7, dd), (sx * 3.4, 1.8, .6 + dd), 1.1, 1.0, b, 'leg' + g).limb((sx * 3.4, 1.2, .6 + dd), (sx * 4.0, 1.0, -2 + dd), 1.2, .9, b, 'leg' + g)
    f.box((0, 14, 1), (3.4, 1.4, 1.8), b, 'hip', r=1.1).limb((0, 15, 1.4), (0, 22, 1.4), .9, .9, d, 'spine')
    for z, w in ((17.6, 3.0), (19.8, 3.9), (22.0, 4.4)): f.box((0, z, .4), (w, .62, 2.4), b, 'rib' + str(z), r=.5)
    f.limb((-4.8, 23, 1), (4.8, 23, 1), 1.1, 1.1, b, 'clav')
    f.limb((-5.0, 22.6, .8), (-7.0, 17.8, .4), 1.1, 1.0, b, 'armR').limb((-7.0, 17.6, .4), (-7.4, 13.4, -2.4), 1.0, .9, b, 'armR').ball((-7.5, 12.6, -2.8), (1.4, 1.3, 1.3), b, 'handR')
    f.limb((-7.5, 11.0, -3.2), (-9.6, 2.2, -4), 1.35, .8, c('rust'), 'sword', lift=1.1).box((-7.6, 11.4, -3.4), (2.3, .6, .8), c('iron'), 'guard', r=.3)
    f.limb((5.0, 22.4, 1.4), (7.4, 18, .4), 1.1, 1.0, b, 'armL')
    f.rod((7.6, 15.6, -3.2), (7.6, 15.6, -1.6), 6.6, c('timber'), 'shield', flat=True).rod((7.6, 15.6, -3.5), (7.6, 15.6, -2.9), 5.0, c('hide_l'), 'board', flat=True).ball((7.6, 15.6, -3.8), (1.9, 1.9, 1.2), c('iron'), 'boss', lift=1.15)
    f.limb((0, 23.4, .8), (0, 25, .4), 1.0, 1.0, d, 'neck').ball((0, 28.6, 0), (3.9, 3.7, 3.7), b, 'skull', lift=1.05).box((0, 25.6, -2), (2.2, 1.2, 1.6), b, 'jaw', r=.6, lift=.92)
    for x in (-2.0, 1.1): f.dot((x, 28.6, 0), c('dark')).dot((x + .9, 28.6, 0), c('dark')).dot((x, 27.6, 0), c('dark')).dot((x + .9, 27.6, 0), c('dark'))
    f.dot((-.2, 26.4, 0), c('dark'))
    return f


def _legs(f, xs, knees, feet, r, col, z0=6.):
    """Eight legs, far pair first: each a thigh up to a knee and a shin down to the floor."""
    for k, (d, kx, kz, fx) in enumerate(zip((6.5, 2.4, -1.8, -6.0), xs, knees, feet)):
        for sx in (-1, 1): f.limb((sx * 2.2, z0, d * .35), (sx * kx, kz, d * .7), r, r * .9, col, f'leg{k}{sx}', lift=1 - .1 * (k < 2)).limb((sx * kx, kz, d * .7), (sx * fx, .4, d), r * .85, r * .5, col, f'leg{k}{sx}', lift=1 - .1 * (k < 2))


def cave_spider():
    f = Fig(near=-6); _legs(f, (7.0, 9.8, 10.2, 6.6), (14.6, 13.8, 11.2, 8.4), (10.0, 14.6, 14.6, 8.4), .95, c('chitin'), z0=7)
    f.ball((0, 10.0, 4.6), (5.8, 5.0, 5.2), c('shell'), 'belly').ball((0, 6.6, -2.4), (3.5, 2.9, 3.0), c('shell'), 'head', lift=1.2)
    f.limb((-3.6, 12.4, .4), (3.6, 12.4, .4), 1.3, 1.3, c('mark'), 'mark')                     # one bar across: two spots read as eyes, and a stripe down reads as the beetle
    for sx in (-1, 1): f.limb((sx * 1.3, 5.0, -5), (sx * 1.6, 2.4, -5.6), .85, .5, c('bone_d'), 'fang')
    return f


def web_spider():
    f = Fig(near=-6); _legs(f, (8.6, 11.8, 11.6, 7.6), (19.0, 17.6, 14.6, 11.6), (10.4, 15.2, 14.6, 8.4), .8, c('chitin'), z0=10)
    f.ball((0, 19.0, 4.4), (7.0, 6.8, 6.4), c('silk'), 'belly').ball((0, 10.6, -1.6), (3.0, 2.7, 3.0), c('shell'), 'head', lift=1.2)
    for z, w in ((22.4, 3.6), (19.4, 5.0), (16.4, 4.2)): f.limb((-w, z, -2.2 + abs(z - 19) * .5), (w, z, -2.2 + abs(z - 19) * .5), .7, .7, c('chitin'), 'band' + str(z))
    for sx in (-1, 1): f.limb((sx * 1.2, 9.0, -4.2), (sx * 1.5, 6.4, -4.8), .8, .45, c('bone_d'), 'fang')
    return f


def fire_beetle():
    """The fire is under the shell: one thin seam of it, and never a flame, or he reads as a campfire."""
    f = Fig(near=-8)
    for k, d in enumerate((5.4, .8, -3.8)):
        for sx in (-1, 1): f.limb((sx * 6, 5.6, d), (sx * 12.0, 7.4, d - .4), 1.15, 1.0, c('wing'), f'leg{k}{sx}').limb((sx * 12.0, 7.4, d - .4), (sx * 13.8, .6, d - 1), 1.0, .6, c('wing'), f'leg{k}{sx}')
    f.ball((0, 7.6, 2.0), (9.2, 7.6, 7.6), c('ember'), 'glow', lift=1.1)
    for sx in (-1, 1): f.ball((sx * 3.9, 8.4, 2.2), (6.1, 8.0, 8.2), c('beetle'), 'wing' + str(sx), lift=1.05)
    f.ball((0, 6.0, -5.0), (5.2, 3.8, 3.2), c('beetle'), 'head', lift=.9)
    for sx in (-1, 1): f.limb((sx * 2.6, 6.4, -7.6), (sx * 6.2, 9.0, -9.6), 1.3, 1.1, c('bone_d'), 'jaw' + str(sx)).limb((sx * 6.2, 9.0, -9.6), (sx * 3.4, 12.6, -11), 1.1, .45, c('bone_d'), 'jaw' + str(sx), lift=1.1).dot((sx * 2.6 - .4, 6.4, -5.0), c('ember'))
    return f


def slime():
    f = Fig(near=-8, lip=1.2)
    f.blob([((-.6, 6.4, 0), (8.6, 7.4, 7.0)), ((5.4, 4.6, -1), (4.8, 4.4, 4.6)), ((-8.4, 1.6, -2), (3.6, 1.7, 3.2)), ((9.6, 1.3, 1), (3.0, 1.4, 2.8)), ((1.6, 1.4, -5), (4.6, 1.5, 3.0))], 1.6, c('slime'), 'body')
    f.limb((0.4, 4.0, -8.4), (3.4, 8.6, -7.6), .85, .85, c('sunk'), 'bone')                       # one bone on end: two of anything reads as a face
    for q in ((-.2, 3.6), (1.2, 3.4), (2.8, 9.2), (4.0, 8.8)): f.ball((q[0], q[1], -8.4 + (q[1] > 5) * .8), (.95, .95, .7), c('sunk'), 'bone')
    for p in ((-5, 9.2), (-4, 9.2), (-4, 10.2), (-3, 10.2), (-6, 8.2), (-6, 7.2)): f.dot((p[0], p[1] + 2.4, 0), c('wet'))
    return f


def large_slime():
    f = Fig(near=-10, lip=1.2)
    f.blob([((-2.6, 11.0, 0), (12.6, 12.4, 9.4)), ((8.0, 8.4, 0), (8.4, 8.8, 7.6)), ((-13.6, 2.6, -2), (4.4, 2.8, 4.0)), ((14.6, 2.0, 0), (3.4, 2.1, 3.6)), ((0, 2.2, -7), (9.0, 2.4, 3.6)), ((1.0, 20.4, 1), (5.4, 3.2, 4.4))], 2.2, c('slime'), 'body')
    f.limb((-7.6, 4.8, -10.4), (1.4, 16.0, -9.6), 1.05, 1.05, c('sunk'), 'sword').limb((-7.6, 8.6, -10.6), (-3.8, 5.4, -10.6), .95, .95, c('sunk'), 'sword').limb((6.4, 5.6, -9.6), (10.4, 9.0, -8.6), .95, .95, c('sunk'), 'bone').ball((10.8, 9.4, -8.6), (1.2, 1.2, .8), c('sunk'), 'bone')     # a sword and a bone
    for p in ((-10, 14.4), (-10, 15.4), (-9, 16.4), (-9, 17.4), (-8, 17.4), (-8, 18.4), (-7, 18.4), (9, 12.4), (10, 12.4), (10, 11.4)): f.dot((p[0], p[1], 0), c('wet'))
    return f


def troll():
    f = Fig(near=-5); t = c('troll')
    for sx, g, dd in ((-1, 'R', 0), (1, 'L', 2.4)): f.limb((sx * 3.8, 17, 2 + dd), (sx * 6.2, 9.4, -.6 + dd), 3.9, 3.0, t, 'leg' + g).limb((sx * 6.2, 9, -.6 + dd), (sx * 5.8, 2.8, 1 + dd), 2.7, 2.3, t, 'shin' + g).limb((sx * 5.8, 1.8, 1 + dd), (sx * 7.4, 1.5, -3 + dd), 2.3, 2.0, t, 'foot' + g)
    f.skirt(11, 18, 6.2, 5.2, .7, c('hide'), 'rag', d=1.6)
    f.limb((0, 18, 2), (0, 31, 3.4), 5.8, 9.4, t, 'body', deep=.7).ball((3.4, 35.6, 4.6), (7.0, 4.6, 5.2), c('moss'), 'hump').ball((-6.2, 34.2, 4), (4.8, 3.6, 4.4), c('moss'), 'hump')
    for sx, g, dd in ((-1, 'R', 0), (1, 'L', 1.8)):
        f.limb((sx * 10, 32, 2 + dd), (sx * 13.8, 21.4, .8 + dd), 4.0, 3.0, t, 'arm' + g).limb((sx * 13.8, 21, .8 + dd), (sx * 13.0, 8.6, -3 + dd), 2.9, 2.8, t, 'fore' + g).ball((sx * 13.0, 6.6, -3.6 + dd), (3.2, 3.2, 3.0), c('troll_l'), 'hand' + g)
        for q in (-2.2, 0, 2.2): f.limb((sx * 13.0 + q, 5, -5 + dd), (sx * 13.0 + q * 1.2, 1.2, -5.6 + dd), .95, .5, c('troll_l'), f'claw{g}{q}')
    f.ball((-1.4, 32.0, -4.8), (4.6, 4.6, 4.4), c('troll_l'), 'head').limb((-1.4, 31.4, -8.4), (-1.6, 28.2, -9.6), 1.5, 1.3, t, 'nose', lift=1.1).limb((-3.8, 33.0, -8.0), (1.0, 33.0, -8.0), 1.0, 1.0, c('dark'), 'shadow').limb((-5.2, 34.8, -7.6), (2.4, 34.8, -7.6), 1.4, 1.4, c('troll_l'), 'brow', lift=1.15)
    for sx in (-1, 1): f.limb((-1.4 + sx * 4.2, 32.6, -4), (-1.4 + sx * 8.2, 34.6, -3), 1.5, .5, c('troll_l'), 'ear' + str(sx))
    return f


def necromancer():
    f = Fig(near=-6)
    f.skirt(0.6, 24, 8.2, 3.9, .78, c('robe'), 'robe', d=1).limb((-4.2, 27.4, 1), (4.2, 27.0, 1), 2.5, 2.5, c('robe'), 'yoke')
    f.limb((0, 25, -3.6), (0, 2, -6.4), 1.5, 2.2, c('robe_d'), 'panel', deep=.6)
    for sx, g in ((-1, 'R'), (1, 'L')):
        f.limb((sx * 5.0, 26.4, 0), (sx * 8.6, 20.2, -3), 2.3, 3.0, c('robe'), 'arm' + g).limb((sx * 8.8, 19.8, -3.2), (sx * 9.4, 14.6, -4), 3.0, 1.6, c('robe_d'), 'cuff' + g, lift=1.1).limb((sx * 9.2, 20.4, -5.4), (sx * 10.6, 23.2, -6.4), 1.3, .9, c('pale'), 'hand' + g)
        for q in (-1.2, .2, 1.6): f.limb((sx * 10.6 + q * .6, 23, -6.4), (sx * 11 + q, 26, -6.6), .6, .4, c('pale'), 'hand' + g)
    f.ball((0, 31.4, -.2), (4.5, 5.0, 4.6), c('robe'), 'hood', lift=1.15).limb((.2, 34.4, .8), (1.6, 41.4, 3), 3.3, .5, c('robe'), 'hood', lift=1.08).ball((-.1, 30.4, -3.4), (2.9, 3.6, 2.0), c('dark'), 'void')
    for x, z in ((-2.6, 25.2), (0, 24.2), (2.4, 25.2)): f.ball((x, z, -4.6), (1.2, 1.2, .9), c('bone'), 'beads')
    return f


ALL = [('orc', orc, 1), ('orc_brute', orc_brute, 2), ('orc_shaman', orc_shaman, 2), ('skeleton', skeleton, 2), ('cave_spider', cave_spider, 2), ('fire_beetle', fire_beetle, 2), ('slime', slime, 2),
       ('orc_skirmisher', orc_skirmisher, 3), ('web_spider', web_spider, 3), ('large_slime', large_slime, 3), ('troll', troll, 4), ('necromancer', necromancer, 5)]

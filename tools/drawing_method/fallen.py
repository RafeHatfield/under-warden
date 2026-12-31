"""The dead who stood on two legs: orcs, the troll, the necromancer and the skeleton, slumped on the floor. Numbers only; figure.py draws them.

The others fall by themselves (`lying()` in into_game.py): a spider lies on its back and a slime runs out.
Turning an orc on its side as well gave a standing orc turned on its side, with his eyes open.

What makes a body read as dead at phone size:
  - it is low. No more than about half as high as it was, and its lowest parts all touch the floor
  - its limbs lie where they fell: one arm flung toward us, one under or behind him, the legs apart and not a pair
  - the head lies back with the jaw up. Eyes shut: one dark line, and no white of an eye or lit brow
  - what he held lies flat beside him, clear of his hand. A blade in line with a hand reads as one still held up
  - no lit edge along the top (lip=1). The living have one, and the game dims these besides
The head is to the right, the body runs along the floor, and the depths are the furniture's.
"""
from figure import *
from monsters import C, c
import orcs
import hero
from cast import seen
C.update({'new_' + k: v for k, v in orcs.C.items()})                       # the upright orcs have colors of their own


class Low(Fig):
    """The same figure drawn together along the floor, so that a body fills about one square and a quarter and not two"""
    def __init__(s, *a, pull=.82, **k): super().__init__(*a, **k); s.pull, s.shift = pull, 0
    def _at(s, p): return (p[0] * s.pull, p[1], p[2] + s.shift)
    def limb(s, a, b, *r, **k): return super().limb(s._at(a), s._at(b), *r, **k)
    def rod(s, a, b, *r, **k): return super().rod(s._at(a), s._at(b), *r, **k)
    def ball(s, p, *r, **k): return super().ball(s._at(p), *r, **k)
    def box(s, p, *r, **k): return super().box(s._at(p), *r, **k)
    def dot(s, p, col): return super().dot(s._at(p), col)
    def stamp(s, p, *r): return super().stamp(s._at(p), *r)


def _man(f, skin, leg, shin, torso, w=1.0, belt='strap', far=True):
    """On his back, a little turned toward us. w: how thick he is"""
    # legs: the near one straight, the far one fallen open with the knee out
    f.limb((-5, 4.2*w, 3), (-11.6, 5.6, 7.4), 3.3*w, 2.9*w, c(leg), 'legF').limb((-11.8, 5.2, 7.4), (-17.6, 2.4, 4.6), 2.6*w, 2.0*w, c(shin), 'shinF').limb((-18.0, 2.4, 4.6), (-19.6, 4.6, 4.4), 1.8*w, 1.4*w, c(leg), 'footF')
    f.limb((-5, 3.8*w, -2), (-13, 3.0*w, -4.4), 3.4*w, 2.8*w, c(leg), 'legN').limb((-13.2, 2.8*w, -4.6), (-20, 2.2*w, -7.4), 2.6*w, 2.0*w, c(shin), 'shinN').limb((-20.6, 2.4, -7.6), (-22.6, 4.8, -8.6), 1.9*w, 1.5*w, c(leg), 'footN')
    if far: f.limb((7, 5.2, 5.4*w), (3, 4.4, 11), 2.8*w, 2.4*w, c(skin), 'armF').limb((3, 4.2, 11), (-3.4, 2.6, 12.4), 2.3*w, 1.9*w, c(skin), 'armF').ball((-5.6, 2.4, 12.6), (2.3*w, 2.0*w, 2.2*w), c(skin), 'handF', lift=1.1)
    f.limb((-4, 4.6*w, .4), (7.4, 5.4*w, .4), 4.6*w, 5.6*w, c(torso), 'body', deep=1.15)


def _arm_near(f, skin, w=1.0, wrap=None):
    """flung out toward us, palm up"""
    f.limb((7.6, 5.0*w, -5.0*w), (4.2, 2.8*w, -10.6*w), 3.0*w, 2.5*w, c(skin), 'armN').limb((4.0, 2.6*w, -11*w), (-2.8, 1.9*w, -14*w), 2.4*w, 2.0*w, c(wrap or skin), 'foreN').ball((-5.4, 1.9*w, -15*w), (2.4*w, 1.7*w, 2.3*w), c(skin), 'handN', lift=1.12)
    for q in (0, 1, 2): f.limb((-6.8, 1.9, -15*w + q*1.5 - 1.4), (-9.0, 2.2 + (q == 1)*.5, -15*w + q*1.9 - 1.8), .8*w, .6*w, c(skin), f'fin{q}')


# a head on its back, seen from the side: the crown to the right, the jaw up and to the left. '-' is a shut eye
HEAD_ORC = ["....Tm.......",
            "..TGTGGg.....",
            ".LTGGTGGGLLg.",
            "LGGxGGGGLLLgm",
            "GGGxxGGG--ggm",
            "gGGGGGGGGgggm",
            "mggGGGggggmmd",
            ".mmgggggmmdd.",
            "...mmmmdd...."]


def _head(f, p, skin, r=(5.6, 4.6, 4.6), rows=HEAD_ORC, **more):
    s = V(*c(skin)); t = V(*c('tooth')); k = {'L': s*1.16, 'G': s*1.04, 'g': s*.9, 'm': s*.76, 'd': s*.6, 'x': s*.42, 'T': t*.92, '-': V(*c('dark')), **more}
    f.ball(p, r, c(skin), 'head'); f.stamp((p[0] - .2, p[1] + .4, p[2]), rows, k)


def _rope(f, w=1.0):
    f.rod((-3.6, 5*w, .4), (-1.6, 5*w, .4), 5.1*w, c('rope'), 'rope', lift=.95).limb((-3, 4*w, -5*w), (-5.2, 1.4, -9), .9, .9, c('rope'), 'tail').limb((-5.2, 1.2, -9), (-9.6, 1.0, -10.4), .9, .8, c('rope'), 'tail').ball((-9.8, 1.2, -10.4), (1.6, 1.2, 1.2), c('rope'), 'knot', lift=1.1)


def _club(f, x=-13, d=-17):
    f.limb((x + 12, 1.4, d + 1), (x + 3, 1.6, d), 1.1, 1.5, c('timber'), 'haft', lift=1.1).limb((x + 3, 2.4, d), (x - 2, 2.8, d), 2.4, 3.0, c('timber'), 'club', lift=1.2).rod((x, 2.7, d), (x + 1.5, 2.6, d), 3.0, c('iron'), 'band', lift=1.05)


def orc():
    f = Low(near=-18, lip=1); _club(f, 8, -16); _man(f, 'orc', 'hide', 'orc_d', 'hide_l'); _rope(f); _arm_near(f, 'orc', wrap='rope')
    f.limb((20.4, 3.4, 1), (24.6, 1.6, -2), 1.7, .8, c('grey'), 'knot')
    _head(f, (15.6, 4.8, -1.6), 'orc'); return f


def orc_capped():
    f = Low(near=-18, lip=1); _club(f, 8, -16); _man(f, 'orc', 'hide', 'orc_d', 'hide'); f.ball((8, 6.4, 2), (5.4, 5.4, 6.6), c('hide_l'), 'mantle'); _rope(f); _arm_near(f, 'orc')
    f.ball((15.6, 4.8, -1.6), (5.6, 4.6, 4.6), c('orc'), 'head'); _head(f, (15.0, 4.8, -1.6), 'orc')
    f.ball((25.4, 3.0, -7), (4.4, 3.4, 4.2), c('iron'), 'cap', lift=1.1).limb((21.6, 1.4, -10.6), (28.4, 1.4, -10.2), .9, .9, c('iron'), 'rim', lift=1.3); return f


def orc_shaman():
    f = Low(near=-18, lip=1)
    f.limb((-22, 1.2, -15), (12, 1.2, -17), .95, .95, c('timber'), 'staff', lift=1.1).ball((14.6, 2.4, -17), (2.8, 2.6, 2.4), c('bone'), 'skull').dot((14.2, 2.8, -17), c('dark')).dot((16.2, 2.6, -17), c('dark'))
    _man(f, 'orc', 'hide_l', 'orc_d', 'orc')
    f.ball((7.4, 6.2, 2), (5.4, 5.2, 6.8), c('fur_d'), 'mantle'); _rope(f)
    for x in (-7, -10): f.limb((-4, 7, -3), (x, 4.6, -5 - (x == -7)*2), .8, .8, c('rope'), 'cord' + str(x))
    _arm_near(f, 'orc')
    f.ball((19.2, 4.4, -.6), (3.8, 4.6, 5), c('fur'), 'pelt')
    for a, b in (((20, 6, 1), (24.4, 8.6, 2)), ((24.4, 8.6, 2), (28.6, 8.0, 2)), ((23, 8, 2), (24.6, 12, 2)), ((21, 3, -4), (25.4, 1.4, -8)), ((25.4, 1.4, -8), (29.4, 2.6, -9)), ((23.6, 2, -6.4), (27, 1.0, -4))): f.limb(a, b, 1.05, .7, c('bone'), 'horn')
    _head(f, (14.8, 4.8, -1.8), 'orc'); return f


HEAD_LEAN = ["...T.....",
             ".LTGGLg..",
             "LGxGGGLgm",
             "GGxGG--gm",
             "gGGGGgggm",
             ".mgggmmd.",
             "...mmd..."]


def orc_skirmisher():
    f = Low(near=-18, lip=1, pull=.78)
    for k, d in enumerate((8, 11)): f.limb((-8 + 3*k, 1.2, d), (20 + 3*k, 1.2, d + 4), .75, .75, c('timber'), f'shaft{k}').limb((20 + 3*k, 1.2, d + 4), (24.6 + 3*k, 1.2, d + 4.6), 1.4, .3, c('steel'), f'tip{k}')
    _man(f, 'orc', 'hide', 'orc_d', 'hide_l', .72); f.limb((-3, 7.4, -2), (7, 7.8, 1), .9, .9, c('strap'), 'strap').box((-3.2, 3.6, 0), (1.0, 3.4, 4), c('strap'), 'belt')
    _arm_near(f, 'orc', .78); f.limb((10, 1.0, -14.4), (17.4, .9, -15), 1.2, .4, c('steel'), 'knife', lift=1.1).limb((9.2, 1.0, -14.4), (6.4, 1.0, -14.2), .8, .8, c('strap'), 'grip', lift=1.4)
    f.ball((15.2, 3.8, -.6), (3.0, 3.5, 3.7), c('rag'), 'wrap').limb((16.4, 2.6, -2), (20.6, 1.2, -5), 1.2, .5, c('rag'), 'wrap')
    _head(f, (12.4, 3.8, -1.4), 'orc', (3.8, 3.5, 3.4), HEAD_LEAN); return f


HEAD_BRUTE = ["...Tm.....",
              ".LTGIIIi..",
              "LGGIIIIIij",
              "GxGIIIIiij",
              "GGgiiiiijj",
              ".mgijjjjk.",
              "...jjkk..."]


def orc_brute():
    """a hill of a man, face up under his helm, the tree trunk rolled off his back"""
    f = Low(near=-20, lip=1); w = 1.42
    f.limb((-14, 3.4, 15), (14, 4.2, 17), 2.4, 4.0, c('timber'), 'log', lift=1.05).rod((8.6, 4.0, 16.6), (10.2, 4.0, 16.7), 4.3, c('blackiron'), 'hoop')
    f.limb((-7, 5.6, 4), (-14, 6.6, 7.4), 4.4, 3.7, c('hide'), 'legF').limb((-15, 5, 7), (-19, 4.4, 5.6), 3.2, 2.6, c('brute'), 'footF')
    f.limb((-7, 5, -3), (-16, 4.2, -5.6), 4.5, 3.7, c('hide'), 'legN').limb((-18, 3.8, -6.2), (-22, 4.8, -7.6), 3.1, 2.5, c('brute'), 'footN')
    f.limb((-5, 6.4, .4), (7, 7.2, .4), 7.0, 7.8, c('hide_l'), 'body', deep=1.2, lift=.86).box((-6, 6.2, 0), (1.3, 6.4, 8), c('strap'), 'belt').limb((-3.6, 11, -6), (8.4, 12.4, 0), 1.1, 1.1, c('strap'), 'strap').limb((-3.4, 12.4, 0), (8, 9, -8), 1.1, 1.1, c('strap'), 'strap')
    f.ball((11.4, 9, 6), (5.2, 5, 5), c('blackiron'), 'capF')
    f.ball((11, 6.6, -8), (5.4, 5.2, 5), c('blackiron'), 'capN').limb((7.4, 4.4, -12), (.6, 3.8, -15.6), 4.1, 3.7, c('brute'), 'foreN').rod((-1, 3.8, -16), (-3.2, 3.8, -16.8), 4.0, c('blackiron'), 'cuff').ball((-7, 3.6, -17.6), (4.0, 3.3, 3.6), c('brute'), 'fistN', lift=1.1)
    i = V(*c('blackiron')); f.ball((19.2, 5.4, -1.4), (4.8, 4.4, 4.4), c('blackiron'), 'helm')
    _head(f, (18.6, 5.2, -2), 'brute', (4.6, 4, 4), HEAD_BRUTE, I=i*1.2, i=i, j=i*.8, k=i*.6); return f


HEAD_TROLL = ["....NNn........",
              ".T.TNNNnLLg....",
              "LTGTGNnGGLLLgm.",
              "LxxxxxGGG--GLgm",
              "GTGTGGGGGGGGggm",
              "gGGGGGGGGGgggmd",
              ".mgggggggggmmd.",
              "...mmggggmmd...",
              "......mmdd....."]


def troll():
    f = Low(near=-22, lip=1); t = c('troll'); n = V(*c('nose'))
    f.limb((3, 8, 11), (-3, 15.4, 13), 1.35, 1.25, c('wood'), 'spear', lift=1.1).limb((9, 8, 12), (13.6, 14.2, 14), 1.2, 1.1, c('wood'), 'stub', lift=1.05)
    f.limb((-7, 5, 4), (-13.6, 9.4, 6.4), 4.0, 3.4, t, 'legF').limb((-13.8, 9, 6.4), (-18.4, 2.8, 5), 3.0, 2.6, t, 'legF', lift=.94).limb((-19, 2.2, 5), (-22, 2.4, 3.8), 2.4, 1.9, t, 'footF', lift=1.05)
    f.limb((-7, 4.8, -3), (-16, 3.8, -6), 4.1, 3.2, t, 'legN').limb((-16.4, 3.6, -6), (-23.6, 2.8, -8.6), 3.0, 2.5, t, 'legN', lift=.94).limb((-24, 2.8, -8.8), (-26, 5.6, -10), 2.3, 1.8, t, 'footN', lift=1.05)
    f.limb((-5, 5.6, .6), (7, 6.8, .6), 6.0, 7.6, t, 'body', deep=1.2).ball((1.4, 8.8, -4), (6.6, 4.4, 4.4), c('belly'), 'belly').ball((9.4, 11.4, 5), (4.2, 2.8, 4), c('moss'), 'moss').limb((-6, 9.4, -4.8), (-7.4, 4, -8), 2.4, 3.2, c('hide'), 'rag')
    f.limb((9.6, 6, -8), (3.4, 3.6, -15), 4.1, 3.2, t, 'armN').limb((3, 3.2, -15.4), (-6.6, 2.6, -18.8), 3.2, 2.7, t, 'armN', lift=1.05).ball((-10.2, 2.6, -19.6), (3.4, 2.4, 3.0), c('troll_l'), 'handN', lift=1.1)
    for q in (-1, 0, 1): f.limb((-12.6, 2.4, -19.8 + q*2), (-16.4, 2.0, -20.4 + q*2.8), 1.15, .7, c('troll_l'), f'fin{q}')
    _head(f, (17.4, 6.4, -2.4), 'troll_l', (7.2, 5.2, 5.4), HEAD_TROLL, N=n*1.0, n=n*.74); return f


def necromancer():
    """an empty robe: it has gone flat over what is left of him, the hood lies open and dark, one hand still reaches"""
    f = Low(near=-22, lip=1); r, d = c('robe'), c('robe_d')
    for x, z, q, w in ((-23, 1.4, -8.6, 2.4), (-25, 1.6, -1.6, 2.8), (-22, 1.8, 5.4, 2.8)): f.limb((-8, 3.4, q*.5), (x, z, q), 3.6, w, r, 'tail' + str(q), deep=1.2)      # the hem, in three rags
    f.limb((-10, 4.4, -2), (-18, 2.2, -5), 1.4, 1.2, d, 'dip1').limb((-10, 4.6, 2.6), (-19, 2.4, 2), 1.4, 1.2, d, 'dip2')
    f.limb((-8, 3.6, 0), (5, 5.0, .4), 4.4, 5.4, r, 'body', deep=1.25).limb((-7, 7.0, -3.4), (4, 5.6, -6), .8, 1.2, d, 'fold')
    f.limb((3, 5, 7), (-3, 3.4, 12), 2.8, 3.0, r, 'armF').limb((-3.4, 3, 12.4), (-6.6, 2.4, 13.6), 2.8, 2.2, d, 'cuffF')
    f.limb((6, 4.4, -6), (.6, 3.0, -13), 3.2, 3.2, r, 'armN', lift=1.08).limb((.2, 2.6, -13.4), (-3.6, 2.2, -15.4), 3.2, 2.6, d, 'cuffN', lift=1.1).limb((-5.6, 2.2, -17.6), (-10, 1.8, -19.6), 1.5, 1.3, c('pale'), 'hand', lift=1.1)
    for q in (0, 1, 2): f.limb((-10, 1.8, -20.6 + q*1.8), (-14.6, 1.4 + q*.3, -22 + q*3.4), .75, .5, c('pale'), f'fin{q}')
    f.ball((13, 5, -.6), (5.4, 5.0, 5.4), r, 'hood', lift=1.15).limb((16, 5.4, 1), (23, 2.0, 5), 3.4, .7, r, 'hood', lift=1.08).ball((12.2, 5.4, -4.6), (3.6, 3.4, 2.0), c('dark'), 'void')
    for x, z, q in ((7.4, 10.4, -3), (6.2, 8.0, -7.4), (7.4, 5.4, -9.6)): f.ball((x, z, q), (1.4, 1.4, 1.0), c('bone'), 'beads')
    return f


SKULL_DOWN = ["..LLLL...",
              ".LGGGGGg.",
              "LGGGGGGgg",
              "GGxxGGggm",
              "GGxxGgggm",
              "gxGGgggmm",
              "TtTgmmmm.",
              ".T.t....."]


def skeleton(back=6):
    """What held him up has gone out of him: the ribs on their back, the skull rolled off, the arms and legs apart where they dropped.
    The sword lies flat on the floor in front of him, nearer us than any hand and clear of both, and the shield flat behind his head."""
    f = Low(near=-15, lip=1, pull=.92); b, d = c('bone'), c('bone_d'); B = V(*b); k = V(*c('dark'))*1.5
    f.rod((20, .2, 13), (20, 1.5, 13), 6.0, c('timber'), 'shield').rod((20, 1.4, 13), (20, 1.9, 13), 4.6, c('hide_l'), 'board').ball((20, 2.2, 13), (2, 1.2, 1.8), c('iron'), 'boss', lift=1.1)
    f.shift = back
    f.limb((-5, 1.8, 1), (5, 3.0, 1), 1.1, 1.1, d, 'spine').ball((-6.4, 2.8, .6), (2.4, 2.8, 4.2), b, 'hip')
    for i, (x, h) in enumerate(((-1.6, 5.0), (1.2, 6.4), (4.0, 7.0), (6.8, 6.0))):                                      # four ribs, open to the front, with dark between them
        f.limb((x, 1.6, -5), (x - .7, h, -3.6), .7, .75, b, f'rib{i}').limb((x - .7, h, -3.6), (x - .3, h + 1.2, .6), .75, .75, b, f'rib{i}').limb((x - .3, h + 1.2, .6), (x + .6, h - 1.4, 5), .75, .6, d, f'rib{i}')
    f.ball((2.6, 2.6, 1), (5.4, 2.8, 3.4), V(*c('dark'))*1.5, 'hollow')
    f.limb((-8.6, 2.2, 3), (-15.4, 3.4, 7), 1.15, 1.0, b, 'thighF').ball((-15.8, 3.2, 7.2), (1.6, 1.5, 1.4), b, 'thighF').limb((-17.4, 1.4, 5.6), (-24, 1.2, 2.6), 1.05, .95, b, 'shinF')
    f.limb((-8.4, 1.8, -2.4), (-15.6, 1.6, -4.4), 1.15, 1.05, b, 'thighN').ball((-16, 1.6, -4.6), (1.6, 1.5, 1.4), b, 'thighN').limb((-18.6, 1.3, -4.6), (-24.4, 1.2, -8.8), 1.05, .95, b, 'shinN').limb((-25, 1.2, -9.2), (-27.4, 1.4, -8.4), 1.3, .9, b, 'shinN')
    f.limb((8.6, 1.6, -6), (4.0, 1.4, -10.4), 1.05, .95, b, 'armN').limb((2.2, 1.2, -10.6), (-4.4, 1.1, -10.0), .95, .85, b, 'foreN')
    for q in (0, 1, 2): f.limb((-6, 1.0, -10.8 + q*1.5), (-8.2, .9, -11.4 + q*2.1), .55, .45, b, f'fin{q}')
    f.ball((15.4, 4.2, -4.4), (4.4, 4.0, 3.8), b, 'skull', lift=1.05).stamp((15.0, 4.0, -4.4), SKULL_DOWN, {'L': B*1.12, 'G': B, 'g': B*.86, 'm': B*.7, 'T': B*1.05, 't': B*.8, 'x': V(*c('dark'))*1.6})
    f.shift = 0
    f.limb((-12, .9, -11.6), (10.4, .9, -14.4), .95, 1.0, c('steel'), 'sword').limb((-12, .9, -11.6), (-16, .9, -11.1), .9, .3, c('steel'), 'sword').limb((11, 1.0, -15.4), (12.4, 1.0, -9.6), 1.0, 1.0, c('rust'), 'guard', lift=1.2).limb((12.6, .9, -14.4), (18, .9, -15), .95, .95, c('strap'), 'hilt', lift=1.5)
    for x in (-8, 3): f.dot((x, 1.2, -13), V(*c('rust')))
    return f


def _soldier(torso, leg='new_hide', wrap='new_strap', mantle=None, bare=False):
    f = Low(near=-18, lip=1); _man(f, 'new_skin', leg, 'new_boot', torso)
    if mantle: f.ball((8, 6.4, 2), (5.4, 5.0, 6.6), c(mantle), 'mantle')
    _rope(f); _arm_near(f, 'new_skin', wrap=wrap); return f


def orc_shield():
    """his cap has rolled off, and the shield has come down flat in front of him with the blade beyond his feet"""
    f = _soldier('new_coat', 'new_hide', mantle='new_coat'); f.ball((9.4, 7.4, -3), (3.8, 3.6, 3.6), c('new_blackiron'), 'cap1', lift=1.1)
    f.box((9, .9, -17.4), (8.4, .9, 4.0), c('new_iron'), 'rim', lift=1.05).box((9, 1.5, -17.4), (7.0, .9, 2.8), c('new_hide'), 'board', lift=1.1).ball((9, 2.4, -17.4), (2.0, 1.0, 1.8), c('new_iron'), 'boss', lift=1.15)
    f.limb((-12, .9, -13), (-21, .9, -14.4), 1.3, 1.0, c('new_steel'), 'blade').rod((-10.8, 1, -15), (-10.8, 1, -11), .9, c('new_blackiron'), 'guard')
    _head(f, (15.6, 4.8, -1.6), 'new_skin'); f.ball((26, 3.0, -6), (4.2, 3.2, 4.0), c('new_iron'), 'cap', lift=1.1).limb((22.4, 1.4, -9.4), (28.8, 1.4, -9), .9, .9, c('new_iron'), 'brim', lift=1.3); return f


def orc_post():
    """the maul went over with him"""
    f = _soldier('new_jerkin', mantle='new_pelt'); f.limb((-6, 1.2, -18), (8, 1.4, -17), 1.2, 1.2, c('new_timber'), 'haft', lift=1.15).box((11.4, 3.0, -17), (3.4, 3.0, 3.0), c('new_blackiron'), 'maul', lift=1.1).box((11.4, 3.0, -17), (1.1, 3.2, 3.2), c('new_rope'), 'lash', lift=.9)
    f.limb((20.4, 3.4, 1), (24.6, 1.6, -2), 1.7, .8, c('new_grey'), 'knot'); _head(f, (15.6, 4.8, -1.6), 'new_skin'); return f


def orc_axe():
    f = _soldier('new_skin', mantle='new_pelt'); f.limb((-8, 1.2, -18), (12, 1.2, -16.6), 1.2, 1.2, c('new_timber'), 'haft', lift=1.15).box((10, 1.3, -20), (2.8, .9, 3.4), c('new_steel'), 'axe').limb((0, 9.4, -3.2), (6.4, 9.0, -5.6), .8, .8, c('new_rope'), 'cross')
    f.ball((19.4, 3.8, 1), (4.4, 4.0, 5.2), c('new_hair'), 'hair').limb((20.4, 2.4, -2), (26, 1.2, -5), 2.2, .8, c('new_hair'), 'hair'); _head(f, (15.6, 4.8, -1.6), 'new_skin'); return f


def orc_shaman_upright():
    f = Low(near=-18, lip=1)
    f.limb((-22, 1.2, -15), (12, 1.2, -17), .95, .95, c('timber'), 'staff', lift=1.1).ball((14.6, 2.4, -17), (2.8, 2.6, 2.4), c('bone'), 'skull').dot((14.2, 2.8, -17), c('dark')).dot((16.2, 2.6, -17), c('dark'))
    _man(f, 'new_skin', 'new_hide', 'new_boot', 'new_skin'); f.ball((7.4, 6.2, 2), (5.4, 5.2, 6.8), c('new_pelt'), 'mantle'); _rope(f)
    for x in (-7, -10): f.limb((-4, 7, -3), (x, 4.6, -5 - (x == -7)*2), .8, .8, c('new_rope'), 'cord' + str(x))
    _arm_near(f, 'new_skin', wrap='new_strap'); f.ball((19.2, 4.4, -.6), (3.8, 4.6, 5), c('new_fur'), 'hood')
    for a, b in (((20, 6, 1), (24.4, 8.6, 2)), ((24.4, 8.6, 2), (28.6, 8.0, 2)), ((23, 8, 2), (24.6, 12, 2)), ((21, 3, -4), (25.4, 1.4, -8)), ((25.4, 1.4, -8), (29.4, 2.6, -9)), ((23.6, 2, -6.4), (27, 1.0, -4))): f.limb(a, b, 1.05, .7, c('new_bone'), 'horn')
    _head(f, (14.8, 4.8, -1.8), 'new_skin'); return f


def orc_brute_upright():
    f = Low(near=-20, lip=1)
    f.limb((-14, 3.4, 15), (14, 4.2, 17), 2.4, 4.0, c('new_timber'), 'log', lift=1.2).rod((8.6, 4.0, 16.6), (10.2, 4.0, 16.7), 4.3, c('new_blackiron'), 'hoop')
    f.limb((-7, 5.6, 4), (-14, 6.6, 7.4), 4.4, 3.7, c('new_hide'), 'legF').limb((-15, 5, 7), (-19, 4.4, 5.6), 3.2, 2.6, c('new_boot'), 'footF')
    f.limb((-7, 5, -3), (-16, 4.2, -5.6), 4.5, 3.7, c('new_hide'), 'legN').limb((-18, 3.8, -6.2), (-22, 4.8, -7.6), 3.1, 2.5, c('new_boot'), 'footN')
    f.limb((-5, 6.4, .4), (7, 7.2, .4), 7.0, 7.8, c('new_brute'), 'body', deep=1.2, lift=.9).rod((-6.6, 6.6, .4), (-4.2, 6.6, .4), 7.4, c('new_rope'), 'rope', lift=.95).limb((-5, 4, -7.6), (-9, 1.4, -11), 1.1, .9, c('new_rope'), 'tail').ball((9.4, 9.4, 1), (4.0, 5.4, 7.6), c('new_pelt'), 'mantle')
    f.ball((11.4, 9, 6), (5.2, 5, 5), c('new_blackiron'), 'capF')
    f.ball((11, 6.6, -8), (5.4, 5.2, 5), c('new_blackiron'), 'capN').limb((7.4, 4.4, -12), (.6, 3.8, -15.6), 4.1, 3.7, c('new_brute'), 'foreN').rod((-1, 3.8, -16), (-3.2, 3.8, -16.8), 4.0, c('new_blackiron'), 'cuff').ball((-7, 3.6, -17.6), (4.0, 3.3, 3.6), c('new_brute'), 'fistN', lift=1.1)
    i = V(*c('new_blackiron')); f.ball((19.2, 5.4, -1.4), (4.8, 4.4, 4.4), c('new_blackiron'), 'helm')
    _head(f, (18.6, 5.2, -2), 'new_brute', (4.6, 4, 4), HEAD_BRUTE, I=i*1.2, i=i, j=i*.8, k=i*.6); return f


ALL = {f.__name__: f for f in (orc, orc_capped, orc_shaman, orc_skirmisher, orc_brute, troll, necromancer, skeleton, orc_shield, orc_post, orc_axe, orc_shaman_upright, orc_brute_upright)}


# ---- Sasha, for the end of a run
def _pool(f, at0, r, col, grp, high, turn, **k):
    """Cloth lying on the floor: an oval with an uneven edge and low folds, a little higher in the middle. r: half its width and half its depth"""
    at0 = f._at(at0)
    def make(at):
        o = at(at0)
        def fn(p):
            X, Z, D = (p[..., i] - o[i] for i in range(3)); a = np.arctan2(D / r[1], X / r[0]); w = 1 + .09 * np.cos(5 * a + turn) + .06 * np.cos(8 * a + 1)
            q = np.sqrt((X / r[0]) ** 2 + (D / r[1]) ** 2) / w; top = high * (1 - .55 * q ** 2) + .44 * np.cos(a * 7) * np.clip(q, 0, 1)
            return np.maximum((q - 1) * r[1] * .6, np.abs(Z - top * .5) - top * .5 - .3) * .75
        return fn
    return f._add(make, col, grp, **k)


def sasha():
    """On their back on their own spread cape, the hat come down over the face and the white feather lying out over the floor. The face is hidden on purpose: who Sasha
    is stays the player's. No blood and nothing broken. The wand has rolled clear of the open hand. The colors are the hero's own, under their own lamp"""
    cape, h = hero.CAPES["black"], hero.HATS["plume"]; g = seen(0, **hero.CLEAR, **{k: cape[k] for k in ("out", "inn")}, **{k: h[k] for k in ("felt", "band", "plume")}).__getitem__
    f = Low(near=-17, lip=1, pull=.86); f.shift = 2.5
    _pool(f, (-1, 0, .5), (24, 14.6), g("out"), "cape", .8, 2.3); _pool(f, (-1, .7, .5), (21.4, 12.4), g("inn"), "lining", .8, 2.3)
    # legs: the near one straight, the far one with its knee still up
    f.limb((-6, 3.4, -2.2), (-14.6, 2.8, -4.4), 2.7, 2.3, g("trouser"), "legN").limb((-14.6, 2.8, -4.4), (-21.6, 2.2, -5.6), 2.4, 2.1, g("boot"), "bootN").limb((-22, 2.4, -5.6), (-23.2, 5.4, -6.4), 1.8, 1.4, g("boot"), "bootN")
    f.limb((-6, 3.4, 2.2), (-12.4, 7.4, 5.6), 2.7, 2.3, g("trouser"), "legF").limb((-12.6, 7.2, 5.6), (-17.6, 2.4, 6.4), 2.3, 2.0, g("boot"), "bootF").limb((-18, 2, 6.4), (-20.6, 1.8, 6.2), 1.7, 1.4, g("boot"), "bootF")
    f.rod((-13.6, 3.0, -4.2), (-15.2, 2.8, -4.6), 2.75, g("strap"), "cuffN", lift=1.5).rod((-12.8, 6.8, 5.6), (-13.8, 5.8, 5.8), 2.75, g("strap"), "cuffF", lift=1.5)
    f.limb((-7, 3.8, 0), (7, 4.8, 0), 4.4, 5.0, g("coat"), "coat", deep=1.1).limb((-6, 3.0, -3.4), (-10.4, 1.6, -7.8), 2.2, 2.6, g("coat"), "tail", lift=.95)
    f.rod((-5.2, 3.8, 0), (-3.4, 3.9, 0), 4.9, g("strap"), "belt", lift=1.3).limb((0, 8.2, -2.2), (8.6, 8.8, -2.2), 1.1, 2.2, g("linen"), "shirt", deep=.8)
    f.limb((6.6, 4.8, 4.6), (3, 3.4, 10), 2.4, 2.0, g("coat"), "armF").limb((3, 3.2, 10), (-1.6, 2.2, 11.6), 1.9, 1.7, g("coat"), "armF").ball((-3.4, 2, 12), (1.9, 1.5, 1.7), g("skin"), "handF", lift=1.1)
    f.limb((7, 4.6, -4.8), (5.6, 2.8, -10.2), 2.5, 2.1, g("coat"), "armN").limb((5.6, 2.6, -10.2), (.6, 1.9, -13), 2.0, 1.8, g("coat"), "armN")
    f.ball((-.4, 1.8, -13.6), (1.5, 1.3, 1.6), g("linen"), "wrist").ball((-2.8, 1.8, -14.4), (2.1, 1.5, 1.9), g("skin"), "hand", lift=1.12)
    f.ball((14.6, 3.6, -.4), (4.6, 3.6, 4.0), g("skin"), "head").ball((17.4, 3.2, .4), (3.8, 3.6, 4.4), g("hair"), "hair", lift=1.3)
    # the hat, leaning on the face. n: which way its crown points
    n = V(-.22, .90, -.38); n /= np.linalg.norm(n); b = V(*f._at((13.6, 7.0, -1.0))); on = lambda k: tuple(b + n * k)
    def brim(at):
        o = at(b)
        def fn(q): d = q - o; up = d @ n; r = np.sqrt(np.maximum((d * d).sum(-1) - up * up, 0)); return np.maximum(np.abs(up + .012 * r * r) - .45, r - 8.2) * .85
        return fn
    f._add(brim, g("felt"), "brim", lift=1.3); F = super(Low, f)
    F.rod(on(.2), on(3.6), (3.9, 3.5), g("felt"), "crown"); F.ball(on(3.7), (3.5, 1.4, 3.3), g("felt"), "crown", lift=1.15); F.rod(on(.2), on(1.5), 4.2, g("band"), "band", lift=.95)
    p, w = b + n * 1.5 + V(3.4, 0, -2.6), np.interp(np.linspace(0, 1, 8), np.linspace(0, 1, 5), (1.2, 2.1, 2.4, 2.0, .9)) * .9                    # the feather, turning evenly from root to tip
    for i in range(7): a = np.radians(34 - 118 * (i + .5) / 7); q = p + V(np.cos(a), 0, np.sin(a)) * 3; F.limb(tuple(p), tuple(q), w[i], w[i + 1], g("plume"), "plume", lift=1.05); p = q
    f.shift = 0
    f.limb((-23.6, 1.1, -13.2), (-13.4, .8, -15.2), .85, .7, g("brass"), "wand").ball((-24.6, 1.7, -13), (1.6, 1.6, 1.5), g("brass"), "knob", lift=1.3); return f

"""Potions and scrolls: known, and not known yet.

Not known: the glass is smoked, so no color shows. The bottle has a paper tag with a question mark. The scroll never has one, because the question mark is Identify's sign: it is covered in writing you can't read.

Potions. The SHAPE says what to do with it, before the name does:
  you DRINK it   clear glass, a neck and a cork. Each has an outline of its own
  you can THROW it   a jar or a ball, with no neck. Each is wrapped, tied or topped by the thing it does
Scrolls. Known: open on the floor, one big sign on the sheet. The ink says what kind of help it is.
Items also show in the bag, where there is no lamp, so their colors are only a little cooler than they should look.
"""
from figure import *
from cast import GLASS, CORK, PAPER, STRING, potion, scroll

IRON, CLAY, CLAY_D, ROPE, CLOTH, DARK = (116, 128, 148), (158, 112, 84), (104, 74, 60), (168, 146, 104), (186, 178, 160), (30, 28, 34)
mix = lambda c, k, w=255: tuple(min(255., q * (1 - k) + w * k) for q in c)


def _top(f, z, r=2.0, cork=True):
    """neck, lip, string, cork: the same on everything you drink"""
    f.limb((0, z, 0), (0, z + 3.4, 0), r + .3, r, GLASS, 'neck').rod((0, z + 3, 0), (0, z + 4.4, 0), r + .9, GLASS, 'lip', lift=1.15).rod((0, z + 1, 0), (0, z + 2, 0), r + .7, STRING, 'string')
    return f.rod((0, z + 4.2, 0), (0, z + 6.6, 0), r - .1, CORK, 'cork') if cork else f
def _shine(f, liquid, x, z, d, tall=2):
    for p in [(x, z - k, d) for k in range(tall)] + [(x + 1, z + .6, d)]: f.dot(p, mix(liquid, .55))
    return f

def healing(): return potion((158, 34, 36))                                    # the round red flask from the first look
def protection():
    """square and stout, an iron band round it"""
    q = (50, 92, 178); f = Fig(near=-4)
    f.box((-.6, 6.6, 0), (5.6, 6.6, 3.6), q, 'body', r=1.4).stamp((-.4, 6.6, -3.6), ['WWWWWWW', 'WWWWWWw', 'WWWWWWw', '.WWWWw.', '..WWw..', '...w...'], {'W': (178, 196, 214), 'w': (128, 146, 170)}, on=('body',))
    return _top(f, 12.4)
def speed():
    """tall and thin: nothing on it to slow it down"""
    q = (44, 168, 160); f = Fig(near=-3)
    f.limb((0, 3.2, 0), (0, 13.4, 0), 3.4, 2.4, q, 'body').rod((0, 0.2, 0), (0, 1.8, 0), 3.9, GLASS, 'foot')
    return _shine(_top(f, 14.4, 1.7), q, -1.6, 11.6, -2.6, 5)
def regeneration():
    """two bulbs, one growing out of the other"""
    q = (76, 148, 62); f = Fig(near=-5)
    f.ball((0, 5.0, 0), (6.0, 5.0, 5.2), q, 'low').ball((0, 11.8, 0), (4.0, 3.6, 3.6), q, 'high', lift=1.1).rod((0, 8.6, 0), (0, 9.6, 0), 3.6, GLASS, 'waist')
    return _shine(_shine(_top(f, 14.6, 1.7), q, -3.2, 7.0, -4.4), q, -2.0, 13.2, -3.0, 1)
def invisibility():
    """glass with nothing in it. The middle is a real hole, so the floor shows through"""
    f = Fig(near=-5); g = (150, 170, 184)
    f.ball((0, 6.4, 0), (6.4, 6.2, 5.6), g, 'body').rod((0, 10.6, 0), (0, 12.4, 0), (4.8, 3.2), GLASS, 'glass')
    f.stamp((0, 6.6, -4), ["..ooooo..", ".oWooooo.", "oWooooooo", "ooooooooo", "ooooooooo", "ooooooWoo", ".ooooWoo.", "..ooooo.."], {'o': None, 'W': (206, 222, 230)}, on=('body',))
    return _top(f, 12.2)
def heroism():
    """a cup for a winner: two handles, gold"""
    q = (212, 150, 44); f = Fig(near=-4)
    f.rod((0, .2, 0), (0, 1.8, 0), (4.2, 3.0), IRON, 'foot').limb((0, 5.4, 0), (0, 10.0, 0), 3.4, 5.4, q, 'body')
    for s in (-1, 1): f.limb((s * 5.2, 12.0, 0), (s * 8.4, 11.4, 0), 1.0, 1.0, GLASS, f'h{s}').limb((s * 8.4, 11.4, 0), (s * 7.6, 7.0, 0), 1.0, .9, GLASS, f'h{s}').limb((s * 7.6, 7.0, 0), (s * 4.4, 6.0, 0), .9, .8, GLASS, f'h{s}')
    return _shine(_top(f, 14.6, 2.2), q, -3.4, 11.8, -4.4, 3)
def antidote():
    """small, white as milk, with a sprig of leaf"""
    q = (206, 210, 188); f = Fig(near=-4); leaf = (84, 138, 66)
    f.limb((0, 4.4, 0), (0, 7.4, 0), 4.6, 4.2, q, 'body').rod((0, .2, 0), (0, 1.4, 0), 4.2, q, 'body')
    _top(f, 10.8, 1.8); f.limb((1.6, 13.6, -2), (5.4, 17.2, -2), .8, 1.7, leaf, 'leaf').limb((5.4, 17.2, -2), (7.4, 19.0, -2), 1.7, .4, leaf, 'leaf').limb((1.4, 13.0, -2), (6.2, 13.4, -2), .7, 1.4, leaf, 'leaf2', lift=.85)
    return f

def _jar(col=CLAY, w=6.4, h=9.5):
    """what you throw: fired clay, a wide mouth, a rope to swing it by"""
    f = Fig(near=-5); f.ball((0, h * .52, 0), (w, h * .54, w * .9), col, 'jar').rod((0, h * .88, 0), (0, h * 1.1, 0), w * .66, col, 'rim', lift=1.1)
    return f
def weakness():
    """a bottle that has wilted: its neck hangs over"""
    q = (196, 190, 62); f = Fig(near=-5)
    f.ball((-1.6, 5.0, 0), (6.4, 5.0, 5.4), q, 'body').limb((-1.6, 9.0, 0), (-.4, 13.2, 0), 2.6, 1.9, q, 'neck').limb((-.4, 13.2, 0), (4.4, 14.0, 0), 1.9, 1.8, q, 'neck').limb((4.4, 14.0, 0), (7.0, 9.6, 0), 1.8, 1.7, q, 'neck', lift=.95)
    f.rod((7.0, 10.2, 0), (7.6, 8.6, 0), 2.4, GLASS, 'lip', lift=1.1).rod((7.6, 8.4, 0), (8.2, 6.4, 0), 1.7, CORK, 'cork')
    return _shine(f, q, -5.0, 7.0, -4, 2)
def slowness():
    """an hourglass"""
    q = (112, 74, 146); f = Fig(near=-5); w = (128, 98, 70)
    f.rod((0, .2, 0), (0, 2.2, 0), 6.2, w, 'base').rod((0, 15.8, 0), (0, 17.8, 0), 6.2, w, 'lid', lift=1.1)
    f.limb((0, 5.0, 0), (0, 8.6, 0), 4.2, 1.6, q, 'low').limb((0, 13.0, 0), (0, 9.4, 0), 4.2, 1.6, GLASS, 'high').rod((0, 10.4, 0), (0, 12.6, 0), (2.0, 3.8), q, 'sand', lift=1.1)
    for s in (-1, 1): f.limb((s * 5.4, 2, 0), (s * 5.4, 16, 0), .75, .75, w, f'post{s}')
    return f
def blindness():
    """a black ball with a cloth tied over its eyes"""
    f = Fig(near=-5); f.ball((0, 6.6, 0), (6.8, 6.6, 6.0), (52, 48, 62), 'ball').rod((0, 5.8, 0), (0, 9.2, 0), 7.0, CLOTH, 'cloth')
    return f.limb((6.4, 7.6, -1), (9.6, 5.0, -1), 1.5, 1.0, CLOTH, 'end1').limb((6.4, 7.8, -.6), (10.2, 9.0, -.6), 1.4, .9, CLOTH, 'end2', lift=.85).ball((6.4, 7.6, -2), (1.7, 1.6, 1.4), CLOTH, 'knot', lift=1.15)
def paralysis():
    """a pale ball, bound so tight that it can't move"""
    f = Fig(near=-5); f.ball((0, 6.8, 0), (6.6, 6.8, 6.0), (124, 186, 214), 'ball')
    for x, z, u, v in ((-6.2, 9.6, 5.8, 3.4), (-5.8, 3.4, 6.2, 9.6)): f.limb((x, z, -3.4), (0, 6.6, -6.0), 1.0, 1.0, ROPE, f'r{z}').limb((0, 6.6, -6.0), (u, v, -3.4), 1.0, 1.0, ROPE, f'r{z}')
    f.rod((0, 12.0, 0), (0, 13.4, 0), 2.6, ROPE, 'top').ball((0, 6.6, -6.4), (2.0, 1.9, 1.0), ROPE, 'knot', lift=1.2)
    for s in (-1, 1): f.limb((s * .8, 13.4, 0), (s * 3.0, 16.6, 0), .9, .6, ROPE, f'e{s}')
    return f
def tar():
    """a clay pot, black running over its lip"""
    f = _jar((190, 146, 112)); k = (28, 25, 32); f.ball((0, 11.0, 0), (4.0, 1.5, 3.8), k, 'tar', lift=1.35)
    for x, l, r in ((-3.2, 5.0, 1.0), (.4, 7.4, 1.2), (3.4, 3.0, 1.0)): f.limb((x, 10.4, -4.4), (x * 1.15, l, -5.8), r, r * 1.15, k, f'drip{x}', lift=1.15)
    return f.limb((-2.6, 11.8, -3), (-.6, 12.2, -3), .6, .6, (120, 116, 130), 'gleam')
def root():
    """a pot that can't hold what grows in it"""
    f = _jar(); g, b = (86, 134, 60), (112, 82, 56)
    for i, (x, z, u, v) in enumerate(((-4.4, 10.4, -8.6, 4.4), (-2.0, 10.0, -4.4, 1.2), (3.6, 10.4, 7.4, 6.0), (7.4, 6.0, 9.6, 1.0), (1.2, 10.0, 2.4, 2.6))): f.limb((x, z, -3.6), (u, v, -5.2), 1.05, .75, b, f'root{i}')
    f.limb((0, 10.6, 0), (-1.0, 15.0, 0), 1.0, .8, g, 'stem').limb((-1.0, 14.6, 0), (-5.6, 17.6, 0), 1.0, 1.7, g, 'leaf1').limb((-.6, 14.6, 0), (4.4, 18.0, 0), 1.0, 1.7, g, 'leaf2', lift=1.1)
    return f
def sunburst():
    """a small sun, spiked all round"""
    q = (246, 206, 74); f = Fig(near=-5); f.ball((0, 9.0, 0), (6.2, 6.2, 5.6), q, 'sun', lift=1.05)
    for x, z in ((0, 1), (0, -1), (1, 0), (-1, 0), (.72, .72), (-.72, .72), (.72, -.72), (-.72, -.72)): f.limb((x * 6.0, 9 + z * 6.0, -.4), (x * 9.6, 9 + z * 8.8, -.4), 1.5, .6, (214, 160, 52), f'ray{x}{z}', lift=1.1)
    f.stamp((-.6, 9.6, -4), ["..WWW..", ".WWWWW.", ".WWWWW.", "..WWW.."], {'W': (255, 244, 190)})
    return f
def fire():
    """a clay jar with a lit rag in its mouth"""
    f = _jar(CLAY_D); f.limb((0, 9.6, 0), (.8, 13.4, 0), 1.9, 1.5, CLOTH, 'rag')
    f.stamp((.8, 17.2, 0), ["....o...", "...oo...", "..ooyo..", "..oyyoo.", ".ooyWyo.", ".oyWWyo.", ".ooWWyo.", "..oyyo.."], {'o': (226, 98, 36), 'y': (250, 178, 60), 'W': (255, 236, 160)})
    return f.box((0, 4.8, 0), (6.6, .9, 5.9), ROPE, 'cord', r=.5)

SMOKE, WAX, TAG = (58, 64, 92), (92, 92, 108), (206, 200, 178)
def _tag(f, p):
    """the same paper tag on everything you haven't worked out yet"""
    T = V(*TAG); return f.stamp(p, ["..s....", ".sTTTT.", "sTT..Tt", "sT.TT.t", "sTTT.Tt", "sTT.TTt", "sTTTTTt", "sTT.TTt", ".ttttt."], {'s': T * .62, 'T': T, 't': T * .78}).stamp(p, ["...", "...", ".kk.", "k..k", "..k.", ".k..", "....", ".k..", "..."], {'k': (52, 44, 54)})
def _smoked(f, z):
    """smoked glass that hides the color, and wax over the cork"""
    f.limb((0, z - .6, 0), (0, z + 2.6, 0), 2.6, 2.1, SMOKE, 'neck', lift=1.15).rod((0, z + 2.4, 0), (0, z + 3.6, 0), 3.0, GLASS, 'lip', lift=1.05).rod((0, z + 3.4, 0), (0, z + 5.8, 0), 2.3, WAX, 'wax', lift=1.1).limb((-1.4, z + 3.6, -2.4), (-1.6, z + 1.0, -2.8), .8, .9, WAX, 'wax')
    f.rod((0, z + .4, 0), (0, z + 1.3, 0), 2.9, STRING, 'string')
    return _tag(f, (4.6, z - 4.6, -4.6))
def unknown():
    """the one for every kind, if there is to be one"""
    f = Fig(near=-5); f.ball((0, 6.0, 0), (6.6, 6.0, 5.6), SMOKE, 'body')
    return _smoked(_shine(f, SMOKE, -3.4, 8.8, -4.4, 3), 11.6)
def unknown_tall():
    f = Fig(near=-4); f.limb((0, 4.0, 0), (0, 9.4, 0), 4.6, 4.4, SMOKE, 'body').rod((0, .2, 0), (0, 4, 0), 4.6, SMOKE, 'body')
    return _smoked(_shine(f, SMOKE, -2.6, 10.0, -3.6, 5), 13.4)
def unknown_handled():
    f = Fig(near=-5); f.ball((0, 5.4, 0), (6.0, 5.4, 5.2), SMOKE, 'body')
    for s in (-1, 1): f.limb((s * 2.4, 13.2, 0), (s * 6.4, 13.8, 0), 1.1, 1.1, GLASS, f'h{s}').limb((s * 6.4, 13.8, 0), (s * 7.6, 10.6, 0), 1.1, 1.0, GLASS, f'h{s}').limb((s * 7.6, 10.6, 0), (s * 5.2, 7.8, 0), 1.0, .9, GLASS, f'h{s}')
    return _smoked(_shine(f, SMOKE, -3.2, 7.8, -4.2, 2), 10.6)
UNKNOWN = dict(round=unknown, tall=unknown_tall, handled=unknown_handled)

DRINK = dict(healing=healing, protection=protection, speed=speed, regeneration=regeneration, invisibility=invisibility, heroism=heroism, antidote=antidote)
THROW = dict(weakness=weakness, slowness=slowness, blindness=blindness, paralysis=paralysis, tar=tar, root=root, sunburst=sunburst, fire=fire)


# ---- scrolls: open on the floor, leaning to the right as they go back, like the furniture. `flat_scroll` is the first way they were drawn
# The signs lean with the paper (Rafe, 2026-12-27). They are set here square, as if the sheet lay flat, and open_scroll moves each row with the sheet:
# only 3 px in all, so what is upright here gets clean steps and nothing smears. A line set by hand on the lean may be 1 px thin; a filled shape loses its character.
YOU, KNOW, MOVE, THEM = (44, 78, 146), (52, 108, 62), (112, 58, 140), (146, 50, 34)
SIGNS = {
 'shield': (YOU, "############# ##+++++###### ##+++++###### ##+++++###### ##+++++###### ##+++++###### .##++++#####. .##++++#####. ..##+++####.. ...##+####... .....###....."),
 'haste': (YOU, "###..###..... .###..###.... ..###..###... ...###..###.. ....###..###. .....###..### ....###..###. ...###..###.. ..###..###... .###..###.... ###..###....."),
 'invisibility': (YOU, "............## ..........##.. ...####.###... ..##.....#.... .##..###..##.. .##..####..##. .##..###..##.. ...#....###... ..##..####.... ###........... #............."),
 'enchant_armor': (YOU, "..##....##.. .####..####. ############ ############ ##.######.## ..########.. ..###++###.. ..##++++##.. ..##++++##.. ..###++###.. ..########.."),
 'enchant_weapon': (YOU, "......#...... .....###..... .#...###..... ###..###..#.. .#...###.###. .....###..#.. .....###..... .....###..... ..#########.. ......#...... ......#...... .....###....."),
 'identify': (KNOW, "..#######.. .#########. ###.....### ###.....### .......#### .....####.. ....###.... ....###.... ........... ....###.... ....###...."),
 'light': (KNOW, "#.....#.....# ##....#....## ............. ....#####.... ...#######... ##.#######.## ...#######... ....#####.... ............. ##....#....## #.....#.....#"),
 'magic_mapping': (KNOW, "############# ############# ##.........## ##.........## ##..#####..## ##..#####..## ##..##.....## ##..##.....## ##..######### ##..#########"),
 'detect_monsters': (KNOW, "##.........## ##.........## ###.......### .###########. .###########. .##..###..##. .##..###..##. .###########. ..#########.. ..##.###.##.. ..##..#..##.."),
 'teleport': (MOVE, "....#####.... ..#########.. .###.....###. ##.........## ##...###...## ##...###...## ##...###...## ##.........## .###.....###. ..#########.. ....#####...."),
 'blink': (MOVE, ".........#... .........#... ........###.. ......####### ........###.. .....#...#... ....###..#... .....#....... ............. ##........... ##..........."),
 'lightning': (THEM, ".....#####... ....#####.... ....####..... ...####...... ...########.. ..########... .....####.... .....###..... ....###...... ....##....... ...#........."),
 'earthquake': (THEM, "#####...##### ####...###### ###...####### ####...###### ######...#### #######...### #####...##### ####...###### #####...##### ######...#### #######..####"),
 'confusion': (THEM, ".......##.... .......####.. ############# ############# .......####.. .......##.... ....##....... ..####....... ############# ############# ..####....... ....##......."),
 'slow': (THEM, "...#####...... ..##...##..... .##.....##.... .#..###..#.#.# .#.#...#.#.#.# .#.#.#.#.#.### .#..##...#.### .##.....##.##. ..###########. ############## .############."),
 'glue': (THEM, "...#####..... ...#####..... ...#####..... ...######.... ...########## ...########## ...##..##..## ...##..##..## .############ ############# .###########."),
 'rage': (THEM, "##.........## ####.....#### .#####.#####. ..####.####.. ....##.##.... ............. ############# ##..##.##..## ##..##.##..## #############"),
 'yo_mama': (THEM, "..#########.. .#.........#. #.....###...# #.....###...# #.....##....# #.....##....# #...........# #.....##....# .#.........#. ..#########.. .###......... .#..........."),
 'disarm': (THEM, ".........### ........###. .......###.. ........##.. .....#...... .....##..... ##..###..... .#####...... ...###...... ..##.##..... ##....##.... .##........."),
 'fear': (THEM, "...#######... .###########. ##...###...## ##...###...## ##...###...## ############# .####...####. .###.....###. .###.....###. ..###...###.. ...#######..."),
 'silence': (THEM, ".###########. ##.........## #..##...##..# #...##.##...# #....###....# #....###....# #...##.##...# #..##...##..# ##.........## .###########. .###......... .#..........."),
 'raise_dead': (THEM, ".....##...... ..##.##.##... ..##.##.##.## ..##.##.##.## ..##.##.##.## ..########### ##.########## ############. ..#########.. ############# #############"),
 'dragon_fart': (THEM, "..##..##..##. .##..##..##.. ..##..##..##. ............. ....#####.... ..#########.. .###########. .##..###..##. .##..###..##. .###########. ..#########.."),
}
def flat_scroll(kind):
    """RGBA, 24 x 26: the sheet, curled at the top and the bottom, and its sign"""
    ink, rows = SIGNS[kind]; rows = rows.split(); P = V(*PAPER) * .88; W = 19; H = 21; a = np.zeros((26, 24, 4), np.uint8); x0, y0 = 2, 3
    def px(y, x, c): a[y0 + y, x0 + x] = (*np.clip(c, 0, 255), 255)
    for y in range(3, H - 3):
        for x in range(1, W - 1): px(y, x, P * (1.12 if x > 1 else .8) * (.7 if y == 3 else .97 if (x * 7 + y * 5) % 23 == 0 else 1.) * (.86 if x == W - 2 else 1.))
    for top in (0, H - 4):                                                                    # the two rolls, with the ink's color on their ends
        for y, t in enumerate((1.3, 1.12, .92, .66)):
            for x in range(W): px(top + y, x, V(*ink) * (1.25, 1.05, .9, .62)[y] if x in (0, W - 1) else P * t)
    h, w = len(rows), len(rows[0]); oy, ox = 4 + (13 - h + 1) // 2, (W - w) // 2
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch != '.': px(oy + y, ox + x, V(*ink) if ch == '#' else V(*ink) * .45 + P * .55)
    return a


LEAN = .38                                                                  # px to the right for each px up. The furniture's own slant is 1, and it smears the sheet
def open_scroll(kind, lean=LEAN, W=17, H=13):
    """RGBA, 32 x 28 (wider if it leans more): the sheet lies back over its far roll. Both rolls show their right end, as furniture shows its right side"""
    ink, rows = SIGNS[kind]; rows = rows.split(); P = V(*PAPER) * .88; K = V(*ink); h, w = len(rows), len(rows[0])
    off = lambda up: int(round(lean * up)); full = W + 3 + off(H + 3); C = max(32, full + 2); a = np.zeros((28, C, 4), np.uint8); x0 = (C - full) // 2
    def px(up, x, c): a[25 - up, x0 + x] = (*np.clip(c, 0, 255), 255)
    def roll(up, s):
        for k, t in enumerate((.6, .9, 1.12, 1.3)):
            for x in range(W + 1): px(up + k, s + x, P * t * (.8 if x == 0 else 1))
        for k, (n, t) in enumerate(((1, .6), (2, .9), (2, 1.05), (1, 1.25))):
            for e in range(n): px(up + k, s + W + 1 + e, K * t)
    roll(H + 2, off(H + 3)); oy = (H - h) // 2 + 3
    for up in range(3, H + 3):
        s = off(up)
        for x in range(1, W + 1): px(up, s + x, P * (1.12 if x > 1 else .86) * (.72 if up >= H + 1 else 1) * (.74 if x == W else 1))
        r = h - 1 - (up - oy)
        if 0 <= r < h:
            for x, ch in enumerate(rows[r]):
                if ch != '.': px(up, s + (W - w) // 2 + 1 + x, K if ch == '#' else K * .45 + P * .55)
    roll(0, 0)
    return a


# ---- a scroll you haven't worked out: writing nobody can read (Rafe, 2026-12-28). The ends are grey, because the ink's color would give away the kind
def _unread(rows):
    SIGNS['_'] = ((74, 68, 82), rows); a = open_scroll('_'); del SIGNS['_']; return a
def unknown_scroll():
    """the scroll as you will know it, but in writing you can't read. Once you can, the writing becomes the sign"""
    return _unread("##.#.###.#.## #.##.#.###.#. ............. ............. #.###.##.#... ###.#.#.##... ............. ............. ##.#.##.###.# #.###.#.#.##.")
def scroll_sealed():
    """the known scroll shut: its far roll has come down over the sheet, and one big seal holds it"""
    a = _unread('.'); off = lambda up: int(round(LEAN * up)); RIB = (64, 62, 84); S=["..LLLL...",".LRRRRRr.","LRRRRRRRr","LRRdddRRr","LRRdRdRRr","LRRdddRRr","RRRRRRRrr",".rRRRRrr.","..rrrr..."]
    for up in range(3,16):
        for q in (0,1,2):
            a[25-up,4+off(up)+7+q,:3]=np.clip(V(*RIB)*(1.35,1.1,.8)[q],0,255)
    for dy,row in enumerate(S):
        for i,ch in enumerate(row):
            if ch!='.': a[25-(13-dy),4+off(9)+4+i]=(*np.clip(V(*RIB)*{'L':1.9,'R':1.3,'r':.85,'d':.62}[ch],0,255),255)
    return a
def scroll_letter():
    """not a scroll at all: a letter folded up and sealed, on the same slant"""
    a = np.zeros((28, 32, 4), np.uint8); P = V(*PAPER) * .88; off = lambda up: int(round(LEAN * up)); W=21; H=15; x0=2
    def px(up,x,c): a[24-up,x0+x]=(*np.clip(c,0,255),255)
    for up in range(H):
        s=off(up)
        for x in range(W):
            t=1.04
            fl=min(x,W-1-x)*.62                                       # the flap comes down to a point in the middle
            if up>H-1-fl-1.6 and up<=H-1-fl-.4: t=.62
            elif up>H-1-fl-.4: t=1.2
            elif up<fl*.8-1.4: t=.94
            if x==0: t*=.84
            if x==W-1: t*=.7
            if up==0: t*=.62
            if up==H-1: t=1.34
            px(up,s+x,P*t)
    S=["..LLL...",".LRRRRr.","LRRddRRr","LRdRRdRr","LRdRRdRr","RRRddRRr",".rRRRrr.","..rrr..."]
    for dy,row in enumerate(S):
        for i,ch in enumerate(row):
            if ch!='.': px(10-dy,off(7)+7+i,V(126,44,52)*{'L':1.7,'R':1.15,'r':.8,'d':.6}[ch])
    return a
TRIED_SCROLL = dict(sealed=scroll_sealed, letter=scroll_letter)                  # the two he didn't pick

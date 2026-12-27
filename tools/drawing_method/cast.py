"""The first four: Sasha, an Unshriven orc, a potion and a scroll. Numbers only; figure.py draws them."""
from figure import *

def seen(tiles, **cols):
    """Colors as they should LOOK under the lamp, turned into the colors to draw. The lamp is orange, so a plain green comes out
    tan and a plain grey comes out brown. Sasha carries the lamp, so he is always 0 squares from it. A monster is judged at 1.5."""
    g = V(26, 26, 34) / 255 * 1.5 + V(255, 176, 102) / 255 * 1.6 * (1 - tiles / 6)              # the approved light: look/first_theme.json
    return {k: tuple(np.clip(V(*c) / g, 6, 235)) for k, c in cols.items()}


P = seen(0, hair=(52, 42, 38), skin=(172, 107, 70), linen=(218, 198, 162), leather=(122, 80, 52), leather_l=(154, 106, 70), breech=(122, 112, 100),
         boot=(100, 72, 52), brass=(244, 190, 82), steel=(170, 168, 162), strap=(52, 38, 30), buckle=(172, 138, 80), dark=(30, 20, 16))
HAIR, SKIN, LINEN, LEATHER, LEATHER_L, BREECH, BOOT, BRASS, STEEL, STRAP, BUCKLE, DARK = P.values()
Q = seen(1.5, orc=(94, 109, 74), orc_d=(78, 90, 62), iron=(112, 116, 120), hide=(84, 68, 54), hemp=(152, 128, 86), tusk=(214, 198, 158), timber=(116, 84, 54), strap=(48, 38, 32), dark=(22, 18, 18))
ORC, ORC_D, IRON, HIDE, HEMP, TUSK, TIMBER, OSTRAP, ODARK = Q.values()
# Small items also show in the bag, where there is no lamp, so they are only a little cooler than they should look.
GLASS, CORK, PAPER, INK, WAXR, STRING = (132, 158, 168), (118, 94, 66), (176, 172, 152), (104, 92, 76), (126, 44, 38), (138, 120, 86)

def sasha():
    """Small, forty-two, at rest. Weight on his right leg, the bad knee eased, head tilted. Brass wand at one hip, blade sheathed at the other."""
    f = Fig(near=-2.5)
    # legs: his right (our left) carries him, the other is eased out to the side and back
    f.limb((-2.6, 13, 1), (-2.9, 6.4, .5), 2.5, 2.1, BREECH, 'legR').limb((-2.9, 5.6, .5), (-3.0, 2.2, .5), 2.35, 1.95, BOOT, 'bootR')
    f.limb((-3.0, 1.4, .6), (-3.4, 1.2, -2.2), 1.7, 1.4, BOOT, 'bootR')
    f.limb((2.2, 13, 1.6), (3.7, 6.6, .8), 2.4, 2.0, BREECH, 'legL').limb((3.8, 5.8, 1.2), (4.3, 2.4, 2.6), 2.2, 1.85, BOOT, 'bootL')
    f.limb((4.3, 1.5, 2.8), (5.2, 1.2, .4), 1.6, 1.3, BOOT, 'bootL')
    # jerkin: narrow at the belt, a split skirt, shirt showing at the throat
    f.skirt(10.2, 14.2, 5.5, 4.1, .72, LEATHER, 'jerkin', x=-.2, d=1, split=1.8)
    f.limb((-.2, 14.6, 1), (0, 20.4, 1), 3.6, 4.7, LEATHER, 'jerkin', deep=.72)
    f.limb((-4.0, 21.2, 1), (4.0, 20.8, 1), 2.0, 2.0, LEATHER_L, 'yoke', deep=.95)
    f.box((-.2, 14.0, 1), (4.3, 1.0, 3.4), STRAP, 'belt').box((-.2, 14.0, -2.4), (1.0, 1.0, .6), BUCKLE, 'buckle', r=.2)
    f.limb((-3.8, 21.8, -3.2), (3.4, 15.2, -3.4), .7, .7, STRAP, 'strap').limb((-.1, 21.8, -2.0), (-.1, 15.8, -2.0), 1.9, 1.5, LINEN, 'shirt', deep=.7)
    # sleeves and hands: the left hand rests on the sheathed blade, the right hangs by the wand
    f.limb((-5.6, 20.6, 1), (-7.0, 16.4, .6), 2.1, 1.9, LINEN, 'armR').limb((-7.0, 16.2, .6), (-6.8, 12.8, -.8), 1.5, 1.25, SKIN, 'foreR').ball((-6.7, 11.4, -1.1), (1.5, 1.6, 1.4), SKIN, 'foreR')
    f.limb((5.5, 20.2, 1), (7.6, 16.2, .8), 2.1, 1.9, LINEN, 'armL').limb((7.6, 16.0, .8), (5.6, 13.9, -2.4), 1.5, 1.25, SKIN, 'foreL').ball((5.0, 13.6, -2.9), (1.6, 1.5, 1.3), SKIN, 'foreL')
    # the blade, sheathed, and Hollowmark
    f.limb((5.4, 13.2, -1.6), (8.2, 6.2, 2.4), 1.05, .7, STRAP, 'sheath').ball((8.1, 6.2, 2.4), (.9, .9, .9), STEEL, 'chape')
    f.limb((-4.0, 13.2, -3.0), (-3.4, 8.0, -2.8), .8, .6, BRASS, 'wand', lift=1.1).ball((-4.1, 14.6, -3.0), (1.3, 1.3, 1.2), BRASS, 'wand', lift=1.25)
    # head, tilted to his right
    f.limb((0, 21.6, 1), (-.2, 24, 1), 1.6, 1.5, SKIN, 'neck').limb((-2.4, 22.4, .4), (2.4, 22.2, .4), 1.0, 1.0, LINEN, 'collar')
    f.ball((-.5, 26.6, .2), (3.3, 3.7, 3.0), SKIN, 'head', lift=1.04)
    f.ball((-.7, 28.7, 1.7), (3.8, 2.9, 3.4), HAIR, 'hair').ball((-.3, 26.4, 2.8), (3.8, 3.4, 2.4), HAIR, 'hair').limb((2.4, 24.6, 2.8), (3.0, 21.4, 3.2), 1.3, .8, HAIR, 'hair')
    f.dot((-2.3, 26.6, .2), DARK).dot((.4, 26.3, .2), DARK)
    f.grip('main_hand', (-6.7, 11.4, -1.1)).grip('off_hand', (5.0, 13.6, -2.9)).grip('hip_wand', (-4.0, 14.6, -3)).grip('back', (0, 20, 4)).grip('head', (-.7, 30, 1))
    return f


def orc():
    """An Unshriven soldier who has stood here four hundred years. Planted, club grounded. The helm's shadow hides his eyes."""
    f = Fig(near=-5)
    for sx, g, dd in ((-1, 'R', 0), (1, 'L', 1.6)):
        f.limb((sx * 4.0, 12, 1 + dd), (sx * 5.2, 6.6, .4 + dd), 3.5, 3.0, HIDE, 'leg' + g).limb((sx * 5.2, 6.6, .4 + dd), (sx * 5.4, 2.4, .6 + dd), 2.8, 2.6, ORC_D, 'shin' + g)
        f.limb((sx * 5.4, 1.8, .8 + dd), (sx * 6.0, 1.4, -2.6 + dd), 2.2, 1.9, HIDE, 'foot' + g)
        for z in (4.2, 6.6): f.box((sx * 5.35, z, .5 + dd), (3.1, .6, 3.1), HEMP, 'bind' + g + str(z), lift=.92)
    f.skirt(7.2, 14, 7.6, 6.6, .66, HIDE, 'kilt', d=1.4)
    f.limb((0, 14, 1.4), (0, 22.6, 1.8), 6.6, 8.4, HIDE, 'body', deep=.66)
    f.box((0, 21.2, -3.6), (5.6, 3.4, 1.2), IRON, 'plate', lean=6).box((0, 13.6, 1.2), (7.1, 1.2, 5.0), OSTRAP, 'belt').box((0, 13.6, -4.2), (1.6, 1.5, .8), IRON, 'buckle')
    f.limb((-6.6, 25.4, -4.4), (6.6, 14.8, -4.6), .7, .7, OSTRAP, 'cord')
    # arms: his right grounds the club, his left hangs in a fist
    f.ball((-9.0, 24.6, 1.4), (4.4, 3.8, 4.2), IRON, 'capR').ball((9.2, 24.4, 2.2), (4.2, 3.6, 4.0), HIDE, 'capL')
    f.limb((-10.2, 23, 1.2), (-11.6, 17, .4), 3.1, 2.7, ORC, 'armR').limb((-11.6, 17, .4), (-10.8, 11.6, -2.2), 2.8, 2.3, ORC, 'armR')
    f.limb((10.2, 23, 2), (12.0, 17, 1.4), 3.1, 2.7, ORC, 'armL').limb((12.0, 17, 1.4), (11.4, 11.4, -.4), 2.8, 2.3, ORC, 'armL')
    f.box((11.7, 14, .6), (2.9, .7, 2.9), HEMP, 'wrapL')
    f.limb((-10.9, 15.6, -4.2), (-11.6, 7.4, -4.2), 1.2, 1.7, TIMBER, 'haft', lift=1.15).limb((-11.7, 7.0, -4.2), (-12.0, 2.9, -4.2), 2.7, 3.1, TIMBER, 'club', lift=1.25)
    f.rod((-11.8, 5.6, -4.2), (-11.8, 6.9, -4.2), 3.2, IRON, 'club1', lift=1.1)
    f.ball((-10.8, 11.6, -4.0), (2.5, 2.2, 2.3), ORC, 'fistR').ball((11.3, 9.8, -.6), (2.5, 2.5, 2.4), ORC, 'fistL')
    # head, sunk between the shoulders: helm, shadow, jaw, two tusks
    f.ball((0, 27.2, -1.6), (4.0, 4.0, 3.8), ORC, 'head').box((0, 25.6, -4.6), (2.9, 1.5, 1.2), ORC, 'jaw', r=.9)
    f.ball((0, 30.4, -1.2), (4.7, 4.0, 4.6), IRON, 'helm').rod((0, 28.7, -1.4), (0, 30.2, -1.4), 4.9, IRON, 'brim', lift=1.12)
    f.limb((-2.7, 27.8, -4.9), (2.7, 27.8, -4.9), 1.3, 1.3, ODARK, 'shadow')
    f.limb((-2.6, 25.4, -5.6), (-2.9, 27.4, -5.9), .75, .4, TUSK, 'tusk').limb((2.6, 25.4, -5.6), (2.9, 27.4, -5.9), .75, .4, TUSK, 'tusk')
    f.grip('main_hand', (-10.8, 11.6, -4)).grip('off_hand', (11.3, 9.8, -.6)).grip('back', (0, 22, 7)).grip('head', (0, 34, -1))
    return f


def potion(liquid=(150, 34, 34)):
    """A round flask, corked. The liquid says which kind; the glass, the cork and the string are the same on all of them."""
    f = Fig(near=-5)
    f.ball((0, 6.0, 0), (6.4, 6.0, 5.6), liquid, 'body').limb((0, 11, 0), (0, 14.6, 0), 2.3, 2.0, GLASS, 'neck')
    f.rod((0, 9.6, 0), (0, 11.6, 0), (5.0, 3.4), GLASS, 'glass')
    f.rod((0, 14.2, 0), (0, 15.6, 0), 2.9, GLASS, 'lip', lift=1.15).rod((0, 15.4, 0), (0, 18.0, 0), 1.9, CORK, 'cork').rod((0, 12.2, 0), (0, 13.2, 0), 2.7, STRING, 'string')
    for p in ((-3.0, 8.0, -4.4), (-3.0, 7.0, -4.6), (-2.0, 8.6, -4.6)): f.dot(p, tuple(min(255, q * .5 + 120) for q in liquid))
    return f


def scroll(seal=WAXR):
    """Rolled, lying on the floor, its right end toward us as the furniture's sides are. A ribbon and a wax seal."""
    f = Fig(near=-3.5)
    f.rod((-9, 3.8, 0), (8, 3.8, 0), 3.8, PAPER, 'roll', flat=True).rod((-9.8, 3.8, 0), (-8.6, 3.8, 0), 4.2, PAPER, 'endL', lift=1.12, flat=True).rod((7.2, 3.8, 0), (8.6, 3.8, 0), 4.2, PAPER, 'endR', lift=1.12, flat=True)
    f.rod((-1.6, 3.8, 0), (1.2, 3.8, 0), 4.15, seal, 'ribbon', flat=True).ball((-.2, 3.6, -4.0), (2.0, 2.0, 1.0), seal, 'seal', lift=1.2, flat=True)
    f.box((-.6, 2.6, -3.7), (7.6, .45, .5), INK, 'edge', r=.2)                                 # the loose edge of the sheet
    return f


if __name__ == "__main__":
    import sys
    from PIL import Image
    out = Image.new("RGB", (4 * 40 * 9, 44 * 9 + 24 * 9), (120, 96, 72)); i = 0
    for K in (0, SLIM):
        for fn in (sasha, orc):
            im = Image.fromarray(fn().draw(40, 44, K=K)).resize((40 * 9, 44 * 9), 0); out.paste(im, (i * 40 * 9, 0), im); i += 1
    i = 0
    for K in (0, SLIM):
        for fn in (potion, scroll):
            im = Image.fromarray(fn().draw(32, 24, K=K)).resize((32 * 9, 24 * 9), 0); out.paste(im, (i * 40 * 9, 44 * 9), im); i += 1
    out.save(sys.argv[1])

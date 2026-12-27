"""Sasha, a potion and a scroll. Numbers only; figure.py draws them."""
from figure import *

def seen(tiles, **cols):
    """Colors as they should LOOK under the lamp, turned into the colors to draw. The lamp is orange, so a plain green comes out
    tan and a plain grey comes out brown. Sasha carries the lamp, so he is always 0 squares from it. A monster is judged at 1.5."""
    g = V(26, 26, 34) / 255 * 1.5 + V(255, 176, 102) / 255 * 1.6 * (1 - tiles / 6)              # the approved light: look/first_theme.json
    return {k: tuple(np.clip(V(*c) / g, 6, 235)) for k, c in cols.items()}


# Small items also show in the bag, where there is no lamp, so they are only a little cooler than they should look.
GLASS, CORK, PAPER, INK, WAXR, STRING = (132, 158, 168), (118, 94, 66), (176, 172, 152), (104, 92, 76), (126, 44, 38), (138, 120, 86)

COATS = {'red': (132, 54, 46), 'dark': (58, 50, 56), 'shirt': (122, 80, 52)}


def sasha(coat='red'):
    """Small, forty-two, at rest: weight on his right leg, the bad knee eased, head tilted. Hollowmark, brass, at one hip, a short
    blade sheathed at the other. Few, big, calm shapes, and one color that no monster wears: a faded red coat.
    'dark' (a dark coat) and 'shirt' (no coat) are the runners-up."""
    P = seen(0, coat=COATS[coat], hair=(44, 34, 32), skin=(178, 110, 70), linen=(226, 206, 168), trouser=(92, 80, 70), boot=(66, 48, 38), brass=(255, 204, 92), strap=(48, 34, 28), dark=(28, 18, 16))
    g = P.__getitem__; f = Fig(near=-2.5, lip=1.25)
    for (hip,knee,ankle,toe,n) in (((-2.5,13,1),(-2.9,7,.5),(-3.1,2.4,.5),(-3.6,1.4,-2.3),'R'),((2.2,13,1.6),(3.6,7,.8),(4.2,2.6,2.4),(5.0,1.4,.2),'L')):
        f.limb(hip,knee,2.6,2.3,g('trouser'),'leg'+n).limb((knee[0],knee[1]-.6,knee[2]),ankle,2.5,2.2,g('boot'),'boot'+n).limb((ankle[0],1.7,ankle[2]),toe,1.9,1.6,g('boot'),'boot'+n)
    if coat == 'shirt':
        f.limb((-.2,13.8,1),(0,20.4,1),3.9,4.9,g('linen'),'shirt',deep=.74).limb((-4,20.8,1),(4,20.4,1),2.2,2.2,g('linen'),'shirt',deep=.95)
        f.box((-.2,13.4,1),(4.5,1.2,3.6),g('coat'),'belt'); sl=g('linen')
    else:
        f.skirt(7.6,15,6.6,4.6,.66,g('coat'),'coat',x=-.1,d=1.6,split=2.6).limb((-.2,14.4,1.2),(0,20.4,1.2),4.4,5.0,g('coat'),'coat',deep=.72).limb((-4.1,20.9,1.2),(4.1,20.5,1.2),2.3,2.3,g('coat'),'coat',deep=.95)
        f.limb((-.2,21.4,-1.9),(-.2,16.4,-1.9),1.7,.9,g('linen'),'shirt',deep=.7).box((-.2,13.8,1),(4.7,1.0,3.7),g('strap'),'belt'); sl=g('coat')
    f.limb((-5.6,20.2,1),(-7.2,15.8,.4),2.4,2.1,sl,'armR').limb((-7.2,15.6,.4),(-7.0,13.4,-.6),1.9,1.7,sl,'armR').ball((-6.9,11.4,-1),(1.8,1.9,1.6),g('skin'),'handR')
    f.limb((5.5,19.8,1),(7.7,15.8,.8),2.4,2.1,sl,'armL').limb((7.7,15.6,.8),(6.2,13.8,-1.8),1.9,1.6,sl,'armL').ball((5.0,13.2,-3),(1.9,1.7,1.5),g('skin'),'handL')
    f.limb((5.8,12.6,-1.4),(8.4,6.0,2.2),1.1,.8,g('strap'),'sheath')
    f.limb((-3.6,13.4,-3.6),(-3.1,7.4,-3.4),1.0,.8,g('brass'),'wand').ball((-3.7,14.8,-3.6),(1.5,1.5,1.4),g('brass'),'wand',lift=1.2)
    f.limb((0,21.4,1),(-.2,24,1),1.8,1.7,g('skin'),'neck',lift=.86)
    f.ball((-.5,26.8,0),(3.8,4.1,3.4),g('skin'),'head',lift=1.05).ball((-.6,29.4,1.6),(4.4,3.0,3.8),g('hair'),'hair').ball((-.2,26.8,3.0),(4.5,3.9,2.6),g('hair'),'hair')
    f.dot((-2.5,26.6,0),g('dark')).dot((.5,26.3,0),g('dark'))
    f.grip('main_hand', (-6.9, 11.4, -1)).grip('off_hand', (5, 13.2, -3)).grip('hip_wand', (-3.7, 14.8, -3.6)).grip('back', (0, 20, 4)).grip('head', (-.6, 31, 1))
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

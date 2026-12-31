"""The main screen's own things: the satchel, the boots, the spirit, the keys, the map and the letter. Drawn like the items (figure.py), 32 x 32.

A button is the thing itself: the satchel is the bag, the boots go and look round, the keys are the warden's own menu. Nothing here is lit by the lamp.
    python3 tools/drawing_method/ui_icons.py            writes src/Presentation/assets/ui/icons/*.png
"""
import os, sys
import numpy as np
from figure import Fig, V
from gear import Gear, HIDE, HIDE_D, CORD, BRASS, IRON, STEEL, BONE
from items import mix, PAPER, STRING
from PIL import Image

GHOST, GHOST_D, WAX, INK = (150, 176, 214), (104, 122, 176), (148, 44, 40), (70, 60, 66)

def satchel():
    f = Fig(near=-5); q = (150, 104, 66); d = (112, 76, 50)
    f.box((0, 7.2, 0), (9.2, 7.0, 4.2), q, 'body', r=2.2).box((0, 11.0, -3.6), (9.6, 4.4, 1.4), d, 'flap', r=1.4, lift=1.12)
    f.box((-4.6, 8.0, -5.2), (.95, 4.2, .5), CORD, 'strapL', r=.3).box((4.6, 8.0, -5.2), (.95, 4.2, .5), CORD, 'strapR', r=.3)
    f.box((-4.6, 6.4, -5.9), (1.5, 1.3, .5), BRASS, 'bL', r=.3, lift=1.1).box((4.6, 6.4, -5.9), (1.5, 1.3, .5), BRASS, 'bR', r=.3, lift=1.1)
    f.limb((-7.4, 13.6, 0), (-4.6, 19.6, 0), 1.1, 1.0, CORD, 'loop').limb((-4.6, 19.6, 0), (4.6, 19.6, 0), 1.0, 1.0, CORD, 'loop').limb((4.6, 19.6, 0), (7.4, 13.6, 0), 1.0, 1.1, CORD, 'loop')
    return f
def boots():
    """walking boots, one a step ahead: go and look"""
    f = Fig(near=-6)
    for x, z, d, n, l in ((3.6, 3.4, 5, 'far', .82), (-4.4, 0, -3, 'near', 1.05)):
        q = (140, 96, 62)
        f.limb((x - 1.4, z + 4.4, d), (x - 1.8, z + 13.0, d), 3.1, 3.6, q, n, lift=l).limb((x - 1.0, z + 2.6, d), (x + 5.4, z + 2.4, d), 2.7, 2.3, q, n, lift=l)
        f.rod((x - 1.8, z + 12.0, d), (x - 1.8, z + 14.6, d), 4.2, (176, 136, 92), n + 'cuff', lift=l).box((x + 1.8, z + .7, d), (6.6, .8, 2.4), HIDE_D, n + 'sole', r=.4)
        f.limb((x - 4.4, z + 6.4, d - 2.6), (x + 1.6, z + 5.6, d - 2.6), .8, .8, BRASS, n + 'buckle', lift=l)
    return f
def spirit():
    """Sasha's spirit, leaving: an open hand of smoke"""
    f = Fig(near=-3, lip=1.3); q = GHOST
    f.limb((-1.0, 6.5, 0), (-.4, 11.6, 0), 3.9, 5.0, q, 'palm', deep=.6)
    for a, b, c, r in (((-4.6, 12.6, 0), (-6.6, 17.6, 0), (-7.4, 20.8, 0), 1.5), ((-1.8, 14.4, 0), (-2.4, 20.2, 0), (-2.4, 24.2, 0), 1.55), ((1.4, 14.4, 0), (2.4, 19.8, 0), (3.0, 23.6, 0), 1.5), ((4.0, 12.8, 0), (6.4, 17.0, 0), (7.8, 20.0, 0), 1.35)):
        f.limb(a, b, r, r * .95, q, f'f{a[0]}').limb(b, c, r * .95, r * .7, q, f'f{a[0]}', lift=1.1)
    f.limb((4.0, 8.8, -1), (8.0, 11.6, -1), 1.7, 1.4, q, 'thumb').limb((8.0, 11.6, -1), (9.6, 14.4, -1), 1.4, .9, q, 'thumb', lift=1.1)
    f.limb((-1.2, 5.6, 0), (1.8, 2.6, 0), 3.4, 2.4, GHOST_D, 'wrist', deep=.6).limb((1.8, 2.6, 0), (-1.6, .4, 0), 2.2, .8, GHOST_D, 'tail', deep=.6, lift=.8)
    return f
def keys():
    """the warden's ring, two keys on it"""
    f = Fig(near=-3); n = 18; R = 5.2; cx, cz = -1.4, 19.0
    p = [(cx + R * np.cos(t), cz + R * np.sin(t), 0) for t in np.linspace(0, 2 * np.pi, n + 1)]
    for i in range(n): f.limb(p[i], p[i + 1], 1.0, 1.0, IRON, 'ring', lift=1.25)
    for (x, z), (u, v), q, g in (((-3.4, 14.6), (-6.6, 2.6), BRASS, 'a'), ((1.4, 14.8), (6.0, 3.6), STEEL, 'b')):
        w = V(u - x, v - z); w /= np.hypot(*w); s = V(-w[1], w[0]) * (1 if g == 'b' else -1)
        f.ball((x, z, -1.5), (2.4, 2.4, 1.6), q, g, lift=1.08).limb((x, z, -1.5), (u, v, -1.5), 1.1, 1.0, q, g)
        for k, l in ((.4, 3.8), (3.6, 3.0)): a = V(u, v) - w * k; b = a + s * l; f.limb((*a, -1.5), (*b, -1.5), .95, .85, q, g)
    return f
def chart():
    """the floor as far as it has been walked, folded in three"""
    a = np.zeros((32, 32, 4), np.uint8); P = V(*PAPER) * 1.12; W, H, x0, y0 = 26, 19, 3, 7
    rows = ["..........................", "..####....................", "..#..#.......#####........", "..#..#########...#........", "..#..............#........", "..#..#####.###...#........", "..####...#.#.#...#........", ".........#.#.#####........", ".........#.#...#..........", "......####.##..####...r.r.", "......#.....#.....#....r..", "......#.....#######...r.r.", "......#.....#.............", "......#######.............", ".........................."]
    for y in range(H):
        for x in range(W):
            fold = x // 9; dy = (x % 9 if fold % 2 == 0 else 8 - x % 9) // 3; t = (1.06, .84, 1.0)[min(2, fold)] * (.72 if y == H - 1 else 1.14 if y == 0 else 1)
            c = P * t; r = rows[y - 2][x] if 2 <= y < 2 + len(rows) else '.'
            if r == '#': c = V(*INK) * (1.15 if fold != 1 else 1)
            if r == 'r': c = V(*WAX) * 1.15
            a[y0 + y - 1 + dy, x0 + x] = (*np.clip(c, 0, 255), 255)
    return a
def letter():
    """what has been said, folded and sealed"""
    from items import scroll_letter
    b = scroll_letter(); a = np.zeros((32, 32, 4), np.uint8); a[2:30] = b[:, :32]; return a

def steps():
    """a stair going down, away from whoever stands before it, into the dark"""
    a = np.zeros((32, 32, 4), np.uint8); S = V(152, 136, 112)
    def put(x0, x1, y0, y1, c): a[y0:y1, x0:x1] = (*np.clip(c, 0, 255).astype(int), 255)
    put(3, 29, 4, 30, S * .52); put(3, 29, 28, 30, S * .4); put(3, 5, 4, 28, S * .8); put(27, 29, 4, 28, S * .62); put(3, 29, 4, 6, S * .7)
    put(5, 27, 6, 28, S * .07)
    for i, (y, h) in enumerate(((24, 4), (19, 4), (15, 3), (11, 3), (8, 2))):
        t = (1.12, .84, .58, .36, .2)[i]; put(5 + i, 27 - i, y, y + h, S * t); put(5 + i, 27 - i, y, y + 1, S * t * 1.28)
        put(5 + i, 27 - i, y + h - 1, y + h, S * t * .72)
    for x, y, i in ((11, 25, 0), (20, 26, 0), (16, 20, 1), (9, 21, 1), (19, 16, 2)): a[y, x, :3] = (a[y, x, :3] * .78).astype(int)
    return a

ICONS = dict(satchel=satchel, boots=boots, spirit=spirit, keys=keys, chart=chart, letter=letter, steps=steps)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'src', 'Presentation', 'assets', 'ui', 'icons')

def draw(name):
    f = ICONS[name]()
    return f if isinstance(f, np.ndarray) else f.draw(32, 32, foot=3)

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for n in ICONS: Image.fromarray(draw(n)).save(os.path.join(OUT, n + '.png'), optimize=True)

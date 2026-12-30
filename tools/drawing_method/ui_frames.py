"""The main screen's frames: the stone a button is cut from, the trough his health runs in, the ring round his picture, the brackets on what is
in his hand and the edge of a speech. The stone has the walls' own colours. Each is stretched from its middle, so its corners stay as drawn.
    python3 tools/drawing_method/ui_frames.py           writes src/Presentation/assets/ui/frames/*.png
"""
import os
import numpy as np
from PIL import Image

INK, STONE_D, STONE, STONE_L, STONE_H = (16, 14, 12), (40, 38, 33), (62, 59, 50), (90, 86, 72), (122, 116, 96)
BRASS_D, BRASS, BRASS_H = (84, 56, 28), (176, 128, 60), (236, 200, 118)
rng = np.random.default_rng(11)

def pic(w, h): return np.zeros((h, w, 4), np.uint8)
def put(a, x, y, c, al=255): a[y, x] = (*c, al)
def box(a, x0, y0, x1, y1, c, al=255): a[y0:y1, x0:x1] = (*c, al)
def corners(a, n=1):
    h, w = a.shape[:2]
    for i in range(n):
        for j in range(n - i): a[i, j] = a[i, w - 1 - j] = a[h - 1 - i, j] = a[h - 1 - i, w - 1 - j] = 0

def slab(down=False, hot=False):
    """a block of the wall with its top edge worn light"""
    w = h = 32; a = pic(w, h)
    box(a, 0, 0, w, h, INK); box(a, 1, 1, w - 1, h - 1, STONE_D if down else STONE)
    if down: box(a, 1, 1, w - 1, 3, INK); box(a, 1, h - 2, w - 1, h - 1, STONE)
    else:
        box(a, 1, 1, w - 1, 2, STONE_H); box(a, 1, 2, w - 1, 3, STONE_L); box(a, 1, 1, 2, h - 3, STONE_L)
        box(a, 1, h - 4, w - 1, h - 1, STONE_D); box(a, w - 2, 2, w - 1, h - 3, STONE_D)
        # chips on the worn edge and a few pits, all within the corners that are never stretched
        for x, y, c in ((5, 1, STONE), (6, 1, STONE), (w - 7, 1, STONE), (3, h - 5, STONE_D), (4, h - 5, STONE_D), (w - 5, 4, STONE_L), (4, 6, STONE_D), (w - 6, h - 7, STONE_L)): put(a, x, y, c)
    if hot:
        for x0, y0, x1, y1 in ((1, 1, w - 1, 2), (1, h - 2, w - 1, h - 1), (1, 1, 2, h - 1), (w - 2, 1, w - 1, h - 1)): box(a, x0, y0, x1, y1, BRASS)
        box(a, 2, 1, w - 2, 2, BRASS_H); box(a, 1, h - 2, w - 1, h - 1, BRASS_D)
    corners(a); return a

def trough():
    """brass ends, dark inside"""
    w, h = 24, 12; a = pic(w, h)
    box(a, 0, 1, w, h - 1, INK); box(a, 2, 0, w - 2, h, INK)
    box(a, 1, 2, 4, h - 2, BRASS); box(a, w - 4, 2, w - 1, h - 2, BRASS); box(a, 1, 2, 4, 3, BRASS_H); box(a, w - 4, 2, w - 1, 3, BRASS_H)
    box(a, 1, h - 3, 4, h - 2, BRASS_D); box(a, w - 4, h - 3, w - 1, h - 2, BRASS_D)
    box(a, 4, 1, w - 4, 2, BRASS_D); box(a, 4, h - 2, w - 4, h - 1, BRASS_D); box(a, 4, 2, w - 4, h - 2, (30, 14, 14))
    return a

def ring():
    """round, 44 across, for his picture; the middle is dark and see-through nowhere"""
    n = 44; a = pic(n, n); c = (n - 1) / 2
    for y in range(n):
        for x in range(n):
            d = ((x - c) ** 2 + (y - c) ** 2) ** .5; up = (c - y + (c - x) * .5) / n
            if d > 21.6: continue
            if d > 20.4: put(a, x, y, INK)
            elif d > 17.6: put(a, x, y, BRASS_H if up > .28 and d > 18.6 else BRASS if up > -.12 else BRASS_D)
            elif d > 16.6: put(a, x, y, INK)
            else: put(a, x, y, (46, 40, 52) if d < 12 + 3 * up else (34, 30, 40))
    return a

def bracket():
    """four brass corners"""
    n = 24; a = pic(n, n)
    for fx in (0, 1):
        for fy in (0, 1):
            for i in range(7):
                for k, c in ((0, INK), (1, BRASS_H if not fy else BRASS), (2, BRASS_D), ):
                    for x, y in ((i, k), (k, i)):
                        if k == 0 or i >= 1: put(a, n - 1 - x if fx else x, n - 1 - y if fy else y, c if not (i == 6 and k) else INK)
    return a

def speech(edge):
    """a dark leaf with a thin edge"""
    n = 16; a = pic(n, n); box(a, 0, 0, n, n, INK, 235); box(a, 1, 1, n - 1, n - 1, edge); box(a, 2, 2, n - 2, n - 2, (24, 19, 30), 240); corners(a, 2)
    for x, y in ((2, 2), (n - 3, 2), (2, n - 3), (n - 3, n - 3)): put(a, x, y, edge)
    return a
def tail(edge):
    a = pic(9, 7)
    for y in range(7):
        for x in range(y // 2 + (y > 0), 8 - (y + 1) // 2):
            put(a, x, y, (24, 19, 30), 240)
        l, r = y // 2, 8 - y // 2
        put(a, l, y, edge); put(a, r, y, edge)
    return a

def lintel():
    """the carved beam over a door: health runs in its groove"""
    w, h = 64, 22; a = pic(w, h)
    box(a, 2, 0, w - 2, h, INK); box(a, 0, 4, w, h - 4, INK)
    box(a, 3, 1, w - 3, h - 1, STONE); box(a, 1, 5, 3, h - 5, STONE_L); box(a, w - 3, 5, w - 1, h - 5, STONE_D)
    box(a, 3, 1, w - 3, 2, STONE_H); box(a, 3, 2, w - 3, 3, STONE_L); box(a, 3, h - 3, w - 3, h - 1, STONE_D)
    box(a, 14, 6, w - 14, h - 6, INK); box(a, 15, 7, w - 15, h - 7, (30, 14, 14)); box(a, 14, h - 6, w - 14, h - 5, STONE_L)
    for cx in (8, w - 9):      # a rosette at each end
        for y in range(h):
            for x in range(w):
                d = ((x - cx) ** 2 + (y - (h - 1) / 2) ** 2) ** .5
                if d < 4.6: put(a, x, y, BRASS_D if d > 3.6 else BRASS_H if (x + y - cx) < h / 2 - 2 else BRASS)
        put(a, cx, h // 2, INK); put(a, cx, h // 2 - 1, INK)
    return a

ALL = dict(slab=slab(), slab_down=slab(True), slab_hot=slab(hot=True), trough=trough(), ring=ring(), bracket=bracket(), speech=speech((176, 144, 208)), speech_tail=tail((176, 144, 208)), speech_his=speech((196, 150, 78)), speech_his_tail=tail((196, 150, 78)), lintel=lintel())
if __name__ == '__main__':
    out = os.path.join(os.path.dirname(__file__), '../../src/Presentation/assets/ui/frames'); os.makedirs(out, exist_ok=True)
    for k, a in ALL.items(): Image.fromarray(a).save(f'{out}/{k}.png')
    sheet = Image.new('RGB', (900, 220), (30, 28, 26)); x = 8
    for k, a in ALL.items(): i = Image.fromarray(a); i = i.resize((i.width * 3, i.height * 3), 0); sheet.paste(i, (x, 10), i); x += i.width + 10
    if os.environ.get('SHEET'): sheet.save(os.environ['SHEET'])

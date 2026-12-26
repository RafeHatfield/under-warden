"""Colors and small helpers every template shares."""
import objects as ob
from oblique import *

R = ob.R
# Aged wood, less orange than the stand-ins': the lamp adds the warmth. Section 11, "Wood color".
OAK, OAK_D, GREY_W, PALE_W = (104, 88, 62), (72, 60, 44), (98, 92, 78), (124, 106, 76)
STEEL, STEEL_L, HEMP, END = (58, 58, 60), (112, 112, 112), (142, 124, 88), (138, 118, 84)
BRASS_O, BRASS_D, WAX_O, BLADE, BLADE_D = (138, 114, 66), (92, 74, 42), (178, 168, 138), (150, 152, 152), (96, 98, 102)
ROCK, ROCK_D, RED, BONE_O = (118, 113, 100), (92, 88, 78), (108, 42, 36), (166, 156, 128)
DARK_IN, GOLD, GOLD_L, BURLAP, IRON_D, EMBER = (30, 25, 21), (164, 128, 56), (214, 178, 92), (128, 110, 80), (52, 50, 50), (176, 74, 34)
S4 = dict(l=(146, 141, 126), m=(118, 113, 100), d=(88, 84, 74), k=(46, 44, 40), s=(164, 160, 146))                  # carved stone, lit to dark


def planks(w, h, col, seams, kind="woodh"):
    """A front of horizontal boards: a dark line at each seam row, a light one under it."""
    a = R(w, h, col, kind)
    for y in seams:
        a[y, :, :3] *= .5
        if y + 1 < h: a[y + 1, :, :3] *= 1.12
    return a


def strap(a, x, w=3, col=STEEL):
    """An iron band down a front, with a rivet near each end."""
    a[:, x:x + w, :3] = col
    a[:, x, :3] = np.array(col) * 1.35; a[:, x + w - 1, :3] = np.array(col) * .7
    for y in (1, a.shape[0] - 2): a[y, x + 1, :3] = STEEL_L
    return a


def shape(rows, key, k=None):
    """A small front drawn as text: one letter per pixel, '.' is air, key gives each letter its color."""
    a = np.zeros((len(rows), max(map(len, rows)), 4))
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c in key: a[y, x, :3] = key[c]; a[y, x, 3] = 255
    if k: n = fill(a.shape[1], a.shape[0], (100, 100, 100), k); a[..., :3] *= n[..., :3] / 100
    return a


def lines(o, x, z, h, d, D, w, along=(), across=(), k=.6):
    """Seams on the top of a part already laid down: `along` runs back with the slant from these columns of the front,
    `across` runs left to right at these steps back."""
    X, Y, t = M + x + rn(K * d), o.g - z - h - rn(K * d), rn(K * D)
    for j in range(1, t + 1):
        for xx in range(w):
            if (xx in along or j in across) and o.cls[Y - j, X + xx + j] == 2: o.rgb[Y - j, X + xx + j] *= k

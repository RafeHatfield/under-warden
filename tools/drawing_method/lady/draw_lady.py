#!/usr/bin/env python3
"""The Lady of the Long Hour in Sasha's vines: two rough sketches, drawn in code. No generator.

    python3 draw_lady.py OUTDIR

One drawn dot is 3 screen px, the same as the game's own windows and letters (Ink.Dot). The canvas is 250 x 542 dots, tall
enough for the long phones; an iPhone SE shows the lower 445 rows. Everything in the vineyard is painted as palette
numbers, and the light is only a choice of palette, so her shadow is the same vines under the `shade` palette.
Layers per sketch: vineyard (nobody in it), shadow, lady.
"""
import sys, math, random
import numpy as np
from PIL import Image, ImageDraw

W, H, TOP = 250, 542, 97          # TOP: rows above what an SE shows. All y below are counted from the SE's top edge.
OUT = sys.argv[1] if len(sys.argv) > 1 else "."

def rgb(h): return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

# ---------------------------------------------------------------- palette numbers
SKY, HILL, GRD, GRF, LEN, LEF, WOOD, WALL, MISC = 1, 20, 30, 40, 50, 60, 70, 80, 90
BAYER = np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]]) / 16.0

class Canvas:
    def __init__(s): s.a = np.zeros((H, W), int)
    def put(s, x, y, v):
        x, y = int(x), int(y) + TOP
        if 0 <= x < W and 0 <= y < H: s.a[y, x] = v
    def get(s, x, y):
        x, y = int(x), int(y) + TOP
        return s.a[y, x] if 0 <= x < W and 0 <= y < H else 0
    def poly(s, pts, v):
        m = mask(pts); s.a[m] = v
    def line(s, x0, y0, x1, y1, v, w=1):
        n = int(max(abs(x1-x0), abs(y1-y0))) + 1
        for i in range(n + 1):
            t = i / n
            for k in range(w): s.put(round(x0+(x1-x0)*t) + k, round(y0+(y1-y0)*t), v)

def mask(pts, ss=4):
    im = Image.new("L", (W*ss, H*ss), 0)
    ImageDraw.Draw(im).polygon([(x*ss, (y+TOP)*ss) for x, y in pts], fill=255)
    return np.asarray(im.resize((W, H), Image.BOX)) > 127

def curve(pts, n=10):
    """Catmull-Rom through the points (open)."""
    p = [pts[0]] + list(pts) + [pts[-1]]; out = []
    for i in range(1, len(p)-2):
        for k in range(n):
            t = k / n
            out.append(tuple(.5*((2*p[i][j]) + (-p[i-1][j]+p[i+1][j])*t + (2*p[i-1][j]-5*p[i][j]+4*p[i+1][j]-p[i+2][j])*t*t
                       + (-p[i-1][j]+3*p[i][j]-3*p[i+1][j]+p[i+2][j])*t**3) for j in (0, 1)))
    return out + [pts[-1]]

class Noise:
    def __init__(s, seed): s.r = np.random.default_rng(seed).random((64, 64))
    def __call__(s, x, y):
        xi, yi = math.floor(x), math.floor(y); fx, fy = x-xi, y-yi
        fx, fy = fx*fx*(3-2*fx), fy*fy*(3-2*fy); g = lambda a, b: s.r[(yi+b) % 64, (xi+a) % 64]
        return (g(0,0)*(1-fx)+g(1,0)*fx)*(1-fy) + (g(0,1)*(1-fx)+g(1,1)*fx)*fy

# ---------------------------------------------------------------- leaves. Wind blows to the right: their points stream that way.
LEAVES = {  # 1 dark, 2 middle, 3 light
 2: ["32", "21"],
 3: ["33.", "232", ".21"],
 4: [".33.", "3232", "2221", ".12."],
 5: [".33..", "33232", "22322", "12221", "..12."],
 7: ["..33...", ".3323..", "3322332", "2232222", "1222232", ".112221", "...121."],
 9: ["...333...", "..33233..", "333223332", "332232222", "222322223", "1222322.2", ".11222221", "..1122211", "....121.."],
 12:["....333.....", "...33233....", ".3.33233.33.", "333332333322", "332233232222", "222223222223", "122222322232", ".12222232222", ".1122222332.", "..112222221.", "....11222211", "......1121.."],
}
def leaf(c, x, y, size, ramp, tone, rng):
    """tone: how light the middle of it is, as a step on a 6-step ramp (0 is lightest)."""
    k = min(LEAVES, key=lambda q: abs(q - size)); art = LEAVES[k]
    if rng.random() < .35: art = art[::-1]
    for j, row in enumerate(art):
        for i, ch in enumerate(row):
            if ch != ".":
                c.put(x - k/2 + i, y - k/2 + j, ramp + min(5, max(0, tone + 2 - int(ch))))

# ---------------------------------------------------------------- the vineyard
class View:
    """A camera over a (sloping) vineyard. Lengths in meters, screen in dots."""
    def __init__(s, f, vx, hy, eye, slope, z0, lane, half):
        s.f, s.vx, s.hy, s.eye, s.slope, s.z0, s.lane, s.half = f, vx, hy, eye, slope, z0, lane, half
    def ground(s, z): return s.slope * max(0, z - s.z0) 
    def at(s, x, y, z):
        k = s.f / z
        return s.vx + k*x, s.hy - k*(s.ground(z) + y - s.eye), k

def vines(c, v, off, znear, zfar, rng, top=1.5, low=.45, tuft=1.0, rim=1, far=12., posts=None, gap=0., step=.16):
    """One row, painted from far to near: posts, wires, trunk, leaves, and the whips nobody has cut for four years."""
    n = Noise(rng.randrange(9999)); z = zfar; nextpost = zfar - .3
    while z > znear:
        xc = v.lane(z) + off; sx, sy, k = v.at(xc, 0, z)
        ramp = LEF if z*rng.uniform(.85, 1.15) > far else LEN
        full = n(z*.55, off*3)
        if z <= nextpost:
            nextpost -= 2.1
            lean = rng.uniform(-.14, .2); h = rng.uniform(1.45, 1.75)
            x1, y1, _ = v.at(xc + lean, h, z); w = max(1, round(k*.055))
            c.line(sx, sy, x1, y1, WOOD+1, w); 
            if w > 1: c.line(sx, sy, x1, y1, WOOD, max(1, w//3))
            if posts is not None: posts.append((xc, z, h))
        if rng.random() < .25: 
            x1, y1, _ = v.at(xc + rng.uniform(-.1, .1), .8, z); c.line(sx, sy, x1, y1, WOOD+2, max(1, round(k*.04)))
        if full > gap:
            for _ in range(int(7*tuft) + 1):
                side = rng.gauss(0, .2); hh = low + (top-low) * rng.random()**.8 * (.72 + .5*full)
                px, py, kk = v.at(xc + side, hh, z)
                q = (hh-low)/(top-low)
                tone = 4 - 3.2*q*rng.uniform(.6, 1.1) + rng.uniform(-.5, .7)
                if q > .88: tone -= rim
                leaf(c, px, py, kk*.115*rng.uniform(.75, 1.25), ramp, round(tone if rng.random() < .12 else max(1, tone)), rng)
            if rng.random() < .34*tuft:            # a whip, blown over to the right
                h0 = low + (top-low)*rng.uniform(.5, 1); L = rng.uniform(.45, 1.15); px, py, kk = v.at(xc, h0, z)
                m = max(3, int(kk*L/2.2)); 
                for i in range(m):
                    t = i/m; qx = px + kk*L*t*(.45+.65*t); qy = py - kk*L*(.62*t - .5*t*t)
                    c.put(qx, qy, WOOD+1 if kk > 25 else ramp+2)
                    if i % 2 and i: leaf(c, qx, qy + rng.uniform(-1, 1), kk*.085*(1.1-.5*t), ramp, 1 if rng.random() < .6 else 2, rng)
        z -= step * (z/8 + .12)

def weeds(c, x, y, size, ramp, rng, tone=1):
    for _ in range(rng.randint(3, 6)):
        L = size*rng.uniform(.5, 1.1); x0 = x + rng.uniform(-size*.3, size*.3); b = rng.uniform(.4, .9)
        for i in range(max(1, int(L))):
            t = i/max(1, L); c.put(x0 + L*b*t*t, y - L*t*(1-.3*t), ramp + min(3, tone + (1 if t < .4 else 0)))

def ground(c, v, ztop, rng, flat, far, light):
    """The lane: dry earth, combed along the row. light(x, z) lifts or lowers a step."""
    n, n2 = Noise(3), Noise(8)
    for y in range(-TOP, H-TOP):
        # solve the ground row for z
        den = v.f*v.slope - (v.hy - y)            # from y = hy - f*(slope*(z-z0) - eye)/z
        z = v.f*(v.slope*v.z0 + v.eye) / den if den > 0 else 1e9
        if v.slope and z < v.z0: z = v.f*v.eye/(y - v.hy) if y > v.hy else 1e9
        if z > ztop or z <= 0: continue
        k = v.f/z
        for x in range(W):
            X = (x - v.vx)/k - v.lane(z)
            q = n(X*5, z*1.1)*.55 + n2(X*17, z*5)*.45
            s = flat + (q-.5)*2.5 + light(X, z) + (BAYER[y % 4, x % 4]-.5)*.3
            c.put(x, y, (GRF if z + (BAYER[x % 4, y % 4]-.5)*far*.5 > far else GRD) + int(min(4, max(0, round(s)))))

def sky(c, y0, y1, steps, glow=None):
    for y in range(-TOP, int(y1)+1):
        for x in range(W):
            t = (y-y0)/(y1-y0)
            if glow: gx, gy, r, amt = glow; t += amt*max(0, 1-math.hypot((x-gx)*.8, (y-gy)*1.3)/r)
            s = max(0, min(steps-1.001, t*(steps-1))); i = int(s)
            c.put(x, y, SKY + i + (1 if s-i > BAYER[y % 4, x % 4]*.9+.05 else 0))

def cloud(c, x, y, L, h, v, rng):
    for j in range(h):
        a = x + rng.uniform(0, L*.25) + j*2; b = x + L - rng.uniform(0, L*.3) + j
        c.line(a, y+j, b, y+j, v)

def cypress(c, x, y, h, v, bend):
    for j in range(h):
        t = j/h; w = (h*.13)*math.sin(math.pi*min(1, .12+t*.9))**.7
        cx = x + bend*t*t
        for i in range(int(-w), int(w)+2): c.put(cx+i, y-j, v + (1 if i < -w*.3 else 0))

def gust(c, x0, y0, x1, y1, n, ramp, rng, spread=8, sizes=(3, 4, 5)):
    """Torn leaves carried across on one long rising breath of wind."""
    for i in range(n):
        t = min(1, max(0, (i + rng.uniform(-.4, .4))/n)); b = math.sin(t*math.pi)
        x = x0+(x1-x0)*t; y = y0+(y1-y0)*t - 14*b + rng.gauss(0, spread)
        leaf(c, x, y, rng.choice(sizes), ramp, rng.choice((0, 1, 1, 2)), rng)

# ---------------------------------------------------------------- her. Nothing on her hangs any way but straight down.
# In her own units: 250 tall, x from her middle line, y down from the crown of her head.
def body():
    half = [(0, 42), (8, 43), (17, 46.5), (23.5, 51), (26.5, 60), (27.5, 78), (28, 100), (28, 125), (27.5, 150), (24, 153), (25.5, 180), (29, 215), (33, 250)]
    r = []
    for p, n in ((half[:9], 8), (half[8:], 8)): r += curve(p, n)
    return r + [(-x, y) for x, y in r[::-1]]
def head():  return curve([(0, 0), (7.5, 1.2), (12, 6.5), (13, 14), (12.2, 22), (9, 29.5), (4.2, 34.5), (0, 35.6)], 8)
def sym(h):  return h + [(-x, y) for x, y in h[::-1]]
NECK = [(-5.5, 28), (5.5, 28), (6, 44), (12, 48), (-12, 48), (-6, 44)]

def place(pts, x, y, s): return [(x + a*s, y + b*s) for a, b in pts]

def silhouette(px, py):
    """Is this point of hers? px from her middle, py down from the crown. For the shadow."""
    global _sil
    if "_sil" not in globals():
        im = Image.new("1", (400, 1040)); d = ImageDraw.Draw(im)
        for p in (body(), sym(head()), NECK): d.polygon([(200+a*4, 20+b*4) for a, b in p], fill=1)
        _sil = np.asarray(im)
    i, j = int(200+px*4), int(20+py*4)
    return 0 <= i < 400 and 0 <= j < 1040 and _sil[j, i]

# ---------------------------------------------------------------- putting it together
def paint(idx, pal):
    out = np.zeros((H, W, 4), np.uint8)
    for k, h in pal.items(): out[idx == k] = (*rgb(h), 255)
    return out
def ramp(base, *cols): return {base+i: c for i, c in enumerate(cols)}

def save(name, arr, se=True):
    im = Image.fromarray(arr, "RGBA")
    im.save(f"{OUT}/{name}.png")
def phone(layers):
    im = Image.new("RGBA", (W, H))
    for l in layers: im.alpha_composite(Image.fromarray(l, "RGBA"))
    return im.crop((0, TOP, W, H)).resize((W*3, 445*3), 0).crop((0, 0, 750, 1334))


GOLD, SKIN, HAIR, FACE = 1, 20, 30, 40
def lady(x, y, s, light, near):
    """Her, at x (middle), y (crown), s (1 = 250 tall). light: -1 from our left and in front, 0 from behind her."""
    c = Canvas(); yy, xx = np.mgrid[0:H, 0:W]; u = (xx + .5 - x)/s; v = (yy - TOP + .5 - y)/s; a = np.abs(u)
    poly = lambda p: mask(place(p, x, y, s))
    def tones(base, t, m, top): c.a[m] = (base + np.clip(np.round(t), 0, top).astype(int))[m]
    g = lambda p, mid, w: np.exp(-((p-mid)/w)**2)
    m_body, m_head, m_neck = poly(body()), poly(sym(head())), poly(NECK)
    c.a[poly(sym(curve([(0, -2), (8.5, -.8), (14, 5), (15.5, 15), (15.5, 30), (16, 46), (15, 60)], 8)))] = HAIR + 2
    # the dress under the sleeves. Its folds are columns, plumb from shoulder to ground.
    q = u/np.interp(v, [44, 53, 80, 150, 153, 180, 215, 250], [8, 24, 27, 27, 24, 25.5, 29, 33])
    low = np.clip((v-112)/50, 0, 1)
    fold = sum(k*(g(q, m+.10, w) - 1.0*g(q, m, w)) for m, w, k in ((-.84, .07, 1.0), (-.62, .07, 1.3), (-.38, .06, 1.1), (-.14, .07, 1.5), (.10, .06, 1.1), (.33, .07, 1.4), (.55, .06, 1.1), (.77, .07, 1.3)))*low
    if light < 0: t = 2.9 + 2.7*q + 1.0*np.clip((v-160)/90, 0, 1)
    else:         t = 2.5 - 2.0*np.clip((np.abs(q)-.78)/.22, 0, 1) + .9*np.clip((v-90)/160, 0, 1) + .4*q
    t = t + fold*(1.25 if near else .9) + (v > 246.5)*1.0 + 1.3*g(v, 152, 7)*(v > 150)*np.clip((a-13)/4, 0, 1)
    tones(GOLD, t, m_body, 7)
    # the sleeves: wide, falling straight from her forearms, and dark inside the mouth
    for sd in (-1, 1):
        S = lambda p: poly([(sd*i, j) for i, j in p])
        sleeve = S(curve([(20, 46), (16.5, 62), (16, 84), (14, 97), (6, 105.5)], 6) + [(5, 117)] + curve([(7, 120), (11, 136), (15.5, 151)], 6) + [(28.5, 150), (30, 100), (29, 50)]) & m_body
        r = (a-16)/12
        ts = (1.0 + .9*r if sd < 0 else 4.0 + 1.7*r) if light < 0 else 2.2 - 1.6*np.clip((r-.55)/.45, 0, 1)
        hang = np.clip((v-106)/12, 0, 1)
        ts = ts + hang*(1.0*g(a, 17.3, 1.1) - .7*g(a, 19.2, 1.1) + 1.1*g(a, 22.6, 1.1) - .6*g(a, 24.6, 1.1)) + (1-hang)*.8*g(v, 104-(a-6)*.45, 3)*(a < 24) + (v > 146.5)*.8
        tones(GOLD, ts, sleeve, 7)
        tones(GOLD, ts + 2.2, S(curve([(21, 47), (17, 62), (16.5, 84), (14.5, 97), (6, 105.5)], 6) + curve([(6, 103.8), (13.3, 95.5), (15, 84), (15.5, 62), (19.5, 47)], 6)) & m_body, 7)     # where arm meets body
        mouth = S([(5, 108), (8, 108), (10, 121), (13.2, 136), (16.5, 151), (14.8, 151), (10, 137), (6.5, 122)]) & m_body
        c.a[mouth] = GOLD + (6 if near else 5)
    # neck and a plain round neckline
    c.a[m_neck & (v < 47)] = SKIN + 3
    c.a[((u/11.3)**2 + ((v-43)/10.6)**2 < 1) & (v > 44)] = GOLD + (1 if light < 0 else 2)
    c.a[((u/9.6)**2 + ((v-43)/8.8)**2 < 1) & (v > 39)] = SKIN + (2 if near else 2)
    c.a[m_neck & (v > 31) & (v < 39.5 - .05*u*u)] = SKIN + 4
    # the head, lit as a round thing
    nx, ny = u/13.5, (v-17)/20; nz = np.sqrt(np.clip(1-nx**2-ny**2, 0, 1))
    ft = (3.9 - 3.3*(-.62*nx - .22*ny + .75*nz)) if light < 0 else 2.2 + 0*u
    ft = ft - .55*g(u, -6.5, 2.6)*g(v, 21.5, 2.6)*(light < 0)
    tones(SKIN, ft, m_head, 4)
    line = 4.6 + .05*u*u + .0016*a**3.3                        # her hair: parted in the middle, drawn smoothly down over the temples
    top = m_head & ((v < line) | (a > 11.4))
    c.a[top] = HAIR + 1
    if near:
        c.a[top & (np.abs(np.hypot(u+2, (v-15)*.95) - 11.2) < .7) & (u < -1) & (v < 13)] = HAIR
        c.a[top & (np.abs(np.hypot(u+2, (v-15)*.95) - 13.2) < .5) & (u > 1)] = HAIR + 2
        c.a[(u > -.6) & (u < .5) & (v < 5)  & m_head] = HAIR + 3
        lock = (u > 10.6) & (u < 18.2 - np.clip((v-40)/60, 0, 1)*4) & (v > 9 + (u-10.6)*1.2) & (a > 12 - .2*(v-9)) & (v < 100 - (u-13.4)**2*1.6) & ~(m_head & (u < 11.4))   # hanging like a plumb line
        c.a[lock] = HAIR + 2; c.a[lock & (np.abs(u-12.9) < .5) & (v > 30)] = HAIR + 1; c.a[lock & (np.abs(u-14.9) < .4) & (v > 46)] = HAIR + 3; c.a[lock & (np.abs(u-16.4) < .4) & (v > 36) & (v < 76)] = HAIR + 1
        for pts, k in (([(8, 107.5), (2, 107), (-5, 109.5), (-8, 113), (-5, 117), (2, 117.5), (8, 117)], 2), ([(-8, 108), (-3, 107.5), (4, 110), (7.5, 113), (6, 116.5), (0, 117), (-8, 117)], 1)):
            c.a[poly(curve(pts + pts[:1], 5))] = SKIN + k
        ox, oy = int(x), int(y)
        for i, (p, q_) in enumerate(((1, 5), (1, 6), (0, 5))): c.line(ox+p, oy+115+i*2, ox+q_, oy+117+i*2, SKIN+3)
        c.line(ox-3, oy+115, ox+2, oy+118, SKIN+0)
        pic = [ # from 11 dots left of her middle line, from 13 dots under her crown, by hand. b brow, L lid, w white, e eye, s/S shade, h light, m mouth, u/l lips
          "...bbbb.....bbbb....",
          "..bb..bb...bb..bb...",
          "....................",
          "...hhhh......ss.....",
          "...LLLLL...LLLLL....",
          "..LweewL...LweewL...",
          "...sLLs..h..sLLs....",
          ".........h.S........",
          ".........h.S........",
          ".........h.S........",
          "........hh.SS.......",
          ".......S.hhs.S......",
          "........SS.SS.......",
          "....................",
          ".....m..uuuu..m.....",
          "......muuuuuum......",
          ".......mmmmmm.......",
          ".......lhhlll.......",
          "........llll........",
          ".........SS.........",
        ]
        key = {"b": FACE, "L": FACE+1, "w": FACE+2, "e": FACE+3, "m": FACE+4, "u": FACE+5, "l": FACE+6}
        for j, row in enumerate(pic):
            for i, ch in enumerate(row):
                if ch in key: c.put(ox-10+i, oy+14+j, key[ch])
                elif ch in "hsS":
                    old = c.get(ox-10+i, oy+14+j)
                    if SKIN <= old < SKIN+5: c.put(ox-10+i, oy+14+j, min(SKIN+4, max(SKIN, old + (-1 if ch == "h" else 1))))
    else:
        ox, oy = int(x), int(y)
        for j, row in enumerate(["LL..LL", "......", "..hs..", ".m..m.", "..mm.."]):
            for i, ch in enumerate(row):
                if ch != ".": c.put(ox-3+i, oy+6+j, {"L": FACE+1, "h": SKIN+1, "s": SKIN+3, "m": SKIN+4}[ch])
        for i in range(-3, 3): c.put(ox+i, oy+38, SKIN+1); c.put(ox+i, oy+39, SKIN+2)
        for side in (1, -1):                                   # the last light down both her edges
            for yy_ in range(int(y)-1, int(y+250*s)):
                xs = np.nonzero(c.a[yy_+TOP])[0]
                if len(xs):
                    e = xs[0] if side < 0 else xs[-1]; old = c.a[yy_+TOP, e]
                    c.a[yy_+TOP, e] = GOLD if old < 20 else SKIN if old < 30 else HAIR
    return c

# ---------------------------------------------------------------- sketch A: seen from Sasha's window, the sun going down behind her
def sketch_a():
    rng = random.Random(7); c = Canvas()
    hy = 150; v = View(250, 105, hy, 2.8, 0, 0, lambda z: .6, 1.0)
    sky(c, -TOP, hy, 10, glow=(112, 150, 120, .22))
    for x, y, L, h in ((-10, 62, 120, 3), (20, 70, 70, 2), (130, 88, 150, 4), (150, 97, 80, 2), (-20, 112, 90, 3), (60, 30, 110, 2), (170, 40, 90, 3)):
        cloud(c, x, y, L, h, HILL+5 if y < 80 else HILL+6, rng)
    for j in range(-13, 14):                                   # what is left of the sun
        w = math.sqrt(169-j*j); c.line(112-w, 141+j, 112+w, 141+j, HILL+7)
    nz = Noise(5)
    for base, amp, fr, k in ((138, 13, .016, 0), (146, 11, .027, 1)):
        for x in range(W):
            for y in range(int(base + (nz(x*fr*2, k*9+.5)-.5)*2*amp), hy+16): c.put(x, y, HILL+k)
    for x, h in ((26, 40), (35, 52), (43, 34), (206, 46), (216, 31)): cypress(c, x, hy+4, h, HILL+2, h*.16)
    ground(c, v, 60, rng, .9, 14, lambda X, z: 1.9*min(1, max(0, (abs(X)-.7)/.5)) + .5*(abs(abs(X)-1.3) < .3))
    posts = []
    for i in (5, 4, 3, 2, 1, 0):
        for sgn in (-1, 1):
            off = sgn*(1.3 + 2.35*i); 
            vines(c, v, off, 1.95, 44, rng, top=1.45, tuft=1.1, gap=.24 if i else .2, far=14, step=.2)
    for _ in range(190):
        z = rng.uniform(2.3, 16); X = rng.choice((-1, 1))*min(1.9, .55+abs(rng.gauss(0, .55))); x, y, k = v.at(v.lane(z)+X, 0, z); weeds(c, x, y, k*.28, LEF if z > 14 else LEN, rng, 1)
    gust(c, -5, 190, 255, 128, 15, LEN, rng, 7, (2, 3, 3, 4)); gust(c, 20, 372, 250, 318, 11, LEN, rng, 9, (4, 5, 5, 7))
    # her, and her shadow down the lane to the foot of the house
    fx, fy, s = 132, 278, 87/250
    her = lady(fx, fy-87, s, 0, False)
    sh = np.zeros((H, W), bool); z0 = v.f*v.eye/(fy-hy); z1 = v.f*v.eye/(441-hy)
    for y in range(fy-1, H-TOP):
        z = v.f*v.eye/(y-hy); k = v.f/z; t = (z0-z)/(z0-z1)
        for x in range(W):
            X = (x - (fx + (y-fy)*.16))/k
            if silhouette(X*250/1.9*1.05, 250*(1-t)+1): sh[y+TOP, x] = True
    sun = {**ramp(SKY, "1b1830","251d3b","352446","4b2b4e","693552","8b4350","ad5548","cb6f42","e29149","f2b761"),
           **ramp(HILL, "5b3348","3c2539","261a2b","1f1626","000000","7d3d50","c8664a","ffe3a0"),
           **ramp(GRD, "e3ab5c","cb8c4c","a86c40","7f4d37","5a352f"), **ramp(GRF, "d99a55","bd7c4a","965a41","70433b","4f3036"),
           **ramp(LEN, "dca84a","93903c","5b6c32","3b4d2c","273626","1a2422"), **ramp(LEF, "c9934c","86773f","57603a","404a35","30382f","262a2c"),
           **ramp(WOOD, "c08850","6b4634","3c2829","281c22")}
    dark = {**{k: h for k, h in sun.items() if k < GRD},
           **ramp(GRD, "4a2d42","3f273b","352134","2b1b2d","221626"), **ramp(GRF, "53334a","472c42","3b253a","301e31","261829"),
           **ramp(LEN, "3b3a3a","2c3233","22292d","1a2026","14181f","0f1218"), **ramp(LEF, "3b3a3a","2c3233","22292d","1a2026","14181f","0f1218"),
           **ramp(WOOD, "4a3038","332228","241920","1a1219")}
    herp = {**ramp(GOLD, "ffe9a6","f3c65f","dda145","bd7f39","98602f","744527","523024","38211f"), **ramp(SKIN, "d98e52","9c5a36","7a432b","5c3123","43241e"),
            **ramp(HAIR, "8a5038","2a1a20","1e141b","150f16"), **ramp(FACE, "1c1014","1c1014","e8c9a0","1c1014","3a1a18","8a4634","a9683f")}
    return c, sh, her, sun, dark, herp

# ---------------------------------------------------------------- sketch B: near, the last light on her face, her shadow up the hill to Sasha's door
def sketch_b():
    rng = random.Random(21); c = Canvas()
    f, hy, a, z0, zt = 500, 152, .30, 3.82, 17.9
    v = View(f, 125, hy, 1.4, a, z0, lambda z: -.20 + (z-z0)/(zt-z0)*2.2, 1.25)
    sky(c, -TOP, 90, 8)
    for x, y, L, h in ((-20, 20, 120, 3), (30, 29, 90, 2), (120, 6, 150, 3), (-10, 48, 70, 2)): cloud(c, x, y, L, h, HILL+5, rng)
    for x, y in ((40, -6), (88, 12), (20, -40), (150, -50), (214, -22), (110, -70)): c.put(x, y, HILL+6)
    for x, h in ((22, 60), (34, 44), (132, 34), (226, 50), (238, 66)): cypress(c, x, 78, h, HILL+2, h*.16)
    # the house: two rooms, a shutter, one door
    hx, hyb = 183, 76
    c.poly([(hx-24, hyb-28), (hx+24, hyb-28), (hx+24, hyb), (hx-24, hyb)], WALL+1)
    c.poly([(hx-24, hyb-28), (hx-8, hyb-28), (hx-8, hyb), (hx-24, hyb)], WALL+0)
    for j in range(12): c.line(hx-28+j*.9, hyb-28-j, hx+28-j*.9, hyb-28-j, WALL+4+(j % 3 == 0))
    c.poly([(hx+12, hyb-50), (hx+18, hyb-50), (hx+18, hyb-36), (hx+12, hyb-36)], WALL+2)
    c.poly([(hx-5, hyb-17), (hx+4, hyb-17), (hx+4, hyb), (hx-5, hyb)], WOOD+2)
    c.poly([(hx-19, hyb-20), (hx-13, hyb-20), (hx-13, hyb-13), (hx-19, hyb-13)], WOOD+2)
    c.poly([(hx+11, hyb-20), (hx+17, hyb-20), (hx+17, hyb-13), (hx+11, hyb-13)], MISC)
    ground(c, v, zt, rng, 1.0, 11, lambda X, z: 1.6*min(1, max(0, (abs(X)-.95)/.45)))
    for i in (3, 2, 1, 0):
        for sgn in (1, -1):
            vines(c, v, sgn*(1.45 + 2.5*i), 3.0 if sgn > 0 or i else 4.2, zt-.2, rng, top=1.35, low=.3, tuft=1.2, gap=.22, far=11, step=.13)
    for _ in range(70):
        z = rng.uniform(3.4, 16); X = rng.choice((-1, 1))*rng.uniform(.8, 1.2); x, y, k = v.at(v.lane(z)+X, 0, z); weeds(c, x, y, k*.2, LEF if z > 11 else LEN, rng, 1)
    gust(c, -5, 108, 255, 40, 13, LEN, rng, 7, (3, 4, 4, 5)); gust(c, 118, 300, 255, 226, 9, LEN, rng, 9, (4, 5, 7, 7))
    fx, fy, hs = 90, 342, 1.06
    her = lady(fx, fy-265, hs, -1, True)
    sh = np.zeros((H, W), bool); tipx, tipy = hx-1, hyb-13
    for y in range(tipy, fy+2):
        t = max(0, (fy-y)/(fy-tipy)); tt = 1-(1-t)**1.0; k = 1 + (.34-1)*t**.8
        for x in range(W):
            if silhouette((x - (fx + (tipx-fx)*t**.94))/k, 250*(1-tt)): sh[y+TOP, x] = True
    sun = {**ramp(SKY, "1d1c38","272547","383057","4f3d67","6c4c72","8b5f7c","ab7684","c8918c"),
           **ramp(HILL, "5b3348","3c2539","2a2636","201d2c","000000","8b5f7c","e8d8c0"),
           **ramp(GRD, "ecc07a","d6a25e","b5814b","8c5f3e","634335"), **ramp(GRF, "ddae78","c49465","a37655","7f5a4a","5e4340"),
           **ramp(LEN, "e0c25a","a9a043","6f7c35","48592e","2e3d29","1e2825"), **ramp(LEF, "c9ab62","97904d","6d7343","4f5a3c","3b4536","2e3433"),
           **ramp(WOOD, "d09a60","805640","452f2f","2c2027"), **ramp(WALL, "ecd0a0","cba480","8e6a60","6a4c50","a85c44","8a4a3e"), MISC: "ffd98a"}
    dark = {**{k: h for k, h in sun.items() if k < GRD},
           **ramp(GRD, "4b3852","40304a","352840","2b2136","221a2c"), **ramp(GRF, "584460","4a3954","3e3049","33283e","291f33"),
           **ramp(LEN, "454851","343b46","282f3b","1e2430","171b26","11141d"), **ramp(LEF, "454851","3a404b","30353f","272b36","1f222d","191b25"),
           **ramp(WOOD, "54404c","3b2c38","281f2a","1c1620"), **ramp(WALL, "66506a","57445c","43344a","35293c","4d3644","41303c"), MISC: "ffd98a"}
    herp = {**ramp(GOLD, "fff0b4","f8d475","e6b04e","c98b3c","a26a31","7c4c29","573325","3a2220"), **ramp(SKIN, "c98350","a8643c","884b2e","673624","48261e"),
            **ramp(HAIR, "5a3a34","33222a","21161e","150f16"), **ramp(FACE, "33191a","1c1014","efd6b4","24120f","451a1b","8c3f34","a95542")}
    return c, sh, her, sun, dark, herp

if __name__ == "__main__":
    import os; os.makedirs(f"{OUT}/layers", exist_ok=True)
    for name, fn in (("1-from-the-window", sketch_a), ("2-up-close", sketch_b)):
        c, sh, her, sun, dark, herp = fn()
        bg = paint(c.a, sun); sd = paint(c.a, dark); sd[~sh] = 0; lad = paint(her.a, herp)
        for part, arr in (("vineyard", bg), ("shadow", sd), ("lady", lad)): save(f"layers/{name}-{part}", arr)
        phone([bg, sd, lad]).save(f"{OUT}/{name}.png")

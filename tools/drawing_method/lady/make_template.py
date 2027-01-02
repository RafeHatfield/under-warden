#!/usr/bin/env python3
"""The Lady, as templates for the art generator. Drawn in code; sends nothing, spends nothing.

    python3 tools/drawing_method/lady/make_template.py tools/drawing_method/lady/templates

Drawn at the game's own dot: 2 screen px, so 375 x 667 dots fill an iPhone SE and 146 more rows of sky sit above for the long phones.
Lit as the rooms are lit: plain colors times one warm light that falls off into near black (docs/DRAWING-METHOD.md 7), no dotted shading.
Writes  scene.png (all of it), plate.png (the vineyard, nobody in it, no shadow of hers), lady.png (her alone, whole hem), lady_keep.png (her face),
        finish.npz (her shadow, the light round her and her fading hem: laid on afterwards, never sent to the generator), where.json.
"""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import draw_lady as D
K = 1.5
D.W, D.H, D.TOP = W, H, TOP = 375, 813, 146
D.LEAVES = dict(D.LEAVES)
import draw_lady_v2 as V
from draw_lady import Canvas, View, Noise, mask, curve, sym, head, SKY, HILL, GRD, GRF, LEN, LEF, WOOD
OUT = sys.argv[1] if len(sys.argv) > 1 else "."
HY, FX, FEET, TALL = 192, 195, 422, 219                 # horizon, her middle, the ground under her, her height
S = TALL/260; SUN = (FX-5, 188)
yy, xx = np.mgrid[0:H, 0:W]; yv = yy-TOP
rs = np.random.default_rng(4)

def hexes(*c): return np.array([[int(h[i:i+2], 16) for i in (0, 2, 4)] for h in c], float)/255
def soft(a, r): return np.asarray(Image.fromarray((np.clip(a, 0, 1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)), float)/255
def clouds(seed, sx, sy):
    small = np.random.default_rng(seed).random((max(2, int(H/sy)+2), max(2, int(W/sx)+2)))
    return np.asarray(Image.fromarray((small*255).astype(np.uint8)).resize((W, H), Image.BICUBIC), float)/255
def bands(ramp, t):
    """a ramp read at half steps, so that there are soft steps and no dots"""
    t = np.clip(np.round(t*2)/2, 0, len(ramp)-1); i = np.minimum(t.astype(int), len(ramp)-2); f = (t-i)[..., None]
    return ramp[i]*(1-f)+ramp[i+1]*f

# ---- bigger leaves than the sketches had, for the rows nearest to us
def big(size, squash):
    w, h = size, max(5, int(size*squash)); rows = []
    for j in range(h):
        r = ""
        for i in range(w):
            x, y = (i+.5)/w*2-1, (j+.5)/h*2-1; th = math.atan2(y, x-(-.1)); q = math.hypot(x, y)
            lobe = .74+.22*abs(math.cos(th*2.5))-.10*(th > 2.6 or th < -2.6)
            if q > lobe: r += "."; continue
            vein = abs(math.sin(th*2.5)) < .16 and q > .15
            r += "1" if y-.25*x > .34 or vein and y > 0 else "3" if y-.1*x < -.22 and not vein else "2"
        rows.append(r)
    return rows
for s in (16, 20, 26): D.LEAVES[s] = big(s, .85); V.TORN[s] = big(s, .5)

def whip(c, x, y, k, L, ramp_, rng):
    n = max(6, int(k*L/.9)); ph = rng.uniform(0, 6); rise = rng.uniform(-.02, .22); every = max(3, int(k*.07))
    for i in range(n):
        t = i/n; qx = x+k*L*t; qy = y-k*L*(rise*math.sin(t*2.2))+math.sin(ph+t*7)*k*.022*(1+t); c.put(qx, qy, WOOD+1 if k > 30 else ramp_+2)
        if i % every == 0 and i: V.torn(c, qx+k*.03, qy+rng.choice((-1, 1))*k*.03, k*.1*(1.15-.55*t), ramp_, rng.choice((1, 1, 2)), rng)
def grass(c, x, y, size, ramp_, rng, tone=1):
    for _ in range(rng.randint(5, 8)):
        L = size*rng.uniform(.6, 1.2); x0 = x+rng.uniform(-size*.35, size*.35); b = rng.uniform(.9, 1.35); n = max(2, int(L*1.7))
        for i in range(n): t = i/n; c.put(x0+L*b*t**1.7, y-L*(t-.55*t*t), ramp_+min(3, tone+(t < .4)))
V.whip, V.grass = whip, grass

# ---- the vineyard, as plain colors
def vineyard():
    rng = random.Random(11); c = Canvas(); v = View(250*K, 103*K, HY, 2.0, 0, 0, lambda z: .33, 1.0)
    nz = Noise(5)
    for base, amp, fr, k in ((174, 18, .016/K, 0), (186, 13, .027/K, 1)):
        for x in range(W):
            dip = 10*math.exp(-((x-SUN[0])/50)**2)
            for y in range(int(base+dip+(nz(x*fr*2, k*9+.5)-.5)*2*amp), HY+21): c.put(x, y, HILL+k)
    for x, h in ((30, 62), (45, 84), (60, 50), (318, 74), (336, 50)): D.cypress(c, x, HY+6, h, HILL+2, h*.34)
    n, n2 = Noise(3), Noise(8)
    for y in range(HY+1, H-TOP):
        z = v.f*v.eye/(y-HY); k = v.f/z
        if z > 60: continue
        for x in range(W):
            X = (x-v.vx)/k-v.lane(z); q = n(X*5, z*1.1)*.5+n2(X*17, z*5)*.5
            c.put(x, y, (GRF if z > 14*rs.uniform(.9, 1.1) else GRD)+int(min(4, max(0, round(1.3+(q-.5)*3.4+1.7*min(1, max(0, (abs(X)-.72)/.5))+.5*(abs(abs(X)-1.35) < .3))))))
    for i in (5, 4, 3, 2, 1, 0):
        for sg in (-1, 1): V.row(c, v, sg*(1.38+2.4*i), 1.5, 44, rng, step=.17)
    for z, X in sorted(((rng.uniform(1.6, 15), rng.choice((-1, 1))*min(2.0, .68+abs(rng.gauss(0, .5)))) for _ in range(210)), reverse=True):
        x, y, k = v.at(v.lane(z)+X, 0, z); V.grass(c, x, y, k*.24, LEF if z > 14 else LEN, rng, 1)
    def gust(x0, y0, x1, y1, n, spread, sizes):
        for i in range(n):
            t = (i+rng.uniform(-.4, .4))/n; V.torn(c, K*(x0+(x1-x0)*t), K*(y0+(y1-y0)*t-12*math.sin(t*3.1)+rng.gauss(0, spread)), rng.choice(sizes), LEN, rng.choice((1, 1, 2)), rng)
    gust(-5, 176, 90, 100, 8, 7, (7, 9)); gust(165, 180, 262, 92, 13, 8, (7, 9)); gust(165, 330, 255, 290, 7, 9, (9, 12, 12)); gust(0, 400, 110, 372, 5, 8, (12,))
    return c.a

ALB = {HILL: hexes("4a3550", "362840", "1c1826", "15121c"), GRD: hexes("c69a66", "ab7e50", "8d633f", "6f4b33", "54382a"), GRF: hexes("b58a66", "9a7054", "7e5845", "654539", "4f3730"),
       LEN: hexes("a8a04e", "7f853c", "56652f", "3a4b29", "273423", "1a231b"), LEF: hexes("978c52", "757742", "565f38", "414b32", "31392b", "252b24"),
       WOOD: hexes("a07a56", "6f4e38", "46322a", "2e2220")}
def albedo(a):
    o = np.zeros((H, W, 3))
    for b, r in ALB.items():
        m = (a >= b) & (a < b+len(r)); o[m] = r[np.clip(a-b, 0, len(r)-1)][m]
    return o

# ---- light
def sky():
    r = hexes("0d0c16", "15121f", "21182a", "341f34", "4f283a", "74353a", "9c4936", "c46a38", "e09247", "f0b562", "f8d48a")
    d = np.hypot((xx-SUN[0])*.66, (yv-SUN[1])*1.12)
    t = np.clip((yv+TOP)/(HY+TOP), 0, 1)**2.1*5.0 + 6.3*np.exp(-(d/98)**1.05)
    streak = (clouds(7, 120, 9)-.5)*1.9*np.clip((yv+120)/180, 0, 1) + (clouds(9, 40, 4)-.5)*.5
    o = bands(r, t+streak)
    sun = np.hypot(xx-SUN[0], yv-SUN[1]+7) < 20; o[sun] = hexes("ffeebc")[0]
    return o
WARM, COOL = np.array([1.30, .98, .64]), np.array([.27, .25, .36])
def warm_light(a):
    """how much of the low sun each dot gets: most round her and down the lane, and next to none at the edges of the picture"""
    d = np.hypot((xx-FX)*1.0, np.where(yv < FEET-60, (yv-(FEET-60))*.62, (yv-(FEET-60))*.58))
    m = .10+.92*np.exp(-(d/158)**1.6)
    edge = np.clip(1-((xx-W/2)/(W*.60))**2, 0, 1)**.8
    return m*(.35+.65*edge)

# ---- her. Everything on her hangs straight down.
def half():
    return curve([(0, 42), (6.5, 43), (13, 46), (18, 50), (20.5, 58), (22, 76), (23.5, 96), (24, 112), (25, 150), (27, 200), (29, 236)], 8)
def parts():
    P = lambda p: mask(D.place(p, FX, FEET-TALL, S)); both = lambda p: P(p) | P([(-i, j) for i, j in p])
    sl = half(); sleeves = both(sl+[(19, 238)]+curve([(17.5, 200), (12.5, 150), (6.5, 120), (4.5, 112), (0, 108)], 8)+[(0, 42)])
    torso = both(curve([(0, 42), (14, 47), (15, 62), (12.5, 80), (10.8, 94), (13.5, 112), (17, 140), (20, 190), (23.5, 235), (26.5, 262)], 8)+[(0, 262)])
    return P, both, sleeves, torso, np.zeros((H, W), bool)
def lady():
    P, both, sleeves, torso, gap = parts()
    u = (xx+.5-FX)/S; v = (yy-TOP+.5-(FEET-TALL))/S; a = np.abs(u); g = lambda p, m, w: np.exp(-((p-m)/w)**2)
    o = np.zeros((H, W, 3)); on = np.zeros((H, W), bool)
    def lay(ramp, t, m): o[m] = bands(ramp, np.clip(t, 0, len(ramp)-1))[m]; on[m] = True
    gold = hexes("ffeebb", "f6cf7d", "e2a850", "c3843a", "99602f", "6f4228", "4a2c22", "2f1d1b")
    skin = hexes("c98250", "a8653f", "874d31", "673926", "48271d", "321b17"); hair = hexes("7a4a34", "45302c", "2b1f22", "1c1519", "120e12")
    m_head, neck = P(sym(head())), P([(-4.4, 28), (4.4, 28), (4.8, 42), (10.5, 46.5), (-10.5, 46.5), (-4.8, 42)])
    lay(hair, 2.6+.8*(a < 11), P(sym(curve([(0, -1.6), (8.2, -.6), (13.4, 5), (14.6, 15), (14.2, 28), (13, 42), (12, 54)], 8))))
    # the gown: folds from under the bust, plumb to the ground, thin and bright at the edges and toward the hem
    w = np.interp(v, [42, 47, 62, 80, 94, 112, 140, 190, 262], [8, 14, 15, 12.5, 10.8, 13.5, 17, 20, 26.5]); q = u/w
    t = 4.1-1.7*np.abs(q)**3-1.5*np.clip((v-120)/130, 0, 1)+.5*q+.5*g(v, 92, 12)*g(a, 0, 9)-.5*g(v, 62, 9)*g(a, 6, 5)
    for m, k in ((-.62, .9), (-.36, 1.1), (-.12, .9), (.10, 1.1), (.34, .9), (.60, 1.1)): t += k*(g(q, m, .06)-.9*g(q, m+.11, .07))*np.clip((v-94)/40, 0, 1)
    lay(gold, t, torso)
    r = np.clip((a-9)/(np.interp(v, [42, 58, 96, 150, 236], [18, 20.5, 23.5, 25, 29])-9), 0, 1)
    ts = 4.0-2.6*r**2.2-1.0*np.clip((v-118)/110, 0, 1)+.5*np.tanh(u/14)+.8*g(v, 99, 5)*(a < 20)*(a > 7)
    for m, k in ((.40, 1.0), (.62, .9), (.84, .7)): ts += k*(g(r, m, .07)-.8*g(r, m+.11, .07))*np.clip((v-106)/22, 0, 1)
    arm = sleeves & ~(torso & (v < 98)); lay(gold, ts, arm)
    lay(gold, ts+1.5, both(curve([(15.2, 48), (13.6, 60), (13.2, 72)], 6)+curve([(14.6, 72), (15, 60), (16.6, 48)], 6)) & on)
    lay(gold, 5.2-2.0*np.clip((v-116)/90, 0, 1), both(curve([(4.5, 110), (7, 121), (12.8, 150), (17.6, 200), (19, 238)], 8)+curve([(18.2, 238), (16.6, 200), (11.5, 150), (5.6, 124), (3.6, 112)], 8)))
    o[gap] = 0; on[gap] = False
    lay(skin, 2.6+0*u, neck & (v < 46)); lay(skin, 2.3+.3*q, ((u/8.8)**2+((v-41)/8)**2 < 1) & (v > 37)); lay(skin, 3.9+0*u, neck & (v > 30) & (v < 38-.05*u*u))
    nx, ny = u/13.5, (v-17)/20; lay(skin, 2.1+1.1*np.clip((np.abs(nx)-.45)/.5, 0, 1)+.35*nx+.5*np.clip((v-26)/9, 0, 1)-.4*g(a, 5.5, 2.6)*g(v, 21, 3), m_head)
    top = m_head & ((v < 4.2+.065*u*u+.0016*a**3.3) | (a > 11.2+.0*v)); lay(hair, 1.9+.7*np.sin(a*1.5+v*.35), top)
    fall = (u > 9.6+np.clip((v-60)/40, 0, 1)) & (u < 15.4-np.clip((v-46)/46, 0, 1)*3.8) & (v > 22) & (v < 96-(u-11.6)**2*1.5); lay(hair, 2.3+.9*np.sin(u*2.1), fall)
    def dot(x, y, c): o[y+TOP, x] = c; on[y+TOP, x] = True
    oy = FEET-TALL; lid, iris, white, lip, lip2, seam = hexes("2a1613", "1a0f10", "cfa878", "874234", "a65a44", "54291f")
    b = hexes("3d2219")[0]
    pic = [  # 18 wide, her middle between 9 and 10. A small smile, and kind
      "....bbb....bbb....", "...b..........b...", "..................", "..................", "...LLLL....LLLL...", "....wew....wew....", "..................",
      "..................", "..................", "..................", ".......s..s.......", "..................", "..................", "......muuuum......", ".......mmmm.......", ".......llll.......",
      "........ss........"]
    key = {"b": b, "L": lid, "e": iris, "w": white, "m": seam, "u": lip, "l": lip2}
    for j, row in enumerate(pic):
        for i, ch in enumerate(row):
            if ch in key: dot(FX-9+i, oy+10+j, key[ch])
            elif ch == "s": dot(FX-9+i, oy+10+j, skin[3])
    hy = oy+int(106*S)
    for j, row in enumerate(["..111222..", ".11122222.", "1112232222", "1122322323", ".223232333", "..3333333."]):
        for i, ch in enumerate(row):
            if ch != ".": dot(FX-5+i, hy+j, skin[int(ch)])
    # the last light down her edges: two dots, fading inward
    full = on | gap; out = on & ~(np.roll(full, 1, 1) & np.roll(full, -1, 1) & np.roll(full, 1, 0)); two = on & ~out & (np.roll(out, 1, 1) | np.roll(out, -1, 1))
    lum = o.mean(-1); dark = lum < .22
    o[out & ~dark] = gold[0]; o[two & ~dark] = o[two & ~dark]*.5+gold[1]*.5; o[out & dark] = hexes("d98f4e")[0]; o[two & dark] = o[two & dark]*.6+hexes("8a5036")[0]*.4
    return o, on, np.clip((v-206)/50, 0, 1)

def shadow():
    """A woman's shape, thrown down the lane to whoever is looking: shoulders, a waist, the light between waist and arm, a long gown."""
    from PIL import ImageDraw as ID
    Z = 4; im = Image.new("L", (80*Z, 270*Z)); d = ID.Draw(im); pt = lambda p: [((40+x)*Z, (4+y)*Z) for x, y in p]
    gown = curve([(0, 42), (14, 47), (15, 62), (12.3, 80), (11.2, 93), (14, 110), (18, 150), (22, 200), (26, 262)], 8)+[(0, 262)]
    armp = curve([(12, 46), (17.5, 50), (20, 60), (22.5, 80), (22.5, 94), (17, 104), (5, 112)], 8)+curve([(5, 104), (12, 99), (13.6, 92), (14.3, 80), (13.9, 62)], 8)
    slv = [(6, 106), (22.4, 94), (23.5, 120), (25.5, 180), (27, 236), (19, 238), (12, 140)]
    for p in (gown, armp, slv):
        for s in (1, -1): d.polygon(pt([(s*x, y) for x, y in p]), fill=255)
    d.polygon(pt(sym(head())), fill=255); d.polygon(pt([(-4.6, 26), (4.6, 26), (5.2, 42), (15, 48), (-15, 48), (-5.2, 42)]), fill=255)
    d.polygon(pt([(-11, 14), (-11.5, 30), (-8.5, 47), (8.5, 47), (11.5, 30), (11, 14)]), fill=255)
    a = np.asarray(im, float)/255; o = np.zeros((H, W)); end = 655
    f, eye = 250*K, 2.0; z0, z1 = f*eye/(FEET-HY), f*eye/(end-HY)
    for y in range(FEET-2, H-TOP):
        z = f*eye/max(1, y-HY); t = np.clip((z0-z)/(z0-z1), 0, 1.02); k = S*((y-HY)/(FEET-HY))**.62
        vv = int((4+262*(1-t))*Z); cx = FX+(y-FEET)*.13
        if 0 <= vv < a.shape[0]:
            ix = ((40+(np.arange(W)+.5-cx)/k)*Z).astype(int); ok = (ix >= 0) & (ix < a.shape[1]); o[y+TOP, ok] = a[vv, ix[ok]]
    return soft(o, .9)*np.clip((yv-FEET+3)/22, 0, 1)*np.clip(1.05-.10*(yv-FEET)/240, 0, 1)

def glow():
    g = .95*np.exp(-((xx-FX)/50)**2-((yv-(FEET-6))/15)**2)+.50*np.exp(-((xx-FX)/46)**2-((yv-(FEET-100))/120)**2)
    return np.clip(g, 0, 1)

def compose(plate_alb, sky_, a, L, on, fade, sh, gl, her=True):
    m = warm_light(a); land = a > 0
    if her: m = m*(1-.93*sh)+.34*gl
    lit = plate_alb*(COOL+WARM*m[..., None]); o = np.where(land[..., None], lit, sky_)
    hills = (a >= HILL) & (a < HILL+4); near = np.exp(-(np.hypot(xx-SUN[0], (yv-SUN[1])*1.6)/75)**1.3)[..., None]
    o[hills] = (plate_alb*(.55+.1*0)+near*np.array([.85, .42, .16])*.75)[hills]
    if her:
        o = o+gl[..., None]*np.array([.13, .10, .05])*(1-sh[..., None])
        al = on*(1-fade**1.5*.98); o = o*(1-al[..., None])+L*al[..., None]
    return np.clip(o, 0, 1)
def save(n, o, al=None):
    o8 = np.clip(np.round(o*255), 0, 255).astype(np.uint8)
    Image.fromarray(o8 if al is None else np.dstack([o8, (al*255).astype(np.uint8)])).save(f"{OUT}/{n}.png")

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    a = vineyard(); grain = 1+(rs.random((H, W, 1))-.5)*.10+(clouds(21, 9, 6)[..., None]-.5)*.16
    alb = albedo(a)*grain; sk = sky()*(1+(rs.random((H, W, 1))-.5)*.03); L, on, fade = lady(); sh = shadow(); gl = glow()
    scene = compose(alb, sk, a, L, on, fade, sh, gl); save("scene", scene); save("plate", compose(alb, sk, a, L, on, fade, sh, gl, her=False)); save("lady", L, on)
    # what her being there does to the light, as a factor and a sum, so that it can be laid on a finished vineyard
    m0 = warm_light(a)[..., None]; m1 = (warm_light(a)*(1-.93*sh)+.34*gl)[..., None]; hills = (a >= HILL) & (a < HILL+4); on_land = ((a > 0) & ~hills)[..., None]
    times = np.where(on_land, (COOL+WARM*m1)/(COOL+WARM*m0), 1); plus = gl[..., None]*np.array([.13, .10, .05])*(1-sh[..., None])
    np.savez_compressed(f"{OUT}/finish.npz", times=times.astype(np.float16), plus=plus.astype(np.float16), fade=fade.astype(np.float16))
    ys, xs = np.nonzero(on); box = (xs.min()-4, ys.min()-4, xs.max()+5, ys.max()+5); box = (box[0], box[1], box[2]+(-(box[2]-box[0])) % 8, box[3]+(-(box[3]-box[1])) % 8)
    Image.open(f"{OUT}/lady.png").crop(box).save(f"{OUT}/lady.png")
    keep = np.zeros((H, W), bool); top = FEET-TALL+TOP; keep[top+8:top+30, FX-8:FX+8] = True                          # her face, set by hand, goes back on
    k = np.dstack([(np.clip(L, 0, 1)*255).round().astype(np.uint8), ((keep & on)*255).astype(np.uint8)]); Image.fromarray(k).crop(box).save(f"{OUT}/lady_keep.png")
    import json; json.dump(dict(lady=[int(q) for q in box], size=[W, H], se_top=TOP), open(f"{OUT}/where.json", "w"))
    Image.fromarray((scene[TOP:]*255).astype(np.uint8)).resize((750, 1334), 0).save(f"{OUT}/scene-phone.png")

#!/usr/bin/env python3
"""The Lady, version 2: the view from the window, with her closer and made of evening light. Drawn in code, no generator.

    python3 draw_lady_v2.py OUTDIR

Uses the brushes in draw_lady.py (same dots, same palette numbers). Layers: vineyard, glow (hers, goes when she goes), shadow, lady.
Ethereal without a ghost: the sun is right behind her, so cloth is brightest where it is thinnest, and her hem comes apart into the light
a hand above the path. Nothing in her moves. Everything else streams to the right.
"""
import sys, os, math, random
import numpy as np
from draw_lady import *
from draw_lady import leaf as leaf0
import draw_lady as D
OUT = sys.argv[1] if len(sys.argv) > 1 else "."
B = np.tile(BAYER, (H//4+1, W//4+1))[:H, :W]
GOLD, SKIN, HAIR, FACE, MOTE = 1, 20, 30, 40, 50
FX, FEET, TALL, HZ = 130, 281, 146, 128
S = TALL/260                                             # she is 260 of her own units tall here, a head longer than before
SUN = (FX-3, 126)

# ---------------------------------------------------------------- wind
TORN = {  # leaves edge-on to the wind, points trailing right
 3: ["33.", ".21"], 4: ["33..", "1222", "..1."], 5: [".33..", "32222", "..11."], 7: [".333...", "3322322", "1222211", "..11..."],
 9: ["..333....", "332233...", "322222322", ".12222111", "...111..."], 12: ["...3333.....", ".33322333...", "333222223332", "122222222111", ".1122221....", "...111......"]}
def torn(c, x, y, size, ramp_, tone, rng):
    k = min(TORN, key=lambda q: abs(q-size)); art = TORN[k]; up = rng.choice((-1, 0, 0, 1))
    for j, row in enumerate(art):
        for i, ch in enumerate(row):
            if ch != ".": c.put(x-k/2+i, y-len(art)/2+j - up*(i/k-.5)*2, ramp_ + min(5, max(0, tone+2-int(ch))))

def whip(c, x, y, k, L, ramp_, rng):
    """A shoot nobody cut, standing straight out on the wind."""
    n = max(5, int(k*L/1.6)); ph = rng.uniform(0, 6); rise = rng.uniform(-.02, .22)
    for i in range(n):
        t = i/n; qx = x + k*L*t; qy = y - k*L*(rise*math.sin(t*2.2)) + math.sin(ph + t*7)*k*.022*(1+t)
        c.put(qx, qy, WOOD+1 if k > 22 else ramp_+2)
        if k > 50: c.put(qx, qy+1, WOOD+2)
        if i % max(2, int(k*.045)) == 0 and i: torn(c, qx+k*.03, qy+rng.choice((-1, 1))*k*.03, k*.1*(1.15-.55*t), ramp_, rng.choice((1, 1, 2)), rng)

def row(c, v, off, znear, zfar, rng, top=1.45, low=.4, gap=.2, far=14, step=.2):
    n = Noise(rng.randrange(9999)); z = zfar; nextpost = zfar-.3
    while z > znear:
        xc = v.lane(z)+off; sx, sy, k = v.at(xc, 0, z); R = LEF if z*rng.uniform(.85, 1.15) > far else LEN; full = n(z*.55, off*3)
        if z <= nextpost:
            nextpost -= 2.1; x1, y1, _ = v.at(xc+rng.uniform(.0, .22), rng.uniform(1.45, 1.75), z); w = max(1, round(k*.05))
            c.line(sx, sy, x1, y1, WOOD+1, w)
            if w > 1: c.line(sx, sy, x1, y1, WOOD, max(1, w//3))
        if rng.random() < .25:
            x1, y1, _ = v.at(xc+rng.uniform(0, .15), .8, z); c.line(sx, sy, x1, y1, WOOD+2, max(1, round(k*.04)))
        if full > gap:
            for _ in range(9):
                q = rng.random()**.8*(.72+.5*full); hh = low+(top-low)*q
                px, py, kk = v.at(xc + rng.gauss(0, .17) + .30*q*q, hh, z)      # the whole row leans off the wind
                tone = 4-3.2*q*rng.uniform(.6, 1.1)+rng.uniform(-.5, .7)-(q > .88); tone = round(tone if rng.random() < .15 else max(1, tone))
                (torn if q > .55 or rng.random() < .4 else leaf0)(c, px, py, kk*.12*rng.uniform(.75, 1.25), R, tone, rng)
            if rng.random() < (.5 if k > 30 else .3):
                px, py, kk = v.at(xc+.15, low+(top-low)*rng.uniform(.6, 1.02), z); whip(c, px, py, kk, rng.uniform(.5, 1.05), R, rng)
        z -= step*(z/8+.12)

def grass(c, x, y, size, ramp_, rng, tone=1):
    for _ in range(rng.randint(4, 7)):
        L = size*rng.uniform(.6, 1.2); x0 = x+rng.uniform(-size*.35, size*.35); b = rng.uniform(.9, 1.35)
        for i in range(max(1, int(L))):
            t = i/max(1, L); c.put(x0+L*b*t**1.7, y-L*(t-.55*t*t), ramp_+min(3, tone+(t < .4)))

def dust(c, x, y, L, rng):
    """Dust lifted off the lane, drawn out along the wind."""
    ph = rng.uniform(0, 6)
    for i in range(int(L)):
        t = i/L; yy = y + math.sin(ph+t*5)*1.6 - 3*t
        if B[int(yy) % 4, i % 4] < 1.15*math.sin(math.pi*t):
            old = c.get(x+i, yy)
            if GRD <= old < GRD+5: c.put(x+i, yy, GRD)
            elif GRF <= old < GRF+5: c.put(x+i, yy, GRF)

# ---------------------------------------------------------------- her
def outline():
    """Half of her, from the shoulder down. The sleeves fall from her wrists nearly to the ground and open a little, like something folded."""
    a = curve([(0, 42), (7, 43), (14, 46), (19.5, 50.5), (22, 59), (22.6, 76), (23.4, 98), (25, 120), (27.5, 160), (30, 200), (32, 240), (33, 262)], 8)
    return a + [(-x, y) for x, y in a[::-1]]

def lady():
    c = Canvas(); yy, xx = np.mgrid[0:H, 0:W]; x, y = FX, FEET-TALL
    u = (xx+.5-x)/S; v = (yy-TOP+.5-y)/S; a = np.abs(u); g = lambda p, m, w: np.exp(-((p-m)/w)**2)
    poly = lambda p: mask(place(p, x, y, S)); side = lambda p: poly(p) | poly([(-i, j) for i, j in p])
    def tones(base, t, m, top): c.a[m] = (base+np.clip(np.round(t), 0, top).astype(int))[m]
    whole, m_head, neck = poly(outline()), poly(sym(head())), poly([(-4.6, 28), (4.6, 28), (5, 43), (11, 47), (-11, 47), (-5, 43)])
    c.a[poly(sym(curve([(0, -2), (8.5, -.8), (14, 5), (15.3, 15), (15.3, 30), (16.5, 50), (17, 80), (16, 112)], 8))) & ((v < 47) | (a > 10.5))] = HAIR+2
    # cloth with the sun behind it: dark where she stands in the light's way, bright at every edge, brighter the lower and thinner it gets
    w = np.interp(v, [44, 50, 59, 98, 120, 160, 200, 262], [8, 19, 22, 23.4, 25, 27.5, 30, 33]); q = u/w
    down = np.clip((v-110)/130, 0, 1)
    t = 4.3 - 3.6*np.abs(q)**2.4 - 2.3*down + .5*q
    for m, k in ((-.52, 1.0), (-.30, .9), (-.10, 1.1), (.12, .9), (.33, 1.1), (.54, 1.0)):
        t += k*(g(q, m, .045) - .9*g(q, m+.085, .045))*np.clip((v-112)/30, 0, 1)
    dress = whole & ~((a > 15.5) & (v > 46) & (v < 128))
    tones(GOLD, t, dress, 7)
    sleeve = side(curve([(16, 45), (14.5, 60), (14, 82), (12.5, 96), (5.5, 104)], 6)+[(4.5, 114)]+curve([(7, 122), (13, 150), (17.5, 190), (20, 236)], 8)+[(40, 236), (40, 44)]) & whole
    r = (a-13)/(w-13); ts = 3.4 - 2.7*np.clip(r, 0, 1)**1.6 - 1.7*np.clip((v-118)/110, 0, 1) + .3*q
    for m, k in ((.34, 1.0), (.62, .9), (.84, .8)): ts += k*(g(r, m, .075) - .7*g(r, m+.13, .075))*np.clip((v-108)/24, 0, 1)
    tones(GOLD, ts, sleeve, 7)
    inner = side(curve([(5, 112), (8, 122), (13.5, 150), (18, 190), (20.5, 236)], 8) + curve([(18.6, 236), (16, 190), (11, 150), (5.5, 124), (4, 114)], 8))
    tones(GOLD, 5.6-2.6*np.clip((v-120)/110, 0, 1), inner & whole, 7)                          # inside the sleeve's mouth
    arm = side(curve([(15.5, 47), (14, 61), (13.4, 82), (12, 95), (5.5, 102.5)], 6)+curve([(5.5, 104.3), (13.6, 97), (15.2, 82), (15.8, 61), (17.3, 47)], 6))
    tones(GOLD, np.full_like(u, 5.3), arm & whole, 7)
    c.a[neck & (v < 47)] = SKIN+2
    c.a[((u/10.6)**2+((v-42)/10)**2 < 1) & (v > 43) & whole] = GOLD+1
    c.a[((u/8.7)**2+((v-42)/8)**2 < 1) & (v > 38)] = SKIN+2
    c.a[neck & (v > 31) & (v < 39)] = SKIN+4
    # her face has the light of the path on it, from below and in front
    nx = u/13.5; tones(SKIN, 1.9 + .9*np.clip((np.abs(nx)-.55)/.4, 0, 1)*(u > 0) - .9*np.clip((-nx-.45)/.5, 0, 1), m_head, 4)
    top_ = m_head & ((v < 4.0+.075*u*u+.0016*a**3.3) | (a > 11.0)); c.a[top_] = HAIR+1
    c.a[top_ & (np.abs(np.hypot(u, v-15)-11.5) < .9) & (v < 11)] = HAIR+4
    ox, oy = FX, int(y)
    pic = [  # her head, by hand: H hair, 0-4 skin, b brow, L lid, e w eye, m the line of her smile, u l lips
      "....HHHHHH....", "..HHHHHHHHHH..", ".HHHHH22HHHHH.", ".HHHH2222HHHH.", ".HHH222222HHH.", "HHH12222222HHH", "HH12bb22bb22HH", "HH1b222222b3HH",
      "HH1222222223HH", "HH1LLL22LLL3HH", "HH1wew22wew3HH", "HH1112122223HH", "HH1122122223HH", "HH1122332223HH", "HH1m222222m3HH", "HH12muuuum23HH",
      "HHH22mmmm23HHH", "HHH22llll33HHH", "HHHH222233HHHH", "HHHHH3333HHHHH",
    ]
    key = {"H": HAIR+1, "b": SKIN+4, "L": FACE, "e": FACE+1, "w": FACE+2, "m": FACE+3, "u": FACE+4, "l": FACE+5}
    for j, rw in enumerate(pic):
        for i, ch in enumerate(rw):
            if ch != ".": c.put(ox-7+i, oy+j, key[ch] if ch in key else SKIN+int(ch))
    for i, j in ((-4, 2), (-5, 3), (-5, 4), (-3, 1), (4, 3), (4, 4), (3, 2)): c.put(ox+i, oy+j, HAIR+4)
    # hands, one over the other
    hy_ = oy+int(107*S)
    for j, rw in enumerate([".122222.", "11123222", "11132322", ".112222."]):
        for i, ch in enumerate(rw):
            if ch != ".": c.put(ox-4+i, hy_+j, SKIN+int(ch))
    # one long fall of hair in front of her shoulder, as straight as a plumb line
    fall = (u > 9.4+np.clip((v-44)/40, 0, 1)*1.5) & (u < 15.8-np.clip((v-50)/44, 0, 1)*3.2) & (v > 27) & (v < 96)
    c.a[fall] = HAIR+2; c.a[fall & (np.abs(u-12.3) < .9)] = HAIR+1
    # the last light down every edge of her
    A = c.a; solid = A > 0; out = np.zeros_like(solid)
    out[:, 1:] |= solid[:, 1:] & ~solid[:, :-1]; out[:, :-1] |= solid[:, :-1] & ~solid[:, 1:]; out[1:] |= solid[1:] & ~solid[:-1]
    edge2 = np.zeros_like(out); edge2[:, 1:] |= out[:, :-1]; edge2[:, :-1] |= out[:, 1:]; edge2 &= solid & ~out
    hair = (A >= HAIR) & (A < FACE)
    A[out & hair] = HAIR+5; A[edge2 & hair & (B < .55)] = HAIR+4; A[out & (A < SKIN)] = GOLD; A[edge2 & (A < SKIN) & (A > GOLD+1)] = GOLD+1
    # and her hem comes apart into the light, never reaching the dust
    fade = np.clip((v-212)/44, 0, 1)**1.25 + .25*np.clip((v-214)/40, 0, 1)*np.abs(q)
    A[(fade > B*.96+.02) & solid] = 0
    return c

def glow_mask():
    """Where the light round her is: behind her, and pooled on the path under her hem."""
    yy, xx = np.mgrid[0:H, 0:W]; X = xx-SUN[0]; Y = yy-TOP-SUN[1]
    sun = np.exp(-(np.hypot(X*.95, Y*1.0)/58)**1.5)*1.0
    halo = .74*np.exp(-((xx-FX)/30)**2 - ((yy-TOP-(FEET-62))/74)**2)
    pool = 1.15*np.exp(-((xx-FX)/38)**2 - ((yy-TOP-FEET+5)/11)**2)
    return np.maximum(np.maximum(sun, halo), pool)

def scene():
    rng = random.Random(11); c = Canvas(); hy = HZ
    v = View(250, 103, hy, 2.0, 0, 0, lambda z: .33, 1.0)
    steps = 12
    yy, xx = np.mgrid[0:H, 0:W]; yv = yy-TOP
    t = np.clip((yv+TOP)/(hy+TOP), 0, 1)**1.25*.80 + .34*np.exp(-np.hypot((xx-SUN[0])*.62, (yv-SUN[1])*1.1)/62)
    s = np.clip(t*(steps-1), 0, steps-1.001); i = s.astype(int); c.a[:] = SKY+i+((s-i) > B*.9+.05)
    for x, y, L, h in ((-30, -60, 170, 3), (120, -38, 150, 3), (-10, 8, 90, 2), (150, 74, 120, 3), (-30, 84, 100, 3), (170, 96, 90, 2), (-10, 103, 60, 2)):
        for j in range(h):                                  # clouds pulled out along the wind
            a0 = x+rng.uniform(0, L*.3)+j*4; c.line(a0, y+j, x+L-rng.uniform(0, L*.2)+j*5, y+j, HILL+5 if y < 60 else HILL+6)
    r = 15
    for j in range(-r, r+1): w = math.sqrt(r*r-j*j); c.line(SUN[0]-w, SUN[1]-6+j, SUN[0]+w, SUN[1]-6+j, HILL+7)
    nz = Noise(5)
    for base, amp, fr, k in ((117, 12, .016, 0), (125, 9, .027, 1)):
        for x in range(W):
            dip = 7*math.exp(-((x-SUN[0])/34)**2)
            for y in range(int(base+dip+(nz(x*fr*2, k*9+.5)-.5)*2*amp), hy+14): c.put(x, y, HILL+k)
    for x, h in ((22, 42), (31, 56), (40, 34), (212, 50), (223, 34)): cypress(c, x, hy+4, h, HILL+2, h*.34)
    ground(c, v, 60, rng, .9, 14, lambda X, z: 1.9*min(1, max(0, (abs(X)-.72)/.5)) + .5*(abs(abs(X)-1.35) < .3))
    for i in (5, 4, 3, 2, 1, 0):
        for sgn in (-1, 1): row(c, v, sgn*(1.38+2.4*i), 1.62, 44, rng)
    spots = sorted(((rng.uniform(1.7, 15), rng.choice((-1, 1))*min(2.0, .66+abs(rng.gauss(0, .5)))) for _ in range(200)), reverse=True)
    for z, X in spots: x, y, k = v.at(v.lane(z)+X, 0, z); grass(c, x, y, k*.24, LEF if z > 14 else LEN, rng, 1)
    for _ in range(13): yy_ = rng.uniform(FEET+6, 440); dust(c, rng.uniform(-10, 200), yy_, rng.uniform(40, 110), rng)
    def gust(x0, y0, x1, y1, n, spread, sizes):
        for i in range(n):
            t = (i+rng.uniform(-.4, .4))/n; torn(c, x0+(x1-x0)*t, y0+(y1-y0)*t-12*math.sin(t*3.1)+rng.gauss(0, spread), rng.choice(sizes), LEN, rng.choice((0, 1, 1)), rng)
    gust(-5, 176, 90, 100, 9, 7, (4, 5, 7)); gust(160, 190, 262, 92, 15, 8, (4, 5, 5, 7)); gust(150, 330, 255, 290, 8, 9, (7, 9, 9)); gust(0, 400, 120, 372, 6, 8, (7, 9))
    sh = np.zeros((H, W), bool); z0 = v.f*v.eye/(FEET-hy); z1 = v.f*v.eye/(441-hy)
    for y in range(FEET, H-TOP):
        z = v.f*v.eye/(y-hy); t = (z0-z)/(z0-z1); k = S*(y-hy)/(FEET-hy)
        for x in range(W):
            X = (x-(FX+(y-FEET)*.14))/k; V = 250*(1-t)+1
            if B[y % 4, x % 4] > (y-FEET+1-abs(x-FX)*.10)/15: continue
            if silhouette(X*1.08, V): sh[y+TOP, x] = True
    sun = {**ramp(SKY, "1f1a36","2b1f42","3d274b","552f52","703a55","8d4654","a95650","c56d4a","db894c","eba75a","f6c676","fde3a4"),
           **ramp(HILL, "6b3d4c","472b3d","2b1b2d","20162a","000000","7a3f55","d0755a","fff3cf"),
           **ramp(GRD, "ebb766","d1934f","ab6f42","804e38","593530"), **ramp(GRF, "e0a35c","c4824e","9a5c43","71443c","4f3036"),
           **ramp(LEN, "e6b452","9c963f","627234","3e502e","293828","1b2523"), **ramp(LEF, "d49d52","907d43","5f663d","434e37","343b31","282c2d"),
           **ramp(WOOD, "c98f54","714a36","3e2a2a","2a1d23")}
    lit = {**ramp(SKY, "3d274b","552f52","703a55","8d4654","a95650","c56d4a","db894c","eba75a","f6c676","fbd68c","fde3a4","fff3cf"),
           **ramp(HILL, "a8624f","85483f","6b3a3a","4b2b34","000000","c56d4a","eba75a","fffbe8"),
           **ramp(GRD, "fff0bd","fbd98c","e6b466","c98c50","a06a44"), **ramp(GRF, "fde3a4","f2c276","d59a5a","b07a4e","85583f"),
           **ramp(LEN, "fbdc84","d6b854","9c9340","70733a","545a35","40452f"), **ramp(LEF, "f6c676","cfa456","9a8648","74693f","5c5639","484535"),
           **ramp(WOOD, "eebb72","b07a4e","7a5040","553a38")}
    dark = {**{k: h for k, h in sun.items() if k < GRD}, **ramp(GRD, "54324a","472b44","3b243b","2f1d31","251829"), **ramp(GRF, "5b3850","4d3049","40283f","332035","281a2c"),
           **ramp(LEN, "463f42","343539","272d32","1e2429","171b21","11141a"), **ramp(LEF, "463f42","343539","272d32","1e2429","171b21","11141a"), **ramp(WOOD, "503f3c","38262c","271b23","1c131b")}
    her = {**ramp(GOLD, "fff6d2","ffe49a","f9c865","e6a84c","c98940","a86b36","84512f","5f3b29"), **ramp(SKIN, "e59a5c","bd7648","9a5b39","733f29","4b2a1f"),
           **ramp(HAIR, "b06a3c","33222a","251920","180f17","8a5038","f0b060"), **ramp(FACE, "2a1518","1f1115","e6c08f","47201b","7e3a30","b0604a")}
    return c, sh, lady(), sun, lit, dark, her

if __name__ == "__main__":
    os.makedirs(f"{OUT}/layers", exist_ok=True); D.OUT = OUT
    c, sh, L, sun, lit, dark, her = scene()
    bg = paint(c.a, sun); gl = paint(c.a, lit); gl[glow_mask() <= B*.84+.15] = 0; sd = paint(c.a, dark); sd[~sh] = 0; la = paint(L.a, her)
    for n, arr in (("vineyard", bg), ("glow", gl), ("shadow", sd), ("lady", la)): save(f"layers/3-evening-light-{n}", arr)
    phone([bg, gl, sd, la]).save(f"{OUT}/3-evening-light.png")

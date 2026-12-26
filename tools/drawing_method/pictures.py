"""The diagrams in docs/DRAWING-METHOD.md, drawn from the same numbers the game uses.

    python3 tools/drawing_method/pictures.py
Writes docs/drawing-method/{geometry-walls,geometry-objects,worked-example,special-cases}.png.
The game pictures beside them are crops of tools/drawing_method/capture.sh captures.
"""
from objects import *
from PIL import ImageFont
OUT = ROOT + "/docs/drawing-method/"
F = lambda s: ImageFont.load_default(s)
BG, INK, DIM, FLOOR = (24, 24, 28), (236, 232, 222), (160, 156, 148), (196, 164, 112)
CAP, FACE, SIDE, LIP, LIP2, EDGE, JOINT, RED = (122, 94, 56), (86, 64, 40), (164, 122, 70), (240, 190, 112), (140, 104, 60), (62, 44, 28), (112, 82, 48), (255, 96, 80)
T, W, STEP = 32, 6, 3                         # cell, strip width, rows the cut falls per column

def cell(back, front, corner=False):
    """One wall cell as the game lays it out: colour per art pixel."""
    g = [[CAP if v < 16 or not front else FACE for x in range(T)] for v in range(T)]
    for v in range(16 if front else T): g[v][T - W - 1] = LIP
    for i in range(W):
        top = i * STEP if back else 0; end = T - (W - 1 - i) * STEP if front else T
        for v in range(T):
            x = T - W + i
            if v < top: g[v][x] = FLOOR
            elif v < end:
                line = i > 0 and ((back and v < top + STEP) or (front and v >= end - STEP))
                e = min(v if back else T, T - 1 - v if front else T)
                g[v][x] = EDGE if line else LIP2 if i == 0 else JOINT if e == 17 else SIDE
    return g

def closed():
    """The cell above a strip that runs north into another wall's face, with that wall beside it."""
    g = [[CAP if v < 16 else (CAP if x < T - W else FACE) for x in range(T)] for v in range(T)]
    for v in range(16, T):
        g[v][T - W - 1] = LIP
        for i in range(W):
            e = 16 + int(round((i + .5) * 16 / W))
            if v >= e: g[v][T - W + i] = EDGE if v - e < 2 and i > 0 else LIP2 if i == 0 else SIDE
    return g

def paint(im, g, X, Y, z, grid=True):
    d = ImageDraw.Draw(im)
    for v, r in enumerate(g):
        for x, c in enumerate(r): d.rectangle([X + x * z, Y + v * z, X + x * z + z - 1 - grid, Y + v * z + z - 1 - grid], fill=c)

def walls():
    z = 11; S = T * z; G = 100; im = Image.new("RGB", (3 * (S + G) + 20, 2 * (S + 120) + 30), BG); d = ImageDraw.Draw(im)
    P = [("1. Back end open", cell(1, 0), ["The side starts 0, 3, 6, 9, 12, 15 rows", "down in its six columns. Floor shows past it."]),
         ("2. Front end open", cell(0, 1), ["The side's last rows: 16, 19, 22, 25, 28, 31.", "The front stones run on under the line."]),
         ("3. One square thick", cell(1, 1), ["Both cuts in one cell: a clean leaning", "band, 17 rows tall in every column."]),
         ("4. Middle of a long wall", cell(0, 0), ["No cut. Roof to the lip, then six", "columns of side, straight down."]),
         ("5. Closed corner: the cell above", closed(), ["The strip below runs into a wall's face. The", "side goes on up to that wall's lip."])]
    for n, (t, g, note) in enumerate(P):
        X, Y = 20 + (n % 3) * (S + G), 44 + (n // 3) * (S + 120)
        d.text((X, Y - 34), t, font=F(22), fill=INK); paint(im, g, X, Y, z)
        for k, l in enumerate(note): d.text((X, Y + S + 8 + 22 * k), l, font=F(17), fill=DIM)
        x1 = X + (T - W) * z
        if n == 0: d.line([(x1, Y), (X + S, Y + 18 * z)], fill=RED, width=2)
        if n == 1: d.line([(x1, Y + 14 * z), (X + S, Y + S)], fill=RED, width=2)
        if n == 2: d.line([(x1, Y), (X + S, Y + 18 * z)], fill=RED, width=2); d.line([(x1, Y + 14 * z), (X + S, Y + S)], fill=RED, width=2)
        if n in (1, 2):
            for a, b, l in ((0, 16, "roof 16"), (16, 32, "front 16")):
                d.line([(X + S + 8, Y + a * z + 3), (X + S + 8, Y + b * z - 3)], fill=INK, width=2); d.text((X + S + 14, Y + (a + 7) * z), l, font=F(15), fill=INK)
        if n == 3:
            d.line([(x1, Y - 6), (X + S, Y - 6)], fill=INK, width=2); d.text((x1 + 2, Y - 26), "side 6", font=F(16), fill=INK)
    X, Y = 20 + 2 * (S + G), 44 + S + 120; d.text((X, Y - 34), "Key (32 by 32 art pixels)", font=F(22), fill=INK)
    for k, (c, l) in enumerate(((CAP, "roof: the wall's own art, untouched"), (FACE, "front: the wall's own art, untouched"), (LIP, "the roof's last column, lit"), (LIP2, "the side's first column, half lit"), (SIDE, "side: the front's stones, turned"), (JOINT, "the seam that closes the plain end stone"), (EDGE, "the cut's dark edge, 1 px wide, 3 per step"), (FLOOR, "real floor, showing past the cut"), (RED, "the one slope, at every end"))):
        d.rectangle([X, Y + 10 + k * 40, X + 28, Y + 38 + k * 40], fill=c); d.text((X + 40, Y + 14 + k * 40), l, font=F(17), fill=INK)
    im.quantize(128, dither=0).save(OUT + "geometry-walls.png", optimize=True)

def objects_():
    im = Image.new("RGB", (1240, 520), BG); d = ImageDraw.Draw(im); z = 14
    w, h, D = 16, 12, 17; t = rn(K * D); X, Y = 60, 400
    q = lambda x, y: (X + x * z, Y - y * z)
    d.polygon([q(0, h), q(w, h), q(w + t, h + t), q(t, h + t)], fill=(188, 146, 88)); d.polygon([q(w, 0), q(w + t, t), q(w + t, h + t), q(w, h)], fill=(96, 70, 42))
    d.rectangle([q(0, h), q(w, 0)], fill=(142, 106, 62)); d.text(q(4.2, 6.6), "FRONT\nas drawn", font=F(20), fill=INK); d.text(q(6.5, 16), "TOP  x1.3", font=F(19), fill=(30, 22, 14))
    d.text(q(w + .6, 9.4), "SIDE\nx0.66", font=F(17), fill=INK); d.line([q(w, 0), q(w + t, t)], fill=RED, width=4); d.line([q(w, 0), q(w + t, 0)], fill=RED, width=2); d.line([q(w + t, 0), q(w + t, t)], fill=RED, width=2)
    d.text(q(w + .6, -.4), "6 right", font=F(17), fill=RED); d.text(q(w + t + .5, 4), "6 up", font=F(17), fill=RED); d.text(q(0, -1.6), "16 wide, 12 tall, 17 deep", font=F(18), fill=DIM)
    d.text((40, 20), "A box, slim oblique", font=F(26), fill=INK); x = 520
    for k, l in enumerate(("A point d deep is drawn 0.354 d right and 0.354 d up,", "rounded to whole pixels. The slanted line is then", "half as long as the true depth.")): d.text((x, 80 + 28 * k), l, font=F(20), fill=INK)
    for k, row in enumerate((("true depth", 3, 5, 8, 11, 14, 17, 20, 22),)):
        for c, v in enumerate(row): d.text((x + (0 if c == 0 else 100 + c * 62), 200), str(v), font=F(20), fill=INK)
    for c, v in enumerate(("right and up",) + tuple(rn(K * v) for v in (3, 5, 8, 11, 14, 17, 20, 22))): d.text((x + (0 if c == 0 else 100 + c * 62), 232), str(v), font=F(20), fill=RED if c else INK)
    for k, l in enumerate(("Against a wall: at most 8 deep, so 3 px.", "In the open: a chair 14, a chest 14, a table 22.", "Top edge of the front: 1 px lighter (x1.12). Right edge: x0.8.", "Far edge of top and side, and the outline at the foot: x0.62 to 0.66.", "No black outline anywhere.")): d.text((x, 290 + 30 * k), l, font=F(18), fill=DIM)
    im.quantize(128, dither=0).save(OUT + "geometry-objects.png", optimize=True)

def big(f, s, z, bg=(112, 98, 82)):
    a = Image.alpha_composite(Image.fromarray(f), Image.fromarray(s)); a = a.resize((a.width * z, a.height * z), 0)
    o = Image.new("RGB", a.size, bg); o.paste(a, (0, 0), a); return o

def table_steps():
    """The worked example: table(), one step at a time. Same calls, same numbers as objects.table."""
    global rng
    x, w = 8, 42; oak, dark = (118, 90, 56), (88, 66, 42)
    legs_b = lambda o: [o.part(R(3, 11, dark, "woodv"), lx, d=18, D=3) for lx in (x + 2, x + w - 5)]
    legs_f = lambda o: [o.part(R(3, 11, oak, "woodv"), lx, d=1, D=3) for lx in (x + 1, x + w - 4)]
    slab = lambda o: o.part(R(w, 3, oak, "woodh"), x, z=11, d=0, D=22)
    def things(o):
        o.part(R(6, 2, PAPER), x + 7, z=14, d=8, D=6, seam=False); o.round(6, 4, x + 20, BRASS, z=14, d=8, kind="iron", lid=(84, 56, 30))
        o.part(R(2, 5, WAX), x + 32, z=14, d=8, D=2); o.dot(x + 32, 20, FLAME, 8).dot(x + 32, 21, FLAME, 8)
    S = [("1. The front, flat: a slab 42 by 3 on two legs 3 by 11", None), ("2. Back legs first: 18 back, so 6 right and 6 up", [legs_b]),
         ("3. Front legs: 1 back. Each leg is 3 deep", [legs_b, legs_f]), ("4. The slab: 11 up, 22 deep. Its top appears", [legs_b, legs_f, slab]),
         ("5. Things on it: 14 up and 8 back, in the middle", [legs_b, legs_f, slab, things]), ("6. The shade at the foot. Never a cast shadow", "shade")]
    z = 9; im = Image.new("RGB", (2 * (64 * z + 14) + 10, 3 * (32 * z + 44) + 10), BG); d = ImageDraw.Draw(im)
    full = Obj(64, 32); [q(full) for q in (legs_b, legs_f, slab, things)]; x0 = None
    for n, (t, q) in enumerate(S):
        X, Y = 10 + (n % 2) * (64 * z + 14), 40 + (n // 2) * (32 * z + 44); d.text((X, Y - 30), t, font=F(20), fill=INK)
        o = Obj(64, 32)
        if q is None: o.part(R(3, 11, oak, "woodv"), x + 1); o.part(R(3, 11, oak, "woodv"), x + w - 4); o.part(R(w, 3, oak, "woodh"), x, z=11)
        else: [k(o) for k in (q if q != "shade" else (legs_b, legs_f, slab, things))]
        o.cls[:, np.where(full.cls.any(0))[0][0]] += 0
        a = np.where(full.cls.any(0))[0]; c0 = int(a[0] - (64 - (a[-1] - a[0] + 1)) // 2)      # every step on the finished table's own canvas
        f = np.zeros((32, 64, 4), np.uint8); cl = o.cls[-32:, c0:c0 + 64]; f[cl > 0, :3] = o.rgb[-32:, c0:c0 + 64][cl > 0]; f[cl > 0, 3] = 255
        b = big(f, np.zeros_like(f), z)
        if q == "shade":
            k = contact(f[..., 3] > 10)[8:40, 8:72]; under = Image.new("RGBA", (64, 32), (112, 98, 82, 255)); under.alpha_composite(Image.fromarray(k)); under.alpha_composite(Image.fromarray(f)); b = under.convert("RGB").resize((64 * z, 32 * z), 0)
        im.paste(b, (X, Y))
    im.quantize(128, dither=0).save(OUT + "worked-example.png", optimize=True)

def sheet():
    N = dict(barricade_x="Leaning: crossed stakes, each beam its own depth. NOT SOLVED", barricade_l="Leaning: a frame. NOT SOLVED", table="Built from parts: legs, slab, floor between", chair="Built from parts",
             candelabra="Thin: poles 2 deep, wide base", weapon_rack="Against a wall: 5 deep plus a ledge", banner="Hung: front and rod, no shade", rubble="Ragged: many small lumps", tombstone="A slab on a base",
             anvil="Square on round", shelf="Against a wall: 8 deep", stone="Tall: two tiles high", altar="Wide: two tiles", chest="A box", barrel="Round: oval lid, no side")
    z = 5; im = Image.new("RGB", (4 * 330 + 10, 5 * 226 + 200), BG); d = ImageDraw.Draw(im); x = y = 10; col = 0
    for n, f, s in finished():
        b = big(f, s, z); X, Y = 10 + col * 330, y; im.paste(b, (X, Y + (0 if b.height > 170 else 0)))
        words = N[n].split(" "); lines = [""]
        for wd in words:
            if len(lines[-1]) + len(wd) > 34: lines.append("")
            lines[-1] += wd + " "
        for k, l in enumerate(lines): d.text((X, Y + b.height + 4 + 18 * k), l, font=F(16), fill=INK)
        col += 1
        if col == 4: col = 0; y += 226 if n != "stone" and n != "anvil" else 226
        if n == "stone": pass
    im.crop((0, 0, im.width, y + 230)).quantize(128, dither=0).save(OUT + "special-cases.png", optimize=True)

if __name__ == "__main__": walls(); objects_(); table_steps(); sheet()

"""People, creatures and small items, as code. The rules are docs/DRAWING-METHOD.md, section 12.

A figure is a stack of PARTS in the room's own space, in art pixels:
    x  to the right of the middle      z  up from the floor      d  back from us (minus is nearer)
K = 0 draws it straight on, like a wall's front. K = 0.354 draws it by the furniture's rules (docs/DRAWING-METHOD.md, 5 and 6):
  - a part d deep sits K*d to the right and K*d up, so a far foot or shoulder is up and to the right of the near one
  - FLAT parts (a chest plate, a buckle, a scroll's cut end) slant and show their right side
  - ROUND parts (heads, limbs, flasks) never lean. They stay upright and show their top as a barrel shows its lid
The pose, the size and the grips are numbers. A second frame or a second creature is new numbers, not a new drawing.
"""
import numpy as np

SLIM, LID = 0.354, 0.4                                      # the slant, and how much of a round top shows
SS = 4                                                      # samples per pixel, each way
TONES = np.array([.46, .64, .82, 1.0, 1.2])                 # five tones a material, no more
LIP = 1.5                                                   # the lit edge along the top of the head and shoulders, as walls and objects have one
V = lambda *a: np.array(a, float)
norm = lambda q: np.linalg.norm(q, axis=-1)


class Fig:
    def __init__(s, near=0., lip=LIP): s.parts, s.grips, s.dots, s.stamps, s.near, s.lip = [], {}, [], [], near, lip       # near: how close the nearest foot is
    # Every part: a color, a name (seams are drawn where two names meet), and lift (lighter or darker than its color).
    # `make` gets `at`, which moves a point to its place in the picture, and returns the distance to the part's surface.
    def _add(s, make, col, grp, lift=1.0, flat=False): s.parts.append((make, V(*col), grp, lift, flat)); return s
    def limb(s, a, b, ra, rb, col, grp, deep=1., **k):
        """A tapered round limb from a to b. deep < 1 makes it shallower than it is wide."""
        def make(at):
            sc = V(1, 1, 1 / deep); A, B = at(a) * sc, at(b) * sc; ab = B - A; L = max(ab @ ab, 1e-6)
            def f(p):
                q = p * sc; t = np.clip(((q - A) @ ab) / L, 0, 1); return norm(q - A - t[..., None] * ab) - (ra + (rb - ra) * t)
            return f
        return s._add(make, col, grp, **k)
    def rod(s, a, b, r, col, grp, **k):
        """A round rod with flat ends. r may be two numbers, one for each end."""
        r = np.broadcast_to(r, 2).astype(float)
        def make(at):
            A, B = at(a), at(b); L = norm(B - A); ax = (B - A) / L
            def f(p):
                q = p - A; t = q @ ax; return np.maximum(norm(q - t[..., None] * ax) - (r[0] + (r[1] - r[0]) * np.clip(t / L, 0, 1)), np.maximum(-t, t - L))
            return f
        return s._add(make, col, grp, **k)
    def ball(s, c, r, col, grp, **k):
        r = V(*r)
        def make(at): C = at(c); return lambda p: (norm((p - C) / r) - 1) * r.min()
        return s._add(make, col, grp, **k)
    def blob(s, balls, melt, col, grp, **k):
        """Several balls run together into one soft skin. balls: (center, radii). melt: how many px they reach for each other."""
        def make(at):
            B = [(at(c), V(*r)) for c, r in balls]
            def f(p):
                e = np.stack([(norm((p - C) / r) - 1) * r.min() for C, r in B]); return -melt * np.log(np.exp(-np.clip(e, -40, 40) / melt).sum(0))
            return f
        return s._add(make, col, grp, **k)
    def box(s, c, h, col, grp, r=.6, tilt=0., lean=0., **k):
        """A plate or a strap, half sizes h. tilt turns it in the picture (degrees, clockwise), lean tips its top away from us."""
        h = V(*h) - r; t, l = np.radians(tilt), np.radians(lean); ct, st, cl, sl = np.cos(t), np.sin(t), np.cos(l), np.sin(l)
        def make(at):
            C = V(*c)
            def f(p):
                q = p - C; x = q[..., 0] * ct - q[..., 1] * st; z = q[..., 0] * st + q[..., 1] * ct; d = q[..., 2]
                z, d = z * cl + d * sl, -z * sl + d * cl; a = np.abs(np.stack([x, z, d], -1)) - h
                return norm(np.maximum(a, 0)) + np.minimum(a.max(-1), 0) - r
            return f
        return s._add(make, col, grp, flat=True, **k)
    def skirt(s, z0, z1, w0, w1, dp, col, grp, x=0., d=0., split=0., **k):
        """A hanging cone of cloth or hide, from half width w1 at height z1 down to w0 at z0."""
        def make(at):
            o = at((x, 0, d))
            def f(p):
                X, Z, D = p[..., 0] - o[0], p[..., 1] - o[1], p[..., 2] - o[2]
                t = np.clip((Z - z0) / (z1 - z0), 0, 1); w = w0 + (w1 - w0) * t
                e = np.maximum((np.sqrt((X / w) ** 2 + (D / (w * dp)) ** 2) - 1) * w * dp * .8, np.maximum(z0 - Z, Z - z1))
                return np.where((np.abs(X) < split * (1 - t)) & (D < 0), np.maximum(e, .4), e) if split else e
            return f
        return s._add(make, col, grp, **k)
    def grip(s, name, p): s.grips[name] = V(*p); return s                                      # where a hand, a hip or a back is
    def dot(s, p, col): s.dots.append((V(*p), V(*col))); return s                              # one pixel, set by hand

    def stamp(s, p, rows, key, on=None):
        """A small picture set by hand, its middle at p: a face, where every pixel counts. key: letter -> color, None for a hole. '.' is left as it is.
        on: only over the parts whose names are in it, so that a shield in front stays in front."""
        s.stamps.append((V(*p), rows, key, on)); return s

    def draw(s, W=48, H=56, K=SLIM, foot=2):
        """RGBA, W x H. The nearest foot stands `foot` px above the bottom, x = 0 is the middle."""
        n = SS; drop = K * s.near; kz = LID if K else 0.
        U, Z = np.meshgrid((np.arange(W * n) + .5) / n - W / 2, H - foot - (np.arange(H * n) + .5) / n + drop)
        shift = lambda p: V(p[0] + K * p[2], p[1] + (K - kz) * p[2], p[2])
        near = np.full(U.shape, 1e9); who = np.full(U.shape, -1); tone = np.zeros(U.shape); u, z = U.ravel(), Z.ravel(); fns = []
        for i, (make, col, g, lift, flat) in enumerate(s.parts):                               # walk back from us until each part is met; the nearest wins
            fn = make(shift); fns.append(fn); a, b = (K, K) if flat else (0., kz)
            iy, tt = np.arange(U.size), np.full(U.size, -16.); t = np.full(U.size, 1e9)
            for step in range(70):
                q = fn(np.stack([u[iy] - a * tt, z[iy] - b * tt, tt], -1)); h = q < .03; t[iy[h]] = tt[h]
                keep = ~h & (tt < 18) & (q < 40); tt = tt + np.maximum(q * .7, .04); iy, tt = iy[keep], tt[keep]
                if not len(iy): break
            t = t.reshape(U.shape); m = t < near; near[m] = t[m]; who[m] = i
        for i, (make, col, g, lift, flat) in enumerate(s.parts):
            m = who == i
            if not m.any(): continue
            a, b = (K, K) if flat else (0., kz); q = np.stack([U[m] - a * near[m], Z[m] - b * near[m], near[m]], -1); e = .15
            N = np.stack([fns[i](q + V(*o) * e) - fns[i](q - V(*o) * e) for o in ((1, 0, 0), (0, 1, 0), (0, 0, 1))], -1); N /= norm(N)[..., None] + 1e-9
            nx, nz = N[:, 0], N[:, 1]; dn = np.clip(-nz, 0, 1)
            if K: t = 1 + .26 * np.clip(nz, 0, 1) ** 1.3 - .46 * np.clip(nx, 0, 1) ** 1.4 - .34 * dn - .16 * np.clip(-nx, 0, 1) ** 2     # top light, right side dark
            else: t = 1.06 - .42 * np.abs(nx) ** 2 + .12 * np.clip(nz, 0, 1) - .34 * dn                                                # both edges dark
            tone[m] = t * lift
        cell = lambda a: a.reshape(H, n, W, n).transpose(0, 2, 1, 3).reshape(H, W, n * n)
        cw, ct, cn = cell(who), cell(tone), cell(near); pid = np.full((H, W), -1); dep = np.full((H, W), 1e9); tn = np.zeros((H, W))
        for y, x in np.argwhere((cw >= 0).sum(-1) >= n * n * .46):
            w = cw[y, x]; ids, c = np.unique(w[w >= 0], return_counts=True); i = ids[np.argmax(c)]; q = w == i
            pid[y, x], dep[y, x], tn[y, x] = i, cn[y, x][q].mean(), ct[y, x][q].mean()
        F = lambda y, x: 0 <= y < H and 0 <= x < W and pid[y, x] >= 0
        for y, x in np.argwhere(pid >= 0):                                                     # no burrs: a pixel hanging on by one side goes, if its part has others
            if sum(bool(F(*p)) for p in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1))) <= 1 and (pid == pid[y, x]).sum() > 6: pid[y, x] = -1
        out = np.zeros((H, W, 4), np.uint8); top = np.where((pid >= 0).any(1))[0][0]
        for y, x in np.argwhere(pid >= 0):
            i = pid[y, x]; t = tn[y, x]
            for yy, xx, k in ((y - 1, x, .70), (y, x - 1, .78), (y, x + 1, .78), (y + 1, x, .86)):         # a nearer part shades the one behind it
                if F(yy, xx) and s.parts[pid[yy, xx]][2] != s.parts[i][2] and dep[yy, xx] < dep[y, x] - .5: t *= k; break
            if not F(y + 1, x) or not F(y, x - 1): t *= .74                                                # the left and foot edge, as on objects. No black line
            t = TONES[np.argmin(np.abs(TONES - t))]
            if not F(y - 1, x) and y < top + .42 * (H - foot - top) and s.parts[i][1] @ V(.3, .59, .11) > 24: t = min(max(t, 1.) * s.lip, max(1., 200 / (s.parts[i][1] @ V(.3, .59, .11))))     # the lip; bone and cloth are bright enough already
            c = s.parts[i][1] * t
            out[y, x, :3] = np.clip(c * (V(.96, .98, 1.08) if t < .7 else V(1.03, 1.0, .95) if t > 1.1 else 1.), 0, 255); out[y, x, 3] = 255
        s.by_hand = np.zeros((H, W), bool)                                                     # which pixels were set by hand: faces, eyes, a wand's head
        out = _tidy(out); spot = lambda p: (p[0] + K * p[2] + W / 2, H - foot + drop - p[1] - K * p[2])
        for p, c in s.dots:
            x, y = (int(np.floor(q)) for q in spot(p))
            if F(y, x): out[y, x, :3] = c; s.by_hand[y, x] = True
        for p, rows, key, on in s.stamps:
            x0, y0 = (int(round(q)) for q in spot(p)); x0 -= len(rows[0]) // 2; y0 -= len(rows) // 2
            for j, row in enumerate(rows):
                for i, ch in enumerate(row):
                    if ch != '.' and 0 <= y0 + j < H and 0 <= x0 + i < W and (on is None or pid[y0 + j, x0 + i] < 0 or s.parts[pid[y0 + j, x0 + i]][2] in on):
                        out[y0 + j, x0 + i] = 0 if key[ch] is None else (*np.clip(key[ch], 0, 255), 255); s.by_hand[y0 + j, x0 + i] = True
        s.at = {k: tuple(round(float(q), 1) for q in spot(p)) for k, p in s.grips.items()}
        return out


def _tidy(a):
    """No specks: a pixel lighter or darker than all four neighbors takes the color of the closest one."""
    b = a.copy(); H, W = a.shape[:2]; L = a[..., :3] @ V(.3, .59, .11)
    for y, x in np.argwhere(a[..., 3] > 0):
        q = [p for p in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)) if 0 <= p[0] < H and 0 <= p[1] < W and a[p][3]]
        if len(q) == 4 and (all(L[p] - L[y, x] > 22 for p in q) or all(L[y, x] - L[p] > 22 for p in q)): b[y, x] = a[min(q, key=lambda p: abs(L[p] - L[y, x]))]
    return b


def shade(a, foot=2, rows=4):
    """The soft dark patch under a figure: contact() from oblique.py, but only under what really touches the floor. A hem, a
    sheath or a hanging fist casts none. Same file rule as an object: 48 tall and 16 wider, 8 px past the picture on every side."""
    from oblique import contact
    m = a[..., 3] > 0; low = m.copy(); low[:-foot - rows] = False
    return contact(low)

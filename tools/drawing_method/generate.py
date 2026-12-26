"""Paint the templates with the art generator (PixelLab), check that the angle held, and split the result.

    python3 tools/drawing_method/generate.py                     # says what it would do. Spends nothing
    python3 tools/drawing_method/generate.py --selftest          # proves the check can fail. Spends nothing
    python3 tools/drawing_method/generate.py --go --credits 45   # SPENDS. Only on Rafe's word
    python3 tools/drawing_method/generate.py --check             # measures what is in generated/raw/
    python3 tools/drawing_method/generate.py --place chair=chair_s150_1338 banner=...

Needs PIXELLAB_API_TOKEN in the environment for --go. Never paste it into a chat or a file.
Every call is a row in generated/raw/ledger.jsonl with its picture beside it. It never makes a picture twice,
works on the newest round unless told --round 1, stops at the credit limit, and stops at once if a call costs more than the 1 credit it cost in September 2026.
"""
import argparse
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "pixellab", "probe_6_4"))
import numpy as np
from PIL import Image
import templates as tp

RAW = os.path.join(HERE, "generated", "raw")
SEEDS = (1337, 1338, 1339)
# what each round asked for: objects, strengths (lower = the generator repaints more), and one try with no template?
ROUNDS = {1: (("chest", "barrel", "barricade"), (150, 225, 300), True),
          2: (("chair", "candle_stand", "banner", "weapon_rack", "standing_stone"), (110, 150, 225), False)}
ROUND = 2
WORDS = dict(
    chest="a closed wooden chest: old grey-brown oak boards with worn grain, two black iron straps with rivets over the "
          "front and lid, an iron lock plate",
    barrel="an old wooden barrel standing upright: worn grey-brown oak staves with grain, three dark iron hoops, a "
           "plank lid sunk inside the rim",
    barricade="a rough wooden barricade: five thick sharpened wooden stakes with pale cut points, leaning left behind "
              "one heavy dark log, each lashed to it with hemp rope",
    chair="an old wooden chair: worn grey-brown oak, plank seat, ladder back with two slats, four square legs, empty space "
          "between the legs and the slats",
    candle_stand="an old brass candle stand on a wide round foot: three pale wax candles with small still flames, dull "
                 "tarnished brass",
    banner="a small torn war banner hanging from a wooden rod by three iron rings: faded dark red cloth in folds, thin "
           "tarnished gold edging, a pale bone skull in the middle, ragged hem",
    weapon_rack="a wooden weapon rack: dark plank back board, a grey-brown oak ledge, holding a steel sword, a steel axe and "
                "an iron spiked mace, upright, side by side",
    standing_stone="a tall weathered standing stone: rough grey rock with chips and cracks, one dark carved rune, two turns "
                   "of hemp rope tied round it low down, on a rough stone base")
TAIL = (". Keep the exact shape, outline and faces of the input. Matte, worn, muted colors, soft dark brown edges, no "
        "black outline, no glow, no cast shadow, transparent background.")


def jobs():
    """Every picture of the round: nine tries an object, and in round 1 one with no template, to see what the
    generator does when nothing holds it."""
    names, strengths, bare = ROUNDS[ROUND]
    for n in names:
        for s in strengths:
            for q in SEEDS: yield n, s, q
        if bare: yield n, 0, 1337


def tag(n, s, q): return f"{n}_s{s:03d}_{q}" if s else f"{n}_no_template"


def payload(n, s, q):
    import v2_bitforge as v2
    im = Image.open(f"{tp.OUT}/{n}_init.png").convert("RGBA")
    p = dict(description=WORDS[n] + TAIL, image_size=dict(width=im.width, height=im.height), no_background=True,
             text_guidance_scale=8, outline="lineless", seed=q)
    if s: p.update(init_image=v2.enc(im), init_image_strength=s)
    return p


def go(limit):
    import base64, hashlib, io, time, requests
    import v2_bitforge as v2
    todo = [j for j in jobs() if not os.path.exists(f"{RAW}/{tag(*j)}.png")]
    if len(todo) > limit: sys.exit(f"{len(todo)} pictures to make, but only {limit} credits allowed. Nothing sent.")
    led, spent = v2.Ledger(RAW), 0.
    print("credits before:", v2.pool(v2.balance()))
    for n, s, q in todo:
        if spent + 1 > limit: print("credit limit reached"); break
        p, t = payload(n, s, q), tag(n, s, q); row = dict(object=n, strength=s, seed=q, request=v2._redact(p), surface="v2-http/create-image-pixflux")
        t0 = time.time(); r = requests.post(v2.V2_BASE + "/create-image-pixflux", headers=v2._headers(), json=p, timeout=600)
        if r.status_code != 200:
            led.write(dict(row, verdict="REFUSED", http_status=r.status_code, reason=r.text[:2000]))
            sys.exit(f"{t}: refused, HTTP {r.status_code}: {r.text[:300]}\nStopped. {spent:g} credits spent.")
        j = r.json(); b = base64.b64decode(j["image"]["base64"].split(",")[-1]); u = j.get("usage") or {}
        Image.open(io.BytesIO(b)).convert("RGBA").save(f"{RAW}/{t}.png")
        led.write(dict(row, verdict="OK", image=t + ".png", image_sha256=hashlib.sha256(b).hexdigest(), usage=u, seconds=round(time.time() - t0, 1)))
        c = float(u.get("generations") or 0); spent += c
        print(f"{t}: made, {u}")
        if c != 1: sys.exit(f"This call reported {u}, not 1 credit. Stopped after it so that nobody is surprised.")
    v, settled = v2.settled_pool(); print(f"credits after: {v}{'' if settled else ' (still settling)'}; the calls reported {spent:g}")


# ── did the angle hold? ──────────────────────────────────────────────────────────────────────
LUM = np.array([.299, .587, .114])
def native(im): return np.asarray(im.convert("RGBA"))[::2, ::2].astype(float)


def measure(g, t, k):
    """g the generated picture, t the template, k its planes; all at native size.
    outline  how much of the two shapes overlaps (1 = the same)
    drift    how many px the picture must be moved to fit the template best
    match    how well light and dark fall where the template has them (1 = the same)
    side     the right side's tone against the front next to it (template: about .66)
    top      the same for the top (template: about 1.3)
    black    the share of the picture's edge that is a black outline
    new      how much the surface was repainted, 0 to 1"""
    A, B = g[..., 3] > 127, t[..., 3] > 0; L, Q = g[..., :3] @ LUM, t[..., :3] @ LUM
    out = dict(outline=(A & B).sum() / max(1, (A | B).sum()))
    def corr(dy, dx):
        S = np.roll(np.roll(A, dy, 0), dx, 1); V = np.roll(np.roll(L, dy, 0), dx, 1); m = S | B; sm = lambda a: a
        a, b = np.where(S, V, 0)[m], np.where(B, Q, 0)[m]
        return np.corrcoef(a, b)[0, 1] if a.std() > 1 else 0
    c = {(dy, dx): corr(dy, dx) for dy in range(-3, 4) for dx in range(-3, 4)}
    best = max(c, key=c.get); out.update(drift=max(map(abs, best)), match=c[(0, 0)])
    F, T, S = (k[..., i] > 0 for i in range(3)); H, W = A.shape
    def ratio(P, step):
        r = []
        for y, x in zip(*np.where(P & A)):
            v = [L[y + j * step[0], x + j * step[1]] for j in range(1, 9) if 0 <= y + j * step[0] < H and 0 <= x + j * step[1] < W
                 and (F & A)[y + j * step[0], x + j * step[1]]][:3]
            if v: r.append(L[y, x] / max(1, np.mean(v)))
        return float(np.median(r)) if len(r) >= 8 else float("nan")
    out.update(side=ratio(S, (0, -1)), top=ratio(T, (1, 0)))
    pad = np.pad(A, 1); edge = A & ~(pad[2:, 1:-1] & pad[:-2, 1:-1] & pad[1:-1, 2:] & pad[1:-1, :-2])
    out["black"] = float((L[edge] < 30).mean()) if edge.any() else 0.
    m = A & B; n = lambda v: v[m] / max(1, v[m].mean()); out["new"] = float(np.abs(n(L) - n(Q)).mean()) if m.any() else 0.
    return out


def holds(r, own):
    """Every reason it failed, or an empty list. `own` is the template measured against itself: a face must keep at least
    half the tone step the template gives it, where the template has a clear one."""
    bad = []
    if r["outline"] < .93: bad.append("shape changed")
    if r["drift"] > 0: bad.append(f"slid {r['drift']} px")
    if r["match"] < .6: bad.append("light and dark fall elsewhere")
    if own["side"] < .9 and r["side"] > (1 + own["side"]) / 2: bad.append("side as light as the front")
    if own["top"] > 1.15 and r["top"] < (1 + own["top"]) / 2: bad.append("top as dark as the front")
    return bad


def load(n):
    f = lambda s: np.asarray(Image.open(f"{tp.OUT}/{n}{s}.png").convert("RGBA")).astype(float)
    return f(""), f("_planes")


def show(name, g, t, k):
    r = measure(g, t, k); b = holds(r, measure(t, t, k)); print(f"{name:38}" + "".join(f"{k} {v:5.2f}  " for k, v in r.items()) + ("HOLDS" if not b else "SHAPE HELD, repainted a lot, look at it" if b == ["light and dark fall elsewhere"] and r["outline"] >= .95 else ("TONE ONLY, --place mends it: " if all("as the front" in x for x in b) else "FAILS: ") + ", ".join(b))); return not b


def selftest():
    """The check must pass the template itself, and fail each way a generator can lose the angle."""
    ok = True; import oblique as obl
    for n in tp.ALL:
        t, k = load(n); g = lambda a: native(Image.fromarray(a.astype(np.uint8)))
        ok &= show(n + ": itself", g(tp.init(t, n)), t, k)
        flat = t.copy(); F = k[..., 0] > 0
        for p, dy, dx in ((1, 1, 0), (2, 0, -1)):                           # top and side take the front's own tone
            for y, x in zip(*np.where(k[..., p] > 0)):
                q = next(((y + j * dy, x + j * dx) for j in range(1, 12) if 0 <= y + j * dy < len(t) and x + j * dx >= 0 and F[y + j * dy, x + j * dx]), None)
                if q: flat[y, x, :3] = t[q][:3]
        cases = [("no shading between faces", flat), ("moved 2 px", np.roll(t, 2, 1))] + ([("mirrored", t[:, ::-1])] if (k[..., 2] > 0).sum() > 40 else [])
        K0 = obl.K; obl.K = .5
        try:
            o = tp.ALL[n](); ys, xs = np.where(o.cls > 0); q = np.dstack([o.rgb, (o.cls > 0) * 255.])[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
            ty, tx = np.where(t[..., 3] > 0); d = np.zeros_like(t); w = min(q.shape[1], t.shape[1] - tx.min()); h = min(q.shape[0], ty.max() + 1)
            d[ty.max() + 1 - h:ty.max() + 1, tx.min():tx.min() + w] = q[-h:, :w]                  # same bottom left corner
            if (k[..., 2] > 0).sum() > 40: cases.append(("the old deep slant", d))
        finally: obl.K = K0
        for w, a in cases: ok &= not show(f"{n}: {w}", a, t, k)
    print("\nSELFTEST", "PASSED: every wrong one was caught" if ok else "FAILED"); return 0 if ok else 1


def check():
    for n, s, q in jobs():
        p = f"{RAW}/{tag(n, s, q)}.png"
        if os.path.exists(p): show(tag(n, s, q), native(Image.open(p)), *load(n))


# ── into the game ────────────────────────────────────────────────────────────────────────────
def settle(g, t, k):
    """A generated picture as a sprite of the method, with no hand work: cut to the template's outline (a pixel the
    generator left empty takes its nearest painted neighbor), a black outline replaced, each face brought to its template's brightness and
    most of the way to its color, so that one object's wood does not come out redder than the next one's."""
    A, B = g[..., 3] > 127, t[..., 3] > 0; o = np.where(B[..., None], g, 0); py, px = np.where(A & B)
    for y, x in zip(*np.where(B & ~A)): j = np.argmin((py - y) ** 2 + (px - x) ** 2); o[y, x] = g[py[j], px[j]]
    o[B, 3] = 255
    pad = np.pad(B, 1); edge = B & ~(pad[2:, 1:-1] & pad[:-2, 1:-1] & pad[1:-1, 2:] & pad[1:-1, :-2]); L = o[..., :3] @ LUM
    dark = edge & (L < 30); o[dark] = t[dark]
    L, Q = o[..., :3] @ LUM, t[..., :3] @ LUM
    for i in range(3):
        m = (k[..., i] > 0) & B
        if m.any():
            o[m, :3] *= np.clip(Q[m].mean() / max(1, L[m].mean()), .6, 1.7)
            tint = t[m][:, :3].mean(0) / np.maximum(1, o[m][:, :3].mean(0)); hue = lambda c: c / np.maximum(8, c.mean(-1, keepdims=True))
            near = np.clip(1.5 - np.abs(hue(o[m][:, :3]) - hue(o[m][:, :3].mean(0))).max(1) / .3, 0, 1)[:, None]  # its main material only:
            o[m, :3] *= 1 + .7 * near * (np.clip(tint, .7, 1.4) - 1)                                       # bone on red cloth stays bone
    return np.clip(o, 0, 255).astype(np.uint8)


def own(g, t, k):
    """For a round or flat hung thing only (no side to speak of, so no angle to lose): keep the picture's own outline, and give each new pixel the
    face and the reference color of the nearest template pixel. A template cut would chop a redrawn candle arm."""
    if (k[..., 2] > 0).sum() > 40: sys.exit("this object has a side, so it keeps its template's outline")
    A, B = g[..., 3] > 127, t[..., 3] > 0; by, bx = np.where(B); T, K = np.zeros_like(t), np.zeros_like(k)
    for y, x in zip(*np.where(A)):
        j = np.argmin((by - y) ** 2 + (bx - x) ** 2); T[y, x] = t[by[j], bx[j]]; K[y, x] = k[by[j], bx[j]]
    return T, K


def place(picks):
    for n, pick in picks.items():
        t, k = load(n); keep = pick.startswith("own:"); g = native(Image.open(f"{RAW}/{pick.removeprefix('own:')}.png"))
        if keep: t, k = own(g, t, k)
        print(n, pick, tp.place(tp.IDS[n][1], settle(g, t, k), k, n not in tp.HUNG))


if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--go", action="store_true"); a.add_argument("--credits", type=int, default=0)
    a.add_argument("--selftest", action="store_true"); a.add_argument("--check", action="store_true"); a.add_argument("--place", nargs="+")
    a.add_argument("--round", type=int, default=ROUND)
    a = a.parse_args(); ROUND = a.round
    if a.selftest: sys.exit(selftest())
    elif a.check: check()
    elif a.place: place(dict(x.split("=") for x in a.place))
    elif a.go: os.makedirs(RAW, exist_ok=True); go(a.credits)
    else:
        L = list(jobs()); [print(tag(*j), payload(*j)["image_size"]) for j in L]; print(len(L), "pictures, 1 credit each. Nothing sent.")

"""The test of the art generator (PixelLab) on six of the drawings: does it make people and small things better, or only different?

    python3 tools/drawing_method/generate_figures.py                     # lists the 54 pictures. Sends nothing, spends nothing
    python3 tools/drawing_method/generate_figures.py --selftest          # proves the limits hold, on a pretend server. Spends nothing
    python3 tools/drawing_method/generate_figures.py --go --credits 54   # SPENDS. Once, and only on Rafe's word
    python3 tools/drawing_method/generate_figures.py --check             # measures what came back. Spends nothing
    python3 tools/drawing_method/generate_figures.py --templates         # draws the six templates again (only if a drawing changed)

--go needs PIXELLAB_API_TOKEN on the machine. Never print it, and never paste it into a chat or a file.
It runs ONCE: as soon as figures/raw/ledger.jsonl exists it refuses, whatever happened the first time. It never sends more than
54 calls, and it stops at the first call that is refused, breaks off, or costs anything but 1 credit.

The calls are the ones that made the furniture (`generate.py` on art/generated-object-test): the drawing at twice its size goes in,
and the strength says how tightly to keep to it. Faces, eyes and a wand's head were set pixel by pixel and are the first thing a
generator ruins, so <name>_keep.png remembers them, to be laid back on afterwards.

Sasha's and the orc's colors are made for the orange lamp, so by daylight his shirt is blue and the orc is teal. The generator is told
"pale linen" and "grey-green", so it is given them as they look under the lamp. What comes back must be divided by lamp(name) again.
"""
import argparse
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "pixellab", "probe_6_4"))
import numpy as np
from PIL import Image

TEMPLATES, RAW, LIMIT = os.path.join(HERE, "figures", "templates"), os.path.join(HERE, "figures", "raw"), 54
STRENGTHS, SEEDS = (150, 225, 300), (1337, 1338, 1339)                      # a lower strength repaints more
# The orc is last: his picture is the one size not used before, so if it is refused the other 45 are made already.
WORDS = dict(
    scroll="an old parchment scroll standing open, leaning back a little: a blank pale tan sheet between two rolled ends, small creases and "
           "stains, nothing written on it",
    healing_potion="a small round glass flask of deep red liquid with a soft highlight, a short glass neck tied with string, a brown cork",
    longsword="a plain old steel longsword lying at a slant, its point at the upper right: a straight worn blade, lit along its upper left edge, a "
              "simple iron cross guard, a dark leather cord grip, a round iron pommel",
    wand_of_fear="a thin dark wooden wand lying at a slant, its grip wrapped in dark cord, its head at the upper right a small carved pale bone "
                 "face with round hollow eyes and an open screaming mouth",
    sasha="a small tired man of forty-two standing at rest, seen from the front: short dark hair, dark brown skin, a faded red knee-length coat over a "
          "pale linen shirt, a dark belt, grey-brown trousers, worn dark boots, a brass wand at one hip, a short sheathed blade at the other",
    orc="an orc soldier standing, seen from the front, his heavy head hung low and forward: dull grey-green skin, small tusks, a grey topknot, sloping "
        "bare shoulders, a hide vest and kilt, a knotted hemp rope round his waist with two hanging ends, rope wrapped round his forearms and "
        "shins, a wooden club with an iron band in one fist")
UNDER_LAMP = dict(sasha=0, orc=1.5)                                          # squares from the lamp their colors were made for (cast.seen)
TAIL = (". Keep the exact shape, pose, outline and proportions of the input. Matte, worn, muted colors, light from above, soft dark brown "
        "edges, no black outline, no glow, no cast shadow, transparent background.")                                  # nearly the furniture's words


# ---- the templates
def drawn(n):
    """(picture at its own size, which of its pixels to lay back afterwards)"""
    import cast, gear, items, monsters
    if n == "scroll":
        items.SIGNS["blank"] = ((92, 74, 58), " ".join(["." * 11] * 11)); a = items.open_scroll("blank"); del items.SIGNS["blank"]
        o = np.zeros((32, 32, 4), np.uint8); o[2:2 + a.shape[0], :a.shape[1]] = a; return o, np.zeros((32, 32), bool)
    make, w, h, keep = dict(healing_potion=(items.healing, 32, 32, False), longsword=(gear.longsword, 32, 32, False), wand_of_fear=(gear.w_fear, 32, 32, True),
                            sasha=(cast.sasha, 32, 64, True), orc=(monsters.orc, 48, 64, True))[n]
    f = make(); a = f.draw(w, h); return a, f.by_hand & keep


def lamp(n):
    """what the lamp does to each of red, green and blue where this figure's colors were made for. 1 for the items"""
    import cast
    return 200. / np.array(cast.seen(UNDER_LAMP[n], c=(200, 200, 200))["c"], float) if n in UNDER_LAMP else np.ones(3)


def templates():
    os.makedirs(TEMPLATES, exist_ok=True)
    for n in WORDS:
        a, keep = drawn(n); ys, xs = np.where(a[..., 3] > 0); H, W = a.shape[:2]; r = np.random.default_rng(sum(map(ord, n)))
        assert set(np.unique(a[..., 3])) == {0, 255}, (n, "must be solid or empty")
        g = a.astype(int); g[..., :3] = np.clip(np.round(g[..., :3] * lamp(n)).astype(int) + r.integers(-6, 7, (H, W, 1)) * (a[..., 3:] > 0), 0, 255)   # a little grain, so that a flat face isn't taken for background
        k = a.copy(); k[~keep] = 0
        for s, q in (("", a), ("_init", g.astype(np.uint8).repeat(2, 0).repeat(2, 1)), ("_keep", k)): Image.fromarray(q).save(f"{TEMPLATES}/{n}{s}.png")
        print(f"{n:15} {W} x {H}, free at the left {xs.min()}, right {W - 1 - xs.max()}, top {ys.min()}, foot {H - 1 - ys.max()}; {keep.sum()} px to lay back")


# ---- the calls
def jobs(): return [(n, s, q) for n in WORDS for s in STRENGTHS for q in SEEDS]
def tag(n, s, q): return f"{n}_s{s}_{q}"
def payload(n, s, q):
    import v2_bitforge as v2
    im = Image.open(f"{TEMPLATES}/{n}_init.png").convert("RGBA")
    return dict(description=WORDS[n] + TAIL, image_size=dict(width=im.width, height=im.height), no_background=True, text_guidance_scale=8,
                outline="lineless", seed=q, init_image=v2.enc(im), init_image_strength=s)


def go(limit):
    import base64, hashlib, io, time, requests
    import v2_bitforge as v2
    todo = jobs(); book = os.path.join(RAW, "ledger.jsonl")
    if os.path.exists(book): sys.exit("This test has been run already: figures/raw/ledger.jsonl is there. It runs once. Nothing sent.")
    if limit != LIMIT or len(todo) != LIMIT: sys.exit(f"This test is {LIMIT} pictures for {LIMIT} credits. Say --credits {LIMIT}. Nothing sent.")
    before = v2.pool(v2.balance()); print("credits before:", before, flush=True)
    if before is None or before < limit: sys.exit(f"Can't see {limit} credits on the account. Nothing sent.")
    led, sent, spent = v2.Ledger(RAW), 0, 0.; led.write(dict(verdict="START"))      # from here on a second --go is refused
    def stop(row, why, verdict, **k):
        led.write(dict(row, verdict=verdict, reason=why[:2000], **k))
        sys.exit(f"{row['image_name']}: {why[:300]}\nSTOPPED after {sent} calls; the finished ones reported {spent:g} credits. Don't run --go again. Commit and push what is there.")
    for n, s, q in todo:
        assert sent < LIMIT
        p, t = payload(n, s, q), tag(n, s, q); t0 = time.time(); sent += 1
        row = dict(object=n, image_name=t, strength=s, seed=q, request=v2._redact(p), surface="v2-http/create-image-pixflux")
        try: r = requests.post(v2.V2_BASE + "/create-image-pixflux", headers=v2._headers(), json=p, timeout=600)
        except requests.RequestException as e: stop(row, f"the call broke off ({type(e).__name__}). It may have cost a credit", "BROKE OFF")
        if r.status_code != 200: stop(row, f"refused, HTTP {r.status_code}: {r.text}", "REFUSED", http_status=r.status_code)
        try: j = r.json(); b = base64.b64decode(j["image"]["base64"].split(",")[-1]); Image.open(io.BytesIO(b)).convert("RGBA").save(f"{RAW}/{t}.png")
        except Exception as e: stop(row, f"the answer held no picture ({type(e).__name__}). It may have cost a credit", "NO PICTURE")
        u = j.get("usage") or {}; c = float(u.get("generations") or 0); spent += c
        led.write(dict(row, verdict="OK", image=t + ".png", image_sha256=hashlib.sha256(b).hexdigest(), usage=u, seconds=round(time.time() - t0, 1)))
        print(f"{sent}/{LIMIT} {t}: made, {c:g} credit", flush=True)
        if c != 1: sys.exit(f"That call reported {u}, not 1 credit. STOPPED after {sent} calls. Don't run --go again. Commit and push what is there.")
    v, settled = v2.settled_pool(); print(f"ALL {sent} MADE. Credits after: {v}{'' if settled else ' (still settling)'}; the calls reported {spent:g}")


# ---- did the shape hold? A help for the eye, not a verdict: a person picks
LUM = np.array([.299, .587, .114])
def measure(g, t):
    """outline: how much of the two shapes overlaps. drift: px it has to move to fit best. match: does light and dark fall where the template has it"""
    A, B = g[..., 3] > 127, t[..., 3] > 0; L, Q = g[..., :3].astype(float) @ LUM, t[..., :3].astype(float) @ LUM
    def corr(dy, dx):
        S, U = (np.roll(np.roll(q, dy, 0), dx, 1) for q in (A, L)); m = S | B; a, b = np.where(S, U, 0)[m], np.where(B, Q, 0)[m]
        return np.corrcoef(a, b)[0, 1] if a.std() > 1 else 0
    c = {(y, x): corr(y, x) for y in range(-3, 4) for x in range(-3, 4)}
    return dict(outline=(A & B).sum() / max(1, (A | B).sum()), drift=max(map(abs, max(c, key=c.get))), match=c[0, 0])
def holds(r): return r["outline"] >= .88 and r["drift"] == 0 and r["match"] >= .6
def check():
    t = {n: np.asarray(Image.open(f"{TEMPLATES}/{n}_init.png").convert("RGBA"))[::2, ::2] for n in WORDS}; made = [j for j in jobs() if os.path.exists(f"{RAW}/{tag(*j)}.png")]; good = 0
    for j in made:
        im = Image.open(f"{RAW}/{tag(*j)}.png").convert("RGBA"); h, w = t[j[0]].shape[:2]
        if im.size != (2 * w, 2 * h): print(f"{tag(*j):28} is {im.size}, not {(2 * w, 2 * h)}"); continue
        r = measure(np.asarray(im)[::2, ::2], t[j[0]]); good += holds(r)
        print(f"{tag(*j):28}" + "".join(f"{k} {v:5.2f}  " for k, v in r.items()) + ("SHAPE HELD" if holds(r) else "shape moved, look at it"))
    print(f"{len(made)} of {LIMIT} pictures are here, {good} kept the drawing's shape.")


def selftest():
    """No network: every call goes to a pretend server. Proves the limits, that a second run is refused, and that the check can fail."""
    global RAW
    import contextlib, io, json, tempfile, requests
    import v2_bitforge as v2
    ok, calls = [], []; say = lambda what, good: (ok.append(bool(good)), print(("ok    " if good else "WRONG ") + what))
    for n in WORDS:
        t, g = (np.asarray(Image.open(f"{TEMPLATES}/{n}{s}.png").convert("RGBA")) for s in ("", "_init"))
        say(f"{n}: the template is today's drawing, and passes its own check", (drawn(n)[0] == t).all(-1).mean() > .98 and holds(measure(g[::2, ::2], t)))
        say(f"{n}: moved 2 px, or upside down, it fails", not holds(measure(np.roll(t, 2, 1), t)) and not holds(measure(t[::-1], t)))
    class Answer:
        def __init__(s, code, body): s.status_code, s.body, s.text = code, body, json.dumps(body)
        def json(s): return s.body
    def server(bad_at=None, how=None):
        def post(url, headers=None, json=None, timeout=None):
            calls.append(json); k = len(calls)
            if k == bad_at and how == "breaks": raise requests.ConnectionError("pretend")
            if k == bad_at and how == "refused": return Answer(422, dict(detail="pretend"))
            if k == bad_at and how == "empty": return Answer(200, dict(image=None))
            return Answer(200, dict(image=json["init_image"], usage=dict(type="generations", generations=2. if k == bad_at else 1.)))
        return post
    real = requests.post, v2.balance, v2.settled_pool, v2._headers, RAW; pool = [999.]
    v2.balance = lambda: dict(subscription=dict(generations=pool[0])); v2.settled_pool = lambda: (0, True); v2._headers = lambda: {}
    def run(credits=LIMIT):
        try:
            with contextlib.redirect_stdout(io.StringIO()): go(credits)
        except SystemExit as e: return str(e)
        return "finished"
    try:
        for what, bad, how, want in (("all goes well: 54 calls, 54 pictures", None, None, LIMIT), ("a refused call stops it there", 5, "refused", 5), ("a call that breaks off stops it there", 7, "breaks", 7),
                                     ("an answer with no picture stops it there", 3, "empty", 3), ("a call that costs 2 stops it there", 4, "costs 2", 4)):
            with tempfile.TemporaryDirectory() as d:
                RAW = os.path.join(d, "raw"); calls.clear(); requests.post = server(bad, how); end = run(); n = len(calls)
                rows = [json.loads(q) for q in open(f"{RAW}/ledger.jsonl")][1:]; pics = len([f for f in os.listdir(RAW) if f.endswith(".png")])
                say(what, n == want == len(rows) and pics == sum(r["verdict"] == "OK" for r in rows) and (end == "finished") == (bad is None))
                end = run(); say("   and a second --go sends nothing", len(calls) == n and "runs once" in end)
        with tempfile.TemporaryDirectory() as d:
            RAW = os.path.join(d, "raw"); calls.clear(); requests.post = server(); a, b = run(30), run(55); pool[0] = 20.; e = run()
            say("another number of credits, or too few on the account, sends nothing", not calls and all("Nothing sent" in q for q in (a, b, e)) and not os.path.exists(RAW))
    finally: requests.post, v2.balance, v2.settled_pool, v2._headers, RAW = real
    print("PASSED" if all(ok) else "FAILED"); return 0 if all(ok) else 1


if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--credits", type=int, default=0)
    for f in ("go", "selftest", "check", "templates"): a.add_argument("--" + f, action="store_true")
    a = a.parse_args()
    if a.templates: templates()
    elif a.selftest: sys.exit(selftest())
    elif a.check: check()
    elif a.go: go(a.credits)
    else:
        for j in jobs(): print(tag(*j), "{width} x {height}".format(**payload(*j)["image_size"]))
        print(f"{len(jobs())} calls, 1 credit each: {len(jobs())} credits. Nothing sent.")

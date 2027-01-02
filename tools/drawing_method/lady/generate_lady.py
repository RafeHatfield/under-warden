"""The Lady and the vineyard through the art generator (PixelLab), the way the characters were made.

    python3 tools/drawing_method/lady/generate_lady.py                       # lists the 30 pictures and their credits. Sends nothing, spends nothing
    python3 tools/drawing_method/lady/generate_lady.py --selftest            # proves the limits hold, on a pretend server. Spends nothing
    python3 tools/drawing_method/lady/generate_lady.py --go --credits 48     # SPENDS. Once, and only on Rafe's own word for these 48
    python3 tools/drawing_method/lady/generate_lady.py --sheets              # contact sheets of what came back. Spends nothing
    python3 tools/drawing_method/lady/generate_lady.py --finish LADY PLATE   # puts one of each together, e.g. --finish 225_1337 225_1338. Spends nothing

The key, the record and the balance come from tools/pixellab/probe_6_4/v2_bitforge.py.
--go needs PIXELLAB_API_TOKEN on the machine. Never print it. It runs ONCE: when raw/ledger.jsonl exists it refuses. It stops at the first
call that is refused, breaks off, or costs anything but what is listed.

The call is the characters' call (create-image-pixflux, our drawing as the start, strength 190 or 225, guidance 8, lineless). Two things differ:
- The generator takes 400 dots a side at most, and the picture is 375 x 813. So the vineyard goes in as three pieces, 375 x 400, that
  overlap by more than 190 rows, and --finish joins them along the line where they differ least.
- She goes in alone on nothing, at her own size (she is already four times a monster's height), and her face goes back on afterwards.
Her shadow, the light round her and her fading hem are laid on by --finish. The generator breaks up thin and see-through things.
"""
import argparse, base64, hashlib, io, json, os, sys, time
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); T, RAW = os.path.join(HERE, "templates"), os.path.join(HERE, "raw")
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
TILES, LIMIT = dict(top=0, middle=206, bottom=413), 48                                # first row of each 400-row piece
TAIL = ". Keep the exact shape, pose, outline, composition and proportions of the input. Matte, worn, muted colors, soft dark brown edges, no black outline, no text."
WORDS = dict(
    lady="a tall calm woman of middle age standing perfectly still, seen from the front, hands folded: dark brown skin, a small tender closed smile, long straight "
         "black hair parted in the middle with one lock hanging down in front of her shoulder, a plain long gold linen gown with wide sleeves that hang straight "
         "down almost to the ground, deep vertical folds, warm low light from behind on both her edges, no jewelry, no crown, transparent background",
    top="an evening sky just after a hot day: long torn bands of dark plum and ember cloud, a low pale sun half behind dark rounded hills, two dark cypress trees bent by the wind",
    middle="a neglected vineyard at sunset: rows of overgrown grapevines on old wooden posts, long shoots and leaves blown hard to the right, a bare dusty earth lane "
           "between them leading to a low sun behind dark hills, warm low light down the lane, deep brown shadow at both sides",
    bottom="a bare dusty earth lane between neglected grapevines at sunset, seen from a little above: worn ruts, dry grass blown hard to the right, a few torn vine "
           "leaves, warm low light in the middle falling off into deep brown shadow at the edges")

def jobs():
    """(what, strength, seed, credits). Her first: they cost 1, so a surprise in the price shows early."""
    return [("lady", s, q, 1) for s, n in ((225, 5), (190, 5), (260, 2)) for q in range(1337, 1337+n)] + \
           [(t, s, q, 2) for s in (225, 190) for q in (1337, 1338, 1339) for t in TILES]
tag = lambda n, s, q: f"{n}_{s}_{q}"
def start(n):
    if n == "lady": return Image.open(f"{T}/lady.png").convert("RGBA")
    im = Image.open(f"{T}/plate.png").convert("RGB"); return im.crop((0, TILES[n], im.width, TILES[n]+400))
def tool():
    sys.path.insert(0, os.path.join(REPO, "tools", "pixellab", "probe_6_4")); import v2_bitforge as v2; return v2
def payload(v2, n, s, q):
    im = start(n); assert max(im.size) <= 400 and (n != "lady" or im.width*im.height < 200*200)
    return dict(description=WORDS[n]+TAIL, image_size=dict(width=im.width, height=im.height), no_background=n == "lady", text_guidance_scale=8, outline="lineless",
                seed=q, init_image=v2.enc(im), init_image_strength=s)

def go(limit):
    import requests
    v2, todo = tool(), jobs(); total = sum(j[3] for j in todo)
    if os.path.exists(f"{RAW}/ledger.jsonl"): sys.exit("This has been run already: its ledger.jsonl is there. It runs once. Nothing sent.")
    if limit != LIMIT or total != LIMIT: sys.exit(f"This is {len(todo)} pictures for {LIMIT} credits. Say --credits {LIMIT}. Nothing sent.")
    before = v2.pool(v2.balance()); print("credits before:", before, flush=True)
    if before is None or before < limit: sys.exit(f"Can't see {limit} credits on the account. Nothing sent.")
    led, spent = v2.Ledger(RAW), 0.; led.write(dict(verdict="START"))
    for i, (n, s, q, cost) in enumerate(todo, 1):
        p = payload(v2, n, s, q); row = dict(image_name=tag(n, s, q), strength=s, seed=q, request=v2._redact(p), surface="v2-http/create-image-pixflux")
        def stop(why, verdict):
            led.write(dict(row, verdict=verdict, reason=why[:2000])); sys.exit(f"{row['image_name']}: {why[:300]}\nSTOPPED after {i} calls; the finished ones reported {spent:g} credits. Don't run --go again.")
        try: r = requests.post(v2.V2_BASE+"/create-image-pixflux", headers=v2._headers(), json=p, timeout=600)
        except requests.RequestException as e: stop(f"the call broke off ({type(e).__name__}). It may have cost credits", "BROKE OFF")
        if r.status_code != 200: stop(f"refused, HTTP {r.status_code}: {r.text}", "REFUSED")
        try: j = r.json(); b = base64.b64decode(j["image"]["base64"].split(",")[-1]); Image.open(io.BytesIO(b)).convert("RGBA").save(f"{RAW}/{tag(n, s, q)}.png")
        except Exception as e: stop(f"the answer held no picture ({type(e).__name__}). It may have cost credits", "NO PICTURE")
        u = j.get("usage") or {}; c = float(u.get("generations") or 0); spent += c
        led.write(dict(row, verdict="OK", image_sha256=hashlib.sha256(b).hexdigest(), usage=u)); print(f"{i}/{len(todo)} {tag(n, s, q)}: made, {c:g} credits", flush=True)
        if c != cost: sys.exit(f"That call reported {u}, not {cost}. STOPPED after {i} calls, {spent:g} credits. Don't run --go again.")
    v, ok = v2.settled_pool(); print(f"ALL {len(todo)} MADE. Credits after: {v}{'' if ok else ' (still settling)'}; the calls reported {spent:g}")

# ---- putting it together
def join(a, b, over):
    """b under a, overlapping by `over` rows, cut along the line where the two differ least (a path, one row up or down a column)"""
    A, B = a[-over:], b[:over]; d = ((A-B)**2).sum(-1); d = d+np.abs(np.arange(over)-over/2)[:, None]/over*.02; c = d.copy(); h = over
    for x in range(1, c.shape[1]):
        p = np.pad(c[:, x-1], 2, constant_values=1e9); c[:, x] += np.min([p[k:k+h] for k in range(5)], 0)
    y = int(c[:, -1].argmin()); m = np.zeros((h, c.shape[1], 1))
    for x in range(c.shape[1]-1, -1, -1):
        m[:y, x] = 1
        if x: lo = max(0, y-2); y = lo+int(c[lo:min(h, y+3), x-1].argmin())
    return np.vstack([a[:-over], A*m+B*(1-m), b[over:]])
def finish(lady, plate, raw=None, out=None):
    raw, out = raw or RAW, out or HERE; rd = lambda p: np.asarray(Image.open(p).convert("RGBA"), float)/255; w = json.load(open(f"{T}/where.json")); f = np.load(f"{T}/finish.npz")
    t = [rd(f"{raw}/{k}_{plate}.png")[..., :3] for k in TILES]; o = join(join(t[0], t[1], 400-206), t[2], 606-413); empty = o.copy()
    x0, y0, x1, y1 = w["lady"]; L = rd(f"{raw}/lady_{lady}.png"); k = rd(f"{T}/lady_keep.png"); L[k[..., 3] > 0] = k[k[..., 3] > 0]
    o = o*f["times"]+f["plus"]; al = L[..., 3:]*(1-f["fade"][y0:y1, x0:x1, None]**1.5*.98); o[y0:y1, x0:x1] = o[y0:y1, x0:x1]*(1-al)+L[..., :3]*al
    for n, q in (("opening", o), ("home-evening", empty)): Image.fromarray((np.clip(q, 0, 1)*255).round().astype(np.uint8)).save(f"{out}/{n}.png")
    print("opening.png (with her) and home-evening.png (nobody there), 375 x 813; an iPhone SE shows the lowest 667 rows, each dot 2 px"); return o
def sheets():
    for g in ("lady",)+tuple(TILES):
        made = [j for j in jobs() if j[0] == g and os.path.exists(f"{RAW}/{tag(*j[:3])}.png")]; ims = [start(g)]+[Image.open(f"{RAW}/{tag(*j[:3])}.png") for j in made]
        s = Image.new("RGB", (sum(i.width+6 for i in ims), ims[0].height), (60, 48, 44)); x = 0
        for i in ims: i = i.convert("RGBA"); s.paste(i, (x, 0), i); x += i.width+6
        s.save(f"{HERE}/sheet-{g}.png"); print(f"sheet-{g}.png: the template, then", ", ".join(tag(*j[:3]) for j in made))

def selftest():
    global RAW
    import contextlib, tempfile, requests
    v2, ok, calls = tool(), [], []; say = lambda w, g: (ok.append(bool(g)), print(("ok    " if g else "WRONG ")+w))
    class Answer:
        def __init__(s, code, body): s.status_code, s.body, s.text = code, body, json.dumps(body)
        def json(s): return s.body
    def server(bad=None, how=None):
        def post(url, headers=None, json=None, timeout=None):
            calls.append(json); k = len(calls); z = json["image_size"]; c = 1. if z["width"]*z["height"] < 65536 else 2.
            if k == bad and how == "breaks": raise requests.ConnectionError("pretend")
            if k == bad and how == "refused": return Answer(422, dict(detail="pretend"))
            if k == bad and how == "empty": return Answer(200, dict(image=None))
            return Answer(200, dict(image=json["init_image"], usage=dict(generations=c+(k == bad))))
        return post
    real = requests.post, v2.balance, v2.settled_pool, v2._headers, RAW; pool = [999.]
    v2.balance = lambda: dict(subscription=dict(generations=pool[0])); v2.settled_pool = lambda: (0, True); v2._headers = lambda: {}
    def run(c=LIMIT):
        try:
            with contextlib.redirect_stdout(io.StringIO()): go(c)
        except SystemExit as e: return str(e)
        return "finished"
    try:
        for w, bad, how, want in (("all goes well: 30 calls", None, None, 30), ("a refused call stops it", 5, "refused", 5), ("a call that breaks off stops it", 7, "breaks", 7), ("no picture stops it", 3, "empty", 3), ("a dearer call stops it", 14, "dear", 14)):
            with tempfile.TemporaryDirectory() as d:
                RAW = f"{d}/raw"; calls.clear(); requests.post = server(bad, how); end = run(); n = len(calls); say(w, n == want and (end == "finished") == (bad is None))
                e2 = run(); say("   a second --go sends nothing", len(calls) == n and "runs once" in e2)
                if bad is None:
                    with contextlib.redirect_stdout(io.StringIO()): o = finish("225_1337", "225_1337", RAW, d)
                    t = np.asarray(Image.open(f"{T}/scene.png"), float)/255; say("   templates sent back unchanged come together as the whole drawing", np.abs(o.clip(0, 1)-t).mean() < .004)
        with tempfile.TemporaryDirectory() as d:
            RAW = f"{d}/raw"; calls.clear(); requests.post = server(); a, b = run(30), run(60); pool[0] = 20.; e = run(); say("another number of credits, or too few on the account, sends nothing", not calls and all("Nothing sent" in q for q in (a, b, e)))
    finally: requests.post, v2.balance, v2.settled_pool, v2._headers, RAW = real
    print("PASSED" if all(ok) else "FAILED"); return 0 if all(ok) else 1

if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--credits", type=int, default=0); a.add_argument("--finish", nargs=2)
    for f in ("go", "selftest", "sheets"): a.add_argument("--"+f, action="store_true")
    a = a.parse_args()
    if a.selftest: sys.exit(selftest())
    elif a.sheets: sheets()
    elif a.finish: finish(*a.finish)
    elif a.go: go(a.credits)
    else:
        for n, s, q, c in jobs(): print(f"{tag(n, s, q):18} {start(n).width} x {start(n).height}   {c}")
        print(f"{len(jobs())} pictures, {sum(j[3] for j in jobs())} credits. Nothing sent.")

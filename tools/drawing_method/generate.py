"""Paint the templates with the art generator (PixelLab), check that the angle held, and split the result.

    python3 tools/drawing_method/generate.py                     # says what it would do. Spends nothing
    python3 tools/drawing_method/generate.py --selftest          # proves the check can fail. Spends nothing
    python3 tools/drawing_method/generate.py --go --credits 54  # SPENDS. Only on Rafe's word
    python3 tools/drawing_method/generate.py --check             # measures what is in generated/raw/
    python3 tools/drawing_method/generate.py --place crate=crate_s150_1338 sack=own:...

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
          2: (("chair", "candle_stand", "banner", "weapon_rack", "standing_stone"), (110, 150, 225), False),
          3: (("crate", "shelf", "sack", "brazier", "bench", "statue", "statue_small", "altar", "fountain", "planter", "candle", "rubble",
               "rubble_slab", "rubble_chips", "signpost", "chest_open", "chest_empty"), (110, 150, 225), False),
          4: (tuple(tp.FIRST), (150, 225), False),                          # 110 held 2 of 45 in round 3, so it is gone
          # Two doors, not six: the locked one is the closed one with a lock on it, and the open one is cut from the same leaf. Bones,
          # straw, moss, water and web stay as drawn: they are thin or see-through, and the generator breaks those up.
          5: ((*tp.SECOND, "door_across", "door_up", "stairs_down", "prayer_mat", "grate", "drain"), (150, 225), False)}
STRENGTHS = dict(chest_open=(150, 225, 300), chest_empty=(150, 225, 300))   # these two must stay the chest Rafe liked
ROUND = 5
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
                   "of hemp rope tied round it low down, on a rough stone base",
    crate="a heavy old wooden crate: worn grey-brown oak boards in a pale board frame, one diagonal brace, dark gaps between "
          "the boards, small iron nail heads at the corners, plank top",
    shelf="an old wooden shelf standing against a wall, mostly empty: two boards in a grey-brown oak frame with a dark back, two "
          "clay jars, a small wooden box, a coil of rope, a folded dark red cloth",
    sack="a full burlap sack standing upright: rough coarse brown cloth with soft folds, one sewn patch, tied at the neck with "
         "hemp rope",
    brazier="an old brazier: a wide dull bronze bowl full of dark coals with a few dim red embers, on three splayed black iron "
            "legs, no flame",
    bench="a long old stone bench: one worn grey stone slab with a crack held by an iron cramp, on two rough stone blocks",
    statue="a tall worn stone statue of a hooded robed figure facing forward, face lost in the shadow of the hood, both hands "
           "resting on a stone sword held point down, on a square stepped stone plinth, all one grey stone",
    statue_small="a small worn stone statue of a hooded robed figure facing forward, face lost in the shadow of the hood, hands "
                 "folded into wide sleeves, on a low square stone plinth, all one grey stone",
    altar="an old stone altar: a grey stone slab on a stone block with iron cramps, a stained dark red cloth with thin tarnished "
          "gold edging down its middle, a dull bronze bowl, two pale candle stubs with small still flames",
    fountain="a round stone fountain: a low round basin of worn grey stone blocks, still dark water, a short stone pillar in the "
             "middle holding a small round bowl of dark water",
    planter="a long stone planter against a wall: worn grey stone trough with two iron bands, dry earth, a dead leafless plant "
            "with brittle brown stems and a few withered leaves",
    candle="three pale tallow candle stubs of different heights melted together in one pool of wax, small still flames",
    rubble="a low scatter of broken grey stone lumps with rough chipped faces and a little dust",
    rubble_slab="a broken grey floor slab split in two, lying flat, with a few small stone chips",
    rubble_chips="a thin scatter of small broken grey stones and chips",
    signpost="an old wooden signpost: a wide worn grey-brown plank board held to one thick post by a black iron strap, a few dark "
             "scratched lines of writing too worn to read, the post wedged in rough grey stones",
    chest_open="an open old wooden chest, lid up and leaning back: brown oak boards with worn grain, two black iron straps, the dark "
               "inside of the lid, a heap of dull tarnished gold coins",
    chest_empty="an open old wooden chest, lid up and leaning back, empty: brown oak boards with worn grain, two black iron straps, "
                "the dark inside of the lid, a bare dark hollow",
    table="a long old wooden table: thick scarred grey-brown oak boards on four square legs, an empty wooden bowl, a clay mug, a pale "
          "candle stub with a small still flame, empty space under the table",
    desk="an old wooden writing desk against a wall: a pedestal of three drawers with brass pulls on the right, open space for the knees, "
         "a row of pigeonholes above stuffed with yellowed papers, loose papers, an ink pot with a quill",
    fireplace="an old stone fireplace, long cold: rough grey stone blocks, a thick dark oak mantel, an arched mouth black with soot, "
              "grey ash and two charred logs, no fire",
    cauldron="a big black iron cauldron on three short feet: thick round rim, two ring handles, dull rough cast iron, a dry crusted "
             "murky green residue inside",
    bed="an old low wooden bed seen from its side: rough grey-brown oak frame and headboard on the left, a straw pallet with loose straw, "
        "a flat stained pillow, a faded worn purple wool blanket with one patch",
    nightstand="a small old wooden nightstand: worn grey-brown oak, its one drawer hanging open with a dark empty gap above it, a pale "
               "candle stub on top with a small still flame",
    wardrobe="a tall old wooden wardrobe: worn grey-brown oak, two paneled doors warped by damp with a crooked dark gap between them, "
             "iron hinges, small brass pulls, a heavy top board",
    armor_stand="a bare armor stand: dull iron bands bent into the shape of an empty chest and shoulders, on a wooden pole with a crossed "
                "wooden foot, dark gaps between the bands, no armor",
    armor_stand_full="an armor stand: a dented dull steel breastplate with a raised middle ridge, a narrow leather belt, two short steel "
                     "thigh plates below it, on a wooden pole with a crossed wooden foot, no head",
    training_dummy="an old training dummy: a stuffed coarse sackcloth body with arms straight out on a crossbar, a plain sack head with "
                   "stitched eyes and mouth, a faded red ring target on the chest, straw poking from the cuts, on a wooden post with a crossed foot",
    forge="an old stone forge, cold: a raised hearth of rough grey stone blocks with a dark stoke hole, a heap of dead black coal, a "
          "riveted dull iron hood above on two posts, iron tongs hanging, no fire",
    anvil="a heavy old iron anvil with a horn on the left, its worn top face bright and pocked, on a round oak stump with one iron hoop",
    tool_rack="an old wooden tool rack: dark plank board in a grey-brown oak frame on two legs, holding a rusted hammer, long rusted "
              "tongs, a rusted saw and a file, side by side",
    workbench="a heavy old wooden workbench: thick scarred grey-brown oak top on heavy square legs, an iron vise at the right end, a "
              "hammer lying on top, a small box on the shelf below, open space under it",
    coal_pile="a low heap of old black coal: rough dull lumps with a faint grey shine on their upper faces, a few loose bits",
    water_barrel="an old open wooden barrel full of still dark water: worn grey-brown oak staves with grain, three dark iron hoops",
    sarcophagus="a long old stone sarcophagus: worn grey stone, a heavy lid carved with one long sword, plain carved panels on its side, "
                "two black iron bands holding the lid shut, on a low stone step",
    tombstone="an old worn grey tombstone with a rounded top, one corner broken off, a small carved circle, a few worn lines of writing "
              "too faint to read, a crack, a patch of moss, set in a low hump of brown earth",
    urn="an old clay burial urn: round belly, narrow foot, two small ears, a dull painted band, a domed lid sealed with cracked dark "
        "red wax with a few drips",
    stalagmite="a tall natural stalagmite with a smaller one beside it: rough damp grey-tan stone, tapering to a point, long drip marks",
    cage="an old empty iron cage: dull black iron bars on all sides, flat iron floor and roof plates, its barred door swung open, dark "
         "gaps between the bars",
    iron_bars="a small barred opening: five thick dull iron bars with one flat cross bar, set in a frame of rough grey stone blocks, "
              "plain darkness behind",
    chain="one heavy old iron chain slung between two bolted iron plates, a closed iron manacle hanging below each plate, dull worn metal",
    bucket="a small old dented iron bucket with a thin wire handle, empty and dark inside, dull worn metal with a seam",
    throne="an old carved stone throne: a high back with four points and a worn carved crest, thick square arms, a plain worn seat, on one "
           "broad stone step, all one grey stone",
    alchemy_table="a long old wooden alchemy table: grey-brown oak on three pairs of legs, on it a copper still with a bent pipe, a round "
                  "glass flask of dark red liquid on an iron stand, broken glass flasks and a glass retort with amber dregs, small jars, "
                  "glass shards, an old book",
    bottle_shelf="an old wooden shelf with three boards of small glass bottles: dull green, amber, dark red, violet and blue glass with "
                 "pale corks, gaps between them, one bottle on its side, dark back, grey-brown oak frame",
    globe="an old brass star globe: one round tarnished brass ball etched with thin lines and small stars, held in a thin iron half ring, "
          "on a turned brass foot",
    pipe_across="a thick old iron pipe running straight across: dull grey-green metal, one bolted collar in the middle, two dark iron "
                "brackets, patches of brown rust, a small damp drip stain",
    pipe_upright="two old iron pipes standing upright side by side, one thick and one thin: dull grey-green metal, one bolted collar, one "
                 "long dark iron bracket across both, patches of brown rust",
    mushroom_cluster="a cluster of five pale mushrooms of different heights: round tan caps, thick pale stems, dark gills under the caps, "
                     "growing from a crack in brown earth",
    glowing_mushroom="one big mushroom with two tiny ones beside it: a wide domed dull sea-green cap with a few pale spots, dark gills, a "
                     "thick pale stem with a ragged skirt",
    urn_tall="an old burial urn: dark slate-glazed clay, small foot, egg-shaped body, thin neck, two open loop handles, a domed lid sealed with "
             "cracked dark red wax, two thin pale painted lines with a tiny worn skull between them",
    stalagmite_wet="a cluster of natural stalagmites: wet lumpy grey rock columns of different heights with blunt round tips, bulging drip rings, "
                   "melted together at one wide base, a few wet glints",
    mushroom_bent="a cluster of five pale mushrooms growing from one clump: fat bent stalks leaning outward and swelling at the foot, round tan "
                  "caps, dark gills, a little brown earth",
    door_across="a low heavy old wooden door seen from the front: upright worn grey-brown oak planks with dark gaps, two black iron straps with "
                "rivets, a small iron ring handle, a thick wooden post at each side",
    door_up="a heavy old wooden door seen edge on: one long worn oak plank edge running straight up, beside it a narrow slice of its dark plank face "
            "with two thin iron straps",
    stairs_down="a square opening in a stone floor seen from above: a flush worn grey stone rim, five stone steps going down to the right into "
                "black darkness, a rough stone block wall behind them",
    prayer_mat="a small old woven prayer mat lying flat, seen from directly above: faded dark red wool with a pointed arch, a dark blue border "
               "with pale marks, two pale worn patches near the bottom, short fringes",
    grate="a square iron drain grate set flush in a floor, seen from directly above: dull black iron frame and bars, darkness below",
    drain="a round stone floor drain seen from directly above: a worn grey stone ring of blocks, two iron bars across a dark clogged hole",
    vine="several thin pale green vines hanging down, a few small dull leaves, ragged ends, empty space between them")
TAIL = (". Keep the exact shape, outline and faces of the input. Matte, worn, muted colors, soft dark brown edges, no "
        "black outline, no glow, no cast shadow, transparent background.")


def jobs():
    """Every picture of the round: nine tries an object, and in round 1 one with no template, to see what the
    generator does when nothing holds it."""
    names, strengths, bare = ROUNDS[ROUND]
    for n in names:
        for s in STRENGTHS.get(n, strengths):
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
    for n in (n for n in tp.ALL if any(n in r[0] for r in ROUNDS.values())):         # what stays as drawn is never measured
        t, k = load(n); g = lambda a: native(Image.fromarray(a.astype(np.uint8)))
        ok &= show(n + ": itself", g(tp.init(t, n)), t, k)
        flat = t.copy(); F = k[..., 0] > 0
        for p, dy, dx in ((1, 1, 0), (2, 0, -1)):                           # top and side take the front's own tone
            for y, x in zip(*np.where(k[..., p] > 0)):
                q = [t[y + j * dy, x + j * dx, :3] for j in range(1, 9) if 0 <= y + j * dy < len(t) and x + j * dx >= 0 and F[y + j * dy, x + j * dx]][:3]
                if q: flat[y, x, :3] = np.mean(q, 0)
        m = measure(t, t, k); step = m["side"] < .9 or m["top"] > 1.15       # a sack has no faces, so no shading between them to lose
        cases = [("no shading between faces", flat)] * step + [("moved 2 px", np.roll(t, 2, 1))] + ([("mirrored", t[:, ::-1])] if (k[..., 2] > 0).sum() > 40 else [])
        K0 = obl.K; obl.K = .5
        try:
            o = tp.ALL[n](); ys, xs = np.where(o.cls > 0); q = np.dstack([o.rgb, (o.cls > 0) * 255.])[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
            ty, tx = np.where(t[..., 3] > 0); d = np.zeros_like(t); w = min(q.shape[1], t.shape[1] - tx.min()); h = min(q.shape[0], ty.max() + 1)
            d[ty.max() + 1 - h:ty.max() + 1, tx.min():tx.min() + w] = q[-h:, :w]                  # same bottom left corner
            thin = q.shape[1] - (tx.max() + 1 - tx.min()) < 2 and not holds(measure(d, t, k), m)
            if (k[..., 2] > 0).sum() > 40 and n not in tp.FIX:                 # walls and floor things never lean, at any slant
                if thin: print(f"{n}: 8 deep, so it leans only 1 px more at the old slant. The check can't see that; --place cuts it to the outline")
                else: cases.append(("the old deep slant", d))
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


def liked(o, t, k):
    """The open and empty chests keep the liked chest's own body, below the rim: templates.py drew it from that chest."""
    yy, xx = np.mgrid[0:32, 0:32]; m = (t[..., 3] > 0) & ((k[..., 0] > 0) & (yy >= 21) | (k[..., 2] > 0) & (xx >= 25) & (yy >= 45 - xx))
    o = o.copy(); o[m] = t[m]; return o


def own(g, t, k):
    """For a round or flat hung thing only (no side to speak of, so no angle to lose): keep the picture's own outline, and give each new pixel the
    face and the reference color of the nearest template pixel. A template cut would chop a redrawn candle arm."""
    if (k[..., 2] > 0).sum() > 40: sys.exit("this object has a side, so it keeps its template's outline")
    A, B = g[..., 3] > 127, t[..., 3] > 0; by, bx = np.where(B); T, K = np.zeros_like(t), np.zeros_like(k)
    for y, x in zip(*np.where(A)):
        j = np.argmin((by - y) ** 2 + (bx - x) ** 2); T[y, x] = t[by[j], bx[j]]; K[y, x] = k[by[j], bx[j]]
    return T, K


def doors(across, up):
    """The other four doors, from the two generated ones, so that a door is still the same door when it opens. The lock, the handle and the
    shapes are the templates' own; the wood and the straps are the generated ones. Returns {name: (sprite, planes)}."""
    T = {n: load(n) for n in ("door_across", "door_across_open", "door_across_locked", "door_up", "door_up_open", "door_up_locked")}
    out, new = {}, lambda n, m: np.abs(T[n + "_locked"][0] - T[n][0])[..., :3].sum(-1) * m > 24
    for n, g in (("door_across", across), ("door_up", up)):                          # locked: whatever the lock changes, on the generated door
        t = T[n + "_locked"][0]; o = g.astype(float).copy(); m = new(n, t[..., 3] > 0); o[m] = t[m]; o[t[..., 3] == 0] = 0; out[n + "_locked"] = o
    leaf = across[14:32, 9:28].astype(float).copy(); leaf[:, 0, :3] *= .75          # open, up the screen: the front again, its hinge end cut off
    o = np.zeros_like(T["door_up_open"][0]); o[16:34, 7:26] = leaf; out["door_up_open"] = o
    t = T["door_across_open"][0]; o = t.copy(); L = across[..., :3].astype(float) @ LUM; wood = lambda c: c[..., 0] > c[..., 2] * 1.15
    for y, x in zip(*np.where(t[..., 3] > 0)):
        if y > 12 and (x < 3 or x > 28): o[y, x] = across[y, x]; continue            # open, across: the generated posts, and its grain on the drawn edge
        gy, gx = 16 + y % 14, 5 + (x * 7 + y // 14 * 5) % 20
        if wood(t[y, x, :3]) and wood(across[gy, gx, :3].astype(float)): o[y, x, :3] *= np.clip(L[gy, gx] / np.median(L[17:31, 4:28]), .8, 1.2)
    out["door_across_open"] = o
    return {n: (np.clip(o, 0, 255).astype(np.uint8), T[n][1]) for n, o in out.items()}


def place(picks):
    done = {}
    for n, pick in picks.items():
        t, k = load(n); keep = pick.startswith("own:"); g = native(Image.open(f"{RAW}/{pick.removeprefix('own:')}.png"))
        if keep: t, k = own(g, t, k)
        o = done[n] = liked(settle(g, t, k), t, k) if n in STRENGTHS else settle(g, t, k)
        if n == "door_up": m = load("door_up_locked")[0][..., 3] == 0; h = m & (t[..., 3] > 0); h[44:48, 17:21] |= t[44:48, 17:21, 3] > 0; h[:, :19] = False; o[h] = t[h]  # its handle
        print(n, pick, tp.place(tp.IDS[n][1], o, k, n not in tp.HUNG, tp.see(n)))
    if "door_across" in done and "door_up" in done:
        for n, (o, k) in doors(done["door_across"], done["door_up"]).items(): print(n, "from the two doors", tp.place(tp.IDS[n][1], o, k, n not in tp.HUNG))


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

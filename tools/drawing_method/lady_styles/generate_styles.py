"""Six looks for the Lady, each on the same two boards, twelve tries a look, through the art generator (PixelLab). Words only.

    python3 tools/drawing_method/lady_styles/generate_styles.py                        # lists the 72 pictures. Sends nothing, spends nothing
    python3 tools/drawing_method/lady_styles/generate_styles.py --words                # writes PROMPTS.md. Spends nothing
    python3 tools/drawing_method/lady_styles/generate_styles.py --selftest             # proves the limits on a pretend server. Spends nothing
    python3 tools/drawing_method/lady_styles/generate_styles.py --go --credits 1008    # SPENDS, 1008 at most. Once, and only on Rafe's own yes to 1008
    python3 tools/drawing_method/lady_styles/generate_styles.py --collect              # fetches pictures already paid for that weren't picked up. Spends nothing
    python3 tools/drawing_method/lady_styles/generate_styles.py --sheets               # contact sheets. Spends nothing

Two generators, because nobody here has tried either on a whole scene:
  plain  create-image-pixen, 384 x 680, 3 credits each (PixelLab: 1 under 192x192, 2 from there, 3 above 448x448). 6 looks x 3 scenes x 2 seeds = 36
  pro    generate-image-v2, 384 x 688, 25 credits each at the most we expect. 6 looks x 3 scenes x 2 seeds = 36. PixelLab lists 25 for a 512 square and no price for a tall picture
The limits:
- Never more than 1008 in all. Before every call the dearest it could be must still fit.
- It runs once: when raw/ledger.jsonl exists, --go refuses.
- A refusal stops that generator. The other one still runs. Nothing is sent again, except after "too busy", which costs nothing.
- A plain picture that costs more than 3 stops the plain ones. A pro picture over 25 and up to 40 means fewer of them, inside the same 1008. Over 40 stops everything.
"""
import argparse, base64, hashlib, io, json, os, sys, time
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); RAW = os.path.join(HERE, "raw"); REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(REPO, "tools", "pixellab", "probe_6_4"))
from looks import LOOKS, SCENES
CAP, PRO_TOP = 1008, 40
KIND = dict(plain=dict(path="/create-image-pixen", size=(384, 680), cost=3), pro=dict(path="/generate-image-v2", size=(384, 688), cost=25))
NEVER = ("batman", "gotham", "phantom", "deionarra", "planescape", "torment", "marvel", "dc comics", "sasha", "hollowmark", "in the style of", "angry", "sorry", "threat", "nude", "naked")

def jobs():
    """(generator, look, scene, seed). Faces first, because they decide, and one round of all six looks at a time, so that a run cut short still compares them"""
    return [(k, n, s, q) for k, seeds in (("plain", (2101, 2102)), ("pro", (2201, 2202))) for q in seeds for s in (1, 0, 2) for n in LOOKS]
def tag(k, n, s, q): return f"{n}_{SCENES[s]}_{k}_{q}"
def payload(k, n, s, q):
    w, h = KIND[k]["size"]; p = dict(description=LOOKS[n][1][k][s], image_size=dict(width=w, height=h), no_background=False, seed=q)
    return dict(p, detail="highly detailed") if k == "plain" else p
def bad(k, p):
    """why this would be refused or is against the rules, or None"""
    w, h, t = p["image_size"]["width"], p["image_size"]["height"], p["description"]
    if w % 4 or h % 4: return f"{w} x {h}: both sides must divide by 4"
    if k == "plain" and (max(w, h) > 768 or min(w, h) < 32 or w*h > 512*512): return f"{w} x {h} is too big for the plain generator"
    if k == "pro" and not (w <= 384 and h <= 688): return f"{w} x {h}: 384 x 688 is the tallest the pro generator takes"
    if not 1 <= len(t) <= 2000: return f"{len(t)} letters; 2000 is the most"
    if len(t.split()) > dict(plain=90, pro=150)[k]: return f"{len(t.split())} words is long enough that the end may be ignored"
    hit = [x for x in NEVER if x in t.lower()]
    return f"says {hit}" if hit else None

def pictures(j):
    """every picture in an answer, wherever it sits"""
    out = []
    def walk(x):
        if isinstance(x, dict):
            b = x.get("base64")
            if isinstance(b, str) and len(b) > 100:
                try: out.append(Image.open(io.BytesIO(base64.b64decode(b.split(",")[-1]))).convert("RGBA")); return
                except Exception: pass
            for v in x.values(): walk(v)
        elif isinstance(x, list): [walk(v) for v in x]
    walk(j); return out
def charged(j):
    """credits an answer says it cost, or None if it doesn't say"""
    u = (j or {}).get("usage") or ((j or {}).get("last_response") or {}).get("usage") if isinstance(j, dict) else None
    try: c = float(u.get("generations")); return c if c > 0 else None
    except (AttributeError, TypeError, ValueError): return None
def keep(t, j):
    ims = pictures(j)
    for i, im in enumerate(ims): im.save(f"{RAW}/{t}{'' if i == 0 else f'-{i+1}'}.png")
    return [list(im.size) for im in ims]
def wait(v2, jid, nap=8, most=900):
    """the finished job, asked for every few seconds. Asking is free"""
    import requests
    t0, slips = time.time(), 0
    while time.time()-t0 < most:
        try: r = requests.get(f"{v2.V2_BASE}/background-jobs/{jid}", headers=v2._headers(), timeout=60)
        except requests.RequestException: slips += 1; time.sleep(nap); continue
        if r.status_code == 200:
            j = r.json()
            if j.get("status") in ("completed", "failed"): return j
        elif r.status_code in (401, 403, 404): return dict(status=f"HTTP {r.status_code}")
        time.sleep(nap)
    return dict(status="still running")

class Halt(Exception): pass
def go(limit, nap=8):
    import requests, v2_bitforge as v2
    todo = jobs(); listed = sum(KIND[j[0]]["cost"] for j in todo); wrong = [(tag(*j), bad(j[0], payload(*j))) for j in todo if bad(j[0], payload(*j))]
    if os.path.exists(f"{RAW}/ledger.jsonl"): sys.exit("This has been run already: its ledger.jsonl is there. It runs once. Nothing sent.")
    if limit != CAP or listed != CAP: sys.exit(f"This is {len(todo)} pictures for {CAP} credits at most. Say --credits {CAP}. Nothing sent.")
    if wrong: sys.exit(f"Won't send these: {wrong}. Nothing sent.")
    before = v2.pool(v2.balance()); print("credits before:", before, flush=True)
    if before is None or before < CAP: sys.exit(f"Can't see {CAP} credits on the account. Nothing sent.")
    led, spent, made, off, dear = v2.Ledger(RAW), 0., 0, {}, dict(plain=3., pro=25.); led.write(dict(verdict="START", credits_before=before))
    try:
        for k, n, s, q in todo:
            t = tag(k, n, s, q)
            if k in off: continue
            if spent+dear[k] > CAP: off[k] = f"the next one could pass {CAP}"; print(f"{k}: {off[k]}", flush=True); continue
            p = payload(k, n, s, q); row = dict(image_name=t, request=v2._redact(p), surface="v2-http"+KIND[k]["path"]); t0 = time.time(); start = spent
            def end(verdict, why, cost=0.):
                nonlocal spent
                spent += cost; off[k] = f"{t}: {verdict}, {why[:200]}"; led.write(dict(row, verdict=verdict, reason=why[:2000], counted=cost)); print(off[k], flush=True)
            for again in range(4):
                try: r = requests.post(v2.V2_BASE+KIND[k]["path"], headers=v2._headers(), json=p, timeout=600)
                except requests.RequestException as e: r = None; end("BROKE OFF", f"{type(e).__name__}. Counted as paid", dear[k]); break
                if r.status_code not in (429, 529) or again == 3: break
                time.sleep(nap*4)
            if r is None: continue
            if r.status_code not in (200, 202): end("REFUSED", f"HTTP {r.status_code}: {r.text}"); continue
            try: j = r.json()
            except ValueError: end("NO ANSWER", "not readable. Counted as paid", dear[k]); continue
            c = charged(j)
            if k == "pro":
                jid = j.get("background_job_id"); led.write(dict(image_name=t, verdict="SENT", background_job_id=jid))
                if not jid: end("NO JOB", json.dumps(j)[:500]+". Counted as paid", dear[k]); continue
                j = wait(v2, jid, nap); c = charged(j) or c
                if j.get("status") != "completed": end("NOT DONE", f"job {jid} is {j.get('status')}. --collect may fetch it. Counted as paid", c or dear[k]); continue
            sizes = keep(t, j)
            if not sizes: end("NO PICTURE", "the answer held no picture. Counted as paid", c or dear[k]); continue
            if c is None and k == "pro" and not any(q.get("measured") for q in [dear]):       # the answer doesn't say, so look at the account once
                now, ok = v2.settled_pool(); c = before-spent-now if ok and now is not None and 0 < before-spent-now <= 100 else None; dear["measured"] = c
            c = c if c is not None else dear[k] if k == "plain" else dear.get("measured") or PRO_TOP
            spent += c; made += 1; led.write(dict(row, verdict="OK", sizes=sizes, usage=j.get("usage"), counted=c, seconds=round(time.time()-t0, 1)))
            print(f"{t}: made, {c:g} credits, {spent:g} so far", flush=True)
            if c > dear[k]:
                if k == "plain": off[k] = f"{t} cost {c:g}, not 3"; print(off[k], flush=True)
                elif c > PRO_TOP: raise Halt(f"{t} cost {c:g}, more than {PRO_TOP}")
                else: dear[k] = c; print(f"A pro picture costs {c:g}, not 25: there will be fewer, inside the same {CAP}", flush=True)
    except Halt as e: off["all"] = str(e); led.write(dict(verdict="STOPPED", reason=str(e)))
    v, ok = v2.settled_pool(); led.write(dict(verdict="END", made=made, counted=spent, credits_after=v, settled=ok, stopped=off))
    print(f"DONE: {made} of {len(todo)} made, {spent:g} credits counted. Credits after: {v}{'' if ok else ' (still settling)'}."+(f" Stopped early: {off}" if off else "")+" Don't run --go again.")
def collect():
    import v2_bitforge as v2
    for l in open(f"{RAW}/ledger.jsonl"):
        r = json.loads(l)
        if r.get("verdict") == "SENT" and r.get("background_job_id") and not os.path.exists(f"{RAW}/{r['image_name']}.png"):
            j = wait(v2, r["background_job_id"], most=30); print(r["image_name"], j.get("status"), keep(r["image_name"], j))

def sheets():
    """a sheet for each look, a row for each scene, and a sheet for each scene, a row for each look: that one compares like with like"""
    from PIL import ImageDraw
    def sheet(name, rows):
        rows = [(w, [j for j in r if os.path.exists(f"{RAW}/{tag(*j)}.png")]) for w, r in rows]; wide = max(len(r) for _, r in rows)
        if not wide: print(name, "has none"); return
        sh = Image.new("RGB", (wide*200+8, len(rows)*372), (24, 22, 26)); d = ImageDraw.Draw(sh)
        for y, (w, r) in enumerate(rows):
            for x, j in enumerate(r):
                im = Image.open(f"{RAW}/{tag(*j)}.png").convert("RGB"); im.thumbnail((192, 344)); sh.paste(im, (8+x*200, 20+y*372)); d.text((8+x*200, 6+y*372), f"{w} {j[0]} {j[3]}", fill=(220, 210, 190))
        sh.save(f"{HERE}/sheet-{name}.png"); print(f"sheet-{name}.png: {sum(len(r) for _, r in rows)} pictures")
    for n in LOOKS: sheet(n, [(SCENES[s], [j for j in jobs() if j[1] == n and j[2] == s]) for s in range(3)])
    for s in range(3): sheet("all-"+SCENES[s], [(n, [j for j in jobs() if j[1] == n and j[2] == s]) for n in LOOKS])
def words():
    with open(f"{HERE}/PROMPTS.md", "w") as f:
        f.write("# What the art generator is told\n\nMade by `generate_styles.py --words` from `looks.py`. Words only: no start picture goes in.\n")
        for n, (say, sc) in LOOKS.items(): f.write(f"\n## {say}\n"+"".join(f"\n**{w}, {k}.** {t}\n" for i, w in enumerate(SCENES) for k, t in ((k, sc[k][i]) for k in ("pro", "plain"))))
    print("PROMPTS.md written")

def selftest():
    global RAW
    import contextlib, random, re, tempfile, requests, v2_bitforge as v2
    ok, sent = [], []; say = lambda w, g: (ok.append(bool(g)), print(("ok    " if g else "WRONG ")+w))
    all_ = [(j, payload(*j)) for j in jobs()]
    say("72 pictures, 1008 credits, every name once", len(all_) == 72 and sum(KIND[j[0]]["cost"] for j in jobs()) == CAP and len({tag(*j) for j in jobs()}) == 72)
    say("every size is allowed and every wording is clean", not any(bad(j[0], p) for j, p in all_))
    for w, k, sz in (("375 wide", "plain", (375, 680)), ("too big an area", "plain", (512, 688)), ("375 wide, pro", "pro", (375, 688)), ("taller than 688, pro", "pro", (336, 792))): say(f"   a wrong size is caught: {w}", bad(k, dict(image_size=dict(width=sz[0], height=sz[1]), description="x")))
    say("   a name that must not go in is caught", bad("pro", dict(image_size=dict(width=384, height=688), description="like the Phantom")))
    say("she is in every scene, and never sorry or threatening", all(re.search(r"wom[ae]n|goddess|\bshe\b", p["description"], re.I) for _, p in all_))
    class A:
        def __init__(s, c, b): s.status_code, s.b, s.text = c, b, json.dumps(b)
        def json(s): return s.b
    b64 = lambda p: (lambda f: (Image.new("RGB", (p["image_size"]["width"], p["image_size"]["height"]), (90, 60, 40)).save(f, "PNG"), dict(base64=base64.b64encode(f.getvalue()).decode()))[1])(io.BytesIO())
    def server(how=None, pro=25., says=True):
        store, paid = {}, [0.]; sent.clear()
        def post(url, headers=None, json=None, timeout=None):
            k = "plain" if url.endswith("pixen") else "pro"; z = json["image_size"]; sent.append(k); i = sent.count(k)
            if z["width"] % 4 or z["height"] % 4: return A(422, dict(detail="divisible by 4"))
            if how == (k, i, "refused"): return A(422, dict(detail="pretend"))
            if how == (k, i, "breaks"): raise requests.ConnectionError("pretend")
            if how == (k, i, "busy"): return A(429, dict(detail="busy"))
            if k == "plain": c = 5. if how == (k, i, "dear") else 3.; paid[0] += c; return A(200, dict(image=b64(json), usage=dict(generations=c)))
            paid[0] += pro; jid = f"job{i}"; store[jid] = (how == (k, i, "fails"), json); return A(202, dict(background_job_id=jid, status="processing", usage=dict(type="usd", usd=0.)))
        def get(url, headers=None, timeout=None):
            f, p = store[url.split("/")[-1]]
            return A(200, dict(status="failed") if f else dict(status="completed", last_response=dict(images=[b64(p)]), usage=dict(generations=pro) if says else None))
        requests.post, requests.get = post, get; v2.balance = lambda: dict(subscription=dict(generations=pool[0]-paid[0])); v2.settled_pool = lambda: (pool[0]-paid[0], True); return paid
    real = requests.post, requests.get, v2.balance, v2.settled_pool, v2._headers, time.sleep, RAW; pool = [3174.]; v2._headers = lambda: {}; time.sleep = lambda s: None
    def run(c=CAP):
        try:
            with contextlib.redirect_stdout(io.StringIO()) as o: go(c, 0)
        except SystemExit as e: return str(e)
        return o.getvalue()
    def pics(): return len([f for f in os.listdir(RAW) if f.endswith(".png")])
    try:
        for w, kw, n, cost in (("all goes well: 72 pictures, 1008 credits", {}, 72, 1008), ("the same when pro answers don't say what they cost", dict(says=False), 72, 1008), ("pro costs 40: fewer, never past 1008", dict(pro=40.), 58, 988), ("pro costs 60: stops after the first", dict(pro=60.), 37, 168),
                               ("a plain refusal: the 36 pro ones still run", dict(how=("plain", 1, "refused")), 36, 900), ("a pro refusal: the 36 plain ones are kept", dict(how=("pro", 1, "refused")), 36, 108), ("a pro job that fails stops the pro ones", dict(how=("pro", 3, "fails")), 38, 183),
                               ("a plain one that costs 5 stops the plain ones", dict(how=("plain", 2, "dear")), 38, 908), ("a call that breaks off stops its generator", dict(how=("plain", 4, "breaks")), 39, 909), ("too busy once: it waits and goes on", dict(how=("plain", 2, "busy")), 72, 1008)):
            with tempfile.TemporaryDirectory() as d:
                RAW = f"{d}/raw"; paid = server(**kw); out = run(); k = len(sent); say(f"{w} ({pics()}, {paid[0]:g})", pics() == n and paid[0] == cost <= CAP)
                run(); say("   a second --go sends nothing", len(sent) == k)
        with tempfile.TemporaryDirectory() as d:
            RAW = f"{d}/raw"; server(); a, b = run(400), run(500); pool[0] = 300.; e = run(); say("another number, or too few credits, sends nothing", not sent and all("Nothing sent" in q for q in (a, b, e)))
    finally: requests.post, requests.get, v2.balance, v2.settled_pool, v2._headers, time.sleep, RAW = real
    print("PASSED" if all(ok) else "FAILED"); return 0 if all(ok) else 1

if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--credits", type=int, default=0)
    for f in ("go", "selftest", "sheets", "words", "collect"): a.add_argument("--"+f, action="store_true")
    a = a.parse_args()
    if a.selftest: sys.exit(selftest())
    elif a.words: words()
    elif a.sheets: sheets()
    elif a.collect: collect()
    elif a.go: go(a.credits)
    else:
        for j in jobs(): w, h = KIND[j[0]]["size"]; print(f"{tag(*j):38} {w} x {h}   {KIND[j[0]]['cost']}")
        print(f"{len(jobs())} pictures, {sum(KIND[j[0]]['cost'] for j in jobs())} credits at most. Nothing sent.")

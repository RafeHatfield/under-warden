"""Puts the hero, the monsters, the items and the effects into the game: src/Presentation/assets/cast/, named by config/tilesets/under_warden.yaml.

    python3 tools/drawing_method/into_game.py            # writes the pictures again. Same drawings in, same files out
    python3 tools/drawing_method/into_game.py --check    # changes nothing; fails if a file isn't what the drawings make

figures/<name>_1.png          64 x 64, the feet at the foot of the picture, so one entity_y_offset (-16) stands all of them on their square
figures/sasha_<n>.png         the hero's moving pictures, from hero.py: 1 and 2 standing, 3 and 4 walking
figures/<name>_dead.png       64 x 64, the same figure lying on the floor, its middle in the middle
items/<key>.png               32 x 32, one square
effects/<name>.png            32 x 32, not lit by the lamp
<any>_contact.png             the soft shade where it meets the floor, 8 px wider on every side, as objects have

PICKED names the pictures that came back from the art generator and won against the drawing. Everything else is the drawing.
"""
import hashlib
import io
import os
import re
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
from PIL import Image
import cast, effects, fallen, gear, hero, items, monsters, orcs
from figure import SLIM, V, Fig, shade

OUT = os.path.normpath(os.path.join(HERE, "..", "..", "src", "Presentation", "assets", "cast"))
RES = "res://src/Presentation/assets/cast"
# name -> the picture that came back, "<round>/<file>" under figures/. Picked by eye at phone size, in a room (docs/DRAWING-METHOD.md, 12)
PICKED = dict(
    fire_beetle="again/fire_beetle_s210_1340",
    orc="monsters/orc_s225_1341", orc_capped="monsters/orc_capped_s225_1337", orc_shaman="monsters/orc_shaman_s225_1337",
    orc_skirmisher="monsters/orc_skirmisher_s190_1337", orc_brute="monsters/orc_brute_s225_1338", troll="monsters/troll_s190_1338",
    necromancer="monsters/necromancer_s225_1337", web_spider="monsters/web_spider_s150_1339", large_slime="monsters/large_slime_s225_1339",
    slime="monsters/slime_s190_1338",
    potion_tar="potions/tar_s150_1338", potion_slowness="potions/slowness_s150_1337", potion_root="potions/root_s190_1338")
# The hero moves, so he is the drawing from parts, and not the picture that came back for him (again/sasha_s190_1346): that one has no joints to move.
# The look and the cape are Rafe's pick of 2026-12-29 (docs/SASHA-STANDS-OUT.md)
HERO = dict(look="clear", wear="black", on="plume")
# The feather moves by itself, so his seven pictures wear the hat without it, and it has a sheet of its own: every bend side by side, a row for each curl.
# FeatherSway.cs picks one, and has the same two lists.
BENDS, CURLS = (-60, -40, -20, 0, 20, 40, 65, 95, 125, 155), (-45, 0, 45)
TILESET = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../config/tilesets/under_warden.yaml")
SIDE = 64
rgba = lambda p: np.asarray(Image.open(p).convert("RGBA"))


# ---- figures
def finished(name, raw):
    """A generated picture made ours: half its size, the lamp taken off its colors again, and the hand-set face laid back on."""
    folder, pic = raw.split("/"); base = os.path.join(HERE, "figures", folder); a = rgba(os.path.join(base, "raw", pic + ".png")).astype(float)
    H, W = a.shape[:2]; q = a.reshape(H // 2, 2, W // 2, 2, 4).transpose(0, 2, 1, 3, 4).reshape(H // 2, W // 2, 4, 4); on = q[..., 3] > 127
    mean = (q[..., :3] * on[..., None]).sum(2) / np.maximum(on.sum(2), 1)[..., None]          # of the four pixels, the one nearest their mean: colors stay crisp
    k = (np.abs(q[..., :3] - mean[:, :, None]).sum(-1) + 1e6 * ~on).argmin(-1); o = np.take_along_axis(q, k[..., None, None], 2)[:, :, 0]
    o[..., 3] = 255 * (on.sum(2) >= 2)
    if name in FIGURES: o[..., :3] = np.clip(o[..., :3] * np.array(cast.seen(0 if name == "sasha" else 1.5, c=(200, 200, 200))["c"]) / 200, 0, 255)
    keep = rgba(os.path.join(base, "templates", name.removeprefix("potion_") + "_keep.png")); m = keep[..., 3] > 0; o[m] = keep[m]; o[o[..., 3] == 0] = 0
    return o.round().astype(np.uint8)


def settled(a, foot=2):
    """cut to what is drawn and set down in the middle, its lowest pixel `foot` px above the bottom"""
    ys, xs = np.where(a[..., 3] > 0); a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1][:SIDE - foot, :SIDE]; h, w = a.shape[:2]
    o = np.zeros((SIDE, SIDE, 4), np.uint8); o[SIDE - foot - h:SIDE - foot, (SIDE - w) // 2:(SIDE - w) // 2 + w] = a; return o


def dull(a, by=.2):
    """a little of the color gone, as from anything that has lain a while"""
    o = a.astype(float); o[..., :3] += (o[..., :3] @ V(.3, .59, .11))[..., None] * by - o[..., :3] * by; return o.round().astype(np.uint8)


def on_canvas(a):
    """onto 64 x 64, middle on middle and foot on foot"""
    h, w = a.shape[:2]; o = np.zeros((SIDE, SIDE, 4), np.uint8); o[SIDE - h:, (SIDE - w) // 2:(SIDE - w) // 2 + w] = a; return o


PUDDLE = dict(slime=(0, 1.2, 9, 5), large_slime=(0, 1.4, 15, 8))
BONES = dict(slime=[((3, 3.4, -2), (8, 3.2, -3.6))], large_slime=[((5, 3.6, -3), (12, 3.2, -6)), ((9, 3.4, 1), (16, 3.0, 2)), ((-3, 3.4, -6), (2, 3.2, -8))])
ON_BACK = {"cave_spider", "web_spider", "fire_beetle"}


def lying(name, f):
    """Dead, on the floor, its head to the right, and always lit from above. Orcs, the troll, the necromancer and the skeleton have a body drawn for them
    (fallen.py). A creature lies on its back with its legs in the air, and a slime runs out into a puddle."""
    if name in fallen.ALL: return settled(fallen.ALL[name]().draw(SIDE + 16, SIDE + 16, foot=16))
    if name in PUDDLE:
        (x, z, w, h), = (PUDDLE[name],); col = f.parts[0][1]; p = Fig(near=-h)
        p.blob([((0, z, 0), (w, 2.6, h)), ((w * .62, z, -h * .7), (w * .5, 2, h * .5)), ((-w * .7, z, h * .35), (w * .45, 2, h * .5))], 1.2, col, "puddle").ball((-w * .35, z + 1.6, h * .1), (w * .3, 1.6, h * .3), col, "lump", lift=1.12)
        for a, b in BONES[name]: p.limb(a, b, 1.2, .9, cast.seen(1.5, c=(206, 196, 160))["c"], "bone").ball(a, (1.6, 1.4, 1.3), cast.seen(1.5, c=(206, 196, 160))["c"], "bone")
        return settled(p.draw(SIDE, SIDE, foot=16))
    a = f.draw(SIDE, SIDE); ys, xs = np.where(a[..., 3] > 0); tall, wide = np.ptp(ys) + 1, np.ptp(xs) + 1
    if name in ON_BACK: R = np.array([[-1, 0, 0], [0, -1, 0], [0, 0, 1.]]); o = V(0, tall - 3, 0)                  # over on its back
    else: R = np.array([[0, 1, 0], [-1, 0, 0], [0, 0, 1.]]); o = V(-tall / 2 + 1, wide * .36, 0)                      # down on its side
    go = lambda q: R @ V(*q) + o; back = lambda q: (q - o) @ R                                                          # R is a turn, so its inverse is its transpose
    g = Fig(near=f.near, lip=f.lip)
    for make, col, grp, lift, flat in f.parts:
        def made(at, make=make):
            fn = make(lambda q: back(at(go(q)))); return lambda p: fn(back(p))
        g.parts.append((made, col, grp, lift, flat))
    k = 2 if name in ON_BACK else -1
    g.dots = [(go(p), c) for p, c in f.dots]
    g.stamps = [(go(p), ["".join(r) for r in np.rot90(np.array([list(r) for r in rows]), k)], key, on) for p, rows, key, on in f.stamps]
    return settled(g.draw(SIDE + 16, SIDE + 16, foot=16))


FIGURES = {"sasha": cast.sasha, **{n: f for n, f, _ in monsters.ALL}, **{f"{n}_capped": f for n, f in monsters.ALTERNATES.items()}, **orcs.ALL}


# ---- what goes where
def item_pictures():
    """file name -> (picture, does it lie flat). What lies flat casts its shade along its whole length"""
    d = lambda f: f().draw(32, 32); out = {}
    def sheet(a): o = np.zeros((32, 32, 4), np.uint8); o[4:] = a[:, :32]; return o
    for k, f in {**items.DRINK, **items.THROW}.items(): out["potion_" + k] = (d(f), False)
    out["potion_unknown"] = (d(items.unknown), False)
    for k in items.SIGNS: out["scroll_" + k] = (sheet(items.open_scroll(k)), True)
    items.SIGNS["blank"] = ((92, 74, 58), " ".join(["." * 11] * 11)); out["scroll_blank"] = (sheet(items.open_scroll("blank")), True); del items.SIGNS["blank"]
    out["scroll_unknown"] = (sheet(items.unknown_scroll()), True)
    for k, f in gear.WEAPONS.items(): out[k] = (d(f), True)
    for k, f in gear.ARMOR.items(): out[k] = (d(f), False)
    for k, f in gear.WANDS.items(): out["wand_" + k] = (d(f), True)
    for k, f in gear.RINGS.items(): out["ring_" + k] = (d(f), False)
    out["wand_unknown"], out["ring_unknown"] = (d(gear.UNKNOWN["wand"]), True), (d(gear.UNKNOWN["ring"]), False)
    for k in ("hollowmark", "sunder", "key"): out[k] = (d(gear.SPECIAL[k]), True)
    return out


def plume_sheet():
    def one(bend, curl): f = Fig(near=-2.5, lip=1.25); hero.plume(f, hero.HATS[HERO["on"]], (0, 0, 0), bend, curl); return on_canvas(f.draw(56, 60))
    return np.vstack([np.hstack([one(b, c) for b in BENDS]) for c in CURLS])


def head_points():
    """where his head is in each picture, from the first: right and down, in whole pixels. The game lays the feather there"""
    p = [{**hero.REST, **pose} for pose in (*hero.FRAMES.values(), *hero.ACTS.values())]
    return " ".join(f"{round(q['head'][0] - q['tilt'])},{round(-q['head'][1])}" for q in p)


# ---- the files
def made():
    """path under cast/ -> picture"""
    out = {}
    for n, f in FIGURES.items():
        if n == "sasha": continue                                # he is below, with his other pictures
        fig = f(); out[f"figures/{n}_1"] = finished_figure(n) if n in PICKED else fig.draw(SIDE, SIDE); out[f"figures/{n}_1_contact"] = shade(out[f"figures/{n}_1"])
        out[f"figures/{n}_dead"] = a = dull(lying(n, f())); out[f"figures/{n}_dead_contact"] = shade(a, rows=30)
    for i, pose in enumerate((*hero.FRAMES.values(), *hero.ACTS.values()), 1):                                       # 1 to 4 stand and walk, 5 and 6 cut, 7 is hit
        out[f"figures/sasha_{i}"] = a = on_canvas(hero.sasha(**HERO, feather=False, **pose).draw(48 if i <= len(hero.FRAMES) else SIDE, 56)); out[f"figures/sasha_{i}_contact"] = shade(a)
    if HERO.get("on"): out["figures/sasha_plume"] = plume_sheet()
    out["figures/sasha_dead"] = a = settled(fallen.sasha().draw(SIDE + 16, SIDE + 16, foot=16)); out["figures/sasha_dead_contact"] = shade(a, rows=30)       # the end of a run
    for n, (a, flat) in item_pictures().items():
        if n in PICKED: a = finished(n, PICKED[n])
        out["items/" + n], out[f"items/{n}_contact"] = a, shade(a, rows=30 if flat else 4)
    for n, f in effects.ALL.items(): out["effects/" + n] = f()
    a = bundle().draw(32, 32); out["items/bundle"], out["items/bundle_contact"] = a, shade(a); out["items/key_mark"] = key_mark()
    return out


# Touched up by hand after the generator: figures/monsters/templates/<name>_touch.png holds only the pixels that changed. Take a name out and the picture is as it came back.
# The shaman's staff and shoulders were the floor's own brown and grey (Rafe, 2026-12-31: "Small touch up here, I don't want to overdo it, he is close")
TOUCHED = {"orc_shaman"}


def finished_figure(n):
    a = on_canvas(finished(n, PICKED[n]))
    if n in TOUCHED: t = rgba(os.path.join(HERE, "figures", "monsters", "templates", n + "_touch.png")); a = np.where(t[..., 3:] > 0, t, a)
    return a


def bundle():
    """there is something here, and nobody has drawn it yet: a cloth bundle tied at the top"""
    c = (150, 128, 96); return Fig(near=-5).ball((0, 5.4, 0), (8, 5.6, 6), c, "sack").limb((0, 10.4, 0), (0, 12.2, 0), 2.6, 1.8, c, "neck").limb((-.4, 12.4, 0), (-3.4, 15.4, 0), 1.2, 1.7, c, "ear").limb((.4, 12.4, 0), (3.2, 15.8, 0), 1.2, 1.7, c, "ear2").rod((0, 11, 0), (0, 12.2, 0), 2.8, items.STRING, "string")


def key_mark():
    """the key by a lock: 13 x 7, hand set, pale, because the game tints it"""
    rows = (".OOO.........", "O...O........", "O...OOOOOOOOO", "O...Ooooooooo", "O...O...oo.oo", ".OOO....oo.oo", ".ooo....o...o")
    a = np.zeros((7, 13, 4), np.uint8)
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c != ".": a[y, x] = (*((214, 216, 220) if c == "O" else (150, 152, 158)), 255)
    return a


IMPORT = """[remap]

importer="texture"
type="CompressedTexture2D"
uid="uid://{uid}"
path="res://.godot/imported/{name}-{md5}.ctex"
metadata={{
"vram_texture": false
}}

[deps]

source_file="{res}"
dest_files=["res://.godot/imported/{name}-{md5}.ctex"]

[params]

compress/mode=0
compress/high_quality=false
compress/lossy_quality=0.7
compress/uastc_level=0
compress/rdo_quality_loss=0.0
compress/hdr_compression=1
compress/normal_map=0
compress/channel_pack=0
mipmaps/generate=false
mipmaps/limit=-1
roughness/mode=0
roughness/src_normal=""
process/channel_remap/red=0
process/channel_remap/green=1
process/channel_remap/blue=2
process/channel_remap/alpha=3
process/fix_alpha_border=false
process/premult_alpha=false
process/normal_map_invert_y=false
process/hdr_as_srgb=false
process/hdr_clamp_exposure=false
process/size_limit=0
detect_3d/compress_to=0
"""
def import_file(path):
    """what the engine writes beside a picture, so that a fresh copy of the repo opens with no changes. The id is made from the path"""
    res = f"{RES}/{path}.png"; n = int(hashlib.sha256(res.encode()).hexdigest(), 16) & (2 ** 63 - 1); uid = ""
    while n: n, k = divmod(n, 34); uid = "abcdefghijklmnopqrstuvwxy012345678"[k] + uid
    return IMPORT.format(uid=uid, name=os.path.basename(path) + ".png", md5=hashlib.md5(res.encode()).hexdigest(), res=res)


if __name__ == "__main__":
    check = "--check" in sys.argv; wrong = []; pics = made()
    for path, a in pics.items():
        p = os.path.join(OUT, path + ".png"); same = os.path.exists(p) and np.array_equal(rgba(p), a)
        if same: continue
        wrong.append(path)
        if not check:
            os.makedirs(os.path.dirname(p), exist_ok=True); Image.fromarray(np.asarray(a, np.uint8)).save(p, optimize=True)
            if not os.path.exists(p + ".import"): open(p + ".import", "w").write(import_file(path))
    old = open(TILESET).read(); new = re.sub(r'(?m)^(player_head_points: )"[^"]*"', lambda m: f'{m[1]}"{head_points()}"', old)
    if new != old:
        wrong.append("player_head_points")
        if not check: open(TILESET, "w").write(new)
    print(f"{len(pics)} pictures, {len(wrong)} {'differ from the drawings' if check else 'written'}" + (": " + ", ".join(wrong[:12]) if check and wrong else ""))
    sys.exit(check and bool(wrong))

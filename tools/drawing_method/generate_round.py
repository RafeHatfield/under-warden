"""The overnight rounds after the six-drawing test (Rafe, 2026-12-28: "run whatever tests & generations you need overnight, don't wait for my ok").

    python3 tools/drawing_method/generate_round.py --round monsters                       # dry run: lists the calls. Sends nothing
    python3 tools/drawing_method/generate_round.py --round monsters --selftest            # proves the limits on a pretend server
    python3 tools/drawing_method/generate_round.py --round monsters --go --credits 120    # SPENDS. Once a round
    python3 tools/drawing_method/generate_round.py --round monsters --check

The calls, the limits and the once-only record are generate_figures.py's own; a round only says what to draw. Each has a folder of its
own under figures/, so each has a record of its own. What the test said: people gain muscle, hide and cloth. A sword, a wand and a
scroll come back no better at our size.
"""
import argparse
import os
import sys
import generate_figures as g

MONSTERS = dict(
    orc_capped="an orc soldier standing, seen from the front, his heavy head hung low and forward: dull grey-green skin, small tusks, a dented patched iron "
               "skullcap, a rough hide mantle over the shoulders, a hide kilt, a knotted hemp rope round the waist with two hanging ends, rope-wrapped forearms",
    orc_shaman="an old orc shaman standing, seen from the front: dull grey-green skin, small tusks, a pale antlered animal hide pulled over the brow, a shaggy grey "
               "fur over one shoulder, a hide apron with hanging strips, a knotted hemp rope belt, a tall wooden staff topped with a small pale skull",
    orc_skirmisher="a lean orc scout crouching forward, seen from the front: dull grey-green skin, small tusks, a pale cloth headband, a strapped hide vest, two "
                   "javelins with iron points on his back, a short iron knife in each hand",
    orc_brute="a huge hulking orc standing, seen from the front: dull yellow-green skin, a small helmeted head sunk between massive shoulders, dark iron shoulder "
              "plates and wrist bands, a crossed hide harness with an iron buckle, huge fists, an iron-banded tree trunk club on his back",
    troll="a huge old troll standing hunched, seen from the front: dull grey-blue hide with patches of green moss, a long heavy face with a wide flat nose and a row "
          "of blunt teeth, very long arms with clawed hands, a broken sword and broken spear shafts stuck in his back, a brown rag round the hips",
    skeleton="a standing human skeleton, seen from the front: old yellowed bone, dark eye sockets, bare ribs with dark gaps, a notched rusty iron sword in one hand, a "
             "round worn wooden shield with an iron boss on the other arm",
    necromancer="a tall thin hooded necromancer standing, seen from the front: a long worn dusky purple robe in heavy folds, a pointed hood with nothing but black "
                "inside, a small necklace of bones, pale bony hands held out to the sides",
    web_spider="a large long-legged spider, seen from the front: a big round pale grey silk-colored body with thin dark curved bands, a small dull purple head with a "
               "cluster of tiny eyes and pale fangs, eight thin jointed legs",
    large_slime="a big mound of thick dull green slime, wet and smooth with soft pale highlights along its upper left, a few old pale bones sunk inside it",
    cave_spider="a low wide cave spider, seen from the front: a dusky purple-grey round body with one mustard yellow bent mark, a small head with a cluster of tiny eyes "
                "and pale fangs, eight strong hairy jointed legs",
    fire_beetle="a heavy round beetle, seen from the front: a dull dark purple shell split down the middle by one thin glowing orange seam, a small armored head with "
                "short jaws, dark jointed legs",
    slime="a small mound of thick dull green slime, wet and smooth with one soft pale highlight on its upper left, one small old bone sunk inside it")
GEAR = dict(
    leather_armor="an empty brown leather breastplate standing upright by itself: thick worn hide, leather laces down the chest, a belt with an iron buckle, a dark neck hole",
    studded_leather="an empty brown leather breastplate standing upright by itself: thick worn hide with small pale iron studs in rows, a wide leather belt, a dark neck hole",
    chain_mail="an empty short-sleeved chain mail shirt standing upright by itself: dull grey iron rings, a brown leather belt, a dark neck hole",
    leather_helmet="an empty brown leather helmet: stitched thick hide panels, a dull iron brow band with a nose guard, cheek flaps, a dark face opening",
    leather_boots="a pair of worn brown leather boots standing side by side, turned-down cuffs, a strap round each ankle",
    shield="a round wooden shield standing upright, seen from the front: worn brown planks, a dull iron rim, a round iron boss in the middle",
    club="a heavy knotted wooden club lying at a slant, its thick end at the upper right: worn brown wood, a few iron nail heads, a cord grip",
    mace="an iron mace lying at a slant, its round spiked head at the upper right: dull grey iron, a brown wooden handle, a cord grip",
    battleaxe="a battle axe lying at a slant, its head at the upper right: one broad dull steel blade, a wedge, a long brown wooden handle, a cord grip",
    greatsword="a massive two-handed steel sword lying at a slant, its point at the upper right: a wide worn blade, a second small guard above the cross guard, a long "
               "leather cord grip, an iron pommel")
# Not invisibility: the middle of that bottle is a real hole, and the generator would fill it
POTIONS = dict(
    healing="a small round glass flask of deep red liquid with a soft highlight, a short glass neck tied with string, a brown cork",
    protection="a stout square bottle of dark blue glass with a pale tan shield-shaped label, a short neck tied with string, a brown cork",
    speed="a tall thin straight glass bottle of teal green liquid with one long highlight, a narrow neck, a brown cork",
    regeneration="a green glass bottle made of two round bulbs, a small one growing out of a large one, a short neck, a brown cork",
    heroism="a golden amber glass bottle shaped like a trophy cup, two pale glass handles, a small round foot, a short neck, a brown cork",
    antidote="a small straight bottle white as milk, a brown cork, a sprig of two green leaves tied to its neck",
    weakness="a round yellow clay bottle whose long neck has wilted and hangs down over its right side, a pale cloth cap at the end",
    slowness="an hourglass: two round wooden end plates and thin wooden posts, pale sand above, a dark purple bulb below",
    blindness="a round black clay ball with a strip of pale tan cloth tied round its middle like a blindfold, the knot at the right",
    paralysis="a pale grey-green clay ball bound tight in crossed tan ropes, a small knot on top",
    tar="a small brown clay pot brimming with thick black tar running down its front in long drips",
    root="a small brown clay pot burst by thick twisting brown roots, a green sprout with two leaves on top",
    sunburst="a small round bright yellow sun ball with short golden spikes all round",
    fire="a round brown clay jar with a rope round it and a burning rag stuck in its mouth, one small orange flame",
    unknown="a round bottle of dark smoky blue-grey glass, dull wax over the cork, a small pale paper tag tied to its neck")
WIDE = {"cave_spider", "fire_beetle", "slime"}


def drawn(n):
    import gear, items, monsters
    if n in MONSTERS:
        f = {**{t[0]: t[1] for t in monsters.ALL}, "orc_capped": monsters.orc_capped}[n](); a = f.draw(*((64, 32) if n in WIDE else (48, 64))); return a, f.by_hand
    f = {**gear.ARMOR, **gear.WEAPONS, **items.DRINK, **items.THROW, "unknown": items.unknown}[n](); a = f.draw(32, 32); return a, f.by_hand
_test = g.drawn
_cross = lambda names, strengths, seeds: [(n, s, q) for n in names for s in strengths for q in seeds]
ROUNDS = dict(
    # Sasha and the orc again between the two strengths that worked. The strengths sit between "holds nearly always" (225) and "redraws most" (150)
    monsters=({**MONSTERS, "sasha": g.WORDS["sasha"], "orc": g.WORDS["orc"]},
              _cross(MONSTERS, (150, 190, 225), (1337, 1338, 1339)) + _cross(("sasha", "orc"), (190, 225), (1340, 1341, 1342))),
    gear=(GEAR, _cross(GEAR, (150, 190, 225), (1337, 1338))),
    potions=(POTIONS, _cross(POTIONS, (150, 190), (1337, 1338))),
    # Second try for the four where the first gave a tie. Sasha gets the most, because he is always on the screen
    again=({n: {**MONSTERS, "sasha": g.WORDS["sasha"]}[n] for n in ("sasha", "skeleton", "cave_spider", "fire_beetle")},
           _cross(("sasha",), (190, 210), range(1343, 1351)) + _cross(("skeleton", "cave_spider", "fire_beetle"), (180, 210), range(1340, 1344))))


def use(name):
    words, todo = ROUNDS[name]; base = os.path.join(g.HERE, "figures", name)
    g.WORDS, g.TEMPLATES, g.RAW, g.LIMIT = words, os.path.join(base, "templates"), os.path.join(base, "raw"), len(todo)
    g.UNDER_LAMP = {**{n: 1.5 for n in MONSTERS}, "sasha": 0, "orc": 1.5}; g.jobs = lambda: todo
    g.drawn = lambda n: _test(n) if n in ("sasha", "orc") else drawn(n)


if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--round", required=True, choices=ROUNDS); a.add_argument("--credits", type=int, default=0)
    for f in ("go", "selftest", "check", "templates"): a.add_argument("--" + f, action="store_true")
    a = a.parse_args(); use(a.round)
    if a.templates: g.templates()
    elif a.selftest: sys.exit(g.selftest())
    elif a.check: g.check()
    elif a.go: g.go(a.credits)
    else:
        for j in g.jobs(): print(g.tag(*j), "{width} x {height}".format(**g.payload(*j)["image_size"]))
        print(f"{len(g.jobs())} calls, 1 credit each: {len(g.jobs())} credits. Nothing sent.")

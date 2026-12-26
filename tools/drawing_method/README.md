# The drawing method's tools

The method itself is [docs/DRAWING-METHOD.md](../../docs/DRAWING-METHOD.md). Read that first.

You need Python 3 with `numpy` and `Pillow`. The two shell scripts also need Godot 4.7.2 with .NET: set `GODOT` to it, or
leave it unset on a Mac with the app in Applications. Build the game once (`dotnet build UnderWarden.Presentation.csproj`)
and let Godot import (`"$GODOT" --headless --path . --import`) before a capture. With no screen, point `GODOT` at a small
script that runs the engine under `xvfb-run`.

| File | What it does |
|---|---|
| `check_floor.sh` | **Did the floor change?** The engine paints the floor of two rooms and prints a fingerprint. Fails if it differs from `FLOOR.txt`. `--bless` rewrites that file: only on Rafe's word |
| `capture.sh` | One picture of a room under the ratified lamp: `capture.sh <room.json> <out.png>` |
| `oblique.py` | The slim oblique geometry. `Obj.part` for flat fronts with a depth, `Obj.round` for round things |
| `objects.py` | The fifteen stand-ins. Copy `table()` or `chair()` to start a new object |
| `land.py` | Writes the stand-ins as tiles 9940 to 9958. The output is the same every run |
| `templates.py` | Draws the templates the art generator paints over, and writes them as tiles 9960 to 9963 and 9980 to 9985, and batch one as 9900 to 9919 |
| `generate.py` | Sends the templates to the art generator, checks the angle held, and splits the result into the method's layers. Spends nothing without `--go` |
| `column.py` | Writes the round column that lone wall squares become |
| `pictures.py` | Draws the diagrams in the document |
| `bind_pass.py` | Ties Rafe's one-build pass on the worn path check to the build that goes to the phone, once. See [PHONE-WALK-BUILD.md](../../docs/PHONE-WALK-BUILD.md) |

**To add an object to the test room**

1. Write a function in `objects.py` that returns an `Obj`, and add it to the end of `ALL`.
2. Run `python3 tools/drawing_method/land.py`. It stops if the object doesn't fit its squares. New objects land after
   barricade to altar and move the chest and barrel ids up, so check the ids it prints against the room file.
3. Let Godot import the new images.
4. Add it to `src/Presentation/assets/tier0_harness/scenes/tier1_drawing_method.json`, take a picture, and ask someone what
   it is.

**If you change anything about walls or floors**, run both floor checks: `check_floor.sh`, and
`dotnet test --filter FloorArt`, which guards the drawings themselves and runs with the fast tests.

**On the phone:** the room is walked as a review build of its own, beside the real game. See
`tools/tier0_harness/build_review_app.sh` and set `TIER0_SCENE` to the room above.

## Generated art: the test

The generator can't be told an angle, so `templates.py` draws the object's shape, faces, bands and ropes, and the
generator only repaints the surface. Because the shape doesn't move, the template's own map of front, top and side also
splits the result into the game's layers. That is what makes it cheap to repeat, and it only works if the shape holds.

**Making the pictures** needs a machine that has `PIXELLAB_API_TOKEN` in its environment, and Rafe's word for the credits:

```
python3 tools/drawing_method/generate.py --selftest          # must end in PASSED
python3 tools/drawing_method/generate.py                     # lists round five's 54 pictures, sends nothing
python3 tools/drawing_method/generate.py --go --credits 54
python3 tools/drawing_method/generate.py --check
```

Commit `tools/drawing_method/generated/raw/` (pictures and ledger) to the branch. It is safe to run again: a picture that
is there isn't made twice. It stops at the limit, on any refusal, and after the first call that costs other than 1 credit.

It works on batch one (`--round 3`) unless told `--round 1` or `2`.

**Round one, 30:** chest, barrel and barricade. Each object at three strengths (150, 225, 300: how tightly it must keep to the template) with three seeds, and
once with no template at all. That last one should fail the check. If it passes, the check is worthless.

**Round two, 45:** chair, candle stand, banner, weapon rack and standing stone: thin parts, air between parts, cloth, metal
and a tall two-tile thing. Strengths 110, 150 and 225, three seeds. No pictures without a template: round one settled that.

`--check` calls a picture HOLDS, TONE ONLY (the shape held but a face lost its light or dark, which `--place` puts back) or
FAILS. Then `--place chest=<picture> barrel=<picture> barricade=<picture>` writes tiles 9970 to 9973 (round two:
9990 to 9995). The rooms to see them in are `scenes/tier1_generated_test.json` and `scenes/tier1_generated_test_2.json`.
For a round or flat hung thing, `--place banner=own:<picture>` keeps the picture's own outline instead of the template's.

### What came back (2026-12-26, 30 pictures, 30 credits)

In the room: `chest_s150_1339`, `barrel_s225_1339`, `barricade_s150_1337`. Rafe, on seeing them in the room: "These are excellent."

- **The angle holds.** All 27 templated pictures kept the shape (outline 0.95 to 1.00, no drift). The three without a
  template came back in the generator's own view, in red wood with black lines, and failed.
- **The check is too strict on round lids.** It failed two loose barrels only because their lids were redrawn. Look at them.
- **Splitting took no hand work.** `--place` cut each picture into front and top, side, and shade. It trimmed 0 to 14 px that
  crossed the template's outline and filled 2 to 21 px.
- **Loose (150) is the useful end.** At 300 the generator hands back nearly the template. At 150 it repaints grain, lid boards
  and rivets, and it can redesign a lid. Take a few seeds and pick by eye.
- **It adds surface, not design.** At game size the gain over the template is clear on the chest and small on the barrel and
  the barricade. So the template is where the quality and the work are: one per object, drawn first.
- **Half the generator's detail is dropped.** It paints at twice our pixel size, and the game keeps every second pixel.
- **Wood is still too orange in the lamp's light**, though the pictures themselves are brown. That is not the generator's doing.

### Round two (2026-12-26, 45 pictures, 45 credits)

In the room: `chair_s150_1337`, `own:candle_stand_s150_1339`, `own:banner_s110_1338`, `weapon_rack_s150_1339`,
`standing_stone_s225_1338`. **Not judged by Rafe yet.**

| Strength | Hold | What it is good for |
|---|---|---|
| 225 | 14 of 15, and 1 tone fix | Anything whose marks matter. The rune came back as drawn |
| 150 | 5 of 15, 2 tone fixes, 2 to look at | The most useful end for objects with parts |
| 110 | 0 of 15, 1 to look at | Flat hung things, where there is no angle to lose |

- **It adds most where the template is crude.** The weapon rack's blunt shapes became a sword and two axes, and the banner got
  a better skull, folds and a gold hem. The candle stand got turned arms and a stem. The stone gained a little.
  The chair is about even with its template.
- **It invents.** Loose, the stone's rune became a cross or a T, and the mace became an axe. Hold tight (225), or redraw the mark after.
- **The check is about angle, not looks.** It fails a redrawn candle arm or banner hem that is fine to use, so round and flat
  things are judged by eye and keep their own outline. Things with a side must still pass or be cut to the template.
- **Color.** `--place` pulls the object's main material most of the way to the template's color. On round one's chest that only
  makes the right side less red. The chest in the room is the one Rafe liked, placed before this was added.
- **Cost for one object:** 6 to 9 pictures, a template, and a look to choose.

Not tried: creatures, bone, glass, moss, water, and anything that moves.

### Batch one: what the game places at every depth (2026-12-26, 153 credits)

Templates 9900 to 9918, generated 9920 to 9938. Rooms: `scenes/tier1_batch_one_a.json` and `tier1_batch_one_b.json`.

153 pictures: 17 templates, three strengths, three seeds. Crate, shelf, sack, brazier, bench, statue, altar, fountain, planter,
candle, signpost, open chest, empty chest, and:

- **Rubble, three templates.** The game puts about 74 on a floor, and one alone looks stamped. It must not be mirrored to get
  more: a mirrored object shows its left side.
- **Statue, two templates.** The tall one fills two squares, like the standing stone. The small one fits one square.
- **Pillar, none.** 9919 is the walls' own round column, copied.
- **Open and empty chest.** Their body is the liked chest's own pixels (tile 9970), and `--place` puts those pixels back
  over whatever the generator made of them. Strengths 150, 225 and 300, because these two have to match. `Obj.at` pins the left
  edge, so that the chest doesn't jump when it opens.

The altar and the tall statue need a wider or taller footprint in `config/props.yaml`, where both are one square today.
The review room gives rubble a shadow as if it stood tall. That is the room's doing, not the drawing's.

**What came back.** The check held 2 of 45 at strength 110, 15 of 51 at 150, 38 of 51 at 225 and 6 of 6 at 300. All 27 rubbles failed it.

Picked: `crate_s150_1338 shelf_s225_1339 sack_s225_1339 own:brazier_s150_1337 bench_s225_1338 planter_s225_1339 candle_s225_1338
signpost_s225_1339 fountain_s225_1338 statue_s150_1338 statue_small_s225_1338 altar_s150_1338 chest_open_s225_1337
chest_empty_s225_1339 own:rubble_s150_1337 rubble_slab_s225_1338 rubble_chips_s225_1338`

- **Real gains:** the tall statue (hands and a true sword), the altar (cut blocks, a fringed cloth), the first rubble (one lump became
  separate stones), the planter (its plant now stands off the wall). **Some:** crate, bench, sack, brazier.
  **About even:** shelf, candle, signpost, fountain, both chests, the slab and the chips. **Still weak:** the small statue.
- **Rubble fails the check and is fine.** Loose stones may change outline. The slab and chips were cut back to the template.
- Where the drawing is a clear figure, 150 is better than 225. Where it is a box or a tub, 225 keeps it straight.

### Batch two: the first theme's own rooms, floors 1 to 6 (2026-12-26, 198 credits)

`first_theme.py`: 32 objects, 33 templates (two armor stands). Ids 10000 to 10037, generated 10050 to 10087. Rooms:
`scenes/tier1_first_theme_*.json`. What each thing is comes from its description in `config/props.yaml`.

198 pictures: 33 templates, strengths 150 and 225, three seeds. 110 is gone: it held 2 of 45 in batch one.

What was new:

- **A ball** (`ball()`, the globe and the mushroom caps): a plain circle from every side, so no top and no side. Only its
  shading makes it round: lightest a third of the way down and a little left, darkest underneath.
- **Turned things** (`turned()`, urn, cauldron, bucket, stems): one width for each row, with a lit shoulder where it narrows.
- **Iron is drawn a little blue.** Under the orange lamp plain grey turns tan: a breastplate read as a shirt, coal as brown rubble.
- **The bed breaks the "8 deep against a wall" rule.** It lies along the wall and is 20 deep, because a bed 8 deep is a bench.

The table, bed and sarcophagus are two squares wide here and the game gives each one square. The alchemy table already has three.

What came back (05a02267): 91 pictures hold the angle, 8 to look at, 15 with only the tone off (`--place` mends that), 84 fail.
Strength 225 is the safe one for round, thin and figure-like things; 150 holds for boxes and gives them more of their own detail.

- **30 of the 33 are in the rooms as generated.** The other three (urn, stalagmites, mushroom cluster) were drawn again, see below.
- **Gained most:** desk, tool rack, sarcophagus, bed, wardrobe, fireplace, throne, alchemy table.
- **No picture passes, and it doesn't matter:** coal pile, chain, bucket and vine. The check compares light and dark, and that has no
  meaning on a heap or on a chain two pixels thick. By eye they look right, but they gain little over the template.
- **Weak:** the stand with armor (it reads as a crumpled shirt; the bare one is clearer). The glowing mushroom turns olive in
  the lamp and gives no light of its own yet. The upright pipe still looks cut short.
- `own:` is wrong for the bucket: it loses the handle. Right for the chain and the vine.

Picks:

```
table=table_s150_1337 desk=desk_s150_1339 fireplace=fireplace_s150_1338 cauldron=cauldron_s225_1339
bed=bed_s225_1339 nightstand=nightstand_s225_1337 wardrobe=wardrobe_s225_1338
armor_stand=armor_stand_s225_1339 armor_stand_full=armor_stand_full_s225_1337
training_dummy=training_dummy_s225_1339 forge=forge_s225_1338 anvil=anvil_s225_1338
tool_rack=tool_rack_s225_1339 workbench=workbench_s225_1338 coal_pile=coal_pile_s225_1337
water_barrel=water_barrel_s150_1338 sarcophagus=sarcophagus_s225_1338 tombstone=tombstone_s225_1339
cage=cage_s150_1338 iron_bars=iron_bars_s150_1338 chain=own:chain_s225_1337 bucket=bucket_s225_1338
throne=throne_s225_1339 alchemy_table=alchemy_table_s225_1339 bottle_shelf=bottle_shelf_s225_1339
globe=globe_s225_1338 pipe_across=pipe_across_s225_1338 pipe_upright=pipe_upright_s225_1337
glowing_mushroom=glowing_mushroom_s225_1337 vine=own:vine_s225_1337
```

### Second tries, doors, stairs and flat things (2026-12-26, 54 credits)

Templates 10730 to 10752, generated from 10760. Rooms: `scenes/tier1_doors_across.json`, `tier1_doors_up.json`, `tier1_flat_things.json`.

- **Second tries** (`urn_tall`, `stalagmite_wet`, `mushroom_bent`): Rafe couldn't tell what the urn was, the stalagmites looked like
  shark teeth and the mushroom stalk was too straight.
- **The rules for doors, stairs and flat things are approved.** They are at the top of `fixtures.py`. Rafe, 2026-12-26, on
  the drawings in the rooms: "They're awesome, ship it".
- **54 pictures:** the three second tries, two doors, the stairs, the mat, the grate and the drain, at 150 and 225, three seeds.
- **Two doors, not six.** The locked one is the closed one with a lock drawn on, and the open one is cut from the same leaf, so
  that a door is still the same door when it opens. `doors()` in `generate.py` does it when `--place` gets both doors at once.
- **Not generated:** bones, straw, moss, puddle and cobweb. They are thin or see-through, and the generator breaks those up.
- A scene can now say `"on": "flat"` for something that lies in or on the floor.

What came back (8b8833b3): 12 hold, 2 with only the tone off, 40 fail.

- **Generated ones in the rooms:** urn, mushroom cluster, both doors (and the four made from them) and the drain.
- **The drawing stays:** stalagmites (the generator loses the rings that make them read as dripped stone), stairs, prayer mat, grate.
- **Why the flat ones fail:** the generator cuts away the background, and it takes a flat frame that touches the picture's edge for
  background. The stairs lost their stone rim, the grate its bars, the front-facing door its planks in four of six. The check reports
  this as "slid 3 px", but nothing slid. For flat things, draw them by hand.

Picks:

```
urn_tall=urn_tall_s225_1339 mushroom_bent=mushroom_bent_s225_1339 drain=drain_s225_1339
door_across=door_across_s150_1339 door_up=door_up_s225_1338
```

The game would need: a second door picture for walls that run up the screen in place of the quarter turn it does today, two squares
tall; no fade on grates, drains and mats (it draws all of them at 70% today); and cobwebs in the top corners of a room only.

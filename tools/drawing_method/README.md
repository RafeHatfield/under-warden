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
| `templates.py` | Draws the templates the art generator paints over, and writes them as tiles 9960 to 9963 |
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
python3 tools/drawing_method/generate.py                     # lists the 30 pictures, sends nothing
python3 tools/drawing_method/generate.py --go --credits 30
python3 tools/drawing_method/generate.py --check
```

Commit `tools/drawing_method/generated/raw/` (pictures and ledger) to the branch. It is safe to run again: a picture that
is there isn't made twice. It stops at the limit, on any refusal, and after the first call that costs other than 1 credit.

**The 30:** each object at three strengths (150, 225, 300: how tightly it must keep to the template) with three seeds, and
once with no template at all. That last one should fail the check. If it passes, the check is worthless.

`--check` calls a picture HOLDS, TONE ONLY (the shape held but a face lost its light or dark, which `--place` puts back) or
FAILS. Then `--place chest=<picture> barrel=<picture> barricade=<picture>` writes tiles 9970 to 9973, and
`scenes/tier1_generated_test.json` is the room to see them in.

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
| `generate_figures.py` | The art generator's test on six figures and items. Sends nothing without `--go`, which needs Rafe's word and runs once |
| `generate_round.py` | The rounds after that test, each with its own limit and its own record |
| `into_game.py` | **Puts the hero, monsters, items and effects into the game.** Run it after changing any of those drawings. `--check` changes nothing |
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

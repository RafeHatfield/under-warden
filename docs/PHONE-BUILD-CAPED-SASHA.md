# One phone build with the caped Sasha, the new cast and the new light

One test build holding `main` (with the slime fix, #235) and the draft PRs #231 (hero, monsters, items, effects) and #232 (light). It is branch
`art/caped-sasha-build`. It is for trying on the phone: it has no pull request, and it merges neither one. It needs Rafe's own yes to go on the phone.
The branch of the last test build, `art/light-and-cast-build`, stays as it is, because the app "UW Light + Cast" came from it.

Follow `docs/PHONE-GAME-BUILD.md`, with these differences.

**Step 1.** Check out the exact commit you were given, not the tip of the branch:

```bash
cd ~/development/ff/under-warden
git fetch origin
git worktree add -b art/caped-sasha-build ../under-warden-wt/caped-sasha COMMIT
cd ../under-warden-wt/caped-sasha
git status --short          # prints nothing
git rev-parse HEAD          # COMMIT
```

**Step 3.** After the import, also check the pictures: `python3 tools/drawing_method/into_game.py --check` ends with
`0 differ from the drawings`.

**Step 5.** Install it beside the other versions:

```bash
tools/ios_build.sh --bundle-id com.rafehatfield.underwarden.capedsasha --name "UW Caped Sasha"
```

If the phone or the signing refuses one more app, stop and tell Rafe. Don't remove or replace an app to make room.

## What the art critic can and can't judge here

It judges the test room. Against the last round (4bfeaa7e) the only change in that room is the hero: clearer colors, the cape, and the hat with its plume. It sees one still
picture, so a pass says nothing about how he moves, and nothing about the light, which is for the normal game only. Rafe's own look does. `item_exit`
in `docs/FRAME-CRITIC.json` says this.

The room is otherwise the same, so expect the last round's points again
(`git show 462ad673:CRITIC-VERDICT.json`, under `dispositions`):

| Point | For the entry |
|---|---|
| Cracks across the whole room | `ROUTED-ALREADY`, #194 |
| Faint shapes in the black areas | `ROUTED-ALREADY`, #178 |
| The same mark twice on the wall face | `ROUTED-ALREADY`, #228. The normal game no longer does it; the test room still does |
| Standing stone flat | `ROUTED-ALREADY`, #229; its brightness is #204 |
| Stake row crosses the wall edge | `ROUTED-ALREADY`, #207 |
| Pale square under the figure | `ROUTED-ALREADY`, #198 |
| Yellow hotspot east of the figure | `ROUTED-ALREADY`, #184. Toned down in the normal game; the test room still has it |
| The fire pulls the eye | `ROUTED-ALREADY`, #233 |
| The lamp's pool fades in steps | `ROUTED-ALREADY`, #234. The test room's old light |
| New wall-top fill, or a floor whose values follow the courses | Needs Rafe's words again: his answers were for the last builds only |

- **Any point about the hero goes to Rafe, with the picture.** He picked this look himself: *"clearer colours is definitely needed"*, *"Black, grey
  lining"* for the cape, and *"Full white plume"* for the hat. Quote those if a point asks for what he already chose, but the entry still needs his word for this build.
- Any other new point goes to Rafe too. If he wants an issue for it, open it, and name its number in
  `docs/CRITIC-ROUND-CAPED-SASHA-r001.md` before the gate runs, because the gate looks numbers up in `docs/`.
- `STALL-REPORT.md` in the folder is October's, from another branch.

## What to look at on the phone

- Does Sasha stand out now, at a glance, beside monsters and in narrow passages?
- Does he breathe and walk well: one step at a time, on a longer walk, and on Explore?
- Does the plume move the right amount: drifting while he stands, trailing and settling on a walk, whipping on a cut, flying up when he is hit?
- Do the cut and the flinch read, on all four sides? The blade is a stand-in: the game doesn't draw the weapon he carries yet, or a helmet.
- The light, as before: candles, embers, worn paths, and the edge where rock meets the dark.
- To stop him moving, set `player_idle_frames` to 1 and the other three `player_..._frames` to 0 in `config/tilesets/under_warden.yaml` and build again. To get the old light
  back, set `"changesOn": false` in `src/Presentation/assets/look/first_theme.json`.

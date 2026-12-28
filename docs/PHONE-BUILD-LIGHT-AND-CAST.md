# One phone build with the new light and the new cast

Rafe asked for one test build holding draft PRs #232 (light) and #231 (hero, monsters, items, effects). It is branch
`art/light-and-cast-build`. It is for trying on the phone: it has no pull request, and it merges neither one.

Follow `docs/PHONE-GAME-BUILD.md`, with these differences.

**Step 1.** Check out the exact commit you were given, not the tip of the branch:

```bash
cd ~/development/ff/under-warden
git fetch origin
git worktree add -b art/light-and-cast-build ../under-warden-wt/light-and-cast COMMIT
cd ../under-warden-wt/light-and-cast
git status --short          # prints nothing
git rev-parse HEAD          # COMMIT
```

**Step 3.** After the import, also check the pictures: `python3 tools/drawing_method/into_game.py --check` ends with
`0 differ from the drawings`.

**Step 5.** Install it beside the other versions, so that "UW New Look" stays on the phone to compare with:

```bash
tools/ios_build.sh --bundle-id com.rafehatfield.underwarden.lightcast --name "UW Light + Cast"
```

If the phone or the signing refuses one more app, stop and tell Rafe. Don't remove or replace an app to make room.

## What the art critic can and can't judge here

It judges the test room. Against the last round (7dae8ba4) the only change in that room is the hero, who is now Sasha. The
light changes apply to the normal game only, so a pass says nothing about them: Rafe's own look does. `item_exit` in
`docs/FRAME-CRITIC.json` says this.

The room is otherwise the same, so expect the last round's points again
(`git show fbc481a9d:CRITIC-VERDICT.json`, under `dispositions`):

| Point | For the entry |
|---|---|
| Cracks across the whole room | `ROUTED-ALREADY`, #194 |
| Faint shapes in the black areas | `ROUTED-ALREADY`, #178 |
| The same mark twice on the wall face | `ROUTED-ALREADY`, #228. The normal game no longer does it; the test room still does |
| Standing stone flat | `ROUTED-ALREADY`, #229; its brightness is #204 |
| Stake row crosses the wall edge | `ROUTED-ALREADY`, #207 |
| Pale square under the figure | `ROUTED-ALREADY`, #198 |
| Yellow hotspot east of the figure | `ROUTED-ALREADY`, #184. Toned down in the normal game; the test room still has it |
| New wall-top fill, or a floor whose values follow the courses | Needs Rafe's words again: his "The wall art stays." and "The floor art never changes." were for 7dae8ba4 only |

- A point about the hero is new, and it is about real art now. The old "placeholder" `N/A` no longer fits. Bring it to Rafe
  with the picture.
- Any other new point goes to Rafe too. If he wants an issue for it, open it, and name its number in
  `docs/CRITIC-ROUND-LIGHT-AND-CAST-r001.md` before the gate runs, because the gate looks numbers up in `docs/`.
- `STALL-REPORT.md` in the folder is October's, from another branch.

## What to look at on the phone

- Floors 1 to 6: Sasha and the monsters beside the lamp and past it, candles and embers, glowing mushrooms, worn paths, and
  the edge where rock meets the dark.
- Whether walking stays smooth, above all in a room full of candles. That could not be measured off the phone.
- To get the old light back, set `"changesOn": false` in `src/Presentation/assets/look/first_theme.json` and build again.

Known, and the same on `main`: once something has died on a floor, hitting a large slime so that it splits stops the game
(`TurnController.FindSplitPositions` asks a dead monster for its `Fighter`). Close the app and open it again.

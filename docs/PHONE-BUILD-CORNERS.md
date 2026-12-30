# A phone build of the Corners screen

A test build for feeling the Corners main screen in the hand: its bar rises in rows and lets things be carried around. It is branch
`ui/corners-build`: main plus `ui/delightful`. It has no pull request and merges nothing. Rafe said yes to this one
install on 2026-12-30: asked "Should I put it on your phone as UW Corners, beside the others, with the wall art staying as it is for this build?",
the answer was "Yes, install it". That is no yes to a merge.

Follow `docs/PHONE-GAME-BUILD.md`, with these differences.

**Step 1.** Use the tip of the branch:

```bash
cd ~/development/ff/under-warden
git fetch origin
git worktree add ../under-warden-wt/corners ui/corners-build
cd ../under-warden-wt/corners
git status --short          # prints nothing
git log -1 --oneline
```

**Step 3.** After the import, also check the pictures: `python3 tools/drawing_method/into_game.py --check` ends with
`0 differ from the drawings`.

**Step 4.** The art check has to pass before the install. It judges the art test room, which this build leaves exactly as it was in round r001 of the
three main screens build (`docs/CRITIC-ROUND-THREE-SCREENS-r001.md`), so expect that round's points again:

| Point | For the entry |
|---|---|
| Faceted fill in the dark areas | `ROUTED-ALREADY`, #178 |
| Cracks across the floor | `ROUTED-ALREADY`, #194 |
| Flat pale upright | `ROUTED-ALREADY`, #229; its brightness is #204 |
| Barricades across the wall edge | `ROUTED-ALREADY`, #207 |
| Greenish patch on the lit floor | `ROUTED-ALREADY`, #237 |
| The same mark twice on the wall face | `ROUTED-ALREADY`, #228 |
| Pale square under the figure | `ROUTED-ALREADY`, #198 |
| Yellow hotspot east of the figure | `ROUTED-ALREADY`, #184 |
| The fire pulls the eye, or reads as a sticker | `ROUTED-ALREADY`, #233 |
| The lamp's pool fades in steps | `ROUTED-ALREADY`, #234 |
| Wall tops | `CLOSED` for this build, by Rafe's own message in the Mac session given for THIS build: quote it as the `ruling`. If it isn't there, stop before the install and say so |

Any other point is new: stop before the install and say what it is. Commit the verdict and its evidence, and change nothing outside `docs/` after it.

**Step 5.** Install it beside the other test builds:

```bash
find . -name REVIEW_BUILD.json -not -path "./.godot/*"      # prints nothing
tools/ios_build.sh --bundle-id com.rafehatfield.underwarden.corners --name "UW Corners"
```

If the phone or the signing refuses one more app, stop and say so. Don't remove or replace an app to make room.

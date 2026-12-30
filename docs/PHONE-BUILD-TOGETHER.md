# A phone build with everything in it

A test build of all the new screens, the new dialogue and the app icon together. It is branch `ui/together-build`: main plus `ui/delightful`
(PR #239), `voice/sasha-answers` (PR #236) and `art/app-icon` (PR #238). It has no pull request of its own and merges nothing. Rafe said yes to
this one install on 2026-12-30: asked "Should I install UW Together beside the others? Wall art and Sasha stay as they are. If the art check finds
something new in its test room, I'd log it as an issue rather than stop to ask you.", the answer was "Yes, install it". That is no yes to a merge.

Follow `docs/PHONE-GAME-BUILD.md`, with these differences.

**Step 1.** Use the tip of the branch:

```bash
cd ~/development/ff/under-warden
git fetch origin
git worktree add ../under-warden-wt/together ui/together-build
cd ../under-warden-wt/together
git status --short          # prints nothing
git log -1 --oneline
```

**Step 3.** After the import, also check the pictures: `python3 tools/drawing_method/into_game.py --check` ends with
`0 differ from the drawings`.

**Step 4.** The art check has to pass before the install. It judges the art test room, which this build leaves exactly as it was in round r001 of the
Corners build (`docs/CRITIC-ROUND-CORNERS-r001.md`), so expect that round's points again:

| Point | For the entry |
|---|---|
| Faceted fill in the dark areas | `ROUTED-ALREADY`, #178 |
| Cracks across the floor | `ROUTED-ALREADY`, #194 |
| Flat pale upright, the beige pillar | `ROUTED-ALREADY`, #229; its brightness is #204 |
| Barricades across the wall edge | `ROUTED-ALREADY`, #207 |
| The A-frame in the doorway needs a rope or a pin | `ROUTED-ALREADY`, #207 |
| Greenish patch on the lit floor | `ROUTED-ALREADY`, #237 |
| The same mark twice on the wall face | `ROUTED-ALREADY`, #228 |
| Pale square under the figure | `ROUTED-ALREADY`, #198 |
| Yellow hotspot east of the figure | `ROUTED-ALREADY`, #184 |
| The fire pulls the eye, or reads as a sticker | `ROUTED-ALREADY`, #233 |
| The lamp's pool fades in steps | `ROUTED-ALREADY`, #234 |
| Wall tops | `CLOSED` for this build, by Rafe's own message in the Mac session given for THIS build: quote it as the `ruling`. If it isn't there, stop before the install and say so |
| Sasha is drawn at another pixel size than the room | the same: `CLOSED` only by Rafe's own message given for THIS build |

A new point about the test room, which this build doesn't change: open a GitHub issue for it, give the entry that issue as `ROUTED`, name the issue in
`docs/` before the gate runs, and go on. Stop before the install, and say why, only if the build ranks below the approved frame, if the check fails or
is void, or if the point is about something this build changed.

Commit the verdict and its evidence, and change nothing outside `docs/` after it.

**Step 5.** Install it beside the other test builds:

```bash
find . -name REVIEW_BUILD.json -not -path "./.godot/*"      # prints nothing
tools/ios_build.sh --bundle-id com.rafehatfield.underwarden.together --name "UW Together"
```

Its icon on the phone is Sasha with the hat lowered. If it shows the old icon, say so: the build went in without PR #238's picture.

If the phone or the signing refuses one more app, stop and say so. Don't remove or replace an app to make room.

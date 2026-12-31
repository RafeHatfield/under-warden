# The next phone build with everything in it

A test build called **UW Last Stand**, after how a run now ends. It is branch `ui/together-build`, the one UW Together came from, with what was
fixed and added since. It holds main plus:

| Branch | What it brings |
|---|---|
| `ui/delightful` (PR #239) | The screens. New since UW Together: the fallen Sasha at the end of a run, health bars in every part of a map, thrown things that fly and burst, long messages and descriptions shown whole |
| `voice/sasha-answers` (PR #236) | The dialogue. New: a name for every unidentified potion, scroll and wand |
| `art/app-icon` (PR #238) | The app icon, unchanged. Rafe is choosing another, so it is only a stand-in |
| `art/orcs-with-dignity` (PR #241) | The new orcs, as a merge of their own (`c0d12f3bd`). To leave them out: `git revert -m 1 c0d12f3bd` |
| `ui/no-old-pictures` | The old Oryx pictures stay out of the app |

The branch has no pull request of its own and merges nothing.

**It needs Rafe's yes for this one install.** On 2026-12-31 it was asked and not yet answered. Rafe's yes has to be in the Mac session, in Rafe's
own words, before step 4. The yes given on 2026-12-30 was for UW Together only. A yes to this install is no yes to a merge or to TestFlight.

Follow `docs/PHONE-GAME-BUILD.md`, with these differences.

**Step 1.** Use the tip of the branch, in the folder UW Together was built in:

```bash
cd ~/development/ff/under-warden
git fetch origin
cd ../under-warden-wt/together          # not there? git worktree add ../under-warden-wt/together ui/together-build
git status --short                      # prints nothing; if it doesn't, stop and say what it prints
git pull --ff-only origin ui/together-build
git log -1 --oneline
```

**Step 3.** After the import, also check the pictures: `python3 tools/drawing_method/into_game.py --check` ends with
`0 differ from the drawings`.

**Step 4.** The art check has to pass before the install. It judges the art test room, which this build leaves as it was in the last round
(`docs/CRITIC-ROUND-TOGETHER-r001.md`), so expect that round's points again:

| Point | For the entry |
|---|---|
| Faceted fill, or shards, in the dark areas | `ROUTED-ALREADY`, #178 |
| Cracks across the floor | `ROUTED-ALREADY`, #194 |
| Flat pale upright, the beige pillar, the plain post | `ROUTED-ALREADY`, #229; its brightness is #204 |
| Barricades across the wall edge | `ROUTED-ALREADY`, #207 |
| The A-frame in the doorway needs a rope or a pin | `ROUTED-ALREADY`, #207 |
| Greenish patch on the lit floor | `ROUTED-ALREADY`, #237 |
| The same mark twice on the wall face | `ROUTED-ALREADY`, #228 |
| The wall's front face reads thin | `ROUTED-ALREADY`, #240 |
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
tools/ios_build.sh --bundle-id com.rafehatfield.underwarden.laststand --name "UW Last Stand"
```

Its icon is still Sasha with the hat lowered, the same as UW Together's, so go by the name.

If the phone or the signing refuses one more app, stop and say so. Don't remove or replace an app to make room.

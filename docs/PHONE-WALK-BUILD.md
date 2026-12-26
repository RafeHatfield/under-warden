# Putting the drawing-method build on the phone

For a Claude Code session on Rafe's Mac that knows nothing else. It takes branch `art/wall-side-and-oblique` (PR #227) to
an installed app called **UW Drawing**, for Rafe to walk. Follow it top to bottom. Every step says what you should see.

**What Rafe has decided**

- The floor art, floor tile choice and floor layout never change. Wall art stays. If a step here seems to need a change to
  either, stop.
- One pass, 2026-12-25: *"Yes, this build only"*, for the worn path check (`lane-window-held`; the fix is #184). It
  covers this one build. It doesn't cover the art critic, a later build or a merge.
- PR #227 merges only after Rafe has walked it and says so.

**What you never do here:** merge, push to `main`, edit `gate_precheck.py`, `critic_gate.py` or `approved_capture`, change
the pass by hand, or set `YARL_SKIP_CRITIC=1` unless Rafe tells you to in this session.

## 1. Get the branch

From the main checkout of `under-warden`:

```bash
git fetch origin
git worktree add ../under-warden-wt/drawing art/wall-side-and-oblique
cd ../under-warden-wt/drawing
git pull --ff-only
git status --short          # prints nothing
git log -1 --oneline        # the newest commit on PR #227
```

If the branch is already checked out in another worktree, work there instead. Every command below runs from this folder.

## 2. Check what the Mac needs

```bash
export GODOT=/Applications/Godot_mono.app/Contents/MacOS/Godot
"$GODOT" --version                        # 4.7.2.stable.mono...
dotnet --version                          # 8.0.x
dotnet workload list | grep ios           # a line starting with ios
python3 -c "import numpy, PIL; print('ok')"
command -v claude zsh                     # two paths
xcrun devicectl list devices              # Rafe's iPhone, connected and unlocked
```

Every picture the critic uses is in the repo. Nothing outside it is needed: the Oryx picture it once used is retired.

**This Mac is new to the project** (2026-12-25; October's builds came from another one). Rafe has approved these
installs on it, from their official sources: the .NET 8 SDK, its `ios` workload (`dotnet workload install ios`), `numpy`
and `Pillow`. `global.json` asks for SDK 8.0.422 or a newer 8.0 feature release.
If .NET went into the home folder, put it on the path in every terminal you use here, or Godot's export won't find it:

```bash
export DOTNET_ROOT="$HOME/.dotnet" PATH="$HOME/.dotnet:$PATH"
```

Also check these, which a new Mac may lack and which aren't in that approval:

```bash
xcodebuild -version
security find-identity -v -p codesigning | grep "Apple Development"
ls ~/Library/Application\ Support/Godot/export_templates      # 4.7.2.stable.mono
```

If anything outside the approved list is missing, tell Rafe what and stop. Installing or updating it, or signing in to
anything, is their call.

## 3. Build once and import

```bash
dotnet build UnderWarden.Presentation.csproj
"$GODOT" --headless --path . --import
tools/drawing_method/check_floor.sh       # FLOOR UNCHANGED
git status --short                        # still prints nothing
```

If the floor check fails, stop. If `git status` lists files, look at why before going on: they would become part of the
build.

## 4. Run the art critic

```bash
.claude/skills/frame-critic/run_frame_critic.sh
```

It takes its own picture of the test room, then five fresh reviewers judge it blind, one after another,
beside the last room Rafe approved and one picture Rafe rejected.
Close heavy apps first: it refuses under 40% free memory. Let it finish. Don't use `--no-capture`: that replays an old picture and must
never open the gate.

| Exit | Means | Do |
|---|---|---|
| 0 | Passed (`PASS`, `PASS-INSTALL` or `INSTALL-LATEST`) | Go on |
| 1 | Failed | Stop. Show Rafe the picture and what the reviewers said |
| 2 | Void: the capture failed, or a reviewer missed the planted bad picture | Fix a failed capture and run it again. For a missed plant, stop and tell Rafe: the judging failed, not the art |
| 3 | A guard stopped the line | Stop. `STALL-REPORT.md` says why. It is Rafe's to rule on |
| 4 | `claude` isn't on the PATH | Fix the PATH and run it again |

**After a pass, every item in `flip_list` in `CRITIC-VERDICT.json` needs an entry in `dispositions`.** You may write
`ROUTED-ALREADY` or `ROUTED`, and only for something an existing issue really covers: `item` (the flip's words), `state`,
`cites` (such as `#184`), `lane`, and `measured` (why that issue owns it). October's entries show the shape:

```bash
git show e8842ed0:CRITIC-VERDICT.json | python3 -c "import json,sys; print(json.dumps(json.load(sys.stdin)['dispositions'], indent=1))"
```

An item about the new walls or columns is about this build. Don't route it away: bring it to Rafe. `CLOSED`, `PARKED` and
`N/A` need Rafe's own words. Then:

```bash
python3 .claude/skills/frame-critic/critic_gate.py; echo "exit $?"      # exit 0
```

## 5. Tie the pass to this build

```bash
python3 tools/drawing_method/bind_pass.py         # tied to build ...
python3 tools/tier0_harness/gate_precheck.py      # lane-window-held: EXCEPTED for this build only
```

The pass is already written in `docs/GATE-CONDITIONS.json` in Rafe's words, with the build left `UNBOUND`, which matches
nothing. The critic's picture is part of the build, so the build has no final identity until the critic has run. The
script fills it in once and refuses a second build.

From here **change nothing outside `docs/`**. Any other change makes both the verdict and the pass lapse, and the pass is
then used up: ask Rafe.

## 6. Commit, build, install

```bash
git add CRITIC-VERDICT.json .claude/skills/frame-critic/history docs/GATE-CONDITIONS.json \
        tools/tier1_floors/evidence/combined.png tools/tier1_floors/evidence/combined.log
git status --short        # only those files, all staged
git commit -m "Critic verdict and one-build pass for the drawing-method walk"

export TIER0_BUNDLE_ID=com.rafehatfield.underwarden.drawing
export TIER0_APP_NAME="UW Drawing"
export TIER0_SCENE=res://src/Presentation/assets/tier0_harness/scenes/tier1_drawing_method.json
tools/tier0_harness/build_review_app.sh
```

It checks the critic and the pass again, builds, signs and installs beside any other version on the phone. When it fails,
the reason is in `.ios-build/export.log`, `xcodebuild.log` or `install.log`. If only the install failed, wake and unlock the
phone and run the last line again.

## 7. Check it on the phone

In the same terminal, with the phone unlocked:

```bash
TIER0_EXPECT_WALLS=1 tools/tier0_harness/verify_on_device.sh
```

It opens the app and reads the app's own log back. It should find the bundle, name this commit, and report the scene
`tier1_drawing_method`. With more than one device paired, add `--device` and the iPhone's id. Then push the branch, so the record is on the PR:

```bash
git push origin art/wall-side-and-oblique
```

## 8. Hand it to Rafe

Tell Rafe that **UW Drawing** is on the phone, how the critic judged it, and what was routed. Include how many of the
five reviewers put the new room above the last approved one (`panel.above_reference` in `CRITIC-VERDICT.json`). Three rooms joined by two
hallways. Worth a look: wall ends and corners, the round columns, and whether the objects sit in the room. The hero, fire,
barricades and wood color are older art and come next. The worn path is still too shiny: that is #184.

Leave the pull request open. The next word is Rafe's.

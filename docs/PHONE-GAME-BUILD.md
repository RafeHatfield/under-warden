# Putting the normal game on the phone

For a Claude Code session on Rafe's Mac that knows nothing else. It takes a branch to an installed app that starts at the
menu and plays real floors. (A **review** build opens one test room instead: `docs/PHONE-WALK-BUILD.md`.)

Installing waits for Rafe's yes, for that build. Never merge, push to `main`, or set `YARL_SKIP_CRITIC=1` unless Rafe says
so in this session. The floor art never changes: if a step seems to need it, stop.

The first use is branch `art/new-look-in-game`, as an app called **UW New Look**, beside any other version on the phone.

## 1. Get the branch

From the main checkout, `~/development/ff/under-warden`. The worktrees `drawing` and `generated` belong to other branches.

```bash
git fetch origin
git worktree add ../under-warden-wt/new-look art/new-look-in-game
cd ../under-warden-wt/new-look
git status --short          # prints nothing
git log -1 --oneline
```

## 2. Check what the Mac needs

As step 2 of `docs/PHONE-WALK-BUILD.md`. In every terminal used here:

```bash
export GODOT=/Applications/Godot_mono.app/Contents/MacOS/Godot
export DOTNET_ROOT="$HOME/.dotnet" PATH="$HOME/.dotnet:$PATH"      # if .NET is in the home folder
```

## 3. Build once, import, check the floor

```bash
dotnet build UnderWarden.Presentation.csproj
"$GODOT" --headless --path . --import
tools/drawing_method/check_floor.sh       # FLOOR UNCHANGED
git status --short                        # still prints nothing
```

A picture of a real floor, without the phone (depth, seed and square are yours to pick; the log lists rooms and objects):

```bash
"$GODOT" --path . --art-scene-capture --capture-out /tmp/floor.png \
    --capture-width 750 --capture-height 1334 --floor 2 --seed 7
```

## 4. Run the art critic

Every install needs its verdict for this exact build (`CLAUDE.md`). Run it, and dispose of its points, as step 4 of
`docs/PHONE-WALK-BUILD.md`, then commit the verdict and its evidence:

```bash
.claude/skills/frame-critic/run_frame_critic.sh
python3 .claude/skills/frame-critic/critic_gate.py; echo "exit $?"      # exit 0
```

It judges the test room, not a generated floor. The worn path check, `TIER0_SCENE` and `verify_on_device.sh` are for review
builds: a normal game needs none of them.

## 5. Build and install

There must be no `REVIEW_BUILD.json` in the folder, or the app opens a test room:

```bash
find . -name REVIEW_BUILD.json -not -path "./.godot/*"      # prints nothing
tools/ios_build.sh --bundle-id com.rafehatfield.underwarden.newlook --name "UW New Look"
```

Its own bundle id gives it its own saves, so no run that was started in the old look is carried over. If only the install
failed, wake and unlock the phone and run it again. The minimum iOS version is 15.0, because Xcode 27 refuses 14.0.

## 6. Hand it to Rafe

Open the app and start a new game: it should show the menu, then a floor with stone walls lit by a lamp. Tell Rafe that it is
on the phone and how the critic judged it.

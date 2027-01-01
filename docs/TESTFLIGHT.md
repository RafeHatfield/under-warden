# The Under-Warden on TestFlight

For a Claude Code session on Rafe's Mac that knows nothing else. It takes the build Rafe played as UW Last Stand, plus the signs,
to a small group of testers. Rafe on 2026-12-31: "it's ready to put in front of a small closed test flight group for look & feel feedback".
The testers are the friends already on the account from Gemfall, so they are **internal** testers: no review by Apple.

Two parts, with a stop between them:

| Part | What it does | What it needs |
|---|---|---|
| 1. Build and check | The art check, then packs the tester build on this Mac and checks it. Nothing leaves the Mac, nothing goes on the phone | Rafe's word to start. Given on 2026-12-31: "Add signs and build" |
| 2. Upload | Sends that same packed build to Apple | **Rafe's own yes to the upload, in this session, after part 1**, and the app record below |

A yes to part 1 is no yes to part 2. Neither is a yes to a merge or an install. Never print or copy a password, a key or a key's file name.

## What the testers get

| | |
|---|---|
| Name under the icon | **Under-Warden**. "The Under-Warden", the project's name, gets cut off there |
| App ID | `com.rafehatfield.underwarden` |
| Version | 0.1.0, and a build number made of the date and time, so it always goes up |
| Kind | Release: no Explore mode, no Testing, no debug options |

The game is the one Rafe played, commit `97f686904`, plus the signs (branch `fix/signs-on-the-phone`): commit `441377596`. Signs never loaded on a phone
before. Wall paintings stay out: they have no picture yet, and one without a picture is an unseen square that blocks the way (#26). Nothing
else changed. **Don't merge `main` into this branch before this build**: what was merged there on 2026-12-31 stays out of it.

The script stops if any file outside `docs/`, `.claude/` and the art check's own records differs from that commit. The name, the ID and the
numbers go in while packing.

## How Gemfall does it

Gemfall already goes to TestFlight from this Mac. Its repo is `~/development/ff/gemfall`, and it uploads **with a key file**, through
`tools/testflight_upload.sh` (looked up on the Mac on 2026-12-31). Part 2 uses the same key. Read that script, no more: change nothing in
the repo, run none of its scripts, and open no key file (`.p8`, `.p12`, `.env` and the like).

## Part 1: build and check

```bash
cd ~/development/ff/under-warden-wt/together
git status --short                                   # prints nothing; if it doesn't, stop and say what it prints
git pull --ff-only origin ui/together-build
export GODOT=/Applications/Godot_mono.app/Contents/MacOS/Godot
export DOTNET_ROOT="$HOME/.dotnet" PATH="$HOME/.dotnet:$PATH"      # if .NET is in the home folder
dotnet build UnderWarden.Presentation.csproj
"$GODOT" --headless --path . --import
tools/drawing_method/check_floor.sh                  # FLOOR UNCHANGED
git status --short                                   # still prints nothing
```

**The art check comes first.** The signs are code that goes into the game, so the last verdict no longer counts. Run a round as step 4 of
`docs/PHONE-BUILD-LAST-STAND.md` says, with the same table of repeated points: the art test room is the same to the pixel as in the last
two rounds. Two points, the wall tops and Sasha's pixel size, can only be closed by Rafe's own message given for THIS build. If it isn't in
the session, stop and say so. Commit the verdict and its evidence, and push.

Then pack:

```bash
docs/testflight/testflight.sh build
```

It ends with **PART 1 IS DONE** and the exact line for part 2. Every check reads the packed app itself: name, ID, numbers, iPhone only,
the encryption statement, the privacy file, the game's code, the signature and the icon. On `STOP`, say what it printed and
go no further.

If packing fails over signing or a profile, the Mac's own papers for this ID have run out. Renewing them reaches Apple's site, so
ask Rafe first, then run `SIGNING_UPDATES=1 docs/testflight/testflight.sh build`.

**Stop here.** Report the version, the build number and the checks, and wait.

## What Rafe does on Apple's site first

The app record has to be there before part 2. Rafe makes it: App Store Connect, Apps, **+**, New App, with the bundle ID above.

## Part 2: upload

Only after Rafe's yes. Nobody has to be signed in to Xcode for it, because it uses Gemfall's key. In the same terminal, set these three the
way `tools/testflight_upload.sh` in Gemfall's repo gets them, and print none of them:

| Set | To |
|---|---|
| `ASC_KEY_PATH` | the full path of the key file |
| `ASC_KEY_ID` | the key's ID |
| `ASC_ISSUER_ID` | the issuer's ID |

```bash
for v in ASC_KEY_PATH ASC_KEY_ID ASC_ISSUER_ID; do [ -n "$(eval echo \$$v)" ] && echo "$v is set" || echo "$v is MISSING"; done
[ -r "$ASC_KEY_PATH" ] && echo "the key file is there"
```

Then `export` them and use the line that part 1 printed:

```bash
export ASC_KEY_PATH ASC_KEY_ID ASC_ISSUER_ID
docs/testflight/testflight.sh upload .ios-build/testflight-NUMBER
```

It checks the same package again, signs it for TestFlight and sends it. If Apple says the key may not make or use a
distribution certificate, stop and report it: that is a setting of the key, and Rafe's to change. The first time, Xcode may make a distribution certificate or
profile on the account by itself. The build is marked for internal testers only, so it can't reach outside testers or the
App Store by mistake.

It ends with **PART 2 IS DONE**. Apple then goes through the build, and writes to Rafe if something is wrong. The rest is on Apple's
site and is Rafe's: opening it first, then adding the friends.

If it says `STOP`, report what it printed. Don't raise the version, change the ID or make a key to get past it.

## Tried out

2026-12-31, on a Linux computer: the script with stand-ins for Apple's tools, every stop included, and the game itself packed as a release
build with its code compiled ahead, as iOS needs it. That one opens, plays, saves, goes on, and shows its signs. Part 1 has since run on the Mac:
version 0.1.0, build 202701010207, every check passed (verdict commit `26a8e540`). The upload has not run yet.

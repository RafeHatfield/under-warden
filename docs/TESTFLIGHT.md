# The Under-Warden on TestFlight

For a Claude Code session on Rafe's Mac that knows nothing else. It takes the build Rafe played as UW Last Stand to a small
group of testers. Rafe on 2026-12-31: "it's ready to put in front of a small closed test flight group for look & feel feedback".
The testers are the friends already on the account from Gemfall, so they are **internal** testers: no review by Apple.

Two parts, with a stop between them:

| Part | What it does | What it needs |
|---|---|---|
| 1. Build and check | Packs the tester build on this Mac and checks it. Nothing leaves the Mac, nothing goes on the phone | Rafe's word to start |
| 2. Upload | Sends that same packed build to Apple | **Rafe's own yes to the upload, in this session, after part 1**, and the app record below |

A yes to part 1 is no yes to part 2. Neither is a yes to a merge or an install. Never print or copy a password, a key or a key's file name.

## What the testers get

| | |
|---|---|
| Name under the icon | **Under-Warden**. "The Under-Warden", the project's name, gets cut off there |
| App ID | `com.rafehatfield.underwarden` |
| Version | 0.1.0, and a build number made of the date and time, so it always goes up |
| Kind | Release: no Explore mode, no Testing, no debug options |

The game is the one Rafe played, commit `97f686904`: the script stops if any file outside `docs/`, `.claude/` and the art check's own records
differs. That is why it lives in `docs/`, and why the art check's verdict still covers this build. Only the name, the ID and
the numbers differ, and they go in while packing.

## Before part 1: how does Gemfall do it?

Gemfall already goes to TestFlight from this Mac. Look at how, **read only**. Change nothing in its repo, run none of its scripts, and
open no key file (`.p8`, `.p12`, `.env` and the like).

```bash
cd ~/development/deathmatch
git grep -lE "exportArchive|altool|iTMSTransporter|fastlane|authenticationKey|testflight" -- . | head -20      # names only
```

Read the script it names, and say in a line which of these it is:

- **Xcode's own sign-in** (`-exportArchive` with no key): part 2 works as it stands.
- **A key file** (`-authenticationKeyPath`, or `altool --apiKey`): set `ASC_KEY_PATH`, `ASC_KEY_ID` and `ASC_ISSUER_ID` in the terminal the way
  Gemfall's script gets them, without printing them. Part 2 picks them up.
- **Something else**, such as fastlane: stop after part 1 and say what it is.

## Part 1: build and check

```bash
cd ~/development/ff/under-warden-wt/together
git status --short                                   # prints nothing; if it doesn't, stop and say what it prints
git pull --ff-only origin ui/together-build
export GODOT=/Applications/Godot_mono.app/Contents/MacOS/Godot
export DOTNET_ROOT="$HOME/.dotnet" PATH="$HOME/.dotnet:$PATH"      # if .NET is in the home folder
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

On this Mac Rafe has to be signed in to Xcode (Settings, Apple Accounts) with the account that holds the membership, unless Gemfall's
way uses a key. Signing in is Rafe's to do.

## Part 2: upload

Only after Rafe's yes. Use the line that part 1 printed:

```bash
docs/testflight/testflight.sh upload .ios-build/testflight-NUMBER
```

It checks the same package again, signs it for TestFlight and sends it. The first time, Xcode may make a distribution certificate or
profile on the account by itself. The build is marked for internal testers only, so it can't reach outside testers or the
App Store by mistake.

It ends with **PART 2 IS DONE**. Apple then goes through the build, and writes to Rafe if something is wrong. The rest is on Apple's
site and is Rafe's: opening it first, then adding the friends.

If it says `STOP`, report what it printed. Don't raise the version, change the ID or make a key to get past it.

## Tried out

2026-12-31, on a Linux computer: the script with stand-ins for Apple's tools, every stop included, and the game itself packed as a release
build with its code compiled ahead, as iOS needs it. That one opens, plays, saves and goes on. The packing and the upload themselves have not run yet.

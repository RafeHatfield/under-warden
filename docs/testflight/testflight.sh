#!/bin/bash
# The Under-Warden for TestFlight, from Rafe's Mac. Read docs/TESTFLIGHT.md first.
#
#   docs/testflight/testflight.sh build              part 1: builds, packs and checks. Nothing leaves the Mac
#   docs/testflight/testflight.sh check  FOLDER      the checks of part 1 again
#   docs/testflight/testflight.sh upload FOLDER      part 2: sends it to Apple. Only on Rafe's yes to the upload
#
# It lives in docs/ on purpose: the art check's verdict covers every file outside docs/, and testers get exactly
# what was judged. It changes no tracked file: the name, the ID and the numbers go in while packing.
#
# It prints no key. If this Mac uploads with a key file and not with Xcode's own sign-in, set these three first,
# and don't print them:  ASC_KEY_PATH  ASC_KEY_ID  ASC_ISSUER_ID
set -euo pipefail

GAME="44137759625ca056a709b81bf95df0c11d16e310"        # what Rafe played as UW Last Stand (97f686904), plus the signs
APP_ID="com.rafehatfield.underwarden"
APP_NAME="Under-Warden"                                # under the icon. "The Under-Warden" gets cut off there
VERSION="${VERSION:-0.1.0}"
ASM="UnderWarden.Presentation"

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
GODOT="${GODOT:-/Applications/Godot_mono.app/Contents/MacOS/Godot}"
TEAM_ID="${TEAM_ID:-S2WHBSKV97}"

fail() { echo "STOP: $*" >&2; exit 1; }
ok()   { echo "  ok   $*"; }
PB="${PB:-/usr/libexec/PlistBuddy}"
read_plist() { local v; if v="$("$PB" -c "Print :$2" "$1" 2>/dev/null)"; then printf '%s' "$v"; fi; }

# --- the checks: every one reads the packed app itself ---------------------------------------------------------
check() {
	local out="$1" bad=0
	local app plist fw got want pair key bin_min plist_min
	app="$(find "$out/UnderWarden.xcarchive/Products/Applications" -maxdepth 1 -name '*.app' -print -quit 2>/dev/null || true)"
	[ -n "$app" ] || fail "no app in $out/UnderWarden.xcarchive"
	plist="$app/Info.plist"
	echo "== check $app"

	for pair in "CFBundleIdentifier=$APP_ID" "CFBundleDisplayName=$APP_NAME" "CFBundleShortVersionString=$VERSION" \
	            "CFBundleVersion=$(cat "$out/BUILD_NUMBER")" \
	            "ITSAppUsesNonExemptEncryption=false" "UIFileSharingEnabled=false" \
	            "UIDeviceFamily:0=1" "UISupportedInterfaceOrientations:0=UIInterfaceOrientationPortrait"; do
		key="${pair%%=*}"; want="${pair#*=}"; got="$(read_plist "$plist" "$key")"
		if [ "$got" = "$want" ]; then ok "$key $got"; else echo "  BAD  $key is '$got', should be '$want'"; bad=1; fi
	done
	[ -z "$(read_plist "$plist" UIDeviceFamily:1)" ] && ok "iPhone only" || { echo "  BAD  it says it runs on more than iPhone"; bad=1; }

	fw="$app/Frameworks/$ASM.framework"
	if [ -f "$fw/$ASM" ]; then
		ok "the game's code is inside"
		# Apple turns a build away when a framework's program needs a newer iOS than its own Info.plist says
		bin_min="$(xcrun vtool -show-build "$fw/$ASM" 2>/dev/null | awk '$1 == "minos" || $1 == "version" {print $2; exit}')"
		plist_min="$(read_plist "$fw/Info.plist" MinimumOSVersion)"
		if [ -z "$bin_min" ] || [ -z "$plist_min" ]; then
			echo "  BAD  can't read which iOS the code needs (program '$bin_min', Info.plist '$plist_min')"; bad=1
		elif [ "$(printf '%s\n%s\n' "$bin_min" "$plist_min" | sort -t. -k1,1n -k2,2n | tail -1)" = "$plist_min" ]; then
			ok "the code needs iOS $bin_min, its Info.plist says $plist_min"
		else
			echo "  BAD  the code needs iOS $bin_min, but its Info.plist says $plist_min: Apple would turn it away"; bad=1
		fi
	else
		echo "  BAD  no $ASM.framework: this app would open to a black screen"; bad=1
	fi

	if [ -f "$app/PrivacyInfo.xcprivacy" ] && plutil -lint -s "$app/PrivacyInfo.xcprivacy"; then
		ok "the privacy file is inside"
		for key in NSPrivacyAccessedAPICategoryFileTimestamp NSPrivacyAccessedAPICategorySystemBootTime NSPrivacyAccessedAPICategoryDiskSpace; do
			grep -q "$key" "$app/PrivacyInfo.xcprivacy" && ok "$key" || { echo "  BAD  $key is missing"; bad=1; }
		done
	else
		echo "  BAD  no readable PrivacyInfo.xcprivacy"; bad=1
	fi

	codesign --verify --deep --strict "$app" 2>/dev/null && ok "signed" || { echo "  BAD  the signature doesn't verify"; bad=1; }
	[ "$(sips -g hasAlpha "$ROOT/icon.png" 2>/dev/null | awk '/hasAlpha/ {print $2}')" = "no" ] && ok "the icon has no see-through parts" \
		|| { echo "  BAD  the icon has see-through parts"; bad=1; }
	echo "  from iOS $(read_plist "$plist" MinimumOSVersion), size $(du -sh "$app" | cut -f1 | tr -d ' ')"
	[ "$bad" = 0 ] || fail "a check failed. Don't upload this one"
}

# --- part 1 -----------------------------------------------------------------------------------------------------
build() {
	local num out changed xcproj scheme
	cd "$ROOT"
	[ -x "$GODOT" ] || fail "Godot isn't at $GODOT"
	case "$("$GODOT" --version 2>/dev/null | tail -1)" in *mono*) ;; *) fail "$GODOT isn't the .NET build of Godot" ;; esac
	[ -d .godot/imported ] || fail "nothing is imported yet: do step 3 of docs/PHONE-GAME-BUILD.md first"

	echo "== is this the game Rafe chose?"
	[ -z "$(git status --porcelain)" ] || fail "the folder has changes that aren't committed: $(git status --porcelain | head -5)"
	# The same files the art check leaves out: words about the build, none of which change the game
	changed="$(git diff --name-only "$GAME" HEAD -- . ':!docs' ':!.claude' ':!CRITIC-VERDICT.json' ':!tools/tier1_floors/evidence')"
	[ -z "$changed" ] || fail "these differ from the build Rafe chose: $changed"
	[ ! -e src/Presentation/assets/tier0_harness/REVIEW_BUILD.json ] || fail "a review marker is here: this would open a test room"
	python3 .claude/skills/frame-critic/critic_gate.py > /dev/null || fail "the art check has no verdict for this build: do the art check in docs/TESTFLIGHT.md first"
	ok "the same game, and the art check's verdict covers it"

	num="$(date -u +%Y%m%d%H%M)"                    # goes up by itself with every build
	out="$ROOT/.ios-build/testflight-$num"; mkdir -p "$out/xcodeproj"; echo "$num" > "$out/BUILD_NUMBER"

	echo "== export (a few minutes)"
	"$GODOT" --headless --path "$ROOT" --export-release iOS "$out/xcodeproj/UnderWarden.xcodeproj" > "$out/export.log" 2>&1 \
		|| { tail -20 "$out/export.log" >&2; fail "the export failed: $out/export.log"; }
	# Godot can fail at the C# part and still say it went well
	! grep -qE "Export \.NET Project|Failed to build project" "$out/export.log" || fail "the C# part failed: $out/export.log"
	xcproj="$(find "$out/xcodeproj" -maxdepth 2 -name '*.xcodeproj' -print -quit)"
	[ -n "$xcproj" ] || fail "the export made no Xcode project: $out/export.log"
	scheme="$(basename "$xcproj" .xcodeproj)"

	echo "== pack (a few minutes)"
	# Signed for this Mac only, with what is already on it: no -allowProvisioningUpdates, so nothing is made on
	# Apple's site in this part. The upload signs it again for TestFlight.
	# SIGNING_UPDATES=1 adds that flag back, for when the Mac's own papers have run out. Only on Rafe's yes.
	set -- archive; [ -z "${SIGNING_UPDATES:-}" ] || set -- archive -allowProvisioningUpdates
	xcodebuild "$@" -project "$xcproj" -scheme "$scheme" -configuration Release -destination 'generic/platform=iOS' \
		-archivePath "$out/UnderWarden.xcarchive" -derivedDataPath "$out/dd" \
		DEVELOPMENT_TEAM="$TEAM_ID" CODE_SIGN_STYLE=Automatic CODE_SIGN_IDENTITY="Apple Development" \
		PRODUCT_BUNDLE_IDENTIFIER="$APP_ID" INFOPLIST_KEY_CFBundleDisplayName="$APP_NAME" \
		MARKETING_VERSION="$VERSION" CURRENT_PROJECT_VERSION="$num" > "$out/archive.log" 2>&1 \
		|| { grep -E "error:|ARCHIVE FAILED" "$out/archive.log" | sort -u | head -10 >&2; fail "packing failed: $out/archive.log"; }

	check "$out"
	{ echo "version $VERSION ($num)"; echo "commit $(git rev-parse HEAD)"; echo "game $GAME"; } > "$out/CHECKED"
	echo
	echo "PART 1 IS DONE. Version $VERSION ($num) is packed and checked. Nothing has left this Mac."
	echo "STOP HERE. Part 2 needs Rafe's own yes to the upload:"
	echo "  docs/testflight/testflight.sh upload ${out#"$ROOT"/}"
}

# --- part 2 -----------------------------------------------------------------------------------------------------
upload() {
	local out="$1" num
	[ -f "$out/CHECKED" ] || fail "$out hasn't been through part 1"
	num="$(cat "$out/BUILD_NUMBER")"
	[ ! -e "$out/UPLOADED" ] || fail "this one is uploaded already: $(cat "$out/UPLOADED")"
	check "$out"

	# internal testers only: a build marked this way can't go to outside testers or to the App Store by mistake
	cat > "$out/ExportOptions.plist" <<-P
	<?xml version="1.0" encoding="UTF-8"?>
	<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
	<plist version="1.0"><dict>
		<key>method</key><string>app-store-connect</string>
		<key>destination</key><string>upload</string>
		<key>teamID</key><string>$TEAM_ID</string>
		<key>signingStyle</key><string>automatic</string>
		<key>manageAppVersionAndBuildNumber</key><false/>
		<key>testFlightInternalTestingOnly</key><true/>
		<key>uploadSymbols</key><true/>
	</dict></plist>
	P
	plutil -lint -s "$out/ExportOptions.plist" || fail "the options file is broken"

	set -- -exportArchive -archivePath "$out/UnderWarden.xcarchive" -exportOptionsPlist "$out/ExportOptions.plist" \
		-exportPath "$out/upload" -allowProvisioningUpdates
	if [ -n "${ASC_KEY_PATH:-}" ]; then
		set -- "$@" -authenticationKeyPath "$ASC_KEY_PATH" -authenticationKeyID "${ASC_KEY_ID:?}" -authenticationKeyIssuerID "${ASC_ISSUER_ID:?}"
	fi
	echo "== upload $VERSION ($num) to App Store Connect"
	xcodebuild "$@" > "$out/upload.log" 2>&1 \
		|| { grep -iE "error|ITMS|invalid|missing" "$out/upload.log" | sort -u | head -15 >&2; fail "the upload didn't go through: $out/upload.log"; }
	echo "version $VERSION ($num), $(date)" > "$out/UPLOADED"
	echo "PART 2 IS DONE. $VERSION ($num) is with Apple, which goes through it first and mails Rafe if something is wrong."
}

case "${1:-}" in
	build)  build ;;
	check)  [ -d "${2:-}" ] || fail "which folder?"; check "$(cd "$2" && pwd)" ;;
	upload) [ -d "${2:-}" ] || fail "which folder? part 1 prints it"; upload "$(cd "$2" && pwd)" ;;
	*)      sed -n '2,7p' "$0"; exit 2 ;;
esac

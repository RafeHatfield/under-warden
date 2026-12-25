#!/usr/bin/env python3
"""Tie Rafe's one-build pass on `lane-window-held` to the one build that goes to the phone.

The ruling (2026-12-25, "Yes, this build only") is already in docs/GATE-CONDITIONS.json, with its
build and frame UNBOUND. Unbound matches nothing, so the gate stays shut. The art critic takes its
own fresh frame, and that frame is part of the build, so the two values exist only once the critic
has run. This fills them in, once.

It refuses when:
  - the pass is already tied to a build (it covers one; a second needs a new word from Rafe)
  - the critic gate does not open for the tree as it stands
  - the frame on disk is still October's

docs/ is outside the build id, so writing the values does not move the build they name.
Run it after the critic and before build_review_app.sh. It widens nothing: gate_precheck.py still
does the checking, and any later change to the tree makes the pass lapse.
"""
import hashlib
import json
import os
import subprocess
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
COND = os.path.join(REPO, "docs", "GATE-CONDITIONS.json")
FRAME = os.path.join(REPO, "tools", "tier1_floors", "evidence", "combined.png")
SKILL = os.path.join(REPO, ".claude", "skills", "frame-critic")
OCTOBER = "00a5be5788b15bd1131e553598ecf15f01699662754bec52b12bd78413fbf3ca"
UNBOUND = "UNBOUND"


def main():
    sys.path.insert(0, SKILL)
    import build_id as BID

    text = open(COND, encoding="utf-8").read()
    entry = next(f for f in json.loads(text)["ruled_fixes"] if f["id"] == "lane-window-held")
    ex = entry.get("exception") or {}
    bid = BID.build_id()[0]
    sha = hashlib.sha256(open(FRAME, "rb").read()).hexdigest()

    if (ex.get("build_id"), ex.get("frame_sha256")) == (bid, sha):
        print("already tied to this build %s. Nothing to do." % bid[:16])
        return 0
    if ex.get("build_id") != UNBOUND or ex.get("frame_sha256") != UNBOUND:
        print("REFUSING: the pass is tied to build %s and this is %s. It covers one build. Ask Rafe."
              % (str(ex.get("build_id"))[:16], bid[:16]))
        return 1
    if sha == OCTOBER:
        print("REFUSING: combined.png is still October's frame. Run the art critic first.")
        return 1
    # 0: the critic passed this exact tree. 10: skipped, which is Rafe's call and stamps the build.
    if subprocess.run([sys.executable, os.path.join(SKILL, "critic_gate.py")]).returncode not in (0, 10):
        print("REFUSING: the critic gate is shut for this tree. The pass does not cover the critic.")
        return 1

    for key, value in (("build_id", bid), ("frame_sha256", sha)):
        old = '"%s": "%s"' % (key, UNBOUND)
        if text.count(old) != 1:
            print("REFUSING: expected one unbound %s, found %d." % (key, text.count(old)))
            return 1
        text = text.replace(old, '"%s": "%s"' % (key, value))
    with open(COND, "w", encoding="utf-8") as f:
        f.write(text)
    print("tied to build %s, frame %s" % (bid, sha))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

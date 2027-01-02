# Six looks for the Lady: steps for a session on Rafe's Mac

Branch `art/lady-styles`, folder `tools/drawing_method/lady_styles/`. An exploration for the opening's six boards. It changes nothing in the game.

**1,008 credits at most, once.** `--go` waits for Rafe's own yes to 1,008: pressing Start on the card that shows that number, or saying so to the session. No earlier yes counts. His "Spend the 48" is used up, and the 496 version of this run was never approved or sent.

Use a worktree of its own, as the repo asks. Leave every other branch alone. From the repo's root, with `L=tools/drawing_method/lady_styles`:

1. `git fetch origin art/lady-styles` and check it out in a worktree.
2. `python3 $L/generate_styles.py` must end with "72 pictures, 1008 credits at most. Nothing sent." `python3 $L/generate_styles.py --selftest` must end with PASSED. If either doesn't, stop and say so.
3. `python3 $L/generate_styles.py --go --credits 1008`, **once**. It can take an hour or more, so run it in the background and don't interrupt it. Whatever happens, never run it a second time. Never print the key.
4. Only if it says a job is "still running": `python3 $L/generate_styles.py --collect`. It fetches what is already paid for and spends nothing.
5. `python3 $L/generate_styles.py --sheets`.
6. Commit `$L/raw/` and `$L/sheet-*.png`, push to `art/lady-styles`. Report how many were made, credits before and after, what stopped early if anything did, and the commit. Pick nothing. No pull request, no merge.

## What is sent
Words only, in `PROMPTS.md`. No start picture: an earlier run began from our drawing and gave the same calm woman twelve times. No names of other people's characters or artists; the script refuses them.

Every look tries the same two boards, so that like is compared with like: board 1, her shadow, and board 4, her face, in two framings. Each is tried twice on each generator, so twelve pictures a look: four shadows and eight faces.

| | Size | Each | Pictures | Credits |
|---|---|---|---|---|
| plain, `create-image-pixen` | 384 x 680 | 3 | 36 | 108 |
| pro, `generate-image-v2` | 384 x 688 | 25 | 36 | 900 |

An iPhone SE shows 375 x 667 of these at the game's dot, so one picture fills it with no joining.

**Prices** are from PixelLab's own pages, read 2027-01-02, not tested by us. Plain: 3 above 448 x 448. Pro: 25 for a 512 x 512 square; no price is given for a tall picture. So:
- a pro picture over 25 and up to 40 means fewer pictures, inside the same 1,008
- over 40 stops the run
- a plain picture over 3 stops the plain ones
- a refusal, or a job that fails, stops that generator and the other one still runs

Checked before anything is sent: both sides divide by 4, plain at most 768 a side and 512 x 512 in area, pro at most 384 x 688 upright, and no wording over 90 words (plain) or 150 (pro), because PixelLab doesn't say how much of a long one it follows.

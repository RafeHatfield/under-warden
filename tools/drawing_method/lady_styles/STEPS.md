# Six looks for the Lady: steps for a session on Rafe's Mac

Branch `art/lady-styles`, folder `tools/drawing_method/lady_styles/`. An exploration for the opening picture. It changes nothing in the game.

**496 credits at most, once.** `--go` waits for Rafe's own yes to 496: pressing Start on the card that shows that number, or saying so to the session. His earlier "Spend the 48" is used up.

Use a worktree of its own, as the repo asks. Leave every other branch alone. From the repo's root, with `L=tools/drawing_method/lady_styles`:

1. `git fetch origin art/lady-styles` and check it out in a worktree.
2. `python3 $L/generate_styles.py` must end with "48 pictures, 496 credits at most. Nothing sent." `python3 $L/generate_styles.py --selftest` must end with PASSED. If either doesn't, stop and say so.
3. `python3 $L/generate_styles.py --go --credits 496`, **once**. It can take half an hour or more, so give it time and don't interrupt it. Whatever happens, never run it a second time. Never print the key.
4. Only if it says a job is "still running": `python3 $L/generate_styles.py --collect`. It fetches what is already paid for and spends nothing.
5. `python3 $L/generate_styles.py --sheets`.
6. Commit `$L/raw/` and `$L/sheet-*.png`, push to `art/lady-styles`. Report how many were made, credits before and after, what stopped early if anything did, and the commit. Pick nothing. No pull request, no merge.

## What is sent
Words only, in `PROMPTS.md`. No start picture: the last run began from our drawing and gave the same calm woman twelve times. No names of other people's characters or artists; the script refuses them.

Eight pictures, because the night comic is three panels. Each has two scenes, and each scene is tried three times:

| | Size | Each | Pictures | Credits |
|---|---|---|---|---|
| plain, `create-image-pixen` | 384 x 680 | 3 | 32 | 96 |
| pro, `generate-image-v2` | 384 x 688 | 25 | 16 | 400 |

An iPhone SE shows 375 x 667 of these at the game's dot, so one picture fills it with no joining.

**Prices** are from PixelLab's own pages, read 2027-01-02, not tested by us. Plain: 3 above 448 x 448. Pro: 25 for a 512 x 512 square; no price is given for a tall picture of the same area. So:
- a pro picture over 25 and up to 40 means fewer pictures, inside the same 496
- over 40 stops the run
- a plain picture over 3 stops the plain ones
- a refusal, or a job that fails, stops that generator and the other one still runs

Sizes checked before anything is sent: both sides divide by 4, plain at most 768 a side and 512 x 512 in area, pro at most 384 x 688 upright.

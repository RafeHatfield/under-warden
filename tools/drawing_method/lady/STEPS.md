# The Lady through the art generator: steps for a session on Rafe's Mac

Branch `art/lady-opening`, folder `tools/drawing_method/lady/`. Rafe said yes to these 48 credits, once, on 2027-01-01 ("Spend the 48"). A second round needs a new yes.

Use a worktree of its own, as the repo asks. Don't touch `ui/together-build` or the branch that builds the opening. Change nothing in the game.

From the repo's root, with `L=tools/drawing_method/lady`:

1. `git fetch origin art/lady-opening` and check it out in a worktree.
2. `python3 $L/generate_lady.py` must end with "30 pictures, 48 credits. Nothing sent." `python3 $L/generate_lady.py --selftest` must end with PASSED. If either doesn't, stop and say so.
3. `python3 $L/generate_lady.py --go --credits 48`, **once**. It stops by itself at any refusal, break or other price. Whatever happens, never run it a second time. Never print the key.
4. `python3 $L/generate_lady.py --sheets`. Also if step 3 stopped early.
5. Commit `$L/raw/` and `$L/sheet-*.png` and push to `art/lady-opening`. Report: how many were made, credits before and after, and the commit. Pick nothing: Rafe is shown every try first. No pull request, no merge.

Later, not in this run: `--finish 225_1337 225_1338` (one of hers, one of the vineyard's) makes `opening.png` and `home-evening.png`.

## What is sent
**Settings** are the characters' own (docs/DRAWING-METHOD.md 12, `generate_figures.py`): create-image-pixflux, our drawing as the start, strength 225 (holds the shape) and 190 (more texture), guidance 8, lineless, our words for what it is. Her also at 260. Seeds from 1337.

**Style.** The call takes no style picture. The look comes from the drawing that goes in, so the template is drawn at the game's dot (2 screen px) and lit as the rooms are. Judge results beside `docs/drawing-method/figures-in-rooms.png`.

**Size.** The generator takes 400 dots a side at most; the picture is 375 x 813 (an iPhone SE shows the lowest 667 rows). So the vineyard goes in as three overlapping pieces, she goes in alone, and `--finish` joins them. Not sent: her hand-set face (laid back on), her shadow, the light round her, her fading hem.

**Cost.** Her: 12 pictures at 1. Vineyard: 2 strengths x 3 seeds x 3 pieces = 18 pictures at 2. Total 48. PixelLab's API page, read 2027-01-01, says 1 credit under 256 x 256 and 2 from there up. We haven't tested the 2.

## If it goes wrong
- The pieces don't join, or the vines come back as mush: keep the drawn vineyard, use only her.
- She comes back worse: keep the drawing. The drawing wins a tie.

**Rules:** never Sasha, in any form. The Lady is original: no picture or name of another game's character goes in.

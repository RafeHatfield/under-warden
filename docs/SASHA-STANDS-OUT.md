# Making Sasha stand out, and keeping him ready to move

**Status: shown to Rafe, nothing picked.** On 2026-12-29, after playing the light-and-cast build on his phone: *"I'm concerned Sasha doesn't stand out enough. I'm not sure what the
solution here is. We also had a lot of discussions around animation earlier, I want to make sure we're not losing any of that with our design choices"*. The game still shows the Sasha it had.

## Why he blends in

Measured on his screenshot and in four rooms of the running game.

- His skin is the lit floor's own orange. In grey, his face disappears.
- His dark hair and brown legs read as more cracks and joints, which are the same brown and as wide.
- The coat is a little darker than the floor, and its range overlaps the floor's.
- Only the shirt and the wand are lighter than any slab near him: 6% of him.

## Four ways, drawn from `tools/drawing_method/hero.py`

![In his own screenshot](drawing-method/sasha-stands-out/five-ways-in-your-room.png)

![In three rooms of the game](drawing-method/sasha-stands-out/five-ways-in-other-rooms.png)

All four share one change: browner skin, slate legs, a cooler black for the hair and more linen. That alone moves him off the floor's orange. "Edge" is how far his outline is from the floor beside it,
as an eye sees it (OKLab, x 100). "Light" is how much of him is lighter than the lightest slabs.

| | Edge, open room | beside monsters | furnished | passage | Light | Rule |
|---|---|---|---|---|---|---|
| Today | 27 | 20 | 23 | 38 | 6% | |
| 1. Clearer colors, a cleaner red | 32 | 25 | 27 | 43 | 12% | Keeps them all. The coat is less faded |
| **2. Pale scarf**, coat still faded | 31 | 28 | 29 | 40 | 22% | Keeps them all. A new garment, plain and useful |
| 3. A fifth bigger | 31 | 26 | 25 | 42 | 12% | Breaks "small" on his identity card: he would be taller than an orc soldier |
| 4. Pale outline | 31 | 37 | 36 | 24 | 27% | Breaks bible 12.1 (*a pale ring is a ring*) and the card's "no rim light" |

**The pick to suggest is 2.** Nothing on the floor is a pale shape on two shoulders, so it holds without color. It is on his highest part, where nothing in front of him covers it. It also moves. It is weakest in a bright
narrow passage, where the floor itself goes pale, and still better than today there. The outline wins the numbers in two rooms, loses the passage, and makes him look cut out.
Tried and dropped: a pale wide hat. It reads from afar, and as a cowboy.

## Moving

![Today, and with the scarf](drawing-method/sasha-stands-out/idle-and-walk.gif)

![The four frames and their named points](drawing-method/sasha-stands-out/frames-and-points.png)

Idle 2 and walk 2, from the bible's set of six to eight (9.1). Recorded in the running game at its own walking speed, with the pictures swapped by a test hook that is not on this branch.
One pose moves one set of joints, so hands, wand, back and head are known in every frame. The wand and the back stay within 1 px. The hands swing 2 to 3 px, and gear laid on the points follows them.

## Does anything block the animation plan?

Nothing blocks it for good. One choice has to be undone, and three things aren't built.

1. **The finished Sasha is one flat picture (undo this).** The art generator made it from the drawing. It has no parts and no points, and each new frame sent through it would come back a little different, so the
   gear would swim. For anyone who moves, use the drawing from parts. That is only Sasha: the monsters stay still by rule 9.1, so their finished pictures are fine.
2. **The game shows one picture per figure.** `EntitySpriteManager` loads picture 1 and nothing swaps it. Files are already named by number (`GetFramePath(name, frame)`), so this is an addition. The soft shade needs
   to swap along.
3. **The named points stay in the drawing tools.** The game has to be given them, a small file beside the pictures, before gear can be laid on.
4. **Hollowmark and the sheathed blade are drawn into the body.** They are parts of their own in `hero.py`, so they can become layers without a redraw.

Two things to know. A step takes 0.15 s, 0.08 s on a longer walk and 0.04 s on Explore. At that last speed two walk pictures would flicker, so each should stay up for at least 0.08 s. And he has one facing: he looks at us
whichever way he walks. Turning him round by mirroring would put the wand on the other hip, so two or four facings means drawing them. That question on his card is still Rafe's.

# Making Sasha stand out, and keeping him ready to move

**Settled by Rafe on 2026-12-29: clearer colors, breathing and walking, and a black cape with a grey lining.**

- 2026-12-29, after playing the light-and-cast build on his phone: *"I'm concerned Sasha doesn't stand out enough. I'm not sure what the solution here is. We also had a lot of discussions around animation
  earlier, I want to make sure we're not losing any of that with our design choices"*
- The same day, shown the four ways below: *"Animation is good, clearer colours is definitely needed. I don't love the scarf but I like the idea, what about a cape instead? He is based on Vlad Taltos who is well
  known for capes."*
- Then, of the four capes below: *"Black, grey lining"*

`HERO` in `tools/drawing_method/into_game.py` is the one line to change for another.

## The capes

![In his own screenshot](drawing-method/sasha-capes/capes-in-your-room.png)

![Up close, as the game lights them](drawing-method/sasha-capes/capes-up-close.png)

![In three rooms of the game](drawing-method/sasha-capes/capes-in-other-rooms.png)

![Walking, recorded from the game's own player](drawing-method/sasha-capes/capes-walking.gif)

All have the clearer colors: cleaner red coat, browner skin, slate legs, more linen. "Edge" and "Light" are measured as further down.

| | Edge, open room | beside monsters | furnished | passage | Light |
|---|---|---|---|---|---|
| Today | 27 | 20 | 23 | 38 | 6% |
| Clearer colors, no cape | 32 | 25 | 27 | 43 | 12% |
| **1. Black, lined with grey** | 32 | 26 | 27 | 39 | 16% |
| 2. Long grey | 25 | 21 | 22 | 30 | 21% |
| 3. Short grey, over one shoulder | 30 | 26 | 27 | 39 | 19% |
| 4. Long, undyed wool | 23 | 21 | 21 | 27 | 25% |

**Why 1.** A light cape is quick to see in color, but its shaded side is as bright as the floor, so his outline gets weaker than today's. A black one keeps the outline. All in black he is one dark shape without
color, so its front edges are turned back: the grey lining draws a light line between the coat and the cape. The coat stays the only red thing in the room. Black and grey also fit the man he is based on, and nothing here follows a cover
or any other picture of him.
What any long cape costs: he takes about a third more of his square than he did, though he is no taller.

His card says *"No cape flourish"*. The cape hangs, sways by two or three pixels as he walks, and has road dirt on its hem. The card now says what he wears and that it hangs.

**A cloak he finds later** goes where this one is. The cape is drawn as two layers, what hangs behind him and what lies on his shoulders, and bible 10.3 has one cloak layer. So his own cape is what that layer holds at the start, and a
found cloak takes its place in its own colors. Nobody wears two. The game has no cloaks to find yet.

## How he moves in the game

`HeroGait.cs` picks the picture, `HeroFigure.cs` shows it and swaps the shade under him. The tileset says how many he has (`player_idle_frames`, `player_walk_frames`, `player_attack_frames`, `player_hit_frames`); with none, he stays still as before.

- Standing: one breath in 1.5 s over pictures 1 and 2. Walking: pictures 3 and 4, a foot a square, each walk starting on the other foot.
- No walking picture shows for less than 0.08 s, so Explore doesn't flicker.
- The attack: two pictures, one cut. 5 shows on the way out of the lunge, 6 on the way back and for 0.12 s more. **The blow lands on the change to the second picture** (bible 9.4), which is when the monster flashes and the sound belongs.
  He is drawn from one side only. At someone on our right the two are played backwards, so that the blade is on them as he lunges. That ends with his arm out behind him, so the end is cut to 0.04 s.
- The hit: picture 7, for as long as he flashes red and 0.14 s more.
- `HeroFigure.cs` reads both off his sprite (how far the lunge has carried it, and its red), so they keep time at any animation speed. In a lunge he is drawn in front of his neighbours, or the blade would be hidden.
- The blade in his hand is a stand-in. The game draws no worn or carried gear on him yet, so he cuts with the same blade whatever he holds. His hand is a named point (`main_hand`), and that is where the real weapon goes.
- A hat would be added to all seven in one place, `HERO` in `into_game.py`, and written out again.

# The first round: four ways

## Why he blends in

Measured on his screenshot and in four rooms of the running game.

- His skin is the lit floor's own orange. In grey, his face disappears.
- His dark hair and brown legs read as more cracks and joints, which are the same brown and as wide.
- The coat is a little darker than the floor, and its range overlaps the floor's.
- Only the shirt and the wand are lighter than any slab near him: 6% of him.

## Four ways, drawn from `tools/drawing_method/hero.py`

The pictures of this round are on the branch `art/sasha-stands-out`, in `docs/drawing-method/sasha-stands-out/`.

All four share one change: browner skin, slate legs, a cooler black for the hair and more linen. That alone moves him off the floor's orange. "Edge" is how far his outline is from the floor beside it,
as an eye sees it (OKLab, x 100). "Light" is how much of him is lighter than the lightest slabs.

| | Edge, open room | beside monsters | furnished | passage | Light | Rule |
|---|---|---|---|---|---|---|
| Today | 27 | 20 | 23 | 38 | 6% | |
| 1. Clearer colors, a cleaner red | 32 | 25 | 27 | 43 | 12% | Keeps them all. The coat is less faded |
| **2. Pale scarf**, coat still faded | 31 | 28 | 29 | 40 | 22% | Keeps them all. A new garment, plain and useful |
| 3. A fifth bigger | 31 | 26 | 25 | 42 | 12% | Breaks "small" on his identity card: he would be taller than an orc soldier |
| 4. Pale outline | 31 | 37 | 36 | 24 | 27% | Breaks bible 12.1 (*a pale ring is a ring*) and the card's "no rim light" |

**The pick suggested was 2.** Nothing on the floor is a pale shape on two shoulders, so it holds without color. It is on his highest part, where nothing in front of him covers it. It also moves. It is weakest in a bright
narrow passage, where the floor itself goes pale, and still better than today there. The outline wins the numbers in two rooms, loses the passage, and makes him look cut out.
Tried and dropped: a pale wide hat. It reads from afar, and as a cowboy.

## Moving

Idle 2 and walk 2, from the bible's set of six to eight (9.1). Recorded in the running game at its own walking speed.
One pose moves one set of joints, so hands, wand, back and head are known in every frame. The wand and the back stay within 1 px. The hands swing 2 to 3 px, and gear laid on the points follows them.

## Does anything block the animation plan?

Nothing blocks it for good. One choice has to be undone, and three things aren't built.

1. **The finished Sasha is one flat picture (undo this).** The art generator made it from the drawing. It has no parts and no points, and each new frame sent through it would come back a little different, so the
   gear would swim. For anyone who moves, use the drawing from parts. That is only Sasha: the monsters stay still by rule 9.1, so their finished pictures are fine.
2. **The game showed one picture per figure (built since, see above).** `EntitySpriteManager` loaded picture 1 and nothing swapped it. Files are already named by number (`GetFramePath(name, frame)`), so this is an addition. The soft shade needs
   to swap along.
3. **The named points stay in the drawing tools.** The game has to be given them, a small file beside the pictures, before gear can be laid on.
4. **Hollowmark and the sheathed blade are drawn into the body.** They are parts of their own in `hero.py`, so they can become layers without a redraw.

Two things to know. A step takes 0.15 s, 0.08 s on a longer walk and 0.04 s on Explore. At that last speed two walk pictures would flicker, so each should stay up for at least 0.08 s. And he has one facing: he looks at us
whichever way he walks. Turning him round by mirroring would put the wand on the other hip, so two or four facings means drawing them. That question on his card is still Rafe's.

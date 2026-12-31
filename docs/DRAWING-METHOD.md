# The drawing method

**Settled by Rafe, 2026-12-25.** This is how everything in Under Warden is drawn so that it fits together: the
floor, the walls, and every object that stands in a room. The law is [ART-BIBLE §3.2](ART-BIBLE-v0.md). This page is
the working manual behind it: exact sizes, the special cases, one asset from start to finish, and every version that
was tried and turned down, so that nobody has to work it out again.

![Three rooms drawn by this method](drawing-method/three-rooms.png)

**On one page:**

| What | How it is drawn |
|---|---|
| **Floor** | Straight down, flat. **It never changes.** |
| **Walls** | Straight on: roof and front as they are, plus a narrow right side, 6 px wide. Every open end is cut on one slope. |
| **A lone wall square** | A round column. |
| **Objects** | Slim oblique: the front square on, the top and right side slanting back at 45 degrees, half as long as the true depth. |
| **Round things** | An oval top on an upright body. No side. |
| **People and monsters** | Facing us, at the furniture's slant. Round parts never lean. Section 12. |

Sizes are in **art pixels**. A square of the map is 32 by 32 art pixels and shows at twice that on the phone. Rows count
down from the top of a square and columns count from its left, both from 0. North is up. "Back" is the north end of a
thing and "front" is the end nearest to us.

**Contents:** 1 Why it works · 2 The floor · 3 Walls · 4 Columns · 5 Objects · 6 Special cases · 7 Light and shadow ·
8 One asset, start to finish · 9 Everything we tried and turned down · 10 The tools · 11 Still open ·
12 People, monsters and small items

---

## 1. Why it works

We want mostly fronts and tops, with enough side to give depth. Three facts drive all of it.

- **The floor is seen straight down, so nothing may lean the floor.** Walls are long and share edges with the floor
  grid, so they have to stay straight on too.
- **A wall can show depth without leaning.** A strip of constant width down its right edge reads as its side, because it
  is made of the wall's own stones and catches the lamp differently.
- **An object is small and has air around it, so it can lean.** Its slanted top and side are what make a table a table.
  Kept slim, the slant doesn't fight the straight walls behind it.

What ties walls and objects together is that **both show their right side, never the left**, both get taller up the
screen, and one lamp lights both.

## 2. The floor

The floor is finished. Rafe: *"The floor tiling in particular I'm very happy with & don't want to lose, I think it is
unique & wonderful something that will make us stand out."*

- Never change its drawings, its tile choice, its layout, its cracks or its polish.
- Never slant it, and never draw perspective into it.
- Only two things on it may move, and only because a wall's outline moved: the **soft shade** along the foot of a wall,
  and **light and cast shadow**. Neither touches a stone.
- Where a cut wall end or a column uncovers floor that used to be hidden under a wall square, the same floor pattern
  runs on into it. The painter already does this (`Tier1AshlarFloor.Behind`). Don't fill it with a flat color.

Two checks guard it, and both must pass before any art change lands. See [section 10](#10-the-tools).

## 3. Walls

![Wall geometry, pixel by pixel](drawing-method/geometry-walls.png)

![The same cases in the game](drawing-method/walls-in-game.png)

### 3.1 The parts of a wall square

| Part | Where | Notes |
|---|---|---|
| Roof | rows 0 to 15, or 0 to 31 when there is no floor in front | The existing roof art, untouched |
| Front | rows 16 to 31, only when floor lies in front (south) | The existing front art, untouched. A closed corner borrows a sliver of its neighbor's (3.5) |
| Side | columns 26 to 31, only when floor lies to the right (east) | The strip. New |

Nothing sticks out of the square. A wall with floor on its left, or behind it, shows nothing there: we look from the
front and slightly from the right.

### 3.2 The side

- **Width: always 6.** On every wall, at every length. (5 and 8 were drawn too. At 8, an object with the same strip no longer
  fitted in one square.)
- **Made from the wall's own front**, turned a quarter, so its stones run along the wall. The strip's six columns, from
  the roof outward, are the front art's rows 16, 18, 19, 20, 21, 22, and row *v* of the strip is column *v* of the
  front. Columns 4 and 5 are read half a square further along, so the two courses of stone break joint.
- **Brightness, against the front art:** column 0 is the lit lip, ×2.1. The others go from ×1.32 beside the lip to about
  ×1.23 at the outer edge, with the seam between the two courses (column 3) at ×0.95.
  (Row 17 of the front art is skipped: it is the thin dark line under the front's own lip.)
- **The roof's last column (25) is lit too**, ×1.35. It is the brighter of the two, and together they are the line that
  turns the corner.
- Which piece of front art a strip uses is keyed to the wall's place on the map, so a long wall doesn't break where
  two squares meet.

### 3.3 The one slope

**Every open end is cut on the same line: from the roof's corner down to the floor.** The wall is 16 tall and the strip 6
wide, so the true line falls 16 rows in 6 columns. Rafe: *"What about matching the angle of cut to the floor front & back?"*

It is drawn as **3 rows down for every column**, all equal steps, which is a hair steeper (18 in 6). The exact line gives
steps of 3, 3, 2, 3, 3, 2, and at this size that reads as a chipped edge. Equal steps read as a line.

**Back end open** (floor behind the wall, to the north). The side begins lower in each column, and floor shows past it:

| Strip column | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| Side begins at row | 0 | 3 | 6 | 9 | 12 | 15 |

**Front end open** (floor in front of the wall, to the south). The side ends lower in each column, and the front's stones
run on beneath the line until it reaches the floor at the square's right edge:

| Strip column | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| Last row of side | 16 | 19 | 22 | 25 | 28 | 31 |

(Column 0 runs one row past the roof, because row 16 is the front art's own lit lip.)

**The edge.** In columns 1 to 5, the three rows of side that touch a cut are dark (×0.62). That gives one line, 1 px wide,
stepping evenly. Column 0 has no dark edge, because the lit lip runs through.

**The end stone.** Counted straight down from the square's top edge at a cut back, rows 0 to 16, or straight up from its
bottom edge at a cut front, rows 31 to 15, the side is a **single plain tone** with no seams and no light or dark stones:
the middle tone of the strip's own stones. Then comes one darker row (×0.7), row 17 or row 14, and then the normal stones.
Column 0 keeps its lip throughout, and where the seam row meets the dark edge, the dark edge wins. This is what makes the edge clean: a seam or a bright stone
crossing a steep cut breaks it into slivers.

### 3.4 Which case is it?

Ask these in order, for one wall square.

1. **Floor on all four sides?** Not a wall. Draw a column (section 4).
2. **No floor to its right?** No strip of its own. Leave the square as it is, unless it sits right above a closed corner
   (step 4).
3. **Floor to its right.** Draw the strip, then look at its two ends:
   - **Floor behind it:** cut the back.
   - **Floor in front of it:** cut the front.
   - **Both:** the wall is one square thick. Both cuts land in one square, and what is left is a clean leaning band, 17
     rows tall in every column. All of it is end stone.
   - **Neither:** a middle piece. No cut.
4. **Wall behind it, and wall to the right of that one?** The strip runs into another wall's front. That is a **closed
   corner**: the top left of a room, or the closed end of a hallway. See 3.5.
5. **Wall behind it, and floor to the right of that one?** The strip simply carries on into the next square.
6. **Wall in front of it, and wall to the right of that one?** This is the bottom left corner of a room, or an L with its
   foot to the right. The strip runs straight down to the bottom of its square and stops there, on the edge of the other
   wall's roof. **No cut**: the end isn't open, and the wall in front hides its foot.

A **stub** (two or three squares going up the screen) needs nothing special: the square farthest up gets the back cut, and
the one nearest us gets the front cut.

### 3.5 Closed corners

Rafe: *"The closed hallway end, room top left look great."* These are settled, so leave them alone.

The roof must turn at the strip's **inner** edge. So in the square **above** the strip, the side carries on up, from the
floor to that wall's lip (row 16), and meets its front along the same slope:

| Strip column | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| Side begins at row | 17 | 20 | 23 | 25 | 28 | 31 |

This square has no floor to its right, so it is the one exception to step 2 above. Left and below that line is side. Right
and above it is the other wall's front, run on to the corner. The two rows of side that touch the line are dark, as at a
cut, except in column 0 (column 5 only has one row). There is no plain end stone here, and the roof's column 25 is lit from
row 16 down. (This one keeps its uneven steps. Between two walls
the edge is soft, and Rafe approved it as drawn.)

### 3.6 Adding a wall case we haven't met

Doors, arches, broken walls and low walls will come. None has been drawn yet. This is how the settled cases carry over:

- The side stays 6 wide, on the right, inside the wall's own square.
- An open end is always cut from the roof's corner to the floor: **as many rows down as the wall's front is tall, across
  6 columns.** Keep the steps as even as you can. The dark edge is as many rows as the step, and the end stone is one row
  taller than the wall's front.
- *Untested, a place to start:* a **low wall** whose front is 8 tall keeps its foot on row 31 and its 16 rows of roof. So
  its front is rows 24 to 31, its roof rows 8 to 23, and floor shows in rows 0 to 7. Its cuts fall about 8 rows, in steps
  of 1, 1, 2, 1, 1, 2.
- An opening in a wall that runs left to right is two wall ends facing each other. The left one shows its side. The right
  one shows none. In a wall that runs up the screen, the far piece gets a cut front and the near piece a cut back.
- One dark edge, an end stone beside it, and nothing crossing the cut.

## 4. Columns

A wall square with floor on **all four sides** is drawn as a round column. Rafe: *"The round columns are excellent."* Keep
the height as it is. The dungeon generator makes one on about one floor in 15 (55 on 800 floors).

- 22 wide at the foot and 28 tall. It fills columns 5 to 26 and rows 1 to 28 of its square. Three drums on one axis: a
  base 22 wide and 3 tall, a shaft 16 wide and 14 tall, a cap 20 wide and 3 tall. Each has a curved foot and an oval top
  two fifths as tall as it is wide, and those ovals make up the rest of the height.
- Cut from the walls' own stone: front art wrapped round the drums, roof art on the lid, lit a little from the left.
- **Drawing only.** The map still says wall there, so it blocks movement and sight as before.
- Real floor shows all round it. It throws a shadow from a round foot, 20 by 8, not from the whole square.

Two squares side by side are not a column. They are a short wall, drawn by section 3.

## 5. Objects

![Object geometry](drawing-method/geometry-objects.png)

**Slim oblique.** The front is drawn square on, as if there were no depth at all. A point *d* deep is then drawn
**0.354 × d to the right and 0.354 × d up**, rounded to whole pixels. Round twice, separately: how far a part is shifted
because it stands back, and how long its own slant is. The slanted line comes out half as long as the
true depth, at 45 degrees.

**The steps, for asset number 100:**

1. **Draw the front.** Flat, square on, no slant. This is where people recognize the thing, so spend the effort here.
2. **Cut it into parts** if air shows through it: four legs and a slab, not one table-shaped block.
3. **Give each part four numbers,** besides its width and height: its left edge, how high its foot is above the floor, how
   far back it stands, and how deep it is.
4. **Lay the parts down back to front.** A nearer part covers whatever is behind it, sides included. For each part, the
   code or the artist adds:
   - the **top**, slanting up and right from the front's upper edge, 30% lighter than the front
   - the **right side**, slanting up and right from its right edge, a third darker (×0.66).
5. **Edges, 1 px:** the front's top edge is a little lighter (×1.12) and its right edge a little darker (×0.8). The
   outline at the left and the foot is ×0.62, and the far edge of the top and side ×0.66. All of these recolor pixels the
   shape already has, so nothing grows. **No black outline anywhere.**
6. **Fit it in whole squares** (32, 64), counting the slant, and center it from side to side. A thing 27 wide and 14 deep
   is already 32. It may be taller than a wall's front.
7. **Stand it on row 29** of its bottom square. That is its last filled row, and 2 rows stay clear beneath it.
8. **Add the shade at its foot** (section 7).
9. **Set it off from the stone:** muted colors, clearly lighter, darker or cooler than what is behind it. The stand-ins use
   oak (118, 90, 56), dark wood (88, 66, 42), stone (122, 116, 98), dark stone (96, 92, 78), iron (70, 68, 66) and brass
   (150, 116, 54). The woods are a starting point only: wood color is still open.
10. **Put it in the test room and ask someone what it is.** If they can't name it, fix the front first.

**How deep is it?** Use a believable depth at the same scale as the front: a chair 14, a chest 14, an altar 22, a table 22.

**Against a wall, at most 8 deep** (a quarter of a square, so 3 px of slant). Any deeper and the slant fights the
straight wall right behind it.

## 6. Special cases

![The fifteen stand-ins](drawing-method/special-cases.png)

| Case | What to do |
|---|---|
| **Round** (barrel, pot, stump) | An upright body and an oval lid. No side, no slant. The lid is two fifths to half as tall as it is wide. (Its depth is its width, so there is no other number to pick.) Curve the foot to match, and darken the body toward both edges. |
| **Thin** (candle stand, spear) | Poles 2 wide and 2 or 3 deep. Give it a solid base with real depth, because the base is what makes it stand. |
| **Leaning** (stakes, props) | Draw the lean in the front, left or right. Each beam is its own part with its own depth. Never lean something toward us. *Barricades are not solved: see section 11.* |
| **Standing against a wall** (shelf, rack) | At most 8 deep. It must reach down onto the floor in front of the wall, or it looks hung up. You don't have to do anything for that: draw it on row 29 like the rest, and the game slides it down. |
| **Hung on a wall** (banner) | Front only, with a rod 2 deep. No shade at its foot. It is no taller than the wall's front, 16. It is lit like the wall. |
| **Ragged** (rubble) | Many small lumps, each a part 4 deep, laid back to front. |
| **Tall** (standing stone) | One front over two squares. Its slant is still set by depth, not by height. |
| **Wide** (altar, table) | One drawing across two squares, then sliced. Never two drawings side by side. |
| **Things on things** (cup on a table) | The same rules, starting at the table top's height and partway back. |
| **Flat on the floor** (rug, puddle, crack) | Straight down, like the floor. |
| **Mixed** (anvil on a stump, a frame over a well) | Each part by its own rule: the anvil slants, the stump is round. A round thing doesn't lean, so center what stands on it over the middle of its oval lid, not where the slant would put it. |

## 7. Light and shadow

- **Never paint light or a cast shadow into the art.** The lamp moves. Top, front and side differ in tone only so that
  the shapes read in the dark.
- **The right side is its own drawing**, so that the lamp can light it separately. It gets its full light and a bit more
  (×1.15) when the lamp stands to its right, and about half (×0.55) when the lamp is on its left. Walls and objects share
  this (`wall_side.gdshader`).
- **Shade at the foot.** Every object gets a soft dark patch where it meets the floor. It is a separate image too: black,
  a band 6 rows tall centered on the lowest pixel of each column that comes near the ground, blurred by 1.8 px, 80% at its
  strongest. `contact()` draws it. This is what stops things looking like stickers.
- **Shade along walls.** The floor painter already lays it. At a cut back corner it follows the cut, within 6 px across
  and 18 px down. Floor seen past the cut is darker right at the wall (×0.38) and opens up to its own tone 6 px away.
- **Cast shadows** come from the engine, from the shape of the foot: the whole square for a wall, a rounded foot for a
  column or a round thing, a slanted box for anything else. Never from the drawing's outline.
- **Walls and objects never receive shadow on themselves.** Only the floor and the far rock do.

**Files.** An object is sliced into 32 by 32 squares, numbered left to right and then top to bottom, one id each. Every
square has `<id>.png` (front and top) and, if any side shows in it, `<id>_side.png`. The whole object has **one** shade,
`<id>_contact.png`, on its bottom left square: 48 tall and 16 wider than the object, so it reaches 8 px past it on
every side. The game picks up the last two by name.

## 8. One asset, start to finish

**A table**, 42 wide, 14 tall and 22 deep. It is `table()` in `tools/drawing_method/objects.py`.

![The table in six steps](drawing-method/worked-example.png)

```python
o = Obj(64, 32)                                                       # two squares wide
o.part(R(3, 11, WOOD2, "woodv"), 10, d=18, D=3)                       # back legs: 18 back, so 6 right and 6 up
o.part(R(3, 11, WOOD2, "woodv"), 45, d=18, D=3)
o.part(R(3, 11, WOOD,  "woodv"),  9, d=1,  D=3)                       # front legs: a lighter wood, nearer the lamp
o.part(R(3, 11, WOOD,  "woodv"), 46, d=1,  D=3)
o.part(R(42, 3, WOOD,  "woodh"),  8, z=11, d=0, D=22)                 # the slab: foot at 11, 22 deep, so 8 right and 8 up
o.part(R(6, 2, PAPER), 15, z=14, d=8, D=6, seam=False)                # paper, on top (14) and 8 back
o.round(6, 4, 28, BRASS, z=14, d=8, kind="iron", lid=(84, 56, 30))    # a round cup
o.part(R(2, 5, WAX), 40, z=14, d=8, D=2)                              # a candle
front, side = o.images()
```

`R(width, height, color, grain)` is a flat piece of front. In `part`, the number after the piece is its left edge, `z` is
the height of its foot, `d` how far back it stands and `D` how deep it is. `images()` centers the finished thing on its
squares, so the left edges only matter to each other.

1. **The front:** a slab 42 by 3 on two legs 3 by 11. Already a table.
2. **Back legs first**, in the darker wood, because they are farthest away.
3. **Front legs** on top.
4. **The slab.** Its top appears: 8 rows, because 22 × 0.354 = 7.8. It covers most of the back legs, and floor shows between
   the rest. That gap is what a solid block can never give.
5. **Things on it**, starting at 14 up and 8 back.
6. **The shade** at the four feet.

Check: 42 wide plus 8 of slant is 50, which fits in 64. `python3 tools/drawing_method/land.py` slices it and writes the tiles.

**Does this page work on its own?** An AI reader who had only this page, and none of the code, drew these three from it: a
bench, a well with a crank, and a cupboard for a wall. What they had to guess has since been written in.

![Drawn from this page alone](drawing-method/from-this-page-alone.png)

## 9. Everything we tried and turned down

In the order it happened, so that the reasons build on each other. All of it was drawn in the real game.

### 9.1 A half-depth side on wall ends (ruled Sept 12, replaced)
### 9.2 Filled top, and plain corners

![Wall side, first round](drawing-method/tried-wall-side-old.png)

- **Half-depth side:** at a wall's end, a leaning side 16 px wide hung over the floor next door. The lit gap above it read
  as a dark wedge (issue #211). A wall that is straight everywhere can't grow one leaning piece at its end.
- **Filled top:** the roof stretched out over the side to close the gap. It left a ledge at every corner.
- **Plain corners:** no side at all. Rafe: *"Plain corners are the only ones that work, however they're still wrong on the
  pillar."* (In that round the pillar still had its old side.) Then he reopened it, because it threw the depth away:
  *"What I want is mostly front & top like we have, but we need to see some side for depth."*

### 9.3 A pillar that leans on both edges

![Leaning pillar](drawing-method/tried-leaning-pillar.png)

A true slanted box fixes the pillar alone. But it stands among straight walls, it covers half of the next walkable square,
and it uncovers floor inside its own square.

### 9.4 Three whole methods

![Three methods](drawing-method/tried-three-methods.png)

- **1. Front and top only:** the walls' look on everything. It had failed before: things were unrecognizable, or they
  looked *"like stickers stuck on the background"*.
- **3. True 45 degree oblique, floor and all:** Rafe: *"the floors can't be oblique."* The map is a square grid on a tall
  phone screen, and the floor tiling has to stay.
- **2. Narrow side:** a strip of constant width that runs straight up. This one became the walls.

### 9.5 The narrow side on objects

![Front and top only, against narrow side](drawing-method/tried-front-top-and-narrow.png)

Rafe: *"The wall strip is excellent but it doesn't work for things like the chairs & the table. Actually on inspection most
things are weird."* Boxes survive it. Anything with legs or gaps turns into a solid lump.

### 9.6 Deep oblique

![Narrow, slim, deep](drawing-method/tried-narrow-slim-deep.png)

![Against a wall](drawing-method/tried-against-wall.png)

With the slant drawn to the full half on each axis (the Sept 12 rule), things look good alone but slide away from a
wall behind them, and they need more room. A fresh reader ranked slim first, and more of the slim
objects were named right (15 of 15, against 14). It is also what Rafe judged when he said
*"I think this might be our solution"*.

### 9.7 A strip in shadow

![The strip, before and after](drawing-method/tried-strip-tone.png)

The first strip was darker than the front, and it read as a shadow or a gap. Lighter, with real stones, it reads as a side.

### 9.8 A roof edge that runs straight out

![Flat roof edge](drawing-method/tried-flat-roof-edge.png)

The strip first ran to the very top of the square, so the roof seemed to step out over it. Rafe: *"The roof kind of goes
straight out to the right, when it needs to go down."* The fix gave us the closed corners we keep. The free end still
looked wrong, because its front corner was cut at another angle: *"The pillar still doesn't work."*

### 9.9 The hallway's open end: a line that stops early, and one that turns outward

![Hallway openings](drawing-method/tried-hallway-openings.png)

- **Line ends a square early:** the bright line stops one square before the end. Rafe, on his own idea: *"My idea doesn't
  work like I thought."* The last square then has no depth at all.
- **Line turns outward:** the roof widens at 45 degrees over the strip. Rafe: it *"changes the perspective"*. It shows the
  wall from another side.

### 9.10 A square pier for lone squares

![Lone squares](drawing-method/tried-lone-square.png)

A wall square standing alone never looked right as a wall. A slanted pier works but looks like furniture. The round
column won: it has no corners to argue about.

### 9.11 The corner cuts: 45 degrees, and the notch at the floor

![Wall ends](drawing-method/tried-wall-ends.png)

- **45 at the back, notch at the floor:** cutting off the strip's top right corner was Rafe's idea, and it was the turning
  point: *"everything in the top right half is just cut off"*. Then the front looked wrong: a small notch at the floor,
  leaning the other way.
- **45 at both ends:** parallel and tidy, but the side stops partway down the front, as if the wall were hollow.
- **Floor angle, first draft:** Rafe's idea: match the slope to the floor, front and back. The right shape with a ragged
  edge, because seams and bright stones crossed the cut and the steps were uneven.
- **Floor angle, final:** equal steps, one dark edge, one plain end stone. This is the rule in section 3.

**The lesson under all of it: both ends of a wall must be cut on the same line, and that line is the wall's own height.**

## 10. The tools

Everything is in [`tools/drawing_method/`](../tools/drawing_method/README.md), with instructions.

| To do this | Run |
|---|---|
| Check that the floor hasn't changed | `tools/drawing_method/check_floor.sh`, and the fast tests |
| Take a picture of a room | `tools/drawing_method/capture.sh <room.json> <out.png>` |
| Draw a new object | Add a function to `objects.py`, then run `land.py` |
| Redraw the column | `column.py` |
| Redraw the diagrams on this page | `pictures.py` |
| Take a picture of a real game floor | `Godot --path . --art-scene-capture --capture-out <out.png> --capture-width 750 --capture-height 1334 --floor <depth> --seed <n> [--stand x,y]` |

The walls draw themselves: `src/Presentation/Map/Tier1WallSide.cs` holds every number in section 3 as a named constant.

**The test room** is `src/Presentation/assets/tier0_harness/scenes/tier1_drawing_method.json`: three rooms and two hallways
with every wall case and the fifteen objects. **Those objects are stand-ins.** They are drawn by script to prove the
geometry, and they are not in the game's own prop lists.

**What the game draws** is named in three files: `config/props.yaml` (objects: picture, squares, `wall_side` and `shape`),
`config/tile_themes_first_theme.yaml` (doors, stairs, chests, signs, bones) and
`src/Presentation/assets/look/first_theme.json` (floor, walls, light). `GameLook.cs` lays it over a generated floor. The
objects there were painted over templates by the art generator: branch `art/generated-object-test` has the templates, the
generator's settings and every runner-up. To put it on the phone: [PHONE-GAME-BUILD](PHONE-GAME-BUILD.md).

## 11. Still open

- **Barricades.** The weakest things in the room, whatever the angle. They need a new design, not a new projection.
- **Wood color.** Too clean and too orange beside the stone.
- **Monsters and items from below floor 6** borrow pictures from the floors above: section 12.
- **The fire.** Still drawn straight down, so it looks like a badge. It needs a bowl or a ring of stones.
- **The props already in the game** (marker stone, barricades) were made at the old, deeper slant.
- **The old template tool**, `tools/tier2_props/projection_mesh.py`, still defaults to the old slant. Use its `SLIM`
  setting for anything new.

## 12. People, monsters and small items

Rafe picked the slant on 2026-12-27, from two ways shown side by side: *"B, same slant"*. The other way was straight on, like a
wall's front. The slant is his ruling. Later that day he looked at Sasha and the twelve monsters:

> *"Sasha is great, [orc] brute is cool. Normal orc is a bit misshapen, maybe too much shoulder or the head is wrong, not sure. Let's use wow
> model as homage but make sure we are different. Orc shaman doesn't work, the staff is great but not sure about the rest. Skeleton is close
> but needs work. Skirmisher good but face is weird. Necromancer is excellent. Troll needs a rework. Slimes are good. Spiders close."*

So Sasha in the red coat, the brute, the necromancer and the slimes stand. The orc, shaman, troll, skeleton, skirmisher and both spiders were redrawn as below. Of those he picked:

> *"1 for all 3 but orc 2 is cool as well, perhaps we keep it for an alternate model or something? Actually for the shaman… I think it's a mix. The white thing on the
> bottom of 1's head detracts from the look, let's get 2's face with 1's antler headdress"*, and then *"Love the idea of random orc model."*

So ordinary orcs come in two looks, and the shaman is the mix. (The orcs were drawn again on 2026-12-31. See *Orcs with bearing* below. Everything else he picked stands.)

![Sasha and the monsters in two rooms](drawing-method/figures-in-rooms.png)

![The same thirteen, close up](drawing-method/figures-close-up.png)

*The rooms are put together from game pictures, with the approved light worked out for each pixel. They were not taken in the engine.*

A figure is a stack of parts, like an object, but most of them are round. Each part has a place: *x* to the right, *z* up, *d* back.

1. **Place.** A part *d* deep sits 0.354 × *d* to the right and as far up. So the far foot is up and to the right of the near one.
2. **Round parts never lean.** Heads, limbs, bellies and flasks stay upright and show a little of their top, as a barrel shows its lid.
   Only flat parts slant: a chest plate, a buckle, a shield, the cut end of a scroll. (Slanting everything was tried. Everyone looked
   as if they were falling over.)
3. **Size.** The table's scale, where a table top is 14 up. Sasha is 34 tall, an orc soldier 41 to 43 (his hair stands higher; the ones before were 36), a troll 44 (52 with what is stuck in him), a brute 47 (58 with his tree trunk).
   Heads may reach into the square above. At most about 40 wide, so that two neighbors overlap only at the elbows.
4. **Stance.** Facing us, planted, one difference between left and right. The game shows one picture, one way round. Only Sasha has more: two to breathe, two to walk.
5. **Few, big, calm shapes.** The first Sasha had seven small patches of color and broke up at phone size. Now he is a coat, a shirt, a head and boots, with a cape behind them.
6. **One shape each.** Fill the figure in black: it must still be told apart. Antlers, a hood, a shield, spears, arms to the floor.
7. **One color is Sasha's alone,** the red of his coat. No monster wears red. It was a faded red until he got lost on the floor: Rafe on 2026-12-29, *"clearer colours is definitely needed"*.
8. **Colors are chosen as they should look under the lamp, then divided by the lamp** (`seen()` in `cast.py`). The lamp is orange: a plain green
   comes out tan and vanishes into the floor. Sasha is always at the lamp. A monster is judged one and a half squares away.
9. **In the dark, the top carries it.** Two things make a monster readable past the lamp, and neither touches the lighting: its lightest color goes
   on its head and shoulders, and the top edge of that part is lit (x1.5), the same lit edge that walls and objects have.
10. **Faces are set by hand, pixel by pixel** (`stamp()` in `figure.py`), because at 12 px wide a rounded shape can't hold one. A brow that slopes in, two dark
    pits, a wide jaw, two tusks. Orcs and the troll have one. The brute has his helm's shadow and the necromancer his hood. Rafe picked these faces on 2026-12-27, and the art bible (1.1) now says so.
    On a slime, two of anything reads as eyes, so it holds one bone.
11. **Edges and tones.** Five tones for each color. The left and foot edges are a darker shade of the thing itself, never black. A nearer part shades the one behind it.
12. **Feet.** The nearest foot stands on the objects' floor line, with the objects' soft shade, but only under what touches the floor.
13. **Homage, never a copy.** From the World of Warcraft look we take only the broad feel: heavy jaw, tusks, big hands, a head carried forward of the chest.
    No Blizzard character, armor, face or symbol is followed, and none of their pictures goes into a drawing or a generator. Ours have traits of their own:
    - **Orcs wear the oath rope,** pale and knotted, round the waist, the forearms or a beard. The Unshriven are bound to the line they hold.
      Nothing else on an orc is there for looks (art bible 7.3).
    - **The troll heals over whatever is stuck in him.** Four hundred years of orc steel still stands in his back. (A second version, with an arm grown back pale and too big, was not picked.)
14. **Hands, hips, back and head are named points,** so that gear can be laid on later.

![Orc, shaman and troll: before, and two ways to choose from](drawing-method/tried-orc-shaman-troll.png)

![The shaman: 1, 2, and the mix he asked for. Orcs 1 and 2 in the room](drawing-method/tried-shaman-mix.png)

![Skeleton, skirmisher and spiders: before and now](drawing-method/tried-skeleton-spiders.png)

What the redraw taught: the first orc's head sat *between* two square shoulders, so he had no neck and no jaw. Now it hangs in front of a sloping
back. The skeleton's ribs need a dark row between every two light ones. A spider's legs need air around each one, with the far pairs darker.

### Orcs with bearing

After playing with the orcs above, Rafe said on 2026-12-31: *"I do want to revisit the orc model though, now they are all shoulder & bestial. I do want the beast but also kind of like in wow, an inherent
respect or dignity. Also the edges get a bit hard to distinguish from ground due to armour color."*

![The two from before, Sasha, and three new ones](drawing-method/orcs-with-bearing/orcs-close-up.png)

*1 and 2 are in the game. 3 is drawn and has its pictures, but the tileset doesn't name it.*

**What was wrong.** The head was two thirds of the body and its chin touched the belt, so there was no neck and no chest. Filled in black, the capped one was a boulder. The tan pelt and pale wraps on his outside were
as bright as the lit floor and the same color.

**What gives them bearing.** The story says what they are: soldiers who have held one post for four hundred years.

- **The head sits on a neck, above a chest.** It is a third smaller, and still wider at the jaw than at the brow.
- **The brow is level, with an eye under it** that looks back at you. The slanted brow was a snarl. The mouth is still one set line, as the art bible (1.1) asks.
- **The hands have a job:** resting on a grounded maul, holding a shield, an axe on the shoulder. Hanging arms made the ape.
- **The beast is in the jaw, the tusks, the big hands and the wolf pelt,** not in the posture.
- **Nothing is there for show** (art bible 7.3). The pale rope is still the mark they share.

**What gives them edges.** What sits on the outside of the shape is dark and cool: wolf pelt, black iron, boots. Pale things (rope, tusks, a shield's rim) sit inside it. Nothing on the outside is tan. It is what works for Sasha's cape.
Measured on game pictures, 18 places in three rooms, as the share of the outline that is hardly different from the floor beside it (CIE Lab distance under 14):

| | Within 2 squares of the lamp | 3 squares or more |
|---|---|---|
| Orc 1, orc 2 before | 20%, 28% | 63%, 66% |
| Shield | 8% | 42% |
| On post | 10% | 53% |
| Axe | 13% | 57% |

It says where an outline is weak. It doesn't say whether an orc is good, and it gates nothing.

![The same room, the same spots](drawing-method/orcs-with-bearing/same-room-same-spots.png)

**The brute straightened up too,** in a commit of his own, because beside the new soldiers he was the shorter man. He keeps his helm, iron and tree trunk. The skirmisher stays as he was: he crouches, and in the old design notes his kind are the deserters.

**The shaman stays bent.** He was drawn upright as well, and Rafe on 2026-12-31 kept the one from before: *"The new orc is wonderful! However I want to keep the old orc shaman, I like him being a bit bent & shrivelled compared to normal orc."*
So bearing is the soldiers', and not every orc needs it. The upright one is in `TRIED` in `orcs.py`.

![The old shaman among the new orcs](drawing-method/orcs-with-bearing/the-old-shaman-among-them.png)

Later that day: *"Little more polish on the shaman, his staff & shoulders blend a little too much with the background. Small touch up here, I don't want to overdo it, he is close."* So only those two changed, 117 pixels, no line moved.
The staff was the brown of the floor's joints. Now it is pale old wood with a dark right side, so one of the two always stands off what is behind it. The shoulders were the floor's grey and are now dark, with their lit top edge kept.
His body on the floor has the same two changes. The touched pixels are a file of their own (`figures/monsters/templates/orc_shaman_touch.png`); take `orc_shaman` out of `TOUCHED` in `into_game.py` to undo them.

![Before and after](drawing-method/orcs-with-bearing/shaman-touch-up.png)

![In the game](drawing-method/orcs-with-bearing/in-the-game.png)

**What a cold look found,** by an AI reader told nothing but where the pictures were: the elder reads as *"old, grave, dignified"* and the shield bearer as *"disciplined, guarded, weary"*. It also took a pale strap across the elder for a second
weapon, the short blade for a stub, and all of them for one man in costumes. So the strap is gone, the blade is longer and slants away from the leg, the elder has white brows, and the shield bearer has a broken tusk. It hasn't looked again since.

**What it costs.** They are taller, so they hide more of whatever lies straight behind them: 22% (shield), 40% (on post) and 42% (brute) of the middle of that square, where the old ones hid 0 to 11%. The troll hides 46%.
**In full dark they are still faint.** These are drawings. The ones before had been finished by the art generator, and it hasn't been used here.

**To bring the old ones back:** their pictures are still made and still in the game's folder. Put `orc|orc_capped` and `orc_brute` back in `config/tilesets/under_warden.yaml`.

### Potions and scrolls

Drawn on 2026-12-27. Rafe the same day: *"I love them, great art direction! Tar is the weakest but as long as it is distinct perhaps it doesn't matter
too much"*, *"I love the scroll icons but yes let's see what they look like slanted"*, and of sunburst, *"as a throwable let's keep it"*. So the fifteen potions and
the kinds stand. Later that day, on everything drawn: *"These are wonderful, we are very aligned. The unidentified scroll is the only one I don't like. Also should we
also put the symbol on the scroll at same angle as the scroll?"* So the signs were drawn again, tilted. On 2026-12-28 he kept the tilt,
chose the strange writing for the unidentified scroll, and had eight signs redrawn that had lost their charm.

![In a room](drawing-method/items-in-room.png)

![Potions](drawing-method/items-potions.png)

![Scrolls](drawing-method/items-scrolls.png)

![Every sign, upright as before and tilted with the paper](drawing-method/scroll-signs-tilted.png)

![At phone size](drawing-method/scroll-signs-tilted-in-room.png)

![The eight that were drawn twice](drawing-method/eight-signs-three-ways.png)

![Not identified yet: three ideas, and Rafe picked the first](drawing-method/unidentified-scroll-three-ideas.png)

![Flat, as first drawn, and slanted](drawing-method/tried-scrolls-flat.png)

- **Every kind has an outline of its own,** not only a color. Before this, healing, heroism and fire shared one red bottle.
- **A potion you only drink is a corked glass bottle.** One that can also be thrown looks like what it does: a wilted neck for weakness, a blindfold
  for blindness, a ball tied up in rope for paralysis, a lit rag for fire.
- **A known scroll lies open with one big sign.** The sheet slants to the right as it goes back, 0.38 px for each px up, and both rolls show their right end.
  The furniture's full slant (1 for 1) was tried and smears the sheet.
- **The sign leans with its paper.** Set it square in `SIGNS`, as if the sheet lay flat, and each row moves with the sheet: 3 px in all. Leaning the first signs as they were broke them up.
  Making them bold and filled read well but lost their charm. What works: keep the first idea and its thin outline, make it 2 px wider, and place the pixels by looking at the leaned result.
  A line that runs with the lean, like the broken sword, is drawn on the leaned sheet and set square from there. Round the corners of a frame. Four squares in a shield turned into a face.
- **The ink says what kind of help it is:** blue for you and your gear, green to know, purple to move, red for what it does to others.
- **Not worked out yet.** Every unidentified potion is the one smoked glass bottle, so no color shows (Rafe: *"One look."*). Its tag has a question mark.
  The scroll is covered in writing nobody can read, and once it is worked out the writing becomes the sign. Its ends are grey, since the ink would give the kind away.
  Tried and dropped: a dark seal over the sheet, a sealed letter, a tied roll that looked like a parcel, and a long roll with a spiral end and a tag, which he didn't like. A roll with a ribbon and bow read as a sweet.
  (The old set showed three black bottles and a blank sheet.)
- **Colors are only a little cooler than they should look,** because the bag shows the same picture without the lamp.
- Three kinds that appear only deeper down (aggravation, fireball, plague) have no sign yet, and show a blank sheet.

### Weapons, armor, wands, rings and the key

Drawn on 2026-12-27, and part of his *"These are wonderful, we are very aligned."*

![In a room, with an unidentified scroll that has since been dropped](drawing-method/items-gear-in-room.png)

![Weapons and armor](drawing-method/items-weapons-armor.png)

![Wands, rings and the key](drawing-method/items-wands-rings.png)

- **A long thing lies on the furniture's slant line:** grip at the lower left, business end at the upper right, light on its upper left side.
  At 45 degrees its edges are clean steps, one px across for one px up.
- **Lying things get their soft shade all along,** not only under their lowest rows.
- **Better versions differ in outline, not only in color.** The keen dagger is a needle, the quickfang a tooth, the vicious shortsword has barbs.
- **A wand's head looks like what it does,** and shares its idea with the scroll of the same name where it can: a snail's shell for slow, a pale face for fear, the same face gagged for silence.
- **Armor stands as if someone were in it.** The shield is the one the skeletons carry.
- **Hollowmark is brass and the warmest thing in the set.** The game's own text for her says "pale wood", and the story and the art bible say brass. The key is pale iron, because the game tints it.

### Effects

Drawn on 2026-12-27, and part of the same verdict. They replace the 26 old pictures, and add one, because each end of a portal now has its own.

![In two rooms](drawing-method/effects-in-rooms.png)

![Close up](drawing-method/effects-close-up.png)

*The rooms show several moments at once. In the game a spell is over in a fraction of a second.*

| Effect | Pictures | What the game does with them |
|---|---|---|
| Fire on the ground | 2 | Swaps between the two each turn. Starts at 90% and fades as it burns out. Drawn under people |
| Poison gas | 2 | The same, from 85% |
| Portal | 2 (was 1, tinted) | Stands still at 90%, under people |
| Fireball | 8, one a direction | One flies to its target. Then all eight spread two squares outward and fade |
| Dragon fart | 8, one a direction | Every square in the cone at once, facing away from the caster, then a fade |
| Lightning | 4, and a strike | One square after another along its path, each picture chosen by the way the path crosses that square. The strike starts 30% bigger, then shrinks and fades |

- **What lies on the ground is a wide low oval.** What is in the air stands or drifts, and never leans. Fire has near tongues in front of far ones.
- **Told apart without color.** The way out of a portal has rings rising from it. It had beams at first, and orange beams read as a fire.
- **Gas is thin curls adrift,** with holes in them, soft broken edges and nothing flat under them. Heaped up it read as a bush, and as a low bank it read as a hedge.
  About half of each square is left clear and the rest is see-through, so the floor tiling shows. The dragon fart is the opposite: one fat lump, solid and yellow.
- **They are not lit by the lamp,** as today, so their colors are used as they are.
- **They stay as drawn,** without the art generator. It breaks up thin and see-through things, as it did with webs and water.

### The art generator

Rafe on 2026-12-28, going to bed: *"run whatever tests & generations you need overnight, don't wait for my ok."* So the picks below are the drawing session's, made by eye,
up close and in a room at phone size. **The drawing wins a tie.** He hasn't looked at them yet.

The six-drawing test (54 pictures, `generate_figures.py`) said: people gain muscle, hide and cloth. A sword, a wand, a potion and a scroll came back no better, because at
32 px a small thing is already as clear as it can be. Then the rounds (`generate_round.py`):

| Round | Pictures | Used |
|---|---|---|
| `monsters` | 120 | Both orcs, brute, shaman, skirmisher, troll, necromancer, web spider, both slimes |
| `gear` | 60 | None. Armor and weapons gain nothing |
| `potions` | 60 | Tar (now a pot with a rim), slowness and root |
| `again` | 40 | Sasha and the fire beetle, which had tied in the first round |

![Left the drawing, right what the game now shows](drawing-method/figures-drawn-and-finished.png)

- **Strength 225 for the shape, 190 for more texture, 150 only by luck.** At 225 nearly every picture keeps the drawing's outline, at 150 fewer than half do. The web spider is the one lucky 150.
- **It always changes the face.** The hand-set faces, eyes and horns are laid back on afterwards (`figures/<round>/templates/<name>_keep.png`), so an orc still looks like Rafe's orc.
- **It is told what the lamp shows.** The picture goes in as it looks under the lamp, and the lamp is divided out again (`finished()` in `into_game.py`).
- **Ties, kept as drawn:** the skeleton, the cave spider, all weapons, armor and wands, and twelve of the bottles. Sasha was the closest call: the finished one
  only had deeper folds and a stronger face. He is a drawing again since he moves (below).

### Sasha moves, so he is drawn from parts

After playing on his phone Rafe said on 2026-12-29: *"I'm concerned Sasha doesn't stand out enough."* His skin was the lit floor's own orange, and his hair and legs looked like more cracks. So his colors
are clearer, and of four capes Rafe picked *"Black, grey lining"*. What was tried, measured and dropped is in `SASHA-STANDS-OUT.md`.

![Sasha today, without a cape, and in the four capes](drawing-method/sasha-capes/capes-in-your-room.png)

- **His finished picture is out of the game again.** It was one flat image, and each new frame sent to the generator would come back a little different. `hero.py` draws every frame from one set of joints, so his hands,
  the wand, his back and his head are known to the pixel in each. The monsters keep their finished pictures, because they stand still (art bible 9.1).
- **A pose moves joints, a look changes colors, and what he wears is a layer.** `FRAMES` are the poses, `CAPES` the capes, and `HERO` in `into_game.py` says which he has.
- **A dark cloak needs a light edge.** All black, he was one dark shape without color. With the lining turned back in front there is a light line between coat and cape. A light cloak does the opposite: its shaded side is as bright as the floor
  and eats his outline.

### In the game

`python3 tools/drawing_method/into_game.py` writes every picture to `src/Presentation/assets/cast/`, and `--check` says whether they still match the drawings.
`config/tilesets/under_warden.yaml` says who gets which. The bought sets are still there: put `16bit_fantasy` in `config/game_settings.yaml` to see them.

![The same rooms with the old art and the new](drawing-method/old-art-and-new.png)

*Put together from the files the game loads, by the game's rules for place, shade and light. The rooms further down are the game itself.*

- **A figure is one 64 x 64 picture with its feet at the foot.** The game lifts every one of them by 16 px, so a new monster needs no number of its own.
- **Sasha has seven pictures,** `sasha_1` and `_2` for breathing, `_3` and `_4` for walking, a foot a square, `_5` and `_6` for one cut, `_7` for being hit. The plume in his hat moves by itself and has a sheet of its own, `sasha_plume` (`FeatherSway.cs`; why: `SASHA-STANDS-OUT.md`). The tileset says how many (`player_idle_frames` and the three after it), `HeroGait.cs` picks one and `HeroFigure.cs` shows it with its shade.
- **Two orcs.** `orc: "orc_shield|orc_post"` is two looks for one kind. The monster's own number decides (`MonsterLooks.cs`), so it uses up no luck and a saved game shows the same orc again.
- **Everything that stands or lies on the floor has its soft shade,** from the file beside it (`_contact.png`), as the furniture has.
- **A figure is lit like the furniture: by every lamp, shadowed by none.** Its head is drawn over the square behind it. If that is a wall, the wall's shadow would black the head out.
  For the same reason things hung on a wall are drawn behind the head of whoever stands below them, and a health bar sits just above what is drawn, so a troll's is higher than a spider's.
- **The dead lie down.** The game used to turn the living picture on its side. Turning the figure's parts instead looked no better on anyone with a face: a standing orc on his side, eyes open.
  So orcs, the troll, the necromancer and the skeleton have a body drawn for it (`fallen.py`): slumped, half as high as in life, limbs where they fell, the head back with the eyes shut, what they held flat beside
  them, and no lit edge along the top. A weapon must be clear of the hand: Rafe read the first dead skeleton as still holding his sword up. A spider lies on its back, and a slime runs out and
  leaves its bones. All lose a fifth of their color, and the game dims them.
- **Only the troll hides things.** He covers most of the square straight behind him: up to 92% of a ring, 80% of a small slime, 62% of a chest. A brute or an orc covers about a third of an item there, and
  nobody hides anything beside them. Measured on the pictures. He is only in the way while he stands: he moves, and dead he hides nothing behind him.
- **What the game itself showed,** and pictures put together could not: a figure walking up the screen lost its legs under the floor it was leaving, things on the floor were drawn over whoever stood on
  them, a portal shone through rooms not found yet, and fire and gas showed on solid rock. All four are fixed. Neighboring flames now differ, so a burning room is not one flame repeated.

![The dead](drawing-method/the-dead.png)

![The dead beside the living, in the game](drawing-method/the-dead-in-rooms.png)

![The monsters, in the game](drawing-method/monsters-in-the-game.png)

- **In the bag** a picture is cut to what is drawn, put in the middle, and only made whole times bigger (`ItemIcon.cs`), because 32 px stretched over 58 px makes uneven pixels.
- **An unknown ring shows the tagged ring** on the floor, in the bag and in the gear screen.
- **Stand-ins.** Monsters and items that are met only below floor 6 borrow the nearest picture here. They are marked STAND-INS in the tileset file. Four things that never had a picture, both bows and
  both special arrows, show as a tied bundle.

The tools are `figure.py` (draws), `hero.py` (Sasha, his poses and capes), `cast.py` (the first Sasha, a potion, a scroll), `monsters.py` (all twelve monsters, with `ALTERNATES` and the tried ones in `TRIED`), `orcs.py` (the orcs with bearing), `items.py` (potions and scrolls), `gear.py` (weapons, armor, wands, rings, the key), `effects.py`, `generate_figures.py`, `generate_round.py`, `fallen.py` (the dead) and `into_game.py`.

![Sasha's three coats](drawing-method/tried-sasha-coats.png)

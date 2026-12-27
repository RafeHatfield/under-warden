# People, creatures and small items: a proposal

**Not ruled.** Drawn 2026-12-27 as a first look for Rafe. `docs/DRAWING-METHOD.md` still says that figures are not part of the method.
`figure.py` draws, `cast.py` holds the first four: Sasha, an orc, a potion, a scroll. No generator, no credits, nothing in the game yet.

    python3 tools/drawing_method/cast.py out.png          # all four, both ways, enlarged

## The two ways

One number, `K`, separates them. The pose, sizes and colors are the same.

- **A, straight on (`K = 0`).** Flat to us, like a wall's front. Both edges darken.
- **B, like the furniture (`K = 0.354`).** A part that stands farther back sits up and to the right by the objects' own slant.
  Flat parts (a plate, a scroll's end) slant. **Round parts never lean**: they stay upright and show their top, as a barrel does.
  (Slanting them was tried: the flask looked as if it was falling over.)

## Rules both share

| What | Rule |
|---|---|
| Size | The table's scale: 14 px to a table top. Sasha about 33 tall, an orc soldier about 36. A head may reach into the square above |
| Stance | Facing us, planted, one difference between left and right (art bible 7.4). One picture each: the game shows no other |
| Feet | On the objects' floor line. The nearest foot decides |
| Outline | None in black. The left and foot edges are a darker shade of the thing itself; a nearer part shades the one behind it |
| Tones | Five a material |
| Shade at the feet | The objects' own, but only under what touches the floor |
| Color | Chosen as it should LOOK under the lamp, then divided by the lamp (`seen()`). Without that the orc went tan and vanished into the floor. Sasha is always 0 squares from the lamp, a monster is judged at 1.5 |
| Faces | Creatures have none: the helm's shadow hides the orc's eyes. Sasha has two dark pixels |
| Grips | Hands, hip, back and head are named points (art bible 10.1), so that gear can be laid on later |
| Items | 12 to 21 px, larger than life (art bible 12.2). Same picture in the bag, where there is no lamp, so only a little cooler than they should look |

## What a fresh reader said (one AI reader, unlabeled pictures, before the last fixes)

Named all of them in both. Preferred B "by a modest but real margin": the scroll and flask share the furniture's angle, and A's orcs look
like cut-outs. A's orc is clearer in the dark. In both, the furniture outshines Sasha. His shirt was opened and the club redrawn after that.

## Weak or not tried

- Sasha is the smallest figure and his face is a few pixels. He needs more contrast.
- A slime and a spider were tried quickly: they stand on the floor correctly but look poor. Things without arms and legs need their own care.
- The room pictures were put together from a game capture with the approved light worked out per pixel (it matched the chair and the table
  within about 7%). Not seen in the engine. The game gives entities no shade at the feet and centers them on the square, so both need a small change there.
- Dead monsters are the same picture turned on its side at 75% strength. That may not suit these.
- Decided here without a ruling (docs/SASHA-IDENTITY-CARD.md asks): bare head, short sheathed blade, no drawn expression, one facing.

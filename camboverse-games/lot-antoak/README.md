# ល្បែងលោតអន្ទាក់ Lot Antoak: the hand trap, the jumpers and the key moments in 3D

"Jump the trap". One side sits in a ring holding fingertips: the hand trap. The other side circles it and tries to
jump in over the hands and back out. If a sitter's hand touches a jumper's foot, the sides change places.

**Source:** «ល្បែងប្រជាប្រិយខ្មែរ / Jeux populaires au Cambodge», Institut Bouddhique 1964, game 4, book pp.14–17.
Full rules, with book pages: [`rules.md`](./rules.md). The book is used to understand the game only; nothing from it
is copied here.

![All the renders](previews/lot_sheet.jpg)

## Files (`glb/`)

| File | What it is |
|---|---|
| `lot_ring.glb` | the trap alone: 6 sitters in a ring, kneeling, holding fingertips with both neighbours (p.15) |
| `lot_trap.glb` | the trap, with 6 jumpers walking round it, waiting for a chance (pp.14–15) |
| `lot_jump.glb` | a jumper springs over the joined hands into the trap (pp.15–16) |
| `lot_touch.glb` | two sitters lift their joined hands and touch the jumper's foot: he loses (p.16) |
| `lot_astride.glb` | jumpers who got in stand astride the hands, one foot in and one out (pp.16–17) |

**Colour codes:** the trap side's shorts are blue, the jumpers' grey. This is a colour code, not clothing.

**Units and axes:** metres, Blender Z-up (the GLB export turns it to glTF Y-up). The ring is centred on the origin:
sitters at a radius of 1.15 m, the joined hands at 0.75 m and 0.30 m high.

## What is ours, not the book's
- **Sizes:** the ring's size and the height of the hands.
- **The sitting pose:** kneeling on the heels, our reading of the book's text and picture.
- **The figures:** plain mannequins, posed but not rigged and not animated.

## Rebuild
`build/lot.py`, with the shared helpers in [`../lib/gm.py`](../lib/gm.py), builds everything with Blender (bpy):

```
python lot.py -- <out_dir> all       # glb | renders | all
```

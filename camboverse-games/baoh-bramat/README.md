# ល្បែងបោះប្រមាត់ Baoh Bramat: a boat chase on the Tonle Sap in 3D

A rainy-season game from villages on the Tonle Sap. A boat of young men paddles up to a boat of young women and calls
«បោះប្រមាត់?». Whatever the answer, the men shout «ដេញៗ!» and chase. If they catch up, they tip the women's boat over,
and everyone plays in the water until they are tired, bails the boat out, and starts again.

**Source:** «ល្បែងប្រជាប្រិយខ្មែរ / Jeux populaires au Cambodge», Institut Bouddhique 1964, game 17, book pp.66–68.
Full rules, with book pages: [`rules.md`](./rules.md). The book is used to understand the game only; nothing from it
is copied here.

![All the renders](previews/bramat_sheet.jpg)

## Files (`glb/`)

| File | What it is |
|---|---|
| `bramat_boat.glb` | one long wooden boat and a paddle (the picture on p.66) |
| `bramat_ask.glb` | the men's boat comes up beside the women's boat to call «បោះប្រមាត់?» (p.67) |
| `bramat_chase.glb` | «ដេញៗ!»: both crews paddle hard, the women ahead (p.67) |
| `bramat_tip.glb` | the women's boat is over; the women and one man are in the water, a man stands to jump across (p.67) |

**Colour codes:** the men's crew has grey shorts and the women's crew blue. This is a colour code, not clothing.

**Units and axes:** metres, Blender Z-up (the GLB export turns it to glTF Y-up). The water surface is z = 0 and the
lake bed is at z = −1.6 (the book says neck-deep or over the head). The boats run along +x. People in the water
stand neck-deep; the water plane hides their bodies.

## What is ours, not the book's
- **The boat shape and size:** a simple long boat, ~5.5 m, with 5 paddlers (the book allows 4–10).
- **The paddles and seating:** ours, from the picture.
- **The poses:** our reading of the book's text and picture.
- **The figures:** plain mannequins, posed but not rigged and not animated.

## Rebuild
`build/bramat.py`, with the shared helpers in [`../lib/gm.py`](../lib/gm.py), builds everything with Blender (bpy):

```
python bramat.py -- <out_dir> all       # glb | renders | all
```

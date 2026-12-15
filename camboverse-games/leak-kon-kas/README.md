# ល្បែងលាក់កូនកាស Leak Kon Kas: hide the floating stick in 3D

Children stand in a ring in waist-deep water. A light floating stick, the កូនកាស, is pushed under the water. Whoever
sees it first when it floats up grabs it, shouts «ញៀច!», and chases the others to twist their ears; anyone who ducks
under the water in time is safe.

**Source:** «ល្បែងប្រជាប្រិយខ្មែរ / Jeux populaires au Cambodge», Institut Bouddhique 1964, game 19, book pp.73–74.
Full rules, with book pages: [`rules.md`](./rules.md). The book is used to understand the game only; nothing from it
is copied here.

![All the renders](previews/kas_sheet.jpg)

## Files (`glb/`)

| File | What it is |
|---|---|
| `kas_kon_kas.glb` | the កូនកាស: a short floating stick (p.73) |
| `kas_show.glb` | 5 players in a ring in the water; one holds up the កូនកាស for all to see (p.73, the picture on p.74) |
| `kas_sink.glb` | one pushes it under; the others stir the water (p.74) |
| `kas_spot.glb` | the first to see it holds it up and shouts «ញៀច!»; the others turn to him (p.74) |
| `kas_nyiech.glb` | he reaches for one player's ear; two others have ducked under, only the tops of their heads show (p.74) |

**Colour codes:** the player who holds or finds the កូនកាស has gold shorts; the others blue. The shorts are under the
water in the renders but show in the GLBs. This is a colour code, not clothing.

**Units and axes:** metres, Blender Z-up (the GLB export turns it to glTF Y-up). The river bed is z = 0 and the water
surface is z = 1.0 (waist-deep). The ring has a radius of ~1 m. The water is an opaque plane, so the bodies below it
are hidden in the renders.

## What is ours, not the book's
- **The stick size:** ~22 cm.
- **The ring size and the water depth:** the book says waist- or chest-deep; we used waist-deep.
- **The poses:** our reading of the book's text and picture.
- **The figures:** plain mannequins, posed but not rigged and not animated.

## Rebuild
`build/kas.py`, with the shared helpers in [`../lib/gm.py`](../lib/gm.py), builds everything with Blender (bpy):

```
python kas.py -- <out_dir> all       # glb | renders | all
```

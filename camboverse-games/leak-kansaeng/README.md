# ល្បែងលាក់កន្សែង Leak Kansaeng: the knotted kroma, the circle and the key moments in 3D

"Hide the towel". The players sit in a circle and may not look back. A runner goes round outside with a twisted kroma
(the កន្សែង) and drops it quietly behind someone. If that player notices, he grabs it and chases the runner. The
runner is safe only once he reaches the empty place and sits down.

**Source:** «ល្បែងប្រជាប្រិយខ្មែរ / Jeux populaires au Cambodge», Institut Bouddhique 1964, game 5, book pp.18–20.
Full rules, with book pages: [`rules.md`](./rules.md). The book is used to understand the game only; nothing from it
is copied here.

![All the renders](previews/leak_sheet.jpg)

## Files (`glb/`)

| File | What it is |
|---|---|
| `leak_kroma.glb` | the kansaeng: a kroma twisted tight with a knot, about 45 cm, red-and-white checks (p.18) |
| `leak_circle.glb` | 7 players sit in a circle, hands on their knees; the runner goes round outside with the kroma (p.18) |
| `leak_drop.glb` | the runner bends and drops the kroma quietly behind one player (p.19) |
| `leak_grab.glb` | that player feels it, grabs it and gets up, while the runner is still on the far side (p.19–20) |
| `leak_chase.glb` | the player chases the runner with the kroma raised; the runner heads for the empty place (p.20) |

**Colour codes:** the runner's shorts are red-brown, the circle's blue. This is a colour code, not clothing.

**Units and axes:** metres, Blender Z-up (the GLB export turns it to glTF Y-up). The circle is centred on the origin,
with a radius of 1.45 m.

## What is ours, not the book's
- **Sizes:** the circle's size, and the kroma's length and check pattern. The checks are a simple procedural pattern,
  not a real kroma design.
- **The figures:** plain mannequins, posed but not rigged and not animated.
- **The poses:** our reading of the book's text and its picture.

## Rebuild
`build/leak.py`, with the shared helpers in [`../lib/gm.py`](../lib/gm.py), builds everything with Blender (bpy):

```
python leak.py -- <out_dir> all       # glb | renders | all
```

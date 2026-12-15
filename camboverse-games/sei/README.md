# ល្បែងសី Sei: the three kinds of sei and how each is played in 3D

Kicking games for men, played in a ring of partners. The book describes three kinds of sei: សីមីលោង, a small
rattan-mesh ball kicked with the foot; សីដក់, a bigger mesh ball struck with the elbow, knee, shoulder or head; and
សីពែន, a feathered shuttlecock taken on the sole of the foot.

**Source:** «ល្បែងប្រជាប្រិយខ្មែរ / Jeux populaires au Cambodge», Institut Bouddhique 1964, game 13, book pp.50–55.
Full rules, with book pages: [`rules.md`](./rules.md). The book is used to understand the game only; nothing from it
is copied here.

![All the renders](previews/sei_sheet.jpg)

## Files (`glb/`)

| File | What it is |
|---|---|
| `sei_three.glb` | the three sei: សីមីលោង (rattan mesh, ~11 cm), សីដក់ (bigger mesh, ~15 cm), សីពែន (a leather or fish-scale base with 5 feathers) (pp.50, 52, 53) |
| `sei_milong.glb` | 5 players in a ring; one kicks the សីមីលោង up with the foot (pp.51–52) |
| `sei_dak.glb` | one player strikes the សីដក់ with the knee (p.52) |
| `sei_pen.glb` | 4 players in a ring; one takes the សីពែន on the sole, the leg lifted and turned out (pp.53–54) |

**Colour codes:** the shorts are grey for the mesh-ball games and blue for សីពែន. This is a colour code, not
clothing.

**Units and axes:** metres, Blender Z-up (the GLB export turns it to glTF Y-up). The ring is centred on the origin,
radius 1.4–1.5 m.

## What is ours, not the book's
- **The sizes and weaves:** the mesh pattern is a simple geometric weave of our own, not a real rattan weave; the
  feather and base sizes are ours.
- **The poses:** our reading of the book's text and pictures.
- **The figures:** plain mannequins, posed but not rigged and not animated.

## Rebuild
`build/sei.py`, with the shared helpers in [`../lib/gm.py`](../lib/gm.py), builds everything with Blender (bpy):

```
python sei.py -- <out_dir> all       # glb | renders | all
```

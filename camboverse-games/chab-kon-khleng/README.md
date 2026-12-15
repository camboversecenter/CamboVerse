# ល្បែងចាប់កូនខ្លែង Chab Kon Khleng: the fire and the key moments in 3D

"The kite catches the chicks". A mother hen (មេមាន់) leads a line of chicks (កូនមាន់) round a small fire, each
chick holding the waist of the one in front. They sing to the kite (ខ្លែង), who asks for fire. Then the kite chases
the last chick in the line while the hen spreads her arms to protect them.

**Source:** «ល្បែងប្រជាប្រិយខ្មែរ / Jeux populaires au Cambodge», Institut Bouddhique 1964, game 3, book pp.10–14
(p.12 is missing from our scan). Full rules, the song and book pages: [`rules.md`](./rules.md). The book is used to
understand the game only; nothing from it is copied here.

![All the renders](previews/chab_sheet.jpg)

## Files (`glb/`)

| File | What it is |
|---|---|
| `chab_fire.glb` | the small fire: twigs leaning together, flames and embers (p.10–11) |
| `chab_song.glb` | the hen leads her 4 chicks round the fire, singing; the kite squats by the fire (p.10–11) |
| `chab_ask.glb` | the kite stands at the fire and asks «ជួនៗ សុំភ្លើង!»; the hen answers (p.11) |
| `chab_chase.glb` | the kite lunges for the last chick; the hen spreads her arms; the line swings away (p.14) |
| `chab_caught.glb` | the kite has caught the last chick and takes it out of the line (p.14) |

**Colour codes:** the hen's shorts are red-brown, the chicks' blue, the kite's grey. This is a colour code, not
clothing.

**Units and axes:** metres, Blender Z-up (the GLB export turns it to glTF Y-up). The fire is at the origin.

## What is ours, not the book's
- **Sizes and distances:** the fire size, and the spacing in the line (0.5–0.6 m).
- **The figures:** plain mannequins, posed but not rigged and not animated. The book's line holds a ក្រមា tied at the
  waist; ours hold the waist itself.
- **The poses:** our reading of the book's text and its picture.

## Rebuild
`build/chab.py`, with the shared helpers in [`../lib/gm.py`](../lib/gm.py), builds everything with Blender (bpy):

```
python chab.py -- <out_dir> all       # glb | renders | all
```

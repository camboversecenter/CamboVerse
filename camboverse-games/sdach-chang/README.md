# ល្បែងស្តេចចង់ ឬ ល្បែងអឿវ Sdach Chang / Aeuv: the king's seat, the play area and the key moments in 3D

A moonlit-night game for young men and women. The players split into two sides, boys and girls, with a king (ស្តេច)
in the middle. A player whispers to the king the name of the one they love. If that person is the next to come to the
king, the king calls «អឿវ!» and the whisperer rides on their back. The game is also a lesson that a judge must be fair.

**Source:** «ល្បែងប្រជាប្រិយខ្មែរ / Jeux populaires au Cambodge», Institut Bouddhique 1964, game 1, book pp.1–4.
Full rules, with book pages: [`rules.md`](./rules.md). The book is used to understand the game only; nothing from it
is copied here.

![All the renders](previews/sdach_sheet.jpg)

## Files (`glb/`)

| File | What it is |
|---|---|
| `sdach_seat.glb` | the king's seat: a low wooden stool with a cushion (p.1) |
| `sdach_overview.glb` | the whole play area: the king in the middle; the boys (grey) and the girls (blue) in two rows; a girl whispering (p.1–2) |
| `sdach_whisper.glb` | a girl whispers a boy's name in the king's ear (p.2) |
| `sdach_aeuv.glb` | the named boy has come; the king raises his arm and calls «អឿវ!» (p.2) |
| `sdach_ride.glb` | the girl rides on the boy's back (ដិះ) back to his side (p.2) |

**Units and axes:** metres, Blender Z-up (the GLB export turns it to glTF Y-up). The king sits at the origin, facing +x.

## What is ours, not the book's
- **Distances:** the two sides stand 2.6 m from the king, and the players in a row are 0.62 m apart. The book gives none.
- **The seat:** the book says "a chair or something, with a cushion". We made a low stool.
- **The figures:** plain mannequins (as in the Kun Khmer clips), posed but not rigged and not animated.
  - **Shorts colour shows the side:** grey for the boys, blue for the girls, gold for the king. It is a colour code,
    not clothing.
- **The poses:** our reading of the book's text and its picture.

## Rebuild
`build/sdach.py`, with the shared helpers in [`../lib/gm.py`](../lib/gm.py), builds everything with Blender (bpy):

```
python sdach.py -- <out_dir> all       # glb | renders | all
```

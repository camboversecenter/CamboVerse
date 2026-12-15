# ល្បែងគោះត្រឡោក Koh Trolok: the coconut shells, the seven knocks and the wedding gate in 3D

One man knocks two coconut shells together in seven places, over and over in rhythm: over the head, in front, under
each armpit, under each leg and behind the back. At weddings he dances in the way of the groom's party until they
give him something to let them pass.

**Source:** «ល្បែងប្រជាប្រិយខ្មែរ / Jeux populaires au Cambodge», Institut Bouddhique 1964, game 12, book pp.47–49.
Full rules, with book pages: [`rules.md`](./rules.md). The book is used to understand the game only; nothing from it
is copied here.

![All the renders](previews/trolok_sheet.jpg)

## Files (`glb/`)

| File | What it is |
|---|---|
| `trolok_shells.glb` | the two coconut shell halves, the same size, about 13 cm across (p.47) |
| `trolok_seated.glb` | sitting cross-legged on a mat, knocking in front, as in the book's picture (p.48) |
| `trolok_seven.glb` | the seven knocks side by side, in order: over the head, in front, under the right and left armpits, under the right and left legs, behind the back (p.47) |
| `trolok_gate.glb` | at the wedding: the knocker dances in front of the steps; the groom waits with the gift tray; a parent offers a bottle (pp.48–49) |

**Colour codes:** the knocker's shorts are grey, the groom's gold, the parent's blue. This is a colour code, not
clothing.

**Units and axes:** metres, Blender Z-up (the GLB export turns it to glTF Y-up). The seven knocks stand 1.25 m apart
along x, facing −y.

## What is ours, not the book's
- **Where the shells meet** in each knock, and the standing poses for the leg knocks: our reading of the text.
- **The steps, gift tray and bottle:** plain shapes of our own.
- **The figures:** plain mannequins, posed but not rigged and not animated.

## Rebuild
`build/trolok.py`, with the shared helpers in [`../lib/gm.py`](../lib/gm.py), builds everything with Blender (bpy):

```
python trolok.py -- <out_dir> all       # glb | renders | all
```

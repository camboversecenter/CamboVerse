# ល្បែងរាវបង្កង Reav Bangkang: two blindfolded players, a bamboo tube and a catch in 3D

Two children are blindfolded. One knocks a bamboo tube (or a coconut shell) once here, once there, and slips away
quietly; the other listens and springs to catch him. A catch swaps the roles. The rest stand round and watch.

**Source:** «ល្បែងប្រជាប្រិយខ្មែរ / Jeux populaires au Cambodge», Institut Bouddhique 1964, game 16, book pp.64–65.
Full rules, with book pages: [`rules.md`](./rules.md). The book is used to understand the game only; nothing from it
is copied here.

![All the renders](previews/bangkang_sheet.jpg)

## Files (`glb/`)

| File | What it is |
|---|---|
| `bangkang_gear.glb` | a bamboo tube and a coconut shell (p.64) |
| `bangkang_knock.glb` | the knocker bends to knock the tube on the ground; the groper turns toward the sound (p.64) |
| `bangkang_grope.glb` | the knocker slips away; the groper springs to where he heard the knock (p.64) |
| `bangkang_catch.glb` | the groper catches the knocker by the shoulder; they swap roles (p.65) |

**Colour codes:** the knocker has gold shorts, the groper blue; onlookers have plain grey shorts. The red band is the
blindfold (a krama or a cloth in the book). These are colour codes, not clothing.

**Units and axes:** metres, Blender Z-up (the GLB export turns it to glTF Y-up). Eight onlookers stand in a ring of
radius 3 m around the origin. In `bangkang_grope.glb` a hidden coconut-shell marker shows where the knock was.

## What is ours, not the book's
- **The ring of onlookers:** the book's picture shows children watching; the ring and its size are ours.
- **The tube and shell sizes:** ours.
- **The poses:** our reading of the book's text and picture.
- **The figures:** plain mannequins, posed but not rigged and not animated.

## Rebuild
`build/bangkang.py`, with the shared helpers in [`../lib/gm.py`](../lib/gm.py), builds everything with Blender (bpy):

```
python bangkang.py -- <out_dir> all       # glb | renders | all
```

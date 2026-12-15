# ល្បែងលាក់ធ្យូង Leak Tyoung: hide the charcoal and read the faces, in 3D

Two players sit with their legs stretched out and their hands cupped on their knees. A hider pretends to drop a lump
of charcoal into each pair of hands and quickly leaves it in one. A guesser watches the sitters' faces and says
«ធ្យូងនៅលើអ្នកនេះ» (the charcoal is on this one). A right guess swaps the roles.

**Source:** «ល្បែងប្រជាប្រិយខ្មែរ / Jeux populaires au Cambodge», Institut Bouddhique 1964, game 20, book pp.76–78.
Full rules, with book pages: [`rules.md`](./rules.md). The book is used to understand the game only; nothing from it
is copied here.

![All the renders](previews/tyoung_sheet.jpg)

## Files (`glb/`)

| File | What it is |
|---|---|
| `tyoung_charcoal.glb` | the lump of charcoal (p.77) |
| `tyoung_set.glb` | two sitters with hands cupped on their knees; the hider kneels beside them and shows the charcoal; the guesser stands by (pp.76–77) |
| `tyoung_hide.glb` | the hider's hands are over one sitter's hands, leaving the charcoal there (p.77) |
| `tyoung_guess.glb` | the guesser points at one sitter: «ធ្យូងនៅលើអ្នកនេះ» (p.77) |

**Colour codes:** the hider has gold shorts, the guesser grey, the sitters blue. This is a colour code, not
clothing.

**Units and axes:** metres, Blender Z-up (the GLB export turns it to glTF Y-up). The sitters sit side by side at
x = 0, y = ±0.28, legs toward +x. The hider kneels at −y beside their legs (as in the book's picture); the guesser
stands at +x.

## What is ours, not the book's
- **The charcoal size:** ~3 cm.
- **The exact places** of the hider and the guesser: ours, from the picture.
- **The poses:** our reading of the book's text and picture.
- **The figures:** plain mannequins, posed but not rigged and not animated. Faces have no expressions, so the
  "reading faces" part of the game is not shown.

## Rebuild
`build/tyoung.py`, with the shared helpers in [`../lib/gm.py`](../lib/gm.py), builds everything with Blender (bpy):

```
python tyoung.py -- <out_dir> all       # glb | renders | all
```

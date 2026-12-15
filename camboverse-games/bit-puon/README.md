# ល្បែងបិទពួន Bit Puon: the base, the hiding places and the key moments in 3D

Hide and seek. One half hides; the other half waits at the base («ទី») with eyes shut, then searches while one
guards the base. A hider who is caught is out; a hider who gets to the base must shout «ចូលទី» to be safe.

**Source:** «ល្បែងប្រជាប្រិយខ្មែរ / Jeux populaires au Cambodge», Institut Bouddhique 1964, game 9, book pp.29–31
(the scan lacks pp.32–33, where a local variant ends). Full rules, with book pages: [`rules.md`](./rules.md). The book
is used to understand the game only; nothing from it is copied here.

![All the renders](previews/puon_sheet.jpg)

## Files (`glb/`)

| File | What it is |
|---|---|
| `puon_ground.glb` | the place: the base circle «ទី», three trees and two bushes |
| `puon_hide.glb` | the base half covers their eyes; the hiders run off, one already crouching behind a bush (p.30) |
| `puon_seek.glb` | one guards the base; three search; four hiders crouch behind the trees and the bush (p.30) |
| `puon_chase.glb` | two seekers chase a hider who runs for the base; the guard blocks (pp.30–31) |

**Colour codes:** the seekers' shorts are grey, the hiders' blue. This is a colour code, not clothing.

**Units and axes:** metres, Blender Z-up (the GLB export turns it to glTF Y-up). The base is a circle of radius
0.7 m at the origin; the trees and bushes stand 3–6 m away.

## What is ours, not the book's
- **The place:** the trees, bushes and base mark are simple shapes of our own. The book plays on moonlit nights; our
  renders use plain daylight so the poses can be seen.
- **The poses:** our reading of the book's text and picture.
- **The figures:** plain mannequins, posed but not rigged and not animated.

## Rebuild
`build/puon.py`, with the shared helpers in [`../lib/gm.py`](../lib/gm.py), builds everything with Blender (bpy):

```
python puon.py -- <out_dir> all       # glb | renders | all
```

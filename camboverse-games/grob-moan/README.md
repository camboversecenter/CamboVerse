# ល្បែងគ្របមាន់ Grob Moan: the covered chickens, the knock and the guess in 3D

"Cover the chicken" (in some places, "hide the chicken"). Each side hides one player under a sarong; the two crouch
face to face. The other side knocks, the "chicken" crows «កិកកិកែកឹត» in a disguised voice, and the side must guess
who it is. A right guess wins the chicken.

**Source:** «ល្បែងប្រជាប្រិយខ្មែរ / Jeux populaires au Cambodge», Institut Bouddhique 1964, game 8, book pp.26–28.
Full rules, with book pages: [`rules.md`](./rules.md). The book is used to understand the game only; nothing from it
is copied here.

![All the renders](previews/grob_sheet.jpg)

## Files (`glb/`)

| File | What it is |
|---|---|
| `grob_covered.glb` | one "chicken": a player crouching under a sarong, covered head to foot (p.26) |
| `grob_setup.glb` | the two covered chickens face to face; the girls' side and the boys' side stand behind them (p.26) |
| `grob_knock.glb` | a boy knocks on the girls' chicken to make it crow; two boys listen with a hand to the ear (p.27) |
| `grob_reveal.glb` | after the guess, a boy lifts the cover to show who it is; another boy points (p.27) |

**Colour codes:** the girls' shorts are blue, the boys' grey. The covers are one plain cloth colour, the same for
both chickens, so they give nothing away. This is a colour code, not clothing.

**Units and axes:** metres, Blender Z-up (the GLB export turns it to glTF Y-up). The two chickens crouch at
x = ±0.95 m facing each other; the sides stand at x = ±2.3 m.

## What is ours, not the book's
- **The cover:** a simple smooth shape of our own standing for the sarong or kroma, and its colour.
- **The poses:** our reading of the book's text and picture, including the hand-to-ear listening.
- **The figures:** plain mannequins, posed but not rigged and not animated. They are the same for boys and girls.
  A covered player is inside the cover in the GLB.

## Rebuild
`build/grob.py`, with the shared helpers in [`../lib/gm.py`](../lib/gm.py), builds everything with Blender (bpy):

```
python grob.py -- <out_dir> all       # glb | renders | all
```

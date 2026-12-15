# ល្បែងប្រដល់មាន់ Bradal Moan: the rooster, the hen and their handlers in 3D

"The cockfight game", played by people, not birds. A man plays the rooster and a woman the hen; they flap their
arms like wings and act out a fight to the handlers' song, without ever touching. The boldest bird wins.

**Source:** «ល្បែងប្រជាប្រិយខ្មែរ / Jeux populaires au Cambodge», Institut Bouddhique 1964, game 7, book pp.24–25.
Full rules, with book pages: [`rules.md`](./rules.md). The book is used to understand the game only; nothing from it
is copied here.

![All the renders](previews/moan_sheet.jpg)

## Files (`glb/`)

| File | What it is |
|---|---|
| `moan_start.glb` | the two birds back to back, each handler beside his or her bird (p.24) |
| `moan_match.glb` | the handlers clap «យើងបានគ្នាហើយ»; the birds flap and step in to face each other (p.25) |
| `moan_spar.glb` | the fight as a dance: arms raised like wings, one kick, no touching; the handlers sing (p.25) |
| `moan_drink.glb` | after the bout, each handler gives his or her bird a drink from a small bowl (p.25) |

**Colour codes:** the rooster's shorts are grey, the hen's blue, the handlers' gold. This is a colour code, not
clothing.

**Units and axes:** metres, Blender Z-up (the GLB export turns it to glTF Y-up). The birds meet at the origin along
the x axis.

## What is ours, not the book's
- **The poses:** our reading of the book's text and its picture, including the wing pose and the kick.
- **The bowl:** a plain shape of our own.
- **The figures:** plain mannequins, posed but not rigged and not animated. They are the same for men and women.

## Rebuild
`build/moan.py`, with the shared helpers in [`../lib/gm.py`](../lib/gm.py), builds everything with Blender (bpy):

```
python moan.py -- <out_dir> all       # glb | renders | all
```

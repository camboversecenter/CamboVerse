# ល្បែងគោះពញ្ញាក់ ឬ ទះពញ្ញាក់ Koh Panhak / Teah Panhak: the knocks and the clapping duel in 3D

Two body-percussion games, played sitting cross-legged on a mat. In គោះពញ្ញាក់ one player knocks five places in
turn (hands, cheeks, under the chin, belly, thighs). In ទះពញ្ញាក់ two players clap a set sequence, faster and
faster, until one misses the beat.

**Source:** «ល្បែងប្រជាប្រិយខ្មែរ / Jeux populaires au Cambodge», Institut Bouddhique 1964, game 11, book pp.44–46.
Full rules, with book pages: [`rules.md`](./rules.md). The book is used to understand the game only; nothing from it
is copied here.

![All the renders](previews/panhak_sheet.jpg)

## Files (`glb/`)

| File | What it is |
|---|---|
| `panhak_koh_salute.glb` | one player salutes the teacher or the Buddha with joined hands before starting (p.44) |
| `panhak_koh_stages.glb` | the five knocks side by side, in order: hands, cheeks, under the chin, belly, thighs (p.44) |
| `panhak_teah_join.glb` | two players face to face join all four hands (done only at the start) (p.45) |
| `panhak_teah_thighs.glb` | both slap their own thighs (p.45) |
| `panhak_teah_left.glb` | the two left hands clap together, across (p.45) |
| `panhak_teah_right.glb` | the two right hands clap together (p.45) |

**Colour codes:** player A's shorts are grey, player B's blue. This is a colour code, not clothing.

**Units and axes:** metres, Blender Z-up (the GLB export turns it to glTF Y-up). The players sit on a mat at the
origin, 0.95 m hip to hip.

## What is ours, not the book's
- **Where each knock lands:** our reading of the book's text.
- **The mat:** a plain shape of our own, from the book's picture.
- **The figures:** plain mannequins, posed but not rigged and not animated.

## Rebuild
`build/panhak.py`, with the shared helpers in [`../lib/gm.py`](../lib/gm.py), builds everything with Blender (bpy):

```
python panhak.py -- <out_dir> all       # glb | renders | all
```

# ល្បែងកូនគោល Kon Kol: hooked sticks, a wooden ball and the «កែ» start in 3D

Two sides strike a light wooden ball with hooked sticks, each trying to drive it over its own goal line. Every round
starts at the middle line, where two players cross sticks three times, calling «កែ». At night the ball holds an
ember and glows.

**Source:** «ល្បែងប្រជាប្រិយខ្មែរ / Jeux populaires au Cambodge», Institut Bouddhique 1964, game 15, book pp.60–63.
Full rules, with book pages: [`rules.md`](./rules.md). The book is used to understand the game only; nothing from it
is copied here.

![All the renders](previews/kol_sheet.jpg)

## Files (`glb/`)

| File | What it is |
|---|---|
| `kol_gear.glb` | two hooked sticks, the day ball (wood) and the night ball (ember, glowing) (p.60) |
| `kol_kae.glb` | the start: two players cross sticks overhead at the middle line, ball in the middle (pp.61–62) |
| `kol_strike.glb` | after the third «កែ», both bend to strike the ball (p.62) |
| `kol_drive.glb` | a grey player drives the ball toward the +x goal line; others run after it (pp.62–63) |

**Colour codes:** side A has grey shorts and drives toward +x; side B has blue shorts and drives toward −x. This is
a colour code, not clothing.

**Units and axes:** metres, Blender Z-up (the GLB export turns it to glTF Y-up). The field runs along x: the middle
line is at x = 0 and the goal lines at x = ±12.

## What is ours, not the book's
- **The field size:** the book gives no size; 24 m between the goals and 10 m wide are ours.
- **The stick and ball sizes:** the stick is ~1 m with a small hook; the ball is ~10 cm across.
- **Which side goes which way:** ours.
- **The poses:** our reading of the book's text and pictures.
- **The figures:** plain mannequins, posed but not rigged and not animated.

## Rebuild
`build/kol.py`, with the shared helpers in [`../lib/gm.py`](../lib/gm.py), builds everything with Blender (bpy):

```
python kol.py -- <out_dir> all       # glb | renders | all
```

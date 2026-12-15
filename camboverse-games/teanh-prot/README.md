# ល្បែងទាញព្រ័ត្រ Teanh Prot (tug of war): the rope, the gong and the key moments in 3D

Tug of war at Khmer New Year, men against women, with a 20 m hide rope. A man at the middle beats a gong and calls
«យក្សអរ!!». The pullers answer «ហ៊ឺយ!» three times and pull. The women's side has at least two more players than the
men's.

**Source:** «ល្បែងប្រជាប្រិយខ្មែរ / Jeux populaires au Cambodge», Institut Bouddhique 1964, game 14, book pp.56–59.
Full rules, with book pages: [`rules.md`](./rules.md). The book is used to understand the game only; nothing from it
is copied here.

![All the renders](previews/tug_sheet.jpg)

## Files (`glb/`)

| File | What it is |
|---|---|
| `tug_rope.glb` | the rope (ខ្សែព្រ័ត្រ), 20 m, twisted hide (p.57) |
| `tug_gong.glb` | a gong (គងម៉ង់) on a small wooden frame, with its beater (p.57) |
| `tug_overview.glb` | the whole pull: 8 men (grey) against 10 women (blue), the gong-beater at the middle (p.57–58) |
| `tug_ready.glb` | ready, before «យក្សអរ!!»: everyone holds the rope, standing (p.58) |
| `tug_pull.glb` | the pull: both sides lean back hard; the rope has moved toward the men's side (p.58) |

**Colour codes:** the men's shorts are grey, the women's blue, the gong-beater's gold. This is a colour code, not
clothing.

**Units and axes:** metres, Blender Z-up (the GLB export turns it to glTF Y-up). The middle of the rope is at the
origin, and the rope runs along x.

## What is ours, not the book's
- **The gong and its frame:** the book only says "a drum, a gong or a cymbal-gong". The frame is our own design.
- **The centre mark:** the book does not say how a win is judged. The mark on the ground is ours.
- **The figures:** plain mannequins, all the same size, posed but not rigged and not animated. The book puts the
  biggest, strongest players at the ends and the middle; our figures don't show size.
- **The spacing:** 0.72 m between the men, 0.62 m between the women.

## Rebuild
`build/tug.py`, with the shared helpers in [`../lib/gm.py`](../lib/gm.py), builds everything with Blender (bpy):

```
python tug.py -- <out_dir> all       # glb | renders | all
```

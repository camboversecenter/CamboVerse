# ល្បែងឈូង Chhoung: the cloth ball, the two rows and the key moments in 3D

Men and women stand in two rows facing each other and throw the «ឈូង», a kroma knotted into a ball with a tail.
In one way of playing, whoever is hit sings and dances the ball back; in the other, whoever is hit is captured by the
other side until a teammate's hit frees him.

**Source:** «ល្បែងប្រជាប្រិយខ្មែរ / Jeux populaires au Cambodge», Institut Bouddhique 1964, game 2, book pp.5–9.
Full rules, with book pages: [`rules.md`](./rules.md). The book is used to understand the game only; nothing from it
is copied here.

![All the renders](previews/chhoung_sheet.jpg)

## Files (`glb/`)

| File | What it is |
|---|---|
| `chhoung_ball.glb` | the chhoung: a kroma knotted into a ball about 13 cm across, with two tail ends (p.5) |
| `chhoung_overview.glb` | the men's row and the women's row, 10 a side, 9 m apart; a throw arc between them (p.5–6) |
| `chhoung_throw.glb` | a man throws the chhoung overarm at a player on the other side (p.6) |
| `chhoung_catch.glb` | a woman reaches up to catch it; a drop or a miss is ស្អុយ (p.6) |
| `chhoung_dance.glb` | way 1: the player who was hit carries the chhoung across, singing and dancing, with a dancer behind (p.6–7) |
| `chhoung_prisoner.glb` | way 2: a captured man stands with the women's side between two guards (p.7–8) |

**Colour codes:** the men's shorts are grey, the women's blue. This is a colour code, not clothing. The captive keeps
his grey.

**Units and axes:** metres, Blender Z-up (the GLB export turns it to glTF Y-up). The men's row stands at x = −4.5 m
facing +x, the women's row at x = +4.5 m facing −x; 0.85 m between players.

## What is ours, not the book's
- **Sizes:** the gap (9 m, inside the book's 8–10 m), the spacing in a row, the ball's size and the kroma's
  blue-and-white checks (a simple procedural pattern, not a real kroma design).
- **The figures:** plain mannequins, posed but not rigged and not animated. They are the same for men and women.
- **The poses and the guards:** our reading of the book's text. The book does not say how captives are held.

## Rebuild
`build/chhoung.py`, with the shared helpers in [`../lib/gm.py`](../lib/gm.py), builds everything with Blender (bpy):

```
python chhoung.py -- <out_dir> all       # glb | renders | all
```

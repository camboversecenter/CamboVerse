# ល្បែងបាយខុំ Bay Khom: a 10-hole seed-sowing board game in 3D

Two players sit face to face over a board of 10 holes in two rows, with 42 seeds. In turn, each lifts the seeds of a
hole and sows them one by one into the holes that follow. When the last seed falls before an empty hole, the player
pats it and "eats" the seeds of the hole after. A player who cannot fill his holes loses, and must blow 21 seeds out
of a hole as a forfeit.

**Source:** «ល្បែងប្រជាប្រិយខ្មែរ / Jeux populaires au Cambodge», Institut Bouddhique 1964, game 18, book pp.69–72.
Full rules, with book pages: [`rules.md`](./rules.md). The book is used to understand the game only; nothing from it
is copied here.

![All the renders](previews/baykhom_sheet.jpg)

## Files (`glb/`)

| File | What it is |
|---|---|
| `baykhom_board.glb` | the carved oval board with 10 holes and the starting 42 seeds: 5 in each head hole, 4 in the others (pp.69–70) |
| `baykhom_sow.glb` | the grey player drops seeds one by one; a seed is falling into the next hole (pp.70–71) |
| `baykhom_capture.glb` | the grey player pats an empty hole and lifts the seeds after it; his eaten seeds lie in front of him (p.71) |
| `baykhom_blow.glb` | the forfeit: the loser bends down to blow 21 seeds out of one hole (p.71) |

**Board layout:** the board lies along x. Each player's row is the one nearest him, and each row's head hole (wider)
is at that player's right hand: the grey player's row is at −y with its head hole at +x; the blue player's row is at
+y with its head hole at −x.

**Colour codes:** the players have grey and blue shorts. This is a colour code, not clothing.

**Units and axes:** metres, Blender Z-up (the GLB export turns it to glTF Y-up). The board is ~64 × 31 cm and 5 cm
thick; the holes are 3–4 cm deep, as the book says. Seeds are ~1.6 cm long.

## What is ours, not the book's
- **The board:** the book allows pits in the ground, bowls or a carved plank; we made the carved plank. Its outline and
  size are ours.
- **The seeds:** simple tamarind-seed shapes, placed at random in each hole.
- **The poses:** kneeling, our reading of the book's text and picture.
- **The figures:** plain mannequins, posed but not rigged and not animated.

## Rebuild
`build/baykhom.py`, with the shared helpers in [`../lib/gm.py`](../lib/gm.py), builds everything with Blender (bpy):

```
python baykhom.py -- <out_dir> all       # glb | renders | all
```

# ល្បែងចត្រង្គ Chatrang (Ouk): Khmer chess in 3D

Khmer chess, also called ល្បែងអុក and ល្បែងឈើត្រង់. 32 turned and carved pieces on a plain 64-square board: the ខុន,
នាង, គោល, សេះ, ទូក and the flat ត្រី (fish). The fish start on the third rank, the នាង and ខុន may jump on their first
move, a fish that reaches the enemy's fish rank is turned upside down and moves like the នាង, and the game ends when
a ខុន is killed, or by the move-counting rule.

**Source:** «ល្បែងប្រជាប្រិយខ្មែរ / Jeux populaires au Cambodge», Institut Bouddhique 1964, game 22, book pp.84–104.
Book pp.88–89 and p.100 are missing from the scan. Full rules, with book pages: [`rules.md`](./rules.md). The book is
used to understand the game only; nothing from it is copied here.

![All the renders](previews/ouk_sheet.jpg)

## Files (`glb/`)

| File | What it is |
|---|---|
| `ouk_pieces.glb` | the six kinds of piece in both colours: ខុន, នាង, គោល, សេះ, ទូក, ត្រី, and one ត្រីបក laid upside down (pp.85–87, 92) |
| `ouk_start.glb` | the board with all 32 pieces at the start (p.94) |
| `ouk_opening.glb` | the book's opening: fish forward, then the នាង's and ខុន's first-move jumps (pp.93–94) |
| `ouk_ouk.glb` | two players at the board; the ivory ទូក checks the horn ខុន along the rank: «អុក» (p.97); a promoted fish lies upside down |

**Colours:** one side ivory, the other horn, as the book suggests (p.85). The players' shorts (grey, blue) are a
colour code, not clothing.

**Board layout:** the board lies on the ground at the origin, squares 4.5 cm. The ivory side is at −x and plays toward
+x; the horn side at +x. Files a–h run from +y to −y as the ivory player sees them. Square (file f, rank r) is at
x = (r − 3.5) × 0.045, y = (3.5 − f) × 0.045.

**Units and axes:** metres, Blender Z-up (the GLB export turns it to glTF Y-up). The ខុន is ~7.8 cm tall; a ត្រី is
~3 cm across.

## What is ours, not the book's
- **The piece shapes:** simple turned profiles after the drawings on p.87; the horse is a simple carved block form.
- **The board size:** the book says any size; ours is 36 cm of squares plus a rim.
- **Which colour sits where:** ours.
- **The check position in `ouk_ouk.glb`:** ours, made to show «អុក».
- **The players:** the book has no picture of players; their kneeling poses are ours. Plain mannequins, posed but
  not rigged and not animated.

## Rebuild
`build/ouk.py`, with the shared helpers in [`../lib/gm.py`](../lib/gm.py), builds everything with Blender (bpy):

```
python ouk.py -- <out_dir> all       # glb | renders | all
```

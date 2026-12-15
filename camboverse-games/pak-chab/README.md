# ល្បែងប៉ក់ចាប Pak Chab: hide, guess, toss and catch pebbles in 3D

Two players kneel face to face with 5 pebbles each. They hide some pebbles in one hand behind their backs and guess
the total; whoever guesses right takes all the pebbles. Then they take turns tossing the pebbles up, catching them on
the back of the hand, tossing again and catching them in the palm. A player who ends up owing 10 pebbles has lost a
round and has his knee knocked.

**Source:** «ល្បែងប្រជាប្រិយខ្មែរ / Jeux populaires au Cambodge», Institut Bouddhique 1964, game 21, book pp.79–83.
Full rules, with book pages: [`rules.md`](./rules.md). The book is used to understand the game only; nothing from it
is copied here.

![All the renders](previews/pak_sheet.jpg)

## Files (`glb/`)

| File | What it is |
|---|---|
| `pak_pebbles.glb` | 5 pebbles (p.79) |
| `pak_hide.glb` | stage 1 – លាក់: hands behind the back; player 2 brings his closed hand forward (p.80) |
| `pak_guess.glb` | stage 2 – ទាយ: both open their hands: 2 + 3 = 5 (pp.80–81) |
| `pak_toss.glb` | stage 3 – ប៉ក់: 10 pebbles in the air above player 1's hand (p.81) |
| `pak_catch.glb` | 4 pebbles caught on the hand, the rest on the ground (pp.81–82) |
| `pak_knock.glb` | the forfeit: player 1 knocks player 2's knee with his knuckles (p.83) |

**Colour codes:** player 1 has grey shorts, player 2 blue. This is a colour code, not clothing.

**Units and axes:** metres, Blender Z-up (the GLB export turns it to glTF Y-up). The players kneel at x = ±0.5,
facing each other along x. Pebbles are ~2 cm.

## What is ours, not the book's
- **The pebble size and shapes:** ours.
- **The hands:** the mannequin hands are simple paddles that cannot turn palm-down, so "on the back of the hand" is
  shown only by the pebbles resting on top of the hand.
- **The poses:** sitting back on the heels, as in the book's picture.
- **The figures:** plain mannequins, posed but not rigged and not animated.

## Rebuild
`build/pak.py`, with the shared helpers in [`../lib/gm.py`](../lib/gm.py), builds everything with Blender (bpy):

```
python pak.py -- <out_dir> all       # glb | renders | all
```

# ល្បែងឱបត្រឡាច ឬ បេះឪឡឹក Aob Trolach / Beh Ovloek: the gourd chain, the buyer and the key moments in 3D

"Hug the gourd" or "pick the watermelon". Children sit in a chain, the first hugging a post and each hugging the
one in front. A buyer knocks on each head asking «ខ្ចីឬទុំ?» ("unripe or ripe?"), then pulls the ripe one off the
end, while the chain holds tight.

**Source:** «ល្បែងប្រជាប្រិយខ្មែរ / Jeux populaires au Cambodge», Institut Bouddhique 1964, game 6, book pp.21–23.
Full rules, with book pages: [`rules.md`](./rules.md). The book is used to understand the game only; nothing from it
is copied here.

![All the renders](previews/aob_sheet.jpg)

## Files (`glb/`)

| File | What it is |
|---|---|
| `aob_gourds.glb` | the post and the chain alone: 6 gourds, the first hugging the post, each hugging the one in front (p.22) |
| `aob_chain.glb` | the chain, with the owner and the buyer bargaining beside it (p.22) |
| `aob_knock.glb` | the buyer knocks on a head and asks «ខ្ចីឬទុំ?» (pp.22–23) |
| `aob_pick.glb` | the buyer pulls the ripe one off the end; two already picked sit on the pile (p.23) |

**Colour codes:** the gourds' shorts are blue, the buyer's grey, the owner's gold. This is a colour code, not
clothing.

**Units and axes:** metres, Blender Z-up (the GLB export turns it to glTF Y-up). The post stands at the origin; the
chain runs along −x, 0.42 m between children.

## What is ours, not the book's
- **The post:** a plain wooden post, 2.4 m; the book says a tree, a house post or anything firm.
- **The number of gourds** (6) and the spacing.
- **The figures:** plain mannequins, posed but not rigged and not animated. Bodies overlap a little where the
  children hug.

## Rebuild
`build/aob.py`, with the shared helpers in [`../lib/gm.py`](../lib/gm.py), builds everything with Blender (bpy):

```
python aob.py -- <out_dir> all       # glb | renders | all
```

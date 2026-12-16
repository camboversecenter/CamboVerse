# ល្បែងឱបត្រឡាច ឬ បេះឪឡឹក Aob Trolach (Beh Ovloek): developer spec

A pulling game: children hug a post and each other in a chain ("gourds"); a buyer bargains with the owner, knocks on each head asking «ខ្ចីឬទុំ?», then tries to pull the ripe one off the end.

Source: rules.md (book pp.21–23). This spec reorders the rules for developers; rules.md is the reference.

## At a glance

| Item | Value |
|---|---|
| Type | group: 1 buyer pulling against a chain, with 1 owner |
| Players | min: the book does not say (ours (suggested default): 4 = owner + buyer + 2 gourds); max: "as many as they like" (p.22); typical: the book does not say |
| Teams / roles | 1 owner (ម្ចាស់ត្រឡាច ឬ ឪឡឹក), 1 buyer (អ្នកទិញ), all others are gourds or watermelons (p.22) |
| Place | a clean place with a tree, house post or anything firm enough to hug (p.22); size: the book does not say |
| Equipment | a firm anchor to hug: a tree, a house post or anything firm (p.22) |
| Typical length | the book does not say; they play until they stop (p.23) |
| When played | moonlit nights, no festival needed (p.21) |

## Equipment and field

| Item | Size / count | GLB |
|---|---|---|
| Anchor: a tree, a house post, or anything firm enough to hug (p.22) | 1. Ours (suggested default): a plain wooden post 2.4 m tall | `glb/aob_gourds.glb` |
| The chain of gourds behind the anchor (p.22) | all players but the owner and buyer. Ours (suggested default): 6 gourds, 0.42 m apart | `glb/aob_gourds.glb` |
| The pile, where picked gourds go (p.23) | 1 | `glb/aob_pick.glb` |

## Roles

- **Owner (ម្ចាស់ត្រឡាច ឬ ឪឡឹក)**: one player (p.22). Walks up and down beside the gourds, bargains with the buyer, then lets the buyer pick as he likes (p.22).
- **Buyer (អ្នកទិញ)**: one player (p.22). Asks the price and bargains, knocks on heads, and pulls the ripe one off the end (p.22–23).
- **Gourds / watermelons**: all the others (p.22). Hug in a chain; answer the knock; hold tight (p.22–23).
- **Child 1**: the gourd hugging the anchor with both arms and both legs (p.22).

How the first owner and buyer are chosen: the book does not say.

## Setup

1. Boys and girls agree to play, as many as they like (p.22).
2. Choose one owner and one buyer; all the others are gourds (p.22). Method: the book does not say; ours (suggested default): random.
3. Build the chain on a clean place behind the anchor (p.22):
   1. Child 1 hugs the tree or post with both arms and both legs.
   2. Child 2 sits behind and hugs child 1 round the waist, with both legs over child 1's thighs.
   3. Child 3 puts his arms round child 2's waist in the same way, and so on, until every gourd is in the chain.

## Play loop

State names are ours.

1. **MARKET** — the owner walks up and down beside the gourds. The buyer comes and asks the price, as in real buying. They bargain (p.22). The book gives no fixed words for the bargain. → once they agree, the owner lets the buyer pick as he likes → KNOCK.
2. **KNOCK** — the buyer goes along the chain from the post outward, knocking on each head and asking **«ខ្ចីឬទុំ?»** ("unripe or ripe?") (p.22–23).
   - Each gourd answers **«ខ្ចី»** ("unripe"), until the last one at the end of the chain, who answers **«ទុំ»** ("ripe").
   → PICK.
3. **PICK** — the buyer pulls the ripe one at the end with all his strength; the chain holds tight from the end back to the post (p.23).
   - The end gourd comes off → it goes on the pile (p.23). Sometimes 2, 3 or 4 come off at once, depending on how firmly the one at the post holds on (p.23); all go on the pile. → KNOCK or PICK again while gourds remain (see Open questions).
   - The buyer cannot pick (not strong enough) → they play again another time (p.23). → SWAP (ours (suggested default)).
   - All gourds picked → SWAP.
4. **SWAP** — the owner and the buyer become gourds, and the first huggers become the owner and the buyer (p.23). → SETUP step 3.
5. They play like this until they stop (p.23).

Calls, exactly as in rules.md:
- «ខ្ចីឬទុំ?» ("unripe or ripe?") — the buyer, at each knock.
- «ខ្ចី» ("unripe") — each gourd that is not the last.
- «ទុំ» ("ripe") — the last gourd at the end.

## Legal and illegal actions

- The buyer may pick only after the bargain is agreed (p.22).
- The buyer picks the ripe one at the end (p.23).
- Gourds may hold as tight as they can (p.23).
- The buyer may pick one at a time until all are picked (p.23).
- No fouls are in the book.

## Scoring, winning and end of game

- The book keeps no score. A round ends when all gourds are picked, or when the buyer cannot pick (p.23).
- Ours (suggested default, from rules.md's app notes): count how many gourds the buyer picks within a time limit.
- The game ends when the players stop (p.23).

## Forfeit / penalty for the loser

The book does not say. If the buyer cannot pick, they play again another time (p.23).

## Parameters

| Name | Default | Allowed range | Source |
|---|---|---|---|
| Owners | 1 | 1 | book p.22 |
| Buyers | 1 | 1 | book p.22 |
| Gourds | 6 | 2 or more ("as many as they like") | book p.22; default 6 is ours (suggested default), README |
| Gourds off per pull | 1 | 1–4 | book p.23 |
| Chain spacing | 0.42 m | the book does not say | ours (suggested default), README |
| Anchor (post) height | 2.4 m | the book does not say | ours (suggested default), README |
| Pick time limit | 60 s | the book does not say | ours (suggested default) |
| Pull attempts before "cannot pick" | 3 | the book does not say | ours (suggested default) |

## Edge cases

- **Buyer not strong enough**: play again another time (p.23).
- **Several come off at once**: allowed; 2, 3 or 4 may come off, depending on the grip at the post (p.23).
- **Child 1 lets go of the post**: the book does not say. Ours (suggested default): the whole chain counts as picked.
- **A player leaving**: the book does not say.
- **Bargain never agreed**: the book does not say. Ours (suggested default): a price is set automatically after a time limit.

## Open questions

1. After the end gourd is picked, does the buyer knock again down the chain (so the new last one answers «ទុំ»), or just pull the next?
2. "The first huggers become the owner and the buyer" (p.23): which two players? Ours (suggested default): child 1 (owner) and child 2 (buyer).
3. If the buyer cannot pick, does the round end, and do roles still swap? "They play again another time" is unclear.
4. What the bargain is about (a price), and whether it changes play. The book gives no words for it.
5. When 2–4 come off together, do they come from the end only (the end part of the chain)?
6. Minimum players and the pile's place are not in the book.

## 3D assets

| File | What it shows |
|---|---|
| `glb/aob_gourds.glb` | the post and the chain alone: 6 gourds, the first hugging the post, each hugging the one in front (p.22) |
| `glb/aob_chain.glb` | the chain, with the owner and the buyer bargaining beside it (p.22) |
| `glb/aob_knock.glb` | the buyer knocks on a head and asks «ខ្ចីឬទុំ?» (pp.22–23) |
| `glb/aob_pick.glb` | the buyer pulls the ripe one off the end; two already picked sit on the pile (p.23) |

Colour code (README): shorts blue = gourds, grey = buyer, gold = owner. Units metres; the post stands at the origin; the chain runs along −x. Figures are posed, not rigged or animated.

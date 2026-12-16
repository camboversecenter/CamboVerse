# ល្បែងលាក់កន្សែង Leak Kansaeng: developer spec

A circle game: players sit in a circle without looking back while a runner drops a twisted towel (the កន្សែង) behind one of them; if that player notices, he grabs it and chases the runner, who is safe only once he sits in the empty place.

Source: rules.md (book pp.18–20). This spec reorders the rules for developers; rules.md is the reference.

## At a glance

| Item | Value |
|---|---|
| Type | group circle |
| Players | min: 6–7; max: no limit ("or more"); typical: 6–7 (p.18) |
| Teams / roles | 1 runner; all others are sitters (p.18) |
| Place | a clean place free of dirt (p.18); circle size: "a big circle" (p.18), metres not given (README: radius 1.45 m, ours) |
| Equipment | 1 towel or kroma (ក្រមា), twisted tight and firm: the kansaeng (កន្សែង) (p.18) |
| Typical length | the book does not say; they play until they stop (p.20) |
| When played | moonlit nights at New Year, or other free times (p.18) |

## Equipment and field

| Item | Size / count | GLB |
|---|---|---|
| The kansaeng (កន្សែង): a towel or kroma twisted tight and firm (p.18) | 1. Size: the book does not say. Ours (suggested default): about 0.45 m, with a knot | `glb/leak_kroma.glb` |
| The circle of sitters, hands forward on the knees (p.18) | all players but the runner. Ours (suggested default): radius 1.45 m | `glb/leak_circle.glb` |

## Roles

- **Runner**: one player who gets up and runs fast round the outside of the circle, behind the sitters, tricking them so no one knows where the kansaeng was put (p.18). Drops the kansaeng behind a careless sitter (p.19). How the first runner is chosen: the book does not say.
- **Sitters**: sit in the circle with both hands forward on their knees (p.18). Must not look back or feel behind them (p.19). The one with the kansaeng behind him may grab it and chase the runner (p.19–20).
- **Chaser** (our word): the sitter who grabbed the kansaeng (p.20).

## Setup

1. 6–7 or more players (p.18).
2. Twist a towel or kroma tight and firm: the kansaeng (p.18).
3. Agree the punishment for looking back or feeling behind, before play (p.19). Book examples: not allowed a turn as runner, or must sit with eyes closed.
4. Everyone sits in a big circle on a clean place, both hands forward on the knees (p.18).
5. One player is the runner and gets up with the kansaeng (p.18). Ours (suggested default): random.

## Play loop

State names are ours. The book gives no calls or songs for this game.

1. **RUN** — the runner runs round the outside of the circle 2–3 times, watching for a sitter who is not careful (p.19). → DROP.
2. **DROP** — the runner quietly puts the kansaeng behind that sitter and keeps running round, to come back to where it lies (p.19). → WAIT.
3. **WAIT** — race between the sitter noticing and the runner coming back round.
   - The runner reaches the kansaeng first and picks it up: **the runner wins** and may hit the sitter who had it behind him (p.19). The runner takes the kansaeng and hides it again (p.19). → RUN.
   - The sitter notices and grabs it before the runner comes back: **the sitter wins** (p.19–20). → CHASE.
4. **CHASE** — the sitter gets up and chases the runner with the kansaeng, to hit him (p.20). The runner runs for the sitter's empty place.
   - The runner reaches the empty place and sits down first: he cannot be hit (p.20).
   - The chaser hits the runner first: the book does not say what follows (see Open questions).
   → SWAP.
5. **SWAP** — the one now holding the kansaeng becomes the new runner; the old runner stays in the place in the circle where the chaser sat (p.20). → RUN.
6. They play like this until they stop (p.20).

## Legal and illegal actions

- The runner may run, trick, and choose anyone to drop behind (p.18–19).
- The runner must drop the kansaeng quietly behind a sitter (p.19).
- Sitters keep both hands forward on their knees (p.18).
- **Foul (sitters)**: looking back, or reaching a hand or feeling behind (p.19). On a foul, the runner can punish the player with the punishment agreed beforehand, e.g. no turn as runner, or sitting with eyes closed (p.19).
- The runner is safe from being hit once he has sat in the empty place (p.20).

## Scoring, winning and end of game

- No score in the book. Each drop has a winner: the runner (if he picks the kansaeng up again first) or the sitter (if he grabs it first) (p.19–20).
- The game ends when the players stop (p.20). Ours (suggested default): a set number of drops or a time limit.

## Forfeit / penalty for the loser

- A sitter who did not notice the kansaeng may be hit by the runner (p.19).
- A runner caught before reaching the empty place is hit by the chaser (p.20).
- A sitter who looks back or feels behind gets the agreed punishment: e.g. may not take a turn as the runner, or must sit with eyes closed (p.19).
- How hard or how many times to hit: the book does not say. Ours (suggested default): one light tap.

## Parameters

| Name | Default | Allowed range | Source |
|---|---|---|---|
| Players | 7 | 6–7 or more | book p.18 |
| Runners | 1 | 1 | book p.18 |
| Laps before the drop | 2 | 2–3 | book p.19 |
| Kansaeng count | 1 | 1 | book p.18 |
| Kansaeng length | 0.45 m | the book does not say | ours (suggested default), README |
| Circle radius | 1.45 m | the book does not say ("a big circle") | ours (suggested default), README |
| Hits on a loser | 1 | the book does not say | ours (suggested default) |
| Sitter "feel" window | 1 lap of the runner | the book does not say | ours (suggested default), from p.19 "before the runner comes back" |
| Look-back punishment | eyes closed for next round | no runner turn, or eyes closed (book examples) | book p.19 (default choice ours (suggested default)) |

## Edge cases

- **A player never gets to be runner**: the book notes some never get a turn because the kansaeng is always put behind them and they never notice (p.20). No fix is given; ours (suggested default): none needed.
- **Runner hit during the chase**: the book does not say if anything changes beyond the hit. Ours (suggested default): the chaser still becomes the new runner and the old runner takes the empty place.
- **Runner does not reach the kansaeng and the sitter does not notice for a long time**: the book does not say. Ours (suggested default): the runner may pick it up any time he passes.
- **Disputes on looking back**: the runner decides (the runner "can punish", p.19).
- **A player leaving**: the book does not say.

## Open questions

1. What happens when the chaser hits the runner before he sits? The book only says the runner "cannot be hit" if he sits first.
2. Must the runner run the 2–3 laps before every drop, or only the first time?
3. Can the runner drop the kansaeng and then pick it up without a winner (fake drop)?
4. In the "runner wins" case the book says the runner "takes it and hides it again" (p.19), so this spec keeps the same runner. Please confirm.
5. "Players: 6–7 or more": does this count include the runner?
6. How the first runner is chosen.
7. How hard, where, and how many times the hit is.

## 3D assets

| File | What it shows |
|---|---|
| `glb/leak_kroma.glb` | the kansaeng: a kroma twisted tight with a knot, about 45 cm, red-and-white checks (p.18) |
| `glb/leak_circle.glb` | 7 players sit in a circle, hands on their knees; the runner goes round outside with the kroma (p.18) |
| `glb/leak_drop.glb` | the runner bends and drops the kroma quietly behind one player (p.19) |
| `glb/leak_grab.glb` | that player feels it, grabs it and gets up, while the runner is still on the far side (p.19–20) |
| `glb/leak_chase.glb` | the player chases the runner with the kroma raised; the runner heads for the empty place (p.20) |

Colour code (README): shorts red-brown = runner, blue = circle. Units metres; circle centred on the origin. Figures are posed, not rigged or animated.

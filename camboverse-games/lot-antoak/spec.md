# ល្បែងលោតអន្ទាក់ Lot Antoak: developer spec

A team jumping game: one side sits in a ring joining fingertips into a "hand trap" (អន្ទាក់ដៃ); the other side tries to jump into the ring and back out without a sitter's hand touching a foot.

Source: rules.md (book pp.14–17). This spec reorders the rules for developers; rules.md is the reference.

## At a glance

| Item | Value |
|---|---|
| Type | team (2 equal sides): trap side vs jumpers |
| Players | min: 8 (4 a side); max: no limit ("or more"); typical: 4 or 6 a side (p.14) |
| Teams / roles | side 1: the trap (sitters); side 2: the jumpers (p.15) |
| Place | the book does not say indoor or outdoor; played on moonlit nights (p.14). Ring size: the book does not say (README: sitters at 1.15 m radius, ours) |
| Equipment | none; the trap is made of joined hands |
| Typical length | the book does not say; they play until they stop (p.17) |
| When played | moonlit nights at the New Year, or other free times (p.14) |

## Equipment and field

| Item | Size / count | GLB |
|---|---|---|
| The hand trap (អន្ទាក់ដៃ): sitters in a ring, joined fingertips (p.15) | 1 ring of all side-1 players. Spacing: "so a jumper can pass between them, or so each can hold hands on both sides" (p.15). Ours (suggested default): sitter radius 1.15 m, joined hands at 0.75 m radius, 0.30 m high | `glb/lot_ring.glb` |
| Gaps: the joined-hand links between neighbours | one per pair of neighbours (= number of sitters) | `glb/lot_ring.glb` |

## Roles

- **Sitters (side 1, the trap)**: sit in a ring facing each other, joining fingertips with both neighbours (p.15). They keep the trap ready and lift their hands fast to block the way or to touch a jumper's foot (p.15–16).
- **Jumpers (side 2)**: stand round the ring (p.15). They walk round to make the sitters lose track, or pretend to go far away, then run back and jump in (p.15). They jump in, stand astride the hands, then jump out (p.16–17).
- **Lead jumper** (our word): the jumper who first gets in (or out) cleanly; the others follow him (p.16).

How sides are chosen, and which side traps first: the book does not say.

## Setup

1. Make two equal sides, 4 or 6 players each, or more (p.14).
2. Pick which side is the trap first. The book does not say how; ours (suggested default): random.
3. Side 1 sits in a ring facing inward, spaced so a jumper can pass between them, and joins fingertips with both neighbours (p.15).
4. Side 2 stands round the outside of the ring (p.15).

## Play loop

State names are ours. The book gives no calls or songs for this game.

1. **CIRCLE** — jumpers walk round and round the trap, or pretend to go far away and run back (p.15). Sitters keep the trap ready and may lift their joined hands to block or to touch a foot (p.15–16). → a jumper jumps in.
2. **JUMP IN** — one jumper at a time jumps over joined hands into the ring (p.16–17).
   - A sitter's hand touches his foot → FAULT.
   - Two jumpers jump at the same moment → FAULT (p.17).
   - Clean → the others all jump in after him, one at a time (p.16). Each may be touched → FAULT. → ASTRIDE when all are in.
3. **ASTRIDE** — those inside stand astride the hand trap: one foot inside, one foot outside (p.16).
4. **JUMP OUT** — they jump out again, one at a time (p.16–17). Each must go out through the same gap he came in through cleanly (p.16–17).
   - Touched → FAULT. Wrong gap → FAULT. Two at once → FAULT.
   - If one gets out cleanly without touching the sitters' hands, they all follow him out (p.16). → when all are out, see Open questions (the book does not say if the side swaps; ours (suggested default): the jumpers score and go round again → CIRCLE).
5. **FAULT** — the jumper loses and the trap side wins. The winners get up and become the jumpers; the losers sit down and make the trap (p.16). → SETUP step 3 with sides swapped.
6. They change sides and play on like this until they stop (p.17).

## Legal and illegal actions

- Jumpers may walk round, feint, pretend to leave and run back (p.15).
- Sitters may lift their joined hands fast to block or to touch a jumper's foot (p.15–16).
- **Fouls by a jumper** (any one loses for the jumpers' side, and the sides swap, p.16–17):
  - a sitter's hand touches the jumper's foot;
  - going in or out through a gap other than the one he came through cleanly;
  - two jumping in or out at the same moment.
- Whether a sitter may let go of a neighbour's fingertips: the book does not say. Ours (suggested default): no; hands stay joined.

## Scoring, winning and end of game

- The book keeps no score. A touch, wrong gap or double jump makes the trap side win that turn, and the sides swap (p.16–17).
- Play goes on until the players stop (p.17).
- Ours (suggested default, from rules.md's app notes): 1 point per jumper who gets in and back out cleanly; the game ends after a set number of swaps.

## Forfeit / penalty for the loser

The losing jumpers sit down and become the trap (p.16). No other penalty: the book does not say.

## Parameters

| Name | Default | Allowed range | Source |
|---|---|---|---|
| Sides | 2 | 2 | book p.14 |
| Players per side | 6 | 4, 6 or more; sides equal | book p.14 (default 6 is ours (suggested default), as in README) |
| Jumpers per jump | 1 | 1 | book p.17 |
| Gaps | = sitters | = sitters | ours (suggested default), from the ring layout p.15 |
| Sitter ring radius | 1.15 m | the book does not say | ours (suggested default), README |
| Joined-hands radius | 0.75 m | the book does not say | ours (suggested default), README |
| Hands height (rest) | 0.30 m | the book does not say | ours (suggested default), README |
| Sitter lift reaction window | 0.4 s | the book does not say | ours (suggested default) |
| Swaps per game | 6 | the book does not say | ours (suggested default) |

## Edge cases

- **Odd number of players**: the book says sides are equal (p.14). Ours (suggested default): the extra player waits and joins at the next swap.
- **Touched while getting out**: counts as lost, as for getting in (p.16 "touched = lost").
- **A jumper never gets in**: the book does not say. Ours (suggested default): a time limit, then the sides swap.
- **Disputes over a touch**: the book does not say.
- **A player leaving**: the book does not say.

## Open questions

1. After all jumpers get in and back out cleanly, do the sides swap, or do the jumpers go again? The book says only that a fault swaps sides and "they change sides and play on".
2. On a fault, do only the faulty jumper's side lose, even if some jumpers already got in? (The book: "the jumper loses and the trap side wins".)
3. "Stand astride the hand trap": astride the same gap they came in through, or any? How long must they stand?
4. Must every jumper use the lead jumper's gap, or each his own? "The same gap he came through" suggests each his own.
5. Sitting pose: the book does not say kneeling; README chose kneeling on the heels.
6. Exact ring spacing and hand height are not in the book.
7. Can the sitters lift hands while a jumper is inside (astride)?
8. No scoring and no end condition in the book.

## 3D assets

| File | What it shows |
|---|---|
| `glb/lot_ring.glb` | the trap alone: 6 sitters in a ring, kneeling, holding fingertips with both neighbours (p.15) |
| `glb/lot_trap.glb` | the trap, with 6 jumpers walking round it, waiting for a chance (pp.14–15) |
| `glb/lot_jump.glb` | a jumper springs over the joined hands into the trap (pp.15–16) |
| `glb/lot_touch.glb` | two sitters lift their joined hands and touch the jumper's foot: he loses (p.16) |
| `glb/lot_astride.glb` | jumpers who got in stand astride the hands, one foot in and one out (pp.16–17) |

Colour code (README): shorts blue = trap side, grey = jumpers. Units metres; ring centred on the origin. Figures are posed, not rigged or animated.

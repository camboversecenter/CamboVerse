# ល្បែងបិទពួន Bit Puon: developer spec

Hide and seek between two equal halves: one half hides, the other searches from a base, catches hiders, and the halves swap; the half that catches fewer loses.

Source: rules.md (book pp.29–31). This spec reorders the rules for developers; rules.md is the reference. (The scan lacks book pp.32–33, where a local variant ends.)

## At a glance

| Item | Value |
|---|---|
| Type | Team vs team (hiders vs seekers, swapping) |
| Players | min 8, max no limit ("or more"), typical 8 or 10 (book p.30). p.29 also says "no fixed number of players" |
| Teams / roles | 2 equal halves (girls and boys mixed, all boys, or all girls). Roles per turn: hiders; seekers, one of whom guards the base |
| Place | Outdoors, any place with hiding spots; a clear place is chosen as the base «ទី». Size: the book does not say |
| Equipment | None. The base is just a chosen place |
| Typical length | The book does not say. Each half hides once per game; they swap "until they stop" |
| When played | Moonlit nights, any time they are free; no fixed month, day or place (p.29) |

## Equipment and field

| Item | Size / count | GLB |
|---|---|---|
| Base «ទី» | 1; size not in the book. 3D: circle of radius 0.7 m | `glb/puon_ground.glb` |
| Hiding places | not in the book. 3D: 3 trees and 2 bushes, 3–6 m from the base (ours) | `glb/puon_ground.glb` |
| Players | 8, 10 or more, of about the same age | `glb/puon_hide.glb`, `glb/puon_seek.glb`, `glb/puon_chase.glb` |

Colour code in the 3D: seekers grey shorts, hiders blue. The book plays at night; the renders use daylight.

## Roles

- **Hiders:** one half. Go off and hide where the other half cannot easily find them. Try to reach the base and shout «ចូលទី».
- **Seekers (the base half):** the other half. Wait at the base with eyes shut or covered, call the opening shout, then search and chase.
- **Guard:** one fairly sturdy seeker, picked by the seekers after the call, who stays to guard the base so no hider can slip in.
- **How halves are chosen:** two equal halves; the method is not stated. Which half hides first: the book does not say.

## Setup

1. Gather 8, 10 or more players of about the same age.
2. Split into two equal halves.
3. Choose a clear place and call it the base «ទី».
4. Agree beforehand: anyone at the base who peeks to see where the hiders go is at fault («ស្អុយ»).
5. Choose which half hides first (the book does not say how). Local variant (p.31): in some places they first stand in a circle and one player recites a counting rhyme, for example «ត្រែត្រែ ត្រែត្រេង», or the longer rhyme beginning «កាប់ស្ទឹកឫស្សី សំដីល្វ …» (the rest is on the missing page; what the rhyme decides is also on the missing page).

## Play loop

1. **State `HIDE`.** The hiding half goes off to hide. The base half stands at the base with eyes shut or covered. → after 2–3 minutes, `CALL`
2. **State `CALL`.** The base half opens their eyes and shouts **«បើកគ្របបាយ កំពាយរក អ្នកណាមិនមក អញរកឃើញ»** (rules.md gives no English translation; transcribed from the scan, please check the spelling). → `GUARD`
3. **State `GUARD`.** The seekers pick one fairly sturdy player to guard the base. The rest search every hiding place. → `SEARCH`
4. **State `SEARCH`.** When anyone sees a hider, they all chase him. → `CHASE`
5. **State `CHASE`.**
   - Seekers catch him and «ញៀច» him (the book explains it as «មួលស្ទឹកត្រចៀក», twisting the ear; please check our reading) → hider is «ស្អុយ» (out). → `SEARCH`
   - Hider gets into the base and shouts loudly **«ចូលទី»** ("in base!") → safe; he may not be «ញៀច». → `SEARCH`
   - Hider gets into the base but does not shout «ចូលទី» → he can still be caught. → stays in `CHASE`
6. **State `COUNT`.** When the seekers have found everyone (they keep looking until they have), all gather and each half says how many it caught, and who. → `SWAP`
7. **State `SWAP`.** The base half goes to hide; the hiders stay at the base and seek. → `HIDE`. After each half has hidden once → `RESULT`. They swap like this until they stop.

## Legal and illegal actions

- Hiders may hide anywhere the other half cannot easily find them; may run for the base; are safe in the base only after shouting «ចូលទី».
- Seekers may search every hiding place, chase and catch any seen hider; one guard stays at the base to block hiders.
- Foul: a seeker at the base peeking to see where the hiders go is «ស្អុយ» (at fault). What happens next: the book does not say. Suggested default (ours): restart the hiding countdown.
- A seeker may not «ញៀច» a hider who reached the base and shouted «ចូលទី».
- Caught hider: «ស្អុយ» (out) for the rest of that turn.

## Scoring, winning and end of game

- Each half hides once. Each half counts how many hiders it caught (and who).
- The half that caught fewer has lost. Book example (p.31): one half caught 3–4, the other only 2–3; the one with fewer lost.
- The game itself goes on, swapping, until the players stop.

## Forfeit / penalty for the loser

The book does not say. (The «ញៀច» ear-twist is what seekers do to a caught hider, not a penalty for the losing half.) For an app, a tag can stand in for the catch (ours, suggested default).

## Parameters

| Name | Default | Allowed range | Source |
|---|---|---|---|
| Players | 10 | 8 or more, even (two equal halves) | book p.30 |
| Halves | 2, equal size | 2 | book p.30 |
| Eyes-shut time | 2.5 min | 2–3 min | book p.30 |
| Guards | 1 | 1 | book p.30 |
| Hides per half per game | 1 | 1 | book p.31 |
| Base radius | 0.7 m | — | 3D layout, ours (suggested default) |
| Hiding area radius | 6 m (3D: hiding places 3–6 m away) | — | ours (suggested default) |
| Search time limit | none (search until all found); suggested 5 min | — | book p.31 has no limit; limit ours (suggested default) |

## Edge cases

- Odd number of players: the book says two equal halves. Suggested default (ours): one player sits out a turn, or plays as the guard for both halves.
- Tie (both halves caught the same number): the book does not say. Suggested default (ours): play another pair of turns.
- A hider is never found: the book says the seekers keep looking until they have found everyone. Suggested default (ours): a search time limit; unfound hiders count as safe.
- A player leaves: the book does not say.
- Dispute over a catch or a «ចូលទី» shout: the book does not say. Suggested default (ours): in an app, «ចូលទី» is a button that must be pressed inside the base.

## Open questions

1. The spelling of all quoted Khmer words is transcribed from the scan (please check).
2. «ញៀច» explained as «មួលស្ទឹកត្រចៀក», twisting the ear: our reading (please check).
3. The opening shout «បើកគ្របបាយ កំពាយរក អ្នកណាមិនមក អញរកឃើញ» has no English translation in rules.md.
4. The local variant (counting rhyme in a circle) ends on the missing p.32: what the rhyme decides, and the rest of «កាប់ស្ទឹកឫស្សី សំដីល្វ …», are unknown.
5. Which half hides first, and how halves are chosen, is not stated.
6. Penalty for a peeking seeker is not stated.
7. The win example overlaps (3–4 vs 2–3); only "fewer catches loses" is clear. Tie not covered.
8. Whether the guard may also chase, or only block, is not stated.
9. p.29 says "no fixed number of players"; p.30 says 8 or 10 or more. Minimum is unclear.
10. Base size and play area size are not stated.

## 3D assets

| File | What it shows |
|---|---|
| `glb/puon_ground.glb` | the place: the base circle «ទី», three trees and two bushes |
| `glb/puon_hide.glb` | the base half covers their eyes; the hiders run off, one already crouching behind a bush (p.30) |
| `glb/puon_seek.glb` | one guards the base; three search; four hiders crouch behind the trees and the bush (p.30) |
| `glb/puon_chase.glb` | two seekers chase a hider who runs for the base; the guard blocks (pp.30–31) |

Metres, glTF Y-up. Base at the origin. Figures are posed mannequins, not rigged or animated.

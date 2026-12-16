# ល្បែងប្រដល់មាន់ Bradal Moan: developer spec

A four-player dance game: a man (the rooster) and a woman (the hen) act out a fight to their handlers' song, never touching; the boldest bird wins. People play the birds; no animals take part.

Source: rules.md (book pp.24–25). This spec reorders the rules for developers; rules.md is the reference.

## At a glance

| Item | Value |
|---|---|
| Type | 1-v-1 performance (two "birds"), each with a handler; judged, no contact |
| Players | min 4, max 4, typical 4 (book p.24) |
| Teams / roles | 2 sides; each side = 1 bird + 1 handler. Rooster (man), hen (woman), 2 handlers (a man and a woman) |
| Place | The book does not say (indoor/outdoor). A ring with a middle is implied by "jump into the middle of the ring" (p.25). Field size: the book does not say |
| Equipment | Something to drink (palm juice, or porridge) for the break after a bout (p.25). Nothing else |
| Typical length | The book does not say. Bouts repeat "until they stop" (p.25) |
| When played | In the evening, for fun, by older boys and girls (p.24). No season or festival stated |

## Equipment and field

| Item | Size / count | GLB |
|---|---|---|
| Players (rooster, hen, 2 handlers) | 4 | `glb/moan_start.glb`, `glb/moan_match.glb`, `glb/moan_spar.glb`, `glb/moan_drink.glb` |
| Drink (palm juice or porridge) in a small bowl | 1 per bird (count ours, suggested default) | `glb/moan_drink.glb` (the bowl is a plain shape of ours) |
| Ring | Size: the book does not say. Suggested default (ours): 3 m across | none (in the 3D the birds meet at the origin along the x axis) |

Colour code in the 3D: rooster grey shorts, hen blue, handlers gold.

## Roles

- **Rooster (មាន់ឈ្មោល):** a man. Flaps arms like wings, steps in, dances the fight, jumps in and out. Must never touch the hen.
- **Hen (មាន់ញី):** a woman. Same actions as the rooster.
- **Handlers (អ្នកតាំងឲ្យទឹកមាន់, "the ones who set up the birds and give them water"):** one man and one woman. Each stands beside his or her own bird, claps and calls the match, sings the song, gives the bird a drink after the bout, and sets up the next bout.
- **How roles are chosen:** the book does not say.
- **Who judges the winner:** the book does not say. Suggested default (ours): the two handlers agree, or the watchers.

## Setup

1. Choose the four players and give each a role (how: the book does not say).
2. The two birds stand back to back, one facing north, one facing south (our reading of p.24; please check).
3. Each handler stands beside his or her own bird.
4. Who starts: no one starts first; both birds act together, cued by the handlers.

## Play loop

1. **State `START` (back to back).** When the birds are ready to meet, the handlers clap and call **«យើងបានគ្នាហើយ»** ("we are matched"). → `STEP_IN`
2. **State `STEP_IN`.** The birds raise their arms like a bird flapping its wings, step in and stand face to face. → `SPAR`
3. **State `SPAR` (the fight as a dance).** The handlers sing:
   «មាន់នាងនីរ៉ុយ ៗ ដល់ទីងមាន់នាងនល់ លោកឲ្យប្រដល់ រ៉ុយ ៗ មាន់យើងឈ្នះគេ»
   (rules.md gives no English translation; the Khmer is transcribed from the scan, please check the spelling). The birds act as if fighting, lifting both arms in time with the song, never touching. → when the song ends, `IN_OUT`
4. **State `IN_OUT`.** The two birds jump into the middle of the ring, jump out again, and back in, flapping as before. The handlers sing again (same song). → `SPAR` / `IN_OUT` repeat until one bird is judged the winner (how many times: the book does not say) → `WINNER`
5. **State `WINNER`.** The bird that moves most boldly, bravely and strongly is the winner. → `DRINK`
6. **State `DRINK`.** The handlers give the birds a drink (palm juice for example, or porridge), for fun. → `START` (a new bout is set up), or `END` when the players stop.

## Legal and illegal actions

- May: flap/raise arms like wings, step in, stand face to face, lift both arms in time with the song, jump into and out of the middle of the ring.
- Foul: touching the other bird's body or hands. The book says they must never touch (p.25).
- What happens on a foul: the book does not say. Suggested default (ours): a touch counts as a fault against the bird that touched (rules.md's app notes also suggest this).
- Moving out of time with the song: the book does not call it a foul, but the birds are to lift their arms "in time with" the song.

## Scoring, winning and end of game

- One bout has one winner: the bird that moves most boldly, bravely and strongly (p.25). There are no points in the book.
- The game ends when the players stop; there is no overall winner in the book.
- Suggested default (ours) for an app: score timing on the beat and energy of moves; subtract for touches; best score wins the bout.

## Forfeit / penalty for the loser

The book does not say. (The drink is given to the birds after the bout, for fun, not as a penalty.)

## Parameters

| Name | Default | Allowed range | Source |
|---|---|---|---|
| Players | 4 | 4 | book p.24 |
| Birds | 2 (1 rooster, 1 hen) | 2 | book p.24 |
| Handlers | 2 | 2 | book p.24 |
| Starting facing | back to back, north / south | — | book p.24 (please check) |
| Song repeats per bout | 2 (sing, then sing again after in-and-out) | 2 or more | book p.25 gives "again"; count ours (suggested default) |
| In-and-out jumps per song | in, out, in (1 cycle) | 1 or more | book p.25; repeat count ours (suggested default) |
| Bouts per game | until players stop; suggested 3 | 1 or more | book p.25; number ours (suggested default) |
| Ring diameter | 3 m | 2–5 m | ours (suggested default) |
| Touches allowed | 0 | 0 | book p.25 |

## Edge cases

- Tie (both birds equally bold): the book does not say. Suggested default (ours): sing once more and judge again.
- Dispute over the winner: the book does not say. Suggested default (ours): handlers decide together.
- A player leaves: the book does not say. Suggested default (ours): pause until four players are present.
- Fewer or more than four players: the book gives exactly four. Suggested default (ours): extra players wait and take a role in a later bout.

## Open questions

1. How the birds first stand: back to back facing north and south is our reading of p.24 (please check).
2. The song's Khmer spelling is transcribed from the scan (please check).
3. The song has no English translation in rules.md.
4. Who judges the winner, and how, is not stated.
5. How many song / in-and-out cycles make one bout is not stated.
6. What happens if a bird touches the other is not stated.
7. Ring size and place (indoor/outdoor) are not stated.
8. How roles are chosen, and whether players swap roles between bouts, is not stated.
9. The 3D spar pose includes "one kick" (README); the book text only describes lifting arms. Is a kick part of the game?

## 3D assets

| File | What it shows |
|---|---|
| `glb/moan_start.glb` | the two birds back to back, each handler beside his or her bird (p.24) |
| `glb/moan_match.glb` | the handlers clap «យើងបានគ្នាហើយ»; the birds flap and step in to face each other (p.25) |
| `glb/moan_spar.glb` | the fight as a dance: arms raised like wings, one kick, no touching; the handlers sing (p.25) |
| `glb/moan_drink.glb` | after the bout, each handler gives his or her bird a drink from a small bowl (p.25) |

Metres, glTF Y-up. Figures are posed mannequins, not rigged or animated. Shows people only.

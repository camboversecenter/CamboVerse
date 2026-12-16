# ល្បែងបាយខុំ Bay Khom: developer spec

A two-player sowing and capture board game: 10 holes in two rows, 42 seeds; you sow seeds one by one round the board and "eat" seeds that lie after an empty hole.

Source: rules.md (book pp.69–72). This spec reorders the rules for developers; rules.md is the reference.

## At a glance

| Item | Value |
|---|---|
| Type | 1-v-1 board game (sowing and capture) |
| Players | min 2, max 2, typical 2 (p.69) |
| Teams / roles | Two players, face to face. No teams. |
| Place | Anywhere the holes can be made: pits dug in the ground, small bowls, or a plank carved with holes (p.69). The book does not say indoor or outdoor. Our 3D board is ~0.64 × 0.31 m (README; ours). |
| Equipment | 10 holes (2 rows of 5) and 42 seeds (pp.69–70) |
| Typical length | The book does not say. |
| When played | All over Cambodia, for fun, in free time (p.69). No season or festival is given. |

## Equipment and field

| Item | Count | Size / make | Source | GLB |
|---|---|---|---|---|
| Board (holes) | 10 holes, 2 rows of 5, laid out together in an oval "like a crocodile egg" (ពងក្រពើ) | Holes 0.03–0.04 m deep. Pits in the ground, small bowls, or a carved plank; a board or bowls are handiest because they can be kept. Our board: ~0.64 × 0.31 m, 0.05 m thick (ours). | p.69; README | `glb/baykhom_board.glb` |
| Head hole | 1 per row (2 in all): the first hole of each row, the "mother" hole, called **រន្ធក្បាលដំមឿង** (our reading of the scan; please check) | In our 3D board the head hole is wider (ours). | p.69; README | `glb/baykhom_board.glb` |
| Seeds | 42 | Small hard things: tamarind seeds (គ្រាប់អម្ពិល, the most common), ចម្បក់ seeds, shells, wild fruit stones or small pebbles. Some places call them **ជៀប** (our reading; please check). Our seeds are ~0.016 m long (ours). | pp.69–70; README | `glb/baykhom_board.glb` |

## Roles

- **Player (×2):** sits face to face with the other, the board between them. Each owns the row of 5 holes nearest him, with his head hole at his right hand (p.70). On his turn he lifts and sows seeds, and eats when he can.
- **Starting player:** "one player starts" (p.70). The book does not say how he is chosen. Ours (suggested default): random for the first game; after a forfeit, the winner starts.
- **Winner / loser:** at the end, the winner sets up the 21-seed forfeit and the loser must blow (p.71).

## Setup

1. Make or place the board: 10 holes in 2 rows of 5, in an oval (p.69).
2. The two players sit face to face, the board between them. Each player's row is the one nearest him (p.70; README).
3. Each player's head hole is at **his right hand**. Footnote: in some places they agree beforehand whether it is the right or the left (p.70). Make this a setting.
4. Put **5 seeds in each head hole** and **4 seeds in every other hole**: 5 + 4 × 4 = 21 per row, **42** in all (p.70).
5. Each player has an empty "eaten" pile in front of him (p.71).
6. Choose the starting player (see Roles).

## Play loop

The book gives no calls, songs or spoken words for this game. It names three capture events; use them as on-screen labels: **ស៊ី** ("eating"), **ឃ្វាង** (our reading; please check), **ស៊ីម៉ង់** (our reading; please check).

One turn, as a state flow:

1. **Turn start** → the player picks any one hole **on his own side** and lifts **all** its seeds with the **right hand** → *sowing* (p.70). Ours (suggested default): the hole must hold at least 1 seed.
2. **Sowing** → he drops the seeds **one at a time** into the holes that follow (to the right or to the left of the hole he emptied), one per hole, until his hand is empty → *last seed placed* (p.70).
   - Footnote 2 variant (our reading, please check): before sowing to the right, one seed is first put back into the hole on the left (p.71).
3. **Last seed placed** → look at the **next hole** (p.71):
   - next hole has seeds → he lifts **all** of them and sows on the same way → back to *sowing* (chain-lift).
   - next hole is empty → *check after empty*.
4. **Check after empty** → look at the hole after the empty one (p.71):
   - it has seeds → he pats (កិះ) the empty hole and lifts **all** the seeds of the hole after it, and puts them in front of him: **ស៊ី** → *captured*. If that hole had **only 1 seed**, the event is called **ស៊ីម៉ង់** (our reading; please check): he eats just that one.
   - it is empty too (two empty holes in a row) → **ឃ្វាង** (our reading; please check): he eats nothing → *turn end*.
5. **Captured** → if there is again an empty hole followed by seeds, he may pat and eat again; this can happen **2 or 3 times** in one turn (p.71) → *captured* again, or *turn end*.
6. **Turn end** → the other player moves → back to step 1. (Alternating turns are implied, not stated; ours.)

## Legal and illegal actions

- **May:** lift all the seeds of any one hole on his own side (p.70).
- **May:** sow to the right or the left of the emptied hole (p.70). Whether the direction is chosen per move or fixed for the game is not clear (see Open questions).
- **May:** eat again after a capture when an empty hole is again followed by seeds, 2 or 3 times in one turn (p.71).
- **Must:** sow one seed per hole, one at a time; lift with the right hand (p.70).
- **Must:** on a chain, lift **all** the seeds of the next hole (p.70).
- **Foul:** the book names no fouls and no penalty. Ours (suggested default): the app only offers legal moves (own-side, non-empty holes), so fouls cannot happen.

## Rules engine

**Board model.** 10 holes in a ring (the oval), indexed 0–9. Ours (suggested default) indexing, matching README's layout:

- Grey player's row (at −y): holes 0–4, running −x → +x; hole 4 is grey's head hole (at +x, his right hand).
- Blue player's row (at +y): holes 5–9, running +x → −x; hole 9 is blue's head hole (at −x, his right hand).
- With this order, "to the player's right" is `+1` (mod 10) for both players, and "to the left" is `−1`.
- That the sowing goes round the oval from one row into the other is our reading of "the holes that follow" and the oval layout (please check; see Open questions).

**State.** `holes[10]` (seed counts), `eaten[2]`, `toMove`, `direction` (+1 right / −1 left), `headSide` (right / left), `maxCaptures`.

**Initial state.** Head holes 5, other holes 4 (total 42); `eaten = [0, 0]`.

**Move generation.** Legal moves for player P = every hole `h` in P's row with `holes[h] > 0` (non-empty is ours). If direction is chosen per move (an open question), each hole gives two moves (+1 and −1).

**Sowing algorithm (one turn).**

```
next(i) = (i + dir) mod 10

h = chosen hole
hand = holes[h]; holes[h] = 0
[variant, footnote 2, our reading, please check:
   if dir is "right": holes[h - dir] += 1; hand -= 1]
loop:
    while hand > 0:                      # sow one by one
        h = next(h); holes[h] += 1; hand -= 1
    n = next(h)
    if holes[n] > 0:                     # chain-lift
        hand = holes[n]; holes[n] = 0; h = n
        continue loop
    break                                # next hole is empty

captures = 0
e = n                                    # e is an empty hole
while captures < maxCaptures:
    t = next(e)
    if holes[t] == 0:                    # two empties: ឃ្វាង (first time) / stop
        break
    eaten[P] += holes[t]; holes[t] = 0   # ស៊ី (ស៊ីម៉ង់ if it held 1)
    captures += 1
    e = next(t)
    if holes[e] > 0: break               # no new empty hole: stop
end turn
```

Ours (suggested defaults) inside this algorithm:
- Where to look for the 2nd and 3rd capture: the hole right after the captured hole must be empty, and the one after that must have seeds. The book only says "again an empty hole followed by seeds" (p.71).
- `maxCaptures` default 3 ("2 or 3 times", p.71).
- Extra captures are automatic (the book says "may"; an app may offer a choice).
- The emptied start hole is not skipped when a hand holds 10 or more seeds.
- Loop guard: if one turn chain-lifts more than 200 times, end the turn with no capture (the book does not cover endless chains).

**End-of-round and end-of-game test.** The book only says: "a player loses when the other has eaten so many of his seeds that he cannot fill his holes any more" (p.71). Ours (suggested default):
1. A round ends when the player to move has no seeds in his row.
2. Each player then adds the seeds left in his own row to his `eaten` pile; that pile is his stock.
3. To start the next round, each player refills his row: 5 in the head hole, 4 in each other hole = 21 seeds.
4. A player whose stock is less than 21 **cannot fill his holes** and loses the game.

## Scoring, winning and end of game

- No points are given in the book. Eaten seeds are put in front of the player (p.71).
- A player **loses** when the other has eaten so many of his seeds that he **cannot fill his holes** any more (p.71). See the end test in Rules engine (round structure is ours).
- Then the forfeit is played, and "then they play again" (p.71).

## Forfeit / penalty for the loser

(p.71)
1. The winner puts **21 seeds** into one hole, a few at a time, and the loser must **blow them out** of the hole; **or** the winner puts them on the rim and the loser must **blow them in**, until all 21 are done.
2. If the loser cannot blow them all out or in, he takes a forfeit: our reading is that his knee is knocked with the knuckles **21 times**, as in game 21 (ល្បែងប៉ក់ចាប, p.83) (please check).
3. Then they play again.

App note (rules.md, ours): the blowing can be a microphone mini-game.

## Parameters

| Name | Default | Allowed range | Source |
|---|---|---|---|
| Players | 2 | 2 | book p.69 |
| Holes | 10 (2 rows of 5) | 10 | book p.69 |
| Hole depth | 0.035 m | 0.03–0.04 m | book p.69 |
| Seeds in a head hole | 5 | 5 | book p.70 |
| Seeds in other holes | 4 | 4 | book p.70 |
| Seeds in all | 42 | 42 | book p.70 |
| Seeds to fill one row | 21 | 21 | derived from book p.70 (5 + 4 × 4) |
| Head hole side | right hand | right / left (agreed beforehand) | book p.70 (footnote) |
| Sowing direction | right (+1) | right / left | book p.70; default ours (suggested default) |
| Captures per turn (max) | 3 | 2–3 | book p.71; default ours (suggested default) |
| Forfeit seeds | 21 | 21 | book p.71 |
| Forfeit knee knocks | 21 | 21 (please check) | book p.71 (our reading; please check) |
| Board size | 0.64 × 0.31 m, 0.05 m thick | any | ours (README) |
| Seed length | 0.016 m | any small seed | ours (README) |
| Chain-lift loop guard | 200 lifts | 50–1000 | ours (suggested default) |

## Edge cases

- **Head hole on the left:** allowed if agreed beforehand (p.70, footnote). Mirror the layout.
- **Two empty holes after the last seed (ឃ្វាង):** no capture; turn ends (p.71).
- **Empty hole followed by 1 seed (ស៊ីម៉ង់):** eat just that one (p.71).
- **No seeds on your side at your turn:** the book does not say. Ours (suggested default): the round ends (see Rules engine).
- **Endless chain-lifting:** the book does not say. Ours (suggested default): loop guard, turn ends with no capture.
- **Hand of 10 or more seeds:** the book does not say whether the emptied hole is skipped. Ours (suggested default): not skipped.
- **Loser cannot finish the blowing:** knee knocks (p.71; please check).
- **Ties, disputes, a player leaving:** the book does not say. Ours (suggested default): a player who leaves loses.

## Open questions

1. The name of the head hole, **រន្ធក្បាលដំមឿង**, is our reading of the scan (please check).
2. The local name for the seeds, **ជៀប**, is our reading (please check).
3. The move name **ឃ្វាង** (two empty holes, no capture) is our reading (please check).
4. The move name **ស៊ីម៉ង់** (eat a single seed) is our reading (please check).
5. Footnote 2: "before sowing to the right, one seed is first put back into the hole on the left" is our reading (please check). Is it a variant or always done? What is done when sowing to the left?
6. The forfeit: knee knocked with the knuckles 21 times, as in game 21, is our reading (please check).
7. Is the sowing direction chosen on each move, or fixed for the whole game? The book says "to the right or the left of the hole he emptied" (p.70).
8. Does sowing go round the oval from one row into the other? (Our reading; capture on the opponent's row needs it.)
9. Can a player eat seeds from his own row, or only from the opponent's row? The book does not say.
10. How exactly are the 2nd and 3rd captures found, and is the limit 2 or 3? Are they optional ("may")?
11. When does a round end, and what happens to the seeds left in the holes? The book does not say.
12. "Cannot fill his holes": does a player lose when he has fewer than 21 seeds, or does he play on with some holes empty? The book does not say.
13. How is the first player chosen? Who starts after a forfeit?
14. What if a player has no legal move (no seeds on his side)?

## 3D assets

| File | What it shows |
|---|---|
| `glb/baykhom_board.glb` | The carved oval board with 10 holes and the starting 42 seeds: 5 in each head hole, 4 in the others (pp.69–70). |
| `glb/baykhom_sow.glb` | The grey player drops seeds one by one; a seed is falling into the next hole (pp.70–71). |
| `glb/baykhom_capture.glb` | The grey player pats an empty hole and lifts the seeds after it; his eaten seeds lie in front of him (p.71). |
| `glb/baykhom_blow.glb` | The forfeit: the loser bends down to blow 21 seeds out of one hole (p.71). |

Layout (README): the board lies along x. The grey player's row is at −y with its head hole at +x; the blue player's row is at +y with its head hole at −x. Units are metres, Blender Z-up (glTF Y-up after export). Grey and blue shorts are a colour code, not clothing.

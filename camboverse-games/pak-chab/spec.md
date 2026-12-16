# ល្បែងប៉ក់ចាប Pak Chab: developer spec

A pebble game for two or more: hide pebbles in a closed hand and guess the total, then toss the pebbles and catch them on the back of the hand and in the palm; a player who ends up owing 10 pebbles loses a round and has his knee knocked.

Source: rules.md (book pp.79–83). This spec reorders the rules for developers; rules.md is the reference.

## At a glance

| Item | Value |
|---|---|
| Type | 1-v-1 (the book explains it for 2 players); 2 or more may play (pp.79–80) |
| Players | min 2, max: the book does not say, typical 2 (pp.79–80) |
| Teams / roles | No teams. Each player is in turn a hider, a guesser and a tosser. Usually boys with boys and girls with girls (p.79). |
| Place | Outdoors, most often in the shade of a tree in the rice fields while the cattle graze (p.79). No field size. Players sit face to face (p.80). |
| Equipment | Small pebbles (គ្រាប់ក្រួស): 5 or 10 per player, as agreed; usually 5 (p.79) |
| Typical length | The book does not say. They play again "until they stop" (p.83). |
| When played | Any time; most often by cowherd children in the morning or evening while the animals graze (p.79). No season or festival is given. |

## Equipment and field

| Item | Count | Size / make | Source | GLB |
|---|---|---|---|---|
| Pebbles (គ្រាប់ក្រួស) | 5 or 10 per player, as agreed beforehand; usually 5 each (10 in all for 2 players) | Small pebbles. Ours: ~0.02 m (README). | p.79; README | `glb/pak_pebbles.glb` |
| Place | — | Any ground; players sit face to face. Our players kneel at x = ±0.5 m, facing along x (README; ours). | p.80; README | `glb/pak_hide.glb` |

## Roles

- **Player (×2 in the book's example):** sits face to face with the other (p.80). In each round he hides, guesses, tosses and keeps his pebble account.
- **Player 1 / player 2:** the book's names in its examples. It does not say how player 1 is chosen. Ours (suggested default): random for the first round.
- **Right guesser:** the player whose guess equals the total. He takes all the other player's pebbles (p.81).
- **Tosser:** the player whose turn it is in stage 3 (pp.81–82).
- **Lender / borrower:** in stage 4, a player short of 5 borrows from the other (p.82).
- **Loser of a round (១ ទឹកដៃ):** the player who owes 10 pebbles; he takes the forfeit (pp.82–83).

## Setup

1. Agree on the pebbles: 5 or 10 per player; usually 5 (p.79).
2. Agree on one-handed or two-handed tossing (ប៉ក់ដៃ ២) (p.81, footnote).
3. The players sit face to face (p.80).
4. Each holds all his pebbles in one hand; the other hand is empty (p.80).
5. Every debt is 0.

## Play loop

The game has **4 stages**: **លាក់** (hide), **ទាយ** (guess), **ប៉ក់** (toss and catch), **រកឈ្នះចាញ់** (find the winner) (p.80).

**Stage 1 – លាក់, hide (p.80)**
1. Both put both hands **behind their backs** and move **as many pebbles as they like** into the empty hand, so no one can see.
2. Each brings that **closed hand** to the front → *guess*.

**Stage 2 – ទាយ, guess (pp.80–81)**
3. Each says aloud his guess of the **total** in both closed hands (for example, player 1 says 3, player 2 says 5; our reading of the digit; please check).
4. They open their hands and count →
   - **nobody right** (e.g. 1 + 3 = 4): both are wrong → back to *hide* (step 1);
   - **one player right** (e.g. player 1 said 5, hands hold 2 + 3 = 5): he takes **all** the pebbles of the other player and puts them with his own → *toss*.

**Stage 3 – ប៉ក់, toss and catch (pp.81–82)**
5. The tosser puts all the pebbles in one palm and **tosses them up a little**, gently, so they do not scatter.
6. He turns his hand over and catches them **on the back of the hand** (say 4 stay on). Pebbles that fall stay in the pool ("the pebbles that are left").
7. He tosses those pebbles up again and turns his hand back to catch them **in the palm** →
   - **none fall:** he **keeps** them (keeps 4);
   - **any fall:** this is called **«ក្អួត»**: he gets nothing at all and hands all the pebbles to the other player, who tosses the same way.
8. They take turns with the pebbles that are left until none are left → *find the winner*.
   - Book example (p.82): player 2 keeps 3, 7 are left; player 1 keeps 4, 3 are left; player 2 keeps all 3. Player 1 has 4, player 2 has 6.
   - «ក្អួត»: the name called when pebbles fall at the palm catch. rules.md gives no English meaning for the word itself.

**Stage 4 – រកឈ្នះចាញ់, find the winner (pp.82–83)**
9. Each must have his **5** to start again. A player who is short **borrows** from the other (player 1, with 4, borrows 1 from player 2).
10. Debts add up round by round. A player who later wins more than his 5 can **pay back** his debt.
11. **Debt check:** when one player **owes 10** pebbles, he must settle once: he has lost **one round (១ ទឹកដៃ)** → *forfeit*. Otherwise → back to *hide* (step 1).

**Forfeit (p.83)** → see below → then they play again, until they stop.

## Legal and illegal actions

- **May:** hide any number of your pebbles in the closed hand, as many as you like (p.80). Ours (suggested default): 0 up to all your pebbles.
- **May:** toss with one hand or two, as agreed beforehand (p.81, footnote).
- **Must:** hide behind the back so no one can see (p.80).
- **Must:** toss gently, a little, so the pebbles do not scatter (p.81).
- **Must:** catch first on the back of the hand, then in the palm (pp.81–82).
- **Foul / failure:** any pebble falls at the palm catch = **«ក្អួត»**: the tosser keeps nothing that turn and hands all the pebbles to the other player (p.82).
- **Other fouls** (peeking, changing the count after the guess): the book does not say. Ours (suggested default): not possible in the app.

## Scoring, winning and end of game

- **Guess:** the right guesser takes all the other player's pebbles (p.81).
- **Toss:** a clean palm catch keeps the caught pebbles (p.82).
- **Round account:** each needs 5 to start the next hand; a shortfall is borrowed and becomes debt; winnings above 5 can pay debts back (p.82).
- **Losing a round:** a player who **owes 10** pebbles has lost **one round (១ ទឹកដៃ)** (pp.82–83).
- **End of game:** they play again until they stop (p.83). There is no overall winner in the book.

## Forfeit / penalty for the loser

**ដោះ** (p.83): the loser has his **knee knocked with the knuckles**. Two ways:
- **ដោះបាយក្ដៅ** ("hot rice"): knocked **hard**, 10 or 15 times;
- **ដោះបាយត្រជាក់** ("cold rice"): knocked **softly**, 10 or 15 times.

(The counts are our reading of the scan; please check.) Then they play again. The book does not say who chooses hot or cold. App note (rules.md, ours): a playful animation only.

## Parameters

| Name | Default | Allowed range | Source |
|---|---|---|---|
| Players | 2 | 2 or more | book pp.79–80 |
| Pebbles per player | 5 | 5 or 10 | book p.79 |
| Pebbles needed to start a hand | 5 | = pebbles per player (ours for the 10 variant) | book p.82 |
| Debt that loses a round | 10 | 10 | book p.82 |
| Hands used to toss | 1 | 1 or 2 (ប៉ក់ដៃ ២) | book p.81 |
| Knee knocks | 10 | 10 or 15 (please check) | book p.83 |
| Knock strength | hot rice (hard) | hard (ដោះបាយក្ដៅ) / soft (ដោះបាយត្រជាក់) | book p.83 |
| Pebbles hidden per hand | any | 0 – all your pebbles | book p.80 (range ours) |
| Guess range | any | 0 – total pebbles in play | ours (suggested default) |
| Pebble size | 0.02 m | small | ours (README) |
| Player distance | 1.0 m (x = ±0.5) | any | ours (README) |

## Edge cases

- **Both wrong:** hide and guess again (p.80).
- **Both guess the same number, and it is right:** the book does not say. Ours (suggested default): no winner; hide and guess again. Alternative: forbid the second guesser from repeating the first guess.
- **No pebble stays on the back of the hand:** the book does not say. Ours (suggested default): he keeps nothing and the turn passes.
- **Who tosses first in stage 3:** the book's step 1 says "the first player". Ours (suggested default): the right guesser tosses first.
- **More than 2 players:** the book allows it but explains only 2. Ours (suggested default): the right guesser takes every other player's pebbles; tossing goes round in turn.
- **10-pebble variant:** the book does not say whether the debt limit changes. Ours (suggested default): keep 10.
- **Debts after a lost round:** the book says he "must settle once". Ours (suggested default): all debts reset to 0 after the forfeit.
- **A player leaving:** the book does not say.

## Open questions

1. Stage 2 example digit: "player 1 says 3, player 2 says 5 (our reading of the digit; please check)".
2. Forfeit counts: 10 or 15 knocks, hot or cold (the counts are our reading of the scan; please check).
3. "A few words are hard to read in the scan; they are marked" (rules.md header): only the two marks above appear in the text.
4. Who tosses first in stage 3? The rules say "the first player", but the worked example starts with player 2 keeping 3 of 10. This fits only if player 1's first toss was a «ក្អួត»; the book's text in rules.md does not say so.
5. After a clean catch, does the turn pass, or does the same player toss again? The example shows turns alternating.
6. At «ក្អួត», "hands all the pebbles to player 2": all the pebbles left in the pool, or only the ones he tossed?
7. What if both guess the same number?
8. How is stage 2 played with 3 or more players?
9. Who chooses hot rice or cold rice, and who knocks?
10. After a round is lost, are the debts cleared?
11. With 10 pebbles each, is the debt limit still 10?

## 3D assets

| File | What it shows |
|---|---|
| `glb/pak_pebbles.glb` | 5 pebbles (p.79). |
| `glb/pak_hide.glb` | Stage 1 – លាក់: hands behind the back; player 2 brings his closed hand forward (p.80). |
| `glb/pak_guess.glb` | Stage 2 – ទាយ: both open their hands: 2 + 3 = 5 (pp.80–81). |
| `glb/pak_toss.glb` | Stage 3 – ប៉ក់: 10 pebbles in the air above player 1's hand (p.81). |
| `glb/pak_catch.glb` | 4 pebbles caught on the hand, the rest on the ground (pp.81–82). |
| `glb/pak_knock.glb` | The forfeit: player 1 knocks player 2's knee with his knuckles (p.83). |

Notes (README): player 1 has grey shorts, player 2 blue (a colour code, not clothing). Units are metres, Blender Z-up (glTF Y-up after export). The mannequin hands cannot turn palm-down, so "on the back of the hand" is shown only by pebbles resting on top of the hand.

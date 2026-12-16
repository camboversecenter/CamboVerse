# ល្បែងគោះពញ្ញាក់ ឬ ទះពញ្ញាក់ Koh Panhak / Teah Panhak: developer spec

Two seated body-percussion games: in គោះពញ្ញាក់ one player knocks five places on the body in order, over and over, to amuse watchers; in ទះពញ្ញាក់ two players clap a six-beat sequence faster and faster until one misses.

Source: rules.md (book pp.44–46). This spec reorders the rules for developers; rules.md is the reference.

## At a glance

| Item | Value |
|---|---|
| Type | គោះពញ្ញាក់: solo performance. ទះពញ្ញាក់: 1-v-1 rhythm duel |
| Players | គោះពញ្ញាក់: 1 (min 1, max 1). ទះពញ្ញាក់: 2 (min 2, max 2). Watchers: any number |
| Teams / roles | Solo knocker; or two duel players (A and B) |
| Place | Seated cross-legged. Indoor/outdoor: the book does not say. Field size: the 3D has a mat, players 0.95 m hip to hip (ours) |
| Equipment | None in the book (the mat is ours, from the book's picture) |
| Typical length | The book does not say. Solo: over and over; duel: until one misses |
| When played | By day: festivals, weddings, the New Year, or any free time. Grown-ups or old people, men and women alike (p.44) |

## Equipment and field

| Item | Size / count | GLB |
|---|---|---|
| Mat | 1 (shape is ours) | all panhak GLBs |
| Players | 1 (គោះ) or 2 (ទះ), 0.95 m hip to hip in the duel | `glb/panhak_koh_salute.glb`, `glb/panhak_koh_stages.glb`, `glb/panhak_teah_*.glb` |

Colour code in the 3D: player A grey shorts, player B blue.

## Roles

- **Knocker (គោះពញ្ញាក់):** one player, grown-up or old, man or woman. Does the opening and the five knocks, over and over, to make the watchers laugh.
- **Duel players (ទះពញ្ញាក់):** two players face to face. Both clap the same sequence at the same time.
- **Watchers:** laugh and have fun (p.45).
- How players are chosen: the book does not say.

## Setup

**គោះពញ្ញាក់**
1. The player sits cross-legged.

**ទះពញ្ញាក់**
1. The two sit cross-legged, face to face.
2. They join all four hands, then draw them back. This joining is done only at the start, not again (footnote, p.45).
3. Choose the kind: «ពញ្ញាក់ញី» (female) or «ពញ្ញាក់ឈ្មោល» (male) (p.46).
4. Who starts: both clap together; no one starts first.

## Play loop

No calls, songs or spoken words are given in the book for either game.

**គោះពញ្ញាក់ (one player)**
1. **State `OPENING`** (our reading, please check): raise the joined hands to salute the teacher or the Buddha; spread both arms; open the mouth wide; slap left hand on right and right on left; lift the eyebrows; cough three times; nod down and up. → `KNOCK(1)`
2. **State `KNOCK(n)`**, in order:
   1. **គោះដៃ**: the hands;
   2. **គោះថ្ពាល់**: the cheeks;
   3. **គោះក្រោមចង្កា**: under the chin (our reading of the scan);
   4. **គោះពោះ**: the belly;
   5. **គោះភ្លៅទាំងសងខាង**: both thighs.
   → after knock 5, back to `KNOCK(1)` ("down and up, over and over"), until the player stops.

**ទះពញ្ញាក់ (two players)**
1. **State `JOIN`** (start only): join all four hands, draw back. → `BEAT(1)`
2. **State `BEAT(n)`**, both players together:
   1. each claps their own hands once;
   2. each slaps both their own thighs;
   3. each claps their own hands once more;
   4. the two **left** hands clap together, across;
   5. each claps their own hands once more;
   6. the two **right** hands clap together.
   → after beat 6, back to `BEAT(1)`, faster each time.
   - In «ពញ្ញាក់ឈ្មោល» (male): beat 2 (thigh slap) is done only the first time round; after that it is left out.
3. **State `MISS`**: a player claps too slowly or misses the beat → that player loses → `END`.

## Legal and illegal actions

- Solo: do the knocks in the order above; start again from 1 after 5.
- Duel: follow the sequence exactly, together, on the beat, getting faster.
- Foul (duel): clapping too slowly or missing the beat. Result: that player loses (p.45).
- Male kind: slapping the thighs after the first round is a wrong beat (ours, suggested default, from the rule that thighs are slapped only the first time).
- Solo: no fouls in the book.

## Scoring, winning and end of game

- គោះពញ្ញាក់: no score or winner in the book; it is played for the watchers' fun. Suggested default (ours): count full rounds of five without a miss.
- ទះពញ្ញាក់: whoever claps too slowly or misses the beat loses; the other wins. One miss ends the game.

## Forfeit / penalty for the loser

The book does not say.

## Parameters

| Name | Default | Allowed range | Source |
|---|---|---|---|
| Players, គោះពញ្ញាក់ | 1 | 1 | book p.44 |
| Players, ទះពញ្ញាក់ | 2 | 2 | book p.44 |
| Knocks per round (solo) | 5 | 5 | book p.44 |
| Opening coughs | 3 | 3 | book p.44 (please check) |
| Beats per round (duel, female) | 6 | 6 | book p.45 |
| Beats per round (duel, male) | 6 first round, then 5 | — | book p.46 |
| Hand joinings | 1 (start only) | 1 | book p.45 |
| Start tempo | 60 beats per minute | — | ours (suggested default) |
| Tempo increase per round | +5% | — | ours (suggested default); the book says "faster each time" |
| Timing window for a beat | ±150 ms | — | ours (suggested default) |
| Misses to lose | 1 | 1 | book p.45 |
| Distance between duel players | 0.95 m hip to hip | — | 3D layout, ours |

## Edge cases

- Both miss on the same beat: the book does not say. Suggested default (ours): replay the round at the same tempo.
- Dispute over who was slow: the book does not say. Suggested default (ours): in an app, timing is measured per player.
- A player leaves: the book does not say. Suggested default (ours): the other player wins.
- Solo game has no end in the book. Suggested default (ours): end when the player stops or misses.

## Open questions

1. The opening moves of គោះពញ្ញាក់ (p.44) are our reading of a hard-to-read scan (please check).
2. Knock 3, គោះក្រោមចង្កា (under the chin), is our reading of the scan.
3. Does the female/male distinction (p.46) apply only to ទះពញ្ញាក់, or also to គោះពញ្ញាក់? rules.md places it after both.
4. Does the solo knocker repeat the opening each round, or only at the start? Not stated.
5. "Down and up" in the solo: does it mean 1→5 then 5→1 (back up), or 1→5 then again from 1? rules.md says "starts again from 1, down and up".
6. In the male kind, does beat 3 (clap own hands) stay when the thigh slap is dropped? Not stated.
7. Tempo, how much faster each round, and the size of a "miss" are not stated.
8. Penalty for the loser is not stated.
9. Exact place each knock lands is our reading (README).

## 3D assets

| File | What it shows |
|---|---|
| `glb/panhak_koh_salute.glb` | one player salutes the teacher or the Buddha with joined hands before starting (p.44) |
| `glb/panhak_koh_stages.glb` | the five knocks side by side, in order: hands, cheeks, under the chin, belly, thighs (p.44) |
| `glb/panhak_teah_join.glb` | two players face to face join all four hands (done only at the start) (p.45) |
| `glb/panhak_teah_thighs.glb` | both slap their own thighs (p.45) |
| `glb/panhak_teah_left.glb` | the two left hands clap together, across (p.45) |
| `glb/panhak_teah_right.glb` | the two right hands clap together (p.45) |

No GLB shows the own-hands clap (beats 1, 3, 5). Metres, glTF Y-up. Figures are posed mannequins, not rigged or animated.

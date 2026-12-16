# ល្បែងឈូង Chhoung: developer spec

A throwing game: men and women in two facing rows throw a knotted-cloth ball (the «ឈូង») at each other, either singing and dancing it back (way 1) or capturing and ransoming players (way 2).

Source: rules.md (book pp.5–9). This spec reorders the rules for developers; rules.md is the reference.

## At a glance

| Item | Value |
|---|---|
| Type | team (2 rows facing each other) |
| Players | min: the book does not say; max: no limit ("or more"); typical: 10 or 20 a side (p.5) |
| Teams / roles | 2 sides: the men and the women (p.5) |
| Place | outdoor at night (moonlit nights, p.5); two rows about 8 or 10 m apart (p.5); row length: the book does not say |
| Equipment | 1 chhoung: a kroma (ក្រមា) knotted into a ball, ends left as a tail (p.5) |
| Typical length | the book does not say; play goes on until people stop |
| When played | moonlit nights at the Khmer New Year, months of Chet and Pisakh (p.5) |

## Equipment and field

| Item | Size / count | GLB |
|---|---|---|
| The chhoung («ឈូង»): a kroma knotted into a ball, ends left as a tail (p.5) | 1. Size: the book does not say. Ours (suggested default): about 0.13 m across, two tail ends | `glb/chhoung_ball.glb` |
| Field: two rows facing each other | Gap about 8 or 10 m (p.5). Ours (suggested default): 9 m; 0.85 m between players in a row | `glb/chhoung_overview.glb` |

## Roles

- **Men's side**: all the men, in one row (p.5).
- **Women's side**: all the women, in the other row (p.5).
- **Thrower**: the player who throws the chhoung at a person on the other side (p.6). How chosen: the book does not say.
- **Target / catcher**: the player thrown at (p.6).
- **Captive** (way 2 only): a player hit by the chhoung, held by the other side (p.7–8).

## Setup

1. Split into two sides: men on one side, women on the other, 10 or 20 a side, or more (p.5).
2. Each side stands in a row; the rows face each other about 8 or 10 m apart (p.5).
3. Make the chhoung: knot a kroma into a ball, leaving the ends as a tail (p.5).
4. Choose the way of play: way 1 (ឈូងច្រៀងរាំ, throw, sing and dance) or way 2 (ឈូងលោះខ្ញុំ, capture and ransom), or the simple variant with no singing (p.9). How chosen: the book does not say.
5. Who throws first:
   - Way 1: the book does not say. Ours (suggested default): the men.
   - Way 2: the book's example has the men throwing first; in the next round the women throw first (p.7–8).

The English meanings of the verses below are ours, a rough gist only (rules.md gives no translation). The Khmer is copied from rules.md, which marks it: **please check the spelling**.

## Play loop

### Way 1: ឈូងច្រៀងរាំ — throw, sing and dance (pp.6–7)

1. **THROW** — a player throws the chhoung at a person on the other side (p.6). → RESOLVE.
2. **RESOLVE**
   - Throw misses, or the catcher drops it: **ស្អុយ** ("rotten", a fault) (p.6). → THROW (see Open questions for who throws next).
   - The player is hit (p.6). → SING.
3. **SING** — the hit player picks up the chhoung and sings and dances it back across to the other side, then gives it to a player there (p.6–7).
   - If the carrier is a woman, she sings: «ប្អូនចាប់ឈូងបាន ឈូងបែកជាបួន ព្រលឹងប្រុសសួន ទទួលឈូងទៅ» (ours, rough: "I have caught the chhoung, the chhoung breaks in four; dear young man, take the chhoung").
   - If the carrier is a man, he sings: «បងចាប់ឈូងបាន បងបីត្រកង ព្រលឹងមាសបង ទទួលឈូងទៅ» (ours, rough: "I have caught the chhoung, I hold it in my arms; my golden dear, take the chhoung").
   - Everyone answers in chorus: «ឱណាកែវ កែវពិសា ឱណាកែវអើយ អឺអឹងអើយ!» (ours, rough: "Oh dear jewel, precious jewel, oh dear jewel!", ending in sung sounds).
   → THROW (the throwing goes on, p.7).

### Way 2: ឈូងលោះខ្ញុំ — capture and ransom (pp.7–9)

1. **CALL** — the throwing side sings the opening verse. Men's verse (example, p.7): «បងបោះឈូងទៅ អូនអើយ កំពស់ចុងដូង ក្រមុំឈរច្រូង អូនអើយទទួលឈូងបង» (ours, rough: "I throw the chhoung, my dear, as high as the coconut top; the girls stand ready; my dear, take my chhoung"). Then the shout «ឈូងអើយ ឈូង!» (ours, rough: "Oh chhoung, chhoung!"). → THROW.
2. **THROW** — the throw at a player on the other side. → RESOLVE.
3. **RESOLVE**
   - Hit: the hit player is captured and taken over to the throwing side as a captive (p.7). → RANSOM CHECK.
   - Not hit: the book does not say what happens in way 2 (ours (suggested default): no change). → CALL (next throw).
4. **RANSOM CHECK** — when the side that lost a player hits a player of the other side in turn, one of its own players held captive is freed and comes home (p.8). → ROUND CHECK.
5. **ROUND CHECK** — if one side has lost all its players, the round ends (p.8). → NEW ROUND. Otherwise → CALL.
6. **NEW ROUND** — start again; now the women throw first, singing «អូនបោះឈូងទៅ បងអើយ កំពស់ចុងស្លា ប្រុសឈរត្រៀបត្រា បងអើយទទួលឈូងប្អូន» (ours, rough: "I throw the chhoung, my dear, as high as the areca-palm top; the boys stand in a line; my dear, take my chhoung") (p.8). → CALL.
7. **For fun** (p.9): captives are sometimes blindfolded and let run, to make everyone laugh. Optional.

### Simple variant (p.9)

THROW → catch or not → THROW. No singing at all.

## Legal and illegal actions

- Throw the chhoung at a person on the other side (p.6).
- **ស្អុយ (fault)**: a throw that misses, or a catcher who drops it (p.6). What happens on ស្អុយ: the book does not say.
- Way 1: the hit player must sing and dance the chhoung across and hand it to a player on the other side (p.6–7).
- Way 2: a hit player must go to the other side as a captive (p.7).
- No other fouls are in the book.

## Scoring, winning and end of game

- Way 1: no score in the book; play goes on.
- Way 2: a round ends when one side has lost all its players; that side has lost the round (p.8). Then a new round starts with the other side (the women in the book's example) throwing first.
- No overall winner: the book plays on until people stop. Ours (suggested default): best of 3 rounds in way 2.

## Forfeit / penalty for the loser

- Way 1: the hit player must sing and dance the chhoung back (p.6–7).
- Way 2: the hit player becomes a captive (p.7). Captives are sometimes blindfolded and let run, for fun (p.9).

## Parameters

| Name | Default | Allowed range | Source |
|---|---|---|---|
| Sides | 2 | 2 | book p.5 |
| Players per side | 10 | 10 or 20, or more | book p.5 (default 10 is ours (suggested default)) |
| Gap between rows | 9 m | 8–10 m | book p.5 (default 9 m is ours (suggested default)) |
| Spacing in a row | 0.85 m | the book does not say | ours (suggested default), README |
| Ball diameter | 0.13 m | the book does not say | ours (suggested default), README |
| Balls in play | 1 | 1 | book p.5 |
| Captives freed per hit (way 2) | 1 | 1 | book p.8 |
| Catch window | 0.5 s | the book does not say | ours (suggested default) |
| Rounds to win (way 2) | 2 of 3 | the book does not say | ours (suggested default) |

## Edge cases

- **Unequal sides**: the book does not say. Ours (suggested default): allow it, since sides are men vs women.
- **Hit while the throwing side holds no captives** (way 2): only a capture, no ransom (book p.8 frees one "of its captives").
- **Who throws after ស្អុយ**: the book does not say. Ours (suggested default): the other side throws next.
- **A player leaving**: the book does not say. Ours (suggested default): remove them; if a side reaches zero, the round ends.
- **Ties**: none possible in way 2 rounds; the book has no score in way 1.

## Open questions

1. All Khmer verses are transcribed from the scan: **please check the spelling** (rules.md).
2. The English meanings of the verses are ours, not the book's; they need checking by a Khmer speaker.
3. Way 1: is the target meant to catch the chhoung, or to be hit by it? The book says a miss or a drop is ស្អុយ, but also that the player "hit" picks it up and sings.
4. What happens after ស្អុយ: who throws next, and does anyone lose anything?
5. Way 1: which side throws after the singer hands the chhoung over? The book says "the throwing goes on".
6. Who throws first, and how the thrower is chosen within a side.
7. Way 2: what happens when a throw misses?
8. Way 2 ransom: does the hit player still become a captive when a captive is freed, or does the freeing replace the capture? The book says both "hit = captured" and "a hit frees one captive".
9. Way 2: do captives play (throw) for the side holding them? The book does not say how captives are held (README notes the guards are ours).
10. Does the women's verse in way 2 (opening) or the men's verse depend on which side throws each time, or only at the round start?
11. No overall end condition; the book plays until people stop.

## 3D assets

| File | What it shows |
|---|---|
| `glb/chhoung_ball.glb` | the chhoung: a kroma knotted into a ball about 13 cm across, with two tail ends (p.5) |
| `glb/chhoung_overview.glb` | the men's row and the women's row, 10 a side, 9 m apart; a throw arc between them (p.5–6) |
| `glb/chhoung_throw.glb` | a man throws the chhoung overarm at a player on the other side (p.6) |
| `glb/chhoung_catch.glb` | a woman reaches up to catch it; a drop or a miss is ស្អុយ (p.6) |
| `glb/chhoung_dance.glb` | way 1: the hit player carries the chhoung across, singing and dancing, with a dancer behind (p.6–7) |
| `glb/chhoung_prisoner.glb` | way 2: a captured man stands with the women's side between two guards (p.7–8) |

Colour code (README): shorts grey = men, blue = women; a captive keeps his colour. Units metres; men's row at x = −4.5 m facing +x, women's row at x = +4.5 m facing −x. Figures are posed, not rigged or animated.

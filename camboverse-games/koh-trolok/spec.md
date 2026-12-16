# ល្បែងគោះត្រឡោក Koh Trolok: developer spec

A solo rhythm performance: one man knocks two coconut shells together in seven places around his body, in order, over and over; at weddings he dances in the way of the groom's party until they give him something to let them pass.

Source: rules.md (book pp.47–49). This spec reorders the rules for developers; rules.md is the reference.

## At a glance

| Item | Value |
|---|---|
| Type | Solo performance (rhythm); at weddings, a "gate" scene with the groom's party |
| Players | 1 knocker (min 1, max 1). At a wedding also the groom's party and the parents of both sides |
| Teams / roles | Knocker; at weddings: groom, bride, groom's party, parents |
| Place | Anywhere; sitting or standing. At a wedding: on the way to, or at, the bride's house. Size: the book does not say |
| Equipment | 2 coconut shells (ត្រឡោក) of the same size |
| Typical length | The book does not say. Over and over, in rhythm |
| When played | Any time, but mostly at offering-carrying and wedding ceremonies (លើកជំនូន, មង្គលការ). Men, young or old (p.47) |

## Equipment and field

| Item | Size / count | GLB |
|---|---|---|
| Coconut shell (ត្រឡោក) | 2, "good" and the same size, one in each hand (p.47). Size in metres: the book does not say; the 3D uses about 0.13 m across | `glb/trolok_shells.glb` |
| Mat (seated play) | 1; shape is ours | `glb/trolok_seated.glb` |
| Steps, gift tray, bottle (wedding) | plain shapes of ours | `glb/trolok_gate.glb` |
| Gift | e.g. a bottle of liquor or a little money (p.49) | `glb/trolok_gate.glb` (bottle) |

Colour code in the 3D: knocker grey shorts, groom gold, parent blue.

## Roles

- **Knocker:** a man (young or old) who knows how to knock the shells; found for the occasion at weddings (p.47). Knocks the seven places; when standing, walks, dances and sings while knocking; at a wedding, stands and dances in the way as a guard.
- **Groom's party / groom / bride:** want to pass (go up into the bride's house, or the bride to go in to the groom's side).
- **Parents of both sides:** give the knocker something to win him over.
- How the knocker is chosen: "they find someone who knows how to knock the shells" (p.47).

## Setup

1. The knocker takes one shell in the right hand and one in the left.
2. He sits (cross-legged on a mat in the book's picture) or stands.
3. Wedding: he stands in the way of the groom's party (or the bride), in front of the house.

## Play loop

No call or song text is given in the book (it says he sings when standing, but no words).

**Seven knocks**
1. **State `KNOCK(n)`.** Knock the two shells together, in order:
   1. **គោះលើក្បាល**: over the head;
   2. **គោះខាងមុខ**: in front;
   3. **គោះខាងក្រោមក្លៀកស្ដាំ**: under the right armpit;
   4. **គោះខាងក្រោមក្លៀកឆ្វេង**: under the left armpit;
   5. **គោះខាងក្រោមជើងស្ដាំ**: under the right leg;
   6. **គោះខាងក្រោមជើងឆ្វេង**: under the left leg;
   7. **គោះខាងក្រោយខ្នង**: behind the back.
   → after 7, back to `KNOCK(1)`, over and over, in rhythm.

**Wedding gate (pp.48–49)**
1. **State `PROCESSION`.** Standing, the knocker knocks while walking, dancing and singing along the way. → when the groom's party brings the gifts or goes into the bride's house, or the bride is brought down to go to the groom's side → `BLOCK`
2. **State `BLOCK`.** The knocker stands and dances in the way, as a guard; the groom cannot go up into the bride's house (or the bride cannot go in to the groom's side). → `OFFER`
3. **State `OFFER`.** So as not to be held up too long, the parents on both sides give him something fitting (e.g. a bottle of liquor or a little money). → if the knocker is pleased and agrees to open the way → `PASS`; else back to `BLOCK` (ours, suggested default: another offer).
4. **State `PASS`.** They may go in. → `END`

## Legal and illegal actions

- Knock the seven places in order, then start again from 1, in rhythm.
- Sit or stand; when standing he may walk, dance and sing.
- Fouls: the book names none. Suggested default (ours): a knock out of order or off the beat breaks the chain.
- Wedding: the party may not pass until the knocker agrees to open the way.

## Scoring, winning and end of game

- The book keeps no score and has no winner. The game ends when the knocker stops; at a wedding, the gate ends when he is pleased and opens the way.
- Suggested default (ours): score = number of full rounds of seven without a miss.

## Forfeit / penalty for the loser

The book does not say. (At a wedding, the parents' gift to the knocker is the "price" to pass, not a penalty.)

## Parameters

| Name | Default | Allowed range | Source |
|---|---|---|---|
| Players (knockers) | 1 | 1 | book p.47 |
| Shells | 2, same size | 2 | book p.47 |
| Shell diameter | 0.13 m | — | 3D (README); not in rules.md, so ours (suggested default) |
| Knocks per round | 7 | 7 | book pp.47–48 |
| Rounds | over and over; no limit | — | book p.48 |
| Tempo | 80 beats per minute | — | ours (suggested default) |
| Timing window | ±150 ms | — | ours (suggested default) |
| Offers before the knocker opens the way | 1 | 1–3 | ours (suggested default); the book says only "once the knocker is pleased" |
| Spacing of knocks in the 3D sheet | 1.25 m | — | 3D layout, ours |

## Edge cases

- The knocker refuses the gift: the book does not say. Suggested default (ours): a better offer is made.
- Seated play: knocks 5 and 6 (under each leg) while sitting are not described. Suggested default (ours): play the seven knocks standing; seated play shows "in front" only, like the book's picture.
- More than one knocker: the book says one player.

## Open questions

1. How knocks under the legs and behind the back are done when seated is not stated.
2. What the knocker sings is not given.
3. Shell size in metres: the book says only "the same size". README gives about 13 cm and cites p.47; rules.md has no size.
4. What counts as "pleased" at the gate, and how many offers, is not stated.
5. Tempo and whether it rises are not stated.
6. No scoring or end condition in the book.

## 3D assets

| File | What it shows |
|---|---|
| `glb/trolok_shells.glb` | the two coconut shell halves, the same size, about 13 cm across (p.47) |
| `glb/trolok_seated.glb` | sitting cross-legged on a mat, knocking in front, as in the book's picture (p.48) |
| `glb/trolok_seven.glb` | the seven knocks side by side, in order: over the head, in front, under the right and left armpits, under the right and left legs, behind the back (p.47) |
| `glb/trolok_gate.glb` | at the wedding: the knocker dances in front of the steps; the groom waits with the gift tray; a parent offers a bottle (pp.48–49) |

Metres, glTF Y-up. The seven knocks stand 1.25 m apart along x, facing −y. Figures are posed mannequins, not rigged or animated.

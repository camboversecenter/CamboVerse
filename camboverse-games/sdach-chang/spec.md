# ល្បែងស្តេចចង់ ឬ ល្បែងអឿវ Sdach Chang (Aeuv): developer spec

A secret-guess game: two sides (boys and girls) take turns whispering a loved one's name to a king; if that person is the next to come, the king calls «អឿវ!» and the whisperer rides on their back.

Source: rules.md (book pp.1–4). This spec reorders the rules for developers; rules.md is the reference.

## At a glance

| Item | Value |
|---|---|
| Type | team (2 sides) with one judge (the king) |
| Players | min: the book does not say (ours (suggested default): 2 per side + 1 king = 5); max: any number (book p.1); typical: the book does not say |
| Teams / roles | 2 sides: boys and girls (p.1); 1 king (ស្តេច), a man or a woman chosen from the two sides (p.1) |
| Place | outdoor, in villages and towns, at night (p.1); field size: the book does not say (README: sides 2.6 m from the king, ours) |
| Equipment | a chair or something to sit on, with a cushion, for the king (p.1) |
| Typical length | the book does not say; they play "until the time comes to stop" (p.3) |
| When played | free time, on moonlit nights (p.1); no festival is named |

## Equipment and field

| Item | Size / count | GLB |
|---|---|---|
| King's seat: "a chair or something, with a cushion" (p.1) | 1. Size: the book does not say. Ours: a low wooden stool with a cushion | `glb/sdach_seat.glb` |
| Play area: king in the middle, the two sides in two rows | Distances: the book does not say. Ours (suggested default): each side 2.6 m from the king, 0.62 m between players in a row | `glb/sdach_overview.glb` |

## Roles

- **King (ស្តេច)**: one man or one woman, chosen from the two sides (p.1). How chosen: the book does not say. Sits in the middle on the seat (p.1). Hears each whisper, keeps it secret, and calls «អឿវ!» on a match (p.2). Must judge honestly and fairly (ដោយសច្ចៈនិងយុត្តិធម៌) (p.3).
- **Girls' side**: all the girls (p.1). Sends one girl at a time to whisper a boy's name; sends a girl to the king when a boy has whispered (p.2–3).
- **Boys' side**: all the boys (p.1). Sends one boy at a time to whisper a girl's name; sends a boy to the king when a girl has whispered (p.2–3).
- **Whisperer**: the player sent to whisper (ខ្សឹប) a name. On a match, rides (ដិះ) on the named player's back (p.2).
- **Visitor** (our word): the player the other side sends to the king after a whisper. If they are the named one, they carry the whisperer (p.2).

## Setup

1. Players split into 2 sides: boys on one side, girls on the other (p.1).
2. Choose one man or one woman from the two sides to be the king (p.1). Method: the book does not say; ours (suggested default): the players agree, or random.
3. Place the king in the middle on the seat with a cushion (p.1). Each side stands at its own place (ours (suggested default): two rows facing the king, 2.6 m away).
4. First turn: the book's example starts with the girls' side whispering (p.2). Ours (suggested default): the girls' side starts.

## Play loop

State names are ours.

1. **WHISPER** — the whispering side sends one player to the king. The player whispers (ខ្សឹប) the name of a player on the other side they love (book example: «ក» for a boy, «ខ» for a girl). The whisperer goes back to their place (p.2). Only the king knows the name (p.3). → VISIT.
2. **VISIT** — the other side sends one player to the king (p.2). → JUDGE.
3. **JUDGE** — the king compares the visitor with the secret name.
   - **No match**: nothing happens; the visitor goes back (p.2). → NEXT.
   - **Match**: the king calls out **«អឿវ!»** (the call that gives the game its other name; rules.md gives no other meaning). → RIDE.
4. **RIDE** — the whisperer rides (ដិះ) on the visitor's back to the visitor's side's place, crying **«អឿវ អឿវ»**. Then the visitor puts the whisperer down at the whisperer's side's place (p.2; book example: a girl rides a boy, he puts her down at the girls' place). → NEXT.
5. **NEXT** — 
   - After a match, the other side does the same: it now whispers (p.2–3). → WHISPER (other side).
   - If the named person does not come, the whisperer goes back and "the side sends another player to whisper" (p.3). Which side whispers next is unclear (see Open questions). Ours (suggested default): the whispering side swaps after every whisper.
6. Sides take turns like this until the time comes to stop (p.3). → END.

Calls, exactly as in rules.md:
- «អឿវ!» — said by the king at the moment of a match (p.2).
- «អឿវ អឿវ» — cried by the rider while riding (p.2).

## Legal and illegal actions

- A side may send any of its players to whisper or to visit. Who is chosen: the book does not say how.
- The whisperer may name any player of the other side (p.2).
- The king must call «អឿវ» only on a true match. A biased king (អគតិ) calling «អឿវ» when «ក» was whispered but «ខ» came is the book's example of unfair play (p.3).
- Remedy for a biased king: **a player who is often carried can ask to change the king** (p.3).
- The four kinds of bias the king must avoid (p.3–4):
  - ឆន្ទាគតិ: bias from love;
  - ទោសាគតិ: bias from anger;
  - ភយាគតិ: bias from fear;
  - មោហាគតិ: bias from not knowing.
- No other fouls are in the book.

## Scoring, winning and end of game

The book keeps no score and names no winner. Play goes on until the time comes to stop (p.3).
Ours (suggested default): count the rides each side wins; the game ends after a set number of turns or a time limit.

## Forfeit / penalty for the loser

The "penalty" is built into the play: the named player who came must carry the whisperer on their back (p.2). No other penalty: the book does not say.

## Parameters

| Name | Default | Allowed range | Source |
|---|---|---|---|
| Number of sides | 2 | 2 | book p.1 |
| Number of kings | 1 | 1 | book p.1 |
| Players per side | 4 | 1 or more; any number (book) | ours (suggested default); book p.1 says any number |
| Players sent per whisper | 1 | 1 | book p.2 |
| Visitors sent per whisper | 1 | 1 | book p.2 (one boy is sent) |
| Distance side–king | 2.6 m | the book does not say | ours (suggested default), README |
| Spacing in a row | 0.62 m | the book does not say | ours (suggested default), README |
| Game length | 20 turns | the book does not say | ours (suggested default) |
| "Often carried" threshold to ask for a new king | 3 rides | the book does not say | ours (suggested default); book p.3 says "often" |

## Edge cases

- **Biased king**: a player who is often carried can ask to change the king (p.3). How the new king is chosen: the book does not say. Ours (suggested default): the players vote.
- **Odd or unequal sides**: the book splits by boys and girls, so sides can be unequal (p.1). Nothing else is said.
- **A player leaving**: the book does not say. Ours (suggested default): play on; if the king leaves, choose a new one.
- **Whispered name is the king, or a player not present**: the book does not say. Ours (suggested default): only players present on the other side can be named.
- **Ties**: no scoring in the book, so no ties.

## Open questions

1. Ride direction (p.2): the rider rides "to his side's place", then "he puts her down at the girls' place". Does the carrier walk to his own side first and then on to the girls' place, or straight to the girls' place?
2. After a no-match, which side whispers next? Step 4 says "the side sends another player to whisper"; it is unclear if it is the same side again or the other side.
3. How many visitors may the other side send per whisper? The book shows one; can they try again?
4. How the king is chosen (p.1), and how a new king is chosen when a player asks to change him (p.3).
5. What "often carried" means as a number (p.3).
6. Minimum players, field size and game length are not in the book.
7. The meaning of «អឿវ» beyond being the call and the game's other name is not given in rules.md.
8. A digital game must decide how the king is played (human, or a fair automatic judge). If automatic, the "change the king" rule has no use unless a bias option exists.

## 3D assets

| File | What it shows |
|---|---|
| `glb/sdach_seat.glb` | the king's seat: a low wooden stool with a cushion (p.1) |
| `glb/sdach_overview.glb` | the whole play area: the king in the middle; boys (grey) and girls (blue) in two rows; a girl whispering (p.1–2) |
| `glb/sdach_whisper.glb` | a girl whispers a boy's name in the king's ear (p.2) |
| `glb/sdach_aeuv.glb` | the named boy has come; the king raises his arm and calls «អឿវ!» (p.2) |
| `glb/sdach_ride.glb` | the girl rides on the boy's back (ដិះ) back to his side (p.2) |

Colour code (README): shorts grey = boys, blue = girls, gold = king. Units metres; the king sits at the origin facing +x. Figures are posed, not rigged or animated.

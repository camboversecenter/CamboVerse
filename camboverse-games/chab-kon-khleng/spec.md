# ល្បែងចាប់កូនខ្លែង Chab Kon Khleng: developer spec

A chase game: a mother hen leads a line of chicks round a small fire, they sing, the kite asks for fire, then the kite chases and catches the chick at the back of the line while the hen protects them.

Source: rules.md (book pp.10–14). This spec reorders the rules for developers; rules.md is the reference. **Book p.12 is missing from our scan** (the middle of the hen–kite talk).

## At a glance

| Item | Value |
|---|---|
| Type | group chase: 1 chaser (kite) vs 1 protector (hen) and a linked line (chicks) |
| Players | min: the book does not say (ours (suggested default): 4 = hen + kite + 2 chicks); max: the book does not say ("many" chicks, p.10); typical: the book does not say |
| Teams / roles | 1 mother hen (មេមាន់), many chicks (កូនមាន់), 1 kite (ខ្លែង) (p.10) |
| Place | outdoor at night, round a small fire (p.10–11); field size: the book does not say |
| Equipment | a small fire of twigs and scraps (p.10); a cloth (ក្រមា) tied round each chick's waist (p.10) |
| Typical length | the book does not say; rounds repeat until bedtime (p.14) |
| When played | moonlit nights, Khmer New Year, or free time (p.10) |

## Equipment and field

| Item | Size / count | GLB |
|---|---|---|
| Small fire, lit from twigs and scraps (p.10) | 1. Size: the book does not say (ours) | `glb/chab_fire.glb` |
| Cloth (ក្រមា) tied round each chick's waist, held by the chick behind (p.10) | 1 per chick. Size: the book does not say. The 3D figures hold the waist itself, not a cloth (README) | none (not modelled) |
| Line spacing | the book does not say. Ours (suggested default): 0.5–0.6 m between players | `glb/chab_song.glb` |

## Roles

- **Mother hen (មេមាន់)**: one big, strong player (p.10). How chosen: the book does not say. Leads the line round the fire, leads the song, answers the kite, and protects the chicks during the chase (p.10–14).
- **Chicks (កូនមាន់)**: many players (p.10). Each holds firmly the cloth tied round the waist of the one in front, so it does not slip or tear; they line up behind the hen (p.10). In the chase they keep tight hold and swing left and right following the hen (p.14).
- **Kite (ខ្លែង)**: one player, the bird of prey (p.10). How chosen: the book does not say. Squats by the fire pretending not to care (ធ្វើព្រងើយ), asks for fire, then chases and catches chicks (p.11, 14).

## Setup

1. Choose 1 hen (big and strong), 1 kite, and the rest are chicks (p.10). Method: the book does not say; ours (suggested default): the players agree, or random.
2. Tie a cloth (ក្រមា) round each chick's waist (p.10).
3. Light a small fire from twigs and scraps (p.10).
4. The chicks line up behind the hen, each holding the cloth of the one in front (p.10).
5. The kite squats near the fire (p.11).

## Play loop

State names are ours.

1. **SONG** — the hen leads the line round the fire. Together they sing to the kite (p.10–11). The Khmer is "our reading of the scan, **please check the spelling**" (rules.md). rules.md gives no English meaning; we do not translate it.

   > ចាប់កូនខ្លែង ប្រឡែងកូនអក
   > ពពាយញ៉ែញ៉ក់ កូនអញតែមួយ ។
   > ដឹកអន្លង់ដាំត្រកួន
   > ខ្សាយរត់ពួន ត្រកួនឡើងលាស់ ។
   > ទៀន ១ គូ តាំងយូបាំងព្រះ
   > លើកដៃសំពះ ជួនៗ សុំភ្លើង ។

   Meanwhile the kite squats near the fire, pretending not to care (ធ្វើព្រងើយ) (p.11). → ASK when the song ends.
2. **ASK** — the kite walks up to the fire. The talk (p.11):
   - Kite: **«ជួនៗ សុំភ្លើង!»** (asking for fire; rules.md does not translate ជួនៗ).
   - Hen: **«រលត់»** ("it has gone out").
   - Kite: **«សុំមួយអង្កត់»** ("give me one stick").
   - … the rest of the talk is on the missing p.12 …
   → CHASE when the hen says no chick can be given (p.14).
3. **CHASE** — the kite tries to catch whichever chick is at the back of the line (p.14).
   - The hen works to protect her chicks (p.14).
   - The chicks keep tight hold of each other's waists; the line swings left and right following the hen (p.14).
   - Kite catches the back chick → CAUGHT.
   - A chick slips out of the line because the kite pulled hard and falls to the ground → that chick is safe; the kite must not catch it (p.14). → CHASE.
4. **CAUGHT** — the caught chick leaves the line (where it goes: the book does not say; README shows the kite taking it out of the line). The kite may go on and catch a second, and so on until all are caught, or it may catch only one (p.14). → CHASE, or ROUND END when all chicks are caught.
5. **ROUND END** — when the kite has caught all the chicks, they rest a little, then swap roles and play again, until bedtime (p.14). → SETUP with new roles.

## Legal and illegal actions

- The kite may only try to catch the chick at the back of the line (p.14).
- The hen may block and protect (p.14). Ours (suggested default): the hen may not grab or hit the kite; the book does not say.
- Chicks must keep hold of the waist in front (p.10, 14).
- **The one rule (p.14)**: if a chick slips out of the line because the kite pulled hard and falls to the ground, the kite must not catch it. A catch of a fallen chick does not count.
- What happens if a chick lets go without falling: the book does not say.

## Scoring, winning and end of game

- The book keeps no score. A round ends when the kite has caught all the chicks (p.14).
- Ours (suggested default, from rules.md's app notes): the kite wins a round by catching the last chick in the line; the hen wins by keeping the kite away for a set time.
- The game ends at bedtime (p.14); ours (suggested default): a set number of rounds.

## Forfeit / penalty for the loser

The book does not say. A caught chick is simply out of the line.

## Parameters

| Name | Default | Allowed range | Source |
|---|---|---|---|
| Hens | 1 | 1 | book p.10 |
| Kites | 1 | 1 | book p.10 |
| Chicks | 4 | 2 or more ("many") | book p.10 says many; default 4 is ours (suggested default), as in README |
| Line spacing | 0.55 m | 0.5–0.6 m | ours (suggested default), README |
| Fire count | 1 | 1 | book p.10 |
| Laps of the fire during the song | 1 song | the book does not say | ours (suggested default): the song length |
| Rest between rounds | 10 s | the book does not say ("rest a little") | ours (suggested default) |
| Hen-protect time limit (if used) | 60 s | the book does not say | ours (suggested default) |

## Edge cases

- **Fallen chick**: safe; cannot be caught (p.14). Whether it rejoins the line: the book does not say. Ours (suggested default): it rejoins at the back.
- **Line breaks without a fall**: the book does not say. Ours (suggested default): the chicks behind the break must rejoin before the kite can catch them.
- **Kite catches only one**: the book allows this (p.14) but does not say whether the round then ends.
- **Role swap**: the book says "swap roles" (p.14) but not who becomes what. Ours (suggested default): the first chick caught becomes the kite; the old kite becomes the hen or a chick.
- **A player leaving**: the book does not say.

## Open questions

1. **Book p.12 is missing**: the rest of the hen–kite talk, and the exact trigger for the chase.
2. The song is "our reading of the scan, **please check the spelling**" (rules.md).
3. No English meaning of the song, or of ជួនៗ, is in rules.md.
4. How the hen and kite are chosen at the start, and who takes which role at the swap.
5. Where caught chicks go, and whether they play again in the same round.
6. Does the round end if the kite catches only one (p.14 says it "may catch only one")?
7. Can the kite catch any chick, or only the very last one each time?
8. Can the hen touch or push the kite?
9. What "catch" means (touch, hold, or pull out of the line).
10. A digital game needs a chase time limit; the book has none.

## 3D assets

| File | What it shows |
|---|---|
| `glb/chab_fire.glb` | the small fire: twigs leaning together, flames and embers (p.10–11) |
| `glb/chab_song.glb` | the hen leads her 4 chicks round the fire, singing; the kite squats by the fire (p.10–11) |
| `glb/chab_ask.glb` | the kite stands at the fire and asks «ជួនៗ សុំភ្លើង!»; the hen answers (p.11) |
| `glb/chab_chase.glb` | the kite lunges for the last chick; the hen spreads her arms; the line swings away (p.14) |
| `glb/chab_caught.glb` | the kite has caught the last chick and takes it out of the line (p.14) |

Colour code (README): shorts red-brown = hen, blue = chicks, grey = kite. Units metres; the fire is at the origin. Figures are posed, not rigged or animated.

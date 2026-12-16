# ល្បែងរាវបង្កង Reav Bangkang: developer spec

A listening game for children. Two players are blindfolded: one knocks a bamboo tube or coconut shell and slips away quietly; the other listens and tries to catch him. A catch swaps the roles.

Source: rules.md (book pp.64–65). This spec reorders the rules for developers; rules.md is the reference.

## At a glance

| Item | Value |
|---|---|
| Type | 1-v-1, inside a group of onlookers |
| Players | Any number (p.64). Two play at a time; the rest watch. Minimum 2; no maximum. |
| Teams / roles | Knocker, groper, onlookers |
| Place | Outdoors (by day, or on a moonlit night) (p.64). Field size not given. The 3D files use a ring of onlookers of radius 3 m (ours). |
| Equipment | Two blindfolds (krama or cloth); one bamboo tube (បំពង់ឫស្សី) or coconut shell (ត្រឡោកដូង) (p.64). |
| Typical length | The book does not say. |
| When played | By boys and girls, small or big, for fun, on a moonlit night or by day (p.64). No season given. |

## Equipment and field

| Item | Count | Size / make | Source | GLB |
|---|---|---|---|---|
| Blindfold | 2 | A krama or a cloth, tied so the eyes are fully covered (p.64). Shown as a red band in 3D. | p.64; README | `glb/bangkang_knock.glb`, `glb/bangkang_grope.glb`, `glb/bangkang_catch.glb` |
| Bamboo tube (បំពង់ឫស្សី) | 1 (or the shell) | For knocking (p.64). Size ours. | p.64; README | `glb/bangkang_gear.glb` |
| Coconut shell (ត្រឡោកដូង) | 1 (or the tube) | For knocking (p.64). Size ours. | p.64; README | `glb/bangkang_gear.glb` |
| Play area | — | Not given. Ours: onlookers stand in a ring of radius 3 m round the origin (README). | README | all scene GLBs |

## Roles

- **Knocker:** blindfolded. Holds the tube or shell. Knocks once here, once there, and after each knock moves away fast without letting his footsteps be heard (pp.64–65).
- **Groper:** blindfolded. Listens, and springs toward each knock or footstep to catch the knocker, using any trick he likes (p.65).
- **Onlookers:** the other children. They watch (README, from the book's picture). The book gives them no task.
- **How chosen:** who knocks first and who gropes first is not fixed; the players agree among themselves (p.65).

## Setup

1. Many children gather (p.64). Ours (suggested default): they stand in a ring of radius 3 m.
2. The players agree who will be the first knocker and the first groper (p.65).
3. Both are blindfolded with a krama or cloth, tied so the eyes are fully covered (p.64).
4. The knocker takes the bamboo tube or coconut shell (p.64).
5. The two are let go inside the play area to grope for each other (p.64).

## Play loop

The book gives no calls, songs or spoken words for this game.

1. **Knocker free** → the knocker knocks once, at a spot he chooses (p.64). → *Knock heard*.
2. **Knock heard** → the knocker moves away fast, without letting his footsteps be heard. At the same time the groper springs toward the spot of the knock, or near it, and grabs (pp.64–65). → *Grab*.
3. **Footsteps heard** (at any time) → the groper springs toward the footsteps too (p.65). → *Grab*.
4. **Grab**:
   - Groper touches/holds the knocker → *Catch*.
   - Groper misses → back to step 1.
5. **Catch** → the two swap: the groper becomes the knocker (p.65). → back to step 1 with the new roles.
6. **Stop** → they play this way until they stop (p.65).

## Legal and illegal actions

- **Knocker may:** knock anywhere, once at a time; move anywhere after the knock (p.64).
- **Knocker must:** move away after each knock, trying not to be heard (p.64).
- **Groper may:** spring and grab using any trick he likes (p.65); follow knocks and footsteps (p.65).
- **Both must:** keep the blindfold on with the eyes fully covered (p.64).
- **Fouls and penalties:** the book does not say. Ours (suggested default): a knocker who does not knock for a set time must knock; a blindfold that slips stops play until it is retied.

## Scoring, winning and end of game

- If the groper **cannot catch** the knocker, the knocker wins (p.65).
- If the groper **catches** him, they swap roles (p.65).
- The game goes on until the players stop (p.65). There is no overall score or end in the book.
- Ours (suggested default, from the rules.md app notes): a round has a timer. No catch before time runs out → a win for the knocker. Count knocker wins and catches, for fun only.

## Forfeit / penalty for the loser

The book does not say. The only effect of being caught is that the roles swap (p.65).

## Parameters

| Name | Default | Allowed range | Source |
|---|---|---|---|
| Players in total | 10 | 2 or more, any number | book p.64 (the 10 default is ours: 2 players + 8 onlookers, as in the 3D files) |
| Blindfolded players | 2 | 2 | book p.64 |
| Knocking objects | 1 | 1 (tube or shell) | book p.64 |
| Knocks per move | 1 | 1 | book p.64 ("once here, once there") |
| Onlooker ring radius | 3 m | — | ours (README) |
| Onlookers in the 3D files | 8 | — | ours (README) |
| Round time (no catch = knocker wins) | 60 s | — | ours (suggested default) |
| Max time between knocks | 10 s | — | ours (suggested default) |

## Edge cases

- **Who starts:** not fixed; agreed among the players (p.65). Ours (suggested default, for an app): random.
- **Groper never catches:** the knocker wins (p.65). The book sets no time; the timer is ours.
- **Knocker leaves the play area:** the book does not say. Ours (suggested default): the onlooker ring is the edge; onlookers gently turn him back.
- **Changing players:** the book only says the groper and knocker swap after a catch. How onlookers get a turn is not given. Ours (suggested default): after a knocker win, two new players are blindfolded.
- **A player leaving:** the book does not say.

## Open questions

1. The other name in the footnote, **ល្បែងអាខ្វាក់អាខ្វិន**, is our reading of the scan. Please check.
2. What counts as a catch (touch, or hold) is not defined.
3. When exactly the knocker "wins": there is no time limit or count in the book.
4. Whether the knocker is allowed to stand still or must keep moving.
5. How many knocks are allowed, and how often.
6. Play-area size and boundaries.
7. How onlookers rotate into play.
8. Do onlookers have any role (silence, keeping the players safe)?

## 3D assets

| File | What it shows |
|---|---|
| `glb/bangkang_gear.glb` | A bamboo tube and a coconut shell (p.64) |
| `glb/bangkang_knock.glb` | The knocker bends to knock the tube on the ground; the groper turns toward the sound (p.64) |
| `glb/bangkang_grope.glb` | The knocker slips away; the groper springs to where he heard the knock. A hidden coconut-shell marker shows where the knock was (p.64) |
| `glb/bangkang_catch.glb` | The groper catches the knocker by the shoulder; they swap roles (p.65) |

Colour codes: knocker gold, groper blue, onlookers grey; the red band is the blindfold. Units are metres; eight onlookers in a ring of radius 3 m round the origin (glTF Y-up).

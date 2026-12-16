# ល្បែងលាក់ធ្យូង Leak Tyoung: developer spec

A group guessing game: a hider leaves a lump of charcoal in one sitter's cupped hands, and a guesser reads the sitters' faces to say who holds it.

Source: rules.md (book pp.76–78). This spec reorders the rules for developers; rules.md is the reference.

## At a glance

| Item | Value |
|---|---|
| Type | Group guessing game with rotating roles (no teams) |
| Players | min 4 (p.76), max: the book does not say, typical 4 (2 sitters, 1 hider, 1 guesser) |
| Teams / roles | 2 sitters, 1 hider, 1 guesser (p.77; the number of non-sitting players is our reading, please check). Boys play with boys, girls with girls (p.76). |
| Place | Outdoors, by day only: in the shade of a tree, or in an open place on a cool day (p.76). No field size. |
| Equipment | One small lump of charcoal (ធ្យូង), or a pebble (p.77) |
| Typical length | The book does not say. They go on "until they stop" (p.77). |
| When played | By bigger boys or girls in their free time, only by day (p.76). No season or festival is given. |

## Equipment and field

| Item | Count | Size / make | Source | GLB |
|---|---|---|---|---|
| Charcoal (ធ្យូង) | 1 | A small lump of charcoal, or a pebble. Our lump is ~0.03 m (ours). | p.77; README | `glb/tyoung_charcoal.glb` |
| Place | 1 | Shade of a tree, or an open place on a cool day; no size given. | p.76 | `glb/tyoung_set.glb` |

## Roles

- **Sitter (×2):** sits with both legs stretched out (សណ្ដូកជើង), in a row, and lays both hands **palm-down or cupped on the knees** (p.76). Receives (or not) the charcoal and keeps a straight face. A sitter who held the charcoal when the guess is right gets up and becomes the next guesser (p.77).
- **Hider (×1):** one of the non-sitting players. Holds the charcoal, goes to each sitter's hands one pair at a time, pretends to drop it in, and quickly leaves it in one (p.77).
- **Guesser (×1):** "another player" (p.77). Watches the sitters' faces and points at the one he thinks holds the charcoal, saying «ធ្យូងនៅលើអ្នកនេះ» (p.77).
- **How roles are first chosen:** the book does not say. Ours (suggested default): random.

## Setup

1. Gather at least 4 players: boys with boys, girls with girls (p.76).
2. **Two players sit** with both legs stretched out (សណ្ដូកជើង), in a row, side by side, hands palm-down or cupped on their knees (p.76; the picture shows them side by side).
3. One non-sitting player takes the charcoal: he is the hider. The picture shows him kneeling beside the sitters' legs (p.76).
4. Another player is the guesser (p.77). Ours (from README, the 3D scene): he stands in front of the sitters' feet.
5. How the first hider and guesser are chosen is not stated. Ours (suggested default): random.

## Play loop

1. **Hide** → the hider goes to the sitters' cupped hands **one pair at a time**, opening them as if about to drop the charcoal in, and **quickly** leaves it in one of them → *hidden* (p.77).
2. **Hidden** → the guesser watches the sitters' faces, then points at one sitter and says **«ធ្យូងនៅលើអ្នកនេះ»** ("the charcoal is on this one") → *reveal* (p.77). Said once, when the charcoal has been hidden, while pointing.
3. **Reveal: right** (p.77) →
   - the guesser takes the charcoal and becomes the **hider**;
   - the sitter who held the charcoal **gets up** and becomes the **guesser**;
   - the old hider **sits down** in that sitter's place;
   - → back to *hide*.
4. **Reveal: wrong** → the hider keeps the charcoal and hides it again; the roles do not change → back to *hide* (p.77).
5. They go on this way until they stop (p.77).

## Legal and illegal actions

- **May (hider):** fake a drop into every pair of hands; leave the charcoal quickly in any one pair (p.77).
- **Must (hider):** visit the sitters one pair at a time (p.77).
- **Must (sitters):** sit with legs stretched out and hands on the knees (p.76).
- **Must (guesser):** point at one sitter and say «ធ្យូងនៅលើអ្នកនេះ» (p.77).
- **What happens on a foul:** the book names no fouls and no penalty. Ours (suggested default): a sitter who shows or drops the charcoal counts as a right guess.

## Scoring, winning and end of game

The book gives no score and no winner. It is for fun and to practise reading faces (pp.77–78). The game ends when the players stop (p.77).

Ours (suggested default, from the rules.md app notes): count right guesses; for fun only.

## Forfeit / penalty for the loser

The book does not say.

## Parameters

| Name | Default | Allowed range | Source |
|---|---|---|---|
| Players | 4 | 4 or more | book p.76 |
| Sitters | 2 | 2 (the app notes allow "two or more" AI sitters, ours) | book p.76 |
| Hiders | 1 | 1 | book p.77 |
| Guessers | 1 | 1 | book p.77 (number of non-sitters: our reading; please check) |
| Charcoal size | 0.03 m | small lump | ours (README) |
| Sitter spacing | 0.56 m apart (y = ±0.28) | any | ours (README) |
| Guesses per game | until the players stop | 1 and up | book p.77 (app limit ours, suggested default: 10 rounds) |

## Edge cases

- **Wrong guess:** the hider keeps the charcoal and hides again; the guesser stays the guesser (p.77).
- **More than 4 players:** the book does not say what the others do. Ours (suggested default): they watch and wait, and join as guesser in turn.
- **Hands palm-down:** the book allows palm-down or cupped hands (p.76); how the charcoal is left under palm-down hands is not described.
- **Mixed boys and girls:** the book says boys with boys, girls with girls (p.76). In an app this is not enforced (ours).
- **A player leaving:** the book does not say. Ours (suggested default): play on while 4 remain.
- **Dispute about who holds the charcoal:** the sitters open their hands to show it. Ours (suggested default).

## Open questions

1. The number of non-sitting players on p.77 is hard to read: "of the players who are not sitting (our reading of the number; please check)".
2. A word in the last paragraph: "like the work of investigators (our reading of one word; please check)".
3. With more than 4 players, what do the extra players do?
4. How are the first hider and guesser chosen?
5. With palm-down hands, how is the charcoal left?
6. Does the guesser keep guessing after a wrong guess, or does someone else guess? The book only says the hider hides again.
7. Is there a limit on the time to hide or to guess?

## 3D assets

| File | What it shows |
|---|---|
| `glb/tyoung_charcoal.glb` | The lump of charcoal (p.77). |
| `glb/tyoung_set.glb` | Two sitters with hands cupped on their knees; the hider kneels beside them and shows the charcoal; the guesser stands by (pp.76–77). |
| `glb/tyoung_hide.glb` | The hider's hands are over one sitter's hands, leaving the charcoal there (p.77). |
| `glb/tyoung_guess.glb` | The guesser points at one sitter: «ធ្យូងនៅលើអ្នកនេះ» (p.77). |

Notes (README): the hider has gold shorts, the guesser grey, the sitters blue (a colour code, not clothing). Units are metres, Blender Z-up (glTF Y-up after export). The sitters sit side by side at x = 0, y = ±0.28, legs toward +x; the hider kneels at −y; the guesser stands at +x. The faces have no expressions, so the "reading faces" part is not shown.

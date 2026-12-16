# ល្បែងគ្របមាន់ Grob Moan: developer spec

A team guessing game, boys against girls: each side hides one player under a cloth; the other side makes the hidden "chicken" crow and must guess who it is by voice. People play the chickens; no animals take part. In some places it is called ល្បែងលាក់មាន់ ("hide the chicken").

Source: rules.md (book pp.26–28). This spec reorders the rules for developers; rules.md is the reference.

## At a glance

| Item | Value |
|---|---|
| Type | Team vs team (boys' side vs girls' side), voice-guessing |
| Players | min 8, max no limit ("or more"), typical 8 or 10 (book p.26) |
| Teams / roles | 2 sides: boys and girls. Each side has 1 hidden "chicken" per round; the rest knock, listen and guess |
| Place | The book does not say indoor/outdoor or size. Played in villages and towns, on moonlit nights (p.26) |
| Equipment | A sarong (សំពត់) or a kroma to cover each chicken, head to foot (p.26) |
| Typical length | The book does not say. Played "until they agree to stop" (p.27) |
| When played | Free time, on moonlit nights (p.26). No festival stated |

## Equipment and field

| Item | Size / count | GLB |
|---|---|---|
| Cover: sarong (សំពត់) or kroma | 2 (one per chicken), big enough to cover a crouching player head to foot | `glb/grob_covered.glb` (shape and colour are ours) |
| Players | 8, 10 or more | `glb/grob_setup.glb`, `glb/grob_knock.glb`, `glb/grob_reveal.glb` |
| Field | The book does not say. In the 3D: chickens crouch at x = ±0.95 m facing each other; sides stand at x = ±2.3 m | `glb/grob_setup.glb` |

Colour code in the 3D: girls blue shorts, boys grey. Both covers are the same plain colour so they give nothing away.

## Roles

- **Rooster (មាន់ឈ្មោល):** the boys' chicken. One boy, covered head to foot, crouching. Crows «កិកកិកែកឹត» in a disguised voice when knocked.
- **Hen (មាន់ញី):** the girls' chicken. One girl, covered the same way. Crows the same.
- **Boys' side:** the boys not under the cover. One boy knocks on the hen; the boys listen and call a name.
- **Girls' side:** the girls not under the cover. They knock on the rooster, listen and call a name.
- **How the chickens are chosen:** "they choose one boy and one girl from among the two sides" (p.26). The method is not stated. The choice must be hidden from the other side so nobody can tell who is under the cover.

## Setup

1. Split into two sides: boys and girls (8 or 10 players or more in all).
2. Choose one boy and one girl to be the chickens (hidden from the guessing side).
3. Cover each with a sarong or kroma, head to foot.
4. The two chickens crouch face to face. The boys' one is the rooster; the girls' one is the hen.
5. Who starts: the boys knock on the hen first (p.27).

## Play loop

1. **State `HEN_KNOCK`.** A boy knocks on the hen to make it crow. The hen crows **«កិកកិកែកឹត»** (the chicken's crow), disguising her voice. If the boys cannot make it out, they may knock again: up to three crows in all. → `BOYS_GUESS`
2. **State `BOYS_GUESS`.** The boys call out the name of the girl they think it is, then lift the cover.
   - Right: the boys take that chicken (the hen) as theirs.
   - Wrong: the book does not say what happens.
   → `ROOSTER_KNOCK`
3. **State `ROOSTER_KNOCK`.** The girls knock on the rooster; it crows «កិកកិកែកឹត» the same way (up to three times, same rule as the hen). → `GIRLS_GUESS`
4. **State `GIRLS_GUESS`.** The girls call the name of the boy they think it is (and lift the cover).
   - Right: the boys give back the hen they took.
   - Wrong: the boys take that hen too (our reading of the last line of p.27; please check).
   → `TALLY`
5. **State `TALLY`.** Count chickens per side. If one side has lost all its chickens, or the other has many, → `END`. Otherwise choose new chickens → `HEN_KNOCK`.
6. **State `END`.** The side with the most chickens wins. Then they set up again, and play until they agree to stop.

## Legal and illegal actions

- May: knock on the other side's chicken to make it crow; ask for up to three crows before guessing; disguise the voice while crowing.
- The chickens must be covered so nobody can tell who it is.
- Foul: the book names no fouls. Suggested default (ours): peeking under the cover before the guess, or a fourth crow, is a foul and counts as a wrong guess.

## Scoring, winning and end of game

- A chicken is won by a right guess (p.27). The girls' right guess makes the boys give back the hen; their wrong guess lets the boys take it too (please check).
- The side that guesses right more often wins more chickens.
- The game ends when one side has lost all its chickens, or the other has many; the side with the most chickens wins (p.27).
- Suggested default (ours): end after a set number of rounds, as rules.md's app notes suggest; the side with more chickens wins.

## Forfeit / penalty for the loser

The book does not say.

## Parameters

| Name | Default | Allowed range | Source |
|---|---|---|---|
| Players | 10 | 8 or more | book p.26 |
| Sides | 2 (boys, girls) | 2 | book p.26 |
| Chickens per round | 2 (one per side) | 2 | book p.26 |
| Crows per guess | up to 3 | 1–3 | book p.27 |
| Guesses per crow set | 1 name | 1 | book p.27 |
| Starting chickens per side | 5 (half the players) | — | ours (suggested default); the book does not say |
| "Many" chickens to win | the book does not say; suggested 8 | — | ours (suggested default) |
| Rounds per game | 10 | 1 or more | ours (suggested default) |
| Chicken spacing | 1.9 m (x = ±0.95 m) | — | 3D layout, ours |

## Edge cases

- Odd sides (more boys than girls or the reverse): the book does not say. Mixed sides are not mentioned; the sides are boys and girls.
- Boys guess wrong: the book does not say. Suggested default (ours): nothing changes hands for that guess.
- A side has no chicken left to give back: the book does not say. Suggested default (ours): nothing is given back.
- Tie at the end: the book does not say. Suggested default (ours): play one more round.
- A player leaves: the book does not say.

## Open questions

1. The last line of p.27 (girls wrong → the boys take that hen too) is our reading (please check).
2. What a "chicken" is when counting: a player won to the other side, or a point? The book does not say if won players change sides.
3. What happens when the boys guess wrong is not stated.
4. How many chickens each side starts with is not stated.
5. "Until the other has many": how many is not stated.
6. How the two chickens are chosen (and kept secret) is not stated.
7. Whether both sides guess every round with the same two chickens, or roles alternate, is only partly clear: the boys guess first, then the girls.
8. Place (indoor/outdoor) and field size are not stated.
9. No fouls or penalty are stated.

## 3D assets

| File | What it shows |
|---|---|
| `glb/grob_covered.glb` | one "chicken": a player crouching under a sarong, covered head to foot (p.26) |
| `glb/grob_setup.glb` | the two covered chickens face to face; the girls' side and the boys' side stand behind them (p.26) |
| `glb/grob_knock.glb` | a boy knocks on the girls' chicken to make it crow; two boys listen with a hand to the ear (p.27) |
| `glb/grob_reveal.glb` | after the guess, a boy lifts the cover to show who it is; another boy points (p.27) |

Metres, glTF Y-up. Figures are posed mannequins, not rigged or animated; a covered player is inside the cover. Shows people only.

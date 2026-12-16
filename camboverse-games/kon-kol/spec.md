# ល្បែងកូនគោល Kon Kol: developer spec

A team game with hooked sticks and a light wooden ball. Each side drives the ball over its own goal line. Every round starts with a «កែ» face-off at the middle line.

Source: rules.md (book pp.60–63). This spec reorders the rules for developers; rules.md is the reference.

## At a glance

| Item | Value |
|---|---|
| Type | Team vs team, field game with sticks and a ball |
| Players | 2–4 per side, or more; both sides the same size (p.61). Total: 4 minimum; no maximum given. Typical: 3 per side (ours). |
| Teams / roles | Two equal sides. One face-off player per side each round. Everyone else is a field player. |
| Place | Outdoors. A dry rice field or a wide yard (p.60). Size not given; 24 m between goals and 10 m wide is ours (README). |
| Equipment | One hooked stick (ដំបង) per player; one ball (កូនគោល). An ember ball at night (p.60). |
| Typical length | The book does not say. |
| When played | Young men, young women and older children, in the dry season after the harvest, or at the New Year (p.60). In some places, as a rite to drive away evil spirits when sickness comes to the village (p.60). |

## Equipment and field

| Item | Count | Size / make | Source | GLB |
|---|---|---|---|---|
| Stick (ដំបង) | 1 per player | Bamboo root or similar wood, as thick as a child's wrist, with a well-bent hook at the end (p.60). Length ~1 m with a small hook is ours. | p.60; README | `glb/kol_gear.glb` |
| Day ball (កូនគោល) | 1 | Light, round, carved from wood (p.60). ~0.10 m across is ours. | p.60; README | `glb/kol_gear.glb` |
| Night ball | 1 (instead of the day ball) | A ball that holds fire (an ember ball), so it glows as it flies (p.60). | p.60 | `glb/kol_gear.glb` |
| Field | 1 | Dry rice field or wide yard. A middle line splits it. Each side has a goal at its own end: a field dike or a mark on the ground (pp.60–61). 24 m goal to goal, 10 m wide, middle line at x = 0, goals at x = ±12 m: ours. | pp.60–61; README | `glb/kol_drive.glb`, `glb/kol_kae.glb` |

## Roles

- **Face-off player:** one from each side stands at the middle line for the «កែ» start (p.61). The book does not say how he is chosen.
- **Field players:** all others. They strike or kick the ball toward their own side's goal (pp.61–62).
- Side A (grey shorts) drives toward +x; side B (blue shorts) drives toward −x. This direction is ours (README).

## Setup

1. Mark a middle line across the field, and a goal at each end (a field dike or a mark on the ground) (pp.60–61).
2. Form two sides with the same number of players, 2–4 each or more (p.61).
3. Each side owns the goal at its own end (p.61). Ours (suggested default): side A owns the +x goal, side B the −x goal.
4. Each player takes a hooked stick (p.60).
5. Set the ball in the middle of the middle line (p.61). By day, the wooden ball; at night, the ember ball (p.60).
6. One player from each side stands at the middle line, face to face (p.61). Who goes is not fixed by the book. Ours (suggested default): each side picks; in an app, rotate.
7. Ours (suggested default): the other players stand on their own half, not behind a striker.

## Play loop

1. **Face-off** → the two face-off players lift their sticks and cross them three times, calling **«កែ»** each time (no meaning given; it is the start call) (pp.61–62). → *Strike*.
2. **Strike** → after the third «កែ», both strike for the ball, from right to left, each trying to send it toward his own side's goal (p.62). → *Open play*.
3. **Open play** → all players strike the ball with sticks or kick it with the foot, driving it toward their own goal (p.62).
   - Hand touch → the play is void → back to step 1 with the same face-off at the middle (p.62).
   - Ball crosses a side's own goal → *Round won* by that side (p.62).
4. **Round won** → count one round for that side. Put the ball back in the middle → back to step 1 (pp.62–63).
5. **End** → when the players stop, count the rounds each side has won (p.63).

## Legal and illegal actions

- **Allowed:** striking the ball with the stick; kicking the ball with the foot (p.62).
- **Foul, hand touch:** touching the ball with the hand makes the play void. The two face-off players start again with «កែ» (p.62).
- **Forbidden (ត្រណម; our reading of the scan, please check):** standing or going behind a striker, because a swinging stick is dangerous (p.62). The book gives no penalty. Ours (suggested default, from the rules.md app notes): a free «កែ» to the other side.

## Scoring, winning and end of game

- A side wins a round when it drives the ball over its own goal (p.62).
- After each round, restart from the middle with «កែ» (p.62).
- At the end, count the rounds each side has won (p.63). The book does not say when the game ends.
- The game is for honour and fun only; there are no stakes (p.63).
- Ours (suggested default): the first side to 5 rounds, or the most rounds after 10 minutes.

## Forfeit / penalty for the loser

None. The game is played for honour and fun; there are no stakes (p.63).

## Parameters

| Name | Default | Allowed range | Source |
|---|---|---|---|
| Players per side | 3 | 2–4 or more; equal sides | book p.61 (the 3 default is ours) |
| Sticks | 1 per player | — | book p.60 |
| Balls in play | 1 | 1 | book pp.60–61 |
| «កែ» stick crosses / calls | 3 | 3 | book pp.61–62 |
| Field length (goal to goal) | 24 m | — | ours (README) |
| Field width | 10 m | — | ours (README) |
| Middle line position | x = 0 | — | ours (README) |
| Goal lines | x = ±12 m | — | ours (README) |
| Stick length | 1 m | — | ours (README) |
| Stick thickness | a child's wrist | — | book p.60 |
| Ball diameter | 0.10 m | — | ours (README) |
| Rounds to win the game | 5 | — | ours (suggested default) |
| Game time | 10 min | — | ours (suggested default) |

## Edge cases

- **Hand touch:** void play, restart with «កែ» at the middle (p.62).
- **Standing behind a striker:** forbidden (p.62); the free «កែ» penalty is ours.
- **Tie at the end:** the book does not say. Ours (suggested default): play one more round.
- **Ball leaves the field at the sides:** the book does not say. Ours (suggested default): restart with «កែ» at the middle.
- **Unequal sides / a player leaving:** the sides must be the same size (p.61). Ours (suggested default): the bigger side drops a player.
- **Night play:** use the ember ball (p.60).
- **Variant (p.63):** in some places the ball is a coconut husk, kicked with the feet instead of struck with sticks.

## Open questions

1. The other name **ល្បែងប្រដំ** is our reading of the scan. Please check.
2. The word **ត្រណម** (forbidden) is our reading of the scan. Please check.
3. Each side drives the ball over **its own** goal (p.62), not the opponent's. This is as rules.md reads; confirm it with the book, since a developer may expect the opposite.
4. "From right to left" at the strike (p.62): does it mean the swing direction for both players, or something about the field? Unclear.
5. Who takes the face-off each round, and how chosen.
6. No penalty is given for standing behind a striker.
7. When the game ends, and what happens on a tie.
8. Field size, stick length and ball size are not in the book.
9. What happens if the ball goes out at the sides.
10. How the ember ball is made, and its safety rules, are not given.
11. The meaning of «កែ» is not given.

## 3D assets

| File | What it shows |
|---|---|
| `glb/kol_gear.glb` | Two hooked sticks, the day ball (wood) and the night ball (ember, glowing) (p.60) |
| `glb/kol_kae.glb` | The start: two players cross sticks overhead at the middle line, ball in the middle (pp.61–62) |
| `glb/kol_strike.glb` | After the third «កែ», both bend to strike the ball (p.62) |
| `glb/kol_drive.glb` | A grey player drives the ball toward the +x goal line; others run after it (pp.62–63) |

Colour codes: side A grey (drives toward +x), side B blue (drives toward −x). Units are metres; middle line at x = 0, goals at x = ±12 (glTF Y-up).

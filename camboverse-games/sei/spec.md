# ល្បែងសី Sei: developer spec

A kicking game for men in a ring of partners: keep a ball or shuttlecock in the air by kicking or striking it, without letting it touch the ground. There are three kinds of sei, each played a little differently.

Source: rules.md (book pp.50–55). This spec reorders the rules for developers; rules.md is the reference.

## At a glance

| Item | Value |
|---|---|
| Type | Group circle, played in pairs inside the ring (partners face each other). Co-operative: there is no opponent. |
| Players | សីមីលោង: 4 or 5 (p.50). សីដក់: the book does not give a count. It is played "the same way as សីមីលោង" (p.52). សីពែន: 2 or more (p.53). Typical: 4–5. |
| Teams / roles | Pairs of partners. One holder who starts the play. Everyone else is a kicker. |
| Place | Outdoors. The sala yard (ទីវាល), or the temple grounds at festivals (p.50). Ring size: "big or small as the number needs" (p.50). Our 3D ring has a radius of 1.4–1.5 m (README). |
| Equipment | One sei: សីមីលោង (rattan mesh ball), សីដក់ (bigger mesh ball) or សីពែន (feathered shuttlecock). |
| Typical length | The book does not say. |
| When played | Young men or old men, in the cool of the afternoon, after the harvest, or at festivals in the temple grounds (p.50). |

## Equipment and field

| Item | Count | Size / make | Source | GLB |
|---|---|---|---|---|
| សីមីលោង (Sei Mi Long) | 1 | Strips of rattan (ផ្ដៅ) or (រពាក់) woven into an open mesh. Round, about the size of a small coconut shell (book p.50). The 3D model is ~0.11 m across; this size is ours. | p.50; README | `glb/sei_three.glb` |
| សីដក់ (Sei Dak) | 1 | Rattan strips like សីមីលោង, but a little bigger, with bigger holes (book p.52). The 3D model is ~0.15 m across; this size is ours. | p.52; README | `glb/sei_three.glb` |
| សីពែន (Sei Pen) | 1 | 3–4 round layers of leather or fish scale, stacked, with a hole in the middle. 4–5 feathers of a good length are pushed through the hole, pulled out a little and tied firmly (book p.53). The 3D model has 5 feathers; the base and feather sizes are ours. | p.53; README | `glb/sei_three.glb` |
| Field | — | An open yard. A ring of players, sized to the number of players. The book gives no size. The 3D ring has a radius of 1.4–1.5 m (ours). | p.50; README | `glb/sei_milong.glb`, `glb/sei_pen.glb` |

## Roles

- **Holder:** the player who has the sei at the start, or who picks it up after it falls. He throws it to his partner to start play. The book does not say how the first holder is chosen.
- **Partner:** the player standing opposite. He takes the throw with the allowed body part and kicks it up.
- **Kicker (every player):** stays ready all the time. Whoever the sei falls near kicks it up again and tries to send it to his own partner (pp.51–52).

## Setup

1. Pick the kind of sei: សីមីលោង, សីដក់ or សីពែន.
2. Gather the players: 4 or 5 for សីមីលោង (p.50); 2 or more for សីពែន (p.53).
3. Split the players into pairs (p.50).
4. The players stand in a ring, sized to the number of players. Partners stand facing each other across the ring (pp.50, 53).
5. Give the sei to one player, the holder. The book does not say how he is chosen. Ours (suggested default): pick at random.

## Play loop

The book gives no calls, songs or spoken words for this game.

**សីមីលោង (pp.50–52)**
1. **Start:** the holder has the sei → he throws it to his partner → *in the air*.
2. **In the air, near the partner:** the partner takes it with the foot and kicks it high → *in the air*.
3. **In the air, falling:** the player it falls near kicks it up again, trying to send it to his own partner. Sometimes it reaches the partner; sometimes it goes to another player → *in the air*.
4. Repeat step 3. The players kick in turn.
5. **The sei touches the ground:** the book does not describe this case for សីមីលោង. Ours (suggested default): use the សីពែន rule below. The player it fell near picks it up and becomes the holder → back to step 1.

**សីដក់ (p.52)**
- Same loop as សីមីលោង, but the sei is struck with the elbow (our reading of the scan; please check), the knee, the shoulder and the head, not kicked with the foot.

**សីពែន (pp.53–55)**
1. **Start:** the holder throws the sei to his partner → *in the air*.
2. **In the air, near the partner:** the partner takes it on the sole of the foot. He lifts the leg and turns the foot so the sole faces up, as if sitting cross-legged (ពែន). He kicks it straight up → *in the air*.
3. **In the air, falling:** whoever it falls near kicks it on. If it comes back to the same kicker, he takes it again → *in the air*.
4. **Miss, or it falls too far from everyone:** it lands on the ground → *on the ground*.
5. **On the ground:** the player it fell near picks it up and becomes the holder. He throws it to his partner to start again → back to step 1.
6. Sometimes two players both think a falling sei is theirs and run into each other (p.55). This is part of the play; there is no rule for it.

## Legal and illegal actions

- **សីមីលោង:** kick with the foot (p.50).
- **សីដក់:** strike with the elbow (our reading of the scan; please check), the knee, the shoulder and the head (p.52).
- **សីពែន, allowed:** the sole of the foot, the ankle (our reading of the scan; please check), the heel, the elbow, the knee, the head and the shoulder (p.55).
- **សីពែន, not allowed:** the top of the foot, or the palm of the hand (p.55).
- **What happens on a foul:** the book does not say. Ours (suggested default): treat a forbidden touch like a drop. The sei is dead, and the player it fell near restarts with a throw to his partner.
- **Any player may play the sei** when it falls near him, not only the partner (pp.51–52).

## Scoring, winning and end of game

The book does not say. It gives no score, no winner and no end. Skilled players keep the sei up a long time (p.55).

Ours (suggested default, from the rules.md app notes):
- Count the touches before the sei hits the ground. The best run is the score (co-operative, or one score per pair).
- Partner bonus: extra points for a touch that reaches your own partner.
- End: after a set time or a set number of drops.

## Forfeit / penalty for the loser

The book does not say.

## Parameters

| Name | Default | Allowed range | Source |
|---|---|---|---|
| Players, សីមីលោង | 4 | 4–5 | book p.50 |
| Players, សីដក់ | 4 | 4–5 | ours (suggested default); the book says "the same way as សីមីលោង", p.52 |
| Players, សីពែន | 4 | 2 or more | book p.53 (the 4 default is ours, from `sei_pen.glb`) |
| Players per pair | 2 | 2 | book pp.50, 53 |
| Ring radius | 1.5 m | 1.4–1.5 m in the 3D files; the book says "big or small as the number needs" | ours (README) |
| សីមីលោង diameter | 0.11 m | "about the size of a small coconut shell" | ours (README); book p.50 |
| សីដក់ diameter | 0.15 m | "a little bigger" than សីមីលោង | ours (README); book p.52 |
| សីពែន layers of leather or fish scale | 3 | 3–4 | book p.53 |
| សីពែន feathers | 5 | 4–5 | book p.53 (the 5 default is from README) |
| Touches before a drop | — | — | the book does not give one; counting touches is ours |
| Partner bonus | +1 | — | ours (suggested default) |
| Game length | 3 minutes | — | ours (suggested default) |

## Edge cases

- **Two players go for the same sei** (p.55): the book notes they sometimes run into each other. It gives no rule. Ours (suggested default): the first player to touch it plays it.
- **The sei comes back to the same kicker** (សីពែន, p.55): he takes it again. This is legal.
- **The sei falls too far from everyone** (សីពែន, p.55): it is a drop. The player it fell near picks it up and restarts.
- **Odd number of players** (for example 5 for សីមីលោង): the book allows 5 but does not say how a fifth player pairs. Ours (suggested default): the odd player has no partner and can only earn plain touches, not the partner bonus.
- **A player leaving:** the book does not say.

## Open questions

1. **សីដក់, the elbow:** the elbow is our reading of the scan (p.52). Please check.
2. **សីពែន allowed parts, the ankle:** our reading of the scan (p.55). Please check.
3. rules.md says "A few words in the lists of allowed body parts are hard to read in the scan." Only the elbow and the ankle are marked. Are there other unclear words in those lists? Please check.
4. The book does not say what happens when a សីមីលោង or សីដក់ falls to the ground. The drop rule is given only for សីពែន.
5. Player count for សីដក់ is not stated.
6. How the first holder is chosen is not stated.
7. Forbidden parts are listed only for សីពែន. For សីមីលោង ("with the foot"), are the knee, head and so on forbidden? Which part of the foot counts?
8. No penalty for a forbidden touch is stated.
9. No scoring, no winner, no end of game in the book.
10. Odd-numbered rings (5 players) and pairing are not explained.
11. Whether the pairs compete with each other or the whole ring plays together is not stated.

## 3D assets

| File | What it shows |
|---|---|
| `glb/sei_three.glb` | The three sei: សីមីលោង (rattan mesh, ~0.11 m), សីដក់ (bigger mesh, ~0.15 m), សីពែន (a leather or fish-scale base with 5 feathers) (pp.50, 52, 53) |
| `glb/sei_milong.glb` | 5 players in a ring; one kicks the សីមីលោង up with the foot (pp.51–52) |
| `glb/sei_dak.glb` | One player strikes the សីដក់ with the knee (p.52) |
| `glb/sei_pen.glb` | 4 players in a ring; one takes the សីពែន on the sole, the leg lifted and turned out (pp.53–54) |

Colour codes: grey shorts for the mesh-ball games, blue for សីពែន. Units are metres; the ring is centred on the origin (glTF Y-up).

# ល្បែងទាញព្រ័ត្រ Teanh Prot: developer spec

Tug of war at Khmer New Year. Two teams pull a long hide or rattan rope while a man beats a drum or gong. The women's side gets more players than the men's.

Source: rules.md (book pp.56–59). This spec reorders the rules for developers; rules.md is the reference.

## At a glance

| Item | Value |
|---|---|
| Type | Team vs team (tug of war) |
| Players | About 9 or 10 per side, or more, as agreed (p.56). Example in the book: 8 men against 10 women (p.57). Minimum and maximum: the book does not say. |
| Teams / roles | Two sides. If women join, it is women against men, and the women's side has at least 2 more players (pp.56–57). Roles: end holders, middle leaders, pullers, the drummer-caller. |
| Place | Outdoors. Most often in temple grounds, or in a village with a good open place (p.56). Field size: the book does not say. The rope is about 20 m or more (p.57). |
| Equipment | One rope (ខ្សែព្រ័ត្រ); one drum (ស្គរ), gong (គងម៉ង់) or cymbal-gong (គាំង) (p.57). |
| Typical length | Each pull about 5–6 minutes, up to 10 minutes (p.59). Rounds repeat until the players are tired. |
| When played | Only at Khmer New Year, in the months of Chet and Pisakh. Usually by day; with a bright moon, also at night (p.56). |

## Equipment and field

| Item | Count | Size / make | Source | GLB |
|---|---|---|---|---|
| Rope (ខ្សែព្រ័ត្រ) | 1 | Twisted from cow or buffalo hide, or made of rattan. About 20 m long or more, depending on the number of players (p.57). | p.57 | `glb/tug_rope.glb` (20 m, twisted hide) |
| Drum (ស្គរ), gong (គងម៉ង់) or cymbal-gong (គាំង) | 1 | Any one of these. Beaten when the pull begins and without stopping during the pull (pp.57–58). The 3D gong frame and beater are ours. | p.57; README | `glb/tug_gong.glb` |
| Centre mark | 1 | Not in the book. A mark on the ground at the middle, used to judge the win. | ours (README) | shown in `glb/tug_overview.glb` |
| Field | — | Open ground with room for the rope and both teams. No size in the book. | p.56 | `glb/tug_overview.glb` |

## Roles

- **End holders:** a big, strong man and a big, strong woman. The man holds one end of the rope, the woman the other (p.58).
- **Middle leaders:** another big, strong man and woman stand at the middle of the rope, where the sides meet. Each leads his or her own side (p.58).
- **Smaller pullers:** the smaller, weaker players stand in the middle of each side, between the end holder and the leader (p.58).
- **Drummer-caller:** a man with the drum, gong or cymbal-gong. He stands at the middle near the two leaders, gives the starting call and beats until there is a winner (p.58).
- How these people are chosen: by size and strength (p.58). The book gives no other method.

## Setup

1. Form two sides of about 9 or 10 players each, or more, as agreed (p.56).
2. If women join, put the women on one side and the men on the other. Give the women's side at least 2 more players (for example 8 men, 10 women) (pp.56–57).
3. Lay the rope out. Its middle is where the two sides meet (p.58). In the 3D files the rope middle is at the origin and the rope runs along x (README).
4. The strongest man takes one end; the strongest woman takes the other end (p.58).
5. A strong man and a strong woman take the middle positions, each on their own side (p.58).
6. The smaller players fill the middle of each side (p.58).
7. The drummer-caller stands at the middle near the two leaders (p.58).
8. Everyone holds the rope, standing, ready (`glb/tug_ready.glb`).
9. Ours (suggested default): put a centre mark on the ground under the middle of the rope.

## Play loop

1. **Ready** → the drummer-caller calls **«យក្សអរ!!»** (a starting call; rules.md gives no English meaning). Book footnote: some villagers say **«ឆាកក្អម»** instead. It is a starting call used whenever people work together: a tug of war, carrying a boat down to the water, raising a post (p.58). → *Answer*.
2. **Answer** → all the pullers answer together **«ហ៊ឺយ!»** three times (a shout of answer; no word-for-word meaning is given) (p.58). → *Pull*.
3. **Pull** → right after the third «ហ៊ឺយ!», both sides pull with all their strength, each side for itself. The drummer-caller beats the drum or gong without stopping (p.58). → *Pull* until one side wins.
4. **Win** → one side has won and the other lost. The drummer stops beating (p.58). How a win is judged: the book does not say. Ours (suggested default): a side wins when the middle of the rope passes a set distance past the centre mark toward its side. → *Next round*.
5. **Next round** → start again from step 1 (Ready). Repeat until the players are tired (p.59).

## Legal and illegal actions

- **May:** hold the rope and pull with all your strength, each side for itself (p.58).
- **Pull only after the call and the three answers** (p.58). Pulling early: the book does not name it as a foul. Ours (suggested default): a pull before the third «ហ៊ឺយ!» restarts the round.
- **Fouls and penalties:** the book does not say.

## Scoring, winning and end of game

- A round ends when one side wins and the other loses (p.58). The book does not say how the win is judged; the centre-mark rule is ours (see Play loop step 4).
- A pull lasts about 5–6 minutes, up to 10 minutes, until a winner is clear (p.59).
- The game goes on, round after round, until the players are tired (p.59). There is no overall winner or score in the book. Ours (suggested default): count rounds won by each side.

## Forfeit / penalty for the loser

The book does not say.

## Parameters

| Name | Default | Allowed range | Source |
|---|---|---|---|
| Players per side | 9–10 | "about 9 or 10 or more, as agreed" | book p.56 |
| Men's side (example) | 8 | — | book p.57 |
| Women's side (example) | 10 | — | book p.57 |
| Extra players on the women's side | 2 | at least 2 | book p.57 |
| Rope length | 20 m | about 20 m or more | book p.57 |
| Call repeats («យក្សអរ!!») | 1 | — | ours (suggested default); the book does not give a count |
| Answer repeats («ហ៊ឺយ!») | 3 | 3 | book p.58 |
| Pull duration | 5–6 min | up to 10 min | book p.59 |
| Spacing between men | 0.72 m | — | ours (README) |
| Spacing between women | 0.62 m | — | ours (README) |
| Win distance past the centre mark | 1 m | — | ours (suggested default) |
| Rounds | until tired | — | book p.59; an app needs a number, ours (suggested default): best of 3 |

## Edge cases

- **Only men or only women play:** the book says the men-against-women split applies "if women join" (p.56). It does not say how mixed or single-sex teams are formed otherwise. Ours (suggested default): equal teams.
- **No clear winner after 10 minutes:** the book says a pull lasts "until a winner is clear" (p.59). Ours (suggested default): after 10 minutes, the side with the rope middle nearer its side wins; if exactly at the centre, the round is a draw and is pulled again.
- **Uneven strength:** handled by the book's rule of at least 2 more players on the women's side (p.57).
- **A player leaving:** the book does not say.

## Open questions

rules.md has no "please check" marks for this game. Gaps a developer will hit:

1. How a win is judged: the book does not say (the centre mark is ours).
2. How many times «យក្សអរ!!» is called, and the exact timing between the call and the three «ហ៊ឺយ!».
3. The meaning of «យក្សអរ!!», «ឆាកក្អម» and «ហ៊ឺយ!»: the book calls them starting calls only. Get a native-speaker gloss.
4. Minimum and maximum team sizes.
5. Team rules when no women play.
6. No fouls or penalties are given (pulling early, letting go, falling).
7. No overall score or end condition other than "until they are tired".
8. The beat pattern of the drum or gong is not given.
9. Field size and any boundary lines are not given.

## 3D assets

| File | What it shows |
|---|---|
| `glb/tug_rope.glb` | The rope (ខ្សែព្រ័ត្រ), 20 m, twisted hide (p.57) |
| `glb/tug_gong.glb` | A gong (គងម៉ង់) on a small wooden frame, with its beater (p.57; the frame is ours) |
| `glb/tug_overview.glb` | The whole pull: 8 men (grey) against 10 women (blue), the gong-beater at the middle (pp.57–58) |
| `glb/tug_ready.glb` | Ready, before «យក្សអរ!!»: everyone holds the rope, standing (p.58) |
| `glb/tug_pull.glb` | The pull: both sides lean back hard; the rope has moved toward the men's side (p.58) |

Colour codes: men grey, women blue, gong-beater gold. Units are metres; the rope middle is at the origin and the rope runs along x (glTF Y-up). The figures are all one size; the book's "biggest at the ends and middle" is not shown.

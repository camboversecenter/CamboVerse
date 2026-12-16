# ល្បែងលាក់កូនកាស Leak Kon Kas: developer spec

A group water game: players in a ring push a floating stick under the water; the first to see it float up and grab it shouts «ញៀច!» and chases the others to twist their ears, unless they duck under.

Source: rules.md (book pp.73–74). This spec reorders the rules for developers; rules.md is the reference.

## At a glance

| Item | Value |
|---|---|
| Type | Group circle, every player for himself (watch-and-react, then chase) |
| Players | min 4 ("4–5 players or more", p.73), max: the book does not say, typical 4–5. Our 3D scenes use 5 (README). |
| Teams / roles | No teams. Roles: all players watch; the finder becomes the chaser; the others flee or duck. |
| Place | Outdoors, only in the water: a pond or a river, **waist-deep or chest-deep** on the players (p.73). Our ring radius ~1 m and waist-deep water, 1.0 m (README; ours). |
| Equipment | One កូនកាស: a short piece of wood or a short reed stem that floats (p.73) |
| Typical length | The book does not say. |
| When played | By bigger children, for fun (p.73). No season or festival is given. |

## Equipment and field

| Item | Count | Size / make | Source | GLB |
|---|---|---|---|---|
| កូនកាស | 1 | A short piece of wood or a short reed stem: anything light that **floats** (ខ្ទាច់). Our stick is ~0.22 m long (ours). | p.73; README | `glb/kas_kon_kas.glb` |
| Water (field) | 1 playing place | A pond or a river, waist-deep or chest-deep. Clear away any other floating wood in the playing place, so no one is fooled. Our water surface is at 1.0 m (waist-deep) and the ring radius is ~1 m (ours). | p.73; README | `glb/kas_show.glb`, `glb/kas_sink.glb`, `glb/kas_spot.glb`, `glb/kas_nyiech.glb` |

## Roles

- **Player (all):** stands in the ring in the water, helps push the កូនកាស under and stir, then watches for it to float up (pp.73–74).
- **Shower:** someone floats the កូនកាស and shows it to all the players so they know which one it is (p.73). The book does not say who. Our 3D scene has one player hold it up (README).
- **Finder / chaser:** the one who **sees it first** and **grabs it**. He shouts «ញៀច!» and chases the others to twist their ears (p.74). Chosen by play, each round.
- **The others (fleers):** everyone who did not see it first. A fleer who **ducks under the water** in time is safe (p.74).

## Setup

1. Go into the water: a pond or river, waist-deep or chest-deep on the players (p.73).
2. Float the កូនកាស and show it to all the players, so they clearly know **this** is the កូនកាស (p.73).
3. Clear away any other floating wood in the playing place (p.73).
4. **4–5 players** or more stand **in a ring** (p.73).
5. Put the កូនកាស in the middle of the ring (p.73).
6. No one starts first; all play at once.

## Play loop

1. **Ready** → when all is ready, they push the កូនកាស under the water, or let it drift away (our reading; please check), and stir the water → *pause* (p.74).
2. **Pause** → they stop for a moment → *watching* (p.74). Footnote (p.74): in some places they play straight on, without the pause (our reading; please check); then skip to *watching*.
3. **Watching** → all watch for the កូនកាស to **float up** and drift away from them → *found* when one player sees it first and grabs it (p.74).
4. **Found** → the finder shouts **«ញៀច!»** as a signal → *chase* (p.74).
   - «ញៀច!»: the finder's signal that he has seen and grabbed the កូនកាស. Said once, at the moment he grabs it. (rules.md gives no English meaning for the word itself.)
5. **Chase** → the finder chases the others to **twist their ears** (មួលស្លឹកត្រចៀក) (p.74):
   - a fleer who **ducks under the water** in time → *safe*: the chaser may not pinch him;
   - a fleer who is caught above the water → his ear is twisted.
6. **Chase end** → the book does not say when the chase ends. Ours (suggested default): after a set time, the round ends → back to *ready* (step 1).

## Legal and illegal actions

- **May:** grab the កូនកាស when you see it first (p.74).
- **May (finder):** chase and twist the ears of everyone who did not see it first (p.74).
- **May (fleer):** duck under the water to be safe (p.74).
- **Not allowed (finder):** pinch a player who has ducked under the water in time (p.74).
- **Must:** use only the កូនកាស that was shown; other floating wood is cleared away so no one is fooled (p.73).
- **What happens on a foul:** the book does not say. Ours (suggested default): an ear twist on a ducked player does not count.

## Scoring, winning and end of game

The book does not say. The game is for fun (p.73).

Ours (suggested default, from the rules.md app notes): points for finds and tags for the chaser, and for safe ducks for the others; for fun only. End after a set number of rounds.

## Forfeit / penalty for the loser

There is no separate forfeit. Within the round, a player caught by the chaser has his ear twisted (មួលស្លឹកត្រចៀក) (p.74). The book gives no count or strength for the twist.

## Parameters

| Name | Default | Allowed range | Source |
|---|---|---|---|
| Players | 5 | 4 or more | book p.73 (default 5 ours, from README) |
| Water depth | waist-deep (1.0 m in 3D) | waist-deep to chest-deep | book p.73; metres ours (README) |
| Ring radius | 1 m | any | ours (README) |
| កូនកាស length | 0.22 m | short, light, floats | ours (README) |
| Pause before watching | 2 s | 0 s (footnote variant: no pause) and up | book p.74 (pause); seconds ours (suggested default) |
| Time until it floats up | random 1–5 s | any | ours (suggested default) |
| Chase time | 5 s | any | ours (suggested default) |
| Longest time a player can stay ducked | 3 s | any | ours (suggested default, from the rules.md app notes) |
| Rounds per game | 5 | 1 and up | ours (suggested default) |

## Edge cases

- **No pause:** in some places they play straight on, without the pause (p.74, footnote; our reading; please check). Make it a setting.
- **Other floating wood:** cleared away before play (p.73). In the app, no decoys (ours), or decoys as a hard mode (ours, labelled as not in the book).
- **Two players grab at once:** the book does not say. Ours (suggested default): the first touch in time wins.
- **No one sees it (it drifts out of the ring):** the book does not say. Ours (suggested default): the round restarts.
- **A player leaves:** the book does not say. Ours (suggested default): play on while at least 4 remain.
- **The finder's own turn to flee:** the finder does not flee in that round (only "everyone who did not see it first" is chased, p.74).

## Open questions

1. Step 1: "push the កូនកាស under the water, or let it drift away" is our reading (please check).
2. Footnote p.74: "in some places they play straight on, without the pause" is our reading (please check).
3. Who pushes the កូនកាស under: one player or all? (README's `kas_sink.glb` shows one pushing and the others stirring; rules.md says "they".)
4. How long does the chase last, and how does a round end?
5. How many ears may the chaser twist, and how hard? Is the chase limited to the ring?
6. How long may a player stay under, and what if he comes up while the chaser is waiting?
7. Is there a score or a loser? The book gives none.
8. What does «ញៀច!» mean as a word? rules.md only calls it a signal.
9. Maximum number of players.

## 3D assets

| File | What it shows |
|---|---|
| `glb/kas_kon_kas.glb` | The កូនកាស: a short floating stick (p.73). |
| `glb/kas_show.glb` | 5 players in a ring in the water; one holds up the កូនកាស for all to see (p.73, the picture on p.74). |
| `glb/kas_sink.glb` | One pushes it under; the others stir the water (p.74). |
| `glb/kas_spot.glb` | The first to see it holds it up and shouts «ញៀច!»; the others turn to him (p.74). |
| `glb/kas_nyiech.glb` | He reaches for one player's ear; two others have ducked under, only the tops of their heads show (p.74). |

Notes (README): the player who holds or finds the កូនកាស has gold shorts, the others blue (a colour code, not clothing). Units are metres, Blender Z-up (glTF Y-up after export). River bed z = 0, water surface z = 1.0. The water is an opaque plane, so bodies below it are hidden in the renders.

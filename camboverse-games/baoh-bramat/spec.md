# ល្បែងបោះប្រមាត់ Baoh Bramat: developer spec

A rainy-season boat chase from villages on the Tonle Sap. A boat of young men calls to a boat of young women, then chases it; if they catch up, they tip it over and everyone plays in the water.

Source: rules.md (book pp.66–68). This spec reorders the rules for developers; rules.md is the reference.

## At a glance

| Item | Value |
|---|---|
| Type | Team vs team, boat chase (chasers vs runners) |
| Players | 4 to 10 per boat at most (p.66). Two boats per pair; more boats in pairs when many play (p.66). Minimum 8 (two boats of 4); typical 5 per boat (ours, README). |
| Teams / roles | Chasers' boat: all men. Runners' boat: all women (p.66). |
| Place | Outdoors, on the water, where it is neck-deep or over the head (p.67). Only in a few villages on the edge of the Tonle Sap, ខេត្តសៀមរាប (p.66). No course size given. |
| Equipment | Two boats of the same size and load, with paddles (p.66). |
| Typical length | Morning: until mealtime. Night: until about midnight (p.68). |
| When played | Only in the rainy season: from ដាក់បិណ្ឌ (1st waning day of ភទ្របទ) to the end of the rains (15th waxing day of the month read as កត្តិក; please check), every year (p.66). |

## Equipment and field

| Item | Count | Size / make | Source | GLB |
|---|---|---|---|---|
| Boat | 2 per pair (1 men's, 1 women's) | Same size and load (p.66). Holds 4–10 people at most (p.66). Our model: a simple long wooden boat, ~5.5 m, with 5 paddlers. | p.66; README | `glb/bramat_boat.glb` |
| Paddle | 1 per paddler (ours) | Not described in the book's text; the paddle and seating are ours, from the picture on p.66. | README | `glb/bramat_boat.glb` |
| Water | — | Neck-deep or over the head (p.67). In 3D: water surface z = 0, lake bed z = −1.6 m (ours). | p.67; README | `glb/bramat_ask.glb`, `glb/bramat_chase.glb`, `glb/bramat_tip.glb` |

## Roles

- **Men's crew (chasers):** paddle up to their paired women's boat, call, then chase. If they catch up, they jump across and tip the women's boat over (p.67).
- **Women's crew (runners):** answer (or not), then paddle away (p.67).
- **How chosen:** by sex: all men in one boat, all women in the other (p.66). With many players, each men's boat is paired with one women's boat (p.66).

## Setup

1. Pair the boats: one men's boat with one women's boat, the same size and load (p.66).
2. Each boat takes 4 to 10 players (p.66). Both crews get into their boats, full (p.67).
3. Go out to water that is neck-deep or over the head (p.67).
4. The men's boat starts some way from its women's boat. The distance is not given. Ours (suggested default): 20 m.
5. The men's crew always starts the play (p.67).

## Play loop

1. **Approach** → the men paddle slowly up to their paired women's boat (p.67). → *Ask*.
2. **Ask** → near the women's boat, the men call **«បោះប្រមាត់?»** (the name of the game, asked as a question) (p.67). → *Answer*.
3. **Answer** → the women answer **«បោះក៏បោះ»** ("all right"), or **«ទេ»** ("no"), or nothing at all (p.67). → *Chase* (whatever the answer).
4. **Chase** → the men shout together **«ដេញៗ!»** ("chase!"). The women paddle away; the men paddle hard after them (p.67).
   - The men catch up → *Tip*.
   - The men do not catch up → the book says "sometimes they catch up, sometimes not: it depends on their strength" (p.67). It does not say what happens next. Ours (suggested default): after a set time or distance, the women escape → back to step 1.
5. **Tip** → the men jump across and pull the women's boat over so it sinks; everyone swims (p.67). → *Water play*.
6. **Water play** → the women take no offence. All play and splash in the water; the men chase the women about until all are tired (p.67). → *Reset*.
7. **Reset** → they bail the boat out and paddle off again (p.67). → back to step 1.
8. **End** → in the morning, at mealtime; at night, at about midnight. Then the men let the women go home (p.68).

## Legal and illegal actions

- **Men may:** paddle, chase, jump across to the women's boat and pull it over once they have caught up (p.67).
- **Women may:** answer yes, no, or stay silent; paddle away (p.67).
- **The answer does not stop the chase:** yes, no or silence, the chase always starts (p.67).
- **Fouls and penalties:** the book does not say. It is played honestly and for joy, with no one counting right or wrong (p.68).

## Scoring, winning and end of game

- The book has no score and no winner: "no one counting right or wrong" (p.68).
- End of play: in the morning, until mealtime; at night, until about midnight (p.68).
- Ours (suggested default, from the rules.md app notes): count catches for the chasers and escapes for the runners, for fun only.

## Forfeit / penalty for the loser

The book does not say. The caught women's boat is tipped over, but the book says the women take no offence and everyone plays in the water (p.67). It is not described as a penalty.

## Parameters

| Name | Default | Allowed range | Source |
|---|---|---|---|
| Boats per pair | 2 | 2 (one men's, one women's) | book p.66 |
| Players per boat | 5 | 4–10 at most | book p.66 (the 5 default is ours, README) |
| Boat length | 5.5 m | — | ours (README) |
| Water depth | 1.6 m | neck-deep or over the head | book p.67 (the 1.6 m value is ours, README) |
| Start distance between boats | 20 m | — | ours (suggested default) |
| Chase time before an escape | 60 s | — | ours (suggested default) |
| Escape distance (runners reach a safe line) | 50 m | — | ours (suggested default) |
| Session end, morning | mealtime | — | book p.68 |
| Session end, night | about midnight | — | book p.68 |
| Season | ដាក់បិណ្ឌ (1st waning day of ភទ្របទ) to the 15th waxing day of កត្តិក (please check) | — | book p.66 |

## Edge cases

- **Many players:** use several pairs of boats, one men's boat for each women's boat (p.66).
- **Women answer no or stay silent:** the chase still starts (p.67).
- **Chase fails:** the book does not say what happens. Ours (suggested default): the women escape and the round resets to the approach.
- **Uneven boats:** the book requires the same size and load (p.66). An app should keep the crews equal in number.
- **A player leaving:** the book does not say.
- **Respect (ours, from the rules.md app notes):** the book describes a friendly village custom between young men and women. An app should keep it friendly and playful.

## Open questions

1. The village name **ភូមិកំពង់ភ្លុក** is our reading of the scan (p.66). Please check.
2. The month that ends the season, read as **កត្តិក**, is our reading of the scan (p.66). Please check.
3. rules.md's header says "two place names" are hard to read, but only one place name is marked. Which is the second one? Please check.
4. What happens when the men fail to catch up (no escape rule in the book).
5. How a "catch" is judged (touching, overlapping the bows, or boarding).
6. Starting distance between the boats and the size of the course.
7. Whether one or several calls of «បោះប្រមាត់?» are made, and whether «ដេញៗ!» is shouted once or repeated.
8. A clear gloss of «បោះប្រមាត់?» for the app: rules.md gives no English meaning for it.
9. What happens if the women's boat tips by itself, or the men's boat tips.
10. Paddle, boat and seating details are not in the book's text.

## 3D assets

| File | What it shows |
|---|---|
| `glb/bramat_boat.glb` | One long wooden boat and a paddle (the picture on p.66) |
| `glb/bramat_ask.glb` | The men's boat comes up beside the women's boat to call «បោះប្រមាត់?» (p.67) |
| `glb/bramat_chase.glb` | «ដេញៗ!»: both crews paddle hard, the women ahead (p.67) |
| `glb/bramat_tip.glb` | The women's boat is over; the women and one man are in the water, a man stands to jump across (p.67) |

Colour codes: men's crew grey, women's crew blue. Units are metres; water surface z = 0, lake bed z = −1.6 m, boats run along +x (glTF Y-up).

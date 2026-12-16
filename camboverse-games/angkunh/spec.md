# អង្គញ់ Angkunh: developer spec

A two-side seed-throwing game: one side plants its seeds (កោយ) in small holes; the other side knocks them down from a line 3–4 m away, through six levels of throw style; the side that finishes first wins and strikes the losers' knees (ជោះ).

Source: rules.md (book pp.34–43). This spec reorders the rules for developers; rules.md is the reference. (Book pp.32–33, the start of the chapter and its picture, are missing from the scan.)

## At a glance

| Item | Value |
|---|---|
| Type | Team vs team (two sides), target throwing, turn-based |
| Players | The book does not give a number; "each side has 3 or 5 seeds, depending on how many people play" (p.34). Suggested default (ours): 2–10, typical 2 per side |
| Teams / roles | 2 sides. At any moment one side throws (កោយបោះ) and one side plants (កោយដាំ) |
| Place | Outdoors on ground where holes can be made (implied by holes, p.34). Field: planted seeds + a throwing line «ទី» 3–4 m in front |
| Equipment | Seeds (កោយ): 3 or 5 per side, planted; plus throwing seeds |
| Typical length | The book does not say. Six levels, plus up to 3–4 catch-up rounds (តាម) for the losers |
| When played | The book does not say (may be on the missing pp.32–33). rules.md notes web sources say Khmer New Year; that is not from the book |

## Equipment and field

| Item | Size / count | GLB |
|---|---|---|
| Seed (កោយ) | 5.0 × 4.6 × 1.6 cm (ours: the book's size is on missing pages) | `glb/angkunh_seed.glb` |
| Planted seeds (កោយដាំ) | 3 or 5 per side (p.34) | `glb/angkunh_field_3.glb`, `glb/angkunh_field_5.glb` |
| Throwing seeds (កោយបោះ) | 3 or 5 per side (count matches planted, ours from the 3D) | `glb/angkunh_field_3.glb`, `glb/angkunh_field_5.glb` |
| Holes (រន្ធ / រន្ធកោយ) | one small hole per planted seed (p.34) | in the field GLBs |
| Layout | "Flying water crow" (ក្អែកទឹកហើរ): the middle front seed មេក្លោង / កន្លោង is the head; 1 or 2 seeds on each side spread back as wings (p.34). Spacing 17 cm is ours | field GLBs |
| Throwing line (ទី) | 3–4 m in front of the planted seeds (p.34); 3D uses 3.5 m | field GLBs |

## Roles

- **Throwing side:** throws/flicks/rolls/kicks its seeds (កោយបោះ) at the planted seeds, level by level.
- **Planting side:** has its seeds (កោយដាំ) planted in holes; flicks out a thrower's seed that stays in a hole; answers the «វ័ធ ឬ ណាប់?» question at level 2–3.
- **Who starts:** the players agree. Usually the weaker side goes first (p.34).
- Sides swap throwing/planting after a foul (p.36).

## Setup

1. Form two sides.
2. Agree the seed count: 3 or 5 per side (p.34).
3. Agree the stakes: how many catch-up rounds (តាម) the losing side may play, usually 3–4, and the ជោះ count (book example: 10 strikes for each seed) and kind (gentle or hard) (p.35, pp.40–41).
4. Agree the ត្រកង style for level 4: ត្រកងទប់ or ត្រកងធា (pp.38–39).
5. Make small holes and plant the seeds in the flying-crow shape: មេក្លោង in front, 1 or 2 on each side behind.
6. Mark the throwing line «ទី» 3–4 m in front.
7. Agree who starts (usually the weaker side). That side throws first, starting at level 1.

## Play loop

Each side has a current level (1–6). A side must finish a level (knock all planted seeds down) before going on.

1. **State `THROW(level)`.** The throwing side makes a shot of its current level (below). → `CHECK`
2. **State `CHECK`.**
   - Clean hit: planted seed(s) down. If all planted seeds are down → `LEVEL_DONE`; else → `THROW(level)`.
   - Foul (see fouls) → usually the turn passes to the other side (ឡើង), or the next shot is made harder → `SWAP` or `THROW(level, harder)`.
3. **State `LEVEL_DONE`.** Replant the seeds (ours, suggested default; the book does not say) and go on to level+1 → `THROW(level+1)`. After level 6 → `WIN`.
4. **State `SWAP`.** The planters become the throwers (p.36). Each side keeps its own level (ours, suggested default). → `THROW`
5. **State `WIN`.** The side that knocks down all planted seeds first (finishes all levels) wins. The losers may play the agreed catch-up rounds (តាម). If they still cannot finish → `JOS`.
6. **State `JOS`.** The winners strike the losers (ជោះ) by the agreed count. → `END`

**The six levels**

1. **បោះ, throw (p.36).** Stand at the line and throw at any planted seed.
   - If your seed knocks a planted seed out but stays in the hole, the planter flicks it out: **ស្អុយ** (the throw does not count).
   - One throw knocks down one seed and then hits another: **ម៉ាយ**.
2. **ស៊ីគោល, flick from the knee (pp.36–37).** Kneel at the line, one knee a little forward. Put the seed on top of the knee and flick it with a finger at a planted seed.
   - Seed stops within one span (ចំអាម) of a planted seed: ask the planter **«វ័ធ ឬ ណាប់?»**
     - **វ័ធ**: measure with your hand span from your seed to knock the planted seed down.
     - **ណាប់**: pick your seed up and drop it on the planted seed.
   - Seed stops farther away: kneel where it stopped and flick again from the knee.
   - Two of your seeds hit each other: the first must then flick with one eye shut (**ស្រលៀង**); the second with both eyes shut (**ខ្វាក់**).
3. **ស៊ីប៉ារេត, flick on the ground (p.38).** As level 2, but the seed sits on the ground and is flicked with one finger. Same fouls.
4. **ត្រកង / ត្រឡងកង, roll like a wheel (pp.38–39).** Choose one way:
   - **ត្រកងទប់:** roll the seed, run after it, stop it with your hand before it falls over. It must not go past the មេក្លោង.
   - **ត្រកងធា:** roll it freely. It must not go past the មេក្លោង or touch a planted seed.
   - After the roll, you may flick again from where it stopped, on the ground, as in level 3.
5. **ចាក់ខ្ទែក, kick from the foot (pp.39–40).** Step one pace forward from the line, put the seed on top of your foot, walk two more paces, then flick your toes to throw it at a planted seed. Only one try (no second flick). If the seed falls off the foot first: **បាក់កលៀនអណ្តាត**; try again, looking up, without looking at the seeds. (Footnote: some players skip the steps and kick straight from the line.)
6. **បោះជោះ, the final throw (p.40).** Same as level 1, same rules. After it, the losers are struck (ជោះ).

## Legal and illegal actions

- May: throw/flick/roll/kick only in the style of your current level, from the line (or from where your seed stopped, in levels 2–4).
- The nine named fouls (p.41):

| # | Name | Meaning |
|---|---|---|
| 1 | ស្អុយ | A wrong move; the seed does not count. |
| 2 | ម៉ាយ | A seed is hit, then it hits another seed again. |
| 3 | រះ | One thrown seed hits two planted seeds. |
| 4 | ងើងើ | The thrown seed touches a planted seed, which shakes but does not fall. |
| 5 | ស្រលៀង-ខ្វាក់ | Two thrown seeds hit each other. |
| 6 | វ័ធ-ណាប់ | The thrown seed stops near a planted seed. |
| 7 | បាក់កលៀនអណ្តាត | In ចាក់ខ្ទែក, the seed falls off the foot. |
| 8 | កប់ទុះ | The planted seed goes out, but the thrown seed stays in the hole. |
| 9 | ហួសមេដំបូល | In ត្រកង, the seed goes past the មេក្លោង. |

- On a foul: most are not hard punishments. Usually the turn passes to the other side (ឡើង), or the next shot is made harder (one eye shut, eyes shut, looking up) (pp.41–42). At level 1, after a foul the sides swap (p.36).
- Which foul gives which result is only partly stated:
  - ស្អុយ / កប់ទុះ: the throw does not count; sides swap (p.36).
  - ស្រលៀង-ខ្វាក់: next flicks with one eye shut, then both eyes shut (p.37).
  - វ័ធ-ណាប់: the planter is asked «វ័ធ ឬ ណាប់?» and the thrower makes that shot (p.37).
  - បាក់កលៀនអណ្តាត: retry looking up (p.40).
  - ម៉ាយ, រះ, ងើងើ, ហួសមេដំបូល: the book does not say exactly. Suggested default (ours): turn passes (ឡើង).

## Scoring, winning and end of game

- No points. Progress = current level and how many planted seeds are down.
- The side that knocks down all the planted seeds first (through all six levels) wins (p.34).
- The losers get the agreed catch-up rounds (តាម, usually 3–4). If they still cannot finish, the winners strike them (ជោះ) (p.35).

## Forfeit / penalty for the loser

ជោះ, struck by the agreed count (book example: 10 strikes for each seed, p.35). Two kinds (pp.40–41):
- **ជោះបាយក្រដាក់ (gentle):** one seed laid on the loser's knee, a second seed taps it from above, as many times as agreed.
- **ជោះបាយក្តៅ (hard):** two seeds held crossed and struck hard on the knee, 30–40 times; some use a bamboo tube instead.

Suggested default (ours) for an app: show the gentle kind as a counted animation only (the 3D pose shows ជោះបាយក្រដាក់).

## Parameters

| Name | Default | Allowed range | Source |
|---|---|---|---|
| Sides | 2 | 2 | book p.34 |
| Planted seeds per side | 5 | 3 or 5 | book p.34 |
| Seeds on each side of មេក្លោង | 2 | 1 or 2 | book p.34 |
| Throwing line distance | 3.5 m | 3–4 m | book p.34 (default from 3D) |
| Seed spacing in the layout | 0.17 m | — | ours (suggested default) |
| Seed size | 0.050 × 0.046 × 0.016 m | — | ours (suggested default) |
| Levels | 6 | 6 | book pp.35–40 |
| Catch-up rounds (តាម) | 3 | 3–4 (agreed) | book p.35 |
| ជោះ strikes per seed | 10 | agreed | book p.35 |
| ជោះបាយក្តៅ strikes | 30 | 30–40 | book p.41 |
| Span limit for «វ័ធ ឬ ណាប់?» | 1 span (ចំអាម); suggested 0.20 m | — | book p.37; metres ours (suggested default) |
| Level 5 paces | 1 pace forward, then 2 more | 0 (footnote variant) or 1+2 | book pp.39–40 |
| Level 5 tries per shot | 1 | 1 | book p.40 |

## Edge cases

- Both sides finish level 6 in the same round: the book does not say. Suggested default (ours): the side that finished first in turn order wins.
- Catch-up rounds (តាម): the book does not say exactly what the losers must "finish". Suggested default (ours): the losers win if they finish level 6 within the agreed rounds; then no ជោះ.
- Uneven side sizes: the book says the seed count depends on how many play. Suggested default (ours): 3 seeds for small sides, 5 for large.
- A seed knocked out of its hole but not "down": the book does not define "down". Suggested default (ours): down = out of its hole and lying flat.
- A player leaves: the book does not say.

## Open questions

1. Book pp.32–33 (start of the chapter, its picture, seed size, maybe season and who plays) are missing.
2. ស្អុយ is described at level 1 as "seed stays in the hole" (p.36), but the foul table gives that case its own name, កប់ទុះ (#8), and calls ស្អុយ a general "wrong move". Which applies?
3. ម៉ាយ is described at level 1 as "one throw knocks down one seed and then hits another" (p.36); in the foul table that matches រះ (#3, "one thrown seed hits two planted seeds") more than ម៉ាយ (#2). Is a double hit good or a foul?
4. The level 4 foul is called ហួសមេដំបូល ("past the មេដំបូល") but the rule says "past the មេក្លោង". Are មេដំបូល and មេក្លោង the same seed?
5. Does each side plant its own seeds and keep its own level when the sides swap? Not stated.
6. Are knocked-down seeds replanted between levels? Not stated.
7. How many throwing seeds a side uses per turn is not stated.
8. Which result (turn passes vs harder shot) applies to ម៉ាយ, រះ, ងើងើ and ហួសមេដំបូល is not stated.
9. How the ជោះ count works (10 per seed in p.35's example vs 30–40 for the hard kind) is not reconciled.
10. Number of players is not stated.
11. Distance of one span (ចំអាម) in metres is not stated.

## 3D assets

| File | What it shows |
|---|---|
| `glb/angkunh_seed.glb` | one seed (កោយ), 5.0 × 4.6 × 1.6 cm |
| `glb/angkunh_field_5.glb` | the field with 5 planted seeds (កោយដាំ) in their holes (រន្ធ), the line (ទី) at 3.5 m, the 5 throwing seeds (កោយបោះ) |
| `glb/angkunh_field_3.glb` | the same with 3 seeds a side |
| `glb/angkunh_pose_1_baoh.glb` | level 1 បោះ, throw from the line; also used for level 6 បោះជោះ |
| `glb/angkunh_pose_2_si_kaol.glb` | level 2 ស៊ីគោល, kneel, flick the seed off the top of the knee |
| `glb/angkunh_pose_3_si_paret.glb` | level 3 ស៊ីប៉ារេត, flick the seed along the ground |
| `glb/angkunh_pose_4_trakong.glb` | level 4 ត្រកង, roll the seed on its rim like a wheel |
| `glb/angkunh_pose_5_chak_khtek.glb` | level 5 ចាក់ខ្ទែក, the seed on top of the foot, flicked with the toes |
| `glb/angkunh_pose_6_jos.glb` | ជោះ, the penalty: a seed on the loser's knee, tapped by a second seed (ជោះបាយក្រដាក់) |

Metres, glTF Y-up. Planted seeds at the origin; the line at +3.5 m. Figure is a posed mannequin, not rigged or animated.

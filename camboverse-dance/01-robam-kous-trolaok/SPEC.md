# Dance spec v1: «របាំគោះត្រឡោក» Robam Kous Trolaok (Coconut-shell dance)

Status: **draft**. This is our reading of the handbook and how the animation follows it. It is interpretive.
It is **not the Ministry's official choreography**, and no Khmer dance teacher has reviewed it yet.
The machine-readable version is [`dance.json`](./dance.json).

Marks used below:
**[BOOK]** = the handbook says it in words. **[PHOTO]** = we see it in a handbook photo or drawing, not in words.
**[OURS]** = our assumption or choice in the animation.

---

## 1. Source and how it is used

| | |
|---|---|
| Title | «របាំគោះត្រឡោក» / *Coconut Dance* |
| Publisher | Department of Performing Arts («នាយកដ្ឋានសិល្បៈទស្សនីយភាព»), Ministry of Culture and Fine Arts, Cambodia |
| Writers | Mem Sinaret, Nop Thida, Sum Chanthoeun. Music notation: Hun Sarin, Choub Sopheap |
| Edition | Funded by UNESCO. First printing, 500 copies, October 2000 |
| Copy used | The scan digitised by the eLibrary of Cambodia (with the Buddhist Institute) |
| Rights | © all rights reserved |

**Cite, never copy.** We quote only step terms of a few words, in «guillemets». No photos, drawings, lyrics or long
passages from the book are in this release. The book is used to understand the dance, not as material.

**Page numbers.** "book p.N" is the number printed on the page. "scan p.N" is the page of the eLibrary PDF.
From scan p.9 on, **scan = book + 3** (scan p.8 repeats the table of contents). Both are in `dance.json`.

| Book section | Book pages | Scan pages |
|---|---|---|
| History | 7 | 10 |
| The shells (equipment) | 8 | 11 |
| Wedding orchestra, instruments | 9–11 | 12–14 |
| Costume | 12–13 | 15–16 |
| Main gestures (photos) | 14–15 | 17–18 |
| Part 1 «វគ្គទី ១» | 16–35 | 19–38 |
| Part 2 «វគ្គទី ២» | 36–45 | 39–48 |
| Part 3 «វគ្គទី ៣» | 46–57 | 49–60 |
| Part 4 «វគ្គទី ៤» | 58–65 | 61–68 |
| Floor patterns «ក្រឡារបាំ» | 66–81 | 69–84 |
| Score | 82–83 | 85–86 |
| Credits / lyrics / sources | 84 / 85 / 86 | 87 / 88 / 89 |

**How a step page is laid out [BOOK].** One step per page: a photo, then five fields, for women «ស្រី» and (from
book p.23 on) men «ប្រុស»: «ជើង» legs, «ដងខ្លួន និងចង្កេះ» body and waist, «ដៃ» hands, «ក្បាល និងភ្នែក» head and
eyes, «មនោសញ្ចេតនា» feeling. Some pages add a note «បញ្ជាក់». **The book prints no step numbers or names.** Our step
ids (1-01 … 4-08) follow page order. Our labels S1–S19 (Part 1) and 2.1–4.8 (Parts 2–4) come from our reading notes.

**The dance [BOOK p.7].** A folk dance of Romeas Haek district, Svay Rieng province, south-east Cambodia. Villagers
there use every part of the coconut; the half shell (*trolaok*) is a ladle, a rice measure, a dish, part of the
*tro ou* fiddle. Striking shells became a pastime with named rhythms. The stage dance was made in the 1960s. It shows
the pure love of village young men and women. The shells stand for woman and man, and for water and earth. It is
danced at ceremonies, especially in the groom's procession at weddings «ហែកូនកំលោះ».

**The release.** One couple: a woman (`KousWoman`) and a man (`KousMan`). 146 bars, 4 beats a bar, 277 s at 30 fps.
The man is offstage for bars 1–12.

## 2. Glossary of recurring terms

| Term | Meaning | Notes |
|---|---|---|
| «ស្រី» / «ប្រុស» | women / men | the two text columns of each page |
| «អង្គុយបត់ភ្លៅកង្កែប» | frog sit: kneeling, sitting back on the heels, knees together | women, Part 1. The book adds "right foot pressed on the left" [BOOK p.16] |
| «អង្គុយលុតជង្គង់» | kneeling upright, hips raised off the heels | women, end of Part 1 |
| «បញ្ឈរជង្គង់» | one knee up in front | women, start of Part 2 |
| «ឆ្នុកក្បិន» / «ផ្នុកក្បិន» | the kben tuck: the fold of the sampot chang kben at the back of the waist | "strike at the kben tuck" = shells meet behind the lower back |
| «គោះ» | strike (the shells) | |
| «គោះចោល» | throw-away strike: a strike of one's own pair, not with the partner, often a lead-in | |
| «គោះផ្ទប់» | strike pressed against the partner's shell | |
| «គោះទល់មុខ» | strike face to face with the partner | |
| «គោះបន្តរគ្នា» | chain strikes along the line, neighbour to neighbour | Part 3 |
| «គោះឱប» | "embracing" strike, both shells clasped together | Part 3 |
| «ឌុប» | a closing strike, said "twice" | our reading: a quick double strike; not a separate move here |
| «លោត» | hop or jump (feet leave the floor) | «លោតចេញក្រៅ» hop outward, «លោតចូលក្នុង» hop inward |
| «ដាក់កែងជើង» | put the heel down (heel step, toes up) | |
| «បន្តើតកែង», «ចុចចុងម្រាម» | heel raised; pressing on the toe tips | |
| «ផ្អៀង» | lean or tilt (body or head) | |
| «ងាក» / «បែរ» | turn the head / turn the body toward | |
| «បង្វិល» … «កន្លះជុំ» / «មួយជុំ» | pivot … half turn / full turn | |
| «ស្មើទ្រូង», «ស្មើមាត់», «ចុងចិញ្ចើម», «ត្រឹមត្រចៀក» | at chest level, mouth level, eyebrow-tip level, ear level | where a strike happens |
| «វង់» | arm curved | |
| «ញាក់ចិញ្ចើម» | eyebrow flick at the partner | shown only as a small head move |
| «ក្បាច់កណ្តូបសេះ» | the men's raised-shell figure: one shell high and face down, the other hand pulled back, wrist bent up | named on book p.59 |
| «ចង្វាក់» | count or beat | the book's counting word |
| «កន្ទុយភ្លេង» | a "tail" of the music, a closing phrase | length unknown |
| «ក្រឡា» | floor pattern, formation | «ស្នែងក្របី» buffalo horns: an arch shape |

## 3. The shells

- **What [BOOK p.8, PHOTO].** Half coconut shells, about palm size, no handle or cord. The outside is dark and polished,
  the inside pale and smooth.
- **How many [PHOTO pp.14–15].** Each dancer holds two, one in each hand. At the very start (book pp.16–20) the woman holds
  one shell; the second lies on the floor in front of her knees until she picks it up (p.20).
- **How held [PHOTO].** Cupped in the palm and fingers, the dark dome facing out, the open side toward the palm or
  toward the other shell. In one photo (p.13) the man's index finger points up behind a raised shell.
- **How struck [BOOK].** Shell against shell: one's own pair (at the mouth, chest, eye or eyebrow level, behind the
  back, under a lifted leg), or with the partner's shells (face to face, high and low, one hand to one hand, in a chain).
- **Named rhythms [BOOK p.7].** «កណ្តួបសេះ» galloping horse and «កណ្តួបបុកស្រូវ» pounding rice. The book does not say
  where in the dance each is used.
- **In the animation [OURS].** The rig has no fingers and the shells are not in the skeleton. Strikes are placed at
  the wrists. Each strike follows one rule: the hands travel apart, arrive, then strike on the beat and hold.

## 4. Timing

- **Bars and beats.** 146 bars of 4 beats. `dance.json` lists the start time of every bar (`bar_starts_s`).
  t = 0 is frame 1; beat 1 of bar 1 is at 0.079 s. The last bar ends at about 274.95 s and the clip holds to 277.0 s
  (8310 frames at 30 fps).
- **Why silent.** The motion was timed to a reference recording that we cannot publish. The release has no audio.
  A new recording will be added later; bars and beats will be the link between the motion and that recording.
- **What the book gives [BOOK pp.82–83].** A handwritten score in 4/4, no key signature, **no tempo marking**, about
  136 bars: an instrumental opening, then repeated strains split by double bars, with handwritten cues that seem to
  mark instrumental and sung parts. The reference recording has 146 bars, so it does not follow the printed score
  bar for bar. The ensemble is the wedding orchestra «វង់ភ្លេងការ» (book pp.9–11).
- **Tempo of the reference.** About 122 beats per minute in Part 1, 128 in Part 2, 130 in Part 3 and 133 in Part 4.
  It speeds up a little through the dance.
- **The book's counts.** The book counts strikes, steps and turns (for example "up to 38", "8 times") but rarely says
  how they sit in bars. Where we had to choose, we chose; each step in `dance.json` says "follows book",
  "interpreted" or "count differs from book".
- **The song [BOOK p.85].** «ចម្រៀងគោះត្រឡោក», four stanzas. In one line: the two shells, female and male, look for
  a partner; the shell is the pure Khmer heart; its sound calls the Khmer to be wise; protect the motherland in peace.
  Floor pattern p.76 shows the dancers singing it in a half circle. Not reproduced and not in this release.

## 5. Part 1 «វគ្គទី ១» (book pp.16–35, scan 19–38, bars 1–46)

**What the book says.** The women kneel in an arch and greet the guests by stroking a shell. They then strike a
five-pose cycle up to strike 38. The men's entrance is counted on the women's strikes: the first man steps out on
strike 6, jumps in on strike 9, calls the others; the side men come in on strikes 13 and 15; the men walk among the
women and are behind them by strike 38. Then women (kneeling) and men (lunging behind) strike together.

**What we assumed.** The woman is the middle dancer of the arch. The five-pose cycle takes 3 bars (5 strikes), so
strike 38 falls in bar 32 [OURS]. This puts the man's cues where the book puts them.

| Step | Book p. | Bars | Women | Men | Notes |
|---|---|---|---|---|---|
| 1-01 (S1) | 16 | 1 | Frog sit; left hand holds one shell at the chest, right hand at the waist; eyes on the shell | offstage | follows book |
| 1-02 (S2) | 17 | 2 | Right palm strokes the shell «អង្អែលត្រឡោក», one round | offstage | follows book |
| 1-03 (S3) | 18 | 3–5 | Strokes about 2½ rounds, then bows to the guests | offstage | book: 2½ rounds, then bow; length in bars is ours |
| 1-04 (S4) | 19 | 6–7 | One more round; head turns left and right, smiling | offstage | the middle dancer's version |
| 1-05 (S5) | 20 | 8–9 | Reaches for the floor shell; startled by the men's shout «រងាវ», looks ahead | offstage | silent: no shout |
| 1-06 (S6) | 21–22 | 10–12 | Five-strike cycle: mouth, chest, right eye corner, left eye corner, behind the back. Strikes 1–5 | offstage | cycle runs to bar 32 |
| 1-07 (S7) | 23 | 13–14 | Cycle, strikes 6–8 | Steps out of the wing on strike 6 (bar 13, beat 2); 4 side steps; arms open, shells at shoulder height | «ចេញពីក្នុង» read as "from the wing" |
| 1-08 (S8) | 24 | 15–16 | Strikes 9–12 | Small jump «លោត» into the centre behind her on strike 9; waits, feet wide | digit ៩ (could be ៨) |
| 1-09 (S9) | 25 | 17 | Strike 13 | Calls the companions: right hand up and waving, then the left | no side men to answer |
| 1-10 (S10–S11) | 26–27 | 18–19 | Strikes 14–17 | Right heel forward; 5 chest strikes; hides the shells behind at the kben tuck | book: he strides while striking; here on the spot |
| 1-11 (S12) | 28 | 20–27 | Strikes 18–30 | Walks with shells hidden: 4 steps forward, 4 back, one per 2 beats | **count differs**: book 16 steps, between the women |
| 1-12 (S12 end) | 28 | 28–32 | Strikes 31–38; strike 38 is the right-eye strike | Stands behind her, shells hidden | «ឌុប» double strike at 38 not separate |
| 1-13 (S13–S14) | 29–30 | 33–36 | Strikes side to side with the body, 8 in all; ends left with an eyebrow flick | Low side lunge, weight rocking leg to leg, strikes L/R, 8; ends right | 8 + 8 or 8 in all? (Q6) |
| 1-14 (S15) | 31 | 37 | Rises to kneel upright; chest strike, right hand carries its shell up to his | Right heel forward at an angle; strikes her raised shell | follows book |
| 1-15 (S16) | 32 | 38 | Mirror: left hand up | Left heel forward; mirror | follows book |
| 1-16 (S17) | 33 | 39–41 | Each bar: 3 mouth strikes, then both shells overhead | Chest strike, then strikes her shells from above on beat 4 | **count differs**: 12 vs the book's 14 |
| 1-17 (S18–S19) | 34–35 | 42–46 | Chest strike, then both shells pushed up to her left, then right; 5 bars | Strikes down onto her shells; right / left foot forward | follows book (5 times) |

## 6. Part 2 «វគ្គទី ២» (book pp.36–45, scan 39–48, bars 47–75)

**What the book says.** The women rise. Partners strike low, then high and low, turn to face each other, hop out
and in sideways, advance with one-hand strikes, and end with turning lunges on a 4-beat hand pattern. In the book the
couples go from lines into a circle and back to a line.

| Step | Book p. | Bars | Women | Men | Notes |
|---|---|---|---|---|---|
| 2-01 (2.1) | 36 | 47 | Left knee up «បញ្ឈរជង្គង់»; 3 chest strikes | Right heel forward, lean left; 3 chest strikes | follows book |
| 2-02 (2.2) | 37 | 48–49 | Rises «ងើបឈរ», left foot forward; 3 chest strikes; sweeps down and back to strike his shells behind her hip | 3 chest strikes; sweeps down, strikes pressed «គោះផ្ទប់» | follows book (3 + 1) |
| 2-03 (2.3) | 38 | 50–55 | Own chest strike ↔ high strike with him at ear level; then high strikes left and right | Strikes with her, following | **count differs**: 6 + 6 vs the book's 5 + 5 |
| 2-04 (2.4) | 39 | 56–57 | Half turn right on the toes; face-to-face chest strikes | Full turn right on the toes; face-to-face strikes | 4 strikes [OURS]; book gives none |
| 2-05 (2.5) | 40 | 58 | Turns back a half turn; side stance; throw-away strike | Side stance; throw-away strike | hops start next bar |
| 2-06 (2.5–2.6) | 40–41 | 59–61 | Hops «លោត» out, then in; throw-away strike, then strike with him at the eyebrows | Hops in first, then out; same strikes; eyebrow flick | hops follow book (3 out, 3 in); strikes 12 vs 15 |
| 2-07 (2.7) | 42 | 62–63 | Steps forward; chest strike, then one hand crosses to the other ear and strikes his one hand | Mirror: opposite hand | 4 steps [OURS] |
| 2-08 (2.8–2.9) | 43–44 | 64–67 | Held lunge; ear-level shell meets his, right then left | Held lunge; mirror | book: 1 or 2 music "tails" «កន្ទុយភ្លេង»; 4 bars [OURS] |
| 2-09 (2.10) | 45 | 68–75 | Deep lunge, torso back; beat 1 chest strike, 2 open, 3 left hand to eyebrows, 4 right hand strikes his at the waist; half turn every bar | Same, mirrored | follows book (8 turns) |

## 7. Part 3 «វគ្គទី ៣» (book pp.46–57, scan 49–60, bars 76–112)

**What the book says.** More turning lunges; then the lines separate and strike in a zig-zag chain; the men take a
raised-shell pose while the women strike fast; partners face each other and hop; then all stand in one line facing
the guests, striking in front, behind the back and to the side.

| Step | Book p. | Bars | Women | Men | Notes |
|---|---|---|---|---|---|
| 3-01 (3.1) | 46 | 76–83 | As 2-09, other side: throw-away, open, far hand to eyebrows, near hand strikes his at the waist | Mirror | follows book (8 turns) |
| 3-02 (3.1 end) | 46 | 84 | 3 throw-away strikes; walks upstage behind him | 3 throw-away strikes; turns to face her | text: «ស្រីឈានចុះ ប្រុសឈានឡើង»; we follow the p.47 photo (Q11) |
| 3-03 (3.2) | 47 | 85–88 | 3 throw-aways, then the chain «គោះបន្តរគ្នា» at waist height: with him, then an unseen neighbour | In front, turned to her; chain strikes; eyebrow flick | 7 strikes; bars 84 and 85 both have 3 throw-aways |
| 3-04 (3.3) | 48 | 89–92 | Chain, other side; weight pushed leg to leg | Chain, other side | **count differs**: 8 vs 7 |
| 3-05 (3.4–3.5) | 49–50 | 93–96 | Strikes at eyebrow level on her right (2 bars), then left (2 bars) | Wide low stance; sways fast, then slow; head bob «ង៉ិកង៉ក់» | men's fast/slow done twice, book says 4 times |
| 3-06 (3.6) | 51 | 97–98 | Sweeps down from above, fast chest strikes | «ក្បាច់កណ្តូបសេះ»: left shell high, face down; right hand back, wrist up; 8 sways | **count differs** (women 12 vs 8); men's count hidden by a stamp |
| 3-07 (3.7) | 52 | 99–100 | Walks back in front of him, striking at the chest | The pose on the other side; 8 sways | her walk is ours |
| 3-08 (3.8–3.9) | 53–54 | 101–104 | Faces him, chest-to-chest strike; hop «លោត» and half turn, strikes the unseen neighbour | Same, a little wider | follows book (8 times) |
| 3-09 (3.10) | 55 | 105–106 | Into the line facing the guests; mouth-level strikes, foot forward then dragged back | Same, beside her | no count in book |
| 3-10 (3.11) | 56 | 107–108 | Chest and mouth strikes, then both hands behind to strike at «ផ្នុកក្បិន» as the feet drag back; twice | Same; clasped strikes «ឱប» | follows book |
| 3-11 (3.12) | 57 | 109–112 | Front, back, 2 clasped; then 2 strikes at eyebrow level to her left; repeat to her right | Same, to his right first | women's side order is ours (Q9) |

## 8. Part 4 «វគ្គទី ៤» (book pp.58–65, scan 61–68, bars 113–146)

**What the book says.** Partners strike face to face; the women hide the shells and the men take the raised-shell
figure and walk around their partners; knee lifts with strikes in front, behind and under the leg; hops to strike the
next partner round the circle; and an exit with knee lifts, the dancers leaving the stage one by one.

| Step | Book p. | Bars | Women | Men | Notes |
|---|---|---|---|---|---|
| 4-01 (4.1) | 58 | 113–114 | Walks back face to face; 3 strikes with him at chest height, feet alternating | Same | follows book |
| 4-02 (4.2) | 59 | 115–116 | 4th throw-away strike; turns to the guests and hides the shells behind | Takes «ក្បាច់កណ្តូបសេះ» | follows book |
| 4-03 (4.3) | 60 | 117–120 | Sweep: left eyebrow → chest → right → chest → left, one per bar | Walks a full circle around her to the right (8 counts), then to the left (8 counts) | follows book |
| 4-04 (4.4) | 61 | 121–124 | Fast strikes left ↔ right at eyebrow level | Circles her again, right then left | **count differs**: 2 circles vs the book's 3 |
| 4-05 (4.5) | 62 | 125–128 | Knee lifts «លើកជង្គង់» to thigh level, L/R; bends forward, chest strike, then behind the back | Hops «លោត» onto each lift; chest strike, then under the lifted leg | 15 counts, partner strike on count 9 (Q14) |
| 4-06 (4.6) | 63 | 129–131 | Right knee up; two strikes in front at the mouth, then behind | Chest strike, then under the right leg, then the left | **count differs**: about 12 vs 9 |
| 4-07 (4.7) | 64 | 132–135 | Left knee up; left hand at eyebrow, right hand strikes his at the waist; then 3 × (hop, empty strike «គោះចោល», strike together) | Same | book: a new partner each time; here they hop back to each other |
| 4-08 (4.8) | 65 | 136–146 | Knee lifts on every count, instep pointed; right hand forward, left swept back; in place 6 bars, then travels off | Mirror; in place 7 bars, then travels, one bar after her | book: «ចូលទៅក្នុងឆាក», respectful leave-taking «គោរពលាភ្ញៀវ» |

## 9. Floor patterns (book pp.66–81, scan 69–84): not modelled

The book draws the formations for 7 women and 7 men, seen from the front of the stage. **The release shows one
couple standing in for the lines, arches and circles.** In order [PHOTO, drawings]:

1. Women kneel in an arch, stroking the shells; a man hops out behind the centre woman (p.66).
2. He waves the others in; men enter from both sides through the gaps, crossing (p.67).
3. Men loop round to stand behind their women: two arches (p.68).
4. The arch closes into one circle of 14, men and women alternating (p.69).
5. Circle exchange three times: men hop in while women hop out, then the reverse (pp.70–71).
6. The circle peels into one line; the men step behind; two straight lines (p.72).
7. The rows swap through the gaps; the women step back into the buffalo horns «ស្នែងក្របី»; the rows interleave into one arch (pp.73–74).
8. In the half circle, neighbours strike face to face, one side then the other (p.75).
9. All face in and **sing the song**; each man circles his woman to the right, back to place (pp.76–77).
10. Two rings hop-run in opposite directions for 9 counts, then stop and strike with the partner (pp.77–78).
11. Hop on to strike the next partner, skipping one, 3 times; "STATIQUE" for 3 counts, walk in on count 4 (pp.79–80).
12. Exit: two crossing spirals; women leave to one side, men to the other (p.81).

Which step each formation belongs to is our inference (see `floor_patterns` in `dance.json`). The book does not say.

## 10. Known gaps

1. **One couple for a group dance.** The book's dance is for 5–7 couples in lines, arches and circles. Strikes with a
   neighbour (3-03, 3-04, 3-08) go to an unseen neighbour, and partner rotation (4-07) is not shown.
2. **Counts that differ from the book.**
   - **1-16, book p.33 (scan p.36):** the book counts 7 side strikes + 1 overhead, 2 + 1, 2 + 1 = 11 side and 3 overhead
     (14). The animation does 3 bars of (3 mouth strikes + 1 overhead) = 9 + 3 = 12.
   - **2-03, book p.38 (scan p.41):** the book says high/low 5 times, then left/right 5 times. The animation does two per
     bar over 3 + 3 bars = 6 + 6.
   - **4-05, book p.62 (scan p.65):** the legs field says 9 lifts; the women's note says 15 times, and the digit may be
     19. The animation does 15 counts: lifts on 1–8, the partner strike on 9, then 6 more lifts.
   - Also: 1-11 (8 steps vs 16), 1-13 (8 alternations; the book may mean 8 + 8), 2-06 (12 strikes vs 15), 3-04 (8 vs 7),
     3-06 women (12 vs 8), 4-04 (2 circles vs 3), 4-06 (about 12 vs 9).
3. **«ឌុប» is not a separate move.** The double strike that closes the women's 38 strikes (book pp.28–29) and the
   men's ending on p.30 are played as single strikes.
4. **The Part 4 orbit.** In bars 117–124 the man walks four full circles around the woman (right, left, right, left),
   passing between her and the audience. The radius and the stepping are ours.
5. **The man enters at bar 13.** He is offstage for bars 1–12. His joint data exist for those bars (standing still in
   the wing); hide or ignore him there.
6. **Hops only where the book says «លោត» and the music has room.** Feet leave the floor in bar 15 (man), bars 59–61
   (both), 101–104 (both), 125–128 (man only) and 133–135 (both). The side men's jumps (pp.24–26) and the hop-running
   circles of the floor patterns are not modelled. In 3-08 the word «លោត» is printed only for the women; both hop here.
7. **The rig is a simple mannequin.** No fingers are animated and there is no face, so smiles and eyebrow flicks are
   only small head movements. There is no shell bone: each shell is part of the mesh and moves rigidly with the
   `leftHand` / `rightHand` bone, so a shell does not turn to face the other shell.
8. **Silent.** The men's shout «រងាវ» (p.20) and the singing are not present.
9. **End of 3.1 (bar 84).** The woman goes upstage behind the man, as in the p.47 photo; the text seems to say the
   opposite.
10. **The second shell.** In steps 1-01 to 1-05 the book has a shell on the floor. Picking it up is a reach only.
11. **Music form.** The reference has 146 bars; the printed score has about 136. Which bars carry which step is ours.
12. **Timing origin.** Bar 1 starts at 0.079 s, not 0.
13. **Clean-up made for this release.** Checking the exported skeleton frame by frame found four faults in the motion
    as it was first animated. They are fixed in v1:
    - between two moves, a hold key at beat 3.99 sat next to a different pose at beat 4, so the pose changed in about
      5 ms (the man's hands jumped up to 0.6 m in one frame at bars 17, 33, 37 and 98). Every change now takes at least
      0.12 s;
    - during the Part 4 orbit (bars 117–124) a leg check measured from the wrong spot and pulled the man's hips almost
      to the floor between steps (0.91 m to 0.15 m in three frames);
    - in the seated raises (1-16, 1-17) the wrist passed within 2 cm of the shoulder, which made the whole arm whip
      round. The hand is now kept at least 22 cm from the shoulder, so it travels up in front of the body;
    - the kneeling foot flipped from pointing forward to pointing back in one frame; it now turns through pointing down.
    Also, the elbow's bending direction may turn by at most 20° per frame; shoulders and wrists are unchanged, so the
    shells still meet. **Still fast:** some raises and strikes move the upper arm 60–110° between two frames (30 fps),
    for example in 1-17 (bars 42–46) and 3-08/3-09 (bars 101–104). These are quick moves in the choreography; slow them
    down if your use needs it.

## 11. Open questions for a Khmer dance teacher

1. Frog sit «អង្គុយបត់ភ្លៅកង្កែប»: does the woman sit on her heels or between her feet? Which foot is over which?
2. The five-strike cycle (pp.21–22): is the strike behind the back the fifth pose of every cycle? How many beats does
   each pose take?
3. What exactly is «ឌុប»? Two quick strikes, or one closing strike? How many sounds?
4. The first man's jump in (p.24): on the women's strike 9 or 8? Does he jump off both feet?
5. The men's walk (p.28): 16 steps; the page gives strikes 35, then 17–19, then 19–26. How do these numbers fit?
6. Pages 29 and 30 both say 8 left/right strikes. Is it 8 in all, or 8 + 8?
7. Page 33: is the pattern 7 side + 1 up, 2 + 1, 2 + 1 (14 strikes)? How many bars of music does it take?
8. Page 38: are the "5 times" high/low counted per strike or per high-low pair?
9. Page 57: do the women strike to their left or to their right side first? The lead-in and the fields disagree.
10. Page 41: "strike left/right 15 times" with 3 hops out and 3 in: how do the 15 strikes fall on the hops?
11. End of 3.1: «ស្រីឈានចុះ ប្រុសឈានឡើង». Which line goes downstage? The p.47 photo shows the men in front.
12. The men's figure «ក្បាច់កណ្តូបសេះ» (p.59; the name on pp.51–52 is hard to read): is it named after the grasshopper
    or the horse? Is it linked to the galloping-horse rhythm «កណ្តួបសេះ» of p.7?
13. Page 61: how many times does the man circle the woman, and in which direction does he start?
14. Page 62: is the count 15 or 19? How does it fit with the 9 lifts of the legs field?
15. How long is one music "tail" «កន្ទុយភ្លេង» (p.44)? Is there a standard tempo, and does the music speed up in Part 4?
16. When is the song sung (p.76), and do the dancers sing it themselves?
17. How are the shells held: dome out on both hands? Which part of the shell meets the other?

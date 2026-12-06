# References

## Robam Kous Trolaok
**«របាំគោះត្រឡោក» *Coconut Dance*. Department of Performing Arts («នាយកដ្ឋានសិល្បៈទស្សនីយភាព»), Ministry of Culture
and Fine Arts, Kingdom of Cambodia. Writers: Mem Sinaret, Nop Thida, Sum Chanthoeun; music notation: Hun Sarin,
Choub Sopheap. Funded by UNESCO. First printing, 500 copies, October 2000. © all rights reserved.**
Read in the scan digitised by the eLibrary of Cambodia. Cited as "book p.N" with the page number printed in the book;
`dance.json` also gives the scan page.

How it is used:
- to learn the order of the steps, what the women and the men do in each, the counts, and the Khmer terms
  (Parts 1–4, book pp.16–65);
- for the dance's history, region, shells, costume and orchestra (book pp.7–13), summarised in `SPEC.md`;
- as the rule when something is unclear: **the handbook wins** over any style of ours.

How it is NOT used: no photo, drawing, floor-pattern plate, lyric or long passage of the handbook is included in this
repository, traced, or used as training data. Khmer is quoted only as short step terms of a few words.

## What the handbook does not give
Exact timing of each step against the music, the floor distances, the speed of each strike, and how one couple moves
when the dance is for several. Each dance's `SPEC.md` marks these as our choices and lists questions for a Khmer dance
teacher. Answers from teachers and dancers are welcome as issues or pull requests.

## Timing
The motion was timed against a recording of the dance that cannot be published. Only the bar and beat times are kept
(`dance.json`, `timing.bar_starts_s`), so the motion can be lined up with a new recording.

## Tools
- **Blender 5.3** (the `bpy` module) for building, exporting and rendering. No paid software.
- The motion was authored as key poses on the beats and solved by code (forward and two-bone inverse kinematics),
  with AI assistance. No motion capture.

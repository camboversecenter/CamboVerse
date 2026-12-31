# Scenes

`video.json`: `{ id, subject, use, shape, angle, song, songStart?, look?, thumb, scenes, caption: {km, en, tags} }`. `node scripts/plan.mjs start <item> <use>` writes it for you with TODO lines.

- **ref** = province id (`21-siem-reap`) or item id (`houses/keng-v1`, see `data/catalog.json`).
- `use` = one id from `data/uses.json`. Required. All scenes show the same one item.
- `shape`, `angle`, `look`: rolled by `plan.mjs start`, lists in `data/variety.json`.
- `song` = province id, always from the repo; no other music is possible. `"none"` = no song, only sound effects (things only, and always for Khmer tools). The liveliest part is chosen; `songStart` (seconds) overrides it. A quiz that starts with a province uses the song's intro so the lyrics do not give the answer: **listen**, and set `songStart` if they do. Scene cuts move up to 0.4 s to land on the beat.
- **Text is animation, not a title.** Every line of `km` (split by `\n`, or an array) is one hit: it flies, slams or drops in, moves on the beat, and leaves after about 1-2 s. Then the camera pushes in on the picture. Write 1-4 words per hit and 1-3 hits per scene. Never a sentence. `en` is one short line, or an array with one entry per hit.
- Words hit in the middle or the lower part of the screen, then clear. Nothing is parked at the top. Where there is a face, words stay below it.
- **No notices inside the scenes.** AI, draft, mock-up, licence, credit and GitHub lines are written on the end card, below the logos, by the engine. The end card needs 5 s.
- Everything sits on one centre line with equal margins; the check fails if it does not.
- `*word*` = gold. Total 31-50 s, never longer (staff rule, 2026-12-28).

| type | fields | use |
|---|---|---|
| `hook` | subject, km, en, mystery? | first 4 s |
| `why` | subject, what, who, en [3 lines] | **required, starts in the first 13 s.** The purpose in three hits: what we made, free, who it is for. 5.5-6 s |
| `guess` | answer, clues (2-3, under 12 letters), options (3 refs), reveal? (seconds, default 4), km?, after? | 14-17 s quiz with countdown |
| `steps` | subject, steps [3 short], en [3] | how to use the file, 5 s |
| `reel` | items? (default: all 25 provinces), km, en, step? | only for a rare series trailer (`"series": true`) |
| `versus` | a {ref, km, en}, b {...}, km, en | vote 1 or 2 |
| `meet` | subject (province), roles? | avatar says hello |
| `talk` | subject (province), clip (.mp4 in `camboverse-provinces/`), from, to (seconds), cropX (left edge, 831 px wide), optional cropH (default 905; smaller cuts off old captions in the clip, Seila 836) and tagW (width of the name card, to cover the old name; Seila 372), lines [{at, km, en}] | the avatar speaks in a video-call frame with her or his own AI voice; the song drops while speaking. Not as the first scene. Clips exist for 6 avatars: Penh, Seila, Kiriya, Malis, Sovann, Morakot (`camboverse-provinces/video/`). Captions must be the words really said. Example: `examples/avatar-kep-talk.json` |
| `roles` | subject (province), dur about 11, optional ask + reply (km, the chat bubbles) | shows what the avatar can do, with no voice: singer (song player), guide (places, food, culture), assistant (chat), host (events, lessons, products). Works for all 25. Do not add a narrator here (user decision, 2026-12-28) |
| `song` | subject (province) | roneat bars move with the song |
| `spin` | subject (item), facts (up to 3 short) | turn a 3D model |
| `parts` | subject (item) | take the model apart and back. Only for models with many parts |
| `draw` | subject (`sak-yant/..`), en | draws the yantra line by line |
| `show` | image (path in the repo), km, en, fit? | show a preview picture |
| `app` | app, subject, km, en + below | use-case phone; the words come first, then the phone alone |
| `open` | have (3), add (3) | "you continue it" tiles |
| `get` | km?, en? | required: "not finished, continue it, find it on GitHub" in three hits, 5 s |
| `end` | | required, last: logos, then all notices below them. 5 s |

`app` values, full screen: `print` (3D printer), `film` (morning, evening, night; `floor` = where a flat item ends in % of its picture, so that it stands on the ground, basket 57; optional `hold` (km) + `holdEn`: simple 3D vegetables drop into the thing and one short line says what it is for. Only for baskets and trays that keep food, not for every tool, and no more detail than that), `repaint` (colours), `puzzle`, `spots` (tap to learn: spots: [{x, y, km, en}], x and y in % of the picture; look at the review sheet and move them). On a phone: `web` (code and a turning model), `chat` (lines: [{me, km}]), `player` (lyric), `game` (items: refs), `ar` (place: province id for the background), `build` (items: up to 3 refs), `lyrics` (lines: 2-3 x {lang, text}: one **real line** from the province's `song/lyrics.txt`, then the same line in other languages), `lesson` (lyric = the question or the line with a gap, choices: 3 words, answer: 0-2, headKm?, headEn?).

`thumb`: `{subject, km, mystery?}`. 2-4 syllables, a question or a command, not the video title.

Copy exact fields from `examples/` when unsure; `engine/engine.js` has one function per scene.

## Before choosing an item
Run `node scripts/spin.mjs <item id> still` and look at the picture. A few game models are small figures on a big mat, or one plain stone. They look dull alone: use `lesson` or `spots` for them, or choose another item.

## End card
Built by itself: both logos side by side, the GitHub name, then a table of notices (licence, credit, AI, song, use). Do not add text to it. Look at `out/<id>/end-card.jpg` after `--check`. A NUM logo with a transparent or white background looks best.

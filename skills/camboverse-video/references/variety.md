# Never the same video twice

A page becomes boring when viewers know the next second before it comes. So the skill **rolls dice** for each video: shape, angle, feeling, look, cuts, text motion and song. `plan.mjs next` and `plan.mjs start` roll; `render.mjs` refuses a video with the same shape and angle as the last one, or a song used in the last three.

**Random means the treatment, not the facts.** Facts, purpose, licence, notices, end card, fonts, the gold words and respect never change. That is how people recognise us. The rest should surprise.

## The dice
- **Shape** (order of the story): `question`, `result-first`, `mystery`, `quiz`, `builder`, `close-up`, `show-then-tell`, `fact-first`.
- **Angle** (how the first line speaks): `what-if`, `dare`, `number`, `memory`, `i-cant`, `keep`, `job`, `choice`, `child`, `look-close`, `not-this`, `two-worlds`, `mission`, `first-time`, `listen`, `for-whom`.
- **Feeling**: write it on paper before the hook. A video with no feeling is an advertisement.
- **Twist**: one small limit, such as "no adjective". Limits make better ideas than freedom.
- **Style** (`look` in the file), rolled for **every** video. Never choose it by hand, never copy it from an example or from yesterday:

| Part | Choices |
|---|---|
| `back`, behind an item | rays, studio, krama, rings, dusk, halftone, stripes, paper, blocks, grid, waves, lotus |
| `words`, how text looks | outline, moul, modern, cutout, sticker, ribbon, neon, block |
| `people`, how a character stands | photo, colour, duo, night, window. **Not used when the province has its own scenery** (below) |
| `cuts`, two of | krama, zoom, slide, rise, iris, door, blind, tip |
| `move`, camera | still, kick (on the beat), sway |
| `ac`, colour | 10 colours |
| `text`, how words fly | 9 ways in, 7 ways out |

The roll avoids what the last videos used. `render.mjs` refuses a background or a word style that one of the last two videos had. If a style looks bad with this item (look at the review sheet), do not repair it by hand: `node scripts/plan.mjs restyle <video.json>` rolls a new one.

If a roll does not fit, roll again or change **one** die and say why. Do not go back to `question` because it is easy.

**Province scenery.** A character video uses the scenery of its own province when `assets/scene/<id>.webp` exists: Kep by the sea, never a plain colour. The other style parts stay random. Make one with `python3 scripts/scene.py <id> [crop 0-221]`, then look at it with the character in front (`--check`). It comes from the character's own AI-generated picture: generic scenery, not a real named place.

**Bright quiz.** A black shape must be easy to see. The engine puts a bright circle behind it and the words below it. If the whole video still feels dark for a fun quiz, use the `paper` or `krama-light` background (staff asked for a brighter one on 2026-12-28). `forest` is the CamboVerse brand look, "Forest & Cream" from `src/brand.css`: green krama, cream circle; use it with `"ac": "#e5c77d"` (brand gold). `krama-light` and `forest` are not in the roll: use them only when staff choose them.

Sacred things (yantras) get only calm shapes, angles and styles, never a dare or a joke.

## The boring test, before rendering
Show staff the last three videos and the new one. If two answers are yes, change the shape or angle:
1. Could this hook be pasted on yesterday's video?
2. Can I guess the second scene?
3. Does the first picture look like the last thumbnail?
4. Is it the same question with a new name in it ("Do you know X?", "Do you know Y?")?
5. Would I send it to a friend who does not work here? If no, it is boring.

## Better hooks: same house, ten angles
Show this to staff who say "I have no idea". Khmer must sound spoken, not written.

| Angle | Dull | Better |
|---|---|---|
| what-if | This is a Khmer house | This house, on your desk? |
| dare | You can use our model | Put this in your game tonight |
| number | A light file | 0.66 MB. A whole house. |
| memory | A traditional house | Whose grandmother lived in one? |
| i-cant | Easy for everyone | Can't draw a house? Don't. |
| keep | We preserve heritage | Who will draw it when it is gone? |
| job | For developers | You sell land online? |
| choice | Many colours possible | Red roof or blue roof? |
| child | It stands on posts | Why does the house have legs? |
| look-close | Two-tier roof | The roof. Count again. |

## A good week
Seven posts: at least five topics, four shapes, five songs, and seven different styles. One is only for fun, one is only for developers, one is brave. After a video does well, make its **second part with another use**, not a copy.

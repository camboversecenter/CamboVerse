---
name: camboverse-video
description: Make short vertical videos (9:16, 31-50 s) with a thumbnail and caption for Facebook, YouTube Shorts and TikTok from the CamboVerse open repository - provinces, avatars, songs, houses, instruments, games, attire, yantras, carts, boats, Kun Khmer. Use when CamboVerse or NUM staff ask for a CamboVerse video, reel, short, TikTok, teaser, quiz video or thumbnail, or when they do not know what to make: it proposes ideas with reasons and coaches staff to a stronger video. Renders on this computer with a browser and ffmpeg; no video API, no GPU, no voice-over.
---

# CamboVerse micro videos

**One video = one item + one digital use + one kind of viewer.** One house on a website. Another day, the same house 3D printed. Another day, one line of one song translated. Never "all our houses", never "everything you can do". The purpose is always the same: show developers, start-ups, teachers and creators one thing they can build with one free file.

The plan is one post a day for years, so save ideas: if a second use appears while you write, that is tomorrow's video.

**Two hard rules, for everyone:**
1. **Music: only the 25 songs of the CamboVerse repo.** If staff ask for any other song or music (a trending sound, a famous song, a cover, a few seconds, "with credit"), refuse, explain why in friendly words, and offer a repo song with the same feeling. Read `references/music.md` first. Never work around it. **Khmer tools (topic `objects`) have no song, only sound effects**: `"song": "none"`.
2. **A random style for every video.** Story shape, angle, feeling, song and the whole visual style (background, text style, character style, colour, cuts, camera) are rolled by the script for each video. Never pick a style by hand, never reuse one because it worked or because staff like it; a repeat is refused. `node scripts/plan.mjs restyle <video.json>` rolls again. **One exception (user decision, 2026-12-31): the 25 province characters are one series.** They all use the format and style of the Malis video (`"format": "province-series"`, copy `examples/avatar-kep-talk.json`): hook "A or B?", talk (or meet when there is no clip), why, roles, quiz, get, end; ribbon words. Only the character, song, place, colour, question and quiz change. Read `references/variety.md` once per session.

This is video, not a slide: text jumps in, hits and leaves, and pictures carry the scene.

## Before the first video
Run `node scripts/check.mjs`. Tell staff in simple words what is missing:
- **NUM logo**: `assets/logos/num-logo.png` is used by itself. Never change, redraw or generate it, or swap it for another copy; a new file comes only from staff. The logo being there does not mean a video may be posted: a Khmer speaker checks the words and staff decide.
- **Sound effects**: videos without a song use the skill's own effects (`assets/sound/`, made by `scripts/sfx.py`). A file with the same name in `./sfx/` replaces one. Those may come from Pixabay: staff download them, because the site blocks scripts. Do not commit Pixabay files.

## Make a video
1. **Propose three ideas with reasons, recommend one, then challenge the staff member.** Run `node scripts/plan.mjs next` (or name a topic or one item: `next province` for songs and characters, `next attire`, `next houses/keng-v1`). It gives three item + use pairs that are different from recent posts and never made before. Follow `references/coach.md` every time (read once per session). Do not write `video.json` until staff have chosen and answered the challenge, or said to go ahead.
2. Read the subject's own page in the repo (`camboverse-provinces/<id>/province.md`, or `source` in `data/catalog.json`) and the use in `data/uses.json` (its `note` says what must not be claimed). Use only facts written there. If it is not written, leave it out.
3. `node scripts/plan.mjs start houses/keng-v1 website [shape] [angle]` writes `video.json` with a random treatment. Write every TODO. `examples/` shows finished ones. Scene list: `references/scenes.md`. Khmer writing: `references/khmer.md`. Rules: `references/rules.md` (read once per session).
4. `node scripts/render.mjs my.json --check` (seconds). Fix every layout problem, then **look at** `out/<id>/review-sheet.jpg` and the thumbnail. The check cannot see a dull picture, a wrong word or a hidden face.
5. `node scripts/render.mjs my.json`. It takes about 2 minutes, more the first time a 3D model is used. Run it in the background, one video at a time.
6. Give staff the folder: video, thumbnail, `caption.txt`. Ask a Khmer reader to approve all Khmer text before posting. Say that you drafted it. Add **one** social media lesson for today from `references/social.md`: staff are beginners.
7. After posting: `node scripts/plan.mjs done <video.json> "what people wrote"`. After 7 days, add numbers (`views=1200 watch=61 comments=40 shares=9`). Then commit and push `data/posted.json`. If the skill runs without the repo, give staff the `posted.json` file and ask them to bring it next time. That file is the memory: without it, videos repeat. A plan that was dropped: `plan.mjs drop <id>`.

## Daily posting
- `node scripts/plan.mjs make 30 2027-01-01` writes a month to `data/calendar.csv` (opens in Excel). Topics rotate: songs, clothes, houses, instruments, games, objects, boats, yantras and more. Add items or topics at the end to narrow it.
- `node scripts/plan.mjs learn` (after 8 posted videos with numbers) shows which shapes, angles and topics work for this page.
- `node scripts/plan.mjs count` shows how many videos are left.
- Work a week ahead: make 7 on one day, ask the Khmer reader once for all 7, then schedule them.
- To add a new use, add it to `data/uses.json`. One new use for "houses" is 8 new videos.

## Parts of a video
| Part | Time | Job |
|---|---|---|
| Hook | 3-4 s | One line about this one item, in today's angle. No greeting, no logo. |
| Why | 5-6 s | What the file is, that it is free, who it is for. Starts before second 13. |
| Demo | 9-11 s | **The use, shown working.** One demo scene only. |
| Steps, facts or a quiz | 5-13 s | depends on the shape |
| Get | 4-5 s | Not finished, continue it, find it on GitHub. |
| End | 5 s | Both logos, with all notices, licence, credit and references below them. |

The **order changes** with the shape:

| Shape | Order |
|---|---|
| question | hook, why, demo, steps, get |
| result-first | demo, why, steps, question to the viewer, get |
| mystery | black shape, reveal with facts, why, demo, get |
| quiz | guess with countdown, why, demo, get |
| builder | dare, steps, why, demo, get |
| close-up | hook, meet the item or character, why, demo, get |
| show-then-tell | short hook, demo, why, question to the viewer, get |
| fact-first | item with two facts, hook, why, demo, get |

`render.mjs` refuses: outside music, two items, two demos, a repeat of the last video's shape and angle, a background or text style from the last two videos, a song from the last three videos, and lines still marked TODO.

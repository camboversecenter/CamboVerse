---
name: camboverse-video
description: Make short vertical videos (9:16, 31-58 s) with a thumbnail and caption for Facebook, YouTube Shorts and TikTok from the CamboVerse open repository - provinces, avatars, songs, houses, instruments, games, attire, yantras, carts, boats, Kun Khmer. Use when CamboVerse or NUM staff ask for a CamboVerse video, reel, short, TikTok, teaser, quiz video or thumbnail, or when they do not know what to make: it proposes ideas with reasons and coaches staff to a stronger video. Renders on this computer with a browser and ffmpeg; no video API, no GPU, no voice-over.
---

# CamboVerse micro videos

**One video = one item + one digital use + one kind of viewer.** One house on a website. Another day, the same house 3D printed. Another day, one line of one song translated. Never "all our houses", never "everything you can do". The purpose is always the same: show developers, start-ups, teachers and creators one thing they can build with one free file.

The plan is one post a day for years, so save ideas: if a second use appears while you write, that is tomorrow's video.

This is video, not a slide: text jumps in, hits and leaves, and pictures carry the scene.

## Before the first video
Run `node scripts/check.mjs`. Tell staff in simple words what is missing:
- **NUM logo**: ask for the official file. Never draw, download or generate one. Without it only `--draft` works, and a draft is never posted.
- **Sound effects**: optional. Give staff the Pixabay list that the script prints. Do not commit the files.

## Make a video
1. **Propose three ideas with reasons, recommend one, then challenge the staff member.** Run `node scripts/plan.mjs next` (or name a topic or one item: `next province` for songs and characters, `next attire`, `next houses/keng-v1`). It gives three item + use pairs that are different from recent posts and never made before. Follow `references/coach.md` every time (read once per session). Do not write `video.json` until staff have chosen and answered the challenge, or said to go ahead.
2. Read the subject's own page in the repo (`camboverse-provinces/<id>/province.md`, or `source` in `data/catalog.json`) and the use in `data/uses.json` (its `note` says what must not be claimed). Use only facts written there. If it is not written, leave it out.
3. Copy the closest file from `examples/` and edit it. Scene list: `references/scenes.md`. Khmer writing: `references/khmer.md`. Rules: `references/rules.md` (read once per session).
4. `node scripts/render.mjs my.json --check` (seconds). Fix every layout problem, then **look at** `out/<id>/review-sheet.jpg` and the thumbnail. The check cannot see a dull picture, a wrong word or a hidden face.
5. `node scripts/render.mjs my.json`. It takes about 2 minutes, more the first time a 3D model is used. Run it in the background, one video at a time.
6. Give staff the folder: video, thumbnail, `caption.txt`. Ask a Khmer reader to approve all Khmer text before posting. Say that you drafted it.
7. After posting: `node scripts/plan.mjs done houses/keng-v1 website "42 comments, many asked about price"`, then commit and push `data/posted.json`. That file is the memory: without it, videos repeat.

## Daily posting
- `node scripts/plan.mjs make 30 2027-01-01` writes a month to `data/calendar.csv` (opens in Excel). Topics rotate: songs, clothes, houses, instruments, games, objects, boats, yantras and more. Add items or topics at the end to narrow it.
- `node scripts/plan.mjs count` shows how many videos are left.
- Work a week ahead: make 7 on one day, ask the Khmer reader once for all 7, then schedule them.
- To add a new use, add it to `data/uses.json`. One new use for "houses" is 8 new videos.

## Shape that works
| Part | Time | Job |
|---|---|---|
| Hook | 3-4 s | One question about this one item. No greeting, no logo. |
| Why | 5-6 s | What the file is, that it is free, who it is for. |
| Demo | 9-11 s | **The use, shown working.** One demo scene only. |
| Steps | 5 s | How to do it, in three short steps. |
| Get | 4-5 s | Not finished, continue it, find it on GitHub. |
| End | 5 s | NUM logo and CamboVerse logo, with all notices, licence, credit and references below them. |

`render.mjs` refuses a video with two items, two demos or no `use`.
